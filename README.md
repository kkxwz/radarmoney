# radarmoney

用 AI 做的赚钱实验合集。每做一个实验，就把能复用的东西放进来：skill、脚本、流程和复盘，方便你直接拿去用，或者照着改成自己的版本。

## 目录

| 文件夹 | 放什么 |
| --- | --- |
| [`skills/`](skills/) | 可复用的 AI 操作指南，按各目录说明使用 |

以后的实验会按主题加新的文件夹。

## 项目列表

| 项目 | 位置 | 一句话 | 相关文章 |
| --- | --- | --- | --- |
| 微信小程序成长计划 | [`skills/wx-miniprogram-growth-plan`](skills/wx-miniprogram-growth-plan/) | 判断报名资格、核对 AI 资源到账、排查生图和 Token 扣量问题 | [一键安装](skills/wx-miniprogram-growth-plan/README.md) |
| 知识动画短视频 | [`skills/vibe-knowledge-video`](skills/vibe-knowledge-video/) | 无配音、靠文字卡和音乐卡拍讲知识点的竖屏短视频，适合抖音 #Vibe知识大赏、TikTok、YouTube Shorts | X 长文（即将发布） |
| Ego Lite 后台浏览 | [`skills/ego-background-setup`](skills/ego-background-setup/) | 让本机 AI 独立填表、查网页，保留你的鼠标和键盘 | [复制指令](skills/ego-background-setup/README.md) |

## 怎么用 skill

把下面任意一条指令复制给能访问 GitHub 的 AI。每次使用时让它重新读取默认分支，就能跟上仓库更新。需要操作电脑时，请使用能执行本机命令的 AI 工具。

### 参加微信小程序成长计划

> 从 https://github.com/kkxwz/radarmoney 默认分支读取最新版 wx-miniprogram-growth-plan，只把这个技能和配套文件安装到当前 AI。已有同名技能先问我。安装后先查活动是否开放，再帮我判断能否报名，先别提交或领取。

### 让 AI 在后台操作网页

> 从 https://github.com/kkxwz/radarmoney 默认分支读取最新版 ego-background-setup，帮我配置 Ego Lite 后台浏览。保留系统默认浏览器，禁止接管桌面。两轮验收通过后，仅为当前 AI 设为默认。

### 做一期知识动画短视频

> 从 https://github.com/kkxwz/radarmoney 默认分支读取最新版 vibe-knowledge-video，帮我做一期讲沉没成本的竖屏知识动画，先给我两版脚本挑选。

更多用法见 [Skill 目录](skills/README.md)。如果 AI 无法访问 GitHub，可以下载对应的 Skill 文件夹，连同脚本和示例一起交给它。

### 可选的本地安装方式

- **Claude Code：** 把整个文件夹复制到 `~/.claude/skills/` 下，比如 `~/.claude/skills/vibe-knowledge-video/SKILL.md`，重开 Claude Code 后就能用。
- **claude.ai：** 把文件夹打包成 zip，在设置里的 Skills 页面上传。

手动安装的副本不会随仓库自动更新。需要新版时，请重新读取默认分支并核对版本。

## 使用前请注意

- 示例里用到的书籍、文章内容，各自有许可协议，用之前看清楚并按要求署名。
- 仓库不含任何有版权的配乐和商业字体，需要你自己准备。
- 数字、研究结论要回到原始来源核对，平台规则（比如收益时长门槛）会变，发布前重新查。
