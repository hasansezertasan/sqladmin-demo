import wtforms
from fastapi import Request
from sqladmin import ModelView
from sqladmin.filters import (
    AllUniqueStringValuesFilter,
    BooleanFilter,
    ForeignKeyFilter,
    OperationColumnFilter,
    StaticValuesFilter,
)
from sqlalchemy.orm import selectinload

from admin.auth import get_user_by_session
from db import (
    AllFeaturesModel,
    Author,
    Book,
    MappedUser,
    NonCreatableAllFeaturesModel,
    NonDeletableAllFeaturesModel,
    NonEditableAllFeaturesModel,
    NonExportableAllFeaturesModel,
    NonViewableAllFeaturesModel,
    Type,
    User,
)


class UserAdmin(ModelView, model=User):
    category = "User Management"
    form_include_pk = True

    column_list = [User.uuid, User.name]


class AuthorAdmin(ModelView, model=Author):
    column_list = Author.__table__.columns.keys()
    column_searchable_list = [Author.full_name]
    column_sortable_list = [Author.id, Author.full_name]


class BookAdmin(ModelView, model=Book):
    column_list = [Book.id, Book.title, Book.year, Book.author]
    column_searchable_list = [Book.title, "author.full_name"]
    column_sortable_list = [Book.id, Book.title, Book.year]

    form_ajax_refs = {
        "ajax_author": {
            "fields": ["full_name"],
            "page_size": 10,
        }
    }

    # Workaround to allow both a normal and AJAX reference to the same model
    form_args = {
        "ajax_author": {"validators": [wtforms.validators.Optional()]},
        "author": {"validators": [wtforms.validators.Optional()]},
    }

    async def on_model_change(self, data, model, is_created, request):
        # Sync whichever one was filled in to the other
        if data["ajax_author"] is None and data["author"] is not None:
            data["ajax_author"] = data["author"]
        elif data["author"] is None and data["ajax_author"] is not None:
            data["author"] = data["ajax_author"]


class MappedUserAdmin(ModelView, model=MappedUser):
    category = "User Management"
    column_list = MappedUser.__table__.columns.keys()
    form_include_pk = True


class AllFeaturesAdmin(ModelView, model=AllFeaturesModel):
    # Template
    list_template = "sqladmin/all_features_list.html"

    # Metadata
    name = "All Features"
    name_plural = "All Features"
    category = "All Features"
    category_icon = "fa-solid fa-cubes"

    # List page
    column_exclude_list = [AllFeaturesModel.user_id, AllFeaturesModel.password]
    column_formatters = {
        "is_active": lambda v, m: v.is_active and "✅" or "❌",
        "float_value": lambda v, m: f"{v.float_value:.2f}",
    }
    column_searchable_list = [AllFeaturesModel.name, "user.username"]
    search_auto_submit = False
    column_sortable_list = ("created_at", "posted_at", "int_value")
    column_default_sort = ("created_at", "desc")

    # Filters
    column_filters = [
        BooleanFilter(AllFeaturesModel.is_active, "Is Active? (BooleanFilter)"),
        AllUniqueStringValuesFilter(
            AllFeaturesModel.type, "Type (AllUniqueStringValuesFilter)"
        ),
        StaticValuesFilter(
            AllFeaturesModel.type,
            [(obj.value, obj.name) for obj in Type],
            "Type (StaticValuesFilter)",
        ),
        ForeignKeyFilter(
            AllFeaturesModel.user_id, User.name, title="User (ForeignKeyFilter)"
        ),
        OperationColumnFilter(
            AllFeaturesModel.name, "Name (OperationColumnFilter, str)"
        ),
        OperationColumnFilter(
            AllFeaturesModel.int_value, "IntValue (OperationColumnFilter, int)"
        ),
        OperationColumnFilter(
            AllFeaturesModel.posted_at, "PostedAt (OperationColumnFilter, datetime)"
        ),
    ]

    # Details page
    columns_details_exclude_list = ["user_id"]
    column_formatters_detail = {
        "is_active": lambda v, m: v.is_active and "✅" or "❌",
    }

    # Pagination options
    page_size = 20
    page_size_options = [10, 20, 30, 40, 50]

    # General options
    save_as = False
    column_labels = {"int_value": "Integer Value", "float_value": "Float Value"}

    # Form options
    form_overrides = {"name": wtforms.TextAreaField, "password": wtforms.PasswordField}
    form_args = {
        "int_value": {"validators": [wtforms.validators.NumberRange(min=0, max=100)]},
    }
    form_ajax_refs = {
        "user": {
            "fields": ["name"],
            "page_size": 10,
        }
    }

    # Export options
    can_export = True
    column_export_list = [
        AllFeaturesModel.id,
        AllFeaturesModel.name,
        AllFeaturesModel.type,
        AllFeaturesModel.enum_type,
        AllFeaturesModel.is_active,
        AllFeaturesModel.int_value,
        AllFeaturesModel.float_value,
        AllFeaturesModel.posted_at,
    ]
    use_pretty_export = True

    def list_query(self, request: Request):
        return super().list_query(request).options(selectinload(AllFeaturesModel.user))

    def details_query(self, request: Request):
        return (
            super().details_query(request).options(selectinload(AllFeaturesModel.user))
        )

    def count_query(self, request: Request):
        return super().count_query(request).where(AllFeaturesModel.is_active)

    async def check_can_edit(self, request: Request, obj: AllFeaturesModel) -> bool:
        user = get_user_by_session(self.session_maker, request)

        return user.is_superadmin or obj.user_id == user.id

    async def check_can_delete(self, request: Request, obj: AllFeaturesModel) -> bool:
        user = get_user_by_session(self.session_maker, request)

        return user.is_superadmin

    async def check_can_view_details(
        self, request: Request, obj: AllFeaturesModel
    ) -> bool:
        user = get_user_by_session(self.session_maker, request)

        return user.is_superadmin or obj.user_id == user.id

    async def check_can_export(self, request: Request, obj: AllFeaturesModel) -> bool:
        user = get_user_by_session(self.session_maker, request)

        return user.is_superadmin

    async def check_can_create(self, request: Request, obj: AllFeaturesModel) -> bool:
        return True


class NonCreatableAllFeaturesAdmin(
    AllFeaturesAdmin, model=NonCreatableAllFeaturesModel
):
    name = "NonCreatable All Features"
    name_plural = "NonCreatable All Features"
    can_create = False
    list_template = "sqladmin/non_creatable_all_features_list.html"


class NonDeletableAllFeaturesAdmin(
    AllFeaturesAdmin, model=NonDeletableAllFeaturesModel
):
    name = "NonDeletable All Features"
    name_plural = "NonDeletable All Features"
    can_delete = False
    list_template = "sqladmin/non_deletable_all_features_list.html"


class NonEditableAllFeaturesAdmin(AllFeaturesAdmin, model=NonEditableAllFeaturesModel):
    name = "NonEditable All Features"
    name_plural = "NonEditable All Features"
    can_edit = False
    list_template = "sqladmin/non_editable_all_features_list.html"


class NonExportableAllFeaturesAdmin(
    AllFeaturesAdmin, model=NonExportableAllFeaturesModel
):
    name = "NonExportable All Features"
    name_plural = "NonExportable All Features"
    can_export = False
    list_template = "sqladmin/non_exportable_all_features_list.html"


class NonViewableAllFeaturesAdmin(AllFeaturesAdmin, model=NonViewableAllFeaturesModel):
    name = "NonViewable All Features"
    name_plural = "NonViewable All Features"
    can_view_details = False
    can_edit = False
    list_template = "sqladmin/non_viewable_all_features_list.html"
