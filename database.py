from typing import Optional

import asyncpg

from config import DB_DSN

_pool: Optional[asyncpg.Pool] = None


async def init_db() -> None:
    """Создаёт пул подключений и таблицы, если их ещё нет."""
    global _pool
    _pool = await asyncpg.create_pool(dsn=DB_DSN)
    async with _pool.acquire() as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                username TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        )
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                user_id BIGINT REFERENCES users(user_id),
                recipient_username TEXT,
                stars_amount INTEGER,
                price NUMERIC(10, 2),
                payment_method TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        )


async def close_db() -> None:
    if _pool:
        await _pool.close()


async def upsert_user(user_id: int, username: Optional[str]) -> None:
    async with _pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO users (user_id, username)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE SET username = EXCLUDED.username;
            """,
            user_id,
            username,
        )


async def create_order(
    user_id: int,
    recipient_username: str,
    stars_amount: int,
    price: float,
    payment_method: str,
) -> int:
    async with _pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO orders (user_id, recipient_username, stars_amount, price, payment_method)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id;
            """,
            user_id,
            recipient_username,
            stars_amount,
            price,
            payment_method,
        )
        return row["id"]
