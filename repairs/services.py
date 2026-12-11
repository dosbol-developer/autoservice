"""Дерекқор мен Pandas DataFrame арасындағы дерек алмасу сервисі."""
import pandas as pd
from .models import Repair
from .constants import SERVICE_TYPE_LABELS, STATUS_LABELS


def get_repairs_dataframe() -> pd.DataFrame:
    """Дерекқордағы барлық жөндеу жазбаларын алып, талдауға дайын Pandas DataFrame қайтарады."""
    qs = Repair.objects.all().values(
        "id", "car_code", "service_type", "status", "accepted_at", "hours", "cost", "is_reviewed"
    )
    df = pd.DataFrame(list(qs))
    if df.empty:
        return pd.DataFrame(
            columns=["id", "car_code", "service_type", "service_label", "status", "status_label", "accepted_at", "hours", "cost", "is_reviewed"]
        )
    df["cost"] = pd.to_numeric(df["cost"], errors="coerce").fillna(0.0)
    df["hours"] = pd.to_numeric(df["hours"], errors="coerce").fillna(0.0)
    df["service_label"] = df["service_type"].map(SERVICE_TYPE_LABELS).fillna(df["service_type"])
    df["status_label"] = df["status"].map(STATUS_LABELS).fillna(df["status"])
    return df


def import_repairs_df(df: pd.DataFrame) -> int:
    """Тазартылған DataFrame жолдарын дерекқорға (Repair моделіне) жаппай сақтап, санын қайтарады."""
    if df.empty:
        return 0
    objs = [
        Repair(
            car_code=row["car_code"],
            service_type=row["service_type"],
            status=row["status"],
            accepted_at=row["accepted_at"],
            hours=float(row["hours"]),
            cost=row["cost"],
        )
        for _, row in df.iterrows()
    ]
    Repair.objects.bulk_create(objs)
    return len(objs)