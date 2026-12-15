# 选平台、工具链和连接方式

先按产品约束选架构，再核对精确型号。以下是常见组合，实际支持范围由芯片、板卡原理图、SDK、调试器固件及许可共同决定。保留可工作的 Keil、IAR、CCS 或厂商工程，新增自动化时优先复用原有命令行接口。

## 快速定位

| 平台及常见用途 | 开发与构建 | 写入及调试路径 | 先核实什么 |
|---|---|---|---|
| STM32，通用采集与控制 | CubeMX / CubeIDE，或 STM32Cube 固件包 + Arm GNU + CMake | ST-LINK + CubeProgrammer CLI，GDB 配 ST-LINK GDB Server / OpenOCD，也可用支持该型号的 J-Link | 完整后缀、外部晶振、引导模式、SWD 占脚、Flash 布局 |
| ESP32 系列，无线联网 | ESP-IDF，或 PlatformIO + Arduino | esptool 走串口或受支持的 USB，在线调试用 Espressif OpenOCD + 匹配架构的 GDB | 经典款、S3、C3、C6 的架构、无线能力和原生 USB 有差异，核对模块 Flash / PSRAM 和板上 USB 走线 |
| GD32，通用控制 | 对应系列固件库及 Arm 或 RISC-V 工具链 | GD-Link 或经支持列表确认的探针和下载算法 | 不假定同名外设、引脚、启动文件与 STM32 兼容 |
| CH32，低成本控制 | MounRiver Studio 或对应架构 SDK | WCH-Link 系列及匹配的厂商工具 | 先区分 CH32V 与 CH32F，核对探针模式和调试线 |
| NXP LPC、i.MX RT，外设与实时处理 | MCUXpresso SDK + 支持的编译器 | MCU-Link / J-Link，按板卡选择 GDB 服务 | 外部启动介质、Flash 算法与启动头 |
| Nordic nRF52 / nRF53，低功耗 BLE | nRF Connect SDK + Zephyr + west | 板载或独立 J-Link，按 SDK 版本选 west runner / nRF Util | 板级目标、应用核和网络核、协议栈占用及休眠电流 |
| TI MSP430，低功耗采集 | CCS + 对应 MSP430 编译器 | MSP-FET 或板载 eZ-FET | Spy-Bi-Wire / JTAG、器件电压及存储类型 |
| TI C2000、DSP，实时计算 | CCS、C2000Ware 或目标 SDK、对应编译器 | 支持该器件的 XDS 探针 + CCS / UniFlash | 目标配置、核、RAM 与 Flash 构建、上电输出状态 |
| AVR / Arduino，快速样机 | Arduino CLI、PlatformIO 或 AVR GCC | 已有引导程序可用串口，否则按器件选 ISP / UPDI 等 | Arduino 板不一定是 AVR。USBasp 常用于 ISP 编程，断点调试另核 |
| RP2040 / RP2350，灵活数字接口 | Pico SDK + CMake 及匹配工具链 | 支持的板可用 BOOTSEL + UF2，在线调试用 SWD 探针 | 板级定义、Flash 大小和处理器架构 |
| 8051 / STC，已有低成本项目 | Keil C51 或适配的 SDCC | STC 按具体型号选串口 ISP 或厂商下载器 | 编译器扩展、存储模型、下载时序及在线仿真支持 |
| RK3568、RK3588 等 Linux 板，人机界面与边缘计算 | 厂商 BSP、交叉工具链、sysroot 或板上原生构建 | 已授权的 SSH / ADB、控制台串口、gdbserver。系统镜像用厂商工具 | 内核、设备树、ABI、实际启动介质。应用部署与整盘刷写分开 |
| AMD Xilinx / Intel FPGA，并行或严格时序 | 对应器件支持的 Vivado / Quartus，Tcl 批处理 | 支持的 JTAG 下载器或 USB-Blaster，ILA / Signal Tap 观测 | 器件封装、约束文件、I/O Bank 电压、时序收敛。易失配置与写配置存储器分开 |

## 怎么在候选之间做决定

1. 判断数据要去哪里。手机近场按需读取可优先评估 BLE，路由器覆盖下主动上报可优先评估 Wi-Fi。远距离、金属箱体或独立移动设备先做链路和功耗验证。长线工业通信要同时考虑收发器、保护、隔离、拓扑及终端。
2. 判断软件边界。简单采集可用事件循环，多任务并发且需明确优先级时考虑 RTOS，需要成熟应用生态时考虑 Linux。只有并行度、接口或时序确实要求时，才增加 FPGA 的开发与验证成本。
3. 比较同样的硬指标和成本口径。区分开发板验证和自研 PCB 量产，列出探针、收发器、供电、存储及认证等可能改变结论的成本。保留关键证据的文档版本、页码或链接。
4. 给采购清单前，查板卡是否已集成下载器、USB 转串口和电源。能用板载接口完成首个实验时，不重复采购。区分 USB 供电、串口日志、引导下载和真正的断点调试。

## 从工程反查环境

| 线索 | 下一步 |
|---|---|
| `platformio.ini` | 阅读目标环境、继承配置、板型、平台版本、框架和自定义脚本。多环境时明确要构建哪一个 |
| `sdkconfig*`、`idf_component.yml`、引用 ESP-IDF 的 CMake | 对照 IDF 版本、芯片目标、分区表和 Python 虚拟环境。不要为探测而重设目标 |
| `*.ioc`、`*.uvprojx`、`*.ewp`、`.cproject`、`*.ccxml` | 区分代码生成、编译配置和调试配置，核对启动文件及链接脚本。避免直接重新生成覆盖人工修改 |
| `west.yml`、`prj.conf`、`*.overlay` | 查 workspace、板名与版本、设备树、Kconfig 和 runner |
| `*.ino`、`sketch.yaml` | 找 FQBN、板包与库版本，不以文件扩展名推断处理器 |
| `CMakePresets.json`、`Makefile`、`*.ld` | 查既有命令、工具链文件、预设、内存布局和 CI，普通 CMake 文件不能单独证明是固件 |
| `*.dts`、`*.dtsi`、`defconfig`、`*.xpr`、`*.qpf`、`*.xdc`、`*.qsf` | 区分 BSP、设备树和 FPGA 工程。按其锁定的板级版本、芯片和约束继续 |
