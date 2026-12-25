# 模型调用、估值与额度规则

参考[成长计划使用指南](https://docs.cloudbase.net/ai/ai-inspire-plan-guide)和[调用来源治理公告](https://docs.cloudbase.net/ai/ai-inspire-plan-usage-governance)，核对日期为 2026-12-25。

## 一、调用来源与身份（2026-12-24 起收紧）

只有三类来源消耗成长计划额度：

1. 小程序基础库
2. 小程序调用云函数 / 云托管
3. 云开发控制台

前三类来源在活动额度内使用指定模型，无需另行启用。其他来源无法使用赠送额度，只有资源点套餐且模型已启用时才可能扣套餐，否则调用失败。

云函数/云托管必须以**本次调用的用户身份**发起请求，版本要求：

| SDK | 最低版本 | 位置 |
|---|---|---|
| 小程序基础库 | 3.15.1+（生文）、3.17.4+（生图） | 小程序 |
| wx-server-sdk | 4.0.3-beta.2+（4.x）或 5.0.1-beta.2+（5.x） | 云函数 |
| @cloudbase/node-sdk | 3.19.0+（3.x）或 4.2.2+（4.x） | 云函数、云托管 |
| @cloudbase/js-sdk | 3.11.3+ | 云函数、云托管 |

低于要求时 `user` 不生效，调用以管理员身份发出，无法识别为小程序来源。

## 二、先核对活动模型

按[活动页](https://docs.cloudbase.net/ai/ai-inspire-plan)二期清单，生文分组为 `cloudbase`，包括 `hy4-flash`、`hy4`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`。生图为 `hy-image-v3.5-preview`。写代码前重新核对，旧分组 `hunyuan-v3`、旧版生图 3.0 的参数不要沿用。

## 三、如何算参考成本

用[腾讯云 TokenHub 价格](https://cloud.tencent.com/document/product/1823/130055)作同型号付费对照。示例按 2026-12-25 查到的广州目录价，假设全部用完、无缓存命中、无额外折扣。重新报价时按实际地域、规格和用量更新，查不到当日价格就把下表标为历史示例。

| 用途 | 假设与算法 | 参考成本 |
| --- | --- | ---: |
| 生图 | `hy-image-v3.5-preview` 1K，100,000 张 × 0.15 元/张 | 15,000 元 |
| 生文 | `hy4-flash` 输入输出各 5 亿 Token，分别按每百万 0.5 元和 2 元，500 × 0.5 + 500 × 2 | 1,250 元 |
| 两项合计 | 只计模型用量 | 16,250 元 |

实际只生成 1,000 张同规格图片时，图片部分对照成本为 150 元。未使用的额度不计入已节省费用。环境和代金券另列，不重复相加，不把正式版透明图价格套给 preview 模型。

下列代码是独立片段。小程序端请先初始化云开发并放入异步函数，云托管片段放入已引入 SDK 的请求处理函数。参考图 URL 需换成有权使用且可访问的图片，实际测试只运行需要的一种调用。

## 四、生文模型调用

### 小程序端

```js
const model = wx.cloud.extend.AI.createModel('cloudbase')

const res = await model.generateText({
  model: 'deepseek-v4.1-flash',
  messages: [{ role: 'user', content: '你好' }],
})
```

### 云函数（wx-server-sdk）

```js
const cloud = require('wx-server-sdk')

cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV, timeout: 60000 })

exports.main = async (event, context) => {
  const userCloud = cloud.createNewInstance({
    env: cloud.DYNAMIC_CURRENT_ENV,
    user: { event, context },
  })
  const model = userCloud.ai().createModel('cloudbase')
  const res = await model.generateText({
    model: 'deepseek-v4.1-flash',
    messages: [{ role: 'user', content: '你好' }],
  })
  return { text: res.text }
}
```

用 `@cloudbase/node-sdk` 时把 `user` 传给 `init`。

### 云托管

```js
const userApp = tcb.init({
  env: process.env.TCB_ENV,
  user: { headers: req.headers },
})
const model = userApp.ai().createModel('cloudbase')
```

实例必须在请求处理函数里创建，不能放在模块顶层。用 `@cloudbase/js-sdk` 时 `init` 换成 `cloudbase.init`。

## 五、生图模型调用

### 小程序端（文生图 / 参考图生图）

```js
const model = wx.cloud.extend.AI.createModel({
  modelName: 'hy-image-v3.5-preview',
  modelPath: 'cloudbase/wand/hunyuan-image/v35-generation',
  extractPath: 'choices.0.delta.image',
})

// 文生图
const res1 = await model.generateText({
  model: 'hy-image-v3.5-preview',
  messages: [
    { role: 'user', content: [{ type: 'text', text: '一只在草地上的猫' }] },
  ],
})
const image1 = res1.choices[0].delta.image

// 参考图生图：content 中混排 text 与 image_url
const res2 = await model.generateText({
  model: 'hy-image-v3.5-preview',
  messages: [
    {
      role: 'user',
      content: [
        { type: 'text', text: '参考这张图的风格，画一只油画风格的猫' },
        { type: 'image_url', image_url: { url: 'https://example.com/reference.jpg' } },
      ],
    },
  ],
})
const image2 = res2.choices[0].delta.image
```

### 云函数

```js
const cloud = require('wx-server-sdk')

cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV, timeout: 150000 })

exports.main = async (event, context) => {
  const userCloud = cloud.createNewInstance({
    env: cloud.DYNAMIC_CURRENT_ENV,
    user: { event, context },
  })
  const imageModel = userCloud.ai().createImageModel('cloudbase')
  const res = await imageModel.generateImage({
    model: 'hy-image-v3.5-preview',
    messages: [
      { role: 'user', content: [{ type: 'text', text: '一只在草地上的猫' }] },
    ],
  })
  return { url: res.data[0].url }
}
```

### 云托管

```js
const userApp = tcb.init({
  env: process.env.TCB_ENV,
  user: { headers: req.headers },
})
const imageModel = userApp.ai().createImageModel('cloudbase')
```

返回链接可能过期，按需及时转存，保留生成标识。

## 六、Prompt 建议

- 描述主体细节：「一只橘猫」→「一只圆润可爱的橘猫，大眼睛，短腿」
- 指定风格：水彩、油画、赛博朋克、写实摄影
- 描述场景与光线：「阳光充足的咖啡馆」「黄金时段柔和侧光」
- 指定构图：特写、俯拍、远景、中心对称

## 七、额度查看与管理

- 生文 Token / 生图用量：云开发控制台 → AI 模型用量（`tcb.cloud.tencent.com/dev#/ai?tab=model-usage`），用量 80%/90%/100% 有公众号消息提醒
- 云开发套餐：`#/env/package-usage/basic`
- 代金券：腾讯云费用中心 → 优惠管理 → 代金券

## 八、身份、耗尽与并发

- 传了 `user` 却报 `INVALID_PARAM` 时，检查是否由小程序发起，云函数是否传入本次事件和上下文，云托管是否收到用户上下文。获取用户令牌失败不会回退到管理员身份。不要打印完整请求头或令牌。

- Token 耗尽：不会在套餐外单独收费，改用套餐抵扣；需把环境切换为**资源点套餐**（`#/env/package-usage/basic`），否则配额制套餐直接调用失败
- 生图耗尽：云开发套餐暂不抵扣生图额度，也没有生图资源包，暂停生图并说明替代方案的费用，用户同意后才切换
- 并发超限 `EXCEED_CONCURRENT_REQUEST_LIMIT`：前端排队节流，明确被限流时有限次退避重试，结果未知时先查记录以免重复消耗；业务确实需要可扫码联系官方申请调高并发
