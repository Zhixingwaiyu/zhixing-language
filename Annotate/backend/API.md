
> 基础地址：`http://<host>:<port>`
> 所有接口均支持跨域（CORS 已全局开放）
> 请求体格式：`Content-Type: application/json`（文件上传除外）

---

## 目录

- [通用说明](#通用说明)
- [零、认证模块](#零认证模块)
- [一、文档模块](#一文档模块)
- [二、划词模块](#二划词模块)
- [三、词典模块](#三词典模块)
- [四、对话模块](#四对话模块)
- [五、收藏模块](#五收藏模块)
- [六、系统接口](#六系统接口)
- [附录：SSE 流式对接说明](#附录sse-流式对接说明)



## 通用说明

### 语言代码

| 代码 | 语言     |
|------|----------|
| `en` | 英语     |
| `es` | 西班牙语 |
| `fr` | 法语     |
| `ru` | 俄语     |

### 认证方式

需要鉴权的接口须在请求头中携带 `access_token`：

```
Authorization: Bearer <access_token>
```

token 通过 [零、认证模块](#零认证模块) 的登录接口获取，有效期 **24 小时**。

### 错误响应格式

所有接口在出错时返回统一格式：

```json
{
  "error": "错误描述"
}
```

| HTTP 状态码 | 含义               |
|-------------|--------------------|
| 400         | 参数错误           |
| 401         | 未认证或 token 无效|
| 403         | 账号被禁用         |
| 404         | 资源不存在         |
| 409         | 资源冲突（如重复注册）|
| 500         | 服务端内部错误     |



## 零、认证模块

### 0.1 注册

`POST /api/auth/register`

**请求体：**

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "Abc12345"
}
```

| 字段       | 类型   | 必填 | 说明                                  |
|------------|--------|------|---------------------------------------|
| `username` | string | 是   | 用户名，3-64 位                       |
| `email`    | string | 是   | 邮箱                                  |
| `password` | string | 是   | 密码，≥ 8 位，须包含字母和数字        |

**成功响应 `201`：**

```json
{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com",
  "auth_provider": "local",
  "create_time": 1711000000.0,
  "last_login": null
}
```

**错误：**

| 状态码 | 原因             |
|--------|------------------|
| 400    | 参数缺失或密码太弱 |
| 409    | 用户名或邮箱已被注册 |

---

### 0.2 登录

`POST /api/auth/login`

**请求体：**

```json
{
  "username_or_email": "alice",
  "password": "Abc12345"
}
```

| 字段                | 类型   | 必填 | 说明             |
|---------------------|--------|------|------------------|
| `username_or_email` | string | 是   | 用户名或邮箱均可 |
| `password`          | string | 是   | 密码             |

**成功响应 `200`：**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 86400
}
```

| 字段            | 说明                         |
|-----------------|------------------------------|
| `access_token`  | 用于接口鉴权，有效期 24 小时 |
| `refresh_token` | 用于换取新 token，有效期 30 天|
| `expires_in`    | access_token 有效秒数        |

**错误：**

| 状态码 | 原因                       |
|--------|----------------------------|
| 401    | 用户名或密码错误（不区分） |
| 403    | 账号已被禁用               |

---

### 0.3 刷新 Token

`POST /api/auth/refresh`

access_token 过期后，用 refresh_token 换取新的 access_token，无需重新登录。

**请求头：**

```
Authorization: Bearer <refresh_token>
```

**成功响应 `200`：**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 86400
}
```

> 注意：请传 **refresh_token**，不是 access_token，否则返回 401。

---

### 0.4 获取当前用户信息

`GET /api/auth/me`

**需要认证**

**请求头：**

```
Authorization: Bearer <access_token>
```

**成功响应 `200`：**

```json
{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com",
  "auth_provider": "local",
  "create_time": 1711000000.0,
  "last_login": 1711050000.0
}
```

---

### 0.5 登出

`POST /api/auth/logout`

**需要认证**

客户端收到响应后，应清除本地存储的 token。

**成功响应 `200`：**

```json
{ "message": "已登出" }
```

---

### Token 使用说明

```
登录 → 获得 access_token（24h）+ refresh_token（30d）
          │
          ├─ 每次 API 请求携带 access_token
          │
          └─ access_token 过期后 → 用 refresh_token 调 /refresh 换新的
                                          │
                                          └─ refresh_token 也过期 → 重新登录
```



## 一、文档模块

### 1.1 上传学习材料

`POST /api/upload`

接收文件、纯文本或 URL，提取文字并生成学习资料。
支持三种输入方式（三选一），优先级：文件 > 纯文本 > URL。

**请求格式：** `multipart/form-data`

| 字段            | 类型   | 必填 | 说明                                              |
|-----------------|--------|------|---------------------------------------------------|
| `file`          | File   | 否   | 上传文件，支持 `.txt` `.md` `.csv` `.pdf` `.jpg` `.jpeg` `.png` |
| `raw_text`      | string | 否   | 直接粘贴的文本内容                                |
| `url`           | string | 否   | 网页 URL（自动抓取并提取正文）                    |
| `target_language` | string | 否 | 目标语言（默认 `Spanish`）                       |
| `level`         | string | 否   | 学习级别：`beginner` / `intermediate` / `advanced`（默认 `beginner`）|
| `purpose`       | string | 否   | 学习目的（如 "旅游" "商务"）                      |
| `user_id`       | string | 否   | 用户 ID（默认 `test_user`）                       |
| `title`         | string | 否   | 文档标题（默认 `Untitled`）                       |

**成功响应 `200`：**

```json
{
  "id": 1,
  "message": "Success",
  "sentences": [
    {
      "sentence_id": "s1",
      "text": "Hola, ¿cómo estás?",
      "tokens": [
        {
          "token_id": "s1_t0",
          "text": "Hola",
          "lemma": "hola",
          "pos": "INTJ",
          "start_char": 0,
          "end_char": 4
        }
      ]
    }
  ]
}
```

> `sentences` 建议前端缓存，后续划词查询需要用到。



### 1.2 文档列表

`GET /api/list`

**查询参数：**

| 参数      | 类型   | 必填 | 说明                    |
|-----------|--------|------|-------------------------|
| `user_id` | string | 否   | 用户 ID（默认 `test_user`）|

**成功响应 `200`：**

```json
[
  {
    "id": 1,
    "title": "Mi primera lección",
    "create_time": 1711000000.0
  }
]
```



### 1.3 获取文档详情

`GET /api/query/<doc_id>`

**路径参数：** `doc_id` — 文档 ID（整数）

**查询参数：**

| 参数      | 类型   | 必填 | 说明                    |
|-----------|--------|------|-------------------------|
| `user_id` | string | 否   | 用户 ID（默认 `test_user`）|

**成功响应 `200`：**

```json
{
  "id": 1,
  "user_id": "test_user",
  "title": "Mi primera lección",
  "source_type": "file",
  "target_language": "Spanish",
  "level": "beginner",
  "purpose": null,
  "text_length": 1024,
  "material": { },
  "sentences": [ ],
  "create_time": 1711000000.0
}
```



## 二、划词模块

> 适用场景：用户在阅读文档时，通过字符位置或 token ID 查询某个词。
> 依赖上传时返回的 `sentences` 数据（需在服务端缓存或前端传回）。

### 2.1 按位置划词（本地数据）

`POST /api/word/lookup`

**请求体：**

```json
{
  "char_pos": 5,
  "doc_id": 1,
  "language": "spanish"
}
```

| 字段       | 类型    | 必填 | 说明                              |
|------------|---------|------|-----------------------------------|
| `char_pos` | integer | 是   | 用户点击位置的字符偏移量          |
| `doc_id`   | integer | 是   | 文档 ID                           |
| `language` | string  | 否   | 语言名称（默认 `spanish`）        |

**成功响应 `200`：**

```json
{
  "basic": {
    "word": "hola",
    "lemma": "hola",
    "pos": "INTJ",
    "morph": "",
    "sentence": "Hola, ¿cómo estás?"
  },
  "definitions": [
    { "pos": "感叹词", "definition": "你好", "example": "¡Hola! ¿Cómo estás?" }
  ],
  "examples": [ ],
  "conjugations": { },
  "has_more": false,
  "_time": 12
}
```

> `has_more: true` 表示本地词库内容不足，前端可显示"更多"按钮，触发 2.2 接口。

---

### 2.2 深度解析（LLM）

`POST /api/word/deep`

用于用户点击"更多"时，触发 LLM 返回丰富解释。

**请求体：**

```json
{
  "token_id": "s1_t0",
  "doc_id": 1,
  "language": "spanish"
}
```

| 字段       | 类型   | 必填 | 说明             |
|------------|--------|------|------------------|
| `token_id` | string | 是   | 来自 sentences 的 token_id |
| `doc_id`   | integer| 是   | 文档 ID          |
| `language` | string | 否   | 语言名称（默认 `spanish`）|

**成功响应 `200`：**

```json
{
  "explanation": "**hola** 是西班牙语中最常用的问候语...",
  "source": "llm"
}
```

---

## 三、词典模块

> 适用场景：独立词典查询，不依赖文档上下文。
> 查询优先级：本地词库 → LLM 补充。

### 3.1 单词查询

`POST /api/dict/lookup`

**请求体：**

```json
{
  "word": "abandon",
  "language": "en",
  "lemma": "abandon"
}
```

| 字段       | 类型   | 必填 | 说明                              |
|------------|--------|------|-----------------------------------|
| `word`     | string | 是   | 查询的词（原始词形）              |
| `language` | string | 是   | 语言代码 `en` / `es` / `fr` / `ru` |
| `lemma`    | string | 否   | 词根原形，可提高本地库命中率      |

**成功响应 `200`：**

```json
{
  "word": "abandon",
  "language": "en",
  "found": true,
  "source": "local",
  "definitions": [
    {
      "pos": "及物动词",
      "definition": "放弃；遗弃",
      "example": "He abandoned the project.",
      "phonetic": "/əˈbændən/"
    }
  ],
  "_ms": 3
}
```

| `source` 值  | 含义               |
|--------------|--------------------|
| `local`      | 来自本地 FreeDict/ECDICT 词库 |
| `llm`        | 本地未找到，由 LLM 补充 |
| `not_found`  | 未找到             |

---

### 3.2 深度解析

`POST /api/dict/deep`

强制调用 LLM，返回音标、多义项、搭配、用法说明。

**请求体：**

```json
{
  "word": "abandon",
  "language": "en",
  "context": "He abandoned the project halfway through.",
  "pos": "VERB"
}
```

| 字段       | 类型   | 必填 | 说明                |
|------------|--------|------|---------------------|
| `word`     | string | 是   | 单词                |
| `language` | string | 是   | 语言代码            |
| `context`  | string | 否   | 上下文句子          |
| `pos`      | string | 否   | 词性（如 `VERB` `NOUN`）|

**成功响应 `200`：**

```json
{
  "word": "abandon",
  "pronunciation": "/əˈbændən/",
  "pos": "动词",
  "definitions": [
    {
      "meaning": "放弃，抛弃（计划、想法）",
      "example": "They abandoned the plan due to lack of funding.",
      "example_zh": "由于资金不足，他们放弃了这个计划。"
    }
  ],
  "collocations": ["abandon hope", "abandon ship", "abandon a project"],
  "notes": "abandon 强调彻底放弃，语气比 give up 更正式。",
  "source": "llm_deep",
  "_ms": 1240
}
```

---

### 3.3 支持的语言列表

`GET /api/dict/languages`

**响应 `200`：**

```json
{
  "supported": [
    { "code": "en", "name": "英语" },
    { "code": "es", "name": "西班牙语" },
    { "code": "fr", "name": "法语" },
    { "code": "ru", "name": "俄语" }
  ],
  "default": "en"
}
```

---

### 3.4 词库统计

`GET /api/dict/stats`

**响应 `200`：**

```json
{
  "dict_path": "config/dictionaries",
  "counts": {
    "en": 48134,
    "es": 4497,
    "fr": 8248,
    "ru": 42283
  }
}
```

---

## 四、对话模块

### 4.1 自由对话（流式）

`POST /api/chat/send`

用户与 LLM 进行多轮语言学习对话，支持注入当前阅读文档作为上下文。

**请求体：**

```json
{
  "session_id": "abc123",
  "message": "abandon 和 give up 有什么区别？",
  "language": "en",
  "doc_context": "After months of work, he decided to abandon the project."
}
```

| 字段          | 类型   | 必填 | 说明                                     |
|---------------|--------|------|------------------------------------------|
| `session_id`  | string | 否   | 会话 ID（不传则自动生成，请存储以维持多轮）|
| `message`     | string | 是   | 用户消息                                 |
| `language`    | string | 否   | 正在学习的语言代码（默认 `en`）          |
| `doc_context` | string | 否   | 当前阅读的段落（注入上下文，建议传）     |

**响应：** `text/event-stream`（SSE 流式）

```
data: {"type": "ping"}

data: {"type": "delta", "content": "abandon"}

data: {"type": "delta", "content": " 强调彻底放弃..."}

data: {"type": "done", "session_id": "abc123"}
```

| `type` 值 | 含义                          |
|-----------|-------------------------------|
| `ping`    | 连接建立确认帧（首帧，立即到达）|
| `delta`   | 文字片段，逐块追加即可        |
| `done`    | 结束，携带 `session_id`       |
| `error`   | 出错，携带 `message`          |

---

### 4.2 自由对话（同步）

`POST /api/chat/send/sync`

同 4.1，但一次性返回完整回复，适合对实时性要求不高的场景。

**请求体：** 同 4.1

**响应 `200`：**

```json
{
  "reply": "abandon 和 give up 都表示放弃，但...",
  "session_id": "abc123"
}
```

---

### 4.3 划词/划句上下文分析（流式）

`POST /api/chat/analyze`

用户在阅读材料中选中词或句子，结合所在句子/段落做深度分析。
**分析结果会结合上下文，而不是孤立解释。**

**请求体：**

```json
{
  "selected": "abandoned",
  "language": "en",
  "sentence": "He abandoned the project halfway through.",
  "paragraph": "After months of hard work and countless setbacks, he abandoned the project halfway through, leaving the team in disarray.",
  "type": "auto"
}
```

| 字段        | 类型   | 必填 | 说明                                         |
|-------------|--------|------|----------------------------------------------|
| `selected`  | string | 是   | 用户选中的词或句子                           |
| `language`  | string | 是   | 材料的语言代码                               |
| `sentence`  | string | 建议 | 选中内容所在的**完整句子**（提升分析质量）   |
| `paragraph` | string | 否   | 选中内容所在的**段落**（更完整的上下文）     |
| `type`      | string | 否   | `word` / `sentence` / `auto`（默认 `auto`，按长度自动判断）|

**响应：** `text/event-stream`，格式同 4.1。

---

### 4.4 划词/划句上下文分析（同步）

`POST /api/chat/analyze/sync`

同 4.3，一次性返回完整分析结果。

**请求体：** 同 4.3

**响应 `200`：**

```json
{
  "analysis": "## abandoned（在本文语境中）\n\n1. **语境含义**..."
}
```

---

### 4.5 获取会话历史

`GET /api/chat/history/<session_id>`

**路径参数：** `session_id` — 会话 ID

**响应 `200`：**

```json
{
  "session_id": "abc123",
  "history": [
    { "role": "user",      "content": "abandon 和 give up 有什么区别？" },
    { "role": "assistant", "content": "abandon 更正式，强调彻底放弃..." }
  ]
}
```

> 历史中不包含 system 提示词。

---

### 4.6 清空会话

`DELETE /api/chat/session/<session_id>`

**响应 `200`：**

```json
{ "message": "会话 abc123 已清空" }
```

---

## 五、收藏模块

### 5.1 添加收藏

`POST /api/chat/bookmark`

收藏生词或句子，自动去重（同用户同内容同语言只保存一条）。

**请求体：**

```json
{
  "user_id": "user_001",
  "content": "abandon",
  "item_type": "word",
  "sentence": "He abandoned the project halfway through.",
  "paragraph": "After months of hard work...",
  "language": "en",
  "doc_id": 1,
  "note": "半途而废，和 give up 区别记一下"
}
```

| 字段        | 类型    | 必填 | 说明                                |
|-------------|---------|------|-------------------------------------|
| `user_id`   | string  | 否   | 用户 ID（默认 `test_user`）         |
| `content`   | string  | 是   | 收藏的词或句子                      |
| `item_type` | string  | 否   | `word`（默认）或 `sentence`         |
| `sentence`  | string  | 否   | 所在句子（保留上下文）              |
| `paragraph` | string  | 否   | 所在段落                            |
| `language`  | string  | 否   | 语言代码（默认 `en`）               |
| `doc_id`    | integer | 否   | 关联文档 ID                         |
| `note`      | string  | 否   | 用户笔记                            |

**成功响应：**

- 新建 `201`：`{"id": 1, "message": "收藏成功"}`
- 已存在 `200`：`{"id": 1, "message": "已在收藏中"}`

---

### 5.2 收藏列表

`GET /api/chat/bookmark`

**查询参数：**

| 参数        | 类型    | 必填 | 说明                        |
|-------------|---------|------|-----------------------------|
| `user_id`   | string  | 否   | 用户 ID（默认 `test_user`） |
| `language`  | string  | 否   | 按语言筛选                  |
| `item_type` | string  | 否   | 按类型筛选 `word`/`sentence`|
| `page`      | integer | 否   | 页码（默认 `1`）            |
| `per_page`  | integer | 否   | 每页数量（默认 `20`，最大 `100`）|

**响应 `200`：**

```json
{
  "total": 42,
  "page": 1,
  "per_page": 20,
  "items": [
    {
      "id": 1,
      "user_id": "user_001",
      "item_type": "word",
      "content": "abandon",
      "sentence": "He abandoned the project halfway through.",
      "paragraph": "After months of hard work...",
      "analysis": "## abandoned（在本文语境中）...",
      "note": "半途而废，和 give up 区别记一下",
      "language": "en",
      "doc_id": 1,
      "create_time": 1711000000.0
    }
  ]
}
```

---

### 5.3 删除收藏

`DELETE /api/chat/bookmark/<id>`

**路径参数：** `id` — 收藏 ID

**查询参数：** `user_id`（默认 `test_user`）

**响应 `200`：**

```json
{ "message": "已删除" }
```

---

### 5.4 更新笔记 / 存入分析结果

`PUT /api/chat/bookmark/<id>/note`

用于用户编辑笔记，或将 4.3/4.4 返回的分析结果存入收藏。

**请求体：**

```json
{
  "user_id": "user_001",
  "note": "更新后的笔记",
  "analysis": "## abandoned\n\n1. **语境含义**..."
}
```

| 字段       | 类型   | 必填 | 说明                    |
|------------|--------|------|-------------------------|
| `user_id`  | string | 否   | 用户 ID                 |
| `note`     | string | 否   | 用户笔记（可选）        |
| `analysis` | string | 否   | LLM 分析结果（可选）    |

**响应 `200`：** 返回更新后的完整收藏对象（同 5.2 的 `items` 格式）

---

## 六、系统接口

### 6.1 健康检查

`GET /health`

**响应 `200`：**

```json
{ "status": "ok" }
```

---

### 6.2 热重载词库

`POST /api/dict/reload`

重新加载磁盘上的词库文件，无需重启服务。

> 仅允许本机调用（`127.0.0.1`）。

**请求体（可选）：**

```json
{ "language": "es" }
```

不传 `language` 则重载全部语言词库。

**响应 `200`：**

```json
{ "message": "词库重载成功", "reloaded": ["es"] }
```

---

## 附录：SSE 流式对接说明

> 适用接口：`/api/chat/send`、`/api/chat/analyze`

### 微信小程序对接方式（`enableChunked`）

```javascript
// 1. 发起请求，获取 requestTask
const task = wx.request({
  url: 'https://your-host/api/chat/analyze',
  method: 'POST',
  header: { 'Content-Type': 'application/json' },
  data: {
    selected: 'abandon',
    language: 'en',
    sentence: 'He abandoned the project halfway.',
  },
  enableChunked: true,       // 开启分块接收
  responseType: 'arraybuffer',
  success() {},
  fail(err) { console.error(err) },
})

// 2. 注册分块回调（在请求发出后立即注册）
const decoder = new TextDecoder('utf-8')
let buf = ''

task.onChunkReceived(({ data }) => {
  buf += decoder.decode(data, { stream: true })

  // 按行解析 SSE，处理跨 chunk 的不完整行
  const lines = buf.split('\n')
  buf = lines.pop()          // 最后一行可能不完整，暂存

  for (const line of lines) {
    if (!line.startsWith('data:')) continue
    const payload = line.slice(5).trim()
    if (!payload) continue

    const evt = JSON.parse(payload)

    if (evt.type === 'ping') {
      // 连接确认，忽略或显示加载状态
    } else if (evt.type === 'delta') {
      // 追加文字到页面
      this.setData({ result: (this.data.result || '') + evt.content })
    } else if (evt.type === 'done') {
      // 结束
    } else if (evt.type === 'error') {
      console.error('LLM 错误：', evt.message)
    }
  }
})
```

### 各帧说明

| `type`  | 触发时机         | 附带字段                         |
|---------|-----------------|----------------------------------|
| `ping`  | 第一帧，立即到达 | 无                               |
| `delta` | LLM 逐块输出     | `content`：当前文字片段          |
| `done`  | 输出完毕         | `session_id`（仅 `/send` 接口有）|
| `error` | 发生错误         | `message`：错误描述              |

> `ping` 帧的作用：LLM 开始生成前有网络延迟，`ping` 确保 `onChunkReceived` 来得及注册，避免丢失前几个字符。
