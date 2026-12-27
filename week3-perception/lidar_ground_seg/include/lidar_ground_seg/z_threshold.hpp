#ifndef LIDAR_GROUND_SEG__Z_THRESHOLD_HPP_
#define LIDAR_GROUND_SEG__Z_THRESHOLD_HPP_

#include <cstddef>
#include <cstdint>
#include <vector>

#include "lidar_ground_seg/ground_segmenter.hpp"

namespace lidar_ground_seg
{

/// z-threshold의 파라미터.
struct ZThresholdParams
{
  /// 이 높이보다 낮은 점을 지면으로 본다 [m]. 센서 좌표계 기준이다.
  double height = -0.60;
};

/// 예시 알고리즘: 높이가 기준값보다 낮은 점을 지면으로 판정한다.
class ZThreshold : public GroundSegmenter
{
public:
  explicit ZThreshold(const ZThresholdParams & params);

  void segment(const std::vector<Point> & points, std::vector<uint8_t> & is_ground) override;

private:
  ZThresholdParams params_;
};

}  // namespace lidar_ground_seg

#endif  // LIDAR_GROUND_SEG__Z_THRESHOLD_HPP_
