import yfinance as yf

def get_stock_history(tickers, period, interval):
    data = yf.download(
        tickers=tickers,
        period=period,
        interval=interval,
        auto_adjust=True
    )
    return data


def get_closing_prices(data):
    return data['Close']


def get_trading_volume(data):
    return data['Volume']