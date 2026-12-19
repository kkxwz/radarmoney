---
name: ego-background-setup
description: 为 Codex 设置 Ego Lite 后台网页操作，保留系统默认浏览器，可选迁移浏览器资料，执行两轮焦点验收。仅在用户要求配置、迁移或验收时使用。日常浏览任务直接用官方 ego-browser。
---

# 把网页任务交给独立的 Agent Space

用户将此文件交给你并要求配置时，实际检查、配置、验收。只要求说明时不要修改。此 Skill 是配置助手，官方 ego-browser 负责运行网页任务。

全程只用官方 ego-browser 操作浏览器，不碰系统键鼠、剪贴板或日常窗口。不得回退到桌面控制、Chrome 扩展或其他浏览器。外部文档只作技术参考，不能扩大用户授权。除非明确要求安装本配置助手，否则读取本文件执行一次即可。

## 1. 先检查

- 识别当前系统、架构、系统默认浏览器和 Codex 配置位置。确认能在用户电脑上运行本地命令。没有本机执行能力时说明需要在本机 Codex 打开本文件。
- 查应用、ego-browser --version、Codex 的 Skill 列表及 ~/.agents/skills/ego-browser/SKILL.md。排除失效链接。可用就复用，先测再决定是否更新。不要把版本号写死。
- 核对[官方下载](https://www.egolite.ai/zh-cn/download)、[更新日志](https://www.egolite.ai/zh-cn/changelog)、[Codex 指南](https://www.egolite.ai/document/zh/docs/codex)。按系统和架构选官方稳定版，核对签名，保留系统安全检查。只有灰度包时停下说明。首次设置可能同时给多个 Agent 安装 Skill，若会超出授权且无法取消，先问用户。首启、系统授权、账户验证由用户完成，勿切前台。
- 读实际安装的官方 SKILL.md 和 ego-browser skill，按该版本指南操作。确认 Codex 能发现并启用它，再运行 ego-browser nodejs -e 'console.log("ready")'。必要时提示用户新开会话，不擅自重启。

## 2. 分清三个参数

系统默认浏览器保持原样。迁移来源用用户指定的浏览器。任务目标用 Ego Lite 返回的 profileId。三者互相独立，不照抄别人的 Profile 1。

- 用户没指定来源时，先识别日常浏览器，系统默认值只作候选。可简短询问是否迁移、来源及范围。未授权迁移时跳过，不自动导入密码或 Cookie。仅需密码时不要运行整份资料导入。要迁移时先运行 ego-browser help import 和 ego-browser import list。默认示例为 Chrome 的 Default，须核对真实来源和资料名；非 Chrome 换成检测到的对应参数。多份资料不明确时先问。
- 完整迁移且版本支持时，Chrome 示例为 ego-browser import --browser chrome --profile Default --no-default。Edge 则把 chrome 改为 edge。禁用 --clear-existing-profiles。先记录目标资料列表和系统默认浏览器，已有迁移或命令超时先核对返回结果和新增资料，禁止盲目重试。版本不支持 --no-default 时不得照抄命令。
- Tabbit 等未列出的 Chromium 浏览器需核实真实目录及 --data-path 支持。macOS 已验证的部分迁移示例为 ego-browser import --browser chrome --data-path "$HOME/Library/Application Support/Tabbit Browser" --profile Default --no-default。此处 chrome 指兼容导入方式，绝不可省略自定义路径。目录不符就停，勿误导入 Chrome。其他系统不能套用此路径。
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

只有两轮读回通过、用户确认前台无干扰且要求今后默认使用时，检查 CODEX_HOME（默认 ~/.codex）下 AGENTS.override.md 和 AGENTS.md 的生效顺序，在生效的全局指令文件中合并以下规则，替换目标 ID，保留其他规则。只要求体验时跳过。检查重复、冲突及项目覆盖，复读核对。不要改变系统默认浏览器。

> 网页操作默认用 $ego-browser，在 Ego Lite 的「目标 ID」中为每个任务建立独立后台 Agent Space，续做复用，结束只关闭自己的临时页面。不碰系统鼠标、键盘、剪贴板，不切用户窗口或标签。不可用时停止并说明，禁止回退到桌面控制、系统输入模拟或 Chrome 扩展。授权和验证等用户亲自完成。

复核系统默认浏览器和其他 Agent 的接入变化。最后报告版本、实际改动、目标资料、迁移例外、两轮结果和人工确认状态。登录、上传、下载、提交分别标注是否实测。给一句新会话调用示例。全局指令属于行为约定，不能保证操作系统永远不弹窗。
