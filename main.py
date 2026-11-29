import asyncio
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
