import aiosqlite

DB_NAME = "ckp2p.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                tariff TEXT,
                status TEXT DEFAULT 'inactive',
                progress INTEGER DEFAULT 0,
                lessons TEXT DEFAULT '',
                links TEXT DEFAULT ''
            )
        """)
        await db.commit()

async def add_user(user_id, username):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
        await db.commit()

async def update_tariff(user_id, tariff):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET tariff = ?, status = 'pending' WHERE user_id = ?", (tariff, user_id))
        await db.commit()

async def activate_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET status = 'active' WHERE user_id = ?", (user_id,))
        await db.commit()

async def get_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            return await cursor.fetchone()
