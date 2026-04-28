from collections import defaultdict
from decimal import Decimal

from fastapi import Request
from fastapi.responses import JSONResponse
from sqladmin import BaseView, expose
from sqlalchemy import String, case, func, select
from sqlalchemy.orm import Session

from db import AllFeaturesModel


class GraphStatsView(BaseView):
    name = "Graph Statistics"
    category = "Reports"
    icon = "fa-solid fa-chart-line"

    # ------------------------------------------------------------------ #
    #  Dashboard page                                                      #
    # ------------------------------------------------------------------ #

    @expose("/report/graph_stats", identity="graph_stats", methods=["GET"])
    async def graph_stats_page(self, request: Request):
        return await self.templates.TemplateResponse(
            request, "sqladmin/graph_view.html", {}
        )

    # ------------------------------------------------------------------ #
    #  JSON stats endpoint consumed by the dashboard                      #
    # ------------------------------------------------------------------ #

    @expose("/report/all_features_stats", methods=["GET"])
    async def all_features_stats(self, request: Request):
        # Grab the async session from the admin's engine
        with self._admin_ref.session_maker() as session:
            # ── 1. Totals & aggregates ───────────────────────────────── #
            totals = (
                session.execute(
                    select(
                        func.count().label("total"),
                        func.sum(
                            case((AllFeaturesModel.is_active.is_(True), 1), else_=0)
                        ).label("active_count"),
                        func.avg(AllFeaturesModel.float_value).label("avg_float"),
                        func.avg(AllFeaturesModel.int_value).label("avg_int"),
                    )
                )
            ).one()

            # ── 2. Count by `type` (bar chart) ───────────────────────── #
            by_type_rows = (
                session.execute(
                    select(AllFeaturesModel.type, func.count().label("count"))
                    .group_by(AllFeaturesModel.type)
                    .order_by(func.count().desc())
                )
            ).all()

            # ── 3. Count by `enum_type` (pie chart) ──────────────────── #
            by_enum_rows = (
                session.execute(
                    select(
                        AllFeaturesModel.enum_type.cast(String).label("enum_type"),
                        func.count().label("count"),
                    )
                    .group_by(AllFeaturesModel.enum_type)
                    .order_by(func.count().desc())
                )
            ).all()

            # ── 4. Float value histogram (10 equal-width buckets) ────── #
            # Works on PostgreSQL / SQLite with minor dialect differences.
            min_max = (
                session.execute(
                    select(
                        func.min(AllFeaturesModel.float_value).label("min_v"),
                        func.max(AllFeaturesModel.float_value).label("max_v"),
                    )
                )
            ).one()

            float_buckets = await _float_buckets(
                session, min_max.min_v, min_max.max_v, buckets=8
            )

            # ── 5. Records created over time (line chart, by month) ───── #
            over_time_rows = (
                session.execute(
                    select(
                        func.strftime("%Y-%m", AllFeaturesModel.created_at).label(
                            "date"
                        ),
                        func.count().label("count"),
                    )
                    .group_by("date")
                    .order_by("date")
                )
            ).all()
            # For PostgreSQL swap strftime with:
            # func.to_char(AllFeaturesModel.created_at, "YYYY-MM")

        return JSONResponse(
            {
                "total": totals.total or 0,
                "active_count": totals.active_count or 0,
                "avg_float_value": float(totals.avg_float or 0),
                "avg_int_value": float(totals.avg_int or 0),
                "by_type": [
                    {"type": r.type or "—", "count": r.count} for r in by_type_rows
                ],
                "by_enum": [
                    {"enum_type": r.enum_type or "—", "count": r.count}
                    for r in by_enum_rows
                ],
                "float_buckets": float_buckets,
                "over_time": [
                    {"date": r.date, "count": r.count} for r in over_time_rows
                ],
            }
        )


# ------------------------------------------------------------------ #
#  Helper: build histogram buckets in Python (DB-agnostic)           #
# ------------------------------------------------------------------ #


async def _float_buckets(
    session: Session,
    min_v: Decimal | None,
    max_v: Decimal | None,
    buckets: int = 8,
) -> list[dict]:
    if min_v is None or max_v is None or min_v == max_v:
        return []

    step = (float(max_v) - float(min_v)) / buckets
    all_values = (session.execute(select(AllFeaturesModel.float_value))).scalars().all()

    counts = defaultdict(int)
    edges = [float(min_v) + i * step for i in range(buckets + 1)]

    for v in all_values:
        fv = float(v)
        for i in range(buckets):
            if edges[i] <= fv < edges[i + 1] or (i == buckets - 1 and fv == edges[-1]):
                label = f"{edges[i]:.1f}–{edges[i + 1]:.1f}"
                counts[label] += 1
                break

    return [
        {
            "bucket": f"{edges[i]:.1f}–{edges[i + 1]:.1f}",
            "count": counts[f"{edges[i]:.1f}–{edges[i + 1]:.1f}"],
        }
        for i in range(buckets)
    ]
