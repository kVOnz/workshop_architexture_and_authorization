from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.users import User, UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password

async def create_user(session: AsyncSession, user_create: UserCreate) -> User | None:
    user = User(
        username=user_create.username,
        full_name=user_create.full_name,
        hashed_password=get_password_hash(user_create.password),
        is_activate=True
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

async def update_user(session: AsyncSession, user_db: User, user_update: UserUpdate) -> User:
    user_data = user_update.model_dump(exclude_unset=True)
    if "password" in user_data:
        new_password = user_data.pop("password")
        setattr(user_db, "hashed_password", get_password_hash(new_password))
    
    for key, value in user_data.items():
        setattr(user_db, key, value)

    session.add(user_db)
    await session.commit()
    await session.refresh(user_db)
    return user_db

async def get_user_by_username(session: AsyncSession, username: str) -> User | None:
    statement = select(User).where(User.username == username)
    result = await session.execute(statement)
    user = result.scalar_one_or_none()
    return user

async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)

async def authenticate(session: AsyncSession, username: str, password: str) -> User | None:
    user_db = await get_user_by_username(session=session, username=username)
    if not user_db:
        return None
    if not verify_password(password, user_db.hashed_password):
        return None
    return user_db