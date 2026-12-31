#ifndef FIELD_PROGRAM_H
/* 防止头文件重复展开，保留宏名。 */
#define FIELD_PROGRAM_H
/* 步骤一。0 保留自动八段。1 才执行下面手写路线。仅 Integrated 目标。
 * 步骤二。分区开关 0 两个起点都用 bisai_Liucheng。1 分别使用 Qidian1 / Qidian2。
 * 步骤三。每行一个函数，英文括号、逗号、分号。先在电脑双击 01 检查，再用 03 试算。
 * 控制器按顺序取下一步。这里只填参数，不能写延时、循环、读传感器或发 CAN。 */
/* 0 自动八段，1 启用下方编排。只改工位参数时保留 0。 */
#define SITE_USE_SCRIPT 0
/* 仅手写模式有效。0 共用一个流程，1 根据实际起点选择下面两套函数。 */
#define SITE_SPLIT_START 0
#endif
#ifdef SITE_READ_PROGRAM
/* 速查。场地 +X 从区 2 向区 1，+Y 从区 2 向粗加工。车头沿 +X 为 0°。
 * dipan_Sudu(80,100);        后续段的上限，cm/s、cm/s²，控制器仍会限幅。
 * dipan_Weizhi(1200,300,0);  到绝对位置 mm 和绝对朝向 °，只支持直角方向。
 * dipan_Pingyi(100,-50);    从当前定位沿场地 X 加 100，Y 减 50 mm，保持计划朝向。
 * dipan_Zhuanxiang(90);     原地相对转角。+90 逆时针，-90 顺时针。掉头写两句。
 * dipan_Gongwei(10);        规划到工位但不抓放。14 原料，10 粗加工，22 暂存。
 * 手写点与平移是直达，遇障碍不会自动绕路。不要把点写在障碍格或场地边线上。
 * 机械臂任务由原料开头，保留扫码。各动作包含进站、整批操作与等待。最后必须空载回程。 */
#if !SITE_SPLIT_START
static void bisai_Liucheng(SiteReader *r)
{
    /* 首次进入原料区，包含扫码、识别、抓取和装入三个槽。 */
    jixiebi_yuanliaoqu();
    /* 给后续平移设上限，单位 cm/s 和 cm/s²。不会覆盖贯穿扫码专用速度。 */
    dipan_Sudu(200, 1000);
    /* 第一批进入粗加工区，先放三件再取回三件。 */
    jixiebi_cujiagongqu();
    /* 第一批全部平放，记录底层颜色对应环位。 */
    jixiebi_zancunqu();
    /* 第二次取料，按任务码第二批依次入槽。 */
    jixiebi_yuanliaoqu();
    /* 第二批进入粗加工，执行放置和回取。 */
    jixiebi_cujiagongqu();
    /* 按底层颜色匹配第二层环位，使用 06 码垛参数。 */
    jixiebi_maduo();
    /* 完成两批后空载返回抽中的启停区，末行保留。 */
    dipan_Huicheng();
}
#else
/* 分区示例仅跑底盘。起点靠边，先向场内走到宽敞位置再转向。
 * 正式手写抓放时可分别复制上面的完整函数体，替换每个示例的全部动作。 */
static void bisai_Qidian1(SiteReader *r)
{
    /* 区 1 底盘示例，速度 80 cm/s，加速度 100 cm/s²。 */
    dipan_Sudu(80,100);
    /* 从区 1 沿场地 X 减 1050、Y 加 150 mm，理想到达 (1200,300)。 */
    dipan_Pingyi(-1050,150);
    /* 区 1 计划朝向从 90° 减至 0°，中心保持在原位。 */
    dipan_Zhuanxiang(-90);
    /* 区 1 结束底盘演示并回区，不进行抓放。 */
    dipan_Huicheng();
}
static void bisai_Qidian2(SiteReader *r)
{
    /* 区 2 底盘示例，速度 80 cm/s，加速度 100 cm/s²。 */
    dipan_Sudu(80,100);
    /* 从区 2 沿场地 X 加 1050、Y 加 150 mm，理想到达 (1200,300)。 */
    dipan_Pingyi(1050,150);
    /* 区 2 计划朝向从 0° 加至 90°，中心保持在原位。 */
    dipan_Zhuanxiang(90);
    /* 区 2 结束底盘演示并回区，不进行抓放。 */
    dipan_Huicheng();
}
#endif
#endif
