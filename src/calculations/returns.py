def calculate_returns(prices):
    return prices.pct_change()


def calculate_average_return(returns):
    return returns.mean()


def calculate_cumulative_return(returns):
    cumulative_returns = (1 + returns).cumprod() - 1
    return cumulative_returns


def calculate_total_return(returns):
    return (1 + returns).prod() - 1