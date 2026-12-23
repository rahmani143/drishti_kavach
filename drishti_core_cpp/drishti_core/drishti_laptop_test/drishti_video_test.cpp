#include <opencv2/opencv.hpp>
#include <opencv2/dnn.hpp>
#include <onnxruntime_cxx_api.h>
#include <iostream>
#include <vector>
#include <chrono>
#include <string>
#include <fstream>
#include <algorithm>
#include <utility>

using namespace cv;
using namespace std;

// ======================
// MODEL WRAPPERS (CPU-ONNX)
// ======================
class OnnxDetector {
protected:
    Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "Onnx"};
    Ort::SessionOptions opts;
    std::unique_ptr<Ort::Session> session;
    vector<const char*> input_names;
    vector<const char*> output_names;
    int input_w, input_h;
    bool loaded = false;

public:
    OnnxDetector(const string& model_path, 
                 const vector<string>& in_names, 
                 const vector<string>& out_names,
                 int width, int height) 
        : input_w(width), input_h(height) {
        opts.SetIntraOpNumThreads(1); // Prevent CPU oversubscription
        opts.SetInterOpNumThreads(1);

        ifstream f(model_path);
        if (!f.good()) {
            cerr << "[OnnxDetector] Warning: Model file not found at " << model_path << endl;
            return;
        }

        try {
#ifdef _WIN32
            wstring w_path(model_path.begin(), model_path.end());
            session = std::make_unique<Ort::Session>(env, w_path.c_str(), opts);
#else
            session = std::make_unique<Ort::Session>(env, model_path.c_str(), opts);
#endif
            for (auto& n : in_names) input_names.push_back(n.c_str());
            for (auto& n : out_names) output_names.push_back(n.c_str());
            loaded = true;
            cout << "[OnnxDetector] Loaded model: " << model_path << endl;
        } catch (const std::exception& e) {
            cerr << "[OnnxDetector] Failed loading " << model_path << ": " << e.what() << endl;
        }
    }

    bool is_loaded() const { return loaded; }

    vector<float> infer(const Mat& blob) {
        if (!loaded || !session) return {};

        auto mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        vector<int64_t> input_shape = {1, 3, input_h, input_w};

        Ort::Value input_tensor = Ort::Value::CreateTensor<float>(
            mem_info, 
            reinterpret_cast<float*>(blob.data),
            blob.total() * blob.channels(),
            input_shape.data(), input_shape.size()
        );

        auto output = session->Run(
            Ort::RunOptions{nullptr},
            input_names.data(), &input_tensor, 1,
            output_names.data(), 1
        );

        float* data = output[0].GetTensorMutableData<float>();
        int64_t size = output[0].GetTensorTypeAndShapeInfo().GetElementCount();
        return vector<float>(data, data + size);
    }
};

// Weapon/Plate Detector (YOLOv8 format)
class YoloDetector : public OnnxDetector {
public:
    YoloDetector(const string& model_path) 
        : OnnxDetector(model_path, {"images"}, {"output0"}, 320, 320) {}
    
    vector<Rect> detect(Mat& frame, float conf_thresh=0.25f) {
        if (!loaded) return {};

        Mat blob;
        dnn::blobFromImage(frame, blob, 1/255.0, Size(320,320), Scalar(), true, false);
        
        auto output = infer(blob);
        if (output.empty()) return {};

        float* pred = output.data();
        int rows = static_cast<int>(output.size() / 85); // 85: 4box + 1obj + 80class
        vector<Rect> boxes;
        
        for (int i = 0; i < rows; i += 85) {
            float objectness = pred[i+4];
            if (objectness < conf_thresh) continue;
            
            float class_conf = 0.0f;
            int class_id = 0;
            for (int c = 5; c < 85; c++) {
                if (pred[i+c] > class_conf) {
                    class_conf = pred[i+c];
                    class_id = c-5;
                }
            }
            if (class_conf < 0.25f) continue;
            
            float x = pred[i] - pred[i+2]/2;
            float y = pred[i+1] - pred[i+3]/2;
            float w = pred[i+2];
            float h = pred[i+3];
            
            // Letterbox-aware scaling
            float scale = min((float)frame.cols/320.0f, (float)frame.rows/320.0f);
            float dx = (frame.cols - scale*320.0f)/2.0f;
            float dy = (frame.rows - scale*320.0f)/2.0f;
            
            x = (x*scale) + dx;
            y = (y*scale) + dy;
            w = w*scale;
            h = h*scale;
            
            boxes.push_back(Rect(static_cast<int>(x), static_cast<int>(y), static_cast<int>(w), static_cast<int>(h)));
        }
        return boxes;
    }
};

// Face Recognizer (ArcFace + Haar Cascade for detection)
class FaceRecognizer {
    CascadeClassifier face_cascade;
    OnnxDetector arcface;
public:
    FaceRecognizer(const string& arcface_path) 
        : arcface(arcface_path, {"input"}, {"output"}, 112, 112) {
        face_cascade.load("C:\\opencv\\build\\etc\\haarcascades\\haarcascade_frontalface_default.xml");
    }
    
    vector<pair<Rect, float>> detect_and_recognize(Mat& frame) {
        vector<Rect> faces;
        if (!face_cascade.empty()) {
            face_cascade.detectMultiScale(frame, faces, 1.1, 3, 0|CASCADE_SCALE_IMAGE, Size(30,30));
        }
        
        vector<pair<Rect, float>> results;
        for (auto& face : faces) {
            Mat face_roi = frame(face);
            Mat resized;
            resize(face_roi, resized, Size(112,112));
            
            Mat blob;
            dnn::blobFromImage(resized, blob, 1/255.0, Size(112,112), 
                             Scalar(127.5,127.5,127.5), true, false);
            
            auto embedding = arcface.infer(blob);
            // Return similarity score (0.0 for unknown demo)
            results.push_back({face, 0.0f});
        }
        return results;
    }
};

// ======================
// VISUALIZATION
// ======================
void draw_detections(Mat& frame, 
                    const vector<Rect>& weapons,
                    const vector<Rect>& plates,
                    const vector<pair<Rect, float>>& faces) {
    // Threat colors (BGR)
    Scalar WEAPON_COLOR = Scalar(0,0,255);    // Red
    Scalar PLATE_COLOR  = Scalar(0,255,255);  // Yellow
    Scalar FACE_LOW     = Scalar(0,255,0);    // Green (unknown)
    Scalar FACE_HIGH    = Scalar(0,0,255);    // Red (known threat)
    
    // Draw weapons (Critical threat)
    for (auto& box : weapons) {
        rectangle(frame, box, WEAPON_COLOR, 2);
        putText(frame, "WEAPON", Point(box.x, max(0, box.y-5)), 
                FONT_HERSHEY_SIMPLEX, 0.5, WEAPON_COLOR, 1);
    }
    
    // Draw plates (Medium threat)
    for (auto& box : plates) {
        rectangle(frame, box, PLATE_COLOR, 2);
        putText(frame, "PLATE", Point(box.x, max(0, box.y-5)), 
                FONT_HERSHEY_SIMPLEX, 0.5, PLATE_COLOR, 1);
    }
    
    // Draw faces
    for (auto& [box, sim] : faces) {
        Scalar color = (sim > 0.6f) ? FACE_HIGH : FACE_LOW;
        rectangle(frame, box, color, 2);
        string label = cv::format("FACE: %.0f%%", sim*100);
        putText(frame, label, Point(box.x, max(0, box.y-5)), 
                FONT_HERSHEY_SIMPLEX, 0.4, color, 1);
    }
}

// ======================
// MAIN
// ======================
int main(int argc, char** argv) {
    // MODEL PATHS (WITH DISCOVERED FALLBACKS)
    string weapon_model = "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\weapon_detection\\best.onnx";
    string plate_model  = "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\ocr_detection\\yolov8n.onnx";
    string face_model   = "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\arcface.onnx";
    string video_path   = (argc > 1) ? argv[1] : "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\processed_video.mp4";

    cout << "[Drishti Video Test] Initializing models..." << endl;
    YoloDetector weapon_det(weapon_model);
    YoloDetector plate_det(plate_model);
    FaceRecognizer face_recog(face_model);
    
    VideoCapture cap(video_path);
    if (!cap.isOpened()) {
        cerr << "ERROR: Could not open video: " << video_path << endl;
        return -1;
    }
    
    cout << "[Drishti Video Test] Opened video source: " << video_path << endl;
    Mat frame;
    int frame_count = 0;
    auto start_time = chrono::high_resolution_clock::now();
    
    vector<Rect> weapons;
    vector<Rect> plates;
    vector<pair<Rect, float>> faces;

    while (true) {
        cap >> frame;
        if (frame.empty()) break;
        frame_count++;
        
        // RUN DETECTION EVERY 3RD FRAME
        if (frame_count % 3 == 1) {
            weapons = weapon_det.detect(frame, 0.25f);
            plates  = plate_det.detect(frame, 0.30f);
            faces   = face_recog.detect_and_recognize(frame);
        }
        
        draw_detections(frame, weapons, plates, faces);

        // SHOW FPS COUNTER
        auto now = chrono::high_resolution_clock::now();
        auto duration = chrono::duration_cast<chrono::milliseconds>(now - start_time).count();
        float fps = (duration > 0) ? (frame_count / (duration / 1000.0f)) : 0.0f;
        putText(frame, cv::format("FPS: %.1f", fps), Point(10, 30),
                FONT_HERSHEY_SIMPLEX, 0.7, Scalar(0,255,0), 2);
        
        imshow("Drishti Kavach - Video Test", frame);
        if (waitKey(1) == 'q' || waitKey(1) == 27) break;
    }
    
    return 0;
}
