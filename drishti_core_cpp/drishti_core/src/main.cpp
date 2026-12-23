#include "VideoCapturePipeline.hpp"
#include <iostream>
#include <vector>
#include <thread>
#include <chrono>

void process_frame_metadata(int cam_id, const FrameMetadata& meta) {
    // High frequency logging minimized to protect the active console state
    static int frame_counts[5] = {0};
    frame_counts[cam_id]++;
    
    if (frame_counts[cam_id] % 90 == 0) {
        std::cout << "[Camera " << cam_id << "] Processing Frame: " << frame_counts[cam_id] 
                  << " | Zero-Copy DMA FD Reference: " << meta.dma_fd << std::endl;
    }
}

int main() {
    std::cout << "Starting DRISTI OS Core Phase 1: 5-Channel Zero-Copy Ingestion Grid..." << std::endl;

    std::vector<std::string> devices = {
        "/dev/video0", "/dev/video1", "/dev/video2", "/dev/video3", "/dev/video4"
    };

    std::vector<std::unique_ptr<VideoCapturePipeline>> pipelines;

    // Instantiate and launch the 5 execution loops asynchronously
    for (int i = 0; i < devices.size(); ++i) {
        auto cb = [i](const FrameMetadata& meta) { process_frame_metadata(i, meta); };
        auto pipe = std::make_unique<VideoCapturePipeline>(devices[i], cb);
        
        if (pipe->start()) {
            std::cout << "Successfully spawned pipeline loop for: " << devices[i] << std::endl;
            pipelines.push_back(std::move(pipe));
        } else {
            std::cerr << "Failed initialization sequence on target device node: " << devices[i] << std::endl;
        }
    }

    std::cout << "All available pipelines streaming. Monitoring performance footprint for 30s..." << std::endl;
    std::this_thread::sleep_for(std::chrono::seconds(30));

    std::cout << "Shutting down pipeline processes safely..." << std::endl;
    return 0;
}