from fastapi import FastAPI
from sqladmin import Admin

from admin.auth import authentication_backend
from admin.model_views import (
    AllFeaturesAdmin,
    AuthorAdmin,
    BookAdmin,
    MappedUserAdmin,
    NonCreatableAllFeaturesAdmin,
    NonDeletableAllFeaturesAdmin,
    NonEditableAllFeaturesAdmin,
    NonExportableAllFeaturesAdmin,
    NonViewableAllFeaturesAdmin,
    UserAdmin,
)
from db import SessionLocal

app = FastAPI()


admin = Admin(
    app=app,
    templates_dir="templates",
    session_maker=SessionLocal,
    authentication_backend=authentication_backend,
)

# admin.add_base_view(UserCountStatisticsView)
# admin.add_base_view(UserGraphStatsView)
# admin.add_base_view(SendMailView)
admin.add_view(UserAdmin)
admin.add_view(BookAdmin)
admin.add_view(AuthorAdmin)
admin.add_view(MappedUserAdmin)
admin.add_view(AllFeaturesAdmin)
admin.add_view(NonCreatableAllFeaturesAdmin)
admin.add_view(NonDeletableAllFeaturesAdmin)
admin.add_view(NonEditableAllFeaturesAdmin)
admin.add_view(NonExportableAllFeaturesAdmin)
admin.add_view(NonViewableAllFeaturesAdmin)

# admin.add_view(ExtraModelAdmin)
