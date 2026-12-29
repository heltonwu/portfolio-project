import requests
import pandas as pd
from datetime import timedelta
from dateutil.relativedelta import relativedelta

SERIES_CODES = {
    'CDI': 12,
    'Selic (Tesouro Selic)': 11,
}

def get_daily_rate_series(code, start_date, end_date):
    '''
    Fetch a daily rate series (% per day) from BCB SGS
    '''

    frames = []
    chunk_start = start_date

    while chunk_start <= end_date:
        chunk_end = min(chunk_start + relativedelta(years=10) - timedelta(days=1), end_date)
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados'
        params = {
            'formato': 'json',
            'dataInicial': chunk_start.strftime('%d/%m/%Y'),
            'dataFinal': chunk_end.strftime('%d/%m/%Y'),
        }
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        if data:
            frames.append(pd.DataFrame(data))
        chunk_start = chunk_end + timedelta(days=1)

    if not frames:
        raise ValueError('Nenhum dado de taxa encontrado para o período.')

    df = pd.concat(frames)
    df['data'] = pd.to_datetime(df['data'], format='%d/%m/%Y')
    df['valor'] = df['valor'].astype(float) / 100
    return df.set_index('data')['valor']


def get_risk_free_annual_rate(name, start_date, end_date):
    '''
    Annualized (252 business days) compounded rate over the period
    '''
    daily = get_daily_rate_series(SERIES_CODES[name], start_date, end_date)
    cumulative = (1 + daily).prod()
    return cumulative ** (252 / len(daily)) - 1