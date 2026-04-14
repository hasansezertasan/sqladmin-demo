from fastapi import Request
from fastapi.responses import JSONResponse
from sqladmin import BaseView, ModelView, expose

from db import *
from wtforms.validators import UUID


class UserCountStatisticsView(BaseView):
    name = "User Count Statistics"
    icon = "fa-solid fa-chart-simple"
    category = "Reports"

    @expose("/report", identity="page1", methods=["GET"])
    async def a_page(self, request):
        return await self.templates.TemplateResponse(
            request, "test.html", {"content": "UserCountStatisticsView"}
        )

    # used as API
    @expose("/report/incomplete_users", methods=["GET"])
    async def incomplete_users(self, request: Request):
        return JSONResponse({"success": True})


class UserGraphStatsView(BaseView):
    name = "User Graph Statistics"
    category = "Reports"
    icon = "fa-solid fa-chart-line"

    @expose("/report/user_graph_stats", identity="page2", methods=["GET"])
    async def a_page(self, request):
        return await self.templates.TemplateResponse(
            request, "test.html", {"content": "UserGraphStatsView"}
        )

    @expose("/report/user_count", methods=["GET"])
    async def users_by_country(self, request: Request):
        return JSONResponse({"success": True})


class SendMailView(BaseView):
    name = "Send Mail"
    icon = "fa-solid fa-paper-plane"
    category = "Reports"

    @expose("/report/send_mail", identity="page3", methods=["GET"])
    async def a_page(self, request):
        return await self.templates.TemplateResponse(
            request, "test.html", {"content": "SendMailView"}
        )

    @expose("/report/send_mail", methods=["POST"])
    async def send_mail(self, request: Request):
        return JSONResponse({"message": "Emails sent successfully"}, status_code=200)


class UserAdmin(ModelView, model=User):
    category = "User Management"

    column_list = User.__table__.columns.keys()
    form_include_pk = True
    # can_edit = False

    form_widget_args = {
        "uuid": {"readonly": True},
    }


class AuthorAdmin(ModelView, model=Author):
    column_list = Author.__table__.columns.keys()
    column_searchable_list = [Author.first_name, Author.last_name]
    column_sortable_list = [Author.id, Author.first_name, Author.last_name]


class BookAdmin(ModelView, model=Book):
    column_list = [Book.id, Book.title, Book.year, Book.author]
    column_searchable_list = [Book.title, "author.last_name"]
    column_sortable_list = [Book.id, Book.title, Book.year]

    form_ajax_refs = {
        "author": {
            "fields": ["first_name"],
            "page_size": 10,
        }
    }

    async def on_model_change(self, data, model, is_created, request):
        print(data)
        return await super().on_model_change(data, model, is_created, request)


class PersonWithDateTimeAdmin(ModelView, model=PersonWithDateTime):
    column_list = PersonWithDateTime.__table__.columns.keys()
    form_include_pk = True


class MappedUserAdmin(ModelView, model=MappedUser):
    column_list = MappedUser.__table__.columns.keys()
    form_include_pk = True


class ExtraModelAdmin(ModelView, model=ExtraModel):
    column_list = ExtraModel.__table__.columns.keys()
    form_include_pk = True
