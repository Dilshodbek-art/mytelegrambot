// Telegram WebApp integration
const tg = window.Telegram?.WebApp;
if (tg) {
    tg.ready();
    tg.expand();
}

// Global state
let tasks = [];
let notes = [];
let expenses = [];
let habits = [];
let userData = {};
let timerInterval = null;
let timerMinutes = 25;
let timerSeconds = 0;
let timerRunning = false;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    showWelcomeScreen();
    setTimeout(() => {
        hideWelcomeScreen();
        loadAllData();
        setupEventListeners();
    }, 2000);
});

// Welcome screen
function showWelcomeScreen() {
    document.getElementById('welcome-screen').classList.add('active');
}

function hideWelcomeScreen() {
    document.getElementById('welcome-screen').classList.remove('active');
    document.getElementById('app').classList.add('active');
}

// Setup event listeners
function setupEventListeners() {
    // Sidebar Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const section = item.getAttribute('data-section');
            navigateToSection(section);
        });
    });
    
    // Bottom Navigation
    document.querySelectorAll('.bottom-nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const section = item.getAttribute('data-section');
            navigateToSection(section);
        });
    });
    
    // Timer controls
    document.getElementById('timer-start').addEventListener('click', startTimer);
    document.getElementById('timer-pause').addEventListener('click', pauseTimer);
    document.getElementById('timer-reset').addEventListener('click', resetTimer);
    
    // Language selector
    const langSelect = document.getElementById('language-select');
    if (langSelect) {
        langSelect.value = getCurrentLanguage();
        langSelect.addEventListener('change', (e) => {
            setLanguage(e.target.value);
            saveUserLanguage(e.target.value);
        });
    }
    
    // Initialize UI with current language
    updateUILanguage();
}

// Navigation
function navigateToSection(sectionName) {
    // Update sidebar nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.getAttribute('data-section') === sectionName) {
            item.classList.add('active');
        }
    });
    
    // Update bottom nav items
    document.querySelectorAll('.bottom-nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.getAttribute('data-section') === sectionName) {
            item.classList.add('active');
        }
    });
    
    // Update sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(sectionName).classList.add('active');
}

// Load all data
async function loadAllData() {
    await Promise.all([
        loadTasks(),
        loadNotes(),
        loadExpenses(),
        loadHabits(),
        loadUserData(),
        loadDailyQuote()
    ]);
    updateDashboard();
}

// API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    // Add Telegram WebApp init data if available
    if (tg && tg.initData) {
        options.headers['X-Telegram-Init-Data'] = tg.initData;
    }
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(`/api/${endpoint}`, options);
        if (!response.ok) {
            console.error(`API Error: ${response.status} ${response.statusText}`);
            if (response.status === 401) {
                console.error('Authentication failed. Make sure you are using the app from Telegram.');
            }
            return null;
        }
        return await response.json();
    } catch (error) {
        console.error(`API Call Error:`, error);
        return null;
    }
}

// Tasks
async function loadTasks() {
    const result = await apiCall('tasks');
    if (result) {
        tasks = result;
    } else {
        tasks = [];
    }
    renderTasks();
}

function renderTasks() {
    const container = document.getElementById('tasks-list');
    if (tasks.length === 0) {
        container.innerHTML = `<p class="empty-state">${t('empty_tasks')}</p>`;
        return;
    }
    
    const categoryIcons = {
        'health': '🏋️',
        'work': '💼',
        'study': '🎓',
        'personal': '🧘'
    };
    
    container.innerHTML = tasks.map(task => `
        <div class="task-item">
            <div class="task-checkbox ${task.done ? 'checked' : ''}" onclick="toggleTask(${task.id})">
                ${task.done ? '<i class="fas fa-check"></i>' : ''}
            </div>
            <div class="task-content">
                <h4>${categoryIcons[task.category] || ''} ${task.desc}</h4>
                <p>${task.time} ${task.repeat !== 'no' ? '🔄 ' + t('repeat_' + task.repeat) : ''}</p>
            </div>
            <div class="task-actions">
                <button onclick="deleteTask(${task.id})"><i class="fas fa-trash"></i></button>
            </div>
        </div>
    `).join('');
}

async function toggleTask(taskId) {
    const task = tasks.find(t => t.id === taskId);
    if (task) {
        task.done = !task.done;
        await apiCall(`tasks/${taskId}`, 'PUT', task);
        renderTasks();
        updateDashboard();
    }
}

async function deleteTask(taskId) {
    if (confirm(t('confirm_delete_task'))) {
        await apiCall(`tasks/${taskId}`, 'DELETE');
        tasks = tasks.filter(t => t.id !== taskId);
        renderTasks();
        updateDashboard();
    }
}

function showAddTaskModal() {
    document.getElementById('modal-overlay').classList.add('active');
    document.getElementById('add-task-modal').classList.add('active');
}

async function addTask() {
    const desc = document.getElementById('task-desc').value;
    const category = document.getElementById('task-category').value;
    const time = document.getElementById('task-time').value;
    const repeat = document.getElementById('task-repeat').value;
    
    if (!desc || !time) {
        alert(t('validation_fill_fields'));
        return;
    }
    
    const newTask = await apiCall('tasks', 'POST', { desc, category, time, repeat });
    tasks.push(newTask);
    renderTasks();
    updateDashboard();
    closeModals();
    
    // Clear form
    document.getElementById('task-desc').value = '';
    document.getElementById('task-time').value = '';
}

// Notes
async function loadNotes() {
    const result = await apiCall('notes');
    if (result) {
        notes = result;
    } else {
        notes = [];
    }
    renderNotes();
}

function renderNotes() {
    const container = document.getElementById('notes-list');
    if (notes.length === 0) {
        container.innerHTML = `<p class="empty-state">${t('empty_notes')}</p>`;
        return;
    }
    
    container.innerHTML = notes.map(note => `
        <div class="note-card">
            <h3>${note.title}</h3>
            <p>${note.content}</p>
            <div class="task-actions" style="margin-top: 1rem;">
                <button onclick="deleteNote(${note.id})"><i class="fas fa-trash"></i></button>
            </div>
        </div>
    `).join('');
}

async function deleteNote(noteId) {
    if (confirm(t('confirm_delete_note'))) {
        await apiCall(`notes/${noteId}`, 'DELETE');
        notes = notes.filter(n => n.id !== noteId);
        renderNotes();
    }
}

function showAddNoteModal() {
    document.getElementById('modal-overlay').classList.add('active');
    document.getElementById('add-note-modal').classList.add('active');
}

async function addNote() {
    const title = document.getElementById('note-title').value;
    const content = document.getElementById('note-content').value;
    
    if (!title || !content) {
        alert(t('validation_fill_fields'));
        return;
    }
    
    const created = new Date().toISOString();
    const newNote = await apiCall('notes', 'POST', { title, content, created });
    notes.push(newNote);
    renderNotes();
    closeModals();
    
    document.getElementById('note-title').value = '';
    document.getElementById('note-content').value = '';
}

// Expenses
async function loadExpenses() {
    const result = await apiCall('expenses');
    if (result) {
        expenses = result;
    } else {
        expenses = [];
    }
    renderExpenses();
}

function renderExpenses() {
    const container = document.getElementById('expenses-list');
    const totalEl = document.getElementById('total-expenses');
    
    const total = expenses.reduce((sum, e) => sum + parseFloat(e.amount || 0), 0);
    totalEl.textContent = `$${total.toFixed(2)}`;
    
    if (expenses.length === 0) {
        container.innerHTML = `<p class="empty-state">${t('empty_expenses')}</p>`;
        return;
    }
    
    const categoryIcons = {
        'food': '🍔',
        'transport': '🚗',
        'entertainment': '🎬',
        'bills': '📄',
        'other': '📌'
    };
    
    container.innerHTML = expenses.map(expense => `
        <div class="expense-item">
            <div class="expense-item-left">
                <div class="expense-category-icon">
                    ${categoryIcons[expense.category] || '💰'}
                </div>
                <div>
                    <div><strong>${expense.description}</strong></div>
                    <small style="color: var(--text-secondary);">${expense.date || t('date_today')}</small>
                </div>
            </div>
            <div style="display: flex; align-items: center; gap: 1rem;">
                <span class="expense-amount">$${parseFloat(expense.amount).toFixed(2)}</span>
                <button class="task-actions" onclick="deleteExpense(${expense.id})" style="background: transparent; border: none; color: var(--text-secondary); cursor: pointer;">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
    `).join('');
}

async function deleteExpense(expenseId) {
    if (confirm(t('confirm_delete_expense'))) {
        await apiCall(`expenses/${expenseId}`, 'DELETE');
        expenses = expenses.filter(e => e.id !== expenseId);
        renderExpenses();
    }
}

function showAddExpenseModal() {
    document.getElementById('modal-overlay').classList.add('active');
    document.getElementById('add-expense-modal').classList.add('active');
}

async function addExpense() {
    const amount = document.getElementById('expense-amount').value;
    const category = document.getElementById('expense-category').value;
    const description = document.getElementById('expense-desc').value;
    const date = new Date().toLocaleDateString();
    
    if (!amount || !description) {
        alert(t('validation_fill_fields'));
        return;
    }
    
    const newExpense = await apiCall('expenses', 'POST', { amount, category, description, date });
    expenses.push(newExpense);
    renderExpenses();
    closeModals();
    
    document.getElementById('expense-amount').value = '';
    document.getElementById('expense-desc').value = '';
}

// Habits
async function loadHabits() {
    const result = await apiCall('habits');
    if (result) {
        habits = result;
    } else {
        habits = [];
    }
    renderHabits();
}

function renderHabits() {
    const container = document.getElementById('habits-list');
    if (habits.length === 0) {
        container.innerHTML = `<p class="empty-state">${t('empty_habits')}</p>`;
        return;
    }
    
    container.innerHTML = habits.map(habit => `
        <div class="habit-card">
            <h3>${habit.name}</h3>
            <div class="habit-streak">${habit.streak || 0}</div>
            <p style="color: var(--text-secondary);">${t('habit_day_streak')}</p>
            <button class="btn-primary" onclick="completeHabit(${habit.id})">
                <i class="fas fa-check"></i> ${t('habit_complete_today')}
            </button>
            <button class="btn-secondary" onclick="deleteHabit(${habit.id})" style="margin-top: 0.5rem;">
                <i class="fas fa-trash"></i> ${t('btn_delete')}
            </button>
        </div>
    `).join('');
}

async function completeHabit(habitId) {
    const habit = habits.find(h => h.id === habitId);
    if (habit) {
        habit.streak = (habit.streak || 0) + 1;
        habit.completions = habit.completions || [];
        habit.completions.push(new Date().toISOString());
        await apiCall(`habits/${habitId}`, 'PUT', habit);
        renderHabits();
    }
}

async function deleteHabit(habitId) {
    if (confirm(t('confirm_delete_habit'))) {
        await apiCall(`habits/${habitId}`, 'DELETE');
        habits = habits.filter(h => h.id !== habitId);
        renderHabits();
    }
}

function showAddHabitModal() {
    document.getElementById('modal-overlay').classList.add('active');
    document.getElementById('add-habit-modal').classList.add('active');
}

async function addHabit() {
    const name = document.getElementById('habit-name').value;
    
    if (!name) {
        alert(t('validation_habit_name'));
        return;
    }
    
    const newHabit = await apiCall('habits', 'POST', { name });
    habits.push(newHabit);
    renderHabits();
    closeModals();
    
    document.getElementById('habit-name').value = '';
}

// User data
async function loadUserData() {
    const result = await apiCall('user');
    if (result) {
        userData = result;
        // Set language from user data
        if (userData.language) {
            localStorage.setItem('language', userData.language);
        }
    } else {
        userData = { xp: 0, streak: 0, total_users: 1, language: 'en' };
    }
    document.getElementById('user-id-display').textContent = userData.user_id || 'demo_user';
}

// Dashboard
function updateDashboard() {
    const totalTasks = tasks.length;
    const completedTasks = tasks.filter(t => t.done).length;
    const streak = userData.streak || 0;
    const xp = userData.xp || 0;
    const totalUsers = userData.total_users || 1;
    
    document.getElementById('total-tasks').textContent = totalTasks;
    document.getElementById('completed-tasks').textContent = completedTasks;
    document.getElementById('streak').textContent = streak;
    document.getElementById('xp-points').textContent = xp;
    
    // Update welcome message with total user count
    const userNumberText = document.getElementById('user-number-text');
    if (userNumberText) {
        userNumberText.textContent = t('user_count', { count: totalUsers });
    }
}

// Quotes
async function loadDailyQuote() {
    const lang = userData.language || 'en';
    const quotes = await apiCall(`quotes?lang=${lang}`);
    if (quotes && quotes.length > 0) {
        const randomQuote = quotes[Math.floor(Math.random() * quotes.length)];
        document.getElementById('daily-quote').textContent = randomQuote;
        document.getElementById('motivation-quote').textContent = randomQuote;
    }
}

async function loadNewQuote() {
    await loadDailyQuote();
}

// Language Support
async function saveUserLanguage(lang) {
    try {
        await apiCall('user/language', 'POST', { language: lang });
    } catch (error) {
        console.error('Failed to save language preference:', error);
    }
}

function updateUILanguage() {
    // Get total users count from userData
    const totalUsers = userData.total_users || 1;
    
    // Bottom Navigation
    const bottomNavItems = document.querySelectorAll('.bottom-nav-item');
    const navKeys = ['nav_home', 'nav_tasks', 'nav_expenses', 'nav_timer', 'nav_settings'];
    bottomNavItems.forEach((item, index) => {
        const span = item.querySelector('span');
        if (span && navKeys[index]) {
            span.textContent = t(navKeys[index]);
        }
    });
    
    // Sidebar Navigation
    const sidebarItems = document.querySelectorAll('.nav-item');
    const sidebarKeys = ['nav_home', 'nav_tasks', 'nav_notes', 'nav_expenses', 'nav_reminders', 'nav_habits', 'nav_timer', 'nav_motivation', 'nav_settings'];
    sidebarItems.forEach((item, index) => {
        const span = item.querySelector('span');
        if (span && sidebarKeys[index]) {
            span.textContent = t(sidebarKeys[index]);
        }
    });
    
    // Welcome Screen
    const welcomeTitle = document.querySelector('.welcome-title');
    const welcomeSubtitle = document.querySelector('.welcome-subtitle');
    if (welcomeTitle) welcomeTitle.textContent = t('dashboard_title');
    if (welcomeSubtitle) welcomeSubtitle.textContent = t('dashboard_subtitle');
    
    // Dashboard
    const userNumberText = document.getElementById('user-number-text');
    if (userNumberText) {
        userNumberText.textContent = t('user_count', { count: totalUsers });
    }
    
    // Section Headers
    const sections = {
        'tasks': 'tasks_title',
        'notes': 'notes_title',
        'expenses': 'expenses_title',
        'reminders': 'reminders_title',
        'habits': 'habits_title',
        'timer': 'timer_title',
        'motivation': 'motivation_title',
        'settings': 'settings_title'
    };
    
    Object.entries(sections).forEach(([section, key]) => {
        const header = document.querySelector(`#${section} .section-header h2`);
        if (header) {
            const icon = header.querySelector('i');
            const iconHTML = icon ? icon.outerHTML : '';
            header.innerHTML = `${iconHTML} ${t(key)}`;
        }
    });
    
    // Buttons
    updateButtonText('btn-add-task', 'tasks_add');
    updateButtonText('btn-add-note', 'notes_add');
    updateButtonText('btn-add-expense', 'expenses_add');
    updateButtonText('btn-add-habit', 'habits_add');
    
    // Timer buttons
    const timerStart = document.getElementById('timer-start');
    const timerPause = document.getElementById('timer-pause');
    const timerReset = document.getElementById('timer-reset');
    if (timerStart) updateButtonWithIcon(timerStart, 'timer_start', 'fa-play');
    if (timerPause) updateButtonWithIcon(timerPause, 'timer_pause', 'fa-pause');
    if (timerReset) updateButtonWithIcon(timerReset, 'timer_reset', 'fa-redo');
    
    // Motivation button
    const motivationBtn = document.querySelector('#motivation .btn-primary');
    if (motivationBtn) {
        motivationBtn.innerHTML = `<i class="fas fa-sync"></i> ${t('motivation_new')}`;
    }
    
    // Modal headers
    updateModalHeader('add-task-modal', 'tasks_add');
    updateModalHeader('add-note-modal', 'notes_add');
    updateModalHeader('add-expense-modal', 'expenses_add');
    updateModalHeader('add-habit-modal', 'habits_add');
    
    // Settings labels
    const langLabel = document.querySelector('.setting-item:nth-child(1) .setting-info span');
    const notifLabel = document.querySelector('.setting-item:nth-child(2) .setting-info span');
    if (langLabel) langLabel.textContent = t('settings_language');
    if (notifLabel) notifLabel.textContent = t('settings_notifications');
    
    // Reload data to update category names
    renderTasks();
    renderExpenses();
    renderHabits();
}

function updateButtonText(id, key) {
    const btn = document.getElementById(id);
    if (btn) {
        const icon = btn.querySelector('i');
        if (icon) {
            btn.innerHTML = `${icon.outerHTML} ${t(key)}`;
        } else {
            btn.textContent = t(key);
        }
    }
}

function updateButtonWithIcon(btn, key, iconClass) {
    if (btn) {
        btn.innerHTML = `<i class="fas ${iconClass}"></i> ${t(key)}`;
    }
}

function updateModalHeader(modalId, key) {
    const modal = document.getElementById(modalId);
    if (modal) {
        const header = modal.querySelector('.modal-header h3');
        if (header) {
            header.textContent = t(key);
        }
    }
}

// Modals
function closeModals() {
    document.getElementById('modal-overlay').classList.remove('active');
    document.querySelectorAll('.modal').forEach(modal => {
        modal.classList.remove('active');
    });
}

// Timer functionality
function setTimerDuration(minutes) {
    if (!timerRunning) {
        timerMinutes = minutes;
        timerSeconds = 0;
        updateTimerDisplay();
    }
}

function updateTimerDisplay() {
    document.getElementById('timer-minutes').textContent = String(timerMinutes).padStart(2, '0');
    document.getElementById('timer-seconds').textContent = String(timerSeconds).padStart(2, '0');
}

function startTimer() {
    if (timerRunning) return;
    
    timerRunning = true;
    document.getElementById('timer-start').style.display = 'none';
    document.getElementById('timer-pause').style.display = 'block';
    
    timerInterval = setInterval(() => {
        if (timerSeconds === 0) {
            if (timerMinutes === 0) {
                // Timer finished
                pauseTimer();
                alert(t('alert_timer_complete'));
                resetTimer();
                return;
            }
            timerMinutes--;
            timerSeconds = 59;
        } else {
            timerSeconds--;
        }
        updateTimerDisplay();
    }, 1000);
}

function pauseTimer() {
    timerRunning = false;
    clearInterval(timerInterval);
    document.getElementById('timer-start').style.display = 'block';
    document.getElementById('timer-pause').style.display = 'none';
}

function resetTimer() {
    pauseTimer();
    timerMinutes = 25;
    timerSeconds = 0;
    updateTimerDisplay();
}
