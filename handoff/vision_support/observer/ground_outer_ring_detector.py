"""Three independently measured ground outer rings; no camera, UART or motion API.

Seeds use CYQM contour ellipses. Each output center comes from its own outer
edge/sector-supported fit, borrowing CYQM's _outer_ring_from_edges. Inner
contour counts and diameter bands are not an outer-ring quality measure.
"""
from collections import deque
from itertools import combinations
from types import SimpleNamespace
import math
import time
import cv2
import numpy as np
from ring_station_detector import RingStationDetection, _extract_observations
from stacked_ring_detector import ellipse_shape_matrix


MINIMUM_EDGE_COVERAGE = 0.28
MINIMUM_ANGULAR_SECTOR_FRACTION = 10 / 12


def _fit_outer_ring(edges, candidate, edge_coverage, sector_coverage):
    """从同心结构向外找圆周；分散的虚线段也必须覆盖多数角度分区。"""
    ellipse = (tuple(candidate.center), candidate.ellipse.axes, candidate.ellipse.angle_deg)
    center, axes, angle = ellipse
    theta = math.radians(angle)
    rotation = np.array(((math.cos(theta), -math.sin(theta)),
                         (math.sin(theta), math.cos(theta))))
    angles = np.linspace(0, 2 * math.pi, 360, endpoint=False)
    vectors = np.column_stack((np.cos(angles), np.sin(angles)))
    vectors = (vectors * (np.asarray(axes) / 2)) @ rotation.T
    # 起始轮廓可能是内圈；向外扫描可找回被findContours拆开的虚线最外圈。
    scales = np.arange(0.96, 1.56, 1.0 / max(axes))
    points = np.asarray(center) + scales[:, None, None] * vectors[None, :, :]
    pixels = np.rint(points).astype(int)
    valid = ((pixels[:, :, 0] >= 0) & (pixels[:, :, 0] < edges.shape[1]) &
             (pixels[:, :, 1] >= 0) & (pixels[:, :, 1] < edges.shape[0]))
    hits = np.zeros(valid.shape, dtype=bool)
    hits[valid] = edges[pixels[:, :, 1][valid], pixels[:, :, 0][valid]] != 0
    coverage = hits.mean(axis=1)
    sectors = hits.reshape(len(scales), 12, 30).any(axis=2).mean(axis=1)
    reliable = np.flatnonzero((coverage >= edge_coverage) & (sectors >= sector_coverage) & valid.all(axis=1))
    if not (len(reliable) > 0):
        raise ValueError("最外圈支持不足，请露出完整外圈")
    # 从最外侧连续峰中取支持最高的位置，避免把线宽的外缘噪点当新圆。
    groups = np.split(reliable, np.where(np.diff(reliable) > 3)[0] + 1)
    outer_group = groups[-1]
    index = outer_group[np.argmax(coverage[outer_group])]
    nearby = np.abs(scales - scales[index]) * max(axes) / 2 <= 1.5
    selected = points[nearby][hits[nearby]].astype(np.float32)
    if not (len(selected) >= 30):
        raise ValueError("最外圈点数不足")
    fitted = cv2.fitEllipse(selected.reshape(-1, 1, 2))
    fitted_center, fitted_axes, _ = fitted
    if not (np.linalg.norm(np.asarray(fitted_center) - center) <= max(2.0, min(axes) * 0.02)):
        raise ValueError("外圈与同心轮廓不一致")
    if not (min(fitted_axes) / max(fitted_axes) >= 0.75):
        raise ValueError("透视变形过大，请调整视角")
    # 使用椭圆方程检查亚像素拟合残差，不能仅按轮廓大小决定外圈。
    inverse = np.linalg.inv(ellipse_shape_matrix(fitted))
    delta = selected - fitted_center
    radial = np.sqrt(np.einsum('ni,ij,nj->n', delta, inverse, delta))
    if not (float(np.median(np.abs(radial - 1))) <= 0.035):
        raise ValueError("外圈拟合残差过大")
    return fitted, float(coverage[index])


class GroundOuterRingDetector:
    def __init__(self, config):
        self.config = config
        self.reset()

    def reset(self):
        self._samples = deque(maxlen=self.config.stable_frame_count)
        self._roi = None
        self._roi_failures = 0
        self.last_quality = {}

    def _raw(self, image):
        config = self.config
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 1.2),
                          config.canny_low, config.canny_high)
        observations = [x for x in _extract_observations(image, config)
                        if min(x.axes) >= 40 and min(x.axes) / max(x.axes) >= .75]
        groups = []
        for observation in sorted(observations, key=lambda x: x.major_axis, reverse=True):
            group = next((g for g in groups if np.linalg.norm(
                g[0].center - observation.center) <= config.center_cluster_radius_px), None)
            if group is None:
                groups.append([observation])
            else:
                group.append(observation)
        candidates = []
        for group in sorted(groups, key=len, reverse=True)[:24]:
            found = []
            for seed in group[:3]:
                try:
                    ellipse, support = _fit_outer_ring(
                        edges, SimpleNamespace(center=seed.center, ellipse=seed),
                        MINIMUM_EDGE_COVERAGE, MINIMUM_ANGULAR_SECTOR_FRACTION)
                    found.append(dict(center=np.asarray(ellipse[0]),
                                      ellipse=ellipse, support=float(support)))
                except (ValueError, np.linalg.LinAlgError, cv2.error):
                    pass
            if found:
                candidates.append(max(found, key=lambda c: max(c['ellipse'][1])))
        best = None
        for triple in combinations(candidates, 3):
            ordered = sorted(triple, key=lambda c: c['center'][0],
                             reverse=config.ring1_side == 'right')
            points = np.asarray([c['center'] for c in ordered])
            line = points[2] - points[0]
            span = float(np.linalg.norm(line))
            if span < image.shape[1] * config.min_station_span_ratio:
                continue
            direction = line / span
            spacings = np.linalg.norm(np.diff(points, axis=0), axis=1)
            if min(spacings) <= 0:
                continue
            perspective = float(spacings[0] / spacings[1])
            offset = points[1] - points[0]
            collinearity = abs(float(line[0]*offset[1] - line[1]*offset[0])) / span**2
            if not (config.perspective_ratio_range[0] <= perspective <=
                    config.perspective_ratio_range[1]):
                continue
            if collinearity > config.max_collinearity_error_ratio:
                continue
            expected = np.array([spacings[0], spacings.mean(), spacings[1]]) * (
                config.outer_diameter_mm / config.center_spacing_mm)
            measured = np.asarray([2*math.sqrt(float(direction @
                ellipse_shape_matrix(c['ellipse']) @ direction)) for c in ordered])
            diameter_ratios = measured / expected
            # Ground ring nominal95 / spacing150 distinguishes it from a50mm
            # material face. This is a geometry rejection, not a metric license.
            if np.any(np.abs(diameter_ratios - 1) > .15):
                continue
            q = ellipse_shape_matrix(ordered[1]['ellipse']) / (
                config.outer_diameter_mm * .5)**2 - np.outer(
                    line / (2*config.center_spacing_mm), line / (2*config.center_spacing_mm))
            eigenvalues = np.linalg.eigvalsh((q + q.T) * .5)
            residual = abs(float(eigenvalues[0])) / max(float(eigenvalues[-1]), 1e-9)
            if residual > config.maximum_affine_residual:
                continue
            support = min(c['support'] for c in ordered)
            score = float(np.max(np.abs(diameter_ratios-1))) + collinearity - support*.05
            if best is None or score < best[0]:
                best = (score, ordered, dict(
                    outer_edge_support=[c['support'] for c in ordered],
                    diameter_ratios=diameter_ratios.tolist(),
                    perspective_ratio=perspective, collinearity=collinearity,
                    affine_residual=residual))
        return best

    def detect(self, frame):
        started = time.perf_counter()
        if frame is None or frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError('Ground outer rings require a BGR image')
        roi = self._roi
        scope = 'outer_full'
        if roi is not None:
            x0, y0, x1, y1 = roi
            raw = self._raw(frame[y0:y1, x0:x1])
            scope = 'outer_roi'
            if raw is None:
                self._roi_failures += 1
                if self._roi_failures >= self.config.roi_fallback_after_failures:
                    self._roi_failures = 0
                    raw = self._raw(frame)
                    roi = None
                    scope = 'outer_full_fallback'
            else:
                self._roi_failures = 0
        else:
            raw = self._raw(frame)
        if raw is None:
            self._samples.clear()
            self.last_quality = dict(accepted=False, reason='missing_three_supported_ground_outer_rings')
            return RingStationDetection(processing_ms=(time.perf_counter()-started)*1000,
                                        detection_scope=scope,
                                        detail='三个独立地面最外环支持不足')
        _, ordered, quality = raw
        if roi is not None:
            offset = np.array(roi[:2])
            for item in ordered:
                item['center'] = item['center'] + offset
                item['ellipse'] = (tuple(item['center']), *item['ellipse'][1:])
        centers = np.asarray([item['center'] for item in ordered])
        radii = np.asarray([max(item['ellipse'][1])*.5 for item in ordered])
        margin = self.config.roi_margin_px
        lo = np.floor(np.min(centers-radii[:, None], axis=0)-margin).astype(int)
        hi = np.ceil(np.max(centers+radii[:, None], axis=0)+margin).astype(int)
        self._roi = (max(0, int(lo[0])), max(0, int(lo[1])),
                     min(frame.shape[1], int(hi[0])), min(frame.shape[0], int(hi[1])))
        self._samples.append(centers)
        median = np.median(np.asarray(self._samples), axis=0)
        jitter = float(np.max(np.linalg.norm(np.asarray(self._samples)-median, axis=2)))
        stable = (len(self._samples) == self.config.stable_frame_count and
                  jitter <= self.config.maximum_center_jitter_px)
        line = median[2]-median[0]
        yaw = math.degrees(math.atan2(float(line[1]), float(line[0])))
        self.last_quality = dict(quality, accepted=True, center_source='three_independent_ground_outer_ellipses',
                                 stable_frames=len(self._samples), maximum_center_jitter_px=jitter,
                                 minimum_edge_coverage=MINIMUM_EDGE_COVERAGE,
                                 minimum_angular_sector_fraction=MINIMUM_ANGULAR_SECTOR_FRACTION,
                                 maximum_normalized_fit_residual=.035)
        return RingStationDetection(detected=True, stable=stable,
            confidence=min(quality['outer_edge_support']),
            centers_px=tuple(map(tuple, median)),
            ellipses=tuple(item['ellipse'] for item in ordered), station_yaw_deg=yaw,
            affine_residual=quality['affine_residual'],
            perspective_ratio=quality['perspective_ratio'],
            processing_ms=(time.perf_counter()-started)*1000, detection_scope=scope,
            detail='独立地面最外环稳定' if stable else '等待独立地面最外环连续稳定')
