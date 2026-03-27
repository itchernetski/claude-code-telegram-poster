#!/usr/bin/env python3
"""
Post content to a Telegram channel via Bot API.
Zero external dependencies — uses only Python stdlib.

Usage:
    python3 post_to_channel.py --type text --text "Hello, world!"
    python3 post_to_channel.py --type photo --file photo.jpg --text "Caption"
    python3 post_to_channel.py --type document --file report.pdf --text "Report"
    python3 post_to_channel.py --type poll --question "Vote?" --options "Yes,No,Maybe"
    python3 post_to_channel.py --type media_group --files "a.jpg,b.jpg" --text "Album"
"""

import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

ENV_FILE = os.path.expanduser("~/.claude/.env")
API_BASE = "https://api.telegram.org/bot{token}/{method}"


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

def load_env():
    """Load credentials from ~/.claude/.env."""
    env = {}
    if not os.path.exists(ENV_FILE):
        return env
    with open(ENV_FILE) as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                key, val = line.split("=", 1)
                env[key.strip()] = val.strip()
    return env


# ---------------------------------------------------------------------------
# Telegram API helpers
# ---------------------------------------------------------------------------

def tg_request(token, method, data=None):
    """Make a JSON-only Telegram Bot API request."""
    url = API_BASE.format(token=token, method=method)
    if data:
        payload = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            url, data=payload, headers={"Content-Type": "application/json"}
        )
    else:
        req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return {"ok": False, "error_code": e.code, "description": body}
    except Exception as exc:
        return {"ok": False, "description": str(exc)}


def build_multipart(fields, files):
    """
    Build a multipart/form-data body from fields dict and files dict.

    fields: {name: value}
    files:  {name: (filename, file_bytes, content_type)}

    Returns (body_bytes, content_type_header).
    """
    boundary = uuid.uuid4().hex
    lines = []

    for key, value in fields.items():
        lines.append(f"--{boundary}".encode())
        lines.append(
            f'Content-Disposition: form-data; name="{key}"'.encode()
        )
        lines.append(b"")
        lines.append(str(value).encode("utf-8"))

    for key, (filename, data, content_type) in files.items():
        lines.append(f"--{boundary}".encode())
        lines.append(
            f'Content-Disposition: form-data; name="{key}"; filename="{filename}"'.encode()
        )
        lines.append(f"Content-Type: {content_type}".encode())
        lines.append(b"")
        lines.append(data)

    lines.append(f"--{boundary}--".encode())
    lines.append(b"")

    body = b"\r\n".join(lines)
    content_type = f"multipart/form-data; boundary={boundary}"
    return body, content_type


def tg_request_multipart(token, method, fields, files):
    """Make a multipart Telegram Bot API request (for file uploads)."""
    url = API_BASE.format(token=token, method=method)
    body, content_type = build_multipart(fields, files)
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": content_type}
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body_resp = e.read().decode()
        try:
            return json.loads(body_resp)
        except json.JSONDecodeError:
            return {"ok": False, "error_code": e.code, "description": body_resp}
    except Exception as exc:
        return {"ok": False, "description": str(exc)}


def read_file(path):
    """Read a file and return (filename, bytes, content_type)."""
    path = os.path.expanduser(path)
    if not os.path.isfile(path):
        error_exit(f"File not found: {path}")
    filename = os.path.basename(path)
    ct = mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        data = f.read()
    return filename, data, ct


# ---------------------------------------------------------------------------
# Post types
# ---------------------------------------------------------------------------

def send_text(token, channel_id, text, parse_mode="MarkdownV2",
              disable_preview=False):
    """Send a text message."""
    data = {
        "chat_id": channel_id,
        "text": text,
        "parse_mode": parse_mode,
    }
    if disable_preview:
        data["disable_web_page_preview"] = True
    return tg_request(token, "sendMessage", data)


def send_photo(token, channel_id, photo, caption="",
               parse_mode="MarkdownV2"):
    """Send a photo (local file or URL)."""
    # If it looks like a URL, send as string param
    if photo.startswith("http://") or photo.startswith("https://"):
        data = {
            "chat_id": channel_id,
            "photo": photo,
            "parse_mode": parse_mode,
        }
        if caption:
            data["caption"] = caption
        return tg_request(token, "sendPhoto", data)

    # Local file — upload via multipart
    filename, file_data, ct = read_file(photo)
    fields = {"chat_id": channel_id, "parse_mode": parse_mode}
    if caption:
        fields["caption"] = caption
    files = {"photo": (filename, file_data, ct)}
    return tg_request_multipart(token, "sendPhoto", fields, files)


def send_document(token, channel_id, doc_path, caption="",
                  parse_mode="MarkdownV2"):
    """Send a document file."""
    filename, file_data, ct = read_file(doc_path)
    fields = {"chat_id": channel_id, "parse_mode": parse_mode}
    if caption:
        fields["caption"] = caption
    files = {"document": (filename, file_data, ct)}
    return tg_request_multipart(token, "sendDocument", fields, files)


def send_poll(token, channel_id, question, options,
              is_anonymous=True, allows_multiple=False):
    """Send a poll."""
    data = {
        "chat_id": channel_id,
        "question": question,
        "options": json.dumps(options),
        "is_anonymous": is_anonymous,
        "allows_multiple_answers": allows_multiple,
    }
    return tg_request(token, "sendPoll", data)


def send_media_group(token, channel_id, file_paths, caption="",
                     parse_mode="MarkdownV2"):
    """Send a media group (album) of photos/documents."""
    if len(file_paths) < 2:
        error_exit("Media group requires at least 2 files.")
    if len(file_paths) > 10:
        error_exit("Media group supports at most 10 files.")

    media = []
    files = {}

    for i, path in enumerate(file_paths):
        filename, file_data, ct = read_file(path)
        attach_key = f"file{i}"
        files[attach_key] = (filename, file_data, ct)

        # Determine type from content type
        media_type = "photo" if ct.startswith("image/") else "document"
        entry = {
            "type": media_type,
            "media": f"attach://{attach_key}",
        }
        # Caption goes on first item only
        if i == 0 and caption:
            entry["caption"] = caption
            entry["parse_mode"] = parse_mode
        media.append(entry)

    fields = {
        "chat_id": channel_id,
        "media": json.dumps(media),
    }
    return tg_request_multipart(token, "sendMediaGroup", fields, files)


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def make_link(channel_id, message_id):
    """Generate a t.me link for the posted message."""
    cid = str(channel_id)
    if cid.startswith("@"):
        return f"https://t.me/{cid[1:]}/{message_id}"
    # Numeric channel IDs: strip -100 prefix for link
    cid_num = cid.lstrip("-")
    if cid_num.startswith("100"):
        cid_num = cid_num[3:]
    return f"https://t.me/c/{cid_num}/{message_id}"


def format_result(response, channel_id):
    """Format Telegram API response as structured JSON output."""
    if not response:
        return {"ok": False, "error": "No response from Telegram API"}

    if not response.get("ok"):
        code = response.get("error_code", 0)
        desc = response.get("description", "Unknown error")
        hint = ""
        if code == 401:
            hint = "Bot token is invalid. Check TELEGRAM_BOT_TOKEN in ~/.claude/.env"
        elif code == 403:
            hint = "Bot is not an admin of this channel or lacks 'Post Messages' permission"
        elif "chat not found" in desc.lower():
            hint = "Channel not found. Check TELEGRAM_CHANNEL_ID (use @username or numeric ID)"
        elif "file" in desc.lower() and "big" in desc.lower():
            hint = "File exceeds Telegram's 50 MB upload limit"
        return {
            "ok": False,
            "error": desc,
            "error_code": code,
            "hint": hint,
        }

    result = response.get("result", {})
    # sendMediaGroup returns a list
    if isinstance(result, list):
        msg_id = result[0].get("message_id", 0) if result else 0
    else:
        msg_id = result.get("message_id", 0)

    return {
        "ok": True,
        "message_id": msg_id,
        "chat": str(channel_id),
        "link": make_link(channel_id, msg_id),
    }


def error_exit(msg):
    """Print error JSON and exit."""
    print(json.dumps({"ok": False, "error": msg}))
    sys.exit(1)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Post to a Telegram channel via Bot API"
    )
    parser.add_argument(
        "--type",
        required=True,
        choices=["text", "photo", "document", "poll", "media_group"],
        help="Type of post to send",
    )
    parser.add_argument("--text", default="", help="Message text or caption")
    parser.add_argument("--file", default="", help="Path to file (photo/document)")
    parser.add_argument(
        "--files", default="", help="Comma-separated file paths (media group)"
    )
    parser.add_argument(
        "--parse-mode",
        default="MarkdownV2",
        choices=["MarkdownV2", "HTML", "Markdown"],
        help="Text formatting mode (default: MarkdownV2)",
    )
    parser.add_argument("--question", default="", help="Poll question")
    parser.add_argument(
        "--options", default="", help="Poll options (comma-separated)"
    )
    parser.add_argument(
        "--channel", default="", help="Override channel ID from .env"
    )
    parser.add_argument(
        "--disable-preview",
        action="store_true",
        help="Disable link preview for text posts",
    )
    parser.add_argument(
        "--anonymous",
        action="store_true",
        default=True,
        help="Make poll anonymous (default: true)",
    )
    parser.add_argument(
        "--multiple",
        action="store_true",
        help="Allow multiple poll answers",
    )

    args = parser.parse_args()

    # Load credentials
    env = load_env()
    token = env.get("TELEGRAM_BOT_TOKEN")
    channel_id = args.channel or env.get("TELEGRAM_CHANNEL_ID")

    if not token:
        error_exit(
            "TELEGRAM_BOT_TOKEN not found. "
            "Add it to ~/.claude/.env or create it via @BotFather"
        )
    if not channel_id:
        error_exit(
            "TELEGRAM_CHANNEL_ID not set. "
            "Add it to ~/.claude/.env or use --channel flag"
        )

    # Dispatch by type
    if args.type == "text":
        if not args.text:
            error_exit("--text is required for text posts")
        response = send_text(
            token, channel_id, args.text, args.parse_mode, args.disable_preview
        )

    elif args.type == "photo":
        if not args.file:
            error_exit("--file is required for photo posts")
        response = send_photo(
            token, channel_id, args.file, args.text, args.parse_mode
        )

    elif args.type == "document":
        if not args.file:
            error_exit("--file is required for document posts")
        response = send_document(
            token, channel_id, args.file, args.text, args.parse_mode
        )

    elif args.type == "poll":
        if not args.question:
            error_exit("--question is required for polls")
        if not args.options:
            error_exit("--options is required for polls (comma-separated)")
        options = [o.strip() for o in args.options.split(",")]
        if len(options) < 2:
            error_exit("Poll requires at least 2 options")
        response = send_poll(
            token, channel_id, args.question, options,
            args.anonymous, args.multiple,
        )

    elif args.type == "media_group":
        if not args.files:
            error_exit("--files is required for media groups (comma-separated)")
        file_paths = [p.strip() for p in args.files.split(",")]
        response = send_media_group(
            token, channel_id, file_paths, args.text, args.parse_mode
        )

    else:
        error_exit(f"Unknown type: {args.type}")

    # Output result
    result = format_result(response, channel_id)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
