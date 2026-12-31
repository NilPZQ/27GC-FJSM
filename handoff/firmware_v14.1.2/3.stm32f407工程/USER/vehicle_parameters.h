#ifndef VEHICLE_PARAMETERS_H
/* 头文件保护，勿改。 */
#define VEHICLE_PARAMETERS_H
#include "01_dipan.h"
#include "02_jixiebi.h"
/* Legacy/trial tables below do not define the competition sequence. */
#ifndef VEHICLE_RADAR_SCAN_ENABLE
/* 雷达扫描开关，0 保留本版无雷达地图流程，不能据此判断实际有无障碍。 */
#define VEHICLE_RADAR_SCAN_ENABLE 0U /* 0: manual map + Pi A*, 1: radar + F407 A* */
#endif
#include <stdint.h>
/* 无雷达比赛模式编号。 */
#define VEHICLE_FIELD_MODE_NO_RADAR 0U
/* VM 校准模式编号，供台架使用。 */
#define VEHICLE_FIELD_MODE_VM_CALIBRATION 1U
/* 直线调试模式编号，供单项调试。 */
#define VEHICLE_FIELD_MODE_STRAIGHT_DEBUG 2U
/* 实际选择的模式，比赛保留无雷达分支。 */
#define VEHICLE_FIELD_MODE VEHICLE_FIELD_MODE_NO_RADAR
/* 160 速度试验总开关，0 关闭独立试跑。 */
#define VEHICLE_SPEED_TRIAL160_MODE 0U
/* 独立试跑方向编号，非比赛路线朝向。 */
#define VEHICLE_SPEED_TRIAL160_DIRECTION 0U
/* 仅准备试跑供电的开关，正常比赛关闭。 */
#define VEHICLE_SPEED_TRIAL160_VM_SETUP_ONLY 0U
/* 横移试验峰值档，比赛横移速度见 01。 */
#define VEHICLE_SPEED_TRIAL_LATERAL_PEAK120 1U
/* 左移试验柔和加速开关，影响起步。 */
#define VEHICLE_SPEED_TRIAL160_LEFT_SOFT_ACCEL 1U
/* 左移试验提前阻尼开关，影响减速。 */
#define VEHICLE_SPEED_TRIAL160_LEFT_EARLY_DAMPING 0U
/* 左移试验偏航前馈开关，改变方向补偿。 */
#define VEHICLE_SPEED_TRIAL160_LEFT_YAW_FEEDFORWARD 0U
/* 原料升降速度引用 02 的常用转速，RPM。 */
#define VEHICLE_SOURCE_LIFT_RPM VEHICLE_LIFT_RPM

/* v1.12.2: source extension only; Stage3 profiles stay unchanged. */

/* 原料伸缩加速度引用 02 通用值，RPM/s。 */
#define VEHICLE_SOURCE_EXTENSION_ACCEL_RPM_S VEHICLE_EXTENSION_ACCEL_RPM_S

/* 区 2 雷达两点校准测试。PC13 触发 ID 2 校准，成功后扫图一次，底盘原地待机。 */
//#define APP_ZONE2_RADAR_CALIBRATION_TEST 1U
/* 区 1 舵机单测。PC13 每按一次，在 500 µs 收拢和 2500 µs 端点命令之间切换。 */
//#define APP_ZONE1_RADAR_SERVO_TEST 1U
/* 区 1 步进测向。PC13 依次展开舵机、方向 0 走 32 半步、方向 1 回 32 半步、收拢舵机。展开后至少等 1 秒再试走。 */
//#define APP_ZONE1_RADAR_LIFT_TEST 1U
/* 区 1 正式发车放行。确认升降方向和 4000 半步行程后启用，PA1 低档可选区 1 跑八段，高档选区 2。 */
/* 区 1 雷达升降方向确认标记，硬件适配项。 */
#define APP_ZONE1_RADAR_LIFT_CONFIRMED 1U
/* 区 1 雷达下行方向位，按接线标定。 */
#define RADAR_ZONE1_DOWN_DIRECTION 0U
/* ================= 历史测试与基础配置。比赛优先改 01、02，旧 vehicle_drive 不控制自动八段 =================
 * 调参单位：底盘距离cm、平移cm/s；机械臂Z为旧3200脉冲/圈的虚拟脉冲，
 * 伸缩标定见 VEHICLE_EXTENSION_PULSES_PER_MM；DM/舵机为角度deg、DM速度deg/s。
 * 本文件是工程E调试输入，坐标、路径、夹持和负载须现场逐段验证。
 */
#ifndef VEHICLE_INTEGRATED_ENABLE
/* 整车集成代码开关，正常保留 1。 */
#define VEHICLE_INTEGRATED_ENABLE 1U
#endif
#ifndef VEHICLE_TEST_STAGE
/* 旧单段试验编号，比赛顺序去 03 配置。 */
#define VEHICLE_TEST_STAGE 1U       /* 1~8：本次只调哪一大步骤。 */
#endif
#ifndef VEHICLE_RUN_ALL
/* 旧动作表全段运行开关，勿用来切换手写路线。 */
#define VEHICLE_RUN_ALL 0U          /* 0单段；1从第1段连续执行八段。 */
#endif
#ifndef VEHICLE_REHEARSAL
/* 旧演练开关，0 关闭。 */
#define VEHICLE_REHEARSAL 0U        /* 八段现场分别通过后才设1，整场180秒。 */
#endif
#ifndef VEHICLE_SCAN_BYPASS
/* 旧试验扫码旁路开关，比赛首段仍按导航和任务码链路处理。 */
#define VEHICLE_SCAN_BYPASS 1U      /* 当前按用户要求跳过扫码；不伪造任务码/计数。 */
#endif
/* 旧单段超时，ms。120000 为 120 秒。 */
#define VEHICLE_STAGE_TIMEOUT_MS 120000U
/* 旧演练总时长，ms。180000 为 180 秒。 */
#define VEHICLE_REHEARSAL_MS 180000U

/* ---------- 上电停放：按键前DM/伸缩不自动运动 ---------- */
#ifndef STARTUP_GRIPPER_ANGLE_DEG
/* 启动夹爪目标角，度。取料夹紧请改 02。 */
#define STARTUP_GRIPPER_ANGLE_DEG 73.0f //上电角度
#endif
#ifndef STARTUP_CARRIER_ANGLE_DEG
/* 启动槽盘角，度。负值为特殊标记，不是槽位校准。 */
#define STARTUP_CARRIER_ANGLE_DEG (-1.0f) /* 未定=-1不输出；填0~270后生效。 */
#endif
/* 启动 4310 速度倍率，1 为原速。 */
#define STARTUP_DM_SPEED_SCALE 1.0f /* Reference300deg/s; no startup half-speed override. */
/* 伸缩：回零开启时，按键后先按既有30RPM参数回零，确认本次完成才建参考。
 * 首次TEST_ONLY=1只测试回零，结束撤VM且不运行DM/底盘；无自动写回零参数。
 * HOME_ENABLE=0才使用手工ZERO/VALID流程；手推/失电/故障会使参考失效。
 */
/* 用户已确认缩回挡块及30RPM回零可用；先单次回零，再执行启动准备。
 * 改速度需另核驱动菜单并验证；不自动写参数，不把普通106RPM当回零速度。 */
#ifndef STARTUP_EXTENSION_HOME_ENABLE
/* 启动伸缩回零使能，影响零点建立。 */
#define STARTUP_EXTENSION_HOME_ENABLE 1U
#endif
/* 首次仅测伸缩回零，不启动DM或底盘；实物确认后改0再联调。 */
#ifndef STARTUP_EXTENSION_HOME_TEST_ONLY
/* 启动伸缩回零测试分支，区别于下方整车单轴开关。 */
#define STARTUP_EXTENSION_HOME_TEST_ONLY 1U
#endif
/* 启动伸缩回零转速，RPM。回零档与取料分开。 */
#define STARTUP_EXTENSION_HOME_RPM 30U
/* 启动回零等待上限，ms。11000 为 11 秒。 */
#define STARTUP_EXTENSION_HOME_TIMEOUT_MS 11000U
/* 预设零点有效标志，不能代替真实回零。 */
#define STARTUP_EXTENSION_REFERENCE_VALID 0U
/* 伸缩静态零点，电机度。依赖参考有效标志。 */
#define STARTUP_EXTENSION_ZERO_DEG 0.0f
/* 伸出方向符号，反转会改变所有 X 换算。 */
#define STARTUP_EXTENSION_EXTEND_SIGN (1)
/* 旧启动伸缩目标，mm。比赛抓取点在 04。 */
#define STARTUP_EXTENSION_TARGET_MM 0.0f  /* 这里改按键后的固定伸出量，当前0~50粗标。 */

/* 启动伸缩运行档，RPM。回零另有低速档。 */
#define STARTUP_EXTENSION_RPM 220.0f /* 按键启动时的伸缩速度，可在上限内调低。 */
/* 进站观察准备距离：到程序导航终点的剩余距离，单位mm。
 * 原料/粗加工/暂存共用；触发距离见 01。
 * 伸缩与4310真实到位后接入新鲜视觉，不等待底盘零速；抓取仍须停车。 */

/* 原料进站准备距离引用 01，mm。 */
#define VEHICLE_SOURCE_PREPARE_DISTANCE_MM VEHICLE_STATION_PREPARE_DISTANCE_MM

/* 伸缩标定，虚拟脉冲/mm。影响所有 X 目标和反馈，局部偏差不要改此项。 */
#define VEHICLE_EXTENSION_PULSES_PER_MM 315.5f /* 2026-11-08 measured on hardware: 3306.4deg = 93mm -> 35.55 deg/mm; 35.55*3200/360=315.5. Short-stroke points (12/15mm) read 33 deg/mm but carry ~8% ruler error; the 93mm point wins. */
/* 旧路段间停留，ms。0 无额外停留。 */
#define VEHICLE_BETWEEN_LEGS_MS 0U /* 已有停车核验，去掉重复的诊断停顿。 */
/* 旧 X 轴加速度，RPM/s。比赛专用档见 02。 */
#define VEHICLE_X_ACCEL_RPM_S 45055U
/* 轮径/轮距/轴距为既有工程输入，非本次重新标定；常规现场先改逐段距离。 */



/* 升降机械顶部对应驱动角；未确认时禁止Z动作，不影响只调底盘路线。 */
/* 顶部预设参考有效标志，不能伪造回零成功。 */
#define VEHICLE_LIFT_REFERENCE_VALID 0U
/* 预设顶端电机角度，度。需真实标定。 */
#define VEHICLE_LIFT_TOP_DEG 0.0f
/* 升降向下的正负号，影响高度方向。 */
#define VEHICLE_LIFT_DOWN_SIGN 1
/* 旧升降目标上限，虚拟脉冲。比赛分工位另有范围检查。 */
#define VEHICLE_LIFT_MAX_TARGET_PULSES 26250.0f
/* v1.11 三个工位普通动作速度入口；不是电机实测转速，发包沿用现有乘10。
 * 伸缩：VEHICLE_EXTENSION_RPM；升降：VEHICLE_LIFT_RPM。
 * v1.13: extension wire acceleration=600RPM/s; fast-lift stays45055; homing unchanged.
 * 改这里后重建Integrated/Offline，不用Watch写业务参数。 */
/* 并行 X 轴加速度档，RPM/s。专用工位参数见 02。 */
#define VEHICLE_PARALLEL_X_ACCEL_RPM_S 6000U /* Legacy group/lift metadata; node6 always uses VEHICLE_EXTENSION_ACCEL_RPM_S. */
/* v1.11.1：仅原料区进站65mm观察准备恢复v1.10.2，不影响抓取循环速度。 */

/* 回升 CAN 指令速度上限，RPM。不是实际请求速度。 */
#define VEHICLE_LIFT_ASCENT_CAN_MAX_RPM 6500.0f /* Node 5 ascent transmit ceiling. */

/* 4310 通用角速度，度/秒。增大转得更快。 */
#define VEHICLE_DM_SPEED_DEG_S 300.0f /* 既有应用上限；逐行速度独立配置。 */
/* 4310 原始零点偏置，度。改变会影响多处角度。 */
#define VEHICLE_DM_ZERO_RAW_DEG (-0.010928F) /* 既有逻辑左零基准，非本轮机械零点证明。 */

/* 旧槽盘参考有效标志，不表示库存已确认。 */
#define VEHICLE_CARRIER_REFERENCE_VALID 0U /* 调好三槽角后再填1，不拿历史0度当当前对齐。 */
/* 旧槽 1 角度，度。比赛看 02 的 SITE_SLOT_1。 */
#define VEHICLE_CARRIER_SLOT1_DEG 0.0f
/* 旧槽 2 角度，度。比赛看 02 的 SITE_SLOT_2。 */
#define VEHICLE_CARRIER_SLOT2_DEG 120.0f
/* 旧槽 3 角度，度。比赛看 02 的 SITE_SLOT_3。 */
#define VEHICLE_CARRIER_SLOT3_DEG 240.0f

/* 旧原料转臂角，度。分位置调 04。 */
#define VEHICLE_SOURCE_ARM_DEG 180.0f
/* 旧原料下探脉冲，比赛用 04 的 mm。 */
#define VEHICLE_SOURCE_Z_PULSES 26250.0f
/* 旧车载盘深度脉冲，比赛取槽偏置在 02。 */
#define VEHICLE_CARRIER_Z_PULSES 7000.0f
/* 旧安全高度脉冲，0 代表顶部参考。 */
#define VEHICLE_SAFE_Z_PULSES 0.0f
/* 后续工位实测后在这里填；-1拒绝执行，不能套用原料区高度。 */
/* 旧粗加工下探脉冲，负值待示教，现用 05。 */
#define VEHICLE_COARSE_Z_PULSES (-1.0f)
/* 旧平放下探脉冲，负值待示教，现用 06。 */
#define VEHICLE_STORAGE_Z_PULSES (-1.0f)
/* 旧码垛下探脉冲，负值待示教，现用 06。 */
#define VEHICLE_STACK_Z_PULSES (-1.0f)
/* 工程运行范围与故障限值保留，普通调参不能用删除判断来绕过。 */
/* 旧单行行程下限，cm。 */
#define VEHICLE_MIN_ROUTE_CM 1.0f
/* 旧单行行程上限，cm。 */
#define VEHICLE_MAX_ROUTE_CM 210.0f
/* 旧试验平移速度上限，cm/s。扫码速度在 01。 */
#define VEHICLE_MAX_TRANSLATION_CM_S 20.0f
/* 通用轴计时，ms。0 不启用通用截止，色环和槽盘另有截止。 */
#define VEHICLE_AXIS_TIMEOUT_MS 0U /* 0保留动作总等待无限；通信/服务间隔及整段截止仍保留。 */
#ifndef VEHICLE_MATERIAL_OBSERVATION_REQUIRED
/* 物料观察要求，保留真实反馈要求。 */
#define VEHICLE_MATERIAL_OBSERVATION_REQUIRED 1U
#endif
/* 真实成功观察接口尚待视觉/执行反馈接入；0仅用于无物料路线调试，
 * 不能把0写成已完成夹持/载台库存/正确计数。正式自主不允许旁路。 */

typedef struct {uint32_t direction;float distance_cm,speed_cm_s;} VehicleDriveRow;
/* 方向：0前进、1左移、2右移、3后退；相对本段起始车头，当前不转底盘朝向。 */
/* 旧表前进，参数为 cm 和 cm/s。 */
#define VF(cm,speed) {0U,cm,speed}
/* 旧表向车体左侧平移，cm 和 cm/s。 */
#define VL(cm,speed) {1U,cm,speed}
/* 旧表向车体右侧平移，cm 和 cm/s。 */
#define VR(cm,speed) {2U,cm,speed}
/* 旧表后退，cm 和 cm/s。 */
#define VB(cm,speed) {3U,cm,speed}
/* 旧表停止标记，放在段尾。 */
#define VSTOP {0U,0.0f,0.0f}
#ifdef VEHICLE_PARAMETER_TABLES
static const VehicleDriveRow vehicle_drive[8][8]={
 /* 1 启停区1→扫码区：已经观察方向正确，距离/停车仍要量。 */
 {VF(15.0f,5.0f),VL(105.0f,10.0f),VSTOP},
 /* 2 扫码区→原料区：以下2~8是场地图推导候选，未实车验收。 */
 {VF(90.0f,10.0f),VR(96.0f,10.0f),VSTOP},
 /* 3 原料区→粗加工区 */
 {VL(192.0f,10.0f),VSTOP},
 /* 4 粗加工区→暂存区 */
 {VR(96.0f,10.0f),VF(96.0f,10.0f),VSTOP},
 /* 5 暂存区→原料区 */
 {VB(96.0f,10.0f),VR(96.0f,10.0f),VSTOP},
 /* 6 原料区→粗加工区 */
 {VL(192.0f,10.0f),VSTOP},
 /* 7 粗加工区→暂存区 */
 {VR(96.0f,10.0f),VF(96.0f,10.0f),VSTOP},
 /* 8 暂存区→本轮启停区（用户已确认）。区2仅镜像1/8段的最后接入横移。 */
 {VB(96.0f,10.0f),VB(90.0f,10.0f),VR(105.0f,10.0f),VB(15.0f,5.0f),VSTOP}
};
#endif

/* ---------- 各段机械臂动作：每一行都可改目标、速度和停留 ----------
 * opcode：0结束，1升降目标(虚拟脉冲)，2DM角度，3伸缩目标mm，
 * 4夹爪角度，5载盘角度，6停留ms，7原料→载台实物观察，
 * 8载台→工位放稳观察，9工位→载台观察。观察缺失时不记成功、不运输。
 * 舵机无独立速度命令，speed列填0；settle_ms只表示等待，不冒充反馈。
 * 下面使用三件循环：item=0/1/2自动选对应槽位；同批实例仍需任务反馈。
 */
typedef struct {uint32_t op;float target,speed;uint32_t settle_ms;} VehicleArmRow;
/* 旧动作序列结束标记。 */
#define VA_END {0U,0.0f,0.0f,0U}
/* 旧升降指令，目标虚拟脉冲、转速 RPM。 */
#define VA_Z(p,rpm) {1U,p,rpm,0U}
/* 旧转臂指令，目标度、角速度度/秒。 */
#define VA_DM(d,dps) {2U,d,dps,0U}
/* 旧伸缩指令，目标 mm、转速 RPM。 */
#define VA_EXT(mm,rpm) {3U,mm,rpm,0U}
/* 旧夹爪指令，目标角度和等待 ms。比赛保持看 02。 */
#define VA_GRIP(d,wait_ms) {4U,d,0.0f,wait_ms}
/* 旧槽位指令，按件选槽，参数为等待 ms。 */
#define VA_SLOT(wait_ms) {5U,-2.0f,0.0f,wait_ms} /* -2=本件槽位，其他数值为直接角。 */
/* 旧动作停留，单位 ms，不放进 03。 */
#define VA_WAIT(ms) {6U,0.0f,0.0f,ms}
/* 旧观察指令，编号 7 入槽、8 放稳、9 回取。 */
#define VA_OBSERVE(kind) {kind,0.0f,0.0f,0U}
#ifdef VEHICLE_PARAMETER_TABLES
static const uint32_t vehicle_arm_enable[8]={0U,1U,1U,1U,1U,1U,1U,0U};
#endif
#ifdef VEHICLE_PARAMETER_TABLES
static const uint32_t vehicle_arm_repeat[8]={1U,3U,3U,3U,3U,3U,3U,1U};
#endif
#ifdef VEHICLE_PARAMETER_TABLES
static const VehicleArmRow vehicle_arm_rows[8][32]={
 /* 第1段只调底盘；4310/伸缩并行准备由公共启动流程完成。 */
 {VA_END},
 /* 第2段：原料取一件→放对应车载槽→空爪安全高度→回运输角0。 */
 {VA_SLOT(1500U),VA_GRIP(VEHICLE_GRIP_OPEN_DEG,500U),VA_DM(VEHICLE_SOURCE_ARM_DEG,300.0f),
  VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_Z(VEHICLE_SOURCE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),
  VA_Z(VEHICLE_SAFE_Z_PULSES,VEHICLE_LIFT_RPM),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),
  VA_GRIP(85.0f,500U),VA_Z(VEHICLE_SAFE_Z_PULSES,VEHICLE_LIFT_RPM),VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_DM(0.0f,300.0f),VA_OBSERVE(7U),VA_END},
 /* 第3段：载台→粗加工放稳→再取回载台；不接触地面后推移。 */
 {VA_SLOT(1500U),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),
  VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_EXT(-2.0f,106.0f),VA_DM(180.0f,300.0f),VA_Z(VEHICLE_COARSE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),
  VA_OBSERVE(8U),VA_WAIT(500U),VA_Z(VEHICLE_COARSE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),
  VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),
  VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_DM(0.0f,300.0f),VA_OBSERVE(9U),VA_END},
 /* 第4段：第一批暂存，不把第四段粗加工位置当同色码垛位置。 */
 {VA_SLOT(1500U),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),
  VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_EXT(-2.0f,106.0f),VA_DM(180.0f,300.0f),VA_Z(VEHICLE_STORAGE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),
  VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_DM(0.0f,300.0f),VA_OBSERVE(8U),VA_END},
 /* 第5段：第二批取料。可单独改本段每个动作，不影响第2段。 */
 {VA_SLOT(1500U),VA_GRIP(143.0f,500U),VA_DM(180.0f,300.0f),VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),
  VA_Z(VEHICLE_SOURCE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),
  VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_DM(0.0f,300.0f),VA_OBSERVE(7U),VA_END},
 /* 第6段：第二批粗加工，可独立改高度和停留。 */
 {VA_SLOT(1500U),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),
  VA_EXT(-2.0f,106.0f),VA_DM(180.0f,300.0f),VA_Z(VEHICLE_COARSE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_OBSERVE(8U),
  VA_WAIT(500U),VA_Z(VEHICLE_COARSE_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),
  VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_DM(0.0f,300.0f),VA_OBSERVE(9U),VA_END},
 /* 第7段：码垛高度独立；真实同色底层和落稳确认接入后才可全自动。 */
 {VA_SLOT(1500U),VA_DM(VEHICLE_CARRIER_ARM_DEG,300.0f),VA_Z(VEHICLE_CARRIER_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(VEHICLE_GRIP_CLOSE_DEG,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),
  VA_EXT(-2.0f,106.0f),VA_DM(180.0f,300.0f),VA_Z(VEHICLE_STACK_Z_PULSES,VEHICLE_LIFT_RPM),VA_GRIP(85.0f,500U),VA_Z(0.0f,VEHICLE_LIFT_RPM),VA_EXT(STARTUP_EXTENSION_TARGET_MM,106.0f),VA_DM(0.0f,300.0f),VA_OBSERVE(8U),VA_END},
 {VA_END}
};
#endif
/* 对应每个工位/每件的伸缩目标；未示教=-1，先填实测再做带物料动作。
 * 原料区目前沿用启动固定伸出量；粗加工/暂存/码垛可分别配置。 */
#ifdef VEHICLE_PARAMETER_TABLES
static const float vehicle_station_extension_mm[8][3]={
 {0,0,0},{STARTUP_EXTENSION_TARGET_MM,STARTUP_EXTENSION_TARGET_MM,STARTUP_EXTENSION_TARGET_MM},
 {-1,-1,-1},{-1,-1,-1},{STARTUP_EXTENSION_TARGET_MM,STARTUP_EXTENSION_TARGET_MM,STARTUP_EXTENSION_TARGET_MM},
 {-1,-1,-1},{-1,-1,-1},{0,0,0}};
#endif

/* 启用主控原料循环，消耗视觉报文。 */
#define SOURCE_MCU_CYCLE_ENABLE 1U /* 保留取料模块的扫码兼容服务。 */
/* 独立色环试验，0 保持比赛调度。 */
#define VEHICLE_STAGE3_STANDALONE_ENABLE 0U
/* 启用预设目标，05 和 06 提供数据。 */
#define VEHICLE_STAGE3_PROFILE_PRESET_ENABLE 1U
/* Explicit manual full-route trial: storage placements stay unverified. */
#ifndef APP_ZONE2_UNVERIFIED_TRIAL_ENABLE
/* 保留原区 2 试验配置，不能用作实物验收证据。 */
#define APP_ZONE2_UNVERIFIED_TRIAL_ENABLE 1U
#endif
/* 独立试验颜色顺序，比赛以扫码为准。 */
#define VEHICLE_STAGE3_STANDALONE_COLORS {2U,1U,5U}
/* 独立试验三个槽的颜色，比赛使用真实库存。 */
#define VEHICLE_STAGE3_STANDALONE_SLOTS {2U,1U,5U}
/* 独立试验的环号排列，比赛按任务映射。 */
#define VEHICLE_STAGE3_STANDALONE_RINGS {2U,1U,3U}
/* 对槽转臂角，度。实际修改 02。 */
#define VEHICLE_STAGE3_STANDALONE_CARRIER_DEG VEHICLE_CARRIER_ARM_DEG /* 取槽姿态，度。 */

/* Share the rough observation angle. Keep taught storage placement angles. */

/* 仅伸缩标定，比赛关闭。 */
#define VEHICLE_EXTENSION_CALIBRATION_ONLY 0U
/* 固定 215 原料测试，比赛关闭。 */
#define SOURCE_CYCLE_TEST_215 0U
/* 仅升降标尺测试，比赛关闭。 */
#define VEHICLE_LIFT_RULER_ONLY 0U /* 2026-11-07 integration: full-vehicle profile; wheels CAN / Vision_Poll / Stage2Body all enabled, LiftRuler controller remains the node5 actuator. Isolated node5-only bring-up is finished (integration11). */
/* 4310 左上方短回转策略，影响回程路径。 */
#define VEHICLE_DM_LEFTUP_SHORT_RETURN 1U /* User: left-up short path, 180deg clockwise. */
/* 首次原料观察起转下限，度。后续动作另行判定。 */
#define SOURCE_INITIAL_DM_START_MIN_DEG (-5.0f) /* 用户2026-11-18确认：仅首次180度/65mm并行起点下限，后续仍为-2度。 */
/* 仅伸缩回零，比赛关闭。 */
#define VEHICLE_EXTENSION_HOME_ONLY 0U
/* 仅 4310 启动试验，比赛关闭。 */
#define VEHICLE_DM_STARTUP_ONLY 0U
/* 只运行启动动作组，比赛关闭。 */
#define VEHICLE_STARTUP_GROUP_ONLY 0U
/* 路线开始前执行启动组，保留原准备流程。 */
#define VEHICLE_STARTUP_GROUP_BEFORE_ROUTE 1U
/* 由上方两个启动开关派生，勿单独修改。 */
#define VEHICLE_STARTUP_GROUP_ENABLE (VEHICLE_STARTUP_GROUP_ONLY || VEHICLE_STARTUP_GROUP_BEFORE_ROUTE)
/* 启动组夹爪角，度。跟随上方 STARTUP_GRIPPER_ANGLE_DEG。 */
#define STARTUP_GROUP_GRIPPER_ANGLE_DEG STARTUP_GRIPPER_ANGLE_DEG
/* 启动组槽盘角，度。区别于取件槽索引。 */
#define STARTUP_GROUP_CARRIER_ANGLE_DEG 0.0f
/* 启动舵机稳定时长，ms。1500 为 1.5 秒。 */
#define STARTUP_GROUP_SERVO_SETTLE_MS 1500U /* PWM后等待，不冒充实物到位反馈。 */
/* 伸缩保持所需确认次数，增加会增加等待。 */
#define VEHICLE_EXTENSION_HOLD_CONFIRM_SAMPLES 1U
/* 伸缩保持确认截止，ms。超时需查位置和驱动。 */
#define VEHICLE_EXTENSION_HOLD_TIMEOUT_MS 3500U
/* 伸缩保持位置容差，电机度。增大会放宽检查。 */
#define VEHICLE_EXTENSION_HOLD_POSITION_TOL_DEG 3.0f /* 2.0deg=0.55mm低于回零重复性 */
/* 伸缩回零方向位，须匹配伸出符号。 */
#define VEHICLE_EXTENSION_HOME_DIRECTION 1U
/* 伸缩回零慢速，RPM。与驱动配置核对。 */
#define VEHICLE_EXTENSION_HOME_RPM 30U
/* 驱动回零截止，ms。与主控等待分别计时。 */
#define VEHICLE_EXTENSION_HOME_DRIVER_TIMEOUT_MS 10000U
/* 回零检测转速阈值，RPM。不能作为运行转速。 */
#define VEHICLE_EXTENSION_HOME_DETECT_RPM 300U
/* 回零检测电流阈值，mA。须与驱动一致。 */
#define VEHICLE_EXTENSION_HOME_DETECT_CURRENT_MA 800U
/* 回零检测条件持续时间，ms。勿用于调整抓取停留。 */
#define VEHICLE_EXTENSION_HOME_DETECT_TIME_MS 120U

/* 地面回取后转臂所需回升量，mm。增加会推迟转臂。 */
#define VEHICLE_RING_RECOVERY_YAW_RISE_MM 120.0f

/* Carrier yaw acceptance for source release and storage pickup, degrees. */
/* 对槽角度允许误差，度。放宽前需核对槽口净空。 */
#define VEHICLE_CARRIER_YAW_DONE_DEG 2.0f

/* 回零退出后的退让量，虚拟脉冲。600 对应 1.5 mm。 */
#define SOURCE_HOME_BACKOFF_PULSES 600U /* 原2400/4，回零退出1.5mm */
/* 用户2026-11-25：首次回零后的退让到位容差，单位为电机角度，不是毫米。
 * 零速、位置新鲜度、连续三次到位及编码器复核条件保留。 */
/* 退让完成位置容差，电机度。 */
#define SOURCE_HOME_BACKOFF_DONE_DEG 0.5f
/* 回零退出容差，虚拟脉冲。80 对应 0.2 mm。 */
#define SOURCE_HOME_EXIT_TOLERANCE_PULSES 80U /* 原0.02mm放宽至0.2mm */
/* 顶部相关位置容差，电机度。45 对应 1 mm。 */
#define SOURCE_TOP_TOLERANCE_DEG 45.0f /* v1.13: 1.0mm at400virtual pulses/mm; departure uses same arrival tolerance. */
/* 一般伸缩到位容差，由 5 mm 换算到电机度，色环另查位置窗。 */
#define SOURCE_EXTENSION_DONE_DEG (5.0f * VEHICLE_EXTENSION_PULSES_PER_MM * 360.0f / 3200.0f) /* User2026-11-15: normal arrival5mm; zero unchanged. */
/* 重叠动作悬停高度，虚拟脉冲。15600 对应 39 mm。 */
#define SOURCE_OVERLAP_HOVER_PULSES 15600U /* 原39mm/80mm净空点，按新400p/mm换算 */
/* 带料阶段部分回缩量，mm。影响后续转臂净空。 */
#define SOURCE_LOADED_PARTIAL_RETRACT_MM 60.0f /* MATLAB轨迹段，非新增停车门限 */
/* 伸缩堵转确认时长，ms。区别于色环 1500 ms 截止。 */
#define SOURCE_EXTENSION_STALL_CONFIRM_MS 3000U /* User:2026-11-15; existing stall window. */
/* Separate budgets for third-piece yaw preparation and navigation ACK. */
/* 原料离站转臂准备时限，ms。 */
#define SOURCE_DEPARTURE_YAW_PREP_MS 800U
/* 原料离站准备时限，ms。10000 为 10 秒。 */
#define SOURCE_DEPARTURE_PREPARE_MS 10000U
/* 离站首批底盘命令时限，ms。 */
#define SOURCE_DEPARTURE_FIRST_BATCH_MS 2000U
/* Last wheel slot is batch due + 60 ms; CAN enforces each receipt deadline. */
/* 离站轮电机应答时间，ms。 */
#define SOURCE_DEPARTURE_WHEEL_ACK_MS 80U
/* 离站提交时间，ms。与闭爪保持无关。 */
#define SOURCE_DEPARTURE_COMMIT_MS 1600U /* Total phase 8 budget before station commit. */

/* 伸缩回零位置容差，电机度。按标定约 0.5 mm。 */
#define SOURCE_EXTENSION_ZERO_DONE_DEG 17.75f /* 仅新动作：原2度放宽约0.5mm */
/* 轮速保持判断使用的原始数值，不能直接当成 RPM。 */
#define SOURCE_WHEEL_HOLD_SPEED_RAW 37U /* 已有15mm/s低速档折算；Emm输入速度/10 */
#endif
