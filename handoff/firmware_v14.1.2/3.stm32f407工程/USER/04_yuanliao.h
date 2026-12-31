#ifndef SITE_RAW_H
/* 防止头文件重复展开，保留宏名。 */
#define SITE_RAW_H
/* ① 原料区。按视觉 region 0、1、2 顺序，第三列是下部。
 * 先在日志看 g_low_region，再找对应列。与第几件、槽号、颜色无关。
 * YAW 是 4310 逻辑角，X 从伸缩零点向外为正。下部保持 180°、0 mm。
 * 例：region 1 抓得太远 1 mm，只把第二列 165.9699163f 改为 164.9699163f。 */
/* 三位置 4310 目标角，度。改哪列只影响对应 region，下部保持 180。 */
#define SITE_SOURCE_YAW {195.0f,165.0f,180.0f}
/* 三位置伸出量，mm。数值增大抓得更远，下部保持 0。 */
#define SITE_SOURCE_X {164.0708363f,165.9699163f,0.0f}
/* ② 从顶部向下的目标，单位 mm。数值变小，夹爪的目标位置变高。
 * 例：下部少下探 1 mm，79.25f 改 78.25f。两侧不得深于下部。
 * 这是指令值。V14 仍允许提前闭爪，实际最低点要靠反馈和尺量核实。 */
/* 第一侧 region 0 从顶部下探的 mm。减 1 使目标上移 1 mm。 */
#define SITE_RAW_0_Z_MM 75.25f//！！！！！！！！！！！！！
/* 第二侧 region 1 从顶部下探的 mm。与第一侧独立调整。 */
#define SITE_RAW_1_Z_MM 75.25f//！！！！！！！！！！！！！
/* 下部 region 2 从顶部下探的 mm。调大更深，先核对实际最低点。 */
#define SITE_RAW_LOW_Z_MM 75.25f//！！！！！！！！！！！！！
/* ③ 预夹进度 0.10 表示 10%。预夹角与夹紧角在 02。 */
/* 预夹触发的行程比例，0.10 表示 10%，增大会推迟预夹。 */
#define SOURCE_PREGRIP_PROGRESS_FRACTION 0.10f
/* 允许提前夹紧的剩余高度，mm。增大可更早发令，并非闭爪后等待。 */
#define SOURCE_GRIP_LEAD_MM 20.0f//！！！！！！！！！！！！！
/* 下部取料回升后允许转臂的上升距离，mm。增大使转臂更晚。 */
#define SOURCE_LOWER_PICK_YAW_RISE_MM 30.0f
/* 下列是原料观察和返回目标，保留原虚拟脉冲，600 对应 1.5 mm。 */
/* 原料返回时的 Z 目标，虚拟脉冲。600 对应从顶端向下 1.5 mm。 */
#define SOURCE_RETURN_PULSES 600U
/* 原料观察时的 Z 目标，虚拟脉冲。改变后复核视觉标定与净空。 */
#define SOURCE_OBSERVE_PULSES 600U
#endif
