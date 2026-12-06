def calculate_variance(returns):
    '''
    Calculate the historical variance for each asset's returns
    '''
    return returns.var()


def calculate_standard_deviation(variance):
    '''
    Calculate the standard deviation for each asset
    '''
    return variance ** 0.5


def calculate_mdd(returns):
    '''
    Calculate the maximum drawdown for each asset
    '''
    cumulative_returns = (1 + returns).cumprod()
    peak = cumulative_returns.cummax()
    drawdown = (cumulative_returns / peak) - 1
    mdd = drawdown.min()
    return mdd