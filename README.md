# 2027 工创赛智能搬运车

## 工程入口

- [V14.1.7 整车工程](handoff/firmware_v14.1.7/) 是 2026-12-19 交接记录中的最新整车版本，保留回程 20 mm 补偿。
- [现场目录 firmware_v14.1.2](handoff/firmware_v14.1.2/) 按提供的目录原名保存。原手册标题和产物有多个版本，目录名不能证明源码版本。与 V14.1.7 的差异包括 gripper.c、carrier_pwm.c、01_dipan.h、04_yuanliao.h、site_prepare.inc 和 zone2_nav_schedule.c。现场参数请分别核对。
- 各目录下打开 3.stm32f407工程/gongxun-f407.uvprojx，整车目标为 Vehicle_Integrated，离线目标为 Vehicle_Offline。源码归档不含旧烧录产物、编译缓存、调试布局和回滚包。

## 香橙派视觉

两个版本各自附带 pi/ 目录，13 个文件逐字节相同。入口是 pi/source_fast_cycle_view_20261115.py，像素配置为 pi/pixel101.json。

[视觉基础模块](handoff/vision_support/) 单独提供本地历史依赖，文件来源见 sources.txt。observer/ 是观察程序的辅助模块，vision_app/code/ 对应入口中的 VISION_APP_CODE。还原到独立测试目录时先复制 observer/ 的内容，再放入所选版本 pi/ 下的文件，保留 stage3_candidate/ 子目录。相机配置、颜色阈值、串口和启动参数需与现场香橙派核对。这些依赖未经板端比对，不能据此确认整套环境可直接运行。

## 归档校验

2026-12-31 核对两个项目各 124 个不同的 Keil 文件引用，检查 Python 语法。进入 handoff/ 后可用 sha256sum -c SHA256SUMS 核对源码及随附配置。此次未重编、部署、烧录或实车测试。
