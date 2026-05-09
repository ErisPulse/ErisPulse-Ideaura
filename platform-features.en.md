[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Allons Cafe (RockyChat) Platform Features

AllonsAdapter (formerly IdeauraAdapter) is an adapter built on the Allons Cafe (RockyChat) platform API. It integrates all platform feature modules and provides unified event handling and message operation interfaces.

---

## Document Info

- Module: ErisPulse-Ideaura
- Module version: 4.3.2
- Maintainer: ErisPulse
- Last updated: 2026-11-10

## Basic Info

- Platform overview: Allons Cafe (RockyChat) is an instant messaging platform
- Adapter name: IdeauraAdapter
- Python package name: `AllonsAdapter` (the old package name `IdeauraAdapter` is kept as a transition shim, with a DeprecationWarning on import, removed in the next major version; the configuration section `[IdeauraAdapter.*]` is unchanged)
- Multi-account support: multiple accounts can be configured via Bot Tokens
- Chainable modifier support: supports chainable modifier methods such as `.At()`, `.AtAll()`, `.Reply()`, `.Command()`
- OneBot12 compatibility: supports sending messages in OneBot12 format

## Standardization Alignment (4.3.2)

### Events and accounts

1. **`self.account_id` injected into events**: every event carries the name of the account that produced it; under multi-account, `event.reply()` automatically sends via that account
2. **New optional `bot_id` field in account configuration**: `IdeauraAccountConfig` supports `bot_id` to explicitly specify the Bot user ID of the account
3. **Friend request events now carry the standard `request_id`**: `friend_request` / `friend_event` events gain a top-level `request_id` (same value as `ideaura_request_id`); events can be approved/rejected with `event.approve()` / `event.reject()`

Friend request handling example:

```python
from ErisPulse.Core.Event import request

@request.on_request()
async def handle_friend_request(event):
    if event.get("platform") != "ideaura":
        return
    # event["request_id"] has the same value as ideaura_request_id
    if event.get("detail_type") == "friend":
        await event.approve()    # Accept the friend request
    # await event.reject()       # Reject the friend request
```

The interface contract follows the SDK standard: docs/zh-CN/standards/request-action-spec.md (request and approval action specification).

### Action and error code specification

1. **Standard action names are no longer forwarded as HTTP paths**: when `call_api` receives an unimplemented standard action name (e.g. `get_self_info`), it explicitly returns 10002 instead of forwarding it to the platform as an HTTP path; platform HTTP path calls must use the `/api/` prefix
2. Error codes have been standardized (legacy values such as raw HTTP status codes, `-1`, `34000` are all cleaned up):

| retcode | Description |
|---------|------|
| 0 | Success |
| 33001 | Network error (request exception, timeout, etc.) |
| 34100 | Platform error (the original response is kept in the `ideaura_raw` field) |
| 10002 | Unsupported action / message segment (unimplemented standard actions, Face segments, etc.) |

### Send specification

- The HTML method name is `HTML` (`Html` is a retained alias)
- `Face` segments return a 10002 error result (no longer downgraded to plain text sending) and emit a warning log
- Unknown message segments in Raw_ob12 are skipped with a warning; if no segment can be processed, 10002 is returned

## v5 Paradigm Update (4.1.0)

- **BaseConverter inheritance**: common converter fields are built by the framework's build_base_event
- **spawn_background task ownership**: account connection tasks now use runtime.spawn_background
- **Framework soft dependency**: runtime detection of ErisPulse>=2.7.1 with a notice; version log printed at startup
- The Request DSL query-style interface (`Request(request_id)`) is deferred; friend request approval is already available via events `event.approve()` / `event.reject()` (see "Standardization Alignment (4.3.2)")


### Integrated Platform Capabilities

- **Events**: message edit/recall/forward/read (ideaura_message_*), friend requests (friend_request), friend add/remove (friend_increase/decrease), online status (friend_online/offline)
- **Send**: Text / Image / Markdown / Raw_ob12 (with chainable Reply/At/AtAll modifiers)
- **Friend request approval**: supported since 4.3.2 via events `event.approve()` / `event.reject()`
- **Not integrated**: Api DSL (to be added once the platform REST surface opens), Request DSL query-style interface

---

## Supported Send Message Types

All send methods use chainable syntax, for example:
```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

await ideaura.Send.To("group", "chatroom").Text("Hello World!")
```

Supported send types:
- `.Text(text: str)`: send a plain text message.
- `.Image(file, filename: str = None)`: send an image message; supports bytes/URL/local path.
- `.Video(file, filename: str = None)`: send a video message; supports bytes/URL/local path.
- `.File(file, filename: str = None)`: send a file message; supports bytes/URL/local path.
- `.Voice(file, filename: str = None)`: send a voice message (sent as a file).
- `.Face(face_id: str)`: send a sticker (**not supported by the platform** since 4.3.2; returns retcode=10002 and is skipped, no longer downgraded to text).
- `.Markdown(text: str)`: send a Markdown message.
- `.HTML(html: str)`: send an HTML message (`Html` is a retained alias).
- `.MergeForward(nodes, title="合并聊天记录")`: send a merged forward message (default title is the literal "合并聊天记录", i.e. "merged chat history"; rendered as a collapsible `<details>` HTML card).
- `.Edit(message_id: str, text: str, content_type: str = "text")`: edit an existing message.
- `.Recall(message_id: str)`: recall a message.

### Chainable modifier methods (composable)

Chainable modifier methods return `self`, support chaining, and must be called before the final send method:

- `.At(user_id: str, name: str = None)`: @ a specific user.
- `.AtAll()`: @ everyone.
- `.Reply(message_id: str)`: reply to a specific message.
- `.Command(command_id: str)`: trigger a Bot command; used together with a send method (sends the message as the specified command).

### Chaining examples

```python
# Basic send
await ideaura.Send.To("user", user_id).Text("Hello")

# Trigger a Bot command
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather Beijing")

# @ a user
await ideaura.Send.To("group", "chatroom").At("456").Text("@Li Si hello")

# @ multiple users
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@multiple users")

# Reply to a message
await ideaura.Send.To("group", "chatroom").Reply(msg_id).Text("Reply message")

# Reply + @
await ideaura.Send.To("group", "chatroom").Reply(msg_id).At("456").Text("Reply and @")

# HTML message
await ideaura.Send.To("group", "chatroom").HTML("<p>HTML message</p>")
```

### Sending to different targets

```python
# Send to a chatroom
await ideaura.Send.To("group", "chatroom").Text("Chatroom message")

# Send to a topic
await ideaura.Send.To("group", "topic_id").Text("Topic message")

# Send a private message
await ideaura.Send.To("user", "user_id").Text("Private message")
```

### OneBot12 message support

The adapter supports sending messages in OneBot12 format for cross-platform message compatibility:

- `.Raw_ob12(message: List[Dict], **kwargs)`: send a message in OneBot12 format.

```python
# Send a OneBot12 format message
ob12_msg = [{"type": "text", "data": {"text": "Hello"}}]
await ideaura.Send.To("user", user_id).Raw_ob12(ob12_msg)

# Combined with chainable modifiers
ob12_msg = [{"type": "text", "data": {"text": "Reply message"}}]
await ideaura.Send.To("group", "chatroom").Reply(msg_id).Raw_ob12(ob12_msg)
```

> Unknown message segments are skipped with a warning log; if no segment can be processed, retcode=10002 is returned.

## Send Method Return Values

All send methods return a Task object that can be awaited directly for the send result. Results follow the ErisPulse adapter standardized return specification:

```python
{
    "status": "ok",           // Execution status
    "retcode": 0,             // Return code (0 = success; error codes in "Standardization Alignment (4.3.2)")
    "data": {...},            // Response data
    "self": {...},            // Self info (includes user_id)
    "message_id": "123456",   // Message ID
    "message": "",            // Error message
    "ideaura_raw": {...}      // Original response data
}
```

## Platform-Specific Event Types

Check `platform=="ideaura"` before using these platform features.

### Key differences

1. Platform-specific event types:
    - Message edited: ideaura_message_edit
    - Message recalled: ideaura_message_recall
    - Message forwarded: ideaura_message_forward
    - Message read: ideaura_message_read
    - Friend rejected: ideaura_friend_rejected
    - Friend online: ideaura_friend_online
    - Friend offline: ideaura_friend_offline
    - User status change: ideaura_user_status_change
    - Forwarded message segment: ideaura_forwarded
    - Edited marker segment: ideaura_edited
    - Markdown message segment: ideaura_markdown
    - HTML message segment: ideaura_html
    - Bot command message segment: ideaura_command
2. Extension fields:
    - All platform-specific fields are marked with the `ideaura_` prefix
    - Raw data is kept in the `ideaura_raw` field
    - The event's `self.user_id` is the user ID of the current account; `self.account_id` is the account name

### Message edit event

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_edit",
  "platform": "ideaura",
  "message_id": "message ID",
  "user_id": "editor ID",
  "ideaura_new_content": "content after editing",
  "ideaura_updated_message": { ... },
  "ideaura_source_type": "chatroom/topic/private"
}
```

### Message recall event

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_recall",
  "platform": "ideaura",
  "message_id": "recalled message ID",
  "user_id": "recaller ID",
  "group_id": "chatroom",
  "ideaura_source_type": "chatroom",
  "ideaura_recall_time": "recall time",
  "ideaura_is_self": false
}
```

### Message forward event

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_forward",
  "platform": "ideaura",
  "message_id": "original message ID",
  "user_id": "forwarder ID",
  "ideaura_forward_to": "target topic ID",
  "ideaura_original_message_id": "original message ID",
  "ideaura_forwarded_message_id": "new message ID after forwarding"
}
```

### Message read event

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_read",
  "platform": "ideaura",
  "message_id": "message ID",
  "ideaura_reader_id": "reader ID",
  "ideaura_reader_name": "reader nickname"
}
```

### Friend online event

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_online",
  "platform": "ideaura",
  "user_id": "friend ID",
  "user_nickname": "friend nickname",
  "ideaura_friend_avatar": "avatar URL",
  "ideaura_presence_status": "online"
}
```

### Friend offline event

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_offline",
  "platform": "ideaura",
  "user_id": "friend ID",
  "ideaura_presence_status": "offline"
}
```

### User status change event

```python
{
  "type": "notice",
  "detail_type": "ideaura_user_status_change",
  "platform": "ideaura",
  "user_id": "user ID",
  "ideaura_status": "new status",
  "ideaura_previous_status": "old status"
}
```

### Friend request event

Since 4.3.2, a standard top-level `request_id` field is added (same value as `ideaura_request_id`); approve/reject with `event.approve()` / `event.reject()`:

```python
{
  "type": "request",
  "detail_type": "friend",
  "platform": "ideaura",
  "user_id": "requester ID",
  "user_nickname": "requester nickname",
  "request_id": "request ID",
  "ideaura_request_id": "request ID",
  "ideaura_message": "verification message"
}
```

### Friend rejected event

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_rejected",
  "platform": "ideaura",
  "user_id": "rejecter ID",
  "user_nickname": "rejecter nickname",
  "ideaura_request_id": "request ID",
  "ideaura_requester_id": "request initiator ID",
  "ideaura_requester_name": "request initiator nickname"
}
```

### Forwarded message segment (ideaura_forwarded)

When a forwarded message is received, the segment type is `ideaura_forwarded`:

```json
{
  "type": "ideaura_forwarded",
  "data": {
    "forward_source_id": "1001",
    "original_message_id": "1001"
  }
}
```

| Field | Type | Description |
|------|------|------|
| `forward_source_id` | string | Forward source message ID |
| `original_message_id` | string | Original message ID |

### Bot command message segment (ideaura_command)

When a user triggers a Bot command, the segment type is `ideaura_command`:

```json
{
  "type": "ideaura_command",
  "data": {
    "command_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

| Field | Type | Description |
|------|------|------|
| `command_id` | string | Command UUID |

### Event handling example

```python
from ErisPulse.Core.Event import notice, message

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "ideaura":
        # Handle message events
        for segment in event.get("message", []):
            if segment.get("type") == "ideaura_forwarded":
                data = segment["data"]
                print(f"Forwarded message, source ID: {data['forward_source_id']}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() != "ideaura":
        return

    detail_type = event.get("detail_type")

    if detail_type == "ideaura_message_edit":
        new_content = event.get("ideaura_new_content", "")
        print(f"Message edited: {new_content}")

    elif detail_type == "ideaura_message_recall":
        message_id = event.get("message_id")
        print(f"Message recalled: {message_id}")

    elif detail_type == "ideaura_friend_online":
        friend_name = event.get_user_nickname()
        print(f"Friend online: {friend_name}")

    elif detail_type == "ideaura_user_status_change":
        status = event.get("ideaura_status")
        print(f"User status change: {status}")
```

## Event Mixin Extension Methods

The adapter registers the following platform-specific methods, available only when `platform == "ideaura"`:

| Method | Return type | Description |
|------|----------|------|
| `get_source_type()` | `str` | Message source type (`chatroom`/`topic`/`private`) |
| `get_sender_name()` | `str` | Sender nickname |
| `get_sender_avatar()` | `str` | Sender avatar URL |
| `is_sender_bot()` | `bool` | Whether the sender is a bot |
| `is_receiver_bot()` | `bool` | Whether the receiver is a bot |
| `get_command_id()` | `str` | Triggered Bot command ID (if any, `ideaura_command_id`) |
| `get_command()` | `str` | Alias of `get_command_id()` |
| `get_topic_name()` | `str` | Topic name |
| `get_message_type()` | `str` | Message type (normal/edited/forwarded/quoted) |
| `get_message_subtype()` | `str` | Message subtype (text/image/video/file/markdown/html) |
| `is_self_message()` | `bool` | Whether the message was sent by oneself |

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event.get_platform() != "ideaura":
        return

    # Get the triggered Bot command ID (if any)
    cmd_id = event.get_command_id()
    if cmd_id:
        print(f"Command received: {cmd_id}")
```

---

## Multi-Account Configuration

### Configuration notes

IdeauraAdapter supports configuring and running multiple accounts simultaneously, authenticated with **Bot Tokens**.

> [!WARNING]
> Since 4.0.1, **email/password login has been removed**; only Bot Tokens are supported. Obtain the Bot Token from the [MSCPO open platform](https://open.mscpo.com/rockychat/bots) (starts with `bot-token-`).

```toml
# config.toml
# Account 1
[IdeauraAdapter.accounts.default]
token = "bot-token-xxxxxx1"      # Bot API Token (required)
bot_id = ""                      # Bot user ID (optional, explicitly specifies the account's Bot)
enabled = true                   # Whether enabled (optional, default true)

# Account 2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
bot_id = ""
enabled = true

# Optional: custom server addresses
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**Configuration fields:**
- `token`: bot API Token (required, starts with `bot-token-`)
- `bot_id`: Bot user ID (optional, supported since 4.3.2, explicitly specifies the account's Bot)
- `enabled`: whether this account is enabled (optional, default true)

**Global configuration fields:**
- `base_url`: API server address (optional, default `https://api.mscpo.com/api/rockychat`)
- `ws_url`: WebSocket server address (optional, defaults to the official Allons Cafe address)
- `heartbeat_interval`: heartbeat interval in seconds (optional, default 30 seconds)

### Specifying the account with the Send DSL

Use the `Using()` method to choose which account sends the message:

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# Send using an account name
await ideaura.Send.Using("default").To("user", "user123").Text("Hello from account 1!")

# Send using a user_id (automatically matched to the corresponding account)
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from account 2!")

# Without specification, the first enabled account is used
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

### Account identity in events

Received events automatically include the corresponding account info (since 4.3.2, `self.account_id` is the account name):

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        account_id = event["self"]["account_id"]
        print(f"Message from account: {account_id}")
```

---

## Extension Field Notes

- All platform-specific fields are marked with the `ideaura_` prefix to avoid conflicts with standard fields
- Raw data is kept in the `ideaura_raw` field for access to the platform's complete original data
- `self.user_id` is the user ID of the currently logged-in account; `self.account_id` is the account name
- `ideaura_source_type`: message source type (`chatroom`/`topic`/`private`)
- `ideaura_sender_name`: sender nickname
- `ideaura_sender_avatar`: sender avatar URL
- `ideaura_sender_is_bot`: whether the sender is a bot
- `ideaura_is_self`: whether the message was sent by oneself (self messages are already filtered)
- `ideaura_topic_name`: topic name
- `ideaura_message_type`: message type (normal/edited/forwarded/quoted)
- `ideaura_message_subtype`: message subtype (text/image/video/file/markdown/html)

### File handling features

- File size limit: 10MB (applies to both downloads and local reads)
- Automatic file type detection: the actual type is detected via magic bytes in the file header
- Smart filename resolution: meaningless extensions such as `.bin`/`.dat`/`.tmp` are corrected automatically
- Three file input forms supported: bytes, URL, local path
- URL files are downloaded automatically and uploaded to the server

### Supported file types

Detected automatically via magic bytes:

| Type | Extensions |
|------|--------|
| Image | png, jpg, gif, webp |
| Video | mp4, avi, flv |
| Audio | mp3, wav, ogg |
| Document | pdf, docx |

---

## Notes

1. The default API server address is `https://api.mscpo.com/api/rockychat` (customizable via `base_url`); the WebSocket address `wss://api-cofe.allons-y.uk:3009/mqtt` is inherent to the platform and does not change with the adapter name
2. The adapter receives events over a persistent WebSocket connection and supports automatic reconnection (fixed 5-second delay)
3. Messages sent by the bot itself (`isSelf: true`) are filtered automatically and produce no events
4. @everyone (`AtAll()`) requires administrator privileges
5. File upload size limit is 10MB
6. Audio files are sent as the `file` subtype (the platform does not distinguish a separate audio type)
7. Stickers (`Face()`) are not supported by the platform; they return retcode=10002 and are skipped (no longer downgraded to plain text)
8. Call `shutdown()` on program exit to ensure resources are released