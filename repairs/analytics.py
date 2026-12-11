"""Pandas арқылы автосервис жөндеулерін талдау (Django-ға тәуелсіз)."""
import pandas as pd
from .constants import SERVICE_TYPE_CHOICES, STATUS_CHOICES

SERVICE_LABELS = dict(SERVICE_TYPE_CHOICES) if isinstance(SERVICE_TYPE_CHOICES, (list, tuple)) else SERVICE_TYPE_CHOICES
STATUS_LABELS = dict(STATUS_CHOICES) if isinstance(STATUS_CHOICES, (list, tuple)) else STATUS_CHOICES

WEEKDAY_NAMES = {
    0: "Дүйсенбі",
    1: "Сейсенбі",
    2: "Сәрсенбі",
    3: "Бейсенбі",
    4: "Жұма",
    5: "Сенбі",
    6: "Жексенбі",
}


def summary(df):
    """Басты көрсеткіштер (KPI)."""
    if df.empty:
        return {"total": 0, "revenue": 0.0, "avg_hours": 0.0, "in_progress": 0, "unique_cars": 0}

    df["cost"] = pd.to_numeric(df["cost"], errors="coerce").fillna(0)
    df["hours"] = pd.to_numeric(df["hours"], errors="coerce").fillna(0)
    valid_rev = df[df["status"] != "CANCELLED"]["cost"].sum() if "status" in df.columns else df["cost"].sum()
    return {
        "total": int(len(df)),
        "revenue": round(float(valid_rev), 1),
        "avg_hours": round(float(df["hours"].mean()), 1),
        "in_progress": int((df["status"] == "IN_PROGRESS").sum()) if "status" in df.columns else 0,
        "unique_cars": int(df["car_code"].nunique()) if "car_code" in df.columns else 0,
    }


def _count_by(df, column, labels):
    """Баған бойынша топтап санау."""
    if df.empty or column not in df.columns:
        return pd.DataFrame(columns=[column, "label", "count", "share"])
    counts = df.groupby(column).size().reindex(list(labels.keys()), fill_value=0)
    out = counts.rename("count").rename_axis(column).reset_index()
    out["label"] = out[column].map(labels).fillna(out[column])
    total = int(out["count"].sum())
    out["share"] = (out["count"] / total * 100).round(1) if total else 0.0
    return out[[column, "label", "count", "share"]]


def revenue_by_service(df):
    """Қызмет түрі бойынша жөндеу саны мен жалпы түсім."""
    cols = ["service_type", "label", "count", "total_cost", "avg_hours", "share"]
    if df.empty or "service_type" not in df.columns:
        return pd.DataFrame(columns=cols)

    work = df.copy()
    work["cost"] = pd.to_numeric(work["cost"], errors="coerce").fillna(0)
    work["hours"] = pd.to_numeric(work["hours"], errors="coerce").fillna(0)
    if "status" in work.columns:
        work = work[work["status"] != "CANCELLED"]

    if work.empty:
        return pd.DataFrame(columns=cols)

    grouped = (
        work.groupby("service_type")
        .agg(
            count=("id", "size"),
            total_cost=("cost", "sum"),
            avg_hours=("hours", "mean"),
        )
        .reindex(list(SERVICE_LABELS.keys()), fill_value=0)
        .reset_index()
    )
    grouped["label"] = grouped["service_type"].map(SERVICE_LABELS).fillna(grouped["service_type"])
    grouped["avg_hours"] = grouped["avg_hours"].round(1)
    total_rev = float(grouped["total_cost"].sum())
    grouped["share"] = (grouped["total_cost"] / total_rev * 100).round(1) if total_rev else 0.0
    return grouped.sort_values("total_cost", ascending=False)[cols].reset_index(drop=True)


def by_status(df):
    """Жөндеу мәртебелері бойынша үлес."""
    return _count_by(df, "status", STATUS_LABELS)


def by_weekday(df):
    """Апта күні бойынша автосервис жүктемесі."""
    cols = ["weekday_num", "weekday", "count", "total_hours"]
    if df.empty or "accepted_at" not in df.columns:
        return pd.DataFrame(columns=cols)

    work = df.copy()
    work["hours"] = pd.to_numeric(work["hours"], errors="coerce").fillna(0)
    work["weekday_num"] = pd.to_datetime(work["accepted_at"]).dt.dayofweek

    grouped = (
        work.groupby("weekday_num")
        .agg(count=("id", "size"), total_hours=("hours", "sum"))
        .reindex(range(7), fill_value=0)
        .reset_index()
    )
    grouped["weekday"] = grouped["weekday_num"].map(WEEKDAY_NAMES)
    grouped["total_hours"] = grouped["total_hours"].round(1)
    return grouped[cols]


def long_repairs(df, min_hours=8.0, n=10):
    """Ұзақ жөндеулер тізімі (min_hours сағаттан асқан жұмыстар)."""
    cols = ["car_code", "service_label", "status_label", "hours", "cost", "accepted_str"]
    if df.empty or "hours" not in df.columns:
        return pd.DataFrame(columns=cols)

    work = df.copy()
    work["hours"] = pd.to_numeric(work["hours"], errors="coerce").fillna(0)
    work["cost"] = pd.to_numeric(work["cost"], errors="coerce").fillna(0)
    sub = work[work["hours"] >= min_hours].copy()
    if sub.empty:
        return pd.DataFrame(columns=cols)

    sub["service_label"] = sub["service_type"].map(SERVICE_LABELS).fillna(sub["service_type"]) if "service_type" in sub.columns else "—"
    sub["status_label"] = sub["status"].map(STATUS_LABELS).fillna(sub["status"]) if "status" in sub.columns else "—"
    sub["accepted_str"] = pd.to_datetime(sub["accepted_at"]).dt.strftime("%Y-%m-%d %H:%M") if "accepted_at" in sub.columns else "—"
    return sub.sort_values(by=["hours", "cost"], ascending=False)[cols].head(n).reset_index(drop=True)


def to_table(df, headers=None):
    """DataFrame-ді HTML кестесіне айналдыру."""
    if headers and not df.empty:
        df = df[list(headers.keys())].rename(columns=headers)
    return df.to_html(classes="table", index=False, border=0, na_rep="—")