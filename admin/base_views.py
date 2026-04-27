from fastapi import Request
from fastapi.responses import JSONResponse
from sqladmin import BaseView, expose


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
