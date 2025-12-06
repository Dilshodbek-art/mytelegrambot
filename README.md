# TaskPal - Telegram Mini App

A beautiful, feature-rich Telegram Mini App for productivity and task management.

## 🌟 Features

### 📝 Core Features
- **Tasks Management** - Create, track, and complete tasks with categories (Health, Work, Study, Personal)
- **📒 Notes** - Quick note-taking and organization
- **⏰ Reminders** - Smart reminders with recurring options (daily/weekly)
- **💰 Expense Tracker** - Track your spending by category
- **📈 Habit Tracking** - Build and maintain good habits with streak tracking
- **⏳ Pomodoro Timer** - Study timer with custom durations
- **🌅 Dashboard** - Overview of tasks, XP, streak, and stats
- **💬 Motivation Quotes** - Daily motivational quotes in 3 languages

### 🎨 Design
- Dark theme with soft green (#10b981) accents
- Smooth animations and transitions
- Fully responsive mobile design
- Professional typography (Inter font)
- Modern, minimal interface

### 🌍 Multilingual Support
- English 🇬🇧
- Russian 🇷🇺
- Uzbek 🇺🇿

## 🏗️ Architecture

The project is structured as a hybrid system:

```
taskpal/
├── bot/                    # Telegram bot (python-telegram-bot)
│   └── bot.py             # Bot logic for legacy chat interface
├── webapp/                 # Flask Mini App backend
│   ├── app.py             # Flask REST API server
│   ├── routes/            # API routes (future expansion)
│   ├── services/          # Business logic
│   ├── templates/         # HTML templates
│   │   └── index.html     # Main Mini App page
│   └── static/            # Static assets
│       ├── css/
│       │   └── style.css  # Dark theme styles
│       └── js/
│           └── app.js     # Frontend logic
├── shared/                 # Shared resources
│   ├── data/              # JSON data storage
│   │   ├── tasks.json
│   │   ├── users.json
│   │   ├── quotes.json
│   │   ├── notes.json
│   │   ├── expenses.json
│   │   └── habits.json
│   └── services/
│       └── data_service.py # Shared data access layer
└── frontend/               # Future: Separate frontend build
```

## 🚀 API Endpoints

### Tasks
- `GET /api/tasks` - Get all tasks
- `POST /api/tasks` - Create new task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task

### Notes
- `GET /api/notes` - Get all notes
- `POST /api/notes` - Create new note
- `PUT /api/notes/<id>` - Update note
- `DELETE /api/notes/<id>` - Delete note

### Expenses
- `GET /api/expenses` - Get all expenses
- `POST /api/expenses` - Add new expense
- `DELETE /api/expenses/<id>` - Delete expense

### Habits
- `GET /api/habits` - Get all habits
- `POST /api/habits` - Create new habit
- `PUT /api/habits/<id>` - Update habit (complete today)
- `DELETE /api/habits/<id>` - Delete habit

### User & Quotes
- `GET /api/user` - Get user data (XP, streak, etc.)
- `GET /api/quotes?lang=en` - Get quotes in specified language

## 🔧 Setup & Deployment

### Environment Variables:

**Required:**
- `BOT_TOKEN` - Telegram bot token (from @BotFather)

**Optional:**
- `ADMIN_TELEGRAM_ID` - Admin user ID for /userstats and /broadcast commands
- `DEMO_MODE` - Set to `true` for development/testing, `false` or omit for production (default: false)

### Running Locally:

1. **Bot Service** (Console):
```bash
cd bot && python bot.py
```

2. **Mini App Service** (Port 5000):
```bash
cd webapp && python app.py
```

### Deployment on Replit:
- Both services run simultaneously as separate workflows
- Bot: Background worker (polling mode)
- Mini App: Web server on port 5000

## 🎮 Usage

### Via Mini App:
1. Access the Mini App through the bot's WebApp button
2. Navigate using the sidebar menu
3. All data syncs automatically
4. Works seamlessly on mobile Telegram

### Via Bot Commands:
- `/start` - Main menu
- `/add` - Add new task
- `/tasks` - View all tasks
- `/today` - Today's tasks
- `/done` - Mark task complete
- `/focus` - Start Pomodoro timer
- `/profile` - View stats and XP
- `/motivate` - Get motivation

## 📱 Mini App Sections

1. **📊 Dashboard** - Quick overview with stats and daily quote
2. **📝 Tasks** - Full task management with categories
3. **📒 Notes** - Note-taking and organization
4. **⏰ Reminders** - View upcoming reminders
5. **💰 Expenses** - Track and categorize spending
6. **📈 Habits** - Build habits with streak tracking
7. **⏳ Study Timer** - Pomodoro timer with presets
8. **💬 Motivation** - Random motivational quotes
9. **⚙️ Settings** - Language and preferences

## 🎯 Gamification

- Earn **10 XP** per completed task
- Level up every **100 XP**
- Build daily **streaks**
- Unlock **ranks**: Beginner → Focused Learner → Task Master → Productivity Hero → Legend

## 🔐 Security

### Production-Grade Security Implementation

The Mini App includes **enterprise-level security** with Telegram WebApp HMAC signature validation:

#### Security Features:
- **HMAC Signature Verification** - All Telegram WebApp init data is cryptographically validated
- **Per-User Data Isolation** - Each Telegram user has isolated data storage
- **HTTP 401 Rejection** - Unverified requests are blocked in production mode
- **Environment-Based Access Control** - Explicit control over demo vs production modes

#### Environment Configuration:

**Production Mode** (Recommended for deployment):
```bash
BOT_TOKEN=your_bot_token_here
DEMO_MODE=false  # or omit (defaults to false)
```
- ✅ Requires valid Telegram WebApp signature
- ✅ Rejects unverified requests with HTTP 401
- ✅ Each user sees only their own data
- ✅ Full security enforcement

**Demo Mode** (Development & testing):
```bash
BOT_TOKEN=your_bot_token_here
DEMO_MODE=true
```
- ℹ️ Allows `demo_user` access for testing
- ℹ️ Signature validation still logged but not enforced
- ⚠️ Should NOT be used in production

**Development Mode** (Local testing):
```bash
# No BOT_TOKEN set
```
- ℹ️ All requests use `demo_user`
- ℹ️ No signature validation
- ⚠️ For local development only

#### Security Monitoring:
- All authentication attempts are logged
- Failed signature verifications are clearly marked in logs
- Monitor for repeated failures to detect abuse attempts

#### Additional Security:
- Environment-based secrets management (never commit BOT_TOKEN)
- CORS protection for Telegram origins only
- No sensitive data exposed in logs

## 🚀 Future Enhancements

- [ ] PostgreSQL/SQLite migration
- [ ] Real-time sync with WebSockets
- [ ] Push notifications
- [ ] Cloud backup
- [ ] Team collaboration features
- [ ] Advanced analytics
- [ ] Custom themes
- [ ] Widget support

## 📄 License

MIT License - Feel free to use and modify!

## 🙏 Credits

Built with:
- Python 3.11
- Flask & Flask-CORS
- python-telegram-bot
- Inter Font (Google Fonts)
- Font Awesome Icons
- Telegram WebApp API

---

**Made with ❤️ for productivity enthusiasts**
# mytelegram-bot
