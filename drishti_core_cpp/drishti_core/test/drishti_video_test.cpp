// #include <opencv2/opencv.hpp>
// #include <onnxruntime_cxx_api.h>
// #include <iostream>
// #include <vector>
// #include <string>
// #include <chrono>
// #include <algorithm>

// using namespace cv;
// using namespace std;

// // ========================
// // ONNX DETECTOR BASE CLASS
// // ========================
// class OnnxDetector {
// protected:
//     Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "Onnx"};
//     Ort::SessionOptions opts;
//     Ort::Session session{nullptr};
    
//     vector<string> in_node_names;
//     vector<string> out_node_names;
//     vector<const char*> input_names;
//     vector<const char*> output_names;
    
//     int input_w, input_h;
//     bool is_nhwc;

// public:
//     OnnxDetector(const string& model_path, 
//                  const vector<string>& in_names, 
//                  const vector<string>& out_names,
//                  int width, int height, bool nhwc = false) 
//         : in_node_names(in_names), out_node_names(out_names), 
//           input_w(width), input_h(height), is_nhwc(nhwc) {
        
//         opts.SetIntraOpNumThreads(1);
//         opts.SetInterOpNumThreads(1);
        
//         wstring w_path(model_path.begin(), model_path.end());
//         session = Ort::Session(env, w_path.c_str(), opts);

//         for (const auto& name : in_node_names) {
//             input_names.push_back(name.c_str());
//         }
//         for (const auto& name : out_node_names) {
//             output_names.push_back(name.c_str());
//         }
//     }

//     vector<float> infer(const Mat& blob) {
//         auto mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        
//         vector<int64_t> input_shape;
//         if (is_nhwc) {
//             input_shape = {1, input_h, input_w, 3};
//         } else {
//             input_shape = {1, 3, input_h, input_w};
//         }
        
//         Ort::Value input_tensor = Ort::Value::CreateTensor<float>(
//             mem_info, 
//             reinterpret_cast<float*>(blob.data),
//             blob.total() * blob.channels(),
//             input_shape.data(), input_shape.size()
//         );

//         auto output = session.Run(
//             Ort::RunOptions{nullptr},
//             input_names.data(), &input_tensor, 1,
//             output_names.data(), 1
//         );

//         float* data = output[0].GetTensorMutableData<float>();
//         int64_t size = output[0].GetTensorTypeAndShapeInfo().GetElementCount();
//         return vector<float>(data, data + size);
//     }
// };

// // ===================================
// // WEAPON / PLATE DETECTOR (YOLOv8)
// // ===================================
// class YoloDetector : public OnnxDetector {
// public:
//     YoloDetector(const string& model_path) 
//         : OnnxDetector(model_path, {"images"}, {"output0"}, 320, 320, false) {}
    
//     vector<Rect> detect(Mat& frame, float conf_thresh = 0.50f) {
//         Mat blob;
//         dnn::blobFromImage(frame, blob, 1.0 / 255.0, Size(320, 320), Scalar(), true, false);
        
//         auto output = infer(blob);
        
//         int channels = 84; 
//         int anchors = 2100;
        
//         vector<Rect> boxes;
//         vector<float> confidences;

//         if (output.size() < static_cast<size_t>(channels * anchors)) {
//             return boxes;
//         }

//         float scale_x = static_cast<float>(frame.cols) / 320.0f;
//         float scale_y = static_cast<float>(frame.rows) / 320.0f;

//         for (int i = 0; i < anchors; ++i) {
//             float max_class_score = 0.0f;
//             for (int c = 4; c < channels; ++c) {
//                 float score = output[c * anchors + i];
//                 if (score > max_class_score) {
//                     max_class_score = score;
//                 }
//             }

//             if (max_class_score >= conf_thresh) {
//                 float cx = output[0 * anchors + i] * scale_x;
//                 float cy = output[1 * anchors + i] * scale_y;
//                 float w  = output[2 * anchors + i] * scale_x;
//                 float h  = output[3 * anchors + i] * scale_y;

//                 int x = std::clamp(static_cast<int>(cx - w / 2.0f), 0, frame.cols);
//                 int y = std::clamp(static_cast<int>(cy - h / 2.0f), 0, frame.rows);
//                 int width  = std::clamp(static_cast<int>(w), 1, frame.cols - x);
//                 int height = std::clamp(static_cast<int>(h), 1, frame.rows - y);

//                 boxes.push_back(Rect(x, y, width, height));
//                 confidences.push_back(max_class_score);
//             }
//         }

//         vector<int> indices;
//         dnn::NMSBoxes(boxes, confidences, conf_thresh, 0.45f, indices);

//         vector<Rect> nms_boxes;
//         for (int idx : indices) {
//             nms_boxes.push_back(boxes[idx]);
//         }
//         return nms_boxes;
//     }
// };

// // ===================================
// // FACE RECOGNIZER
// // ===================================
// class FaceRecognizer {
//     CascadeClassifier face_cascade;
//     OnnxDetector arcface;
// public:
//     FaceRecognizer(const string& arcface_path, const string& cascade_path) 
//         : arcface(arcface_path, {"input_1"}, {"embedding"}, 112, 112, true) {
        
//         if (!face_cascade.load(cascade_path)) {
//             cerr << "[ERROR] Could not load Haar Cascade from: " << cascade_path << endl;
//         }
//     }
    
//     vector<pair<Rect, float>> detect_and_recognize(Mat& frame) {
//         vector<Rect> faces;
//         Mat gray;
//         cvtColor(frame, gray, COLOR_BGR2GRAY);
//         // Increased minNeighbors from 3 to 6 to suppress false face detections
//         face_cascade.detectMultiScale(gray, faces, 1.2, 6, 0 | CASCADE_SCALE_IMAGE, Size(40, 40));
        
//         vector<pair<Rect, float>> results;
//         for (auto& face : faces) {
//             Mat face_roi = frame(face);
//             Mat resized, float_img;
//             resize(face_roi, resized, Size(112, 112));
            
//             cvtColor(resized, float_img, COLOR_BGR2RGB);
//             float_img.convertTo(float_img, CV_32FC3, 1.0 / 127.5, -1.0);
            
//             auto embedding = arcface.infer(float_img);
//             results.push_back({face, 0.0f});
//         }
//         return results;
//     }
// };

// // ======================
// // VISUALIZATION
// // ======================
// void draw_detections(Mat& frame, 
//                      const vector<Rect>& weapons,
//                      const vector<Rect>& plates,
//                      const vector<pair<Rect, float>>& faces) {
//     Scalar WEAPON_COLOR = Scalar(0, 0, 255);    
//     Scalar PLATE_COLOR  = Scalar(0, 255, 255);  
//     Scalar FACE_LOW     = Scalar(0, 255, 0);    
//     Scalar FACE_HIGH    = Scalar(0, 0, 255);    
    
//     for (const auto& box : weapons) {
//         rectangle(frame, box, WEAPON_COLOR, 2);
//         putText(frame, "WEAPON", Point(box.x, max(0, box.y - 5)), 
//                 FONT_HERSHEY_SIMPLEX, 0.5, WEAPON_COLOR, 1);
//     }
    
//     for (const auto& box : plates) {
//         rectangle(frame, box, PLATE_COLOR, 2);
//         putText(frame, "PLATE", Point(box.x, max(0, box.y - 5)), 
//                 FONT_HERSHEY_SIMPLEX, 0.5, PLATE_COLOR, 1);
//     }
    
//     for (const auto& item : faces) {
//         Rect box = item.first;
//         float sim = item.second;
//         Scalar color = (sim > 0.6f) ? FACE_HIGH : FACE_LOW;
//         rectangle(frame, box, color, 2);
//         string label = format("FACE: %.0f%%", sim * 100);
//         putText(frame, label, Point(box.x, max(0, box.y - 5)), 
//                 FONT_HERSHEY_SIMPLEX, 0.4, color, 1);
//     }
// }

// // ======================
// // MAIN
// // ======================
// int main(int argc, char** argv) {
//     if (argc < 2) {
//         cerr << "[ERROR] Usage: " << argv[0] << " <video_path>\n";
//         return -1;
//     }
    
//     cout << "[DEBUG] Starting Drishti Kavach Test..." << endl;

//     string weapon_model  = "weapon_detection/best.onnx";
//     string plate_model   = "ocr_detection/yolov8n.onnx";
//     string face_model    = "face_recognition/arcface.onnx";
//     string cascade_path  = "haarcascade_frontalface_default.xml";

//     try {
//         YoloDetector weapon_det(weapon_model);
//         YoloDetector plate_det(plate_model);
//         FaceRecognizer face_recog(face_model, cascade_path);

//         VideoCapture cap(argv[1]);
//         if (!cap.isOpened()) {
//             cerr << "[ERROR] Could not open video file: " << argv[1] << endl;
//             return -1;
//         }

//         // Enable resizable window
//         namedWindow("Drishti Kavach - Video Test", WINDOW_NORMAL);
//         resizeWindow("Drishti Kavach - Video Test", 1280, 720);

//         Mat frame;
//         int frame_count = 0;
//         auto start_time = chrono::high_resolution_clock::now();

//         vector<Rect> weapons;
//         vector<Rect> plates;
//         vector<pair<Rect, float>> faces;

//         while (true) {
//             cap >> frame;
//             if (frame.empty()) break;
//             frame_count++;
            
//             // Perform detection on 1 of every 3 frames for smooth playback
//             if (frame_count % 3 == 1) {
//                 weapons = weapon_det.detect(frame, 0.50f); // Higher confidence threshold
//                 plates  = plate_det.detect(frame, 0.50f);  // Higher confidence threshold
//                 faces   = face_recog.detect_and_recognize(frame);
//             }
            
//             draw_detections(frame, weapons, plates, faces);
            
//             auto now = chrono::high_resolution_clock::now();
//             auto duration = chrono::duration_cast<chrono::milliseconds>(now - start_time).count();
//             float fps = (duration > 0) ? (frame_count / (duration / 1000.0f)) : 0.0f;
            
//             putText(frame, format("FPS: %.1f", fps), Point(10, 30),
//                     FONT_HERSHEY_SIMPLEX, 0.7, Scalar(0, 255, 0), 2);
            
//             imshow("Drishti Kavach - Video Test", frame);
//             if (waitKey(1) == 'q') break;
//         }

//     } catch (const exception& e) {
//         cerr << "[ERROR] Exception caught: " << e.what() << endl;
//         return -1;
//     }

//     return 0;
// }























// edit 1: with mp4 and imshow








// #include <opencv2/opencv.hpp>
// #include <onnxruntime_cxx_api.h>
// #include <iostream>
// #include <vector>
// #include <string>
// #include <chrono>
// #include <algorithm>

// using namespace cv;
// using namespace std;

// // ========================
// // ONNX DETECTOR BASE CLASS
// // ========================
// class OnnxDetector {
// protected:
//     Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "Onnx"};
//     Ort::SessionOptions opts;
//     Ort::Session session{nullptr};
    
//     vector<string> in_node_names;
//     vector<string> out_node_names;
//     vector<const char*> input_names;
//     vector<const char*> output_names;
    
//     int input_w, input_h;
//     bool is_nhwc;

// public:
//     OnnxDetector(const string& model_path, 
//                  const vector<string>& in_names, 
//                  const vector<string>& out_names,
//                  int width, int height, bool nhwc = false) 
//         : in_node_names(in_names), out_node_names(out_names), 
//           input_w(width), input_h(height), is_nhwc(nhwc) {
        
//         opts.SetIntraOpNumThreads(1);
//         opts.SetInterOpNumThreads(1);
        
//         wstring w_path(model_path.begin(), model_path.end());
//         session = Ort::Session(env, w_path.c_str(), opts);

//         for (const auto& name : in_node_names) {
//             input_names.push_back(name.c_str());
//         }
//         for (const auto& name : out_node_names) {
//             output_names.push_back(name.c_str());
//         }
//     }

//     vector<float> infer(const Mat& blob) {
//         auto mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        
//         vector<int64_t> input_shape;
//         if (is_nhwc) {
//             input_shape = {1, input_h, input_w, 3};
//         } else {
//             input_shape = {1, 3, input_h, input_w};
//         }
        
//         Ort::Value input_tensor = Ort::Value::CreateTensor<float>(
//             mem_info, 
//             reinterpret_cast<float*>(blob.data),
//             blob.total() * blob.channels(),
//             input_shape.data(), input_shape.size()
//         );

//         auto output = session.Run(
//             Ort::RunOptions{nullptr},
//             input_names.data(), &input_tensor, 1,
//             output_names.data(), 1
//         );

//         float* data = output[0].GetTensorMutableData<float>();
//         int64_t size = output[0].GetTensorTypeAndShapeInfo().GetElementCount();
//         return vector<float>(data, data + size);
//     }
// };

// // ===================================
// // WEAPON / PLATE DETECTOR (YOLOv8)
// // ===================================
// class YoloDetector : public OnnxDetector {
//     int target_class_id; // -1 means allow all classes
// public:
//     YoloDetector(const string& model_path, int class_id = -1) 
//         : OnnxDetector(model_path, {"images"}, {"output0"}, 320, 320, false), target_class_id(class_id) {}
    
//     vector<Rect> detect(Mat& frame, float conf_thresh = 0.50f) {
//         Mat blob;
//         dnn::blobFromImage(frame, blob, 1.0 / 255.0, Size(320, 320), Scalar(), true, false);
        
//         auto output = infer(blob);
        
//         int channels = 84; 
//         int anchors = 2100;
        
//         vector<Rect> boxes;
//         vector<float> confidences;

//         if (output.size() < static_cast<size_t>(channels * anchors)) {
//             return boxes;
//         }

//         float scale_x = static_cast<float>(frame.cols) / 320.0f;
//         float scale_y = static_cast<float>(frame.rows) / 320.0f;

//         for (int i = 0; i < anchors; ++i) {
//             float max_class_score = 0.0f;
//             int best_class_id = -1;

//             for (int c = 4; c < channels; ++c) {
//                 float score = output[c * anchors + i];
//                 if (score > max_class_score) {
//                     max_class_score = score;
//                     best_class_id = c - 4;
//                 }
//             }

//             // Filter by target class ID if specified
//             if (target_class_id != -1 && best_class_id != target_class_id) {
//                 continue;
//             }

//             if (max_class_score >= conf_thresh) {
//                 float cx = output[0 * anchors + i] * scale_x;
//                 float cy = output[1 * anchors + i] * scale_y;
//                 float w  = output[2 * anchors + i] * scale_x;
//                 float h  = output[3 * anchors + i] * scale_y;

//                 int x = std::clamp(static_cast<int>(cx - w / 2.0f), 0, frame.cols);
//                 int y = std::clamp(static_cast<int>(cy - h / 2.0f), 0, frame.rows);
//                 int width  = std::clamp(static_cast<int>(w), 1, frame.cols - x);
//                 int height = std::clamp(static_cast<int>(h), 1, frame.rows - y);

//                 boxes.push_back(Rect(x, y, width, height));
//                 confidences.push_back(max_class_score);
//             }
//         }

//         vector<int> indices;
//         dnn::NMSBoxes(boxes, confidences, conf_thresh, 0.45f, indices);

//         vector<Rect> nms_boxes;
//         for (int idx : indices) {
//             nms_boxes.push_back(boxes[idx]);
//         }
//         return nms_boxes;
//     }
// };

// // ===================================
// // FACE RECOGNIZER
// // ===================================
// class FaceRecognizer {
//     CascadeClassifier face_cascade;
//     OnnxDetector arcface;
// public:
//     FaceRecognizer(const string& arcface_path, const string& cascade_path) 
//         : arcface(arcface_path, {"input_1"}, {"embedding"}, 112, 112, true) {
        
//         if (!face_cascade.load(cascade_path)) {
//             cerr << "[ERROR] Could not load Haar Cascade from: " << cascade_path << endl;
//         }
//     }
    
//     vector<pair<Rect, float>> detect_and_recognize(Mat& frame) {
//         vector<Rect> faces;
//         Mat gray;
//         cvtColor(frame, gray, COLOR_BGR2GRAY);
//         face_cascade.detectMultiScale(gray, faces, 1.2, 6, 0 | CASCADE_SCALE_IMAGE, Size(40, 40));
        
//         vector<pair<Rect, float>> results;
//         for (auto& face : faces) {
//             Mat face_roi = frame(face);
//             Mat resized, float_img;
//             resize(face_roi, resized, Size(112, 112));
            
//             cvtColor(resized, float_img, COLOR_BGR2RGB);
//             float_img.convertTo(float_img, CV_32FC3, 1.0 / 127.5, -1.0);
            
//             auto embedding = arcface.infer(float_img);
//             results.push_back({face, 0.0f});
//         }
//         return results;
//     }
// };

// // ======================
// // VISUALIZATION
// // ======================
// void draw_detections(Mat& frame, 
//                      const vector<Rect>& weapons,
//                      const vector<Rect>& plates,
//                      const vector<pair<Rect, float>>& faces) {
//     Scalar WEAPON_COLOR = Scalar(0, 0, 255);    // Red
//     Scalar PLATE_COLOR  = Scalar(0, 255, 255);  // Yellow
//     Scalar FACE_LOW     = Scalar(0, 255, 0);    // Green
//     Scalar FACE_HIGH    = Scalar(0, 0, 255);    // Red
    
//     for (const auto& box : weapons) {
//         rectangle(frame, box, WEAPON_COLOR, 2);
//         putText(frame, "WEAPON", Point(box.x, max(0, box.y - 5)), 
//                 FONT_HERSHEY_SIMPLEX, 0.5, WEAPON_COLOR, 1);
//     }
    
//     for (const auto& box : plates) {
//         rectangle(frame, box, PLATE_COLOR, 2);
//         putText(frame, "PLATE", Point(box.x, max(0, box.y - 5)), 
//                 FONT_HERSHEY_SIMPLEX, 0.5, PLATE_COLOR, 1);
//     }
    
//     for (const auto& item : faces) {
//         Rect box = item.first;
//         float sim = item.second;
//         Scalar color = (sim > 0.6f) ? FACE_HIGH : FACE_LOW;
//         rectangle(frame, box, color, 2);
//         string label = format("FACE: %.0f%%", sim * 100);
//         putText(frame, label, Point(box.x, max(0, box.y - 5)), 
//                 FONT_HERSHEY_SIMPLEX, 0.4, color, 1);
//     }
// }

// // ======================
// // MAIN
// // ======================
// int main(int argc, char** argv) {
//     if (argc < 2) {
//         cerr << "[ERROR] Usage: " << argv[0] << " <video_path>\n";
//         return -1;
//     }
    
//     cout << "[DEBUG] Starting Drishti Kavach Pipeline..." << endl;

//     string weapon_model  = "weapon_detection/best.onnx";
//     string plate_model   = "ocr_detection/yolov8n.onnx";
//     string face_model    = "face_recognition/arcface.onnx";
//     string cascade_path  = "haarcascade_frontalface_default.xml";
//     string output_path   = "output_test.mp4";

//     try {
//         YoloDetector weapon_det(weapon_model);
//         YoloDetector plate_det(plate_model, 0); // Target Class 0 (Plate)
//         FaceRecognizer face_recog(face_model, cascade_path);

//         VideoCapture cap(argv[1]);
//         if (!cap.isOpened()) {
//             cerr << "[ERROR] Could not open video file: " << argv[1] << endl;
//             return -1;
//         }

//         // Extract video parameters
//         int frame_width  = static_cast<int>(cap.get(CAP_PROP_FRAME_WIDTH));
//         int frame_height = static_cast<int>(cap.get(CAP_PROP_FRAME_HEIGHT));
//         double fps_input = cap.get(CAP_PROP_FPS);
//         if (fps_input <= 0) fps_input = 25.0; // Fallback FPS

//         // Initialize MP4 VideoWriter
//         int fourcc = VideoWriter::fourcc('m', 'p', '4', 'v');
//         VideoWriter writer(output_path, fourcc, fps_input, Size(frame_width, frame_height));

//         if (!writer.isOpened()) {
//             cerr << "[ERROR] Could not open VideoWriter for path: " << output_path << endl;
//             return -1;
//         }

//         cout << "[DEBUG] Recording output video to: " << output_path << endl;

//         namedWindow("Drishti Kavach - Video Test", WINDOW_NORMAL);
//         resizeWindow("Drishti Kavach - Video Test", 1280, 720);

//         Mat frame;
//         int frame_count = 0;
//         auto start_time = chrono::high_resolution_clock::now();

//         vector<Rect> weapons;
//         vector<Rect> plates;
//         vector<pair<Rect, float>> faces;

//         while (true) {
//             cap >> frame;
//             if (frame.empty()) break;
//             frame_count++;
            
//             if (frame_count % 3 == 1) {
//                 weapons = weapon_det.detect(frame, 0.50f);
//                 plates  = plate_det.detect(frame, 0.50f);
//                 faces   = face_recog.detect_and_recognize(frame);
//             }
            
//             draw_detections(frame, weapons, plates, faces);
            
//             auto now = chrono::high_resolution_clock::now();
//             auto duration = chrono::duration_cast<chrono::milliseconds>(now - start_time).count();
//             float current_fps = (duration > 0) ? (frame_count / (duration / 1000.0f)) : 0.0f;
            
//             putText(frame, format("FPS: %.1f", current_fps), Point(10, 30),
//                     FONT_HERSHEY_SIMPLEX, 0.7, Scalar(0, 255, 0), 2);
            
//             // Write processed frame to output MP4 file
//             writer.write(frame);

//             imshow("Drishti Kavach - Video Test", frame);
//             if (waitKey(1) == 'q') break;
//         }

//         writer.release();
//         cap.release();
//         destroyAllWindows();

//         cout << "[SUCCESS] Saved processed video to: " << output_path << endl;

//     } catch (const exception& e) {
//         cerr << "[ERROR] Exception caught: " << e.what() << endl;
//         return -1;
//     }

//     return 0;
// }




























// edit 2: without imshow but mp4 download 








#include <opencv2/opencv.hpp>
#include <onnxruntime_cxx_api.h>
#include <iostream>
#include <vector>
#include <string>
#include <chrono>
#include <algorithm>

using namespace cv;
using namespace std;

// ========================
// ONNX DETECTOR BASE CLASS
// ========================
class OnnxDetector {
protected:
    Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "Onnx"};
    Ort::SessionOptions opts;
    Ort::Session session{nullptr};
    
    vector<string> in_node_names;
    vector<string> out_node_names;
    vector<const char*> input_names;
    vector<const char*> output_names;
    
    int input_w, input_h;
    bool is_nhwc;

public:
    OnnxDetector(const string& model_path, 
                 const vector<string>& in_names, 
                 const vector<string>& out_names,
                 int width, int height, bool nhwc = false) 
        : in_node_names(in_names), out_node_names(out_names), 
          input_w(width), input_h(height), is_nhwc(nhwc) {
        
        // Utilize multi-core CPU threading for ONNX inference
        opts.SetIntraOpNumThreads(2);
        opts.SetInterOpNumThreads(1);
        opts.SetGraphOptimizationLevel(GraphOptimizationLevel::ORT_ENABLE_ALL);
        
        wstring w_path(model_path.begin(), model_path.end());
        session = Ort::Session(env, w_path.c_str(), opts);

        for (const auto& name : in_node_names) {
            input_names.push_back(name.c_str());
        }
        for (const auto& name : out_node_names) {
            output_names.push_back(name.c_str());
        }
    }

    vector<float> infer(const Mat& blob) {
        auto mem_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        
        vector<int64_t> input_shape;
        if (is_nhwc) {
            input_shape = {1, input_h, input_w, 3};
        } else {
            input_shape = {1, 3, input_h, input_w};
        }
        
        Ort::Value input_tensor = Ort::Value::CreateTensor<float>(
            mem_info, 
            reinterpret_cast<float*>(blob.data),
            blob.total() * blob.channels(),
            input_shape.data(), input_shape.size()
        );

        auto output = session.Run(
            Ort::RunOptions{nullptr},
            input_names.data(), &input_tensor, 1,
            output_names.data(), 1
        );

        float* data = output[0].GetTensorMutableData<float>();
        int64_t size = output[0].GetTensorTypeAndShapeInfo().GetElementCount();
        return vector<float>(data, data + size);
    }
};

// ===================================
// WEAPON / PLATE DETECTOR (YOLOv8)
// ===================================
class YoloDetector : public OnnxDetector {
    int target_class_id;
public:
    YoloDetector(const string& model_path, int class_id = -1) 
        : OnnxDetector(model_path, {"images"}, {"output0"}, 320, 320, false), target_class_id(class_id) {}
    
    vector<Rect> detect(Mat& frame, float conf_thresh = 0.50f) {
        Mat blob;
        dnn::blobFromImage(frame, blob, 1.0 / 255.0, Size(320, 320), Scalar(), true, false);
        
        auto output = infer(blob);
        
        int channels = 84; 
        int anchors = 2100;
        
        vector<Rect> boxes;
        vector<float> confidences;

        if (output.size() < static_cast<size_t>(channels * anchors)) {
            return boxes;
        }

        float scale_x = static_cast<float>(frame.cols) / 320.0f;
        float scale_y = static_cast<float>(frame.rows) / 320.0f;

        for (int i = 0; i < anchors; ++i) {
            float max_class_score = 0.0f;
            int best_class_id = -1;

            for (int c = 4; c < channels; ++c) {
                float score = output[c * anchors + i];
                if (score > max_class_score) {
                    max_class_score = score;
                    best_class_id = c - 4;
                }
            }

            if (target_class_id != -1 && best_class_id != target_class_id) {
                continue;
            }

            if (max_class_score >= conf_thresh) {
                float cx = output[0 * anchors + i] * scale_x;
                float cy = output[1 * anchors + i] * scale_y;
                float w  = output[2 * anchors + i] * scale_x;
                float h  = output[3 * anchors + i] * scale_y;

                int x = std::clamp(static_cast<int>(cx - w / 2.0f), 0, frame.cols);
                int y = std::clamp(static_cast<int>(cy - h / 2.0f), 0, frame.rows);
                int width  = std::clamp(static_cast<int>(w), 1, frame.cols - x);
                int height = std::clamp(static_cast<int>(h), 1, frame.rows - y);

                boxes.push_back(Rect(x, y, width, height));
                confidences.push_back(max_class_score);
            }
        }

        vector<int> indices;
        dnn::NMSBoxes(boxes, confidences, conf_thresh, 0.45f, indices);

        vector<Rect> nms_boxes;
        for (int idx : indices) {
            nms_boxes.push_back(boxes[idx]);
        }
        return nms_boxes;
    }
};

// ===================================
// OPTIMIZED FACE RECOGNIZER
// ===================================
class FaceRecognizer {
    CascadeClassifier face_cascade;
    OnnxDetector arcface;
public:
    FaceRecognizer(const string& arcface_path, const string& cascade_path) 
        : arcface(arcface_path, {"input_1"}, {"embedding"}, 112, 112, true) {
        
        if (!face_cascade.load(cascade_path)) {
            cerr << "[ERROR] Could not load Haar Cascade from: " << cascade_path << endl;
        }
    }
    
    vector<pair<Rect, float>> detect_and_recognize(Mat& frame) {
        vector<Rect> faces;
        Mat gray, small_gray;
        
        // Convert to grayscale and downscale frame for faster Cascade detection
        cvtColor(frame, gray, COLOR_BGR2GRAY);
        resize(gray, small_gray, Size(), 0.5, 0.5); 
        
        face_cascade.detectMultiScale(small_gray, faces, 1.2, 5, 0 | CASCADE_SCALE_IMAGE, Size(30, 30));
        
        vector<pair<Rect, float>> results;
        for (auto& face : faces) {
            // Scale bounding box back to original dimensions
            Rect orig_face(face.x * 2, face.y * 2, face.width * 2, face.height * 2);
            
            // Constrain region to image boundary
            orig_face.x = std::clamp(orig_face.x, 0, frame.cols - 1);
            orig_face.y = std::clamp(orig_face.y, 0, frame.rows - 1);
            orig_face.width = std::clamp(orig_face.width, 1, frame.cols - orig_face.x);
            orig_face.height = std::clamp(orig_face.height, 1, frame.rows - orig_face.y);

            Mat face_roi = frame(orig_face);
            Mat resized, float_img;
            resize(face_roi, resized, Size(112, 112));
            
            cvtColor(resized, float_img, COLOR_BGR2RGB);
            float_img.convertTo(float_img, CV_32FC3, 1.0 / 127.5, -1.0);
            
            auto embedding = arcface.infer(float_img);
            results.push_back({orig_face, 0.0f});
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
    Scalar WEAPON_COLOR = Scalar(0, 0, 255);    
    Scalar PLATE_COLOR  = Scalar(0, 255, 255);  
    Scalar FACE_LOW     = Scalar(0, 255, 0);    
    Scalar FACE_HIGH    = Scalar(0, 0, 255);    
    
    for (const auto& box : weapons) {
        rectangle(frame, box, WEAPON_COLOR, 2);
        putText(frame, "WEAPON", Point(box.x, max(0, box.y - 5)), 
                FONT_HERSHEY_SIMPLEX, 0.5, WEAPON_COLOR, 1);
    }
    
    for (const auto& box : plates) {
        rectangle(frame, box, PLATE_COLOR, 2);
        putText(frame, "PLATE", Point(box.x, max(0, box.y - 5)), 
                FONT_HERSHEY_SIMPLEX, 0.5, PLATE_COLOR, 1);
    }
    
    for (const auto& item : faces) {
        Rect box = item.first;
        float sim = item.second;
        Scalar color = (sim > 0.6f) ? FACE_HIGH : FACE_LOW;
        rectangle(frame, box, color, 2);
        string label = format("FACE: %.0f%%", sim * 100);
        putText(frame, label, Point(box.x, max(0, box.y - 5)), 
                FONT_HERSHEY_SIMPLEX, 0.4, color, 1);
    }
}

// ======================
// MAIN
// ======================
int main(int argc, char** argv) {
    if (argc < 2) {
        cerr << "[ERROR] Usage: " << argv[0] << " <video_path>\n";
        return -1;
    }
    
    cout << "[DEBUG] Starting Headless Drishti Kavach Pipeline..." << endl;

    string weapon_model  = "weapon_detection/best.onnx";
    string plate_model   = "ocr_detection/yolov8n.onnx";
    string face_model    = "face_recognition/arcface.onnx";
    string cascade_path  = "haarcascade_frontalface_default.xml";
    string output_path   = "output_test.mp4";

    try {
        YoloDetector weapon_det(weapon_model);
        YoloDetector plate_det(plate_model, 0); 
        FaceRecognizer face_recog(face_model, cascade_path);

        VideoCapture cap(argv[1]);
        if (!cap.isOpened()) {
            cerr << "[ERROR] Could not open video file: " << argv[1] << endl;
            return -1;
        }

        int frame_width  = static_cast<int>(cap.get(CAP_PROP_FRAME_WIDTH));
        int frame_height = static_cast<int>(cap.get(CAP_PROP_FRAME_HEIGHT));
        double fps_input = cap.get(CAP_PROP_FPS);
        if (fps_input <= 0) fps_input = 25.0;

        int fourcc = VideoWriter::fourcc('m', 'p', '4', 'v');
        VideoWriter writer(output_path, fourcc, fps_input, Size(frame_width, frame_height));

        if (!writer.isOpened()) {
            cerr << "[ERROR] Could not open VideoWriter: " << output_path << endl;
            return -1;
        }

        cout << "[DEBUG] Processing frames in headless mode..." << endl;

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
            
            // Run inference on every 4th frame for high throughput
            if (frame_count % 4 == 1) {
                weapons = weapon_det.detect(frame, 0.50f);
                plates  = plate_det.detect(frame, 0.50f);
                faces   = face_recog.detect_and_recognize(frame);
            }
            
            draw_detections(frame, weapons, plates, faces);
            
            auto now = chrono::high_resolution_clock::now();
            auto duration = chrono::duration_cast<chrono::milliseconds>(now - start_time).count();
            float current_fps = (duration > 0) ? (frame_count / (duration / 1000.0f)) : 0.0f;
            
            putText(frame, format("FPS: %.1f", current_fps), Point(10, 30),
                    FONT_HERSHEY_SIMPLEX, 0.7, Scalar(0, 255, 0), 2);
            
            writer.write(frame);
            
            if (frame_count % 100 == 0) {
                cout << "[DEBUG] Processed " << frame_count << " frames | Avg Speed: " << current_fps << " FPS" << endl;
            }
        }

        writer.release();
        cap.release();

        cout << "[SUCCESS] Saved processed video to: " << output_path << endl;

    } catch (const exception& e) {
        cerr << "[ERROR] Exception caught: " << e.what() << endl;
        return -1;
    }

    return 0;
}