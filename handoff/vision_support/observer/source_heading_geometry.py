"""Raw-material heading from rectified ring centres at the fixed pickup pose."""

from collections import deque
from math import atan2, degrees, dist, hypot, isfinite
from statistics import median

import numpy as np


class PickupHeadingWindow:
    """Collect three fresh still frames with all rings in the existing pickup boxes."""

    def __init__(self, calibration, motion):
        self.calibration = calibration
        self.max_speed = float(motion['near_stop_speed_px_s'])
        self.min_interval = float(motion['minimum_frame_interval_s'])
        self.max_interval = float(motion['maximum_frame_interval_s'])
        self.context = None
        self.window = deque(maxlen=3)
        self.reference_edge = None
        if calibration is not None and 'reference_centers_px' in calibration:
            left, right, lower = project(calibration['ring_image_to_plane'],
                                         calibration['reference_centers_px'])
            normal = (left+right)/2-lower
            self.reference_edge = ((0., 0.), (normal[1], -normal[0]))
            signed_pickup_heading(left, right, lower, *self.reference_edge)

    def push(self, context, image, detection, stamp):
        if context != self.context:
            self.context = context
            self.window.clear()
        if self.calibration is None or not detection.get('calibrated'):
            self.window.clear()
            return None

        slots = detection.get('slot_colors', ())
        rings = detection.get('regions', ())
        if len(slots) != 3 or len(rings) != 3 or 0 in slots or len(set(slots)) != 3:
            self.window.clear()
            return None
        by_color = {ring['color_id']: (ring['center_x_px'], ring['center_y_px']) for ring in rings}
        if set(by_color) != set(slots):
            self.window.clear()
            return None
        positions = tuple(by_color[color] for color in slots)
        if not isfinite(stamp) or not all(isfinite(v) for p in positions for v in p):
            self.window.clear()
            return None
        if self.window:
            previous, previous_stamp, _ = self.window[-1]
            elapsed = stamp-previous_stamp
            if not self.min_interval <= elapsed <= self.max_interval:
                self.window.clear()
                return None
            if any(dist(old, new) > self.max_speed*elapsed for old, new in zip(previous, positions)):
                self.window.clear()
        try:
            ring_plane = project(self.calibration['ring_image_to_plane'], positions)
            edge_plane = self.reference_edge
            if edge_plane is None:
                from ring_row_alignment import vehicle_edge_angle
                edge = vehicle_edge_angle(image, self.calibration['vehicle_edge_roi_xyxy'])
                edge_plane = project(self.calibration['edge_image_to_plane'], edge['segment'])
            angle = signed_pickup_heading(*ring_plane, *edge_plane)
        except (KeyError, TypeError, ValueError, np.linalg.LinAlgError):
            self.window.clear()
            return None
        self.window.append((positions, stamp, angle))
        if len(self.window) < self.window.maxlen:
            return None
        return median(angle + (entry[2]-angle+90.0)%180.0-90.0 for entry in self.window)


def project(homography, points):
    matrix = np.asarray(homography, dtype=float)
    if matrix.shape != (3, 3) or not np.isfinite(matrix).all():
        raise ValueError('Invalid calibrated projection')
    rays = (matrix @ np.c_[points, np.ones(len(points))].T).T
    if (abs(rays[:, 2]) <= np.finfo(float).eps).any():
        raise ValueError('Point outside calibrated plane')
    return rays[:, :2]/rays[:, 2, None]


def signed_pickup_heading(left, right, lower, vehicle_edge_start, vehicle_edge_end):
    """Return the signed CCW turn in a common right-handed plane, in degrees."""
    points = (left, right, lower, vehicle_edge_start, vehicle_edge_end)
    if not all(len(point) == 2 and all(isfinite(v) for v in point) for point in points):
        raise ValueError("finite planar points required")

    base = (right[0] - left[0], right[1] - left[1])
    median = ((left[0] + right[0]) / 2 - lower[0],
              (left[1] + right[1]) / 2 - lower[1])
    edge = (vehicle_edge_end[0] - vehicle_edge_start[0],
            vehicle_edge_end[1] - vehicle_edge_start[1])
    if not hypot(*edge) or not hypot(*base) or base[0]*median[1] == base[1]*median[0]:
        raise ValueError("nondegenerate triangle and body edge required")

    normal = (-edge[1], edge[0])
    cross = normal[0]*median[1] - normal[1]*median[0]
    dot = normal[0]*median[0] + normal[1]*median[1]
    return (degrees(atan2(cross, dot)) + 90.0) % 180.0 - 90.0
