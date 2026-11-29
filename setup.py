import os

def create_project():
    print("🚀 Начинаю создание структуры проекта ckP2P...")

    # 1. Создаем папки
    folders = ['docs', 'webapp']
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"✅ Создана папка: {folder}")

    # 2. Создаем requirements.txt
    req_text = """aiogram==3.4.1
python-dotenv==1.0.1
aiosqlite==0.19.0
aiohttp==3.9.3
"""
    with open('requirements.txt', 'w', encoding='utf-8') as f:
        f.write(req_text)
    print("✅ Создан файл: requirements.txt")

    # 3. Создаем .env
    env_text = """BOT_TOKEN=СЮДА_ВСТАВЬ_ТОКЕН_ОТ_BOTFATHER
ADMIN_ID=СЮДА_ВСТАВЬ_ТВОЙ_ID
MANAGER_LINK=https://t.me/твой_ник
"""
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_text)
    print("✅ Создан файл: .env (НЕ ЗАБУДЬ ВПИСАТЬ ТОКЕН!)")

    # 4. Создаем config.py
    config_text = """import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
MANAGER_LINK = os.getenv("MANAGER_LINK", "https://t.me/telegram")
"""
    with open('config.py', 'w', encoding='utf-8') as f:
        f.write(config_text)
    print("✅ Создан файл: config.py")

    # 5. Создаем database.py
    db_text = """import aiosqlite

DB_NAME = "ckp2p.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(\"\"\"
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                tariff TEXT,
                status TEXT DEFAULT 'inactive'
            )
        \"\"\")
        await db.commit()

async def add_user(user_id, username):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
        await db.commit()

async def update_tariff(user_id, tariff):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET tariff = ?, status = 'active' WHERE user_id = ?", (tariff, user_id))
        await db.commit()

async def get_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            return await cursor.fetchone()
"""
    with open('database.py', 'w', encoding='utf-8') as f:
        f.write(db_text)
    print("✅ Создан файл: database.py")

    # 6. Создаем handlers.py
    handlers_text = """from aiogram import Router, F, types
from aiogram.filters import CommandStart
from aiogram.types import WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from database import add_user, get_user, update_tariff
from config import MANAGER_LINK, ADMIN_ID
import os

router = Router()

@router.message(CommandStart())
async def start_cmd(message: types.Message):
    await add_user(message.from_user.id, message.from_user.username)
    
    # Ссылка на твой Mini App (потом заменишь на Netlify)
    web_app = WebAppInfo(url="https://telegram.org") 
    
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(types.KeyboardButton(text="📚 Чек-лист"))
    kb.add(types.KeyboardButton(text="💰 Тарифы"))
    kb.add(types.KeyboardButton(text="📱 Личный кабинет", web_app=web_app))
    
    await message.answer(
        f"Привет, {message.from_user.first_name}!\\n"
        "Я бот <b>ckP2P</b>. Тут ты можешь купить обучение и открыть свой кабинет.",
        reply_markup=kb,
        parse_mode="HTML"
    )

@router.message(F.text == "💰 Тарифы")
async def tariffs(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🟢 Проще - 7990₽", callback_data="buy_base")],
        [InlineKeyboardButton(text="🟡 С Куратором - 11990₽", callback_data="buy_pro")],
        [InlineKeyboardButton(text="🔴 Личный - 17990₽", callback_data="buy_vip")],
        [InlineKeyboardButton(text="💬 Связаться", url=MANAGER_LINK)]
    ])
    await message.answer("Выбери тариф:", reply_markup=kb)

@router.callback_query(F.data.startswith("buy_"))
async def process_buy(callback: types.CallbackQuery):
    tariff = callback.data.split("_")[1]
    
    # СИМУЛЯЦИЯ ОПЛАТЫ (для теста)
    await update_tariff(callback.from_user.id, tariff)
    
    await callback.message.answer(
        f"✅ Оплата тарифа <b>{tariff}</b> прошла успешно! (Тестовый режим)\\n"
        "Доступ к материалам открыт в Личном кабинете.",
        parse_mode="HTML"
    )
    
    # Уведомление админу
    try:
        await callback.bot.send_message(ADMIN_ID, f"🔥 Новая оплата!\\nUser: {callback.from_user.id}\\nТариф: {tariff}")
    except:
        pass
        
    await callback.answer()

@router.message(F.text == "📚 Чек-лист")
async def get_checklist(message: types.Message):
    await message.answer("Сюда положи PDF файл 'checklist.pdf' в папку docs, и бот будет его отправлять.")
"""
    with open('handlers.py', 'w', encoding='utf-8') as f:
        f.write(handlers_text)
    print("✅ Создан файл: handlers.py")

    # 7. Создаем main.py (тот самый start.py)
    main_text = """import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import router
from database import init_db

async def main():
    logging.basicConfig(level=logging.INFO)
    await init_db()
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    
    print("🚀 Бот ckP2P успешно запущен!")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
"""
    with open('main.py', 'w', encoding='utf-8') as f:
        f.write(main_text)
    print("✅ Создан файл: main.py")

    # 8. Создаем webapp/index.html
    html_text = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>ckP2P Кабинет</title>
    <link rel="stylesheet" href="style.css">
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
</head>
<body>
    <div class="app-container">
        <header>
            <h1>ckP2P</h1>
            <p id="user-name">Загрузка...</p>
        </header>
        <main>
            <div class="card">
                <h2>Твой статус:</h2>
                <div id="status-badge" class="badge inactive">Неактивен</div>
            </div>
            <div class="card">
                <h2>Материалы (Приватка)</h2>
                <ul class="materials-list">
                    <li><a href="#" id="mat-1" class="locked">🔒 База: Связка Bybit-TG</a></li>
                    <li><a href="#" id="mat-2" class="locked">🔒 Мануалы по банкам</a></li>
                </ul>
            </div>
            <button id="btn-refresh">Обновить статус</button>
        </main>
    </div>
    <script src="script.js"></script>
</body>
</html>"""
    with open('webapp/index.html', 'w', encoding='utf-8') as f:
        f.write(html_text)

    # 9. Создаем webapp/style.css
    css_text = """body { margin: 0; font-family: sans-serif; background-color: #0a0a0a; color: #ffffff; }
.app-container { padding: 20px; max-width: 400px; margin: 0 auto; }
header { text-align: center; margin-bottom: 20px; }
h1 { color: #00ffff; text-shadow: 0 0 10px rgba(0, 255, 255, 0.5); margin: 0; }
.card { background: #1a1a1a; border: 1px solid #333; border-radius: 12px; padding: 15px; margin-bottom: 15px; }
.badge { display: inline-block; padding: 5px 10px; border-radius: 20px; font-weight: bold; }
.badge.inactive { background: #ff4d4d; color: #fff; }
.badge.active { background: #00ff00; color: #000; }
.materials-list { list-style: none; padding: 0; }
.materials-list li { padding: 10px 0; border-bottom: 1px solid #333; }
.materials-list a { color: #aaa; text-decoration: none; }
.materials-list a.locked { color: #555; pointer-events: none; }
button { width: 100%; padding: 15px; background: #00ffff; color: #000; border: none; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; }"""
    with open('webapp/style.css', 'w', encoding='utf-8') as f:
        f.write(css_text)

    # 10. Создаем webapp/script.js
    js_text = """const tg = window.Telegram.WebApp;
tg.expand();
const user = tg.initDataUnsafe?.user;
if (user) { document.getElementById('user-name').textContent = `Привет, ${user.first_name}!`; }
document.getElementById('btn-refresh').addEventListener('click', () => {
    tg.showAlert("Для обновления статуса нужно подключить бэкенд. Пока это демо-версия!");
});"""
    with open('webapp/script.js', 'w', encoding='utf-8') as f:
        f.write(js_text)

    print("✅ Созданы файлы Mini App (HTML, CSS, JS)")
    
    print("\n🎉 ГОТОВО! Твой проект собран.")
    print("👉 Шаг 1: Открой файл '.env' и вставь туда свой токен от BotFather и свой ID.")
    print("👉 Шаг 2: В командной строке напиши: pip install -r requirements.txt")
    print("👉 Шаг 3: Запусти бота командой: python main.py")

if __name__ == "__main__":
    create_project()