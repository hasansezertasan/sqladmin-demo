from uuid import UUID

from sqladmin.authentication import AuthenticationBackend
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request

from db import SessionLocal, User


def get_user_by_session(session: sessionmaker, request: Request) -> User | None:

    with session() as session:
        result = session.execute(
            select(User).where(User.uuid == UUID(request.session.get("token")))
        )
        return result.scalar_one_or_none()


def get_user_by_username(session: sessionmaker, username: str) -> User | None:
    with session() as session:
        result = session.execute(select(User).where(User.name == username))
        return result.scalar_one_or_none()


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username, password = form["username"], form["password"]

        user = get_user_by_username(SessionLocal, username)

        if user and user.password == password:
            # Validate username/password credentials
            # And update session
            request.session.update({"token": str(user.uuid)})
            return True

        return False

    async def logout(self, request: Request) -> bool:
        # Usually you'd want to just clear the session
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("token")

        if not token:
            return False

        # Check the token in depth
        return True


authentication_backend = AdminAuth(secret_key="...")
