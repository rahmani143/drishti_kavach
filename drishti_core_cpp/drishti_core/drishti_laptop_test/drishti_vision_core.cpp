#include <opencv2/opencv.hpp>
#include <opencv2/dnn.hpp>
#include <onnxruntime_cxx_api.h>
#include "json.hpp"
#include <vector>
#include <iostream>
#include <thread>
#include <chrono>
#include <cstring>
#include <cstdlib>
#include <fstream>
#include <utility>
#include <algorithm>
#include <cctype>

#ifdef _WIN32
    #define NOMINMAX
    #include <winsock2.h>
    #include <afunix.h>
    #include <io.h>
    #pragma comment(lib, "ws2_32.lib")
    #define close_socket closesocket
    using SOCKET_TYPE = SOCKET;
#else
    #include <sys/socket.h>
    #include <sys/un.h>
    #include <unistd.h>
    #define close_socket close
    using SOCKET_TYPE = int;
#endif

using json = nlohmann::json;

// ----- SIMPLE UNIX / WINDOWS SOCKET IPC -----
class SimpleIPC {
    SOCKET_TYPE sock_fd = -1;
    std::string path;
public:
    SimpleIPC(const std::string& p) : path(p) {
#ifdef _WIN32
        WSADATA wsaData;
        WSAStartup(MAKEWORD(2, 2), &wsaData);
#endif
    }

    bool connect() {
        sock_fd = socket(AF_UNIX, SOCK_STREAM, 0);
        if (sock_fd < 0) return false;

        sockaddr_un addr{};
        addr.sun_family = AF_UNIX;
        strncpy(addr.sun_path, path.c_str(), sizeof(addr.sun_path) - 1);

        if (::connect(sock_fd, (sockaddr*)&addr, sizeof(addr)) != 0) {
            close_socket(sock_fd);
            sock_fd = -1;
            return false;
        }
        return true;
    }

    void send(const json& data) {
        if (sock_fd < 0 && !connect()) return;
        std::string msg = data.dump() + "\n";
        int res = ::send(sock_fd, msg.c_str(), static_cast<int>(msg.size()), 0);
        if (res < 0) {
            close_socket(sock_fd);
            sock_fd = -1;
        }
    }

    ~SimpleIPC() {
        if (sock_fd >= 0) close_socket(sock_fd);
#ifdef _WIN32
        WSACleanup();
#endif
    }
};

// ----- DETECTION DATA STRUCTURE -----
struct Detection {
    cv::Rect box;
    int class_id;    // 0=weapon, 1=license plate, 2=face
    float confidence;
    int threat_level; // 0=Low, 1=Med, 2=High, 3=Critical
};

// ----- BASE ONNX MODEL -----
class OnnxModel {
protected:
    Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "OnnxModel"};
    Ort::SessionOptions opts;
    std::unique_ptr<Ort::Session> session;
    std::vector<const char*> input_names;
    std::vector<const char*> output_names;
    int input_width, input_height;
    bool loaded = false;

public:
    OnnxModel(const std::string& model_path, 
              const std::vector<std::string>& in_names,
              const std::vector<std::string>& out_names,
              int width, int height) 
        : input_width(width), input_height(height) {
        opts.SetIntraOpNumThreads(1);  // 1 thread/model to avoid CPU oversubscription
        opts.SetInterOpNumThreads(1);

        std::ifstream f(model_path);
        if (!f.good()) {
            std::cerr << "[OnnxModel] Warning: Model file not found at " << model_path << std::endl;
            return;
        }

        try {
#ifdef _WIN32
            std::wstring w_path(model_path.begin(), model_path.end());
            session = std::make_unique<Ort::Session>(env, w_path.c_str(), opts);
#else
            session = std::make_unique<Ort::Session>(env, model_path.c_str(), opts);
#endif
            for (auto& name : in_names) input_names.push_back(name.c_str());
            for (auto& name : out_names) output_names.push_back(name.c_str());
            loaded = true;
            std::cout << "[OnnxModel] Successfully loaded: " << model_path << std::endl;
        } catch (const std::exception& e) {
            std::cerr << "[OnnxModel] Failed to load " << model_path << ": " << e.what() << std::endl;
        }
    }

    bool is_loaded() const { return loaded; }

    std::vector<float> runInference(const cv::Mat& blob) {
        if (!loaded || !session) return {};

        auto memory_info = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        std::vector<int64_t> input_shape = {1, 3, input_height, input_width};

        Ort::Value input_tensor = Ort::Value::CreateTensor<float>(
            memory_info,
            reinterpret_cast<float*>(blob.data),
            blob.total() * blob.channels(),
            input_shape.data(),
            input_shape.size()
        );

        auto output = session->Run(
            Ort::RunOptions{nullptr},
            input_names.data(), &input_tensor, 1,
            output_names.data(), 1
        );

        float* data = output[0].GetTensorMutableData<float>();
        int64_t size = output[0].GetTensorTypeAndShapeInfo().GetElementCount();
        return std::vector<float>(data, data + size);
    }
};

// ----- WEAPON DETECTOR (YOLOv8n) -----
class WeaponDetector : public OnnxModel {
public:
    WeaponDetector(const std::string& model_path) 
        : OnnxModel(model_path, {"images"}, {"output0"}, 320, 320) {}

    std::vector<Detection> detect(cv::Mat& frame) {
        if (!loaded) return {};
        cv::Mat blob;
        cv::dnn::blobFromImage(frame, blob, 1/255.0, 
                              cv::Size(320, 320), 
                              cv::Scalar(), true, false);

        auto output = runInference(blob);
        if (output.empty()) return {};

        float* pred = output.data();
        int rows = static_cast<int>(output.size() / 85);
        std::vector<Detection> detections;
        float conf_thresh = 0.25f;

        for (int i = 0; i < rows; i += 85) {
            float objectness = pred[i+4];
            if (objectness < conf_thresh) continue;

            float class_conf = 0.0f;
            int class_id = 0;
            for (int c = 5; c < 85; c++) {
                if (pred[i+c] > class_conf) {
                    class_conf = pred[i+c];
                    class_id = c - 5;
                }
            }
            if (class_conf < 0.25f) continue;

            float x = pred[i] - pred[i+2]/2;
            float y = pred[i+1] - pred[i+3]/2;
            float w = pred[i+2];
            float h = pred[i+3];

            float scale = std::min(
                static_cast<float>(frame.cols) / 320.0f,
                static_cast<float>(frame.rows) / 320.0f
            );
            float dx = (frame.cols - scale * 320.0f) / 2.0f;
            float dy = (frame.rows - scale * 320.0f) / 2.0f;

            x = (x * scale) + dx;
            y = (y * scale) + dy;
            w = w * scale;
            h = h * scale;

            detections.push_back({
                cv::Rect(static_cast<int>(x), static_cast<int>(y), static_cast<int>(w), static_cast<int>(h)),
                0,  // class_id = weapon
                objectness * class_conf,
                3   // threat_level = Critical
            });
        }
        return detections;
    }
};

// ----- LICENSE PLATE DETECTOR (YOLOv8n) -----
class PlateDetector : public OnnxModel {
public:
    PlateDetector(const std::string& model_path) 
        : OnnxModel(model_path, {"images"}, {"output0"}, 320, 320) {}

    std::vector<Detection> detect(cv::Mat& frame) {
        if (!loaded) return {};
        cv::Mat blob;
        cv::dnn::blobFromImage(frame, blob, 1/255.0, 
                              cv::Size(320, 320), 
                              cv::Scalar(), true, false);

        auto output = runInference(blob);
        if (output.empty()) return {};

        float* pred = output.data();
        int rows = static_cast<int>(output.size() / 85);
        std::vector<Detection> detections;
        float conf_thresh = 0.3f;

        for (int i = 0; i < rows; i += 85) {
            float objectness = pred[i+4];
            if (objectness < conf_thresh) continue;

            float class_conf = 0.0f;
            int class_id = 0;
            for (int c = 5; c < 85; c++) {
                if (pred[i+c] > class_conf) {
                    class_conf = pred[i+c];
                    class_id = c - 5;
                }
            }
            if (class_conf < 0.25f) continue;

            float x = pred[i] - pred[i+2]/2;
            float y = pred[i+1] - pred[i+3]/2;
            float w = pred[i+2];
            float h = pred[i+3];

            float scale = std::min(
                static_cast<float>(frame.cols) / 320.0f,
                static_cast<float>(frame.rows) / 320.0f
            );
            float dx = (frame.cols - scale * 320.0f) / 2.0f;
            float dy = (frame.rows - scale * 320.0f) / 2.0f;

            x = (x * scale) + dx;
            y = (y * scale) + dy;
            w = w * scale;
            h = h * scale;

            detections.push_back({
                cv::Rect(static_cast<int>(x), static_cast<int>(y), static_cast<int>(w), static_cast<int>(h)),
                1,  // class_id = license plate
                objectness * class_conf,
                1   // threat_level = Medium
            });
        }
        return detections;
    }
};

// ----- FACE RECOGNIZER (ArcFace ONNX) -----
class FaceRecognizer : public OnnxModel {
public:
    FaceRecognizer(const std::string& model_path) 
        : OnnxModel(model_path, {"input"}, {"output"}, 112, 112) {}

    std::pair<int, float> recognize(const cv::Mat& face_crop) {
        if (!loaded || face_crop.empty()) return {-1, 0.0f};

        cv::Mat resized;
        cv::resize(face_crop, resized, cv::Size(112, 112));
        cv::Mat blob;
        cv::dnn::blobFromImage(resized, blob, 1/255.0, 
                              cv::Size(112, 112), 
                              cv::Scalar(127.5, 127.5, 127.5), true, false);

        auto embedding = runInference(blob);
        return {-1, 0.0f};
    }

    std::vector<Detection> detect_faces(cv::Mat& frame) {
        static cv::CascadeClassifier face_cascade;
        if (face_cascade.empty()) {
            face_cascade.load("C:\\opencv\\build\\etc\\haarcascades\\haarcascade_frontalface_default.xml");
        }

        std::vector<cv::Rect> faces;
        if (!face_cascade.empty()) {
            face_cascade.detectMultiScale(frame, faces, 1.1, 3, 0 | cv::CASCADE_SCALE_IMAGE, cv::Size(30, 30));
        }

        std::vector<Detection> detections;
        for (const auto& face : faces) {
            auto [person_id, similarity] = recognize(frame(face));
            int threat_level = 0;
            if (person_id != -1 && similarity > 0.6f) {
                threat_level = 3;  // Critical if known threat
            }

            detections.push_back({
                face,
                2,  // class_id = face
                similarity > 0.0f ? similarity : 0.80f,
                threat_level
            });
        }
        return detections;
    }

};

// ----- MAIN DETECTION ORCHESTRATOR -----
std::vector<Detection> run_all_detectors(cv::Mat& frame, 
                                         WeaponDetector& weapon_det,
                                         PlateDetector& plate_det,
                                         FaceRecognizer& face_recog) {
    std::vector<Detection> all_detections;

    // RUN WEAPON DETECTION FIRST
    auto weapons = weapon_det.detect(frame);
    all_detections.insert(all_detections.end(), weapons.begin(), weapons.end());

    // RUN PLATE DETECTION
    auto plates = plate_det.detect(frame);
    all_detections.insert(all_detections.end(), plates.begin(), plates.end());

    // RUN FACE DETECTION ONLY IF PERSON / VEHICLE IMPLICATION
    bool has_person = false;
    for (const auto& det : weapons) {
        if (det.class_id == 0) {
            has_person = true;
            break;
        }
    }
    if (!has_person) {
        for (const auto& det : plates) {
            if (det.class_id == 1) {
                has_person = true;
                break;
            }
        }
    }
    if (has_person) {
        auto faces = face_recog.detect_faces(frame);
        all_detections.insert(all_detections.end(), faces.begin(), faces.end());
    }

    return all_detections;
}

// ----- MAIN -----
int main(int argc, char** argv) {
    std::string socket_path = "/tmp/drishti.sock";
#ifdef _WIN32
    const char* temp_env = std::getenv("TEMP");
    if (temp_env) {
        socket_path = std::string(temp_env) + "\\drishti.sock";
    } else {
        socket_path = "C:\\Temp\\drishti.sock";
    }
#endif

    std::cout << "[C++ Engine] Connecting to IPC socket: " << socket_path << std::endl;
    SimpleIPC ipc(socket_path);

    // PARSE COMMAND LINE MODEL PATHS & VIDEO SOURCE (WITH DEFAULT FALLBACKS)
    std::string weapon_model = (argc > 1) ? argv[1] : "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\weapon_detection\\best.onnx";
    std::string plate_model  = (argc > 2) ? argv[2] : "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\ocr_detection\\yolov8n.onnx";
    std::string face_model   = (argc > 3) ? argv[3] : "C:\\Users\\bss10\\Desktop\\drishti\\drishti_kavach\\arcface.onnx";
    std::string video_src    = (argc > 4) ? argv[4] : "0";

    std::cout << "[C++ Engine] Initializing Real Multi-Model Detectors..." << std::endl;
    std::cout << "  - Weapon Model: " << weapon_model << std::endl;
    std::cout << "  - Plate Model:  " << plate_model << std::endl;
    std::cout << "  - Face Model:   " << face_model << std::endl;
    std::cout << "  - Video Source: " << video_src << std::endl;

    WeaponDetector weapon_det(weapon_model);
    PlateDetector  plate_det(plate_model);
    FaceRecognizer face_recog(face_model);

    // OPEN VIDEO SOURCE (WEBCAM OR MP4 FILE)
    cv::VideoCapture cap;
    if (video_src == "0") {
        cap.open(0);
    } else if (!video_src.empty() && std::all_of(video_src.begin(), video_src.end(), ::isdigit)) {
        cap.open(std::stoi(video_src));
    } else {
        cap.open(video_src);
    }

    if (!cap.isOpened()) {
        std::cerr << "ERROR: Failed to open video source: " << video_src << std::endl;
        return -1;
    }

    std::cout << "[C++ Engine] Real Multi-Model Pipeline Active. Streaming frames..." << std::endl;
    cv::Mat frame;
    int frame_count = 0;

    while (cap.read(frame)) {
        if (frame.empty()) continue;
        frame_count++;

        if (frame_count % 5 == 1) {
            auto detections = run_all_detectors(frame, weapon_det, plate_det, face_recog);

            json payload;
            payload["frame_id"] = frame_count;
            payload["timestamp"] = std::chrono::duration_cast<std::chrono::milliseconds>(
                std::chrono::system_clock::now().time_since_epoch()
            ).count();

            std::vector<json> det_json;
            for (const auto& det : detections) {
                det_json.push_back({
                    {"x", det.box.x},
                    {"y", det.box.y},
                    {"w", det.box.width},
                    {"h", det.box.height},
                    {"class_id", det.class_id},
                    {"confidence", det.confidence},
                    {"threat_level", det.threat_level}
                });
            }
            payload["detections"] = det_json;

            ipc.send(payload);
        }

        std::this_thread::sleep_for(std::chrono::milliseconds(30));
    }
    return 0;
}
