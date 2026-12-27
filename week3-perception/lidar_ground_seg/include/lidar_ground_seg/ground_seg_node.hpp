#ifndef LIDAR_GROUND_SEG__GROUND_SEG_NODE_HPP_
#define LIDAR_GROUND_SEG__GROUND_SEG_NODE_HPP_

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/point_cloud2.hpp"

#include "lidar_ground_seg/ground_segmenter.hpp"

namespace lidar_ground_seg
{

/// 점군을 받아 알고리즘에 넘기고, 결과를 지면과 비지면 두 토픽으로 내보내는 노드.
///
/// 노드는 메시지 변환과 발행만 한다. 지면 판정은 GroundSegmenter가 한다.
class GroundSegNode : public rclcpp::Node
{
public:
  explicit GroundSegNode(const rclcpp::NodeOptions & options);

private:
  /// 파라미터 `algorithm`의 값에 맞는 알고리즘 객체를 만든다.
  std::unique_ptr<GroundSegmenter> make_segmenter(const std::string & algorithm);

  /// 입력 토픽의 콜백.
  void on_points(sensor_msgs::msg::PointCloud2::ConstSharedPtr msg);

  /// 입력 메시지에서 keep 값이 일치하는 점만 골라 새 메시지를 만든다.
  /// 필드 구성과 header는 입력과 같다.
  sensor_msgs::msg::PointCloud2::UniquePtr extract(
    const sensor_msgs::msg::PointCloud2 & input,
    const std::vector<uint8_t> & is_ground, uint8_t keep, std::size_t count) const;

  std::unique_ptr<GroundSegmenter> segmenter_;

  rclcpp::Subscription<sensor_msgs::msg::PointCloud2>::SharedPtr sub_points_;
  rclcpp::Publisher<sensor_msgs::msg::PointCloud2>::SharedPtr pub_nonground_;
  rclcpp::Publisher<sensor_msgs::msg::PointCloud2>::SharedPtr pub_ground_;

  // 콜백마다 다시 할당하지 않도록 멤버로 둔다.
  std::vector<Point> points_;
  std::vector<uint8_t> is_ground_;
};

}  // namespace lidar_ground_seg

#endif  // LIDAR_GROUND_SEG__GROUND_SEG_NODE_HPP_
