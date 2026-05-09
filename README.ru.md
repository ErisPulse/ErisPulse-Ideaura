[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-Ideaura" />

# ErisPulse-Ideaura

**Адаптер ErisPulse для Allons Cafe (RockyChat) — многосценарной чат-платформы**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## Введение
AllonsAdapter (ранее IdeauraAdapter) — адаптер протокола Allons Cafe (RockyChat) на архитектуре [ErisPulse](https://github.com/ErisPulse/ErisPulse/). Он объединяет все функциональные модули платформы и предоставляет единые интерфейсы обработки событий и операций с сообщениями.

Имя Python-пакета — `AllonsAdapter`; старое имя `IdeauraAdapter` сохраняется как совместимая прокладка на один переходный выпуск (старые пути импорта продолжают работать с DeprecationWarning при импорте; удаляется в следующем мажорном выпуске). Имя класса адаптера, регистрационное имя платформы `ideaura` и секция конфигурации `[IdeauraAdapter.*]` остаются без изменений.

## Примеры использования

### Стандартные типы событий OneBot12

Адаптер Ideaura полностью совместим со стандартным форматом событий OneBot12 и предоставляет ряд полей расширений:

| Тип события | detail_type | Описание |
|----------|-------------|------|
| Событие сообщения | message | Стандартное событие сообщения |
| Друг добавлен | notice.friend_increase | Заявка в друзья принята |
| Друг удалён | notice.friend_decrease | Дружба удалена |
| Сообщение отредактировано | notice.ideaura_message_edit | Сообщение отредактировано |
| Сообщение отозвано | notice.ideaura_message_recall | Сообщение отозвано |
| Сообщение переслано | notice.ideaura_message_forward | Сообщение переслано |
| Сообщение прочитано | notice.ideaura_message_read | Сообщение помечено прочитанным |
| Заявка отклонена | notice.ideaura_friend_rejected | Заявка в друзья отклонена |
| Друг онлайн | notice.ideaura_friend_online | Друг вышел в онлайн |
| Друг офлайн | notice.ideaura_friend_offline | Друг ушёл в офлайн |
| Смена статуса пользователя | notice.ideaura_user_status_change | Статус пользователя изменился |
| Заявка в друзья | request.friend | Получена заявка в друзья |

---

## Примеры отправки сообщений

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# Отправить текстовое сообщение
await ideaura.Send.To("user", "user_id").Text("Hello World!")

# Отправить сообщение с @упоминанием
await ideaura.Send.To("group", "chatroom").At("456").Text("@Ли Сы привет")

# Запустить команду бота
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather Пекин")

# @нескольких пользователей
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@несколько пользователей")

# @всех
await ideaura.Send.To("group", "chatroom").AtAll().Text("Уведомление для всех")

# Отправить ответное сообщение
await ideaura.Send.To("group", "chatroom").Reply("1001").Text("Содержимое ответа")

# Отправить изображение (из локального файла)
with open("photo.jpg", "rb") as f:
    image_data = f.read()
await ideaura.Send.To("group", "chatroom").Image(image_data)

# Отправить изображение (по URL)
await ideaura.Send.To("group", "chatroom").Image("https://example.com/photo.jpg")

# Отправить видео
await ideaura.Send.To("group", "chatroom").Video("https://example.com/video.mp4")

# Отправить файл (с именем файла)
with open("doc.pdf", "rb") as f:
    file_data = f.read()
await ideaura.Send.To("group", "chatroom").File(file_data, "документ.pdf")

# Отправить сообщение в формате Markdown
await ideaura.Send.To("group", "chatroom").Markdown("# Заголовок\n- Элемент списка")

# Отправить сообщение в формате HTML
await ideaura.Send.To("group", "chatroom").Html("<b>жирный</b> текст")

# Отредактировать сообщение
await ideaura.Send.To("group", "chatroom").Edit("message_id", "Изменённое содержимое")

# Отозвать сообщение
await ideaura.Send.To("group", "chatroom").Recall("message_id")

# Отправить составное сообщение через Raw_ob12
message = [
    {"type": "text", "data": {"text": "Первая строка"}},
    {"type": "image", "data": {"file": "http://example.com/img.jpg"}},
    {"type": "text", "data": {"text": "Вторая строка"}}
]
await ideaura.Send.To("group", "chatroom").Raw_ob12(message)

# Комбинированное использование
await ideaura.Send.To("group", "chatroom").Reply("1001").At("456").Text("Ответ и @")
```

---

### Настройка

Конфигурация генерируется при первом запуске. Адаптер Allons Cafe поддерживает настройку нескольких аккаунтов.

#### Конфигурация по умолчанию, генерируемая при первом запуске

```toml
[IdeauraAdapter.accounts.default]
token = ""             # API Token бота (bot-token-...)
enabled = true        # Включён ли аккаунт (по умолчанию true)
```

> Адаптер аутентифицируется с помощью **Bot Token**.

> **Bot Token** необходимо получить на [открытой платформе MSCPO](https://open.mscpo.com/rockychat/bots).

#### Пример конфигурации нескольких аккаунтов

```toml
# Аккаунт 1
[IdeauraAdapter.accounts.bot1]
token = "bot-token-xxxxxx1"
enabled = true

# Аккаунт 2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
enabled = true

# Опционально: собственные адреса серверов
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**Описание параметров:**
- `token`: API Token бота (начинается с `bot-token-`)
- `enabled`: включён ли этот аккаунт (опционально, по умолчанию true)

**Глобальные параметры:**
- `base_url`: адрес API-сервера (опционально, по умолчанию официальный адрес Allons Cafe)
- `ws_url`: адрес WebSocket-сервера (опционально, по умолчанию официальный адрес Allons Cafe)
- `heartbeat_interval`: интервал heartbeat в секундах (опционально, по умолчанию 30 секунд)

#### Указание аккаунта отправителя

Метод `Using()` позволяет выбрать, какой аккаунт отправляет сообщение:

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# Отправка с указанием имени аккаунта
await ideaura.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# Отправка с указанием user_id (автоматическое сопоставление с аккаунтом)
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from bot2!")

# Без указания используется первый включённый аккаунт
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

---

## Специфичные возможности платформы

Специфичные возможности платформы Allons Cafe — типы событий, поля расширений, события редактирования и пересылки сообщений, события онлайн-статуса друзей, события смены статуса пользователя и прочее — описаны в [документе возможностей платформы](platform-features.ru.md).

## Примеры прослушивания событий

### Использование модуля Event (рекомендуется)

```python
from ErisPulse.Core.Event import message, notice

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        detail_type = event.get("detail_type")
        text = event.get_text()
        
        # Получить ID запущенной команды бота (если есть)
        cmd_id = event.get_command_id()
        if cmd_id:
            print(f"Получена команда: {cmd_id}")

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

### Использование стандартных событий OneBot12

```python
from ErisPulse import sdk

@sdk.adapter.on("message")
async def handle_message(event):
    if event["platform"] == "ideaura":
        user_id = event["self"]["user_id"]
        print(f"Сообщение от аккаунта: {user_id}")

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

## Примечания

1. Убедитесь, что все обработчики зарегистрированы до вызова `startup()`
2. Адаптер принимает события через постоянное WebSocket-соединение; при подключении автоматически запрашивает у API `internalToken` для аутентификации и поддерживает автопереподключение (фиксированная задержка 5 секунд)
3. Бинарный контент (изображения/видео и т. п.) принимает три формы ввода: bytes, URL, локальный путь
4. Ограничение размера файла — 10 МБ
5. Сообщения, отправленные самим ботом (`isSelf: true`), автоматически отфильтровываются и не порождают событий
6. @всех (`AtAll()`) требует прав администратора
7. При завершении программы вызывайте `shutdown()` для гарантированного освобождения ресурсов

---

### Ссылки

- [Основной репозиторий ErisPulse](https://github.com/ErisPulse/ErisPulse/)
- [Allons Cafe](https://cofe.allons-y.uk/)
- [Сопоставление протокола OneBot12](CoverToOnebot12.md)