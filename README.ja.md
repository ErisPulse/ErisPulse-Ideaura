[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-Ideaura" />

# ErisPulse-Ideaura

**ErisPulse 花枫カフェ（Allons）アダプター — マルチシナリオチャットプラットフォーム**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## 概要
AllonsAdapter（旧 IdeauraAdapter）は [ErisPulse](https://github.com/ErisPulse/ErisPulse/) アーキテクチャに基づく花枫カフェ（RockyChat）プロトコルアダプターで、すべてのプラットフォーム機能モジュールを統合し、統一されたイベント処理とメッセージ操作インターフェースを提供する。

Python パッケージ名は `AllonsAdapter`。旧パッケージ名 `IdeauraAdapter` は互換シムとして 1 つの移行バージョンの間保持される（旧インポートパスは引き続き利用可能で、インポート時に DeprecationWarning を表示。次のメジャーバージョンで削除）。アダプタークラス名、プラットフォーム登録名 `ideaura`、設定セクション `[IdeauraAdapter.*]` は変更なし。

## 使用例

### OneBot12 標準イベントタイプ

Ideaura アダプターは OneBot12 標準イベント形式に完全互換で、いくつかの拡張フィールドを提供する：

| イベントタイプ | detail_type | 説明 |
|----------|-------------|------|
| メッセージイベント | message | 標準メッセージイベント |
| フレンド追加 | notice.friend_increase | フレンドリクエストが承認された |
| フレンド削除 | notice.friend_decrease | フレンド関係が解除された |
| メッセージ編集 | notice.ideaura_message_edit | メッセージが編集された |
| メッセージ撤回 | notice.ideaura_message_recall | メッセージが撤回された |
| メッセージ転送 | notice.ideaura_message_forward | メッセージが転送された |
| メッセージ既読 | notice.ideaura_message_read | メッセージが既読になった |
| フレンド拒否 | notice.ideaura_friend_rejected | フレンドリクエストが拒否された |
| フレンドオンライン | notice.ideaura_friend_online | フレンドがオンラインになった |
| フレンドオフライン | notice.ideaura_friend_offline | フレンドがオフラインになった |
| ユーザーステータス変更 | notice.ideaura_user_status_change | ユーザーステータスが変化した |
| フレンドリクエスト | request.friend | フレンドリクエストを受信 |

---

## メッセージ送信例

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# テキストメッセージを送信
await ideaura.Send.To("user", "user_id").Text("Hello World!")

# @付きメッセージを送信
await ideaura.Send.To("group", "chatroom").At("456").Text("@李四 こんにちは")

# Bot コマンドをトリガー
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather 北京")

# 複数人を@
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@複数人")

# 全員を@
await ideaura.Send.To("group", "chatroom").AtAll().Text("全員への通知")

# 返信メッセージを送信
await ideaura.Send.To("group", "chatroom").Reply("1001").Text("返信内容")

# 画像を送信（ローカルファイルから）
with open("photo.jpg", "rb") as f:
    image_data = f.read()
await ideaura.Send.To("group", "chatroom").Image(image_data)

# 画像を送信（URLから）
await ideaura.Send.To("group", "chatroom").Image("https://example.com/photo.jpg")

# 動画を送信
await ideaura.Send.To("group", "chatroom").Video("https://example.com/video.mp4")

# ファイルを送信（ファイル名付き）
with open("doc.pdf", "rb") as f:
    file_data = f.read()
await ideaura.Send.To("group", "chatroom").File(file_data, "ドキュメント.pdf")

# Markdown 形式メッセージを送信
await ideaura.Send.To("group", "chatroom").Markdown("# タイトル\n- リスト項目")

# HTML 形式メッセージを送信
await ideaura.Send.To("group", "chatroom").Html("<b>太字</b>メッセージ")

# メッセージを編集
await ideaura.Send.To("group", "chatroom").Edit("message_id", "変更後の内容")

# メッセージを撤回
await ideaura.Send.To("group", "chatroom").Recall("message_id")

# Raw_ob12 で複雑なメッセージを送信
message = [
    {"type": "text", "data": {"text": "1行目"}},
    {"type": "image", "data": {"file": "http://example.com/img.jpg"}},
    {"type": "text", "data": {"text": "2行目"}}
]
await ideaura.Send.To("group", "chatroom").Raw_ob12(message)

# 組み合わせ使用
await ideaura.Send.To("group", "chatroom").Reply("1001").At("456").Text("返信して@")
```

---

### 設定説明

初回実行時に設定が生成される。花枫カフェアダプターはマルチアカウント設定に対応。

#### 初回実行時に生成されるデフォルト設定

```toml
[IdeauraAdapter.accounts.default]
token = ""             # ボット API Token (bot-token-...)
enabled = true        # 有効にするか（デフォルト true）
```

> アダプターは **Bot Token** で認証する。

> **Bot Token** は [MSCPO オープンプラットフォーム](https://open.mscpo.com/rockychat/bots)で取得する。

#### マルチアカウント設定例

```toml
# アカウント1
[IdeauraAdapter.accounts.bot1]
token = "bot-token-xxxxxx1"
enabled = true

# アカウント2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
enabled = true

# 任意：カスタムサーバーアドレス
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**設定項目の説明：**
- `token`：ボット API Token（`bot-token-` で始まる）
- `enabled`：このアカウントを有効にするか（任意、デフォルト true）

**グローバル設定項目：**
- `base_url`：API サーバーアドレス（任意、デフォルトは花枫カフェ公式アドレス）
- `ws_url`：WebSocket サーバーアドレス（任意、デフォルトは花枫カフェ公式アドレス）
- `heartbeat_interval`：ハートビート間隔秒数（任意、デフォルト 30 秒）

#### 送信アカウントの指定

`Using()` メソッドでどのアカウントで送信するか指定できる：

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# アカウント名を指定して送信
await ideaura.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# user_id を指定して送信（対応アカウントに自動マッチ）
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from bot2!")

# 未指定時は最初に有効なアカウントを使用
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

---

## プラットフォーム固有機能

花枫カフェプラットフォームの固有機能（固有イベントタイプ、拡張フィールドの説明、メッセージ編集イベント、メッセージ転送イベント、フレンドオンライン状態イベント、ユーザーステータス変更イベントなど）は[プラットフォーム機能ドキュメント](platform-features.ja.md)を参照。

## イベント監視例

### Event モジュールを使用（推奨）

```python
from ErisPulse.Core.Event import message, notice

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        detail_type = event.get("detail_type")
        text = event.get_text()
        
        # トリガーされた Bot コマンド ID を取得（あれば）
        cmd_id = event.get_command_id()
        if cmd_id:
            print(f"コマンド受信: {cmd_id}")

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

### OneBot12 標準イベントを使用

```python
from ErisPulse import sdk

@sdk.adapter.on("message")
async def handle_message(event):
    if event["platform"] == "ideaura":
        user_id = event["self"]["user_id"]
        print(f"メッセージ送信元アカウント: {user_id}")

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

1. `startup()` 呼び出し前にすべてのハンドラー登録を完了すること
2. アダプターは WebSocket 常時接続でイベントを受信する。接続時に API へ `internalToken` を自動要求して認証し、自動再接続に対応（固定 5 秒遅延）
3. バイナリコンテンツ（画像/動画など）は bytes、URL、ローカルパスの 3 種類の入力に対応
4. ファイルサイズ上限は 10MB
5. 自身が送信したメッセージ（`isSelf: true`）は自動フィルタされ、イベントは生成されない
6. 全員@（`AtAll()`）には管理者権限が必要
7. プログラム終了時は `shutdown()` を呼び出してリソース解放を確実にすること

---

### 参考リンク

- [ErisPulse メインリポジトリ](https://github.com/ErisPulse/ErisPulse/)
- [花枫カフェ](https://cofe.allons-y.uk/)
- [OneBot12 プロトコル対照](CoverToOnebot12.md)