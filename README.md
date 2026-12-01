# 说人话 · SayPlain

![说人话 SayPlain，深蓝和琥珀色的两层对话气泡](assets/sayplain-cover.webp)

**让你自己的 Gemini 网页把 Codex 的技术回答讲成大白话。** 在同一条回复里，先看 Codex 原回答，再看 Gemini 第一次写完的完整解释。

SayPlain is a Codex Skill that shows a technical reply and its plain-language explanation together, using your own signed-in Gemini web session. No Gemini API key is required.

[安装与启动](#安装与启动) · [看一组对照](#对照示例) · [常见问题](#常见问题)

## 安装与启动

已实测的是能操作侧栏网页的 Codex 桌面端。使用你自己的 Gemini 网页账号即可，无需 Gemini API Key。

**在 Codex 对话框里发送这句话安装。**

~~~text
用 $skill-installer 安装 https://github.com/littlewindy123/say-plain/tree/main/skills/gemini-plain-language
~~~

**安装后的下一轮对话，发送这句话启动。**

~~~text
启动 SayPlain
~~~

你也可以说“启动说人话”。老用户可以继续用原来的“启动 Gemini 讲人话”或 `$gemini-plain-language`。首次使用时，按网页提示登录自己的 Gemini 账号。默认只试跑一次。看到示例原句和下方紧跟的网页解释，就说明启动成功。

### 其他安装方式

支持 Agent Skills 的其他客户端也可以安装。要自动收发，还需要客户端能操作已登录的 Gemini 网页。用命令行安装时，在安装工具里选择目标客户端即可。[安装工具说明](https://github.com/vercel-labs/skills)

~~~bash
npx skills add littlewindy123/say-plain --skill gemini-plain-language
~~~

也可以下载最新 ZIP，将解压得到的 `gemini-plain-language` 文件夹放入客户端的技能目录。[下载技能 ZIP](https://github.com/littlewindy123/say-plain/releases/latest/download/gemini-plain-language.zip)

## 对照示例

![同一条回复中的 Codex 原回答和 Gemini 大白话示例](assets/reply-example.webp)

<details>
<summary>查看或复制图中的文字</summary>

**Codex 原回答**

> 报表已同步，金额一致性尚未核验。

**Gemini 大白话（示例）**

> 报表已经同步了。两边的金额还没核对。

</details>

## 日常指令

| 想做什么 | 在聊天里说 |
| --- | --- |
| 临时解释刚收到的回答 | `用 SayPlain 解释你刚才的回答` |
| 以后每轮都附上大白话解释 | `开启每轮翻译` |
| 仅在当前项目自动翻译 | `只在这个项目开启每轮翻译` |
| 跳过当前这一轮 | `这轮不用翻译` |
| 查看开关、作用范围和模型偏好 | `查看翻译设置` |
| 关闭自动翻译，改回按需使用 | `关闭每轮翻译` |
| 使用网页上已经选好的模型 | `这轮用网页当前选的模型` |

## 常见问题

### 发给 Gemini 网页端的内容有哪些？

网页提示词是“用大白话解释GPT的回答”，后面附上两三句必要的项目背景，以及遮去密码、令牌等凭据的原回答。开启每轮翻译，表示你同意以后每轮发送这些材料。返回时会原样展示 Gemini 网页端第一次写完的完整回复。[技能说明](skills/gemini-plain-language/SKILL.md) · [每轮翻译设置](skills/gemini-plain-language/references/automatic-mode.md)

### 关掉标签页，或新建 Codex 聊天，还能接着聊吗？

默认每个项目记一条 Gemini 对话，项目对应的网址保存在自己的电脑上。实测在 Codex 桌面侧栏关掉原标签页后，下一轮按保存的网址重新打开，之前的聊天记录还在，新的回复接在上一轮下面。

在同一个项目里另开 Codex 聊天，跨聊天记住网址需要本机能运行 Python 3。只支持网页操作的客户端，可以沿用当前聊天里已确认的对话。网络中断或登录过期时会保留原网址。只有在原账号下确认旧对话确实找不到，才会新建。[对话恢复规则](skills/gemini-plain-language/references/project-session.md)

### 账号里没有 Hydrogen 高，怎么办？

默认偏好是 Hydrogen 模型的高思考等级。账号里没有这个选项，或者想临时换模型，先在 Gemini 网页上选好，再说“这轮用网页当前选的模型”。

### Gemini 登录失效或网页超时，原回答会丢吗？

Codex 会完整保留原回答，并在下方说明这一轮为什么没取到 Gemini 的解释。

[查看版本发布记录](https://github.com/littlewindy123/say-plain/releases)
