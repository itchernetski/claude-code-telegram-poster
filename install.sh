#!/bin/bash
# Install telegram-poster skill for Claude Code.
# Copies SKILL.md and post_to_channel.py to ~/.claude/skills/telegram-poster/

set -e

SKILL_DIR="$HOME/.claude/skills/telegram-poster"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="$HOME/.claude/.env"

echo "Installing telegram-poster skill..."
echo ""

# Create skill directory
mkdir -p "$SKILL_DIR"

# Copy files
cp "$SCRIPT_DIR/SKILL.md" "$SKILL_DIR/SKILL.md"
cp "$SCRIPT_DIR/post_to_channel.py" "$SKILL_DIR/post_to_channel.py"
chmod +x "$SKILL_DIR/post_to_channel.py"

echo "  Skill files copied to $SKILL_DIR"

# Check .env configuration
echo ""
if [ ! -f "$ENV_FILE" ]; then
    echo "  ~/.claude/.env not found."
    echo "  Create it with your Telegram credentials:"
    echo ""
    echo "    mkdir -p ~/.claude"
    echo "    cat > ~/.claude/.env << 'EOF'"
    echo "TELEGRAM_BOT_TOKEN=your_bot_token_here"
    echo "TELEGRAM_CHANNEL_ID=@your_channel_username"
    echo "EOF"
    echo "    chmod 600 ~/.claude/.env"
    echo ""
else
    MISSING=""
    if ! grep -q "TELEGRAM_BOT_TOKEN" "$ENV_FILE"; then
        MISSING="TELEGRAM_BOT_TOKEN"
    fi
    if ! grep -q "TELEGRAM_CHANNEL_ID" "$ENV_FILE"; then
        if [ -n "$MISSING" ]; then
            MISSING="$MISSING, TELEGRAM_CHANNEL_ID"
        else
            MISSING="TELEGRAM_CHANNEL_ID"
        fi
    fi

    if [ -n "$MISSING" ]; then
        echo "  Missing in $ENV_FILE: $MISSING"
        echo "  Add the missing variables:"
        echo ""
        if echo "$MISSING" | grep -q "TELEGRAM_BOT_TOKEN"; then
            echo "    echo 'TELEGRAM_BOT_TOKEN=your_token' >> $ENV_FILE"
        fi
        if echo "$MISSING" | grep -q "TELEGRAM_CHANNEL_ID"; then
            echo "    echo 'TELEGRAM_CHANNEL_ID=@your_channel' >> $ENV_FILE"
        fi
        echo ""
    else
        echo "  Credentials found in $ENV_FILE"
    fi
fi

echo "Done! Restart Claude Code to activate the /telegram-post skill."
