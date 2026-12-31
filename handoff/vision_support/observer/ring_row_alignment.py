"""CYQM original R detector + measured vehicle response; no hardware ownership."""
from pathlib import Path
import hashlib
import json
import math
import numpy as np
from stage3 import Pipeline, RingStationDetector, angle_error_in_plane, matrix


class RingRowPipeline:
    def __init__(self, config, size, trial_reuse_rough_profile=False):
        self.base=Pipeline(config,size)
        self.profile=self.base.profile
        self.size=size
        self.path=Path(config)
        self.digest=hashlib.sha256(self.path.read_bytes()).hexdigest()
        # VISION_STATION_V42: same calibrated geometry and static stability.
        from dataclasses import replace
        from stacked_ring_detector import StackedRingDetector
        self.base.ring=replace(self.base.ring,maximum_angle_error_deg=1.0)
        self.ring_detector=RingStationDetector(self.base.ring)
        self.stack_detector=StackedRingDetector(self.base.stack,self.base.ring)
        self.stack_detector.set_camera_geometry(self.base.signature)
        self.detector=self.ring_detector
        self.ground_outer_rings=False
        c=self.profile['ring_row_alignment']
        self.response=matrix(c['response_pixel_per_right_forward_ccw'],(3,3))
        self.planar=matrix(self.response[:2,:2],(2,2))
        self.affine=matrix(c['nominal_image_to_station_affine'],(2,2))
        self.target=np.asarray(c['target_center_px'],dtype=float)
        if self.target.shape!=(2,) or not np.isfinite(self.target).all():
            raise ValueError('Need finite target center')
        self.target_yaw=float(c['target_row_yaw_deg'])
        if not math.isfinite(self.target_yaw):
            raise ValueError('Need finite reference yaw for diagnostics')
        self.evidence=c
        self.trial_reuse_rough_profile=bool(trial_reuse_rough_profile)
        self.alignment_reuse_unverified=(
            self.trial_reuse_rough_profile
            and str(c.get('measurement_scope','')).startswith('Rough-station seed values')
            and self.profile.get('calibration_verified') is False
            and c.get('target_confirmed_by_user') is False
            and c.get('response_measured_on_vehicle') is False)
        self.ground_outer_rings=False

    def select_ground_outer_rings(self, enabled):
        # VS1 mode4 (stack): middle circle XY plus real long-edge yaw.
        enabled=bool(enabled)
        if enabled!=self.ground_outer_rings:
            self.ring_detector.reset();self.stack_detector.reset()
        self.ground_outer_rings=enabled
        self.detector=self.stack_detector if enabled else self.ring_detector


    def verified(self):
        # Engineering command response is separate from physical calibration.
        return False

    def alignment_ready(self):
        c=self.evidence
        verified_response=(c.get('target_confirmed_by_user') is True
                           and c.get('response_measured_on_vehicle') is True)
        return (hashlib.sha256(self.path.read_bytes()).hexdigest()==self.digest
                and c.get('enabled') is True
                and (verified_response or self.alignment_reuse_unverified)
                and self.profile['camera']['width']==self.size[0]
                and self.profile['camera']['height']==self.size[1])

    def detect(self, raw):
        corrected=self.base.corrected(raw)
        return corrected,self.detector.detect(corrected)

    def measured_motion(self, result):
        # Same R outputs as upstream main.send_ring_if_ready: center[1], row yaw.
        pixel=np.asarray(result.centers_px[1])-self.target
        yaw=angle_error_in_plane(self.affine,float(result.station_yaw_deg),self.target_yaw)
        metric=self.affine@pixel
        planar=-np.linalg.solve(self.planar,pixel)
        motion=(float(planar[0]),float(planar[1]),0.0)
        return motion,(float(np.linalg.norm(metric)),float(yaw))
