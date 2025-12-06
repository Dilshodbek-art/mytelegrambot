import json
import os
from datetime import datetime
from typing import List, Dict, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), '../data')

class DataService:
    """Shared service for accessing JSON data files used by both bot and webapp"""
    
    @staticmethod
    def _load_json(filename: str) -> dict:
        filepath = os.path.join(DATA_DIR, filename)
        if not os.path.exists(filepath):
            return {}
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def _save_json(filename: str, data: dict):
        filepath = os.path.join(DATA_DIR, filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    @staticmethod
    def get_user_tasks(user_id: str) -> List[Dict]:
        tasks = DataService._load_json('tasks.json')
        return tasks.get(user_id, [])
    
    @staticmethod
    def save_user_tasks(user_id: str, tasks: List[Dict]):
        all_tasks = DataService._load_json('tasks.json')
        all_tasks[user_id] = tasks
        DataService._save_json('tasks.json', all_tasks)
    
    @staticmethod
    def get_user_data(user_id: str) -> Dict:
        users = DataService._load_json('users.json')
        return users.get(user_id, {
            "language": "en",
            "xp": 0,
            "total_completed": 0,
            "streak": 0,
            "last_activity": datetime.now().strftime("%Y-%m-%d")
        })
    
    @staticmethod
    def save_user_data(user_id: str, user_data: Dict):
        users = DataService._load_json('users.json')
        users[user_id] = user_data
        DataService._save_json('users.json', users)
    
    @staticmethod
    def get_quotes(language: str = "en") -> List[str]:
        quotes_data = DataService._load_json('quotes.json')
        return quotes_data.get(language, quotes_data.get("en", []))
    
    @staticmethod
    def get_user_notes(user_id: str) -> List[Dict]:
        notes = DataService._load_json('notes.json')
        return notes.get(user_id, [])
    
    @staticmethod
    def save_user_notes(user_id: str, notes: List[Dict]):
        all_notes = DataService._load_json('notes.json')
        all_notes[user_id] = notes
        DataService._save_json('notes.json', all_notes)
    
    @staticmethod
    def get_user_expenses(user_id: str) -> List[Dict]:
        expenses = DataService._load_json('expenses.json')
        return expenses.get(user_id, [])
    
    @staticmethod
    def save_user_expenses(user_id: str, expenses: List[Dict]):
        all_expenses = DataService._load_json('expenses.json')
        all_expenses[user_id] = expenses
        DataService._save_json('expenses.json', all_expenses)
    
    @staticmethod
    def get_user_habits(user_id: str) -> List[Dict]:
        habits = DataService._load_json('habits.json')
        return habits.get(user_id, [])
    
    @staticmethod
    def save_user_habits(user_id: str, habits: List[Dict]):
        all_habits = DataService._load_json('habits.json')
        all_habits[user_id] = habits
        DataService._save_json('habits.json', all_habits)
