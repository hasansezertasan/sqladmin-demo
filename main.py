from fastapi import FastAPI
from sqladmin import Admin
from admin import *
from db import SessionLocal
from sqladmin import Admin
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from starlette.responses import RedirectResponse

app = FastAPI(root_path="/api/v1")
# app = FastAPI()


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username, password = form["username"], form["password"]

        # Validate username/password credentials
        # And update session
        request.session.update({"token": "..."})

        return True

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
admin = Admin(
    app=app,
    templates_dir="templates",
    session_maker=SessionLocal,
    authentication_backend=authentication_backend,
)

admin.add_base_view(UserCountStatisticsView)
admin.add_base_view(UserGraphStatsView)
admin.add_base_view(SendMailView)
admin.add_view(UserAdmin)
admin.add_view(BookAdmin)
admin.add_view(AuthorAdmin)
admin.add_view(PersonWithDateTimeAdmin)
admin.add_view(MappedUserAdmin)
admin.add_view(ExtraModelAdmin)
