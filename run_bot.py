#!/usr/bin/env python3
"""
Combined runner for TaskPal Bot + Mini App
Runs Mini App web server in background, bot in main thread
"""

import os
import sys
import threading

# Add directories to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'bot'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'webapp'))

def run_mini_app():
    """Run the Mini App web server in background thread"""
    print("🌐 Starting TaskPal Mini App on port 5000...")
    os.chdir('webapp')
    import app as webapp
    webapp.app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def main():
    # Start Mini App in background thread
    webapp_thread = threading.Thread(target=run_mini_app, daemon=True)
    webapp_thread.start()
    print("✅ Mini App started")
    
    # Run bot in main thread
    print("🤖 Starting Telegram bot in main thread...")
    import bot
    bot.main()

if __name__ == '__main__':
    main()
