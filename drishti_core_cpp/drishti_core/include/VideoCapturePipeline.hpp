#pragma once

#include <gst/gst.h>
#include <gst/app/gstappsink.h>
#include <string>
#include <functional>
#include <memory>

struct FrameMetadata {
    int dma_fd;
    uint32_t width;
    uint32_t height;
    uint64_t timestamp;
};

class VideoCapturePipeline {
public:
    // Pass device index (e.g., "/dev/video0") and a callback function for incoming frames
    VideoCapturePipeline(const std::string& device_path, 
                         std::function<void(const FrameMetadata&)> frame_callback);
    ~VideoCapturePipeline();

    bool start();
    void stop();

private:
    std::string device;
    std::function<void(const FrameMetadata&)> callback;
    GstElement* gst_pipeline;
    GstElement* appsink;

    static GstFlowReturn on_new_sample_callback(GstAppSink* sink, gpointer user_data);
    void handle_sample(GstSample* sample);
};