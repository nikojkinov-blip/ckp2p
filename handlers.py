from aiogram import Router, F, types, Bot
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
