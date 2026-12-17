cmake_minimum_required(VERSION 3.18)
project(heptatorch_autograd_boolean_state_reference LANGUAGES CXX)
if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux")
  message(FATAL_ERROR "The recorded reference profile requires Linux")
endif()
if(NOT DEFINED HEPTATORCH_OFFICIAL_TORCH_ROOT)
  message(FATAL_ERROR "Pass the complete verified private wheel's torch directory")
endif()
get_filename_component(HEPTATORCH_OFFICIAL_TORCH_ROOT
  "${HEPTATORCH_OFFICIAL_TORCH_ROOT}" REALPATH)
if(NOT IS_ABSOLUTE "${HEPTATORCH_OFFICIAL_TORCH_ROOT}")
  message(FATAL_ERROR "The private official Torch root must be absolute")
endif()
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_FIND_PACKAGE_NO_PACKAGE_REGISTRY ON)
set(CMAKE_FIND_USE_PACKAGE_REGISTRY OFF)
find_package(Torch REQUIRED CONFIG
  PATHS "${HEPTATORCH_OFFICIAL_TORCH_ROOT}/share/cmake/Torch"
  NO_DEFAULT_PATH)
get_filename_component(HEPTATORCH_SELECTED_TORCH_CONFIG "${Torch_DIR}" REALPATH)
if(NOT HEPTATORCH_SELECTED_TORCH_CONFIG STREQUAL
   "${HEPTATORCH_OFFICIAL_TORCH_ROOT}/share/cmake/Torch")
  message(FATAL_ERROR "TorchConfig must belong to the verified private wheel")
endif()
add_executable(heptatorch_autograd_boolean_state_reference reference.cpp)
target_compile_features(heptatorch_autograd_boolean_state_reference PRIVATE cxx_std_17)
target_compile_definitions(heptatorch_autograd_boolean_state_reference PRIVATE NDEBUG)
set_target_properties(heptatorch_autograd_boolean_state_reference PROPERTIES
  CXX_EXTENSIONS OFF
  BUILD_RPATH "${HEPTATORCH_OFFICIAL_TORCH_ROOT}/lib")
separate_arguments(HEPTATORCH_TORCH_FLAGS NATIVE_COMMAND "${TORCH_CXX_FLAGS}")
target_compile_options(heptatorch_autograd_boolean_state_reference PRIVATE ${HEPTATORCH_TORCH_FLAGS})
target_include_directories(heptatorch_autograd_boolean_state_reference SYSTEM PRIVATE ${TORCH_INCLUDE_DIRS})
# Preserve the original complete libc10 and libtorch_cpu mapping custody.
target_link_options(heptatorch_autograd_boolean_state_reference PRIVATE "-Wl,--no-as-needed")
target_link_libraries(heptatorch_autograd_boolean_state_reference PRIVATE ${TORCH_LIBRARIES})
