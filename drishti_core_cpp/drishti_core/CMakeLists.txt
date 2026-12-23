cmake_minimum_required(VERSION 3.10)
project(dristi_core CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find GStreamer and its components
find_package(PkgConfig REQUIRED)
pkg_check_modules(GSTREAMER REQUIRED gstreamer-1.0)
pkg_check_modules(GSTREAMER_VIDEO REQUIRED gstreamer-video-1.0)
pkg_check_modules(GSTREAMER_APPSINK REQUIRED gstreamer-appsink-1.0)

include_directories(
    include
    ${GSTREAMER_INCLUDE_DIRS}
    ${GSTREAMER_VIDEO_INCLUDE_DIRS}
    ${GSTREAMER_APPSINK_INCLUDE_DIRS}
)

link_directories(
    ${GSTREAMER_LIBRARY_DIRS}
    ${GSTREAMER_VIDEO_LIBRARY_DIRS}
    ${GSTREAMER_APPSINK_LIBRARY_DIRS}
)

# Define our ingestion library and executable
add_library(dristi_ingestion src/VideoCapturePipeline.cpp)
target_link_libraries(dristi_ingestion 
    ${GSTREAMER_LIBRARIES} 
    ${GSTREAMER_VIDEO_LIBRARIES} 
    ${GSTREAMER_APPSINK_LIBRARIES}
)

add_executable(dristi_main src/main.cpp)
target_link_libraries(dristi_main dristi_ingestion)