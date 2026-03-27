---
name: telegram-poster
description: >
  Post to a Telegram channel where your bot is admin. Supports text (Markdown/HTML),
  photos, documents, polls, and media groups. Use when user says "/telegram-post",
  "опубликуй в канал", "post to channel", "отправь в телеграм", "запости в телеграм".
user_invocable: true
---

# Skill: Telegram Channel Poster

## Triggers
- `/telegram-post`
- "опубликуй в канал", "запости в телеграм", "отправь в канал", "пост в телеграм"
- "post to telegram channel", "publish to channel", "send to channel"

## Prerequisites
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHANNEL_ID` must be set in `~/.claude/.env`
- Bot must be added as admin to the target channel with "Post Messages" permission
- Script location: `~/.claude/skills/telegram-poster/post_to_channel.py`

## Workflow

### Step 1: Determine post type
Ask the user or infer from context:
- **text** — text message with Markdown/HTML formatting
- **photo** — image with optional caption (local file or URL)
- **document** — any file up to 50 MB with optional caption
- **poll** — question with 2-10 answer options
- **media_group** — album of 2-10 photos/documents with optional caption

### Step 2: Gather content
Based on post type, collect:
- **text**: the message text
- **photo**: file path or URL + optional caption
- **document**: file path + optional caption
- **poll**: question + comma-separated options
- **media_group**: comma-separated file paths + optional caption

For text and captions: ask which formatting to use (MarkdownV2 by default, HTML available).

**Important for MarkdownV2**: The following characters must be escaped with `\` in MarkdownV2 mode:
`_ * [ ] ( ) ~ > # + - = | { } . !`

If the user provides plain text without explicit formatting, prefer using `--parse-mode HTML` to avoid escaping issues. Use MarkdownV2 only when the user wants bold/italic/links and the text is properly escaped.

### Step 3: Preview (MANDATORY)
Before posting, ALWAYS show the user a preview:

```
📋 Preview:
- Type: {post_type}
- Channel: {channel_id}
- Text/Caption: {text}
- File(s): {file_paths if applicable}

Send this post? (yes/no)
```

**NEVER post without explicit user confirmation.**

### Step 4: Check credentials
Verify credentials exist:
```bash
grep -q "TELEGRAM_BOT_TOKEN" ~/.claude/.env && grep -q "TELEGRAM_CHANNEL_ID" ~/.claude/.env && echo "OK" || echo "MISSING"
```

If missing, guide the user:
1. Create a bot via @BotFather in Telegram
2. Add bot as admin to the channel
3. Add credentials to `~/.claude/.env`:
   ```
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
   TELEGRAM_CHANNEL_ID=@your_channel
   ```

### Step 5: Execute
Run the posting script:

**Text post:**
```bash
python3 ~/.claude/skills/telegram-poster/post_to_channel.py \
  --type text \
  --text "Your message here" \
  --parse-mode HTML
```

**Photo post:**
```bash
python3 ~/.claude/skills/telegram-poster/post_to_channel.py \
  --type photo \
  --file /path/to/image.jpg \
  --text "Caption" \
  --parse-mode HTML
```

**Document post:**
```bash
python3 ~/.claude/skills/telegram-poster/post_to_channel.py \
  --type document \
  --file /path/to/file.pdf \
  --text "Description" \
  --parse-mode HTML
```

**Poll:**
```bash
python3 ~/.claude/skills/telegram-poster/post_to_channel.py \
  --type poll \
  --question "What do you think?" \
  --options "Option A,Option B,Option C"
```

**Media group:**
```bash
python3 ~/.claude/skills/telegram-poster/post_to_channel.py \
  --type media_group \
  --files "/path/a.jpg,/path/b.jpg,/path/c.jpg" \
  --text "Album caption" \
  --parse-mode HTML
```

### Step 6: Report result
Parse the JSON output from the script:

**On success:**
```
Post published successfully!
Link: {link}
```

**On error:** show the error message and hint from the JSON output. Common issues:
- 401 — invalid bot token
- 403 — bot is not admin or lacks posting rights
- 400 "chat not found" — wrong channel ID
- File too large — Telegram limit is 50 MB

## Safety Rules
- **NEVER** post without explicit user confirmation
- **NEVER** auto-detect content and post it — always show preview first
- Before sending a file, verify it exists: `ls -la /path/to/file`
- If the user's text contains sensitive data, warn them before posting
- Match response language to user's language (Russian/English)

## Overriding Channel
To post to a different channel than configured in .env:
```bash
python3 ~/.claude/skills/telegram-poster/post_to_channel.py \
  --type text --text "Hello" --channel "@other_channel"
```
