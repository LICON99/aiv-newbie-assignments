cmake_minimum_required(VERSION 3.8)
project(lidar_ground_seg)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(sensor_msgs REQUIRED)

# 1) 알고리즘 라이브러리: ROS에 의존하지 않는다.
#    알고리즘을 추가하면 그 .cpp 파일을 아래 목록에 넣는다.
add_library(ground_segmenters SHARED
  src/z_threshold.cpp
)
target_include_directories(ground_segmenters PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
)

# 2) 노드 라이브러리: 컴포넌트로 등록되어 컨테이너에 올라간다.
add_library(ground_seg_component SHARED
  src/ground_seg_node.cpp
)
target_link_libraries(ground_seg_component ground_segmenters)
ament_target_dependencies(ground_seg_component rclcpp rclcpp_components sensor_msgs)

# 컴포넌트 등록. EXECUTABLE을 주면 `ros2 run`으로 단독 실행할 수도 있다.
rclcpp_components_register_node(ground_seg_component
  PLUGIN "lidar_ground_seg::GroundSegNode"
  EXECUTABLE ground_seg_node
)

install(TARGETS ground_segmenters ground_seg_component
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin
)
install(DIRECTORY include/ DESTINATION include)
install(DIRECTORY config launch DESTINATION share/${PROJECT_NAME})
# 결과를 저장하고 그래프로 그리는 스크립트. `ros2 run lidar_ground_seg save_frame.py` 로 실행한다.
install(PROGRAMS scripts/save_frame.py scripts/plot_frame.py DESTINATION lib/${PROJECT_NAME})

ament_package()
