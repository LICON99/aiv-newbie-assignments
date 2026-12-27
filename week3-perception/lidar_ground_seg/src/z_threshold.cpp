#include "lidar_ground_seg/z_threshold.hpp"

#include <cstddef>

namespace lidar_ground_seg
{

ZThreshold::ZThreshold(const ZThresholdParams & params)
: params_(params)
{
}

void ZThreshold::segment(const std::vector<Point> & points, std::vector<uint8_t> & is_ground)
{
  is_ground.assign(points.size(), 0);

  const float height = static_cast<float>(params_.height);
  for (std::size_t i = 0; i < points.size(); ++i) {
    if (points[i].z < height) {
      is_ground[i] = 1;
    }
  }
}

}  // namespace lidar_ground_seg
