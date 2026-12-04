import yfinance as yf

def get_stock_history(tickers, period, interval):
    data = yf.download(
        tickers=tickers,
        period=period,
        interval=interval,
        auto_adjust=True
    )

    return data

data = get_stock_history(['ITUB4.SA', 'ABEV3.SA', 'VALE3.SA'], '5y', '1d')
print(data.columns.tolist())