#!/bin/bash
# Startup script for TaskPal deployment

echo "🚀 Starting TaskPal..."

# Start bot in background
cd /home/runner/workspace/bot && python bot.py &
BOT_PID=$!
echo "✅ Bot started (PID: $BOT_PID)"

# Start Mini App (foreground - this keeps the deployment alive)
cd /home/runner/workspace/webapp && python app.py
