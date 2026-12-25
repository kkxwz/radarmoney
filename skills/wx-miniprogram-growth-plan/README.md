# 微信小程序成长计划领取指南

个人开发者能不能参加？腾讯云账号列表为空怎么办？领完后，怎么确认一次生图用的是赠送额度？这个 Skill 帮你从当前卡住的那一步继续。

[官方活动页](https://docs.cloudbase.net/ai/ai-inspire-plan)列出的 2026 年二期权益为 **10 亿 Token 和 10 万张生图额度**。二期截至 **2026 年 12 月 31 日**，资源包从申请成功起有效 6 个月。活动有变化时以官方页面和你的账号为准。

## 复制这句话给 AI

适用于能访问 GitHub 并管理本地技能的 WorkBuddy、Codex 等工具。

> 从 https://github.com/kkxwz/radarmoney 默认分支读取最新版 wx-miniprogram-growth-plan，只把这个技能和配套文件安装到当前 AI。已有同名技能先问我。安装后先查活动是否开放，再帮我判断能否报名，先别提交或领取。

安装只会增加一份操作指南。报名要使用你自己的小程序账号，领取后不能更换腾讯云账号或环境。WorkBuddy、Codex 等工具直接调用模型无法抵扣活动额度，详见[官方调用规则](https://docs.cloudbase.net/ai/ai-inspire-plan-usage-governance)。

## 也可以在终端安装

**WorkBuddy** 用户在 macOS 或 Linux 上安装 Git 后，复制下面一行。遇到已有同名目录会停止。

```bash
(t=$(mktemp -d) && cd "$t" && git clone -q --depth 1 https://github.com/kkxwz/radarmoney.git . && s=wx-miniprogram-growth-plan && test -f "skills/$s/SKILL.md" && mkdir -p "$HOME/.workbuddy/skills" && mkdir "$HOME/.workbuddy/skills/$s" && cp -R "skills/$s/." "$HOME/.workbuddy/skills/$s/" && echo "已安装 $s")
```

**Codex** 用户安装 Node.js 22.20.0 或更高版本及 Git 后，复制下面一行。它会使用 [skills CLI](https://github.com/vercel-labs/skills) 全局安装，已有同名技能请先备份。

```bash
npx --yes skills@1.12.2 add kkxwz/radarmoney --skill wx-miniprogram-growth-plan -a codex -g -y --no-telemetry
```

安装后新开对话试试下方的问题。也可以手动将整个 `wx-miniprogram-growth-plan` 目录放进 `~/.workbuddy/skills/` 或项目的 `.workbuddy/skills/`，保留 `references/`。本地副本不会自动更新。

## 可以直接问

- 我是个人开发者，只有公众号，想做个海报小程序，下一步怎么走？
- 我参加过一期，怎么查补发额度和到期时间？
- 账号能选，环境 ID 却是空的，需要先花钱吗？
- 每月只生成 200 张图，六个月大约能省多少？
- 云函数能返回图片，为什么赠送额度没扣？

[技能入口](SKILL.md) · [报名与到账](references/enrollment.md) · [估值、调用示例与排错](references/ai-calls.md)

资料核对日期为 2026 年 12 月 25 日。使用前请复核[活动细则](https://docs.cloudbase.net/ai/ai-inspire-plan)、[模型指南](https://docs.cloudbase.net/ai/ai-inspire-plan-guide)和[参考价格](https://cloud.tencent.com/document/product/1823/130055)。
