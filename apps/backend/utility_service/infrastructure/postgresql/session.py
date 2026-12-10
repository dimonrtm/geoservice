from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from utility_service.utils.settings import settings

engine = create_async_engine(
    settings.database_url, echo=False, pool_size=5, max_overflow=5, pool_pre_ping=True
)

SessionFactory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
ConsistentReadSessionFactory = async_sessionmaker(
    bind=engine.execution_options(isolation_level="REPEATABLE READ"), expire_on_commit=False
)


async def get_consistent_read_session() -> AsyncGenerator[AsyncSession, None]:
    async with ConsistentReadSessionFactory.begin() as session:
        yield session


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionFactory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
