# Claude Code Telegram Poster

Skill для Claude Code, который публикует посты в Telegram-каналы через бота-администратора.

A Claude Code skill that posts to Telegram channels via a bot admin. Zero dependencies — uses only Python stdlib.

## Возможности / Features

- **Текстовые посты** с Markdown/HTML форматированием / Text posts with Markdown/HTML formatting
- **Фото** с подписями (локальный файл или URL) / Photos with captions (local file or URL)
- **Документы** — любые файлы до 50 МБ / Documents — any file up to 50 MB
- **Опросы** с 2-10 вариантами ответа / Polls with 2-10 options
- **Медиагруппы** — альбомы из 2-10 фото/документов / Media groups — albums of 2-10 photos/documents

## Требования / Prerequisites

- Python 3.6+
- Telegram-бот (создать через [@BotFather](https://t.me/BotFather))
- Бот должен быть **администратором канала** с правом «Публикация сообщений»
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (для использования как skill)

## Установка / Installation

### 1. Создание бота / Create a Bot

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot` и следуйте инструкциям
3. Сохраните полученный токен (формат: `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`)

### 2. Добавление бота в канал / Add Bot to Channel

1. Откройте настройки канала → Администраторы
2. Добавьте бота как администратора
3. Включите право «Публикация сообщений» / «Post Messages»

### 3. Установка skill / Install the Skill

```bash
git clone https://github.com/ilyacherevkov/claude-code-telegram-poster.git
cd claude-code-telegram-poster
bash install.sh
```

### 4. Настройка credentials / Configure Credentials

Добавьте в `~/.claude/.env`:

```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_CHANNEL_ID=@your_channel_username
```

> `TELEGRAM_CHANNEL_ID` может быть `@username` канала или числовой ID (например, `-1001234567890`)

## Использование / Usage

### Через Claude Code (рекомендуется)

Просто скажите Claude:

```
/telegram-post
```

Или используйте естественный язык:

```
Опубликуй в канал: "Привет, это тестовый пост!"
Post to channel: "Hello, this is a test post!"
Отправь фото photo.jpg в канал с подписью "Новая фотография"
Создай опрос "Какой язык лучше?" с вариантами Python, Go, Rust
```

Claude покажет превью поста и попросит подтверждение перед отправкой.

### Через командную строку / CLI

**Текстовый пост:**
```bash
python3 post_to_channel.py --type text --text "Hello, world!" --parse-mode HTML
```

**Фото:**
```bash
python3 post_to_channel.py --type photo --file photo.jpg --text "Caption" --parse-mode HTML
```

**Фото по URL:**
```bash
python3 post_to_channel.py --type photo --file "https://example.com/image.jpg" --text "From URL"
```

**Документ:**
```bash
python3 post_to_channel.py --type document --file report.pdf --text "Monthly report"
```

**Опрос:**
```bash
python3 post_to_channel.py --type poll --question "What do you think?" --options "Yes,No,Maybe"
```

**Медиагруппа (альбом):**
```bash
python3 post_to_channel.py --type media_group --files "a.jpg,b.jpg,c.jpg" --text "Album"
```

**В другой канал:**
```bash
python3 post_to_channel.py --type text --text "Hello" --channel "@other_channel"
```

### Все параметры CLI

| Параметр | Описание |
|----------|----------|
| `--type` | `text`, `photo`, `document`, `poll`, `media_group` (обязательный) |
| `--text` | Текст сообщения или подпись к медиа |
| `--file` | Путь к файлу или URL (для photo/document) |
| `--files` | Пути к файлам через запятую (для media_group) |
| `--parse-mode` | `MarkdownV2`, `HTML`, `Markdown` (по умолчанию: `MarkdownV2`) |
| `--question` | Вопрос для опроса |
| `--options` | Варианты ответа через запятую |
| `--channel` | Переопределить канал из .env |
| `--disable-preview` | Отключить превью ссылок |
| `--anonymous` | Анонимный опрос (по умолчанию: да) |
| `--multiple` | Разрешить несколько ответов в опросе |

### Формат вывода / Output Format

Скрипт выводит JSON:

```json
{
  "ok": true,
  "message_id": 12345,
  "chat": "@your_channel",
  "link": "https://t.me/your_channel/12345"
}
```

При ошибке:

```json
{
  "ok": false,
  "error": "Forbidden: bot is not a member of the channel chat",
  "error_code": 403,
  "hint": "Bot is not an admin of this channel or lacks 'Post Messages' permission"
}
```

## Структура проекта / Project Structure

```
claude-code-telegram-poster/
├── README.md              # Документация
├── LICENSE                # MIT License
├── .env.example           # Шаблон credentials
├── .gitignore             # Защита секретов
├── SKILL.md               # Определение skill для Claude Code
├── post_to_channel.py     # Скрипт публикации (stdlib only)
└── install.sh             # Установка skill
```

## Безопасность / Security

- Credentials хранятся в `~/.claude/.env` и **никогда не коммитятся** в git
- Бот имеет ограниченные права (только публикация)
- Skill **всегда показывает превью** и требует подтверждения перед отправкой
- Скрипт не использует внешних зависимостей — только Python stdlib

## Совместимость / Compatibility

Работает вместе с [claude-code-telegram-hooks](https://github.com/ilyacherevkov/claude-code-telegram-hooks) — используют один и тот же `TELEGRAM_BOT_TOKEN` из `~/.claude/.env`.

## Лицензия / License

MIT
