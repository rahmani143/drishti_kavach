#include "VideoCapturePipeline.hpp"
#include <gst/allocators/gstdmabuf.h>
#include <iostream>
#include <stdexcept>

VideoCapturePipeline::VideoCapturePipeline(const std::string& device_path, 
                                           std::function<void(const FrameMetadata&)> frame_callback)
    : device(device_path), callback(frame_callback), gst_pipeline(nullptr), appsink(nullptr) {
    
    if (!gst_is_initialized()) {
        gst_init(nullptr, nullptr);
    }
}

VideoCapturePipeline::~VideoCapturePipeline() {
    stop();
}

bool VideoCapturePipeline::start() {
    // Construct the optimized GStreamer pipeline string
    // Forces driver scale, drops raw pixel copy overhead, handles memory map markers directly
    std::string pipeline_str = 
        "v4l2src device=" + device + " io-mode=dmabuf ! "
        "video/x-raw,width=640,height=480,framerate=30/1 ! "
        "appsink name=mysink emit-signals=true sync=false max-buffers=1 drop=true";

    GError* error = nullptr;
    gst_pipeline = gst_parse_launch(pipeline_str.c_str(), &error);

    if (error) {
        std::cerr << "GStreamer initialization failed for " << device << ": " << error->message << std::endl;
        g_error_free(error);
        return false;
    }

    appsink = gst_bin_get_by_name(GST_BIN(gst_pipeline), "mysink");
    if (!appsink) {
        std::cerr << "Failed to find appsink element in pipeline." << std::endl;
        return false;
    }

    // Configure appsink callbacks
    GstAppSinkCallbacks callbacks = { nullptr, nullptr, on_new_sample_callback, nullptr };
    gst_app_sink_set_callbacks(GST_APP_SINK(appsink), &callbacks, this, nullptr);

    // Start playback
    GstStateChangeReturn ret = gst_element_set_state(gst_pipeline, GST_STATE_PLAYING);
    if (ret == GST_STATE_CHANGE_FAILURE) {
        std::cerr << "Unable to set the pipeline to the playing state for " << device << std::endl;
        return false;
    }

    return true;
}

void VideoCapturePipeline::stop() {
    if (gst_pipeline) {
        gst_element_set_state(gst_pipeline, GST_STATE_NULL);
        gst_object_unref(appsink);
        gst_object_unref(gst_pipeline);
        gst_pipeline = nullptr;
        appsink = nullptr;
    }
}

GstFlowReturn VideoCapturePipeline::on_new_sample_callback(GstAppSink* sink, gpointer user_data) {
    GstSample* sample = gst_app_sink_pull_sample(sink);
    if (sample) {
        auto* self = static_cast<VideoCapturePipeline*>(user_data);
        self->handle_sample(sample);
        gst_sample_unref(sample);
        return GST_FLOW_OK;
    }
    return GST_FLOW_ERROR;
}

void VideoCapturePipeline::handle_sample(GstSample* sample) {
    GstBuffer* buffer = gst_sample_get_buffer(sample);
    if (!buffer) return;

    GstMemory* mem = gst_buffer_peek_memory(buffer, 0);
    if (!mem) return;

    // Zero-Copy extraction via DMABUF file descriptors
    if (gst_is_dmabuf_memory(mem)) {
        int dma_fd = gst_dmabuf_memory_get_fd(mem);
        
        FrameMetadata meta;
        meta.dma_fd = dma_fd;
        meta.width = 640;
        meta.height = 480;
        meta.timestamp = GST_BUFFER_PTS(buffer);

        if (callback) {
            callback(meta);
        }
    } else {
        std::cerr << "Warning [" << device << "]: Buffer is not using DMABUF memory mode." << std::endl;
    }
}