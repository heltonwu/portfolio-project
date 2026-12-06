import yfinance as yf

def get_stock_history(tickers, start_date, end_date, interval):
    '''
    Download historical market data from Yahoo Finance
    '''
    data = yf.download(
        tickers=tickers,
        start=start_date,
        end=end_date,
        interval=interval,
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