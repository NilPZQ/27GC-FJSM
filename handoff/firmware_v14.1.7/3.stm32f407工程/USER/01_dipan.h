#ifndef SITE_DIPAN_H
/* 防止头文件重复展开，保留宏名。 */
#define SITE_DIPAN_H
/* 1 未触屏且未录图时，PC13 直接按无障碍场地出发。0 恢复必须先提交地图。
 * 有障碍务必先录图并确认，等待规划完成再按键。此开关不检测障碍。 */
/* 1 允许未触屏且未录图时按 PC13 按空场发车，0 要求先提交地图。不会探测障碍。 */
#define SITE_KEY_EMPTY_MAP 1U
/* V13.2.6 比赛参数。车体中心绝对毫米，0° 朝 +X，90° 朝 +Y。
 * +X 从启停区2指向区1，+Y 从区2指向粗加工。停车点不要跨格。
 * 原料 14、粗加工 10、暂存 22。扫码线还受障碍选线影响。 */
/* 启停区 1 初始中心 X 坐标，mm。加 5 就沿场地 区 2 指向区 1 方向移动目标 5 mm，保持原格。 */
#define FIELD_START1_X_MM 2250.0f
/* 启停区 1 初始中心 Y 坐标，mm。加 5 就沿场地 区 2 指向粗加工 方向移动目标 5 mm，保持原格。 */
#define FIELD_START1_Y_MM 150.0f
/* 启停区 2 初始中心 X 坐标，mm。加 5 就沿场地 区 2 指向区 1 方向移动目标 5 mm，保持原格。 */
#define FIELD_START2_X_MM 150.0f
/* 启停区 2 初始中心 Y 坐标，mm。加 5 就沿场地 区 2 指向粗加工 方向移动目标 5 mm，保持原格。 */
#define FIELD_START2_Y_MM 150.0f
/* 仅回区使用。车体中心绝对坐标 mm，发车和扫码仍用上面的 START。
 * 默认 180° 时外边界余量 X 28.5、Y 43.5 mm，车身向内跨启停区线 11.5 mm。 */
/* 区 1 回程 X，减小向场内移动。 */
#define FIELD_RETURN1_X_MM 2230.0f
/* 区 1 回程 Y，增大远离地图 Y=0 边。 */
#define FIELD_RETURN1_Y_MM 170.0f
/* 区 2 回程 X，增大向场内移动。 */
#define FIELD_RETURN2_X_MM 170.0f
/* 区 2 回程 Y，增大远离地图 Y=0 边。 */
#define FIELD_RETURN2_Y_MM 170.0f
/* 原料区停车中心 X 坐标，mm。加 5 就沿场地 区 2 指向区 1 方向移动目标 5 mm，保持原格。 */
#define FIELD_RAW_X_MM 2080.0f
/* 原料区停车中心 Y 坐标，mm。加 5 就沿场地 区 2 指向粗加工 方向移动目标 5 mm，保持原格。 */
#define FIELD_RAW_Y_MM 1220.0f
/* 粗加工区停车中心 X 坐标，mm。加 5 就沿场地 区 2 指向区 1 方向移动目标 5 mm，保持原格。 */
#define FIELD_COARSE_X_MM 340.0f
/* 粗加工区停车中心 Y 坐标，mm。加 5 就沿场地 区 2 指向粗加工 方向移动目标 5 mm，保持原格。 */
#define FIELD_COARSE_Y_MM 1200.0f
/* 暂存区停车中心 X 坐标，mm。加 5 就沿场地 区 2 指向区 1 方向移动目标 5 mm，保持原格。 */
#define FIELD_STORAGE_X_MM 1150.0f
/* 暂存区停车中心 Y 坐标，mm。加 5 就沿场地 区 2 指向粗加工 方向移动目标 5 mm，保持原格。 */
#define FIELD_STORAGE_Y_MM 2045.5f
/* 首段前移距离，cm。15 对应 150 mm，加 1 使下方扫码 Y 增加 10 mm。 */
#define VEHICLE_STAGE1_FORWARD_CM 15.0f
/* 扫码 X 取两起点横坐标的中点，mm。跟随起点参数自动计算。 */
#define FIELD_SCAN_X_MM ((FIELD_START1_X_MM+FIELD_START2_X_MM)*0.5f)
/* 扫码 Y 由起点 Y 加首段前移量得到，mm。乘 10 完成厘米到毫米换算。 */
#define FIELD_SCAN_Y_MM (FIELD_START1_Y_MM+VEHICLE_STAGE1_FORWARD_CM*10.0f)
/* 车身前后外廓，mm。参与转向净空校验，按实际最长处测量。 */
#define VEHICLE_BODY_LENGTH_MM 283.0f
/* 车身左右外廓，mm。与轮距不同，不能缩小数值来绕开避障。 */
#define VEHICLE_BODY_WIDTH_MM 253.0f
/* 平移参考上限 mm/s、加速度 mm/s²、加加速度 mm/s³。方向曲线和轮速仍限幅。 */
/* 前进和后退直线速度上限，mm/s。1600 对应 160 cm/s，实际还受轮速限制。 */
#define VEHICLE_STRAIGHT_LONGITUDINAL_MM_S 1600.0f
/* 左右横移直线速度上限，mm/s。横移打滑时优先降低此项再复测。 */
#define VEHICLE_STRAIGHT_LATERAL_MM_S 1400.0f
/* 符合长直线条件时的速度参考，mm/s。短段达不到此值属于正常情况。 */
#define LONG_LINE_SPEED 1700.0f
/* 长直线判定距离，mm。增大后更少路段使用长直线速度。 */
#define LONG_LINE_MIN_MM 780.0f
/* 平移加速度上限，mm/s²。增大使速度变化更快，载物时注意滑移。 */
#define REF_ACCEL 2500.0f
/* 加加速度上限，mm/s³。减小会让加减速过渡更缓，可能增加时间。 */
#define REF_JERK 12000.0f
/* 原扫码公共参考，mm/s。弯道贯穿仍沿用 400，实际受曲率和底盘限幅影响。 */
#define ZONE2_QR_SPEED_MM_S 400.0f
/* 仅直线同向扫码。1 在扫码点停稳且有有效码后再走，0 恢复直线贯穿。弯道和折返不变。 */
#define ZONE2_QR_STRAIGHT_STOP 1U
/* 只有上面开关为 0 才使用直线贯穿速度，单位 mm/s。250 对应 25 cm/s。 */
#define ZONE2_QR_STRAIGHT_SPEED_MM_S 250.0f
/* 观察预备距离 mm、像素纠偏比例与速度上限 mm/s，保持原有效帧判据。 */
/* 离目标还有多少 mm 开始准备工位。数值越大准备越早，不代表允许抓取。 */
#define VEHICLE_STATION_PREPARE_DISTANCE_MM 600.0f
/* 原料像素纠偏比例，无单位。越大单次修正越强，反复越过中心时检查此值。 */
#define VEHICLE_SOURCE_PIXEL_GAIN 0.54f
/* 色环像素纠偏比例，无单位。作用于环位纠偏，过大会增加来回调整。 */
#define SITE_RING_GAIN .68f
/* 视觉纠偏速度上限，mm/s。仅用于微调，过快可能产生过冲。 */
#define SITE_PIXEL_SPEED 55.0f
/* 前进、后退、左移、右移的加速与减速平滑时长，单位秒。 */
/* 前进平滑时间，第一项加速、第二项减速，单位秒。增大相应时间使变化更缓。 */
#define SITE_FORWARD_BLEND .24f,.32f
/* 后退平滑时间，第一项加速、第二项减速，单位秒。增大相应时间使变化更缓。 */
#define SITE_BACK_BLEND .24f,.40f
/* 左移平滑时间，第一项加速、第二项减速，单位秒。增大相应时间使变化更缓。 */
#define SITE_LEFT_BLEND .48f,.40f
/* 右移平滑时间，第一项加速、第二项减速，单位秒。增大相应时间使变化更缓。 */
#define SITE_RIGHT_BLEND .40f,.32f
/* 视觉时效 ms，原图千分之一像素 mpx。保留原门限，改动须重新核验。 */
/* 主控接受视觉反馈的帧龄上限，ms。数值增大可能采用更旧信息，保留原判据。 */
#define APP_ZONE2_XY_VISION_AGE_MS 500U
/* 通用图像位置容差，千分之一像素。10000 即 10 像素，增大会放宽对准。 */
#define APP_ZONE2_XY_TOL_MPX 10000
/* 色环粗调容差，千分之一像素。15000 即 15 像素，控制粗调阶段。 */
#define APP_ZONE2_RING_COARSE_XY_TOL_MPX 15000
/* 色环精调容差，千分之一像素。10000 即 10 像素，控制最终对准。 */
#define APP_ZONE2_RING_FINE_XY_TOL_MPX 10000
/* 底盘运动学 mm，轮径、轮距、轴距。与车体外廓分开，改前先复测。 */
/* 车轮有效直径，mm。影响轮速与里程换算，先测量再改。 */
#define VEHICLE_WHEEL_DIAMETER_MM 77.0f
/* 左右轮中心间距，mm。影响转向运动学，按轮中心测量。 */
#define VEHICLE_TRACK_WIDTH_MM 212.0f
/* 前后轮中心间距，mm。与轮距共同影响旋转，不能用来修正单个工位。 */
#define VEHICLE_WHEELBASE_MM 206.0f
#endif
