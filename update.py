import os
import re

# ============ 1. ОБНОВЛЯЕМ .env ============
env_path = ".env"
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        env_content = f.read()
    
    # Если GROUP_ID еще нет, добавляем
    if "GROUP_ID" not in env_content:
        env_content += "\nGROUP_ID=-1005901539201\n"
    
    with open(env_path, "w", encoding="utf-8") as f:
        f.write(env_content)
    print("✅ .env обновлен (добавлен GROUP_ID)")
else:
    print("⚠️ Файл .env не найден. Создай его с BOT_TOKEN и ADMIN_ID!")

# ============ 2. ОБНОВЛЯЕМ handlers.py ============
handlers_code = r'''from aiogram import Router, F, types, Bot
from aiogram.filters import CommandStart, Command
from aiogram.types import WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from database import add_user, get_user, update_tariff, activate_user
from config import MANAGER_LINK, ADMIN_ID
import os
import datetime

router = Router()

def get_main_keyboard():
    web_app = WebAppInfo(url="https://fabulous-madeleine-e42e34.netlify.app") 
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="📚 Чек-лист"), types.KeyboardButton(text="👤 Профиль")],
            [types.KeyboardButton(text="💰 Тарифы")],
            [types.KeyboardButton(text="📱 Кабинет", web_app=web_app)]
        ],
        resize_keyboard=True
    )

def get_back_keyboard():
    return types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text="⬅️ Меню")]],
        resize_keyboard=True
    )

@router.message(CommandStart())
async def start_cmd(message: types.Message):
    await add_user(message.from_user.id, message.from_user.username)
    await message.answer(
        f"Привет, {message.from_user.first_name}!\n\n"
        "Ты в боте <b>ckP2P</b> 👋\n"
        "Учу P2P-арбитражу без карт. Только реальные связки и математика.\n\n"
        "Выбери действие:",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )

@router.message(F.text == "👤 Профиль")
async def profile(message: types.Message):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("Нажми /start", reply_markup=get_back_keyboard())
        return

    user_id, username, tariff, status, progress, _, _ = user
    status_map = {'inactive': '❌ Не оплачен', 'pending': '⏳ Ожидает оплаты', 'active': '✅ Активен'}
    status_text = status_map.get(status, '❌ Не оплачен')
    tariff_map = {'start': '🟢 ПЕРВЫЙ ШАГ', 'base': '🟡 БАЗОВЫЙ АРБИТРАЖ', 'pro': '🔴 ПРОФЕССИОНАЛЬНЫЙ'}
    tariff_text = tariff_map.get(tariff, 'Нет')

    text = (
        f"<b>Профиль:</b>\n"
        f"🆔 <code>{user_id}</code>\n"
        f"👤 @{username if username else '—'}\n"
        f"📦 Тариф: <b>{tariff_text}</b>\n"
        f"📊 Статус: {status_text}"
    )
    await message.answer(text, reply_markup=get_back_keyboard(), parse_mode="HTML")

@router.message(F.text == "📚 Чек-лист")
async def get_checklist(message: types.Message):
    file_path = "docs/checklist.pdf"
    if os.path.exists(file_path):
        doc = types.FSInputFile(file_path)
        await message.answer_document(
            document=doc,
            caption="Гайд «5 ошибок новичка в P2P».",
            reply_markup=get_back_keyboard()
        )
    else:
        await message.answer("Файл не найден: docs/checklist.pdf", reply_markup=get_back_keyboard())

@router.message(F.text == "💰 Тарифы")
async def show_tariffs(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🟢 ПЕРВЫЙ ШАГ — 7 990 ₽", callback_data="buy_start", style="success")],
        [InlineKeyboardButton(text="🟡 БАЗОВЫЙ АРБИТРАЖ — 14 990 ₽", callback_data="buy_base", style="primary")],
        [InlineKeyboardButton(text="🔴 ПРОФЕССИОНАЛЬНЫЙ — 24 990 ₽", callback_data="buy_pro", style="danger")],
        [InlineKeyboardButton(text="💬 Менеджер", url=MANAGER_LINK)]
    ])
    await message.answer("Выбери тариф для получения подробностей:", reply_markup=kb)

@router.callback_query(F.data.startswith("buy_"))
async def process_buy(callback: types.CallbackQuery):
    tariff = callback.data.split("_")[1]
    await update_tariff(callback.from_user.id, tariff)

    if tariff == 'start':
        title = "🟢 ТАРИФ ПРОЩЕ"
        price = "7 990 ₽"
        desc = (
            "• Вводные материалы\n"
            "• Подготовка аккаунта BYBIT для полноценной работы\n"
            "• Мейкер по UID\n"
            "• Общий чат с учениками\n"
            "• Модуль по безопасности\n"
            "• Работа по картам (ферма, агроферма, классика)\n"
            "• 1 связка без карт по РФ СТАКАНУ\n"
            "• Видео урок по связке\n"
            "• Доступ к приватке"
        )
    elif tariff == 'base':
        title = "🟡 ТАРИФ С КУРАТОРОМ"
        price = "11 990 ₽"
        desc = (
            "• Вводные материалы\n"
            "• Подготовка аккаунта BYBIT для полноценной работы\n"
            "• Мейкер по UID\n"
            "• Общий чат с кураторами\n"
            "• Общий чат с учениками\n"
            "• Модуль по безопасности\n"
            "• Работа по картам (ферма, агроферма, классика)\n"
            "• Мануалы на все банки\n"
            "• Модуль по снятию всех блокировок\n"
            "• Модуль по выводу денежных средств с любых банков\n"
            "• Работа без карт\n"
            "• 3 связки без карт по РФ СТАКАНУ\n"
            "• Видео-уроки записанные лично мной\n"
            "• Международные связки\n"
            "• Постоянник на покупку\n"
            "• Постоянник на продажу\n"
            "• Доступ к приват-каналу\n"
            "• Созвон с ckP2P 1 раз в неделю"
        )
    elif tariff == 'pro':
        title = "🔴 ТАРИФ ЛИЧНЫЙ С ckP2P"
        price = "17 990 ₽"
        desc = (
            "• Вводные материалы\n"
            "• Подготовка аккаунта BYBIT для полноценной работы\n"
            "• Меж. биржи\n"
            "• Мейкер по UID\n"
            "• Модуль по безопасности\n"
            "• Общий чат с кураторами\n"
            "• Общий чат учениками\n"
            "• Приоритетная обратная связь\n"
            "• Модуль по снятию всех блокировок\n"
            "• Модуль по выводу денежных средств с любых банков\n"
            "• Работа по картам (ферма, агроферма, классика)\n"
            "• Работа без карт\n"
            "• 4 связки без карт по РФ СТАКАНУ\n"
            "• Международные связки\n"
            "• Личная связка ИНДИВИДУАЛ 6-7%\n"
            "• Видео-уроки записанные лично мной\n"
            "• База личных постоянников ckP2P\n"
            "• Доступ к приват-каналу\n"
            "• Связь с ckP2P 24/7 ♾️"
        )

    text = (
        f"<b>{title}</b>\n"
        f"💰 Цена: <b>{price}</b>\n\n"
        f"{desc}\n\n"
        "Для оплаты и получения доступа напиши менеджеру."
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Написать менеджеру", url=MANAGER_LINK, style="success")],
        [InlineKeyboardButton(text="⬅️ Назад к тарифам", callback_data="back_tariffs")]
    ])

    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    try:
        await callback.bot.send_message(
            ADMIN_ID,
            f"🔥 Лид: @{callback.from_user.username} → {title}"
        )
    except: pass
    await callback.answer()

@router.callback_query(F.data == "back_tariffs")
async def back_tariffs(callback: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🟢 ПЕРВЫЙ ШАГ — 7 990 ₽", callback_data="buy_start", style="success")],
        [InlineKeyboardButton(text="🟡 БАЗОВЫЙ АРБИТРАЖ — 14 990 ₽", callback_data="buy_base", style="primary")],
        [InlineKeyboardButton(text="🔴 ПРОФЕССИОНАЛЬНЫЙ — 24 990 ₽", callback_data="buy_pro", style="danger")],
        [InlineKeyboardButton(text="💬 Менеджер", url=MANAGER_LINK)]
    ])
    await callback.message.edit_text("Выбери тариф для получения подробностей:", reply_markup=kb)
    await callback.answer()

@router.message(F.text == "⬅️ Меню")
async def back_to_menu(message: types.Message):
    await message.answer("Главное меню:", reply_markup=get_main_keyboard())

# ==================== /activate С ГЕНЕРАЦИЕЙ ССЫЛКИ ====================
@router.message(Command("activate"))
async def cmd_activate(message: types.Message, bot: Bot):
    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split()
    if len(args) != 3:
        await message.answer("Формат: /activate [user_id] [tariff]")
        return

    user_id = int(args[1])
    tariff = args[2]

    await update_tariff(user_id, tariff)
    await activate_user(user_id)
    
    group_id = os.getenv("GROUP_ID")
    
    if group_id:
        try:
            # Генерируем одноразовую ссылку
            link_obj = await bot.create_chat_invite_link(
                chat_id=group_id,
                member_limit=1,
                expire_date=datetime.datetime.now() + datetime.timedelta(days=1)
            )
            invite_link = link_obj.invite_link
        except Exception as e:
            invite_link = f"Ошибка генерации ссылки: {e}"
    else:
        invite_link = "GROUP_ID не задан в .env"

    await message.answer(f"✅ Юзер {user_id} активирован. Ссылка сгенерирована.")
    
    try:
        await bot.send_message(
            user_id, 
            f"🎉 Твой тариф <b>{tariff}</b> активирован!\n"
            f"Вот твоя одноразовая ссылка на закрытый чат: {invite_link}",
            parse_mode="HTML"
        )
    except Exception as e:
        await message.answer(f"Ошибка при отправке юзеру: {e}")
'''

# ============ 3. ОБНОВЛЯЕМ main.py ============
main_code = r'''import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiohttp import web
from config import BOT_TOKEN
from handlers import router
from database import init_db, get_user
import aiohttp_cors

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def handle_get_user_data(request: web.Request):
    user_id = request.query.get("user_id")
    if not user_id:
        return web.json_response({"error": "No user_id"}, status=400)

    user_data = await get_user(int(user_id))
    if not user_data:
        return web.json_response({"status": "not_found"}, status=404)

    return web.json_response({
        "user_id": user_data[0],
        "username": user_data[1],
        "tariff": user_data[2],
        "status": user_data[3],
        "progress": user_data[4]
    })

async def start_web_server():
    app = web.Application()
    cors = aiohttp_cors.setup(app, defaults={
        "*": aiohttp_cors.ResourceOptions(
            allow_credentials=True, expose_headers="*", allow_headers="*", allow_methods="*"
        )
    })
    resource = app.router.add_get('/api/user', handle_get_user_data)
    cors.add(resource)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 8080)
    await site.start()
    print("✅ API сервер запущен на порту 8080")

async def main():
    await init_db()
    await start_web_server()
    dp.include_router(router)
    print("🚀 Бот ckP2P успешно запущен!")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
'''

# ============ 4. ОБНОВЛЯЕМ script.js ============
js_code = r'''const tg = window.Telegram.WebApp;
tg.expand();
const user = tg.initDataUnsafe?.user;
if (user) {
    document.getElementById('user-name').textContent = `${user.first_name}`;
    fetch(`http://127.0.0.1:8080/api/user?user_id=${user.id}`)
        .then(res => res.json())
        .then(data => {
            if (data.status === 'not_found') return;
            const statusText = document.getElementById('user-status');
            if (data.status === 'active') {
                statusText.textContent = `Тариф: ${data.tariff.toUpperCase()}`;
                statusText.style.color = "var(--success)";
                document.getElementById('progress-fill').style.width = `${data.progress}%`;
                document.getElementById('progress-percent').textContent = `${data.progress}%`;
                document.querySelectorAll('#tab-lessons .glass-card').forEach((card, i) => {
                    if (i < 2) {
                        card.classList.remove('locked');
                        card.querySelector('.icon').textContent = '📖';
                    }
                });
            } else {
                statusText.textContent = "Ожидает оплаты";
                statusText.style.color = "var(--danger)";
            }
        })
        .catch(err => console.error("API error:", err));
}
function openTab(tabName, btn) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
    document.getElementById(`tab-${tabName}`).classList.add('active');
    btn.classList.add('active');
}
function contactCurator() { tg.showAlert("Тут будет чат с куратором"); }
'''

# ============ ЗАПИСЬ ============
with open("handlers.py", "w", encoding="utf-8") as f: f.write(handlers_code)
with open("main.py", "w", encoding="utf-8") as f: f.write(main_code)
with open("webapp/script.js", "w", encoding="utf-8") as f: f.write(js_code)

print("\n✅ ВСЁ ГОТОВО!")
print("1. Запускай: python main.py")
print("2. Пиши боту: /activate ТВОЙ_ID base")
print("3. Жди ссылку на группу.")