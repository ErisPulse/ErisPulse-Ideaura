[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Возможности платформы Allons Cafe (RockyChat)

AllonsAdapter (ранее IdeauraAdapter) — адаптер на базе API платформы Allons Cafe (RockyChat). Он объединяет все функциональные модули платформы и предоставляет единые интерфейсы обработки событий и операций с сообщениями.

---

## Информация о документе

- Модуль: ErisPulse-Ideaura
- Версия модуля: 4.3.2
- Мейнтейнер: ErisPulse
- Последнее обновление: 2026-11-10

## Основная информация

- О платформе: Allons Cafe (RockyChat) — платформа мгновенных сообщений
- Имя адаптера: IdeauraAdapter
- Имя Python-пакета: `AllonsAdapter` (старое имя `IdeauraAdapter` сохраняется как переходная прокладка с DeprecationWarning при импорте, удаляется в следующем мажорном выпуске; секция конфигурации `[IdeauraAdapter.*]` не меняется)
- Поддержка нескольких аккаунтов: несколько аккаунтов настраиваются через Bot Token
- Цепочные модификаторы: поддерживаются цепочные методы-модификаторы `.At()`, `.AtAll()`, `.Reply()`, `.Command()` и др.
- Совместимость с OneBot12: поддерживается отправка сообщений в формате OneBot12

## Приведение к стандарту (4.3.2)

### События и аккаунты

1. **Внедрение `self.account_id` в события**: каждое событие несёт имя аккаунта, который его породил; при нескольких аккаунтах `event.reply()` автоматически отправляет через этот аккаунт
2. **Новое опциональное поле `bot_id` в конфигурации аккаунта**: `IdeauraAccountConfig` поддерживает `bot_id` для явного указания ID пользователя-бота аккаунта
3. **В события заявок в друзья добавлен стандартный `request_id`**: в событиях `friend_request` / `friend_event` появился `request_id` верхнего уровня (совпадает с `ideaura_request_id`); события можно одобрять/отклонять через `event.approve()` / `event.reject()`

Пример обработки заявки в друзья:

```python
from ErisPulse.Core.Event import request

@request.on_request()
async def handle_friend_request(event):
    if event.get("platform") != "ideaura":
        return
    # event["request_id"] совпадает с ideaura_request_id
    if event.get("detail_type") == "friend":
        await event.approve()    # Принять заявку в друзья
    # await event.reject()       # Отклонить заявку в друзья
```

Контракт интерфейса следует стандарту SDK: docs/zh-CN/standards/request-action-spec.md (спецификация действий запросов и одобрения).

### Спецификация действий и кодов ошибок

1. **Имена стандартных действий больше не пересылаются как HTTP-пути**: при передаче в `call_api` нереализованного имени стандартного действия (например, `get_self_info`) явно возвращается 10002, а не пересылка платформе как HTTP-путь; вызовы HTTP-путей платформы должны использовать префикс `/api/`
2. Коды ошибок стандартизированы (старые значения — исходные HTTP-коды, `-1`, `34000` и т. п. — полностью убраны):

| retcode | Описание |
|---------|------|
| 0 | Успех |
| 33001 | Сетевая ошибка (исключение запроса, таймаут и т. п.) |
| 34100 | Ошибка платформы (исходный ответ сохраняется в поле `ideaura_raw`) |
| 10002 | Неподдерживаемое действие / сегмент сообщения (нереализованные стандартные действия, сегменты Face и т. п.) |

### Спецификация Send

- Имя метода HTML — `HTML` (`Html` — сохранённый псевдоним)
- Сегменты `Face` возвращают результат с ошибкой 10002 (больше не понижаются до отправки простым текстом) и пишут warning в лог
- Неизвестные сегменты сообщений в Raw_ob12 пропускаются с warning; если ни один сегмент не может быть обработан, возвращается 10002

## Обновление парадигмы v5 (4.1.0)

- **Наследование BaseConverter**: общие поля конвертера строятся фреймворковым build_base_event
- **Принадлежность задач spawn_background**: задачи подключения аккаунтов переведены на runtime.spawn_background
- **Мягкая зависимость от фреймворка**: обнаружение ErisPulse>=2.7.1 во время выполнения с уведомлением; лог версии при запуске
- Запросный интерфейс Request DSL (`Request(request_id)`) отложен; одобрение заявок в друзья уже доступно через события `event.approve()` / `event.reject()` (см. «Приведение к стандарту (4.3.2)»)


### Подключённые возможности платформы

- **События**: редактирование/отзыв/пересылка/прочтение сообщений (ideaura_message_*), заявки в друзья (friend_request), добавление/удаление друзей (friend_increase/decrease), онлайн-статус (friend_online/offline)
- **Отправка**: Text / Image / Markdown / Raw_ob12 (с цепочными модификаторами Reply/At/AtAll)
- **Одобрение заявок в друзья**: с 4.3.2 через события `event.approve()` / `event.reject()`
- **Не подключено**: Api DSL (будет добавлено после открытия REST-поверхности платформы), запросный интерфейс Request DSL

---

## Поддерживаемые типы отправляемых сообщений

Все методы отправки используют цепочный синтаксис, например:
```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

await ideaura.Send.To("group", "chatroom").Text("Hello World!")
```

Поддерживаемые типы отправки:
- `.Text(text: str)`: отправить простое текстовое сообщение.
- `.Image(file, filename: str = None)`: отправить изображение; поддерживает bytes/URL/локальный путь.
- `.Video(file, filename: str = None)`: отправить видео; поддерживает bytes/URL/локальный путь.
- `.File(file, filename: str = None)`: отправить файл; поддерживает bytes/URL/локальный путь.
- `.Voice(file, filename: str = None)`: отправить голосовое сообщение (отправляется как файл).
- `.Face(face_id: str)`: отправить стикер (с 4.3.2 **не поддерживается платформой**; возвращает retcode=10002 и пропускается, больше не понижаются до текста).
- `.Markdown(text: str)`: отправить сообщение в формате Markdown.
- `.HTML(html: str)`: отправить сообщение в формате HTML (`Html` — сохранённый псевдоним).
- `.MergeForward(nodes, title="合并聊天记录")`: отправить объединённое пересланное сообщение (заголовок по умолчанию — литерал «合并聊天记录», т. е. «объединённая история чата»; рендерится как сворачиваемая HTML-карточка `<details>`).
- `.Edit(message_id: str, text: str, content_type: str = "text")`: отредактировать существующее сообщение.
- `.Recall(message_id: str)`: отозвать сообщение.

### Цепочные методы-модификаторы (комбинируются)

Цепочные модификаторы возвращают `self`, поддерживают цепочки вызовов и должны вызываться перед финальным методом отправки:

- `.At(user_id: str, name: str = None)`: @ указанного пользователя.
- `.AtAll()`: @ всех.
- `.Reply(message_id: str)`: ответить на указанное сообщение.
- `.Command(command_id: str)`: запустить команду бота; используется вместе с методом отправки (сообщение отправляется как указанная команда).

### Примеры цепочек

```python
# Базовая отправка
await ideaura.Send.To("user", user_id).Text("Hello")

# Запуск команды бота
await ideaura.Send.To("group", "chatroom").Command("550e8400-e29b-41d4-a716-446655440000").Text("/weather Пекин")

# @ пользователя
await ideaura.Send.To("group", "chatroom").At("456").Text("@Ли Сы привет")

# @ нескольких пользователей
await ideaura.Send.To("group", "chatroom").At("456").At("789").Text("@несколько пользователей")

# Ответ на сообщение
await ideaura.Send.To("group", "chatroom").Reply(msg_id).Text("Ответное сообщение")

# Ответ + @
await ideaura.Send.To("group", "chatroom").Reply(msg_id).At("456").Text("Ответ и @")

# Сообщение в формате HTML
await ideaura.Send.To("group", "chatroom").HTML("<p>HTML-сообщение</p>")
```

### Отправка по разным целям

```python
# Отправка в чат-комнату
await ideaura.Send.To("group", "chatroom").Text("Сообщение чат-комнаты")

# Отправка в топик
await ideaura.Send.To("group", "topic_id").Text("Сообщение топика")

# Отправка личного сообщения
await ideaura.Send.To("user", "user_id").Text("Личное сообщение")
```

### Поддержка сообщений OneBot12

Адаптер поддерживает отправку сообщений в формате OneBot12 для межплатформенной совместимости:

- `.Raw_ob12(message: List[Dict], **kwargs)`: отправить сообщение в формате OneBot12.

```python
# Отправка сообщения в формате OneBot12
ob12_msg = [{"type": "text", "data": {"text": "Hello"}}]
await ideaura.Send.To("user", user_id).Raw_ob12(ob12_msg)

# Вместе с цепочными модификаторами
ob12_msg = [{"type": "text", "data": {"text": "Ответное сообщение"}}]
await ideaura.Send.To("group", "chatroom").Reply(msg_id).Raw_ob12(ob12_msg)
```

> Неизвестные сегменты сообщений пропускаются с warning в логе; если ни один сегмент не может быть обработан, возвращается retcode=10002.

## Возвращаемые значения методов отправки

Все методы отправки возвращают объект Task, который можно напрямую await для получения результата. Результаты следуют стандартизированной спецификации возвратов адаптеров ErisPulse:

```python
{
    "status": "ok",           // Статус выполнения
    "retcode": 0,             // Код возврата (0 — успех; коды ошибок см. «Приведение к стандарту (4.3.2)»)
    "data": {...},            // Данные ответа
    "self": {...},            // Информация о себе (включает user_id)
    "message_id": "123456",   // ID сообщения
    "message": "",            // Сообщение об ошибке
    "ideaura_raw": {...}      // Исходные данные ответа
}
```

## Специфичные типы событий платформы

Перед использованием этих возможностей проверяйте `platform=="ideaura"`.

### Ключевые отличия

1. Специфичные типы событий:
    - Редактирование сообщения: ideaura_message_edit
    - Отзыв сообщения: ideaura_message_recall
    - Пересылка сообщения: ideaura_message_forward
    - Прочтение сообщения: ideaura_message_read
    - Отклонение заявки в друзья: ideaura_friend_rejected
    - Друг онлайн: ideaura_friend_online
    - Друг офлайн: ideaura_friend_offline
    - Смена статуса пользователя: ideaura_user_status_change
    - Сегмент пересланного сообщения: ideaura_forwarded
    - Сегмент-маркер редактирования: ideaura_edited
    - Сегмент сообщения Markdown: ideaura_markdown
    - Сегмент сообщения HTML: ideaura_html
    - Сегмент команды бота: ideaura_command
2. Поля расширений:
    - Все специфичные поля помечены префиксом `ideaura_`
    - Исходные данные сохраняются в поле `ideaura_raw`
    - `self.user_id` события — ID пользователя текущего аккаунта; `self.account_id` — имя аккаунта

### Событие редактирования сообщения

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_edit",
  "platform": "ideaura",
  "message_id": "ID сообщения",
  "user_id": "ID редактора",
  "ideaura_new_content": "содержимое после редактирования",
  "ideaura_updated_message": { ... },
  "ideaura_source_type": "chatroom/topic/private"
}
```

### Событие отзыва сообщения

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_recall",
  "platform": "ideaura",
  "message_id": "ID отозванного сообщения",
  "user_id": "ID отозвавшего",
  "group_id": "chatroom",
  "ideaura_source_type": "chatroom",
  "ideaura_recall_time": "время отзыва",
  "ideaura_is_self": false
}
```

### Событие пересылки сообщения

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_forward",
  "platform": "ideaura",
  "message_id": "ID исходного сообщения",
  "user_id": "ID переславшего",
  "ideaura_forward_to": "ID целевого топика",
  "ideaura_original_message_id": "ID исходного сообщения",
  "ideaura_forwarded_message_id": "ID нового сообщения после пересылки"
}
```

### Событие прочтения сообщения

```python
{
  "type": "notice",
  "detail_type": "ideaura_message_read",
  "platform": "ideaura",
  "message_id": "ID сообщения",
  "ideaura_reader_id": "ID прочитавшего",
  "ideaura_reader_name": "ник прочитавшего"
}
```

### Событие выхода друга в онлайн

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_online",
  "platform": "ideaura",
  "user_id": "ID друга",
  "user_nickname": "ник друга",
  "ideaura_friend_avatar": "URL аватара",
  "ideaura_presence_status": "online"
}
```

### Событие ухода друга в офлайн

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_offline",
  "platform": "ideaura",
  "user_id": "ID друга",
  "ideaura_presence_status": "offline"
}
```

### Событие смены статуса пользователя

```python
{
  "type": "notice",
  "detail_type": "ideaura_user_status_change",
  "platform": "ideaura",
  "user_id": "ID пользователя",
  "ideaura_status": "новый статус",
  "ideaura_previous_status": "старый статус"
}
```

### Событие заявки в друзья

С 4.3.2 добавлено стандартное поле верхнего уровня `request_id` (совпадает с `ideaura_request_id`); одобрение/отклонение через `event.approve()` / `event.reject()`:

```python
{
  "type": "request",
  "detail_type": "friend",
  "platform": "ideaura",
  "user_id": "ID заявителя",
  "user_nickname": "ник заявителя",
  "request_id": "ID заявки",
  "ideaura_request_id": "ID заявки",
  "ideaura_message": "сообщение-подтверждение"
}
```

### Событие отклонения заявки в друзья

```python
{
  "type": "notice",
  "detail_type": "ideaura_friend_rejected",
  "platform": "ideaura",
  "user_id": "ID отклонившего",
  "user_nickname": "ник отклонившего",
  "ideaura_request_id": "ID заявки",
  "ideaura_requester_id": "ID инициатора заявки",
  "ideaura_requester_name": "ник инициатора заявки"
}
```

### Сегмент пересланного сообщения (ideaura_forwarded)

При получении пересланного сообщения тип сегмента — `ideaura_forwarded`:

```json
{
  "type": "ideaura_forwarded",
  "data": {
    "forward_source_id": "1001",
    "original_message_id": "1001"
  }
}
```

| Поле | Тип | Описание |
|------|------|------|
| `forward_source_id` | string | ID сообщения-источника пересылки |
| `original_message_id` | string | ID исходного сообщения |

### Сегмент команды бота (ideaura_command)

Когда пользователь запускает команду бота, тип сегмента — `ideaura_command`:

```json
{
  "type": "ideaura_command",
  "data": {
    "command_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

| Поле | Тип | Описание |
|------|------|------|
| `command_id` | string | UUID команды |

### Пример обработки событий

```python
from ErisPulse.Core.Event import notice, message

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "ideaura":
        # Обработка событий сообщений
        for segment in event.get("message", []):
            if segment.get("type") == "ideaura_forwarded":
                data = segment["data"]
                print(f"Пересланное сообщение, ID источника: {data['forward_source_id']}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() != "ideaura":
        return

    detail_type = event.get("detail_type")

    if detail_type == "ideaura_message_edit":
        new_content = event.get("ideaura_new_content", "")
        print(f"Сообщение отредактировано: {new_content}")

    elif detail_type == "ideaura_message_recall":
        message_id = event.get("message_id")
        print(f"Сообщение отозвано: {message_id}")

    elif detail_type == "ideaura_friend_online":
        friend_name = event.get_user_nickname()
        print(f"Друг онлайн: {friend_name}")

    elif detail_type == "ideaura_user_status_change":
        status = event.get("ideaura_status")
        print(f"Смена статуса пользователя: {status}")
```

## Методы расширения Event Mixin

Адаптер регистрирует следующие специфичные для платформы методы, доступные только при `platform == "ideaura"`:

| Метод | Тип возврата | Описание |
|------|----------|------|
| `get_source_type()` | `str` | Тип источника сообщения (`chatroom`/`topic`/`private`) |
| `get_sender_name()` | `str` | Ник отправителя |
| `get_sender_avatar()` | `str` | URL аватара отправителя |
| `is_sender_bot()` | `bool` | Является ли отправитель ботом |
| `is_receiver_bot()` | `bool` | Является ли получатель ботом |
| `get_command_id()` | `str` | ID запущенной команды бота (если есть, `ideaura_command_id`) |
| `get_command()` | `str` | Псевдоним `get_command_id()` |
| `get_topic_name()` | `str` | Название топика |
| `get_message_type()` | `str` | Тип сообщения (normal/edited/forwarded/quoted) |
| `get_message_subtype()` | `str` | Подтип сообщения (text/image/video/file/markdown/html) |
| `is_self_message()` | `bool` | Отправлено ли сообщение самим собой |

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event.get_platform() != "ideaura":
        return

    # Получить ID запущенной команды бота (если есть)
    cmd_id = event.get_command_id()
    if cmd_id:
        print(f"Получена команда: {cmd_id}")
```

---

## Конфигурация нескольких аккаунтов

### Описание конфигурации

IdeauraAdapter поддерживает одновременную настройку и работу нескольких аккаунтов с аутентификацией по **Bot Token**.

> [!WARNING]
> С 4.0.1 **вход по email/паролю удалён**; поддерживаются только Bot Token. Bot Token получается на [открытой платформе MSCPO](https://open.mscpo.com/rockychat/bots) (начинается с `bot-token-`).

```toml
# config.toml
# Аккаунт 1
[IdeauraAdapter.accounts.default]
token = "bot-token-xxxxxx1"      # API Token бота (обязательно)
bot_id = ""                      # ID пользователя-бота (опционально, явно задаёт бота аккаунта)
enabled = true                   # Включён ли аккаунт (опционально, по умолчанию true)

# Аккаунт 2
[IdeauraAdapter.accounts.bot2]
token = "bot-token-xxxxxx2"
bot_id = ""
enabled = true

# Опционально: собственные адреса серверов
[IdeauraAdapter]
base_url = "https://api.mscpo.com/api/rockychat"
ws_url = "wss://api-cofe.allons-y.uk:3009/mqtt"
heartbeat_interval = 30
```

**Описание параметров:**
- `token`: API Token бота (обязательно, начинается с `bot-token-`)
- `bot_id`: ID пользователя-бота (опционально, с 4.3.2; явно задаёт бота аккаунта)
- `enabled`: включён ли этот аккаунт (опционально, по умолчанию true)

**Глобальные параметры:**
- `base_url`: адрес API-сервера (опционально, по умолчанию `https://api.mscpo.com/api/rockychat`)
- `ws_url`: адрес WebSocket-сервера (опционально, по умолчанию официальный адрес Allons Cafe)
- `heartbeat_interval`: интервал heartbeat в секундах (опционально, по умолчанию 30 секунд)

### Указание аккаунта через Send DSL

Метод `Using()` позволяет выбрать, какой аккаунт отправляет сообщение:

```python
from ErisPulse.Core import adapter
ideaura = adapter.get("ideaura")

# Отправка с указанием имени аккаунта
await ideaura.Send.Using("default").To("user", "user123").Text("Hello from account 1!")

# Отправка с указанием user_id (автоматическое сопоставление с аккаунтом)
await ideaura.Send.Using("456").To("group", "chatroom").Text("Hello from account 2!")

# Без указания используется первый включённый аккаунт
await ideaura.Send.To("user", "user123").Text("Hello from default account!")
```

### Идентификация аккаунта в событиях

Полученные события автоматически содержат информацию об аккаунте (с 4.3.2 `self.account_id` — имя аккаунта):

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event["platform"] == "ideaura":
        account_id = event["self"]["account_id"]
        print(f"Сообщение от аккаунта: {account_id}")
```

---

## Описание полей расширений

- Все специфичные поля помечены префиксом `ideaura_` во избежание конфликтов со стандартными полями
- Исходные данные сохраняются в поле `ideaura_raw` для доступа к полным исходным данным платформы
- `self.user_id` — ID пользователя текущего аккаунта; `self.account_id` — имя аккаунта
- `ideaura_source_type`: тип источника сообщения (`chatroom`/`topic`/`private`)
- `ideaura_sender_name`: ник отправителя
- `ideaura_sender_avatar`: URL аватара отправителя
- `ideaura_sender_is_bot`: является ли отправитель ботом
- `ideaura_is_self`: отправлено ли сообщение самим собой (собственные сообщения уже отфильтрованы)
- `ideaura_topic_name`: название топика
- `ideaura_message_type`: тип сообщения (normal/edited/forwarded/quoted)
- `ideaura_message_subtype`: подтип сообщения (text/image/video/file/markdown/html)

### Особенности обработки файлов

- Ограничение размера файла: 10 МБ (действует и для скачивания, и для локального чтения)
- Автоопределение типа файла: фактический тип определяется по магическим байтам заголовка файла
- Умный разбор имени файла: бессмысленные расширения вроде `.bin`/`.dat`/`.tmp` исправляются автоматически
- Поддерживаются три формы ввода файла: bytes, URL, локальный путь
- Файлы по URL автоматически скачиваются и загружаются на сервер

### Поддерживаемые типы файлов

Определяются автоматически по магическим байтам:

| Тип | Расширения |
|------|--------|
| Изображение | png, jpg, gif, webp |
| Видео | mp4, avi, flv |
| Аудио | mp3, wav, ogg |
| Документ | pdf, docx |

---

## Примечания

1. Адрес API-сервера по умолчанию — `https://api.mscpo.com/api/rockychat` (настраивается через `base_url`); адрес WebSocket `wss://api-cofe.allons-y.uk:3009/mqtt` является фиксированным адресом платформы и не меняется вместе с именем адаптера
2. Адаптер принимает события через постоянное WebSocket-соединение и поддерживает автопереподключение (фиксированная задержка 5 секунд)
3. Сообщения, отправленные самим ботом (`isSelf: true`), автоматически отфильтровываются и не порождают событий
4. @всех (`AtAll()`) требует прав администратора
5. Ограничение размера загружаемого файла — 10 МБ
6. Аудиофайлы отправляются как подтип `file` (платформа не выделяет отдельный тип аудио)
7. Стикеры (`Face()`) не поддерживаются платформой; возвращают retcode=10002 и пропускаются (больше не сводятся к простому тексту)
8. При завершении программы вызывайте `shutdown()` для гарантированного освобождения ресурсов