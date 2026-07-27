from sqlalchemy.ext.asyncio import AsyncSession,AsyncEngine,async_sessionmaker,create_async_engine

from backend.app.core.config import databasesetting

engine:AsyncEngine = create_async_engine(
    databasesetting.DATABASE_URL,
    echo = databasesetting.DB_ECHO,
    pool_pre_ping = databasesetting.DB_POOL_PRE_PING
)

AsyncSessionLocal:async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_= AsyncSession
)

async def close_db()->None:
    await engine.dispose()


