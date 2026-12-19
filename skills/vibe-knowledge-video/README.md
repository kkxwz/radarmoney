# vibe-knowledge-video：知识动画短视频

没有配音，只靠一屏一句的文字卡、数字动画和音乐卡拍，把一个反直觉的知识点讲清楚。风格参考抖音 #Vibe知识大赏，节奏和画面按自己的口味调过。

![第一期封面](examples/01-不要浪费时间/cover-3x4.png)

## 它会让 Claude 做什么

1. **选题和脚本：** 一期只讲一个点，按「直觉 → 推翻 → 数字揭示 → 金句」写 2 到 3 版脚本给你挑，并自检有没有反直觉开头、具体数字和能转述的金句。
2. **节奏：** 按每张卡能读的时间排（短句约 1.4 秒、长句和数字约 1.9 秒），时长落在平台收益门槛之上 2 到 5 秒。
3. **画面：** Python + Pillow 逐帧渲染，ffmpeg 合成，第一帧就是封面。
4. **卡拍：** 每换一首歌都用 librosa 实测 BPM 和重拍，转场和数字弹出卡在拍上，导出后用程序核对误差。
5. **自查：** 可读时间、安全区、总时长、卡拍误差、首帧和淡出，全部用程序检查。
6. **交付：** 每期一个文件夹，带配乐版、无配乐版、封面（3:4 和 4:3）、发布文案和能一键重建的源码。

完整规则在 [`SKILL.md`](SKILL.md)。

## 使用

把下面这句话发给能访问 GitHub 的 AI，按需替换主题和平台。

> 从 https://github.com/kkxwz/radarmoney 默认分支读取最新版 vibe-knowledge-video，帮我做一期讲沉没成本的竖屏知识动画，先给我两版脚本挑选。

Claude 会先跟你确认内容来源和许可、系列名、选题、配乐、目标平台门槛和本机字体，再开始写脚本。

## 可选的本地安装

- **Claude Code：** 把这个文件夹复制到 `~/.claude/skills/vibe-knowledge-video/`。
- **claude.ai：** 把这个文件夹打包成 zip，在设置里的 Skills 页面上传。

## 需要的环境

- Python 3，库：`pillow`、`numpy`、`soundfile`、`librosa`
- `ffmpeg`
- 中文字体。示例用的是 Noto Sans CJK / Noto Serif CJK（SIL Open Font License，可免费使用），路径按你的电脑改。
- 配乐自己准备。抖音、TikTok 可以导出无配乐版，在平台 App 里选热门音乐。

## 示例：第一期「不要浪费时间」

[`examples/01-不要浪费时间/`](examples/01-不要浪费时间/) 是样片的源码，是这套 skill 定稿前的早期版本，结构可以参考，细节以 `SKILL.md` 为准：

- `render2.py`：逐帧渲染正片（`python render2.py out.mp4`，或在后面加秒数导出单帧预览图）。
- `sfx2.py`：按同一节拍网格合成转场、弹出、计数音效（`python sfx2.py sfx.wav 时长秒数`）。
- `cover.py`：生成 3:4 和 4:3 封面（`python cover.py 输出文件夹`）。

这一版的节拍网格（每拍 1.0628 秒）来自开源项目 [gnipbao/vibe-zhishi](https://github.com/gnipbao/vibe-zhishi) 的说法，没有用原曲实测过。换成你的配乐时，按 `SKILL.md` 第 5 节重新测。

### 内容署名

示例内容改编自《高性价比人生指南》第 4 节「不要浪费时间」第 1、3、4 条，[eternity4719/HowToLiveBetter](https://github.com/eternity4719/HowToLiveBetter)，许可 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。改动：节选三条，改写成文字卡并制作成动画，依据 2026-12-17 的版本。

研究出处：Buehler, Griffin & Ross (1994)；Gollwitzer & Sheeran (2006)；Arkes & Blumer (1985)。
