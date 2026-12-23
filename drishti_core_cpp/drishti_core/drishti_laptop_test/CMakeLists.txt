cmake_minimum_required(VERSION 3.12)
project(drishti_laptop_test LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find dependencies
find_package(OpenCV REQUIRED COMPONENTS core imgproc highgui videoio dnn)
find_package(nlohmann_json 3.2.0 QUIET)
find_package(onnxruntime QUIET)

# Include directories
include_directories(
    ${OpenCV_INCLUDE_DIRS}
    ${ONNXRUNTIME_INCLUDE_DIRS}
    ${CMAKE_CURRENT_SOURCE_DIR}
)

# 1. Main C++ Engine executable
add_executable(drishti_vision_core drishti_vision_core.cpp)
target_link_libraries(drishti_vision_core PRIVATE ${OpenCV_LIBS})

# 2. Standalone Single-File Video Test executable
add_executable(drishti_video_test drishti_video_test.cpp)
target_link_libraries(drishti_video_test PRIVATE ${OpenCV_LIBS})

# Link ONNX Runtime
if (TARGET onnxruntime)
    target_link_libraries(drishti_vision_core PRIVATE onnxruntime)
    target_link_libraries(drishti_video_test PRIVATE onnxruntime)
elseif (ONNXRUNTIME_LIBRARIES)
    target_link_libraries(drishti_vision_core PRIVATE ${ONNXRUNTIME_LIBRARIES})
    target_link_libraries(drishti_video_test PRIVATE ${ONNXRUNTIME_LIBRARIES})
endif()

# Link nlohmann_json
if (TARGET nlohmann_json::nlohmann_json)
    target_link_libraries(drishti_vision_core PRIVATE nlohmann_json::nlohmann_json)
elseif (nlohmann_json_INCLUDE_DIRS)
    target_include_directories(drishti_vision_core PRIVATE ${nlohmann_json_INCLUDE_DIRS})
endif()

# Platform specific libraries
if (WIN32)
    target_link_libraries(drishti_vision_core PRIVATE ws2_32)
    target_link_libraries(drishti_video_test PRIVATE ws2_32)
else()
    target_link_libraries(drishti_vision_core PRIVATE pthread)
    target_link_libraries(drishti_video_test PRIVATE pthread)
endif()
