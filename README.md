# Gemini 讲人话

让 Gemini 网页把 Codex 的技术回答再讲一遍。你在同一条回复里可以对照原回答和通俗版。适用于能操作网页的 Codex 桌面端，使用你已登录的 Gemini 账号。

**输出示例**

> **Codex 原回答**
>
> 报表已同步，金额一致性尚未核验。
>
> **Gemini 通俗版**
>
> 报表已经拿到了。里面的钱数对不对，还没和原始账单对过。

## 安装和试用

在 Codex 里发送下面这句话，安装本版本。

```text
用 $skill-installer 安装 https://github.com/littlewindy123/gemini-plain-language-skill/tree/v0.1.0/skills/gemini-plain-language
```

在 Codex 侧边栏打开 Gemini 网页并登录。下一轮可以这样试用。

```text
用 $gemini-plain-language 解释你刚才的回答，把原文和 Gemini 的通俗版一起给我。
```

默认选择 **Hydrogen，思考级别“高”**。你可以说“这轮用网页当前选的模型”，也可以直接指定网页提供的其他模型或档位。使用侧栏网页无需自建浏览器扩展或配置 API 密钥。

## 每一轮都用

希望所有项目都生效时，把下面这段写进个人 `AGENTS.md`。只想用于一个项目，就写进该项目的 `AGENTS.md`。这段规则同时说明了你同意发给 Gemini 的内容。

> 每轮最终文字答复前使用 `$gemini-plain-language`。我同意把这轮必要的两三句项目背景和遮去凭据的原回答发给我已登录的 Gemini 网页，默认用 Hydrogen 的高思考等级。先展示 Codex 原回答，再展示 Gemini 通俗版。我说“这轮不用翻译”时跳过。

启用后，在新聊天里照常提问即可。要长期关闭，移除上面这条个人或项目规则。网页掉线、指定模型不可用或等待超时时，仍会显示 Codex 原回答，并在译文位置说明原因。
