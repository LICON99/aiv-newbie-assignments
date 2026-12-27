#ifndef LIDAR_GROUND_SEG__GROUND_SEGMENTER_HPP_
#define LIDAR_GROUND_SEG__GROUND_SEGMENTER_HPP_

#include <cstddef>
#include <cstdint>
#include <vector>

namespace lidar_ground_seg
{

/// 점 하나의 좌표 [m]. 좌표계는 입력 토픽의 frame_id를 그대로 따른다.
struct Point
{
  float x;
  float y;
  float z;
};

/// 지면 제거 알고리즘의 공통 인터페이스.
///
/// 모든 알고리즘은 이 클래스를 상속하고 segment()를 구현한다.
/// 이 파일과 알고리즘 파일은 ROS 헤더를 include하지 않는다.
class GroundSegmenter
{
public:
  virtual ~GroundSegmenter() = default;

  /// 한 프레임의 점을 지면과 비지면으로 나눈다.
  ///
  /// @param points     입력 점. 순서는 입력 메시지의 점 순서와 같다.
  /// @param is_ground  출력. points와 같은 길이로 채운다.
  ///                   is_ground[i]가 1이면 points[i]는 지면, 0이면 비지면이다.
  virtual void segment(const std::vector<Point> & points, std::vector<uint8_t> & is_ground) = 0;
};

}  // namespace lidar_ground_seg

#endif  // LIDAR_GROUND_SEG__GROUND_SEGMENTER_HPP_
