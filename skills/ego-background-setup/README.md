# 你继续打字，AI 在后台操作网页

把下面整句复制给能运行本机命令的 AI 工具。无需先下载整个仓库。

> 读取 https://raw.githubusercontent.com/kkxwz/radarmoney/main/skills/ego-background-setup/SKILL.md 识别当前 AI、系统和浏览器，配置 Ego Lite。保留默认浏览器，禁用桌面回退，验收通过后仅为当前 AI 设为默认。

日常用 Chrome 且希望迁移时，可补一句“从 Chrome 导入我确认的资料”。用 Edge、Tabbit 等就换成实际名称。只想试用时加一句“不迁移数据，不改全局指令”。如果 AI 无法访问链接，下载同目录的 [SKILL.md](SKILL.md) 发给它。

## 自动识别的范围

支持按宿主分流到 Codex、Claude Code、Cursor、OpenCode、OpenClaw、WorkBuddy、Hermes Agent 和 DeepSeek Harness 的官方指南。结合会话身份及[只读脚本](scripts/detect.py)检查本机系统、架构、HTTP/HTTPS 默认浏览器。脚本不联网、不读密码、不写配置。环境标志只是线索，识别不清先问，绝不批量配置已安装工具。能检测系统不代表该系统已有正式版。

需要本机命令执行权限。只支持图形设置的工具会给出粘贴指令。云端聊天无法直接配置个人电脑。其他 Agent 的实际接入与前台焦点需各自在本机验证。

## 你需要做什么

1. 如有首次设置、登录或系统授权，在本机确认。配置助手会检查官方 [Ego Lite](https://www.egolite.ai/zh-cn/download) 和 [ego-browser](https://www.egolite.ai/document/zh/docs/quick-start) 是否可用。
2. 等它读到测试表单，准备一个临时草稿，回复“开始”后切回来持续打字。它会在两个独立空间勾选、填入、回读，不提交。
3. 告诉它鼠标有没有跳、输入有没有中断或跑错位置、窗口或标签有没有被切换。确认通过后才为当前工具设置默认规则。该规则不能阻止系统弹窗。

## 换浏览器不用逐个重填密码

支持的来源可尝试内置导入。Tabbit 在本次 Mac 测试中需要通过密码管理器单独导入 CSV。CSV 是明文，留在本机，绝不要发给 AI 或上传到仓库，核对后删除。密码迁移不等于保留登录状态。

已在 macOS 上实测 Ego Lite 0.6.5.32 两轮表单读回。其他环境请按本机版本验收。此目录为社区配置指南，日常操作使用 Ego Lite 官方 Skill。
