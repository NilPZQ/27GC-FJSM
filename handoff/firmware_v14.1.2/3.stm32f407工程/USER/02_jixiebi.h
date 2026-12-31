#ifndef SITE_ARM_H
/* 防止头文件重复展开，保留宏名。 */
#define SITE_ARM_H
/* 公共参数。原料查 04，粗加工查 05，暂存与码垛查 06。
 * 以下换算供控制器使用。调高度请到对应工位修改 mm，保留 400 的标定。 */
/* 引入原料三位置及预夹时序。 */
#include "04_yuanliao.h"
/* 引入粗加工放置与地面回取两套目标。 */
#include "05_cujiagong.h"
/* 引入暂存平放与第二层码垛两套目标。 */
#include "06_zancun.h"
/* 升降标定，虚拟脉冲/mm。400 对应 1 mm，改高度请去 04 至 06。 */
#define SOURCE_LIFT_PULSES_PER_MM 400.0f
/* 原料深度换算。毫米乘标定再四舍五入为整数脉冲，保留公式。 */
#define SITE_Z_PULSES(mm) ((unsigned)((mm)*SOURCE_LIFT_PULSES_PER_MM+0.5f))
/* 原料 region 0 的下探脉冲，取自 04 的第一位置。 */
#define SOURCE_PICK_PULSES SITE_Z_PULSES(SITE_RAW_0_Z_MM)
/* 原料 region 1 独立下探脉冲，取自 04 的第二位置。 */
#define SITE_SIDE1_PULSES SITE_Z_PULSES(SITE_RAW_1_Z_MM)
/* 原料下部下探脉冲，同时作为原料任务深度上界，两侧值不能超出。 */
#define SITE_LOWER_PULSES SITE_Z_PULSES(SITE_RAW_LOW_Z_MM)
/* 将三列环位深度从 mm 换算成虚拟脉冲数组，保留列顺序。 */
#define SITE_Z_VALUES(a,b,c) {(a)*SOURCE_LIFT_PULSES_PER_MM,(b)*SOURCE_LIFT_PULSES_PER_MM,(c)*SOURCE_LIFT_PULSES_PER_MM}
/* 展开三列深度并调用上方公式，05 和 06 的 Z 行不写花括号。 */
#define SITE_Z_ROW(row) SITE_Z_VALUES(row)
/* 独立试验用层差，mm。比赛码垛改 06 的 DUI_Z_MM。 */
#define VEHICLE_STAGE3_STACK_HEIGHT_MM 63.0f /* Standalone bench only */
/* 粗加工放置的 4310 角度，直接引用 05 的三环角度。 */
#define VEHICLE_STAGE3_STANDALONE_RING_YAW_DEG SITE_CU_FANG_YAW
/* 粗加工放置的伸缩量，mm。实际数值在 05 的 FANG_X_MM。 */
#define VEHICLE_STAGE3_STANDALONE_RING_X_MM SITE_CU_FANG_X_MM
/* 粗加工下放深度由 05 的 FANG_Z_MM 换算，勿再乘 400。 */
#define VEHICLE_STAGE3_STANDALONE_PLACE_PULSES SITE_Z_ROW(SITE_CU_FANG_Z_MM)
/* 粗加工回取深度由 05 的 HUI_Z_MM 换算，独立于下放。 */
#define VEHICLE_STAGE3_STANDALONE_RECOVER_PULSES SITE_Z_ROW(SITE_CU_HUI_Z_MM)
/* 暂存第一层的 4310 角度，取自 06 的 PING_YAW。 */
#define VEHICLE_STAGE3_STORAGE_RING_YAW_DEG SITE_PING_YAW
/* 暂存第一层深度由 06 的 PING_Z_MM 换算，第二层独立设置。 */
#define VEHICLE_STAGE3_STORAGE_PLACE_PULSES SITE_Z_ROW(SITE_PING_Z_MM)
/* 夹爪角度 °。原料张开、预夹、统一夹紧、色环张开、预夹、释放。 */
/* 原料取料前的张爪角，度。增大会张得更开，注意邻件净空。 */
#define VEHICLE_GRIP_OPEN_DEG 143.0f//原料取料前的张爪角
/* 原料预夹角，度。减小使预夹更紧，过小可能提前碰料。 */
#define SOURCE_PREGRIP_DEG 78.0f//原料预夹角
/* 各工位最终夹紧角，度。减小更紧，默认 56，检查打滑与挤压。 */
#define VEHICLE_GRIP_CLOSE_DEG 56.0f //所有的夹紧角度
/* 色环任务张爪角，度。增大可增加空隙，也会扩大扫掠范围。 */
#define S3_TASK_OPEN_DEG 133.0f//色环任务张爪角。
/* 色环任务预夹角，度。用于夹紧前收拢，勿与最终夹紧角混用。 */
#define S3_TASK_PRECLOSE_DEG 85.0f//色环任务预夹角
/* 色环放置释放角，度。增大张开更多，观察松料和离开是否刮碰。 */
#define S3_TASK_RELEASE_DEG 85.0f//色环放置释放角
/* 槽盘与工位。环号从 1 到 3。取槽实际深度为基础脉冲加偏置 mm × 400。 */
/* 比赛取槽深度偏置，mm。负数变浅，减 1 会让取槽目标提高 1 mm。 */
#define SITE_TRAY_OFFSET_MM (1.5f)
//修改数值	相比当前高度	实际下探目标
//(-3.5f)	提高 2 mm	24.509 mm
//(-2.5f)	提高 1 mm	25.509 mm
//(1.5f)	当前默认	26.509 mm
//(-0.5f)	降低 1 mm	27.509 mm
//(0.5f)	降低 2 mm	28.509 mm
/* 三个槽的舵机角度，整数度。同步原料预转、装盘、离站预转和取槽。
  * 上电与独立回零命令仍是原停放角，不用它们微调槽位。 */
/* 车载槽 1 的舵机整数角度，度。改动同步影响预转、装盘和取槽。 */
#define SITE_SLOT_1 0U
/* 车载槽 2 的舵机整数角度，度。必须大于槽 1 且小于槽 3。 */
#define SITE_SLOT_2 120U
/* 车载槽 3 的舵机整数角度，度。必须大于槽 2 且不超过 270。 */
#define SITE_SLOT_3 240U
#if SITE_SLOT_1 >= SITE_SLOT_2 || SITE_SLOT_2 >= SITE_SLOT_3 || SITE_SLOT_3 > 270U
#error Site_check_slot_degrees
#endif
#if SITE_SLOT_1 == 0 && SITE_SLOT_2 == 120 && SITE_SLOT_3 == 240
/* 默认等分槽位按从 0 开始的序号换算为整数角度。 */
#define SITE_SLOT_U(i) ((i)*120U)
/* 同一等分公式输出浮点角度，供需要小数类型的动作使用。 */
#define SITE_SLOT_F(i) ((float)(i)*120.0f)
#else
/* 自定义槽位按序号选取上面三项，输出整数角度。 */
#define SITE_SLOT_U(i) ((i)==0U?SITE_SLOT_1:((i)==1U?SITE_SLOT_2:SITE_SLOT_3))
/* 自定义槽位转为浮点角度，保持各个动作使用同一槽位。 */
#define SITE_SLOT_F(i) ((float)SITE_SLOT_U(i))
#endif
/* 4310 对准车载槽盘的逻辑角，度。三槽整体同向偏时核对这里。 */
#define VEHICLE_CARRIER_ARM_DEG 28.0f
/* 取槽基础深度，虚拟脉冲。除以 400 再加上方偏置，默认约 26.509 mm。 */
#define VEHICLE_STAGE3_STANDALONE_PICK_PULSES 11203.47f
/* 各阶段 RPM 和 RPM/s。回零参数独立。 */
/* 原料伸缩转速，RPM。增大缩短运动时间，也可能增大末端误差。 */
#define VEHICLE_SOURCE_EXTENSION_RPM 220.0f
/* 通用伸缩转速，RPM。用于未采用工位专用档的动作。 */
#define VEHICLE_EXTENSION_RPM 200.0f
/* 工位伸缩速度档，RPM。还参与底层限幅，不能只调高请求值。 */
#define VEHICLE_STATION_EXTENSION_RPM 250.0f
/* 伸缩通用加速度，RPM/s。增大会更快达到请求转速，原料档也引用它。 */
#define VEHICLE_EXTENSION_ACCEL_RPM_S 600U
/* 原料观察准备时伸缩转速，RPM。影响进站预备耗时。 */
#define VEHICLE_SOURCE_OBSERVE_EXTENSION_RPM 100.0f
/* 观察准备伸缩加速度，RPM/s。减小让起停更柔和。 */
#define VEHICLE_SOURCE_OBSERVE_EXTENSION_ACCEL 100U
/* 粗加工回取专用伸缩转速，RPM。与送去放置的档位分开。 */
#define VEHICLE_ROUGH_RECOVERY_EXTENSION_RPM 100.0f
/* 回取专用伸缩加速度，RPM/s。增大可能增加带料抖动。 */
#define VEHICLE_ROUGH_RECOVERY_EXTENSION_ACCEL 200U
/* 色环短行程伸缩加速度，RPM/s。调后重点看 0x35 反弹和 0x3A。 */
#define VEHICLE_RING_X_ACCEL 600U
/* 升降常用转速，RPM。原料下探引用此值，槽盘短下降另设。 */
#define VEHICLE_LIFT_RPM 3000.0f
/* 升降加速度，RPM/s。过大可能引起过冲，改后复核实际最低点。 */
#define VEHICLE_LIFT_ACCEL_RPM_S 45055U
/* 通用回升转速，RPM。影响抬升时间，仍受驱动速度上限约束。 */
#define VEHICLE_LIFT_ASCENT_RPM 5000.0f
/* 暂存回升专用转速，RPM。注意脱离物料和上层净空。 */
#define VEHICLE_STORAGE_ASCENT_RPM 6000.0f
/* 粗加工回取回升档，RPM。带料时检查夹持是否稳定。 */
#define VEHICLE_ROUGH_RECOVERY_RPM 6000.0f
/* 原料抓取后返回档，RPM。仅调回程时先看此项。 */
#define VEHICLE_SOURCE_RETURN_RPM 6000.0f
/* 色环长行程下探转速，RPM。只在满足长行程条件时采用。 */
#define VEHICLE_RING_LONG_DOWN_RPM 4000.0f
/* 车载槽盘短下降转速，RPM。提高后检查过冲和等待零速耗时。 */
#define VSP_TRAY_DOWN_RPM 1000.0f
/* 计时 ms。闭爪后保持固定 100。环放前、粗加工回取前、松爪后分开。 */
/* 闭爪指令成功后最少保持时间，ms。固定 100，轮询可能稍晚回升。 */
#define VEHICLE_PICKUP_CLAMP_TO_LIFT_MS 100U
/* 色环放置前最短等待，ms。到时仍要通过停稳检查才能松爪。 */
#define VEHICLE_RING_PLACE_DELAY_MS 100U
/* 粗加工从地面回取前最短等待，ms。与闭爪后保持分开。 */
#define VEHICLE_ROUGH_RECOVERY_GRIP_DELAY_MS 100U
/* 色环放开物料后停留，ms。过短可能未脱离便抬升。 */
#define VEHICLE_RING_PLACE_RELEASE_MS 100U
/* 原料普通件放入槽盘后的停留，ms。缩短前检查是否落稳。 */
#define SOURCE_RELEASE_DWELL_MS 200U
/* 原料最后一件入槽后的停留，ms。影响离站衔接。 */
#define SOURCE_LAST_RELEASE_DWELL_MS 100U
/* 色环等待停稳的截止时间，ms。超时按故障处理，不能强制放行。 */
#define VEHICLE_RING_SETTLE_LIMIT_MS 1500U
/* 槽盘下降从启动计时的截止时间，ms。超时中止，保留 1500。 */
#define VSP_TRAY_DESCENT_LIMIT_MS 1500U
#if VEHICLE_PICKUP_CLAMP_TO_LIFT_MS != 100U
#error Site_keep_clamp_hold_100ms
#endif
/* 保留原料下探范围检查，并覆盖独立的第二列。 */
enum { SITE_RAW_RANGE_CHECK = 1 / ((SOURCE_PICK_PULSES>=4000U &&
  SITE_SIDE1_PULSES>=4000U && SOURCE_PICK_PULSES<=SITE_LOWER_PULSES &&
  SITE_SIDE1_PULSES<=SITE_LOWER_PULSES && SITE_LOWER_PULSES<=82000U)?1:0) };
#endif
