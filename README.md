# 嵌入式硬件开发 · embedded-dev

从一个设备想法开始，逐步完成需求分析、芯片选型、资源估算、固件开发和实机验证。还没选板时也能使用。

**[阅读开发手册](硬件开发流程.md)** · **[下载技能包](https://github.com/Depesudo/develop_sync/raw/refs/heads/main/embedded-dev.zip)** · **[查看技能源码](skills/embedded-dev/SKILL.md)**

## 开始使用

在支持项目级 `AGENTS.md` 的 Codex 工作区中打开仓库，直接提出需求。

> 我想做个离线温湿度记录器，每分钟记录一次，保存 30 天，用手机近距离读取。先帮我选型并列出验证方法。

也可以将 `skills/embedded-dev` 整个目录复制到 Codex 用户技能目录 `~/.codex/skills/`，或将仓库中的 [embedded-dev.zip](embedded-dev.zip) 解压到该目录。确认入口为 `~/.codex/skills/embedded-dev/SKILL.md`。在新会话中用 `$embedded-dev` 显式调用。

只描述产品需求时，默认先给出可行性、候选方案和验收方法。实际编译、烧录和调试取决于用户委托、工具链、目标硬件与设备访问权限。

## 开发资料

| 资料 | 用途 |
|---|---|
| [设计核算](skills/embedded-dev/references/design.md) | 评估功耗、存储、传输速度与实时性 |
| [平台与工具](skills/embedded-dev/references/platforms.md) | 选择 MCU、Linux 或 FPGA 平台及对应工具 |
| [实机验证](skills/embedded-dev/references/bring-up.md) | 构建、下载前核对、故障定位和回归 |
| [环境检查脚本](skills/embedded-dev/scripts/inspect_env.py) | 用 Python 3.9 或更高版本只读查找工具路径和工程标记 |

环境检查结果可能包含本机路径，分享前请先检查。技能源码更新后，重新打包时应保留 ZIP 顶层的 `embedded-dev/` 文件夹。
