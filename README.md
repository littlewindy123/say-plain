# Gemini 讲人话

在同一条回复里，上面看助手原回答，下面看 **Gemini 网页第一次返回的完整解释**。Gemini 写多长就展示多长。每个人用自己的 Gemini 账号。以下步骤适用于能操作网页的 Codex 桌面端。

## 第一次怎么启动

**第一步，在 Codex 聊天里粘贴这句话安装。**

```text
用 $skill-installer 安装 https://github.com/littlewindy123/gemini-plain-language-skill/tree/main/skills/gemini-plain-language
```

**第二步，安装后的下一轮发送这句话。**

```text
启动 Gemini 讲人话
```

助手会打开 Gemini 网页。第一次使用时，按网页提示登录你自己的账号，已经登录就直接复用。它用“报表已同步，金额一致性尚未核验。”做一次演示。看到原句和 **Gemini 原版回复** 同时出现，就启动成功了。也可以直接点名 `$gemini-plain-language`。

**一个项目接着用一条 Gemini 对话。** 原标签开着就直接续聊。关掉标签后，下次会按原网址打开那条对话。在同一项目里换一个 Codex 聊天，也会沿用它。第一次没有旧对话，或确认原对话已丢失时，才新建。登录失效或网络超时时，原网址会保留。

项目和网址的对应关系记在自己电脑上。要让助手换个聊天也能记住，请使用能运行 Python 3 的客户端。只能操作网页的客户端，仍可沿用当前聊天里已经确认的 Gemini 对话。

## 日常怎么用

| 你在聊天里说 | 会发生什么 |
| --- | --- |
| 用 Gemini 讲人话解释你刚才的回答 | 把那条回答交给 Gemini，再把两份原文一起带回来。 |
| 开启每轮翻译 | 助手为你保存个人设置，以后每轮带上 Gemini 回复。也可以说“只在这个项目开启每轮翻译”。 |
| 这轮用网页当前选的模型 | 使用你在 Gemini 网页所选的模型。默认偏好是 Hydrogen，思考级别“高”。 |
| 这轮不用翻译 | 这次只看助手原回答。 |
| 关闭每轮翻译 | 助手帮你关闭自动发送，仍可随时按次调用。 |

点击安装只会添加技能。“开启每轮翻译”表示同意把本轮必要的两三句项目背景和遮去凭据的原回答发给 Gemini。网页掉线、超时或指定模型不可用时，仍然给你原回答，并写明这一轮为什么没有译文。如果你的账号没有 Hydrogen 高，可以用“按网页当前模型启动”试用。

## 其他安装方式

使用支持 Agent Skills 的其他助手时，可用通用安装命令选择目标客户端。自动收发还需要该客户端能操作你已登录的 Gemini 网页。实际验证过的浏览器是 Codex 桌面端的侧边栏。[安装工具说明](https://github.com/vercel-labs/skills)

```sh
npx skills add littlewindy123/gemini-plain-language-skill --skill gemini-plain-language
```

也可以[下载技能 ZIP](https://github.com/littlewindy123/gemini-plain-language-skill/releases/latest/download/gemini-plain-language.zip)，将解压得到的 `gemini-plain-language` 文件夹放入客户端的技能目录。
