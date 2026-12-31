"""135°候选的标定归属校验，不将同USB编号视为同镜头。"""
EXPECTED_PROFILE_ID = "generic_135_1920x1080_20261026_v1"

def validate_calibration_storage(storage):
    if storage.getNode('camera_profile_id').string() != EXPECTED_PROFILE_ID:
        raise RuntimeError('标定不属于当前135°profile，禁止沿用120°/DECXIN/原作者内参')
    flag = storage.getNode('calibrated')
    if flag.empty() or flag.real() != 1:
        raise RuntimeError('135°相机尚未完成内参标定')
    size = (int(storage.getNode('image_width').real()), int(storage.getNode('image_height').real()))
    if size != (1920, 1080):
        raise RuntimeError('135°标定分辨率不一致')
