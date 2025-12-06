from flask import Flask, render_template, jsonify, request, send_from_directory, abort
from flask_cors import CORS
import sys
import os
import json
import hmac
import hashlib
import urllib.parse

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shared.services.data_service import DataService

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')
CORS(app)

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"
USERS_TRACKING_FILE = "users.txt"

def verify_telegram_webapp_data(init_data: str) -> bool:
    """Verify Telegram WebApp init data signature"""
    if not BOT_TOKEN:
        return False
    
    try:
        params = dict(urllib.parse.parse_qsl(init_data))
        received_hash = params.pop('hash', None)
        
        if not received_hash:
            return False
        
        # Create data check string
        data_check_arr = [f"{k}={v}" for k, v in sorted(params.items())]
        data_check_string = '\n'.join(data_check_arr)
        
        # Create secret key
        secret_key = hmac.new(
            "WebAppData".encode(),
            BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()
        
        # Calculate hash
        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return calculated_hash == received_hash
    except Exception as e:
        print(f"Telegram WebApp verification error: {e}")
        return False

def save_user_to_tracking(user_id):
    """Save user ID to tracking file if not already present"""
    user_id_str = str(user_id)
    
    if user_id_str == 'demo_user':
        return  # Don't track demo user
    
    existing_users = set()
    if os.path.exists(USERS_TRACKING_FILE):
        with open(USERS_TRACKING_FILE, "r") as f:
            existing_users = set(line.strip() for line in f if line.strip())
    
    if user_id_str not in existing_users:
        with open(USERS_TRACKING_FILE, "a") as f:
            f.write(f"{user_id_str}\n")

def get_user_registration_number(user_id):
    """Get the user's registration number (position in the list)"""
    user_id_str = str(user_id)
    
    if user_id_str == 'demo_user':
        return 1  # Demo user is always #1
    
    if not os.path.exists(USERS_TRACKING_FILE):
        return 1
    
    with open(USERS_TRACKING_FILE, "r") as f:
        users_list = [line.strip() for line in f if line.strip()]
    
    try:
        return users_list.index(user_id_str) + 1
    except ValueError:
        return len(users_list) + 1

def get_total_users():
    """Get total number of registered users"""
    if not os.path.exists(USERS_TRACKING_FILE):
        return 0
    
    with open(USERS_TRACKING_FILE, "r") as f:
        unique_users = set(line.strip() for line in f if line.strip())
    return len(unique_users)

def get_user_id():
    """Extract user_id from Telegram WebApp init data with security verification"""
    init_data = request.args.get('tgWebAppData') or request.headers.get('X-Telegram-Init-Data')
    
    if init_data:
        try:
            # Verify signature for production security
            if BOT_TOKEN and not DEMO_MODE:
                if not verify_telegram_webapp_data(init_data):
                    print("ERROR: Telegram WebApp signature verification failed")
                    # Production: Reject unverified requests
                    abort(401, description="Unauthorized: Invalid Telegram WebApp signature")
            
            params = dict(urllib.parse.parse_qsl(init_data))
            user_json = params.get('user')
            
            if user_json:
                user_data = json.loads(user_json)
                user_id = user_data.get('id')
                if user_id:
                    user_id_str = str(user_id)
                    print(f"✅ Authenticated Telegram user: {user_id_str}")
                    save_user_to_tracking(user_id_str)
                    return user_id_str
        except Exception as e:
            if not DEMO_MODE:
                print(f"ERROR parsing Telegram init data: {e}")
                abort(401, description="Unauthorized: Failed to parse Telegram WebApp data")
            print(f"Warning: Error parsing Telegram init data (Demo mode): {e}")
    
    # Allow demo_user only in demo mode or when no init data provided
    if DEMO_MODE or not BOT_TOKEN:
        print("ℹ️ Using demo_user (Demo mode enabled or development environment)")
        return 'demo_user'
    
    # Production without valid init data: reject
    print("ERROR: No valid Telegram init data in production mode")
    abort(401, description="Unauthorized: Telegram WebApp init data required")

@app.route('/')
def index():
    """Serve the Mini App main page"""
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET', 'POST'])
def tasks():
    user_id = get_user_id()
    
    if request.method == 'GET':
        tasks = DataService.get_user_tasks(user_id)
        return jsonify(tasks)
    
    elif request.method == 'POST':
        data = request.json
        tasks = DataService.get_user_tasks(user_id)
        task = {
            'id': len(tasks) + 1,
            'desc': data.get('desc'),
            'category': data.get('category', 'personal'),
            'time': data.get('time'),
            'repeat': data.get('repeat', 'no'),
            'done': False
        }
        tasks.append(task)
        DataService.save_user_tasks(user_id, tasks)
        return jsonify(task), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT', 'DELETE'])
def task_detail(task_id):
    user_id = get_user_id()
    tasks = DataService.get_user_tasks(user_id)
    
    if request.method == 'PUT':
        data = request.json
        for task in tasks:
            if task.get('id') == task_id:
                task.update(data)
                break
        DataService.save_user_tasks(user_id, tasks)
        return jsonify({'success': True})
    
    elif request.method == 'DELETE':
        tasks = [t for t in tasks if t.get('id') != task_id]
        DataService.save_user_tasks(user_id, tasks)
        return jsonify({'success': True})

@app.route('/api/notes', methods=['GET', 'POST'])
def notes():
    user_id = get_user_id()
    
    if request.method == 'GET':
        notes = DataService.get_user_notes(user_id)
        return jsonify(notes)
    
    elif request.method == 'POST':
        data = request.json
        notes = DataService.get_user_notes(user_id)
        note = {
            'id': len(notes) + 1,
            'title': data.get('title'),
            'content': data.get('content'),
            'created': data.get('created')
        }
        notes.append(note)
        DataService.save_user_notes(user_id, notes)
        return jsonify(note), 201

@app.route('/api/notes/<int:note_id>', methods=['PUT', 'DELETE'])
def note_detail(note_id):
    user_id = get_user_id()
    notes = DataService.get_user_notes(user_id)
    
    if request.method == 'PUT':
        data = request.json
        for note in notes:
            if note.get('id') == note_id:
                note.update(data)
                break
        DataService.save_user_notes(user_id, notes)
        return jsonify({'success': True})
    
    elif request.method == 'DELETE':
        notes = [n for n in notes if n.get('id') != note_id]
        DataService.save_user_notes(user_id, notes)
        return jsonify({'success': True})

@app.route('/api/expenses', methods=['GET', 'POST'])
def expenses():
    user_id = get_user_id()
    
    if request.method == 'GET':
        expenses = DataService.get_user_expenses(user_id)
        return jsonify(expenses)
    
    elif request.method == 'POST':
        data = request.json
        expenses = DataService.get_user_expenses(user_id)
        expense = {
            'id': len(expenses) + 1,
            'amount': data.get('amount'),
            'category': data.get('category'),
            'description': data.get('description'),
            'date': data.get('date')
        }
        expenses.append(expense)
        DataService.save_user_expenses(user_id, expenses)
        return jsonify(expense), 201

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def expense_detail(expense_id):
    user_id = get_user_id()
    expenses = DataService.get_user_expenses(user_id)
    expenses = [e for e in expenses if e.get('id') != expense_id]
    DataService.save_user_expenses(user_id, expenses)
    return jsonify({'success': True})

@app.route('/api/habits', methods=['GET', 'POST'])
def habits():
    user_id = get_user_id()
    
    if request.method == 'GET':
        habits = DataService.get_user_habits(user_id)
        return jsonify(habits)
    
    elif request.method == 'POST':
        data = request.json
        habits = DataService.get_user_habits(user_id)
        habit = {
            'id': len(habits) + 1,
            'name': data.get('name'),
            'streak': 0,
            'completions': []
        }
        habits.append(habit)
        DataService.save_user_habits(user_id, habits)
        return jsonify(habit), 201

@app.route('/api/habits/<int:habit_id>', methods=['PUT', 'DELETE'])
def habit_detail(habit_id):
    user_id = get_user_id()
    habits = DataService.get_user_habits(user_id)
    
    if request.method == 'PUT':
        data = request.json
        for habit in habits:
            if habit.get('id') == habit_id:
                habit.update(data)
                break
        DataService.save_user_habits(user_id, habits)
        return jsonify({'success': True})
    
    elif request.method == 'DELETE':
        habits = [h for h in habits if h.get('id') != habit_id]
        DataService.save_user_habits(user_id, habits)
        return jsonify({'success': True})

@app.route('/api/user', methods=['GET'])
def user():
    user_id = get_user_id()
    user_data = DataService.get_user_data(user_id)
    
    # Add user registration number
    user_data['user_number'] = get_user_registration_number(user_id)
    user_data['total_users'] = get_total_users()
    
    return jsonify(user_data)

@app.route('/api/user/language', methods=['POST'])
def update_language():
    user_id = get_user_id()
    data = request.json
    lang = data.get('language', 'en')
    
    # Validate language
    if lang not in ['en', 'ru', 'uz']:
        lang = 'en'
    
    # Update user data with new language
    user_data = DataService.get_user_data(user_id)
    user_data['language'] = lang
    DataService.save_user_data(user_id, user_data)
    
    return jsonify({'success': True, 'language': lang})

@app.route('/api/quotes', methods=['GET'])
def quotes():
    lang = request.args.get('lang', 'en')
    quotes = DataService.get_quotes(lang)
    return jsonify(quotes)

@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
