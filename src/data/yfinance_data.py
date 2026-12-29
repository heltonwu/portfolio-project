import yfinance as yf
from datetime import timedelta

def get_stock_history(tickers, start_date, end_date):
    '''
    Download historical market data from Yahoo Finance
    '''
    data = yf.download(
        tickers=tickers,
        start=start_date,
        end=end_date + timedelta(days=1),
        interval='1d',
        auto_adjust=True
    )
    return data


def get_closing_prices(data):
    '''
    Extract adjusted closing prices
    '''
    return data['Close']


def get_trading_volume(data):
    '''
    Extract trading volume
    '''
    return data['Volume']