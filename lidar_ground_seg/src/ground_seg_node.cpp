#include "lidar_ground_seg/ground_seg_node.hpp"

#include <chrono>
#include <cstring>
#include <functional>
#include <stdexcept>
#include <utility>

#include "rclcpp_components/register_node_macro.hpp"
#include "sensor_msgs/msg/point_field.hpp"

#include "lidar_ground_seg/z_threshold.hpp"

namespace lidar_ground_seg
{

namespace
{

/// 이름이 name인 float32 필드의 offset을 찾는다. 없으면 예외를 던진다.
uint32_t find_float32_offset(const sensor_msgs::msg::PointCloud2 & msg, const std::string & name)
{
  for (const auto & field : msg.fields) {
    if (field.name == name) {
      if (field.datatype != sensor_msgs::msg::PointField::FLOAT32) {
        throw std::runtime_error("field '" + name + "' is not float32");
      }
      return field.offset;
    }
  }
  throw std::runtime_error("field '" + name + "' not found");
}

}  // namespace

GroundSegNode::GroundSegNode(const rclcpp::NodeOptions & options)
: rclcpp::Node("ground_seg_node", options)
{
  const std::string algorithm = declare_parameter<std::string>("algorithm", "z_threshold");
  segmenter_ = make_segmenter(algorithm);

  // 센서 데이터용 QoS: Best Effort, Keep Last 5, Volatile.
  const rclcpp::QoS qos = rclcpp::SensorDataQoS();

  // 토픽 이름은 launch 파일에서 remap한다.
  //   points_in -> /velodyne_points
  //   nonground -> /lidar/nonground
  //   ground    -> /lidar/ground
  pub_nonground_ = create_publisher<sensor_msgs::msg::PointCloud2>("nonground", qos);
  pub_ground_ = create_publisher<sensor_msgs::msg::PointCloud2>("ground", qos);
  sub_points_ = create_subscription<sensor_msgs::msg::PointCloud2>(
    "points_in", qos, std::bind(&GroundSegNode::on_points, this, std::placeholders::_1));

  RCLCPP_INFO(get_logger(), "ground_seg_node started (algorithm: %s)", algorithm.c_str());
}

std::unique_ptr<GroundSegmenter> GroundSegNode::make_segmenter(const std::string & algorithm)
{
  if (algorithm == "z_threshold") {
    ZThresholdParams params;
    params.height = declare_parameter<double>("z_threshold.height", params.height);
    return std::make_unique<ZThreshold>(params);
  }

  // TODO(과제): RANSAC과 Patchwork++를 여기에 추가한다.
  //   1. include/lidar_ground_seg/ 와 src/ 에 GroundSegmenter를 상속한 클래스를 만든다.
  //   2. CMakeLists.txt 의 ground_segmenters 목록에 .cpp 파일을 넣는다.
  //   3. config/ground_seg_params.yaml 에 파라미터를 넣고, 아래처럼 declare_parameter로 읽는다.
  //
  // if (algorithm == "ransac") {
  //   RansacParams params;
  //   params.xxx = declare_parameter<double>("ransac.xxx", params.xxx);
  //   return std::make_unique<Ransac>(params);
  // }

  throw std::invalid_argument("unknown algorithm: " + algorithm);
}

void GroundSegNode::on_points(sensor_msgs::msg::PointCloud2::ConstSharedPtr msg)
{
  const auto t_start = std::chrono::steady_clock::now();

  // 1) 메시지에서 x, y, z만 꺼낸다.
  uint32_t off_x = 0, off_y = 0, off_z = 0;
  try {
    off_x = find_float32_offset(*msg, "x");
    off_y = find_float32_offset(*msg, "y");
    off_z = find_float32_offset(*msg, "z");
  } catch (const std::runtime_error & e) {
    RCLCPP_ERROR_THROTTLE(get_logger(), *get_clock(), 2000, "bad input cloud: %s", e.what());
    return;
  }

  const std::size_t num_points = static_cast<std::size_t>(msg->width) * msg->height;
  points_.resize(num_points);
  for (std::size_t i = 0; i < num_points; ++i) {
    const uint8_t * src = &msg->data[i * msg->point_step];
    std::memcpy(&points_[i].x, src + off_x, sizeof(float));
    std::memcpy(&points_[i].y, src + off_y, sizeof(float));
    std::memcpy(&points_[i].z, src + off_z, sizeof(float));
  }

  // 2) 알고리즘을 실행한다.
  segmenter_->segment(points_, is_ground_);
  if (is_ground_.size() != num_points) {
    RCLCPP_ERROR_THROTTLE(
      get_logger(), *get_clock(), 2000, "segment() returned %zu labels for %zu points",
      is_ground_.size(), num_points);
    return;
  }

  std::size_t num_ground = 0;
  for (const uint8_t g : is_ground_) {
    num_ground += (g != 0) ? 1 : 0;
  }

  // 3) 결과를 두 토픽으로 내보낸다.
  pub_nonground_->publish(extract(*msg, is_ground_, 0, num_points - num_ground));
  pub_ground_->publish(extract(*msg, is_ground_, 1, num_ground));

  // 4) 처리 시간을 남긴다. 1초에 한 번만 출력한다.
  const double elapsed_ms =
    std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t_start).count();
  RCLCPP_INFO_THROTTLE(
    get_logger(), *get_clock(), 1000, "points: %zu, ground: %zu, nonground: %zu, time: %.3f ms",
    num_points, num_ground, num_points - num_ground, elapsed_ms);
}

sensor_msgs::msg::PointCloud2::UniquePtr GroundSegNode::extract(
  const sensor_msgs::msg::PointCloud2 & input,
  const std::vector<uint8_t> & is_ground, uint8_t keep, std::size_t count) const
{
  auto output = std::make_unique<sensor_msgs::msg::PointCloud2>();

  // header와 필드 구성은 입력과 같게 둔다.
  output->header = input.header;
  output->fields = input.fields;
  output->is_bigendian = input.is_bigendian;
  output->point_step = input.point_step;
  output->is_dense = input.is_dense;

  // 점을 골라내면 줄과 칸의 구조가 사라지므로 한 줄짜리 점군으로 내보낸다.
  output->height = 1;
  output->width = static_cast<uint32_t>(count);
  output->row_step = output->point_step * output->width;
  output->data.resize(output->row_step);

  uint8_t * dst = output->data.data();
  for (std::size_t i = 0; i < is_ground.size(); ++i) {
    if ((is_ground[i] != 0) == (keep != 0)) {
      std::memcpy(dst, &input.data[i * input.point_step], input.point_step);
      dst += input.point_step;
    }
  }
  return output;
}

}  // namespace lidar_ground_seg

RCLCPP_COMPONENTS_REGISTER_NODE(lidar_ground_seg::GroundSegNode)
