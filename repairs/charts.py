import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Серверде графикалық интерфейссіз сурет салу үшін
import matplotlib.pyplot as plt
from .constants import SERVICE_TYPE_LABELS, STATUS_LABELS

WEEKDAY_NAMES = {
    0: 'Дүйсенбі',
    1: 'Сейсенбі',
    2: 'Сәрсенбі',
    3: 'Бейсенбі',
    4: 'Жұма',
    5: 'Сенбі',
    6: 'Жексенбі',
}


def build_all(df, output_dir):
    """
    Pandas DataFrame негізінде 4 түрлі график салып, PNG форматында сақтайды.
    """
    os.makedirs(output_dir, exist_ok=True)
    files = {}

    if df.empty:
        return files

    # 1. Қызмет түрі бойынша жалпы түсім (Bar Chart)
    plt.figure(figsize=(6, 4))
    work = df[df['status'] != 'CANCELLED'].copy() if 'status' in df.columns else df.copy()
    work['cost'] = pd.to_numeric(work['cost'], errors='coerce').fillna(0)
    work['srv_name'] = work['service_type'].map(SERVICE_TYPE_LABELS).fillna(work['service_type'])
    rev_data = work.groupby('srv_name')['cost'].sum().sort_values()
    rev_data.plot(kind='bar', color='#4e73df')
    plt.title('Қызмет түрі бойынша түсім (₸)')
    plt.xlabel('Қызмет түрі')
    plt.ylabel('Түсім (₸)')
    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    rev_path = os.path.join(output_dir, 'revenue_by_service.png')
    plt.savefig(rev_path)
    plt.close()
    files['by_service'] = 'revenue_by_service.png'

    # 2. Апта күні бойынша жүктеме (Bar Chart)
    plt.figure(figsize=(6, 4))
    weekdays = pd.to_datetime(df['accepted_at']).dt.dayofweek.value_counts().reindex(range(7), fill_value=0)
    weekdays.index = [WEEKDAY_NAMES[i] for i in weekdays.index]
    weekdays.plot(kind='bar', color='#1cc88a')
    plt.title('Апта күні бойынша жүктеме')
    plt.xlabel('Апта күні')
    plt.ylabel('Қабылданған көлік саны')
    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    week_path = os.path.join(output_dir, 'load_by_weekday.png')
    plt.savefig(week_path)
    plt.close()
    files['by_weekday'] = 'load_by_weekday.png'

    # 3. Жөндеу мәртебелерінің үлесі (Pie Chart)
    plt.figure(figsize=(6, 4))
    status_series = df['status'].map(STATUS_LABELS).fillna(df['status']).value_counts()
    status_series.plot(kind='pie', autopct='%1.1f%%', startangle=90)
    plt.title('Жөндеу мәртебелерінің үлесі')
    plt.ylabel('')
    plt.tight_layout()
    status_path = os.path.join(output_dir, 'status_share.png')
    plt.savefig(status_path)
    plt.close()
    files['status_share'] = 'status_share.png'

    # 4. Ең ұзақ жөндеулер ТОП-5 (Horizontal Bar Chart)
    plt.figure(figsize=(6, 4))
    df_hours = df.copy()
    df_hours['hours'] = pd.to_numeric(df_hours['hours'], errors='coerce').fillna(0)
    top5 = df_hours.nlargest(5, 'hours').set_index('car_code')['hours'].sort_values()
    top5.plot(kind='barh', color='#f6c23e')
    plt.title('Ең ұзақ жөндеулер (ТОП-5, сағат)')
    plt.xlabel('Жұмсалған уақыт (сағ)')
    plt.ylabel('Көлік коды')
    plt.tight_layout()
    long_path = os.path.join(output_dir, 'long_repairs.png')
    plt.savefig(long_path)
    plt.close()
    files['long_repairs'] = 'long_repairs.png'

    return files