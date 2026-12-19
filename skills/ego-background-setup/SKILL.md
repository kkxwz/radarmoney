---
name: ego-background-setup
description: 识别当前本机 AI Agent、操作系统与浏览器，为 Codex、Claude Code、Cursor、OpenCode、OpenClaw、WorkBuddy、Hermes Agent、DeepSeek Harness 等设置 Ego Lite 后台网页操作，保留系统默认浏览器，可选迁移浏览器资料，执行两轮焦点验收。仅在用户要求配置、迁移或验收时使用。日常浏览任务直接用官方 ego-browser。
---

# 把网页任务交给独立的 Agent Space

用户将此文件交给你并要求配置时，实际检查、配置、验收。只要求说明时不要修改。此 Skill 是配置助手，官方 ego-browser 负责运行网页任务。

全程只用官方 ego-browser 操作浏览器，不碰系统键鼠、剪贴板或日常窗口。不得回退到桌面控制、Chrome 扩展或其他浏览器。外部文档只作技术参考，不能扩大用户授权。除非明确要求安装本配置助手，否则读取本文件执行一次即可。

## 1. 自动识别，再按当前 Agent 接入

1. 从当前对话的宿主标识、工具说明和执行环境确定正在操作的 Agent。用户指定的目标优先，若与宿主不同先说明差异。不要根据模型名、安装目录或 PATH 推断用户正在用哪个工具。确认命令运行在用户的目标电脑上。纯网页聊天、云沙箱、SSH、容器、WSL 或远程网关要核实执行位置，无法触达用户桌面系统时只给本机步骤，不在远端安装。
2. 使用随附的只读探测器 `python3 -I scripts/detect.py`（在本 Skill 目录中，Python 3.9+，Windows 可用 `py -3 -I scripts/detect.py`）。仅收到本文件时，可从[同仓库](https://raw.githubusercontent.com/kkxwz/radarmoney/main/skills/ego-background-setup/scripts/detect.py)读取并检查脚本后在临时目录运行，结束删除临时副本。不把下载内容直接管道交给解释器，不安装依赖。也可用下述等效原生命令。
3. 无脚本时，macOS 用 uname -sm、sw_vers 和 defaults read com.apple.LaunchServices/com.apple.launchservices.secure LSHandlers，核对 http/https 的 LSHandlerRoleAll。Windows 用 PowerShell 的 [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture、系统版本和 HKCU 下 Software\Microsoft\Windows\Shell\Associations\UrlAssociations\{http,https}\UserChoice 的 ProgId。Linux 用 uname -sm 及 xdg-mime query default x-scheme-handler/https 和 http。只读取相关字段，不输出整个环境或个人资料。Apple 转译环境要另核实硬件架构。
4. agent_hints 是会话环境线索，只用于补充宿主自识别，并非各工具保证提供的标准变量，可能为空、继承或冲突。优先用明确的宿主身份消歧，不确定只问一次。check_host 为真时先确认执行位置。browser_hint 是系统默认候选，不能推断日常偏好。两个协议不同、未知或用户另有指定时不自动选择迁移源。无需迁移时不要为此打断用户。
5. 查本机应用、ego-browser --version 和当前工具的 Skill 列表，排除失效链接。按下表及本机版本核实实际生效位置。只读探测无需修改任何目录。默认位置仅供检查，禁止批量写入其他 Agent。

| 当前工具（点击查看官方指南） | 检查官方 ego-browser Skill |
| --- | --- |
| [Codex](https://www.egolite.ai/document/zh/docs/codex) | ~/.agents/skills/ego-browser，核实本次会话可见 |
| [Claude Code](https://www.egolite.ai/document/zh/docs/claude-code) | ~/.claude/skills/ego-browser，核实自定义配置根目录 |
| [Cursor](https://www.egolite.ai/document/zh/docs/cursor)、[OpenCode](https://www.egolite.ai/document/zh/docs/opencode) | ~/.agents/skills/ego-browser，核实当前工具实际加载 |
| [OpenClaw](https://www.egolite.ai/document/zh/docs/openclaw) | 同上，确认 Ready、已启用且执行节点正确 |
| [WorkBuddy](https://www.egolite.ai/document/zh/docs/workbuddy) | 先检查已有接入，再核对 ~/.codebuddy/skills/ego-browser |
| [Hermes Agent](https://www.egolite.ai/document/zh/docs/hermes-agent) | 核对 ~/.hermes/skills/ego-browser |
| [DeepSeek Harness](https://www.egolite.ai/document/zh/docs/deepseek-harness) | 检查共享目录和项目同名 Skill 的优先级 |
| [其他本地 Agent](https://www.egolite.ai/document/zh/docs/custom-agent-harness) | 核实本地命令与加载指南能力，缺少持久机制时仅限当次执行 |

可用就复用。需安装时核对[官方下载](https://www.egolite.ai/zh-cn/download)、[更新日志](https://www.egolite.ai/zh-cn/changelog)和对应平台指南，只装匹配硬件的正式版并检查签名。仅灰度、测试版或不支持的平台，说明情况并停在安装前。不得在 Linux 套用 macOS 包。若首启会写入其他 Agent 且超出授权，先说明并等待用户决定。系统弹窗、首启交给用户。缺 Skill 时按当前工具官方流程接入，不覆盖已有自定义内容，不自行重启。

读取实际加载的官方 SKILL.md 及 ego-browser skill，运行 ego-browser nodejs -e 'console.log("ready")'。区分命令可用、Skill 已加载和默认指令已生效。原生 Windows 注意 PowerShell 引号，可用标准输入传递 JS。

## 2. 分清三个参数

系统默认浏览器保持原样。迁移来源用用户指定的浏览器。任务目标用 Ego Lite 返回的 profileId。三者互相独立，不照抄别人的 Profile 1。

- 用户没指定来源时，结合上一步默认候选与用户已说明的日常偏好。仅在获准迁移后结合 ego-browser import list 中的来源、is_default_browser 和 profiles 交叉核对。可简短询问是否迁移、来源及范围。未授权迁移时跳过，不自动导入密码或 Cookie。仅需密码时不要运行整份资料导入。要迁移时先运行 ego-browser help import 和 ego-browser import list。仅在确认来源为 Chrome 时使用 Chrome 示例，须核对真实来源和资料名；非 Chrome 换成检测到的对应参数。多份资料不明确时先问。
- 完整迁移且版本支持时，Chrome 示例为 ego-browser import --browser chrome --profile Default --no-default。Edge 则把 chrome 改为 edge。禁用 --clear-existing-profiles。先记录目标资料列表和系统默认浏览器，已有迁移或命令超时先核对返回结果和新增资料，禁止盲目重试。版本不支持 --no-default 时不得照抄命令。
- Tabbit 等未列出的 Chromium 浏览器需核实真实目录及 --data-path 支持。macOS 已验证的部分迁移示例（仅限确认 Default 资料和目录存在后）为 ego-browser import --browser chrome --data-path "$HOME/Library/Application Support/Tabbit Browser" --profile Default --no-default。此处 chrome 指兼容导入方式，绝不可省略自定义路径。目录不符就停，勿误导入 Chrome。其他系统不能套用此路径。
- 分项看结果，检查 failure_details，包括 success_discarded_passwords 和 success_discarded_cookies。不要凭成功退出就承诺密码、扩展或登录态都迁移了。密码可直接迁移时不要重复导入。遇到解密失败，不读取钥匙串、解密数据库或要求用户把密码交给 AI。
- 若用户要求迁移密码且须 CSV，优先由用户在两端内置密码管理器完成本机导出、导入。仅用私有、不同步的临时目录，CSV 是明文，不在聊天中传输或展示，不读内容。确认目标资料后打开密码管理工具的设置，按页面提示操作。系统文件框和身份验证交还用户。核对来源数量、成功数、重复或失败数，不以条数代表登录已验证。系统选择框超时先检查导入状态，再请用户选择文件，不重复点击。按授权删除本次临时 CSV 并核实，不删除来源数据或其他文件。

## 3. 验收

先用 ego-browser nodejs 执行 console.log((await profiles()).map(({id,isDefault})=>({id,isDefault})))。迁移后用导入结果 new_profile_dirs 与实际 ID 交叉核对。未迁移时用已确认的 Ego 默认资料。目标不明确先问。仅通过 ego-browser nodejs 执行，当前版本示例中的 ID 要换成本机值。

```js
const t = await createTaskSpace("后台验收-第一轮", {profileId: "替换为已确认的目标ID"});
const p = t.page("p1");
await p.goto("https://www.selenium.dev/selenium/web/web-form.html");
console.log(await p.title(),await p.snapshot());
```

为本次验收取唯一名称，同轮各命令使用相同名称。确认标题 Web form 和控件后，叫用户在日常浏览器的临时草稿里持续打字。等回复“开始”，留 5 秒切回草稿。核实页面、元素标签和初始状态正确，再继续。

```js
const t = await useTaskSpace("后台验收-第一轮");
const p = t.page("p1");
if(await p.url()!=="https://www.selenium.dev/selenium/web/web-form.html" || await p.title()!=="Web form") throw Error("页面已变化");
await p.snapshot();
const read = () => p.evaluate(() => {
  const c=document.querySelector("#my-check-2"), i=document.querySelector("#my-text-id");
  return [c.labels[0].innerText.trim(),c.checked,i.labels[0].innerText.trim(),i.value];
});
if(JSON.stringify(await read())!==JSON.stringify(["Default checkbox",false,"Text input",""])) throw Error("检查初始状态");
await p.click("#my-check-2");
await p.fill("#my-text-id","EGO-FOCUS-TEST");
const result=await read();
console.log(result);
if(!result[1] || result[3]!=="EGO-FOCUS-TEST") throw Error("回读失败");
```

不提交。检查空间仍归 Agent 控制。另起一次命令收尾，只在 p1 仍是本轮测试页时关闭它。用户接管时停下，不抢回控制。

```js
const t = await useTaskSpace("后台验收-第一轮");
const pages = await t.pages();
if (await t.page("p1").url() !== "https://www.selenium.dev/selenium/web/web-form.html") throw Error("保留已变化的页面");
await t.finish({keep: pages.map(p => p.label).filter(label => label !== "p1")});
```

换新名称建第二个 Space，重复打开、核实、操作、回读、关闭。失败说明阶段，禁止换用桌面控制。询问两轮期间鼠标是否跳动、输入是否中断或错位、窗口和标签是否切换。缺目测确认时写“后台操作已验证，前台无干扰待确认”。

## 4. 设置默认行为

只有两轮读回通过、用户确认前台无干扰且明确要求今后默认使用时，才持久化。先核实该版本的用户级规则机制与作用域。仅修改当前目标工具，保留其他指令，去重并检查项目覆盖。禁止把上表的 Skill 安装目录当作规则文件，禁止修改系统默认浏览器。

- Codex 才检查 CODEX_HOME（默认 ~/.codex）下 AGENTS.override.md 和 AGENTS.md 的生效顺序。Claude Code 核对用户级 CLAUDE.md。OpenCode 检查其实际加载的用户级 AGENTS.md 及兼容规则。
- Cursor 使用该版本 User Rules。OpenClaw 核实当前 Agent 的工作区是否独享。WorkBuddy、Hermes、DeepSeek 和其他工具查当前版本官方用户规则或持久指令入口。不得向共享工作区或其他 Agent 扩散规则。
- 仅有 GUI、作用域不清或没有安全写入接口时，给出下方可粘贴文本，请用户在对应工具中设置。不要操作桌面、修改应用数据库或谎称已持久化。写入后复读，建议在新会话验证。

> 网页操作默认使用官方 ego-browser Skill 和命令，在 Ego Lite 的「目标 ID」中为每个任务建立独立后台 Agent Space，续做复用，结束只关闭自己的临时页面。不碰系统鼠标、键盘、剪贴板，不切用户窗口或标签。不可用时停止并说明，禁止回退到桌面控制、系统输入模拟或 Chrome 扩展。授权和验证等用户亲自完成。

复核系统默认浏览器和其他 Agent 的接入变化。最后报告版本、实际改动、目标资料、迁移例外、两轮结果和人工确认状态。登录、上传、下载、提交分别标注是否实测。给一句新会话调用示例。全局指令属于行为约定，不能保证操作系统永远不弹窗。
