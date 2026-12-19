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
| 知识动画短视频 | [`skills/vibe-knowledge-video`](skills/vibe-knowledge-video/) | 无配音、靠文字卡和音乐卡拍讲知识点的竖屏短视频，适合抖音 #Vibe知识大赏、TikTok、YouTube Shorts | X 长文（即将发布） |
| Ego Lite 后台浏览 | [`skills/ego-background-setup`](skills/ego-background-setup/) | 让本机 AI 独立填表、查网页，保留你的鼠标和键盘 | [复制指令](skills/ego-background-setup/README.md) |

## 怎么用 skill

每个 skill 是一个文件夹，核心是里面的 `SKILL.md`。

- **多 Agent 后台浏览**，把下方指令发给能运行本机命令的 AI 工具。

  > 读取 https://raw.githubusercontent.com/kkxwz/radarmoney/main/skills/ego-background-setup/SKILL.md 识别当前 AI、系统和浏览器，配置 Ego Lite。保留默认浏览器，禁用桌面回退，验收通过后仅为当前 AI 设为默认。

- **Claude Code：** 把整个文件夹复制到 `~/.claude/skills/` 下，比如 `~/.claude/skills/vibe-knowledge-video/SKILL.md`，重开 Claude Code 后就能用。
- **claude.ai：** 把文件夹打包成 zip，在设置里的 Skills 页面上传。

装好后直接跟 Claude 说你要做什么，比如「用 vibe-knowledge-video 做一期讲沉没成本的视频」。

## 使用前请注意

- 示例里用到的书籍、文章内容，各自有许可协议，用之前看清楚并按要求署名。
- 仓库不含任何有版权的配乐和商业字体，需要你自己准备。
- 数字、研究结论要回到原始来源核对，平台规则（比如收益时长门槛）会变，发布前重新查。
