[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-Ideaura" />

# ErisPulse-Ideaura

**ErisPulse adapter for Allons Cafe (RockyChat) — a multi-scenario chat platform**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## Introduction
AllonsAdapter (formerly IdeauraAdapter) is an Allons Cafe (RockyChat) protocol adapter built on the [ErisPulse](https://github.com/ErisPulse/ErisPulse/) architecture. It integrates all platform feature modules and provides unified event handling and message operation interfaces.

The Python package name is `AllonsAdapter`; the old package name `IdeauraAdapter` is kept as a compatibility shim for one transition version (old import paths still work, with a DeprecationWarning on import; removed in the next major version). The adapter class name, the platform registration name `ideaura`, and the configuration section `[IdeauraAdapter.*]` remain unchanged.

## Usage Examples

### OneBot12 Standard Event Types

The Ideaura adapter is fully compatible with the OneBot12 standard event format and provides some extension fields:

| Event type | detail_type | Description |
|----------|-------------|------|
| Message event | message | Standard message event |
| Friend added | notice.friend_increase | Friend request accepted |
| Friend removed | notice.friend_decrease | Friendship removed |
| Message edited | notice.ideaura_message_edit | Message edited |
| Message recalled | notice.ideaura_message_recall | Message recalled |
| Message forwarded | notice.ideaura_message_forward | Message forwarded |
| Message read | notice.ideaura_message_read | Message marked as read |
| Friend rejected | notice.ideaura_friend_rejected | Friend request rejected |
| Friend online | notice.ideaura_friend_online | Friend came online |
| Friend offline | notice.ideaura_friend_offline | Friend went offline |
| User status change | notice.ideaura_user_status_change | User status changed |
| Friend request | request.friend | Friend request received |

---

## Message Sending Examples

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# Send a text message
await ideaura.Send.To("user", "user_id").Text("Hello World!")

# Send a message with an @mention
await ideaura.Send.To("group", "chatroom").At("456").Text("@Li Si hello")

# Trigger a Bot command
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather Beijing")

# @multiple users
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@multiple users")

# @everyone
await ideaura.Send.To("group", "chatroom").AtAll().Text("Notice to everyone")

# Send a reply message
await ideaura.Send.To("group", "chatroom").Reply("1001").Text("Reply content")

# Send an image (from a local file)
with open("photo.jpg", "rb") as f:
    image_data = f.read()
await ideaura.Send.To("group", "chatroom").Image(image_data)

# Send an image (from a URL)
await ideaura.Send.To("group", "chatroom").Image("https://example.com/photo.jpg")

# Send a video
await ideaura.Send.To("group", "chatroom").Video("https://example.com/video.mp4")

# Send a file (with a filename)
with open("doc.pdf", "rb") as f:
    file_data = f.read()
await ideaura.Send.To("group", "chatroom").File(file_data, "document.pdf")

# Send a Markdown message
await ideaura.Send.To("group", "chatroom").Markdown("# Title\n- List item")

# Send an HTML message
await ideaura.Send.To("group", "chatroom").Html("<b>bold</b> message")

# Edit a message
await ideaura.Send.To("group", "chatroom").Edit("message_id", "Modified content")

# Recall a message
await ideaura.Send.To("group", "chatroom").Recall("message_id")

# Send a complex message with Raw_ob12
message = [
    {"type": "text", "data": {"text": "First line"}},
    {"type": "image", "data": {"file": "http://example.com/img.jpg"}},
    {"type": "text", "data": {"text": "Second line"}}
]
await ideaura.Send.To("group", "chatroom").Raw_ob12(message)

# Combined usage
await ideaura.Send.To("group", "chatroom").Reply("1001").At("456").Text("Reply and @")
```

---

### Configuration

Configuration is generated on first run. The Allons Cafe adapter supports multi-account configuration.

#### Default configuration generated on first run

```toml
[IdeauraAdapter.accounts.default]
token = ""             # Bot API Token (bot-token-...)
enabled = true        # Whether enabled (default true)
```

> The adapter authenticates with a **Bot Token**.

> The **Bot Token** must be obtained from the [MSCPO open platform](https://open.mscpo.com/rockychat/bots).

#### Multi-account configuration example

```toml
# Account 1
[IdeauraAdapter.accounts.bot1]
token = "bot-token-xxxxxx1"
enabled = true

# Account 2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
enabled = true

# Optional: custom server addresses
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**Configuration fields:**
- `token`: bot API Token (starts with `bot-token-`)
- `enabled`: whether this account is enabled (optional, default true)

**Global configuration fields:**
- `base_url`: API server address (optional, defaults to the official Allons Cafe address)
- `ws_url`: WebSocket server address (optional, defaults to the official Allons Cafe address)
- `heartbeat_interval`: heartbeat interval in seconds (optional, default 30 seconds)

#### Specifying the sending account

Use the `Using()` method to choose which account sends the message:

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# Send using an account name
await ideaura.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# Send using a user_id (automatically matched to the corresponding account)
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from bot2!")

# Without specification, the first enabled account is used
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

---

## Platform-Specific Features

See the [platform features document](platform-features.en.md) for Allons Cafe platform-specific features, including platform-specific event types, extension field notes, message edit events, message forward events, friend online status events, user status change events, and more.

## Event Listening Examples

### Using the Event module (recommended)

```python
from ErisPulse.Core.Event import message, notice

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        detail_type = event.get("detail_type")
        text = event.get_text()
        
        # Get the triggered Bot command ID (if any)
        cmd_id = event.get_command_id()
        if cmd_id:
            print(f"Command received: {cmd_id}")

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

### Using OneBot12 standard events

```python
from ErisPulse import sdk

@sdk.adapter.on("message")
async def handle_message(event):
    if event["platform"] == "ideaura":
        user_id = event["self"]["user_id"]
        print(f"Message from account: {user_id}")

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

## Notes

1. Make sure all handlers are registered before calling `startup()`
2. The adapter receives events over a persistent WebSocket connection; on connect it automatically requests an `internalToken` from the API for authentication, and supports automatic reconnection (fixed 5-second delay)
3. Binary content (images/videos, etc.) accepts three input forms: bytes, URL, local path
4. File size limit is 10MB
5. Messages sent by the bot itself (`isSelf: true`) are filtered automatically and produce no events
6. @everyone (`AtAll()`) requires administrator privileges
7. Call `shutdown()` on program exit to ensure resources are released

---

### Reference Links

- [ErisPulse main repository](https://github.com/ErisPulse/ErisPulse/)
- [Allons Cafe](https://cofe.allons-y.uk/)
- [OneBot12 protocol mapping](CoverToOnebot12.md)