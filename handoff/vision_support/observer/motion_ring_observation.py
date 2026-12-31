"""Separate rigid-motion consistency from stationary alignment acceptance.

Uses the existing detector's three quality-approved samples and 1.5px residual.
No scale fitting, image synthesis, stale coordinates, camera or serial ownership.
"""
from dataclasses import replace
import numpy as np


def rigid_residual(previous, current):
    a=np.asarray(previous,dtype=float);b=np.asarray(current,dtype=float)
    if a.shape!=(3,2) or b.shape!=(3,2) or not np.isfinite([a,b]).all():
        return float('inf')
    ac=a-a.mean(axis=0);bc=b-b.mean(axis=0)
    # Fixed left/middle/right identity; an endpoint reversal is not small ego motion.
    if np.dot(a[2]-a[0],b[2]-b[0])<=0:return float('inf')
    u,_,vt=np.linalg.svd(ac.T@bc)
    sign=np.eye(2);sign[1,1]=np.linalg.det(u@vt)
    aligned=ac@(u@sign@vt)
    return float(np.linalg.norm(aligned-bc,axis=1).max())


def moving_observation(detector,result):
    """Return a current-frame candidate; callers must publish validity=2, never 1."""
    samples=getattr(detector,'_samples',())
    config=getattr(detector,"ring_config",detector.config)
    if not result or not result.detected or len(samples)!=config.stable_frame_count:
        return None,None
    latest=samples[-1]
    if any(s['confidence']<config.minimum_confidence for s in samples):return None,None
    stacked=hasattr(detector,'ring_config')
    if not stacked and any(s['residual']>config.maximum_affine_residual or
           not config.perspective_ratio_range[0]<=s['perspective']<=config.perspective_ratio_range[1]
           for s in samples):return None,None
    residual=max(rigid_residual(s['centers'],latest['centers'])for s in samples)
    if residual>config.maximum_center_jitter_px:return None,residual
    if stacked:
        return replace(result,stable=False,centers_px=tuple(map(tuple,latest['centers'])),
                       middle_center_px=tuple(latest['centers'][1]),station_yaw_deg=float(latest['yaw']),
                       confidence=float(latest['confidence'])),residual
    return replace(result,stable=False,centers_px=tuple(map(tuple,latest['centers'])),
                   ellipses=latest['ellipses'],station_yaw_deg=float(latest['yaw']),
                   confidence=float(latest['confidence']),affine_residual=float(latest['residual']),
                   perspective_ratio=float(latest['perspective'])),residual
