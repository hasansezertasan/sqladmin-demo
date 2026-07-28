from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqladmin import Admin, I18nConfig

from admin.auth import authentication_backend
from admin.base_views import GraphStatsView
from admin.model_views import (
    AllFeaturesAdmin,
    ArticleAdmin,
    EditorShowcaseAdmin,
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
    # Internationalization (#1095): translates the UI and shows a language
    # switcher. Requires the `babel` extra (included in sqladmin[full]).
    i18n_config=I18nConfig(
        default_locale="en",
        language_switcher=["en", "az", "de", "ru", "tr"],
    ),
)
admin.admin.mount(
    "/custom-statics",
    StaticFiles(directory="templates/sqladmin/static"),
    name="custom-statics",
)

admin.add_view(GraphStatsView)
admin.add_view(UserAdmin)
admin.add_view(BookAdmin)
admin.add_view(ArticleAdmin)
admin.add_view(EditorShowcaseAdmin)
admin.add_view(AuthorAdmin)
admin.add_view(MappedUserAdmin)
admin.add_view(AllFeaturesAdmin)
admin.add_view(NonCreatableAllFeaturesAdmin)
admin.add_view(NonDeletableAllFeaturesAdmin)
admin.add_view(NonEditableAllFeaturesAdmin)
admin.add_view(NonExportableAllFeaturesAdmin)
admin.add_view(NonViewableAllFeaturesAdmin)
