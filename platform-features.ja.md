[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# 花枫カフェ（RockyChat）プラットフォーム機能ドキュメント

AllonsAdapter（旧 IdeauraAdapter）は花枫カフェ（RockyChat）プラットフォーム API を基盤としたアダプターで、すべてのプラットフォーム機能モジュールを統合し、統一されたイベント処理とメッセージ操作インターフェースを提供する。

---

## ドキュメント情報

- 対応モジュール: ErisPulse-Ideaura
- 対応モジュールバージョン: 4.3.2
- メンテナー: ErisPulse
- 最終更新: 2026-11-10

## 基本情報

- プラットフォーム概要：花枫カフェ（RockyChat）はインスタントメッセージングプラットフォーム
- アダプター名：IdeauraAdapter
- Python パッケージ名：`AllonsAdapter`（旧パッケージ名 `IdeauraAdapter` は移行シムとして保持。インポート時に DeprecationWarning を表示し、次のメジャーバージョンで削除。設定セクション `[IdeauraAdapter.*]` は不変）
- マルチアカウント対応：Bot Token で複数アカウントを設定可能
- チェーン修飾対応：`.At()`、`.AtAll()`、`.Reply()`、`.Command()` などのチェーン修飾メソッドに対応
- OneBot12 互換：OneBot12 形式メッセージの送信に対応

## 標準化アラインメント（4.3.2）

### イベントとアカウント

1. **イベントへの `self.account_id` 注入**：すべてのイベントが生成元アカウント名を保持。マルチアカウント環境で `event.reply()` は自動的にそのアカウント経由で送信
2. **アカウント設定に任意フィールド `bot_id` を追加**：`IdeauraAccountConfig` が `bot_id` に対応し、アカウントが対応する Bot ユーザー ID を明示指定できる
3. **フレンド申請イベントに標準 `request_id` を補完**：`friend_request` / `friend_event` イベントのトップレベルに `request_id` を追加（`ideaura_request_id` と同値）。イベントは `event.approve()` / `event.reject()` で承認/拒否可能

フレンド申請処理の例：

```python
from ErisPulse.Core.Event import request

@request.on_request()
async def handle_friend_request(event):
    if event.get("platform") != "ideaura":
        return
    # event["request_id"] は ideaura_request_id と同値
    if event.get("detail_type") == "friend":
        await event.approve()    # フレンド申請を承認
    # await event.reject()       # フレンド申請を拒否
```

インターフェース規約は SDK 標準に従う：docs/zh-CN/standards/request-action-spec.md（リクエストと承認アクション仕様）。

### アクションとエラーコード仕様

1. **標準アクション名を HTTP パスとして転送しなくなった**：`call_api` に未実装の標準アクション名（例：`get_self_info`）を渡すと明示的に 10002 を返し、HTTP パスとしてプラットフォームに転送しない。プラットフォーム HTTP パス呼び出しには `/api/` プレフィックスが必要
2. エラーコードは標準化済み（旧 HTTP ステータスコード、`-1`、`34000` などの旧値はすべて整理）：

| retcode | 説明 |
|---------|------|
| 0 | 成功 |
| 33001 | ネットワークエラー（リクエスト異常、タイムアウトなど） |
| 34100 | プラットフォームエラー（元のレスポンスは `ideaura_raw` フィールドに保持） |
| 10002 | 非対応のアクション / メッセージセグメント（未実装の標準アクション、Face スタンプセグメントなど） |

### Send 仕様

- HTML メソッド名は `HTML`（`Html` は保持エイリアス）
- `Face` セグメントは 10002 エラー結果を返す（プレーンテキスト送信への降格は廃止）し、warning ログを出力
- Raw_ob12 の未知メッセージセグメントはスキップして warning を出力。すべてのセグメントが処理不能な場合は 10002 を返す

## v5 パラダイム更新（4.1.0）

- **BaseConverter 継承**：コンバーターの共通フィールドはフレームワークの build_base_event が構築
- **spawn_background タスク帰属**：アカウント接続タスクは runtime.spawn_background を使用
- **フレームワークソフト依存**：実行時に ErisPulse>=2.7.1 を検出して通知。起動時にバージョンログを出力
- Request DSL クエリ型インターフェース（`Request(request_id)`）は延期。フレンド申請の承認はイベント `event.approve()` / `event.reject()` で処理可能（「標準化アラインメント（4.3.2）」参照）


### 接続済みプラットフォーム能力

- **イベント**：メッセージ編集/撤回/転送/既読（ideaura_message_*）、フレンド申請（friend_request）、フレンド増減（friend_increase/decrease）、オンライン状態（friend_online/offline）
- **送信**：Text / Image / Markdown / Raw_ob12（チェーン Reply/At/AtAll 修飾）
- **フレンド申請承認**：4.3.2 以降、イベント `event.approve()` / `event.reject()` で対応
- **未接続**：Api DSL（プラットフォーム REST 面の開放後に追加）、Request DSL クエリ型インターフェース

---

## 対応する送信メッセージタイプ

すべての送信メソッドはチェーン構文で実装。例：
```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

await ideaura.Send.To("group", "chatroom").Text("Hello World!")
```

対応する送信タイプ：
- `.Text(text: str)`：プレーンテキストメッセージを送信。
- `.Image(file, filename: str = None)`：画像メッセージを送信。bytes/URL/ローカルパスに対応。
- `.Video(file, filename: str = None)`：動画メッセージを送信。bytes/URL/ローカルパスに対応。
- `.File(file, filename: str = None)`：ファイルメッセージを送信。bytes/URL/ローカルパスに対応。
- `.Voice(file, filename: str = None)`：音声メッセージを送信（ファイルとして送信）。
- `.Face(face_id: str)`：スタンプ送信（4.3.2 以降**プラットフォーム非対応**。retcode=10002 を返してスキップし、テキストへの降格は廃止）。
- `.Markdown(text: str)`：Markdown 形式メッセージを送信。
- `.HTML(html: str)`：HTML 形式メッセージを送信（`Html` は保持エイリアス）。
- `.MergeForward(nodes, title="合并聊天记录")`：まとめ転送メッセージを送信（デフォルトタイトルはリテラル「合并聊天记录」（まとめチャット履歴）。`<details>` 折りたたみ HTML カードとしてレンダリング）。
- `.Edit(message_id: str, text: str, content_type: str = "text")`：既存メッセージを編集。
- `.Recall(message_id: str)`：メッセージを撤回。

### チェーン修飾メソッド（組み合わせ可能）

チェーン修飾メソッドは `self` を返し、チェーン呼び出しに対応。最終送信メソッドの前に呼び出すこと：

- `.At(user_id: str, name: str = None)`：指定ユーザーを@。
- `.AtAll()`：全員を@。
- `.Reply(message_id: str)`：指定メッセージに返信。
- `.Command(command_id: str)`：Bot コマンドをトリガー。送信メソッドと併用（メッセージを指定コマンドとして送信）。

### チェーン呼び出し例

```python
# 基本送信
await ideaura.Send.To("user", user_id).Text("Hello")

# Bot コマンドをトリガー
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather 北京")

# ユーザーを@
await ideaura.Send.To("group", "chatroom").At("456").Text("@李四 こんにちは")

# 複数人を@
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@複数人")

# メッセージに返信
await ideaura.Send.To("group", "chatroom").Reply(msg_id).Text("返信メッセージ")

# 返信 + @
await ideaura.Send.To("group", "chatroom").Reply(msg_id).At("456").Text("返信して@")

# HTML 形式メッセージ
await ideaura.Send.To("group", "chatroom").HTML("<p>HTML メッセージ</p>")
```

### 異なるターゲットへの送信

```python
# チャットルームへ送信
await ideaura.Send.To("group", "chatroom").Text("チャットルームメッセージ")

# トピックへ送信
await ideaura.Send.To("group", "topic_id").Text("トピックメッセージ")

# プライベートメッセージを送信
await ideaura.Send.To("user", "user_id").Text("プライベートメッセージ")
```

### OneBot12 メッセージ対応

アダプターは OneBot12 形式メッセージの送信に対応し、クロスプラットフォームのメッセージ互換を容易にする：

- `.Raw_ob12(message: List[Dict], **kwargs)`：OneBot12 形式メッセージを送信。

```python
# OneBot12 形式メッセージを送信
ob12_msg = [{"type": "text", "data": {"text": "Hello"}}]
await ideaura.Send.To("user", user_id).Raw_ob12(ob12_msg)

# チェーン修飾と併用
ob12_msg = [{"type": "text", "data": {"text": "返信メッセージ"}}]
await ideaura.Send.To("group", "chatroom").Reply(msg_id).Raw_ob12(ob12_msg)
```

> 未知メッセージセグメントはスキップされ warning ログを出力。すべてのセグメントが処理不能な場合は retcode=10002 を返す。

## 送信メソッドの戻り値

すべての送信メソッドは Task オブジェクトを返し、直接 await で送信結果を取得できる。戻り値は ErisPulse アダプター標準化戻り値仕様に準拠：

```python
{
    "status": "ok",           // 実行状態
    "retcode": 0,             // リターンコード（0 が成功。エラーコードは「標準化アラインメント（4.3.2）」参照）
    "data": {...},            // レスポンスデータ
    "self": {...},            // 自身情報（user_id を含む）
    "message_id": "123456",   // メッセージID
    "message": "",            // エラー情報
    "ideaura_raw": {...}      // 元のレスポンスデータ
}
```

## 固有イベントタイプ

本平台の機能を使う前に `platform=="ideaura"` の検出が必要。

### 核心的差異点

1. 固有イベントタイプ：
    - メッセージ編集：ideaura_message_edit
    - メッセージ撤回：ideaura_message_recall
    - メッセージ転送：ideaura_message_forward
    - メッセージ既読：ideaura_message_read
    - フレンド拒否：ideaura_friend_rejected
    - フレンドオンライン：ideaura_friend_online
    - フレンドオフライン：ideaura_friend_offline
    - ユーザーステータス変更：ideaura_user_status_change
    - 転送メッセージセグメント：ideaura_forwarded
    - 編集マークセグメント：ideaura_edited
    - Markdown メッセージセグメント：ideaura_markdown
    - HTML メッセージセグメント：ideaura_html
    - Bot コマンドメッセージセグメント：ideaura_command
2. 拡張フィールド：
    - すべての固有フィールドは `ideaura_` プレフィックスで識別
    - 生データは `ideaura_raw` フィールドに保持
    - イベントの `self.user_id` は現在のアカウントのユーザーID、`self.account_id` はアカウント名

### メッセージ編集イベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_edit",
  "platform": "ideaura",
  "message_id": "メッセージID",
  "user_id": "編集者ID",
  "ideaura_new_content": "編集後の内容",
  "ideaura_updated_message": { ... },
  "ideaura_source_type": "chatroom/topic/private"
}
```

### メッセージ撤回イベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_recall",
  "platform": "ideaura",
  "message_id": "撤回されたメッセージID",
  "user_id": "撤回者ID",
  "group_id": "chatroom",
  "ideaura_source_type": "chatroom",
  "ideaura_recall_time": "撤回時刻",
  "ideaura_is_self": false
}
```

### メッセージ転送イベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_forward",
  "platform": "ideaura",
  "message_id": "元メッセージID",
  "user_id": "転送者ID",
  "ideaura_forward_to": "転送先トピックID",
  "ideaura_original_message_id": "元メッセージID",
  "ideaura_forwarded_message_id": "転送後の新メッセージID"
}
```

### メッセージ既読イベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_read",
  "platform": "ideaura",
  "message_id": "メッセージID",
  "ideaura_reader_id": "既読者ID",
  "ideaura_reader_name": "既読者ニックネーム"
}
```

### フレンドオンラインイベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_online",
  "platform": "ideaura",
  "user_id": "フレンドID",
  "user_nickname": "フレンドニックネーム",
  "ideaura_friend_avatar": "アバターURL",
  "ideaura_presence_status": "online"
}
```

### フレンドオフラインイベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_offline",
  "platform": "ideaura",
  "user_id": "フレンドID",
  "ideaura_presence_status": "offline"
}
```

### ユーザーステータス変更イベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_user_status_change",
  "platform": "ideaura",
  "user_id": "ユーザーID",
  "ideaura_status": "新ステータス",
  "ideaura_previous_status": "旧ステータス"
}
```

### フレンドリクエストイベント

4.3.2 以降、トップレベルに標準 `request_id` フィールドを追加（`ideaura_request_id` と同値）。`event.approve()` / `event.reject()` で承認/拒否可能：

```python
{
  "type": "request",
  "detail_type": "friend",
  "platform": "ideaura",
  "user_id": "リクエスト者ID",
  "user_nickname": "リクエスト者ニックネーム",
  "request_id": "リクエストID",
  "ideaura_request_id": "リクエストID",
  "ideaura_message": "検証メッセージ"
}
```

### フレンド拒否イベント

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_rejected",
  "platform": "ideaura",
  "user_id": "拒否者ID",
  "user_nickname": "拒否者ニックネーム",
  "ideaura_request_id": "リクエストID",
  "ideaura_requester_id": "リクエスト発起者ID",
  "ideaura_requester_name": "リクエスト発起者ニックネーム"
}
```

### 転送メッセージセグメント (ideaura_forwarded)

転送メッセージを受信すると、セグメントタイプは `ideaura_forwarded`：

```json
{
  "type": "ideaura_forwarded",
  "data": {
    "forward_source_id": "1001",
    "original_message_id": "1001"
  }
}
```

| フィールド | 型 | 説明 |
|------|------|------|
| `forward_source_id` | string | 転送元メッセージID |
| `original_message_id` | string | 元メッセージID |

### Bot コマンドメッセージセグメント (ideaura_command)

ユーザーが Bot コマンドをトリガーすると、セグメントタイプは `ideaura_command`：

```json
{
  "type": "ideaura_command",
  "data": {
    "command_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

| フィールド | 型 | 説明 |
|------|------|------|
| `command_id` | string | コマンド UUID |

### イベント処理例

```python
from ErisPulse.Core.Event import notice, message

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "ideaura":
        # メッセージイベントを処理
        for segment in event.get("message", []):
            if segment.get("type") == "ideaura_forwarded":
                data = segment["data"]
                print(f"転送メッセージ、ソースID: {data['forward_source_id']}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() != "ideaura":
        return

    detail_type = event.get("detail_type")

    if detail_type == "ideaura_message_edit":
        new_content = event.get("ideaura_new_content", "")
        print(f"メッセージが編集されました: {new_content}")

    elif detail_type == "ideaura_message_recall":
        message_id = event.get("message_id")
        print(f"メッセージが撤回されました: {message_id}")

    elif detail_type == "ideaura_friend_online":
        friend_name = event.get_user_nickname()
        print(f"フレンドがオンライン: {friend_name}")

    elif detail_type == "ideaura_user_status_change":
        status = event.get("ideaura_status")
        print(f"ユーザーステータス変更: {status}")
```

## Event Mixin 拡張メソッド

アダプターは以下のプラットフォーム固有メソッドを登録しており、`platform == "ideaura"` の場合のみ利用可能：

| メソッド | 戻り値型 | 説明 |
|------|----------|------|
| `get_source_type()` | `str` | メッセージソースタイプ（`chatroom`/`topic`/`private`） |
| `get_sender_name()` | `str` | 送信者ニックネーム |
| `get_sender_avatar()` | `str` | 送信者アバター URL |
| `is_sender_bot()` | `bool` | 送信者がボットかどうか |
| `is_receiver_bot()` | `bool` | 受信者がボットかどうか |
| `get_command_id()` | `str` | トリガーされた Bot コマンド ID（あれば、`ideaura_command_id`） |
| `get_command()` | `str` | `get_command_id()` のエイリアス |
| `get_topic_name()` | `str` | トピック名 |
| `get_message_type()` | `str` | メッセージタイプ（normal/edited/forwarded/quoted） |
| `get_message_subtype()` | `str` | メッセージサブタイプ（text/image/video/file/markdown/html） |
| `is_self_message()` | `bool` | 自分が送信したメッセージかどうか |

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event.get_platform() != "ideaura":
        return

    # トリガーされた Bot コマンド ID を取得（あれば）
    cmd_id = event.get_command_id()
    if cmd_id:
        print(f"コマンド受信: {cmd_id}")
```

---

## マルチアカウント設定

### 設定説明

IdeauraAdapter は複数アカウントの同時設定・実行に対応し、**Bot Token** で認証する。

> [!WARNING]
> 4.0.1 以降**メールパスワードログインは削除**され、Bot Token のみ対応。Bot Token は [MSCPO オープンプラットフォーム](https://open.mscpo.com/rockychat/bots)で取得（`bot-token-` で始まる）。

```toml
# config.toml
# アカウント1
[IdeauraAdapter.accounts.default]
token = "bot-token-xxxxxx1"      # ボット API Token（必須）
bot_id = ""                      # Bot ユーザーID（任意、アカウント対応 Bot を明示指定）
enabled = true                   # 有効にするか（任意、デフォルト true）

# アカウント2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
bot_id = ""
enabled = true

# 任意：カスタムサーバーアドレス
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**設定項目の説明：**
- `token`：ボット API Token（必須、`bot-token-` で始まる）
- `bot_id`：Bot ユーザーID（任意、4.3.2 以降対応。アカウント対応 Bot を明示指定）
- `enabled`：このアカウントを有効にするか（任意、デフォルト true）

**グローバル設定項目：**
- `base_url`：API サーバーアドレス（任意、デフォルト `https://api.mscpo.com/api/rockychat`）
- `ws_url`：WebSocket サーバーアドレス（任意、デフォルトは花枫カフェ公式アドレス）
- `heartbeat_interval`：ハートビート間隔秒数（任意、デフォルト 30 秒）

### Send DSL でアカウントを指定

`Using()` メソッドでどのアカウントで送信するか指定できる：

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# アカウント名を指定して送信
await ideaura.Send.Using("default").To("user", "user123").Text("Hello from account 1!")

# user_id を指定して送信（対応アカウントに自動マッチ）
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from account 2!")

# 未指定時は最初に有効なアカウントを使用
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

### イベント内のアカウント識別

受信イベントには対応するアカウント情報が自動付与される（4.3.2 以降 `self.account_id` はアカウント名）：

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        account_id = event["self"]["account_id"]
        print(f"メッセージ送信元アカウント: {account_id}")
```

---

## 拡張フィールドの説明

- すべての固有フィールドは `ideaura_` プレフィックスで識別し、標準フィールドとの衝突を回避
- 生データは `ideaura_raw` フィールドに保持し、プラットフォームの完全な元データにアクセス可能
- `self.user_id` は現在ログイン中アカウントのユーザーID、`self.account_id` はアカウント名
- `ideaura_source_type`：メッセージソースタイプ（`chatroom`/`topic`/`private`）
- `ideaura_sender_name`：送信者ニックネーム
- `ideaura_sender_avatar`：送信者アバターURL
- `ideaura_sender_is_bot`：送信者がボットかどうか
- `ideaura_is_self`：自分が送信したメッセージかどうか（自メッセージはフィルタ済み）
- `ideaura_topic_name`：トピック名
- `ideaura_message_type`：メッセージタイプ（normal/edited/forwarded/quoted）
- `ideaura_message_subtype`：メッセージサブタイプ（text/image/video/file/markdown/html）

### ファイル処理特性

- ファイルサイズ制限：10MB（ダウンロードとローカル読み込みの両方に制限）
- 自動ファイルタイプ検出：ファイルヘッダーのマジックバイトで実際のタイプを検出
- スマートファイル名解析：`.bin`/`.dat`/`.tmp` などの無意味な拡張子を自動修正
- bytes、URL、ローカルパスの 3 種類のファイル入力に対応
- URL ファイルは自動ダウンロードしてサーバーにアップロード

### 対応ファイルタイプ

マジックバイトで自動検出：

| タイプ | 拡張子 |
|------|--------|
| 画像 | png, jpg, gif, webp |
| 動画 | mp4, avi, flv |
| 音声 | mp3, wav, ogg |
| ドキュメント | pdf, docx |

---

## 注意事項

1. API サーバーのデフォルトアドレスは `https://api.mscpo.com/api/rockychat`（`base_url` でカスタム可能）。WebSocket アドレス `wss://api-cofe.allons-y.uk:3009/mqtt` はプラットフォーム固有で、アダプター名の変更には追随しない
2. アダプターは WebSocket 常時接続でイベントを受信し、自動再接続に対応（固定 5 秒遅延）
3. 自身が送信したメッセージ（`isSelf: true`）は自動フィルタされ、イベントは生成されない
4. 全員@（`AtAll()`）には管理者権限が必要
5. ファイルアップロードのサイズ制限は 10MB
6. 音声ファイルは `file` サブタイプとして送信（プラットフォームは独立した音声タイプを区別しない）
7. スタンプ（`Face()`）はプラットフォーム非対応。retcode=10002 を返してスキップ（プレーンテキストへの降格は廃止）
8. プログラム終了時は `shutdown()` を呼び出してリソース解放を確実にすること