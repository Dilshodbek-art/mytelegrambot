# TaskPal

## Overview
TaskPal is a hybrid multilingual Telegram productivity bot with a modern web-based Mini App. It combines a traditional Telegram bot interface with a sleek dark-themed web application, supporting three languages: English 🇬🇧, Russian 🇷🇺, and Uzbek 🇺🇿.

The project features:
- **Telegram Bot**: Simplified interface showing only "Launch TaskPal" button with user count
- **Mini App**: Full-featured web interface with task management, expense tracking, reminders, focus timer, and more
- **Multilingual**: Complete language support across both bot and Mini App
- **Secure**: Production-grade HMAC signature verification for Telegram WebApp authentication

## Features

### Core Task Management
- **Multilingual Support**: Choose between English, Russian, and Uzbek
- **Add Tasks**: Create tasks with description, category (🏋️ Health, 💼 Work, 🎓 Study, 🧘 Personal), time (HH:MM), and repeat options (daily/weekly/no)
- **View Tasks**: See all tasks with category icons, completion status, and recurring indicators
- **Today's Tasks**: View only incomplete tasks for today
- **Mark as Done**: Complete tasks and earn XP (10 XP per task)
- **Delete Tasks**: Remove specific tasks, clear completed only, or clear all with confirmation
- **Smart Reminders**: Automatic reminders with "Remind me in 10 minutes" button

### Advanced Features
- **Pomodoro Focus Timer**: Start focus sessions with custom duration (1-120 minutes) or quick 25-minute timer using /focus command
- **Gamification System**: Earn XP, level up, unlock ranks (Beginner → Focused Learner → Task Master → Productivity Hero → Legend)
- **Profile**: Track level, rank, XP progress, total completed tasks, streak, and weekly completion rate
- **Statistics**: View detailed completion rates, streaks, pending/completed tasks
- **Motivation**: Get random motivational quotes in your chosen language
- **Weekly Planner**: View tasks organized by weekday
- **Export**: Download tasks as formatted text list with category icons
- **Daily Summaries**: 
  - Morning (08:00): Today's task list
  - Evening (21:00): Completion summary with motivational quote

### Recurring Reminders
- **Daily**: Task repeats every day at the specified time
- **Weekly**: Task repeats every 7 days
- **One-time**: Single reminder only

## Current State
Fully functional multilingual productivity bot with:
- `python-telegram-bot` (v21.x) for async Telegram integration
- Built-in `job_queue` for reminders and daily summaries
- JSON-based storage for tasks and user data
- Gamification with XP and leveling system
- Three-language support (English, Russian, Uzbek)

## Project Structure
- `main.py` - Main bot application with all features
- `tasks.json` - Per-user task storage with completion tracking
- `users.json` - User preferences (language, XP, streaks, total completed)
- `quotes.json` - Multilingual motivational quotes
- `pyproject.toml` - Project dependencies

## Bot Commands (in Telegram Menu)
- `/start` - Start bot / Main menu / Language selection
- `/add` - Add new task with category selection
- `/tasks` - View all tasks with categories
- `/today` - View today's incomplete tasks
- `/done` - Mark task as completed (+10 XP)
- `/delete` - Delete a specific task
- `/clear` - Delete all tasks
- `/focus` - Start Pomodoro focus timer
- `/stats` - View completion statistics
- `/profile` - View profile with level, XP, and achievements
- `/motivate` - Get motivational quote
- `/week` - View weekly planner
- `/export` - Export tasks to text with categories
- `/userstats` - **[Admin Only]** View total bot users
- `/broadcast` - **[Admin Only]** Send message to all users
- `/cancel` - Cancel current action

## Interactive Main Menu
When users send `/start`, they see a clean **2-column inline keyboard** layout:

**Row 1:**
- 📝 Add Task | 📋 View Tasks

**Row 2:**
- 📅 Today's Tasks | ✅ Mark Done

**Row 3:**
- 📆 Weekly Plan | 📊 Statistics

**Row 4:**
- 👤 Profile | 💪 Motivation

**Row 5:**
- 🍅 Focus Timer | 📤 Export

**Row 6:**
- ❌ Delete Task | 🗑 Clear Done

**Row 7:**
- 🧹 Clear All

All buttons are immediately clickable and trigger their respective functions without typing commands manually.

## How It Works

### First Time Users
1. User sends `/start`
2. Bot asks to choose language (English/Russian/Uzbek)
3. Language preference saved in `users.json`
4. Main menu shown in selected language

### Adding Tasks
1. User selects "Add Task" or sends `/add`
2. Bot asks for task description
3. Bot shows category selection buttons (Health/Work/Study/Personal)
4. Bot asks for time (HH:MM format)
5. Bot asks if task should repeat (daily/weekly/no)
6. Task saved with category and reminder scheduled
7. If time has passed, reminder set for next day
8. For recurring tasks, reminders automatically reschedule

### Reminders
- When reminder fires, user receives notification with task details
- "Remind me in 10 minutes" button allows snoozing
- Daily tasks automatically reschedule for next day
- Weekly tasks reschedule for +7 days

### Gamification
- Complete tasks: +10 XP each
- Level up every 100 XP
- Ranks: Beginner (0-99) → Focused Learner (100-199) → Task Master (200-299) → Productivity Hero (300-399) → Legend (400+)
- Level-up notification shown when completing tasks

### Daily Summaries
- **08:00**: Morning greeting with today's incomplete tasks
- **21:00**: Evening summary showing completion count + motivational quote

### Pomodoro Focus Timer
- Quick start with /focus command
- Custom duration: 1-120 minutes
- Timer notification when complete
- Encourages 5-minute break after session

## Data Storage

### tasks.json
```json
{
  "123456789": [
    {
      "desc": "Study English",
      "category": "study",
      "time": "14:30",
      "repeat": "daily",
      "done": false
    },
    {
      "desc": "Team meeting",
      "category": "work",
      "time": "10:00",
      "repeat": "no",
      "done": true
    }
  ]
}
```

### users.json
```json
{
  "123456789": {
    "language": "en",
    "xp": 150,
    "total_completed": 15,
    "streak": 5,
    "last_activity": "2025-10-21"
  }
}
```

### quotes.json
Contains 20 motivational quotes in each of the three supported languages.

## Multilingual Support
All messages, buttons, commands, and system notifications are fully translated into:
- **English** (en)
- **Russian** (ru)
- **Uzbek** (uz)

Users select language on first `/start` and can continue using bot entirely in their chosen language.

## Setup Notes
- Bot token stored in environment variable `BOT_TOKEN` (required - set in Replit Secrets)
- **Admin Telegram ID** stored in environment variable `ADMIN_TELEGRAM_ID` (optional - for /userstats command)
- All data persists in JSON files across restarts
- Job queue handles reminders and daily summaries
- Command menu automatically configured on startup
- Daily summaries run at 08:00 and 21:00 local time
- User tracking: Every user who sends /start gets their Telegram ID saved to `users.txt` (no duplicates)

## Deployment Configuration
- **Deployment Type**: Reserved VM (always-on virtual machine)
- **App Type**: **WEB SERVER** (NOT background worker!)
- **Run Command**: `cd bot && python bot.py & cd ../webapp && python app.py & wait`
- **Port**: 5000 (for Mini App)
- **Why Web Server**: The Mini App needs port 5000 exposed. Background worker deployments don't expose ports, breaking the Mini App!
- **Why Reserved VM**: The bot uses polling mode and runs background activities (job_queue for reminders and daily summaries), which require 24/7 operation.
- **Secrets Required**: BOT_TOKEN (mandatory), ADMIN_TELEGRAM_ID (optional)
- **⚠️ IMPORTANT**: Always choose "Web server" when deploying, NOT "Background worker"!

## Libraries Used
- `python-telegram-bot==21.x` - Telegram Bot API with async support
- `flask` - Web framework for Mini App backend
- `flask-cors` - CORS support for API
- Built-in Python: `json`, `os`, `datetime`, `random`, `hmac`, `hashlib`

## Mini App Features

### Overview
The TaskPal Mini App is a full-featured web application accessible through the Telegram bot. It provides a modern, dark-themed interface with bottom navigation for mobile and sidebar navigation for desktop.

### Bottom Navigation (Mobile/Telegram)
- 🏠 **Home** - Dashboard with user stats and welcome message
- ✅ **Tasks** - Complete task management with categories
- 💰 **Money** - Expense tracking by category
- ⏱️ **Focus** - Pomodoro timer with presets
- ⚙️ **Settings** - Language preferences and user settings

### Sidebar Navigation (Desktop)
All bottom navigation items plus:
- 📝 **Notes** - Create and manage text notes
- 🔔 **Alerts** - Upcoming reminders and task notifications
- 📈 **Habits** - Track daily habits with streaks
- 💬 **Motivation** - Motivational quotes

### Language Switching in Mini App
Users can change the interface language in the Settings section:
- **English** - Full UI translation
- **Russian** - Complete Russian interface
- **Uzbek** - Complete Uzbek interface

**How it works:**
1. Navigate to Settings (⚙️)
2. Select preferred language from dropdown
3. Entire interface updates instantly
4. Language preference saved to `users.json` (shared with bot)
5. All navigation, buttons, labels, and messages translated

**Translation Coverage:**
- Navigation items (Home, Tasks, Money, Alerts, Focus)
- Section headers and titles
- Button labels (Add, Save, Delete, Cancel)
- Form fields and placeholders
- Category names (Health, Work, Study, Personal)
- Expense categories (Food, Transport, Bills, etc.)
- Timer controls (Start, Pause, Reset)
- Success/error messages

### Security
- **Production Mode**: HMAC signature verification for all API requests
- **Telegram WebApp Authentication**: Validates requests using bot token
- **Demo Mode**: Available for testing outside Telegram (set `DEMO_MODE=true`)
- **User Tracking**: Automatic user registration and counting

### Data Storage
All user data synchronized between bot and Mini App:
- Tasks with categories and reminders
- Notes and personal content
- Expense tracking
- Habits with streak counting
- User preferences (language, XP, level)
- Shared storage in `users.json`, `tasks.json`, `notes.json`, etc.

## Recent Changes
- **2025-10-25**: Settings Section Moved to Bottom Navigation
  - **Settings Visibility**: Moved Settings from sidebar-only to bottom navigation for mobile access
  - **New Bottom Nav**: Home, Tasks, Money, Focus, Settings (replaced Alerts)
  - **Sidebar Nav**: All bottom nav items + Notes, Alerts, Habits, Motivation
  - Language selector now easily accessible on all devices (mobile, tablet, desktop)
  
- **2025-10-25**: Mini App Language Support
  - **Language Switching**: Added full multilingual support to Mini App
  - **Real-time Translation**: Entire UI updates instantly when language changes
  - **Comprehensive Translations**: All navigation, buttons, forms, and messages in 3 languages
  - **Persistent Preferences**: Language choice saved to `users.json` and shared with bot
  - **API Endpoint**: New `/api/user/language` endpoint to save language preferences
  - **Translation System**: Created `translations.js` with complete English, Russian, and Uzbek translations
  - Updated bottom navigation labels to reflect current language
  - Language selector in Settings section
  
- **2025-10-22**: Major feature additions and enhancements
  - **Task Categories**: Added 4 categories (🏋️ Health, 💼 Work, 🎓 Study, 🧘 Personal) with icon display
  - **Pomodoro Timer**: Implemented /focus command with custom duration (1-120 min)
  - **Clear Completed**: Added option to clear only completed tasks (separate from clear all)
  - Updated main menu to 7 rows with new features
  - Category icons shown in task views and export
  - Earlier: Added /broadcast command for admin, removed AI Assistant feature

- **2025-10-21**: Complete redesign to TaskMate AI
  - Added multilingual support (English, Russian, Uzbek)
  - Implemented language selection on /start
  - Created users.json for user profiles and preferences
  - Added recurring reminder support (daily, weekly)
  - Implemented "Remind in 10 min" snooze button
  - Added daily summaries (morning 08:00, evening 21:00)
  - Created quotes.json with 20 quotes per language
  - Implemented gamification system (XP, levels, ranks)
  - Added /profile command with detailed user stats
  - Added /motivate command with multilingual quotes
  - Implemented /week weekly planner
  - Added /export for task list export
  - Updated main menu with interactive buttons
  - Added command menu bar with 14 commands
  - Changed startup message to "✅ TaskMate AI is running..."
  - Maintained backward compatibility with existing tasks.json
