import json
import os
import random
from datetime import datetime, timedelta, time as dt_time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters, ConversationHandler
)
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is required. Please set it in Replit Secrets.")

ADMIN_ID = os.getenv("ADMIN_TELEGRAM_ID", "")

# AI assistant removed due to technical limitations with gpt-5-mini reasoning tokens

TASKS_FILE = "tasks.json"
USERS_FILE = "users.json"
QUOTES_FILE = "quotes.json"
USERS_TRACKING_FILE = "users.txt"

# Conversation states
ADD_TASK_DESC, ADD_TASK_CATEGORY, ADD_TASK_TIME, ADD_TASK_REPEAT = range(4)
POMODORO_DURATION = 10
LANGUAGE_SELECTION = 99

# --- Multilingual Messages ---
MESSAGES = {
    "en": {
        "welcome": "👋 Welcome to TaskMate AI!\n\nI'm your smart multilingual productivity assistant. Let's get started!",
        "choose_language": "🌍 Please choose your language:",
        "language_set": "✅ Language set to English",
        "main_menu": "Choose an action:",
        "add_task": "📝 Add Task",
        "view_tasks": "📋 View Tasks",
        "weekly_plan": "📆 Weekly Plan",
        "motivation": "💪 Motivation",
        "profile": "👤 Profile",
        "delete_task": "❌ Delete Task",
        "clear_all": "🧹 Clear All",
        "task_desc_prompt": "📝 Send me the task description:",
        "task_category_prompt": "📂 Choose a category:",
        "category_health": "🏋️ Health",
        "category_work": "💼 Work",
        "category_study": "🎓 Study",
        "category_personal": "🧘 Personal",
        "task_time_prompt": "⏰ Send me the time (HH:MM, 24-hour format):",
        "task_repeat_prompt": "🔄 Should this repeat?\n\nSend 'daily', 'weekly', or 'no':",
        "invalid_time": "❌ Invalid time format! Try again (e.g., 14:30)",
        "task_added": "✅ Task added: {} at {}",
        "task_added_repeat": "✅ Task added: {} at {} (repeats {})",
        "no_tasks": "🕊 No tasks yet. Use /add to create one.",
        "your_tasks": "📋 Your tasks:\n\n{}",
        "today_tasks": "📅 Today's tasks:\n\n{}",
        "all_done_today": "🎉 All tasks completed for today!",
        "select_done": "Select a task to mark as done:",
        "marked_done": "✅ Marked as done: {} at {}",
        "earned_xp": "\n\n🎉 +{} XP! Total XP: {}",
        "level_up": "\n\n🌟 LEVEL UP! You are now {}!",
        "all_done": "🎉 All tasks are already completed!",
        "select_delete": "Select a task to delete:",
        "task_deleted": "🗑 Deleted task: {} at {}",
        "confirm_clear": "⚠️ Are you sure you want to delete ALL tasks?",
        "yes_clear": "Yes, clear all",
        "cancel": "Cancel",
        "cleared": "🗑 Cleared {} tasks.",
        "cancelled": "❌ Operation cancelled.",
        "reminder": "⏰ Reminder!\nIt's {} — time to *{}*.",
        "remind_again": "⏰ Remind me in 10 min",
        "reminded_again": "⏰ I'll remind you again in 10 minutes!",
        "good_morning": "☀️ Good morning! Here are your tasks for today:",
        "good_evening": "🌙 You completed {} of {} tasks today! Keep going 💪",
        "stats_title": "📊 *Your Statistics*\n\n",
        "stats_total": "Total tasks: {}\n",
        "stats_completed": "✅ Completed: {}\n",
        "stats_pending": "⏳ Pending: {}\n",
        "stats_rate": "📈 Completion rate: {:.1f}%\n",
        "stats_streak": "🔥 Current streak: {} days\n",
        "stats_summary": "\nYou completed {} of {} tasks ✅",
        "profile_title": "👤 *Your Profile*\n\n",
        "profile_level": "Level: {} - {}\n",
        "profile_xp": "XP: {} / {}\n",
        "profile_total": "Total completed: {}\n",
        "profile_streak": "🔥 Streak: {} days\n",
        "profile_rate": "📈 Weekly rate: {:.1f}%",
        "week_title": "📆 *Weekly Plan*\n\n",
        "export_txt": "📄 Here's your weekly task list:",
        "motivate_title": "💪 *Motivation*\n\n",
        "monday": "Monday",
        "tuesday": "Tuesday",
        "wednesday": "Wednesday",
        "thursday": "Thursday",
        "friday": "Friday",
        "saturday": "Saturday",
        "sunday": "Sunday",
        "prev_day": "⬅️ Previous",
        "next_day": "➡️ Next",
        "clear_completed": "🗑 Clear Completed",
        "confirm_clear_completed": "⚠️ Delete all completed tasks?",
        "cleared_completed": "🗑 Cleared {} completed tasks.",
        "no_completed": "✨ No completed tasks to clear!",
        "pomodoro_start": "🍅 Focus timer started for {} minutes!\n\nStay focused and do your best work 💪",
        "pomodoro_done": "⏰ Time's up! Great work! 🎉\n\nTake a 5-minute break ☕",
        "pomodoro_custom": "⏱ How many minutes? (Send a number, or send 'cancel' to stop)",
        "pomodoro_invalid": "❌ Please send a valid number (1-120 minutes)",
        "focus_timer": "🍅 Focus Timer",
        "task_done_inline": "✅ Done",
        "task_delete_inline": "🗑️",
    },
    "ru": {
        "welcome": "👋 Добро пожаловать в TaskMate AI!\n\nЯ ваш умный многоязычный помощник по продуктивности. Давайте начнем!",
        "choose_language": "🌍 Пожалуйста, выберите язык:",
        "language_set": "✅ Язык установлен на Русский",
        "main_menu": "Выберите действие:",
        "add_task": "📝 Добавить задачу",
        "view_tasks": "📋 Посмотреть задачи",
        "weekly_plan": "📆 Недельный план",
        "motivation": "💪 Мотивация",
        "profile": "👤 Профиль",
        "delete_task": "❌ Удалить задачу",
        "clear_all": "🧹 Очистить все",
        "task_desc_prompt": "📝 Отправьте описание задачи:",
        "task_category_prompt": "📂 Выберите категорию:",
        "category_health": "🏋️ Здоровье",
        "category_work": "💼 Работа",
        "category_study": "🎓 Учеба",
        "category_personal": "🧘 Личное",
        "task_time_prompt": "⏰ Отправьте время (ЧЧ:ММ, 24-часовой формат):",
        "task_repeat_prompt": "🔄 Повторять эту задачу?\n\nОтправьте 'daily', 'weekly' или 'no':",
        "invalid_time": "❌ Неверный формат времени! Попробуйте снова (например, 14:30)",
        "task_added": "✅ Задача добавлена: {} в {}",
        "task_added_repeat": "✅ Задача добавлена: {} в {} (повторяется {})",
        "no_tasks": "🕊 Пока нет задач. Используйте /add чтобы создать.",
        "your_tasks": "📋 Ваши задачи:\n\n{}",
        "today_tasks": "📅 Задачи на сегодня:\n\n{}",
        "all_done_today": "🎉 Все задачи на сегодня выполнены!",
        "select_done": "Выберите задачу для отметки:",
        "marked_done": "✅ Выполнено: {} в {}",
        "earned_xp": "\n\n🎉 +{} Опыта! Всего: {}",
        "level_up": "\n\n🌟 НОВЫЙ УРОВЕНЬ! Теперь вы {}!",
        "all_done": "🎉 Все задачи уже выполнены!",
        "select_delete": "Выберите задачу для удаления:",
        "task_deleted": "🗑 Удалена задача: {} в {}",
        "confirm_clear": "⚠️ Вы уверены, что хотите удалить ВСЕ задачи?",
        "yes_clear": "Да, удалить все",
        "cancel": "Отмена",
        "cleared": "🗑 Удалено {} задач.",
        "cancelled": "❌ Операция отменена.",
        "reminder": "⏰ Напоминание!\nСейчас {} — время для *{}*.",
        "remind_again": "⏰ Напомнить через 10 мин",
        "reminded_again": "⏰ Я напомню вам снова через 10 минут!",
        "good_morning": "☀️ Доброе утро! Вот ваши задачи на сегодня:",
        "good_evening": "🌙 Вы выполнили {} из {} задач сегодня! Так держать 💪",
        "stats_title": "📊 *Ваша статистика*\n\n",
        "stats_total": "Всего задач: {}\n",
        "stats_completed": "✅ Выполнено: {}\n",
        "stats_pending": "⏳ В ожидании: {}\n",
        "stats_rate": "📈 Процент выполнения: {:.1f}%\n",
        "stats_streak": "🔥 Текущая серия: {} дней\n",
        "stats_summary": "\nВы выполнили {} из {} задач ✅",
        "profile_title": "👤 *Ваш профиль*\n\n",
        "profile_level": "Уровень: {} - {}\n",
        "profile_xp": "Опыт: {} / {}\n",
        "profile_total": "Всего выполнено: {}\n",
        "profile_streak": "🔥 Серия: {} дней\n",
        "profile_rate": "📈 Недельный процент: {:.1f}%",
        "week_title": "📆 *Недельный план*\n\n",
        "export_txt": "📄 Вот ваш список задач на неделю:",
        "motivate_title": "💪 *Мотивация*\n\n",
        "monday": "Понедельник",
        "tuesday": "Вторник",
        "wednesday": "Среда",
        "thursday": "Четверг",
        "friday": "Пятница",
        "saturday": "Суббота",
        "sunday": "Воскресенье",
        "prev_day": "⬅️ Назад",
        "next_day": "➡️ Вперед",
        "clear_completed": "🗑 Очистить выполненные",
        "confirm_clear_completed": "⚠️ Удалить все выполненные задачи?",
        "cleared_completed": "🗑 Удалено {} выполненных задач.",
        "no_completed": "✨ Нет выполненных задач для удаления!",
        "pomodoro_start": "🍅 Таймер фокуса запущен на {} минут!\n\nСконцентрируйтесь и работайте продуктивно 💪",
        "pomodoro_done": "⏰ Время вышло! Отличная работа! 🎉\n\nСделайте 5-минутный перерыв ☕",
        "pomodoro_custom": "⏱ Сколько минут? (Отправьте число, или 'cancel' для отмены)",
        "pomodoro_invalid": "❌ Пожалуйста, отправьте корректное число (1-120 минут)",
        "focus_timer": "🍅 Таймер фокуса",
        "task_done_inline": "✅ Готово",
        "task_delete_inline": "🗑️",
    },
    "uz": {
        "welcome": "👋 TaskMate AI ga xush kelibsiz!\n\nMen sizning aqlli ko'p tilli samaradorlik yordamchingizman. Boshlaylik!",
        "choose_language": "🌍 Iltimos, tilni tanlang:",
        "language_set": "✅ Til O'zbek tiliga o'rnatildi",
        "main_menu": "Harakatni tanlang:",
        "add_task": "📝 Vazifa qo'shish",
        "view_tasks": "📋 Vazifalarni ko'rish",
        "weekly_plan": "📆 Haftalik reja",
        "motivation": "💪 Motivatsiya",
        "profile": "👤 Profil",
        "delete_task": "❌ Vazifani o'chirish",
        "clear_all": "🧹 Hammasini tozalash",
        "task_desc_prompt": "📝 Vazifa tavsifini yuboring:",
        "task_category_prompt": "📂 Kategoriyani tanlang:",
        "category_health": "🏋️ Salomatlik",
        "category_work": "💼 Ish",
        "category_study": "🎓 O'qish",
        "category_personal": "🧘 Shaxsiy",
        "task_time_prompt": "⏰ Vaqtni yuboring (SS:DD, 24 soatlik format):",
        "task_repeat_prompt": "🔄 Bu takrorlansinmi?\n\n'daily', 'weekly' yoki 'no' yuboring:",
        "invalid_time": "❌ Noto'g'ri vaqt formati! Qayta urinib ko'ring (masalan, 14:30)",
        "task_added": "✅ Vazifa qo'shildi: {} soat {}da",
        "task_added_repeat": "✅ Vazifa qo'shildi: {} soat {}da (takrorlanadi: {})",
        "no_tasks": "🕊 Hali vazifalar yo'q. Yaratish uchun /add dan foydalaning.",
        "your_tasks": "📋 Sizning vazifalaringiz:\n\n{}",
        "today_tasks": "📅 Bugungi vazifalar:\n\n{}",
        "all_done_today": "🎉 Bugungi barcha vazifalar bajarildi!",
        "select_done": "Bajarilgan deb belgilash uchun vazifani tanlang:",
        "marked_done": "✅ Bajarildi: {} soat {}da",
        "earned_xp": "\n\n🎉 +{} Tajriba! Jami: {}",
        "level_up": "\n\n🌟 YANGI DARAJA! Endi siz {}!",
        "all_done": "🎉 Barcha vazifalar allaqachon bajarilgan!",
        "select_delete": "O'chirish uchun vazifani tanlang:",
        "task_deleted": "🗑 Vazifa o'chirildi: {} soat {}da",
        "confirm_clear": "⚠️ BARCHA vazifalarni o'chirishga ishonchingiz komilmi?",
        "yes_clear": "Ha, hammasini tozalash",
        "cancel": "Bekor qilish",
        "cleared": "🗑 {} vazifa tozalandi.",
        "cancelled": "❌ Amal bekor qilindi.",
        "reminder": "⏰ Eslatma!\nSoat {} — *{}* uchun vaqt.",
        "remind_again": "⏰ 10 daqiqada eslatish",
        "reminded_again": "⏰ Men sizga 10 daqiqadan keyin yana eslataman!",
        "good_morning": "☀️ Xayrli tong! Bugungi vazifalaringiz:",
        "good_evening": "🌙 Siz bugun {} tadan {} vazifani bajardingiz! Davom eting 💪",
        "stats_title": "📊 *Sizning statistikangiz*\n\n",
        "stats_total": "Jami vazifalar: {}\n",
        "stats_completed": "✅ Bajarildi: {}\n",
        "stats_pending": "⏳ Kutilmoqda: {}\n",
        "stats_rate": "📈 Bajarilish foizi: {:.1f}%\n",
        "stats_streak": "🔥 Joriy seriya: {} kun\n",
        "stats_summary": "\nSiz {} tadan {} vazifani bajardingiz ✅",
        "profile_title": "👤 *Sizning profilingiz*\n\n",
        "profile_level": "Daraja: {} - {}\n",
        "profile_xp": "Tajriba: {} / {}\n",
        "profile_total": "Jami bajarildi: {}\n",
        "profile_streak": "🔥 Seriya: {} kun\n",
        "profile_rate": "📈 Haftalik foiz: {:.1f}%",
        "week_title": "📆 *Haftalik reja*\n\n",
        "export_txt": "📄 Mana sizning haftalik vazifalar ro'yxati:",
        "motivate_title": "💪 *Motivatsiya*\n\n",
        "monday": "Dushanba",
        "tuesday": "Seshanba",
        "wednesday": "Chorshanba",
        "thursday": "Payshanba",
        "friday": "Juma",
        "saturday": "Shanba",
        "sunday": "Yakshanba",
        "prev_day": "⬅️ Oldingi",
        "next_day": "➡️ Keyingi",
        "clear_completed": "🗑 Bajarilganlarni tozalash",
        "confirm_clear_completed": "⚠️ Barcha bajarilgan vazifalarni o'chirish?",
        "cleared_completed": "🗑 {} bajarilgan vazifa tozalandi.",
        "no_completed": "✨ Tozalash uchun bajarilgan vazifa yo'q!",
        "pomodoro_start": "🍅 Fokus taymeri {} daqiqaga ishga tushdi!\n\nDiqqatingizni jamlang va yaxshi ishlang 💪",
        "pomodoro_done": "⏰ Vaqt tugadi! Ajoyib ish! 🎉\n\n5 daqiqa tanaffus qiling ☕",
        "pomodoro_custom": "⏱ Necha daqiqa? (Raqam yuboring, yoki bekor qilish uchun 'cancel')",
        "pomodoro_invalid": "❌ Iltimos, to'g'ri raqam yuboring (1-120 daqiqa)",
        "focus_timer": "🍅 Fokus Taymeri",
        "task_done_inline": "✅ Tayyor",
        "task_delete_inline": "🗑️",
    }
}

# Level ranks
RANKS = {
    "en": ["Beginner", "Focused Learner", "Task Master", "Productivity Hero", "Legend"],
    "ru": ["Новичок", "Ученик", "Мастер задач", "Герой продуктивности", "Легенда"],
    "uz": ["Boshlang'ich", "O'rganuvchi", "Vazifalar ustasi", "Samaradorlik qahramoni", "Afsonaviy"]
}

def get_rank(xp, lang="en"):
    level = xp // 100
    ranks = RANKS.get(lang, RANKS["en"])
    return ranks[min(level, len(ranks) - 1)]

def get_level(xp):
    return xp // 100

def xp_for_next_level(xp):
    current_level = xp // 100
    return (current_level + 1) * 100

# --- Data Management ---
def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_tasks(tasks):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def load_quotes():
    if os.path.exists(QUOTES_FILE):
        with open(QUOTES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"en": [], "ru": [], "uz": []}

def get_user_lang(user_id):
    users = load_users()
    return users.get(str(user_id), {}).get("language", "en")

def get_msg(user_id, key):
    lang = get_user_lang(user_id)
    return MESSAGES.get(lang, MESSAGES["en"]).get(key, key)

# --- User Tracking ---
def save_user_id(user_id):
    """Save user ID to users.txt if not already present (no duplicates)"""
    user_id_str = str(user_id)
    existing_users = set()
    
    if os.path.exists(USERS_TRACKING_FILE):
        with open(USERS_TRACKING_FILE, "r") as f:
            existing_users = set(line.strip() for line in f if line.strip())
    
    if user_id_str not in existing_users:
        with open(USERS_TRACKING_FILE, "a") as f:
            f.write(f"{user_id_str}\n")

def get_user_count():
    """Get total number of unique users"""
    if not os.path.exists(USERS_TRACKING_FILE):
        return 0
    
    with open(USERS_TRACKING_FILE, "r") as f:
        unique_users = set(line.strip() for line in f if line.strip())
    return len(unique_users)

def get_user_registration_number(user_id):
    """Get the user's registration number (position in the users list)"""
    user_id_str = str(user_id)
    
    if not os.path.exists(USERS_TRACKING_FILE):
        return 1
    
    with open(USERS_TRACKING_FILE, "r") as f:
        users_list = [line.strip() for line in f if line.strip()]
    
    try:
        # Find the position (1-indexed)
        return users_list.index(user_id_str) + 1
    except ValueError:
        # User not in list yet, return next position
        return len(users_list) + 1

# --- Language Selection ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    users = load_users()
    
    # Track unique user
    save_user_id(user_id)
    
    if user_id in users and "language" in users[user_id]:
        # User already set language, show main menu
        await show_main_menu(update, context)
    else:
        # New user, ask for language
        keyboard = [
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
            [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
            [InlineKeyboardButton("🇺🇿 O'zbek", callback_data="lang_uz")]
        ]
        await update.message.reply_text(
            "👋 Welcome to TaskMate AI!\n\n🌍 Please choose your language:\nПожалуйста, выберите язык:\nIltimos, tilni tanlang:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = str(query.from_user.id)
    lang = query.data.split("_")[1]
    
    users = load_users()
    if user_id not in users:
        users[user_id] = {}
    
    users[user_id]["language"] = lang
    users[user_id]["xp"] = users[user_id].get("xp", 0)
    users[user_id]["total_completed"] = users[user_id].get("total_completed", 0)
    users[user_id]["streak"] = users[user_id].get("streak", 0)
    users[user_id]["last_activity"] = datetime.now().strftime("%Y-%m-%d")
    save_users(users)
    
    await query.message.reply_text(get_msg(user_id, "language_set"))
    await show_main_menu_message(query.message.chat_id, context, user_id)

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show only the Mini App launch button"""
    user_id = str(update.message.from_user.id)
    users = load_users()
    lang = users.get(user_id, {}).get("language", "en")
    
    # Get total user count
    total_users = get_user_count()
    
    # Get the Mini App URL from environment or use default
    mini_app_url = os.getenv("REPLIT_DEV_DOMAIN", "")
    if mini_app_url and not mini_app_url.startswith("http"):
        mini_app_url = f"https://{mini_app_url}"
    
    # Create WebApp button
    keyboard = [
        [InlineKeyboardButton("🚀 Launch TaskPal", web_app={"url": mini_app_url})]
    ]
    
    messages = {
        "en": f"👋 Welcome to TaskPal!\n\n🎉 We are {total_users} users now!\n\nTap the button below to open your productivity dashboard:",
        "ru": f"👋 Добро пожаловать в TaskPal!\n\n🎉 Нас уже {total_users} пользователей!\n\nНажмите кнопку ниже, чтобы открыть панель управления:",
        "uz": f"👋 TaskPal'ga xush kelibsiz!\n\n🎉 Biz {total_users} foydalanuvchimiz!\n\nQuyidagi tugmani bosing:"
    }
    
    await update.message.reply_text(
        messages.get(lang, messages["en"]),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_main_menu_message(chat_id, context, user_id):
    """Show only the Mini App launch button via bot.send_message"""
    users = load_users()
    lang = users.get(str(user_id), {}).get("language", "en")
    
    # Get total user count
    total_users = get_user_count()
    
    # Get the Mini App URL from environment or use default
    mini_app_url = os.getenv("REPLIT_DEV_DOMAIN", "")
    if mini_app_url and not mini_app_url.startswith("http"):
        mini_app_url = f"https://{mini_app_url}"
    
    # Create WebApp button
    keyboard = [
        [InlineKeyboardButton("🚀 Launch TaskPal", web_app={"url": mini_app_url})]
    ]
    
    messages = {
        "en": f"👋 Welcome to TaskPal!\n\n🎉 We are {total_users} users now!\n\nTap the button below to open your productivity dashboard:",
        "ru": f"👋 Добро пожаловать в TaskPal!\n\n🎉 Нас уже {total_users} пользователей!\n\nНажмите кнопку ниже, чтобы открыть панель управления:",
        "uz": f"👋 TaskPal'ga xush kelibsiz!\n\n🎉 Biz {total_users} foydalanuvchimiz!\n\nQuyidagi tugmani bosing:"
    }
    
    await context.bot.send_message(
        chat_id,
        messages.get(lang, messages["en"]),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# --- Add Task Flow ---
async def add_task_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    await update.message.reply_text(get_msg(user_id, "task_desc_prompt"))
    return ADD_TASK_DESC

async def add_task_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    context.user_data["new_task"] = {"desc": update.message.text, "done": False}
    
    # Show category buttons
    keyboard = [
        [
            InlineKeyboardButton(get_msg(user_id, "category_health"), callback_data="cat_health"),
            InlineKeyboardButton(get_msg(user_id, "category_work"), callback_data="cat_work")
        ],
        [
            InlineKeyboardButton(get_msg(user_id, "category_study"), callback_data="cat_study"),
            InlineKeyboardButton(get_msg(user_id, "category_personal"), callback_data="cat_personal")
        ]
    ]
    await update.message.reply_text(
        get_msg(user_id, "task_category_prompt"),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return ADD_TASK_CATEGORY

async def add_task_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    
    # Extract category from callback data
    category = query.data.replace("cat_", "")
    context.user_data["new_task"]["category"] = category
    
    await query.message.reply_text(get_msg(user_id, "task_time_prompt"))
    return ADD_TASK_TIME

async def add_task_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    time_str = update.message.text.strip()
    try:
        datetime.strptime(time_str, "%H:%M")
    except ValueError:
        await update.message.reply_text(get_msg(user_id, "invalid_time"))
        return ADD_TASK_TIME

    context.user_data["new_task"]["time"] = time_str
    await update.message.reply_text(get_msg(user_id, "task_repeat_prompt"))
    return ADD_TASK_REPEAT

async def add_task_repeat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    repeat = update.message.text.strip().lower()
    
    if repeat not in ["daily", "weekly", "no"]:
        repeat = "no"
    
    task_data = context.user_data["new_task"]
    task_data["repeat"] = repeat
    
    tasks = load_tasks()
    user_tasks = tasks.get(user_id, [])
    user_tasks.append(task_data)
    tasks[user_id] = user_tasks
    save_tasks(tasks)

    if repeat == "no":
        msg = get_msg(user_id, "task_added").format(task_data['desc'], task_data['time'])
    else:
        msg = get_msg(user_id, "task_added_repeat").format(task_data['desc'], task_data['time'], repeat)
    
    await update.message.reply_text(msg)
    
    # Schedule reminder
    chat_id = update.message.chat_id
    schedule_reminder(context, chat_id, user_id, task_data['desc'], task_data['time'], repeat)

    return ConversationHandler.END

def schedule_reminder(context, chat_id, user_id, desc, time_str, repeat="no"):
    now = datetime.now()
    hour, minute = map(int, time_str.split(":"))
    task_datetime = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    
    if task_datetime < now:
        task_datetime += timedelta(days=1)
    
    context.job_queue.run_once(
        send_reminder,
        when=(task_datetime - now),
        chat_id=chat_id,
        data={"desc": desc, "time": time_str, "user_id": user_id, "repeat": repeat},
        name=f"reminder_{user_id}_{time_str}_{desc[:10]}"
    )

async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    desc = job.data["desc"]
    time_str = job.data["time"]
    user_id = job.data["user_id"]
    repeat = job.data.get("repeat", "no")
    
    try:
        import uuid
        reminder_id = str(uuid.uuid4())[:8]
        
        if 'reminders' not in context.bot_data:
            context.bot_data['reminders'] = {}
        context.bot_data['reminders'][reminder_id] = {"desc": desc, "time": time_str, "user_id": user_id}
        
        keyboard = [[InlineKeyboardButton(get_msg(user_id, "remind_again"), callback_data=f"remind10_{reminder_id}")]]
        
        await context.bot.send_message(
            chat_id=job.chat_id,
            text=get_msg(user_id, "reminder").format(time_str, desc),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        
        # Reschedule if repeating
        if repeat == "daily":
            schedule_reminder(context, job.chat_id, user_id, desc, time_str, repeat)
        elif repeat == "weekly":
            context.job_queue.run_once(
                send_reminder,
                when=timedelta(days=7),
                chat_id=job.chat_id,
                data=job.data,
                name=job.name
            )
    except Exception as e:
        print(f"Failed to send reminder: {e}")

async def remind_in_10(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    
    try:
        reminder_id = query.data.split("_")[1]
        
        if 'reminders' in context.bot_data and reminder_id in context.bot_data['reminders']:
            reminder_data = context.bot_data['reminders'][reminder_id]
            desc = reminder_data.get("desc", "task")
            time_str = reminder_data.get("time", "now")
            
            context.job_queue.run_once(
                send_reminder,
                when=timedelta(minutes=10),
                chat_id=query.message.chat_id,
                data={"desc": desc, "time": time_str, "user_id": user_id, "repeat": "no"}
            )
            
            await query.message.reply_text(get_msg(user_id, "reminded_again"))
            
            del context.bot_data['reminders'][reminder_id]
        else:
            await query.message.reply_text(get_msg(user_id, "reminded_again"))
    except Exception as e:
        print(f"Error in remind_in_10: {e}")
        await query.message.reply_text(get_msg(user_id, "reminded_again"))

# --- View Tasks ---
async def view_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    if not tasks:
        await update.message.reply_text(get_msg(user_id, "no_tasks"))
        return
    
    sorted_tasks = sorted(tasks, key=lambda t: t.get('time', '00:00'))
    category_icons = {"health": "🏋️", "work": "💼", "study": "🎓", "personal": "🧘"}
    message = "\n".join([
        f"{'✅' if t.get('done') else '🕒'} {category_icons.get(t.get('category', ''), '')} {t.get('time', 'N/A')} — {t['desc']}{' 🔄' if t.get('repeat') != 'no' else ''}" 
        for t in sorted_tasks
    ])
    await update.message.reply_text(get_msg(user_id, "your_tasks").format(message))

# --- Today's Tasks ---
async def today_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    if not tasks:
        await update.message.reply_text(get_msg(user_id, "no_tasks"))
        return
    
    incomplete_tasks = [t for t in tasks if not t.get('done')]
    if not incomplete_tasks:
        await update.message.reply_text(get_msg(user_id, "all_done_today"))
        return
    
    sorted_tasks = sorted(incomplete_tasks, key=lambda t: t.get('time', '00:00'))
    message = "\n".join([f"🕒 {t.get('time', 'N/A')} — {t['desc']}" for t in sorted_tasks])
    await update.message.reply_text(get_msg(user_id, "today_tasks").format(message))

# --- Mark Done ---
async def mark_done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    incomplete_tasks = [(i, t) for i, t in enumerate(tasks) if not t.get('done')]
    
    if not incomplete_tasks:
        await update.message.reply_text(get_msg(user_id, "all_done"))
        return
    
    keyboard = [[InlineKeyboardButton(
        f"{t.get('time', 'N/A')} — {t['desc']}", 
        callback_data=f"done_{i}"
    )] for i, t in incomplete_tasks]
    
    await update.message.reply_text(
        get_msg(user_id, "select_done"),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_done_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    tasks = load_tasks()
    users = load_users()
    index = int(query.data.split("_")[1])
    
    if user_id in tasks and index < len(tasks[user_id]):
        tasks[user_id][index]['done'] = True
        save_tasks(tasks)
        task = tasks[user_id][index]
        
        # Award XP
        old_xp = users.get(user_id, {}).get("xp", 0)
        new_xp = old_xp + 10
        old_level = get_level(old_xp)
        new_level = get_level(new_xp)
        
        if user_id not in users:
            users[user_id] = {}
        users[user_id]["xp"] = new_xp
        users[user_id]["total_completed"] = users[user_id].get("total_completed", 0) + 1
        save_users(users)
        
        msg = get_msg(user_id, "marked_done").format(task['desc'], task.get('time', 'N/A'))
        msg += get_msg(user_id, "earned_xp").format(10, new_xp)
        
        if new_level > old_level:
            rank = get_rank(new_xp, get_user_lang(user_id))
            msg += get_msg(user_id, "level_up").format(rank)
        
        await query.message.reply_text(msg)
    else:
        await query.message.reply_text("❌ Could not mark task as done.")

# --- Delete Task ---
async def delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    if not tasks:
        await update.message.reply_text(get_msg(user_id, "no_tasks"))
        return

    keyboard = [[InlineKeyboardButton(
        f"{t.get('time', 'N/A')} — {t['desc']}", 
        callback_data=f"del_{i}"
    )] for i, t in enumerate(tasks)]
    await update.message.reply_text(get_msg(user_id, "select_delete"), reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    tasks = load_tasks()
    index = int(query.data.split("_")[1])
    if user_id in tasks and index < len(tasks[user_id]):
        removed = tasks[user_id].pop(index)
        save_tasks(tasks)
        await query.message.reply_text(get_msg(user_id, "task_deleted").format(removed['desc'], removed.get('time', 'N/A')))
    else:
        await query.message.reply_text("❌ Could not delete task.")

# --- Clear All ---
async def clear_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    keyboard = [
        [InlineKeyboardButton(get_msg(user_id, "yes_clear"), callback_data="clear_confirm")],
        [InlineKeyboardButton(get_msg(user_id, "cancel"), callback_data="clear_cancel")]
    ]
    await update.message.reply_text(
        get_msg(user_id, "confirm_clear"),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_clear_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    data = query.data
    
    if data == "clear_confirm":
        tasks = load_tasks()
        if user_id in tasks:
            count = len(tasks[user_id])
            tasks[user_id] = []
            save_tasks(tasks)
            await query.message.reply_text(get_msg(user_id, "cleared").format(count))
        else:
            await query.message.reply_text(get_msg(user_id, "no_tasks"))
    else:
        await query.message.reply_text(get_msg(user_id, "cancelled"))

# --- Statistics ---
async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    users = load_users()
    user_data = users.get(user_id, {})
    
    total = len(tasks)
    completed = len([t for t in tasks if t.get('done')])
    incomplete = total - completed
    completion_rate = (completed / total * 100) if total > 0 else 0
    streak = user_data.get("streak", 0)
    
    message = get_msg(user_id, "stats_title")
    message += get_msg(user_id, "stats_total").format(total)
    message += get_msg(user_id, "stats_completed").format(completed)
    message += get_msg(user_id, "stats_pending").format(incomplete)
    message += get_msg(user_id, "stats_rate").format(completion_rate)
    message += get_msg(user_id, "stats_streak").format(streak)
    message += get_msg(user_id, "stats_summary").format(completed, total)
    
    await update.message.reply_text(message, parse_mode="Markdown")

# --- Admin Stats ---
async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    
    # Check if user is admin
    if not ADMIN_ID or user_id != ADMIN_ID:
        return
    
    # Get total unique users
    total_users = get_user_count()
    
    message = f"👥 *Bot User Statistics*\n\n"
    message += f"Total unique users: *{total_users}*\n"
    message += f"Users tracked in: `{USERS_TRACKING_FILE}`"
    
    await update.message.reply_text(message, parse_mode="Markdown")

# --- Admin Broadcast ---
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    
    # Check if user is admin
    if not ADMIN_ID or user_id != ADMIN_ID:
        await update.message.reply_text("❌ Admin only command")
        return
    
    # Get message to broadcast
    if not context.args:
        await update.message.reply_text("Usage: /broadcast <message>")
        return
    
    broadcast_message = " ".join(context.args)
    
    # Get all users
    user_ids = set()
    if os.path.exists(USERS_TRACKING_FILE):
        with open(USERS_TRACKING_FILE, "r") as f:
            user_ids = set(line.strip() for line in f if line.strip())
    
    # Send to all users
    success_count = 0
    fail_count = 0
    
    for uid in user_ids:
        try:
            await context.bot.send_message(chat_id=int(uid), text=broadcast_message, parse_mode="Markdown")
            success_count += 1
        except Exception as e:
            fail_count += 1
            print(f"Failed to send to {uid}: {e}")
    
    await update.message.reply_text(
        f"📢 Broadcast complete!\n✅ Sent: {success_count}\n❌ Failed: {fail_count}"
    )

# --- Profile ---
async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    users = load_users()
    user_data = users.get(user_id, {})
    
    xp = user_data.get("xp", 0)
    level = get_level(xp)
    rank = get_rank(xp, get_user_lang(user_id))
    next_level_xp = xp_for_next_level(xp)
    total_completed = user_data.get("total_completed", 0)
    streak = user_data.get("streak", 0)
    
    tasks = load_tasks().get(user_id, [])
    week_total = len(tasks)
    week_done = len([t for t in tasks if t.get('done')])
    week_rate = (week_done / week_total * 100) if week_total > 0 else 0
    
    message = get_msg(user_id, "profile_title")
    message += get_msg(user_id, "profile_level").format(level, rank)
    message += get_msg(user_id, "profile_xp").format(xp, next_level_xp)
    message += get_msg(user_id, "profile_total").format(total_completed)
    message += get_msg(user_id, "profile_streak").format(streak)
    message += get_msg(user_id, "profile_rate").format(week_rate)
    
    await update.message.reply_text(message, parse_mode="Markdown")

# --- Motivation ---
async def motivate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    lang = get_user_lang(user_id)
    quotes = load_quotes()
    lang_quotes = quotes.get(lang, [])
    
    if lang_quotes:
        quote = random.choice(lang_quotes)
    else:
        quote = "You can do it! 💪"
    
    message = get_msg(user_id, "motivate_title") + quote
    await update.message.reply_text(message, parse_mode="Markdown")

# --- Weekly Plan ---
async def show_week(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    
    if not tasks:
        await update.message.reply_text(get_msg(user_id, "no_tasks"))
        return
    
    message = get_msg(user_id, "week_title")
    
    for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]:
        day_name = get_msg(user_id, day)
        message += f"\n*{day_name}*\n"
        day_tasks = [t for t in tasks if not t.get('done')][:3]
        if day_tasks:
            for t in day_tasks:
                message += f"🕒 {t.get('time', 'N/A')} — {t['desc']}\n"
        else:
            message += "—\n"
    
    await update.message.reply_text(message, parse_mode="Markdown")

# --- Pomodoro Focus Timer ---
async def start_pomodoro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start Pomodoro timer - ask for duration"""
    if update.message:
        user_id = str(update.message.from_user.id)
        await update.message.reply_text(get_msg(user_id, "pomodoro_custom"))
    else:
        # From callback query
        query = update.callback_query
        await query.answer()
        user_id = str(query.from_user.id)
        chat_id = query.message.chat_id
        await context.bot.send_message(chat_id, get_msg(user_id, "pomodoro_custom"))
    return POMODORO_DURATION

async def set_pomodoro_duration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set custom Pomodoro duration and start timer"""
    user_id = str(update.message.from_user.id)
    duration_text = update.message.text.strip().lower()
    
    if duration_text == 'cancel':
        await update.message.reply_text(get_msg(user_id, "cancelled"))
        return ConversationHandler.END
    
    try:
        duration = int(duration_text)
        if duration < 1 or duration > 120:
            await update.message.reply_text(get_msg(user_id, "pomodoro_invalid"))
            return POMODORO_DURATION
    except ValueError:
        await update.message.reply_text(get_msg(user_id, "pomodoro_invalid"))
        return POMODORO_DURATION
    
    # Send start message
    await update.message.reply_text(get_msg(user_id, "pomodoro_start").format(duration))
    
    # Schedule completion message
    context.job_queue.run_once(
        pomodoro_done,
        duration * 60,
        chat_id=update.message.chat_id,
        name=f"pomodoro_{user_id}",
        data={"user_id": user_id}
    )
    
    return ConversationHandler.END

async def pomodoro_done(context: ContextTypes.DEFAULT_TYPE):
    """Called when Pomodoro timer completes"""
    job = context.job
    user_id = job.data["user_id"]
    await context.bot.send_message(
        chat_id=job.chat_id,
        text=get_msg(user_id, "pomodoro_done")
    )

async def focus_quick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Quick 25-minute Pomodoro start"""
    user_id = str(update.message.from_user.id)
    duration = 25
    
    await update.message.reply_text(get_msg(user_id, "pomodoro_start").format(duration))
    
    context.job_queue.run_once(
        pomodoro_done,
        duration * 60,
        chat_id=update.message.chat_id,
        name=f"pomodoro_{user_id}",
        data={"user_id": user_id}
    )

# --- Clear Completed Tasks ---
async def clear_completed_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear all completed tasks"""
    user_id = str(update.message.from_user.id)
    tasks = load_tasks()
    user_tasks = tasks.get(user_id, [])
    
    completed = [t for t in user_tasks if t.get('done')]
    
    if not completed:
        await update.message.reply_text(get_msg(user_id, "no_completed"))
        return
    
    # Show confirmation
    keyboard = [
        [
            InlineKeyboardButton(get_msg(user_id, "yes_clear"), callback_data="clear_comp_confirm"),
            InlineKeyboardButton(get_msg(user_id, "cancel"), callback_data="clear_comp_cancel")
        ]
    ]
    await update.message.reply_text(
        get_msg(user_id, "confirm_clear_completed"),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_clear_completed_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle clear completed confirmation"""
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    
    if query.data == "clear_comp_confirm":
        tasks = load_tasks()
        user_tasks = tasks.get(user_id, [])
        completed_count = len([t for t in user_tasks if t.get('done')])
        
        # Keep only incomplete tasks
        tasks[user_id] = [t for t in user_tasks if not t.get('done')]
        save_tasks(tasks)
        
        await query.message.edit_text(get_msg(user_id, "cleared_completed").format(completed_count))
    else:
        await query.message.edit_text(get_msg(user_id, "cancelled"))

# --- Export ---
async def export_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks().get(user_id, [])
    
    if not tasks:
        await update.message.reply_text(get_msg(user_id, "no_tasks"))
        return
    
    export_text = get_msg(user_id, "export_txt") + "\n\n"
    sorted_tasks = sorted(tasks, key=lambda t: t.get('time', '00:00'))
    
    for t in sorted_tasks:
        status = "✅" if t.get('done') else "⏳"
        export_text += f"{status} {t.get('time', 'N/A')} — {t['desc']}\n"
    
    await update.message.reply_text(export_text)

# --- Daily Summary Jobs ---
async def morning_summary(context: ContextTypes.DEFAULT_TYPE):
    tasks_data = load_tasks()
    users_data = load_users()
    
    for user_id, user_tasks in tasks_data.items():
        if not user_tasks:
            continue
        
        incomplete = [t for t in user_tasks if not t.get('done')]
        if incomplete:
            message = get_msg(user_id, "good_morning") + "\n\n"
            for t in incomplete[:5]:
                message += f"🕒 {t.get('time', 'N/A')} — {t['desc']}\n"
            
            try:
                await context.bot.send_message(chat_id=int(user_id), text=message)
            except Exception as e:
                print(f"Could not send morning summary to {user_id}: {e}")

async def evening_summary(context: ContextTypes.DEFAULT_TYPE):
    tasks_data = load_tasks()
    
    for user_id, user_tasks in tasks_data.items():
        if not user_tasks:
            continue
        
        total = len(user_tasks)
        completed = len([t for t in user_tasks if t.get('done')])
        
        message = get_msg(user_id, "good_evening").format(completed, total)
        
        # Add motivational quote
        lang = get_user_lang(user_id)
        quotes = load_quotes()
        lang_quotes = quotes.get(lang, [])
        if lang_quotes:
            quote = random.choice(lang_quotes)
            message += f"\n\n💭 {quote}"
        
        try:
            await context.bot.send_message(chat_id=int(user_id), text=message)
        except Exception as e:
            print(f"Could not send evening summary to {user_id}: {e}")

# --- Cancel ---
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    await update.message.reply_text(get_msg(user_id, "cancelled"))
    return ConversationHandler.END

# --- Button Handlers ---
async def add_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    chat_id = query.message.chat_id
    await context.bot.send_message(chat_id, get_msg(user_id, "task_desc_prompt"))
    return ADD_TASK_DESC

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = query.message.chat_id
    user_id = str(query.from_user.id)

    # Handle all menu_ callbacks
    if data == "menu_tasks" or data == "tasks":
        tasks = load_tasks().get(user_id, [])
        if not tasks:
            await context.bot.send_message(chat_id, get_msg(user_id, "no_tasks"))
        else:
            sorted_tasks = sorted(tasks, key=lambda t: t.get('time', '00:00'))
            category_icons = {"health": "🏋️", "work": "💼", "study": "🎓", "personal": "🧘"}
            message = "\n".join([
                f"{'✅' if t.get('done') else '🕒'} {category_icons.get(t.get('category', ''), '')} {t.get('time', 'N/A')} — {t['desc']}{' 🔄' if t.get('repeat') != 'no' else ''}" 
                for t in sorted_tasks
            ])
            await context.bot.send_message(chat_id, get_msg(user_id, "your_tasks").format(message))
    
    elif data == "menu_today":
        tasks = load_tasks().get(user_id, [])
        if not tasks:
            await context.bot.send_message(chat_id, get_msg(user_id, "no_tasks"))
        else:
            incomplete_tasks = [t for t in tasks if not t.get('done')]
            if not incomplete_tasks:
                await context.bot.send_message(chat_id, get_msg(user_id, "all_done_today"))
            else:
                sorted_tasks = sorted(incomplete_tasks, key=lambda t: t.get('time', '00:00'))
                message = "\n".join([f"🕒 {t.get('time', 'N/A')} — {t['desc']}" for t in sorted_tasks])
                await context.bot.send_message(chat_id, get_msg(user_id, "today_tasks").format(message))
    
    elif data == "menu_done":
        tasks = load_tasks().get(user_id, [])
        incomplete_tasks = [(i, t) for i, t in enumerate(tasks) if not t.get('done')]
        if not incomplete_tasks:
            await context.bot.send_message(chat_id, get_msg(user_id, "all_done"))
        else:
            keyboard = [[InlineKeyboardButton(
                f"{t.get('time', 'N/A')} — {t['desc']}", 
                callback_data=f"done_{i}"
            )] for i, t in incomplete_tasks]
            await context.bot.send_message(
                chat_id,
                get_msg(user_id, "select_done"),
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    
    elif data == "menu_delete":
        tasks = load_tasks().get(user_id, [])
        if not tasks:
            await context.bot.send_message(chat_id, get_msg(user_id, "no_tasks"))
        else:
            keyboard = [[InlineKeyboardButton(
                f"{t.get('time', 'N/A')} — {t['desc']}", 
                callback_data=f"del_{i}"
            )] for i, t in enumerate(tasks)]
            await context.bot.send_message(chat_id, get_msg(user_id, "select_delete"),
                                           reply_markup=InlineKeyboardMarkup(keyboard))
    
    elif data == "menu_clear":
        keyboard = [
            [InlineKeyboardButton(get_msg(user_id, "yes_clear"), callback_data="clear_confirm")],
            [InlineKeyboardButton(get_msg(user_id, "cancel"), callback_data="clear_cancel")]
        ]
        await context.bot.send_message(
            chat_id,
            get_msg(user_id, "confirm_clear"),
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data == "menu_week" or data == "week":
        tasks = load_tasks().get(user_id, [])
        if not tasks:
            await context.bot.send_message(chat_id, get_msg(user_id, "no_tasks"))
        else:
            message = get_msg(user_id, "week_title")
            for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]:
                day_name = get_msg(user_id, day)
                message += f"\n*{day_name}*\n"
                day_tasks = [t for t in tasks if not t.get('done')][:3]
                if day_tasks:
                    for t in day_tasks:
                        message += f"🕒 {t.get('time', 'N/A')} — {t['desc']}\n"
                else:
                    message += "—\n"
            await context.bot.send_message(chat_id, message, parse_mode="Markdown")
    
    elif data == "menu_stats":
        tasks = load_tasks().get(user_id, [])
        users = load_users()
        user_data = users.get(user_id, {})
        
        total = len(tasks)
        completed = len([t for t in tasks if t.get('done')])
        incomplete = total - completed
        completion_rate = (completed / total * 100) if total > 0 else 0
        streak = user_data.get("streak", 0)
        
        message = get_msg(user_id, "stats_title")
        message += get_msg(user_id, "stats_total").format(total)
        message += get_msg(user_id, "stats_completed").format(completed)
        message += get_msg(user_id, "stats_pending").format(incomplete)
        message += get_msg(user_id, "stats_rate").format(completion_rate)
        message += get_msg(user_id, "stats_streak").format(streak)
        message += get_msg(user_id, "stats_summary").format(completed, total)
        
        await context.bot.send_message(chat_id, message, parse_mode="Markdown")
    
    elif data == "menu_motivate" or data == "motivate":
        lang = get_user_lang(user_id)
        quotes = load_quotes()
        lang_quotes = quotes.get(lang, [])
        if lang_quotes:
            quote = random.choice(lang_quotes)
        else:
            quote = "You can do it! 💪"
        message = get_msg(user_id, "motivate_title") + quote
        await context.bot.send_message(chat_id, message, parse_mode="Markdown")
    
    elif data == "menu_profile" or data == "profile":
        users = load_users()
        user_data = users.get(user_id, {})
        xp = user_data.get("xp", 0)
        level = get_level(xp)
        rank = get_rank(xp, get_user_lang(user_id))
        next_level_xp = xp_for_next_level(xp)
        total_completed = user_data.get("total_completed", 0)
        streak = user_data.get("streak", 0)
        
        tasks = load_tasks().get(user_id, [])
        week_total = len(tasks)
        week_done = len([t for t in tasks if t.get('done')])
        week_rate = (week_done / week_total * 100) if week_total > 0 else 0
        
        message = get_msg(user_id, "profile_title")
        message += get_msg(user_id, "profile_level").format(level, rank)
        message += get_msg(user_id, "profile_xp").format(xp, next_level_xp)
        message += get_msg(user_id, "profile_total").format(total_completed)
        message += get_msg(user_id, "profile_streak").format(streak)
        message += get_msg(user_id, "profile_rate").format(week_rate)
        
        await context.bot.send_message(chat_id, message, parse_mode="Markdown")
    
    elif data == "menu_export":
        tasks = load_tasks().get(user_id, [])
        if not tasks:
            await context.bot.send_message(chat_id, get_msg(user_id, "no_tasks"))
        else:
            export_text = get_msg(user_id, "export_txt") + "\n\n"
            sorted_tasks = sorted(tasks, key=lambda t: t.get('time', '00:00'))
            for t in sorted_tasks:
                status = "✅" if t.get('done') else "⏳"
                category_icon = {"health": "🏋️", "work": "💼", "study": "🎓", "personal": "🧘"}.get(t.get('category', ''), '')
                export_text += f"{status} {category_icon} {t.get('time', 'N/A')} — {t['desc']}\n"
            await context.bot.send_message(chat_id, export_text)
    
    elif data == "menu_clear_comp":
        tasks = load_tasks()
        user_tasks = tasks.get(user_id, [])
        completed = [t for t in user_tasks if t.get('done')]
        
        if not completed:
            await context.bot.send_message(chat_id, get_msg(user_id, "no_completed"))
        else:
            keyboard = [
                [
                    InlineKeyboardButton(get_msg(user_id, "yes_clear"), callback_data="clear_comp_confirm"),
                    InlineKeyboardButton(get_msg(user_id, "cancel"), callback_data="clear_comp_cancel")
                ]
            ]
            await context.bot.send_message(
                chat_id,
                get_msg(user_id, "confirm_clear_completed"),
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

# --- Setup Bot Commands ---
async def post_init(application: Application):
    commands = [
        BotCommand("start", "Start bot / Main menu"),
        BotCommand("add", "Add new task"),
        BotCommand("tasks", "View tasks"),
        BotCommand("today", "View today's tasks"),
        BotCommand("done", "Mark task as completed"),
        BotCommand("delete", "Delete a specific task"),
        BotCommand("clear", "Delete all tasks"),
        BotCommand("stats", "View statistics"),
        BotCommand("profile", "View profile"),
        BotCommand("motivate", "Get motivation"),
        BotCommand("week", "Weekly plan"),
        BotCommand("export", "Export tasks"),
        BotCommand("focus", "Start Pomodoro focus timer"),
        BotCommand("cancel", "Cancel current action")
    ]
    await application.bot.set_my_commands(commands)
    
    # Schedule daily summaries
    application.job_queue.run_daily(morning_summary, time=dt_time(hour=8, minute=0))
    application.job_queue.run_daily(evening_summary, time=dt_time(hour=21, minute=0))

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("add", add_task_start),
            CallbackQueryHandler(add_button_handler, pattern="^(add|menu_add)$")
        ],
        states={
            ADD_TASK_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_task_desc)],
            ADD_TASK_CATEGORY: [CallbackQueryHandler(add_task_category, pattern="^cat_")],
            ADD_TASK_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_task_time)],
            ADD_TASK_REPEAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_task_repeat)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    pomodoro_handler = ConversationHandler(
        entry_points=[
            CommandHandler("focus", start_pomodoro),
            CallbackQueryHandler(start_pomodoro, pattern="^menu_focus$")
        ],
        states={
            POMODORO_DURATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_pomodoro_duration)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(set_language, pattern="^lang_"))
    app.add_handler(CommandHandler("tasks", view_tasks))
    app.add_handler(CommandHandler("today", today_tasks))
    app.add_handler(CommandHandler("done", mark_done))
    app.add_handler(CommandHandler("delete", delete_task))
    app.add_handler(CommandHandler("clear", clear_all))
    app.add_handler(CommandHandler("stats", show_stats))
    app.add_handler(CommandHandler("userstats", admin_stats))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("profile", show_profile))
    app.add_handler(CommandHandler("motivate", motivate))
    app.add_handler(CommandHandler("week", show_week))
    app.add_handler(CommandHandler("export", export_tasks))
    app.add_handler(conv_handler)
    app.add_handler(pomodoro_handler)
    app.add_handler(CallbackQueryHandler(button_handler, pattern="^(menu_|tasks|week|motivate|profile)"))
    app.add_handler(CallbackQueryHandler(handle_delete_callback, pattern="^del_"))
    app.add_handler(CallbackQueryHandler(handle_done_callback, pattern="^done_"))
    app.add_handler(CallbackQueryHandler(handle_clear_callback, pattern="^clear_(confirm|cancel)$"))
    app.add_handler(CallbackQueryHandler(handle_clear_completed_callback, pattern="^clear_comp_"))
    app.add_handler(CallbackQueryHandler(remind_in_10, pattern="^remind10_"))

    app.post_init = post_init

    print("✅ TaskMate AI is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
