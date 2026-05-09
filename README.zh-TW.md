[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-Ideaura" />

# ErisPulse-Ideaura

**ErisPulse 花楓咖啡館（Allons）適配器 — 多場景聊天平台**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## 簡介
AllonsAdapter（原 IdeauraAdapter）是基於 [ErisPulse](https://github.com/ErisPulse/ErisPulse/) 架構的花楓咖啡館（RockyChat）協定適配器，整合了所有平台功能模組，提供統一的事件處理和訊息操作介面。

Python 包名為 `AllonsAdapter`；舊包名 `IdeauraAdapter` 保留為相容墊片一個過渡版本（舊導入路徑仍可用，導入時提示 DeprecationWarning，下個大版本移除）。適配器類名、平台註冊名 `ideaura` 與配置節 `[IdeauraAdapter.*]` 保持不變。

## 使用範例

### OneBot12標準事件類型

Ideaura適配器完全相容 OneBot12 標準事件格式，並提供了一些擴展欄位：

| 事件類型 | detail_type | 說明 |
|----------|-------------|------|
| 訊息事件 | message | 標準訊息事件 |
| 好友增加 | notice.friend_increase | 好友請求被接受 |
| 好友減少 | notice.friend_decrease | 好友關係被解除 |
| 訊息編輯 | notice.ideaura_message_edit | 訊息被編輯 |
| 訊息撤回 | notice.ideaura_message_recall | 訊息被撤回 |
| 訊息轉發 | notice.ideaura_message_forward | 訊息被轉發 |
| 訊息已讀 | notice.ideaura_message_read | 訊息被標記已讀 |
| 好友被拒 | notice.ideaura_friend_rejected | 好友請求被拒絕 |
| 好友上線 | notice.ideaura_friend_online | 好友上線 |
| 好友下線 | notice.ideaura_friend_offline | 好友下線 |
| 用戶狀態變更 | notice.ideaura_user_status_change | 用戶狀態變化 |
| 好友請求 | request.friend | 收到好友請求 |

---

## 訊息發送範例

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# 發送文本訊息
await ideaura.Send.To("user", "user_id").Text("Hello World!")

# 發送帶@的訊息
await ideaura.Send.To("group", "chatroom").At("456").Text("@李四 你好")

# 觸發 Bot 指令
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather 北京")

# @多人
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@多人")

# @全體
await ideaura.Send.To("group", "chatroom").AtAll().Text("通知所有人")

# 發送回覆訊息
await ideaura.Send.To("group", "chatroom").Reply("1001").Text("回覆內容")

# 發送圖片（從本地文件）
with open("photo.jpg", "rb") as f:
    image_data = f.read()
await ideaura.Send.To("group", "chatroom").Image(image_data)

# 發送圖片（從URL）
await ideaura.Send.To("group", "chatroom").Image("https://example.com/photo.jpg")

# 發送視訊
await ideaura.Send.To("group", "chatroom").Video("https://example.com/video.mp4")

# 發送文件（帶文件名）
with open("doc.pdf", "rb") as f:
    file_data = f.read()
await ideaura.Send.To("group", "chatroom").File(file_data, "文件.pdf")

# 發送 Markdown 格式訊息
await ideaura.Send.To("group", "chatroom").Markdown("# 標題\n- 列表項")

# 發送 HTML 格式訊息
await ideaura.Send.To("group", "chatroom").Html("<b>加粗</b>訊息")

# 編輯訊息
await ideaura.Send.To("group", "chatroom").Edit("message_id", "修改後的內容")

# 撤回訊息
await ideaura.Send.To("group", "chatroom").Recall("message_id")

# 使用 Raw_ob12 發送複雜訊息
message = [
    {"type": "text", "data": {"text": "第一行"}},
    {"type": "image", "data": {"file": "http://example.com/img.jpg"}},
    {"type": "text", "data": {"text": "第二行"}}
]
await ideaura.Send.To("group", "chatroom").Raw_ob12(message)

# 組合使用
await ideaura.Send.To("group", "chatroom").Reply("1001").At("456").Text("回覆並@")
```

---

### 配置說明

首次執行會生成配置。花楓咖啡館適配器支援多帳戶配置。

#### 首次執行生成的預設配置

```toml
[IdeauraAdapter.accounts.default]
token = ""             # 機器人 API Token (bot-token-...)
enabled = false       # 是否啟用（填寫完 token 後改為 true）
```

> 適配器使用 **Bot Token** 進行認證。

> **Bot Token**需要前往[MSCPO開放平台](https://open.mscpo.com/rockychat/bots)獲取。

#### 多帳戶配置範例

```toml
# 帳戶1
[IdeauraAdapter.accounts.bot1]
token = "bot-token-xxxxxx1"
enabled = true

# 帳戶2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
enabled = true

# 可選：自定義伺服器位址
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**配置項說明：**
- `token`：機器人 API Token（以 `bot-token-` 開頭）
- `enabled`：是否啟用該帳戶（可選，預設為 true）

**全局配置項：**
- `base_url`：API 伺服器位址（可選，預設為花楓咖啡館官方位址）
- `ws_url`：WebSocket 伺服器位址（可選，預設為花楓咖啡館官方位址）
- `heartbeat_interval`：心跳間隔秒數（可選，預設30秒）

#### 指定發送帳戶

可以透過 `Using()` 方法指定使用哪個帳戶發送訊息：

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# 使用帳戶名發送訊息
await ideaura.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# 使用 user_id 發送訊息（自動匹配對應帳戶）
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from bot2!")

# 不指定時使用第一個啟用的帳戶
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

---

## 平台特有功能

請參考 [平台特性文件](platform-features.md) 瞭解花楓咖啡館平台的特有功能，包括特有事件類型、擴展欄位說明、訊息編輯事件、訊息轉發事件、好友在線狀態事件、用戶狀態變更事件等內容。

## 事件監聽範例

### 使用 Event 模組（推薦）

```python
from ErisPulse.Core.Event import message, notice

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        detail_type = event.get("detail_type")
        text = event.get_text()
        
        # 獲取觸發的 Bot 指令 ID（若有）
        cmd_id = event.get_command_id()
        if cmd_id:
            print(f"收到指令: {cmd_id}")

        if detail_type == "group":
            source_type = event.get_source_type()
            if source_type == "topic":
                topic_name = event.get("ideaura_topic_name")
        elif detail_type == "private":
            pass

@notice.on_notice()
async def handle_notice(event):
    if event["platform"] == "ideaura":
        detail_type = event.get("detail_type")
        
        if detail_type == "ideaura_message_edit":
            new_content = event.get("ideaura_new_content", "")
            
        elif detail_type == "ideaura_message_recall":
            message_id = event.get("message_id")
            
        elif detail_type == "ideaura_friend_online":
            friend_name = event.get_user_nickname()
```

### 使用 OneBot12 標準事件

```python
from ErisPulse import sdk

@sdk.adapter.on("message")
async def handle_message(event):
    if event["platform"] == "ideaura":
        user_id = event["self"]["user_id"]
        print(f"訊息來自帳戶: {user_id}")

@sdk.adapter.on("notice")
async def handle_notice(event):
    if event["platform"] == "ideaura":
        pass

@sdk.adapter.on("request")
async def handle_request(event):
    if event["platform"] == "ideaura":
        if event.get("detail_type") == "friend":
            user_nickname = event.get("user_nickname")
            message = event.get("ideaura_message", "")
```

## 注意事項

1. 確保在呼叫 `startup()` 前完成所有處理器的註冊
2. 適配器使用 WebSocket 長連線接收事件，在連線時自動向 API 請求 `internalToken` 進行認證，支援自動重連（固定5秒延遲）
3. 二進制內容（圖片/視訊等）支援 bytes、URL、本地路徑三種輸入方式
4. 文件大小限制為 10MB
5. 自身發送的訊息（`isSelf: true`）會被自動過濾，不會產生事件
6. @全體（`AtAll()`）需要管理員權限
7. 程序退出時請呼叫 `shutdown()` 確保資源釋放

---

### 參考連結

- [ErisPulse 主庫](https://github.com/ErisPulse/ErisPulse/)
- [花楓咖啡館](https://cofe.allons-y.uk/)
- [OneBot12協定對照](CoverToOnebot12.md)
