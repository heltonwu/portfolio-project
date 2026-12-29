import numpy as np
import pandas as pd
from scipy.optimize import minimize

def calculate_portfolio_return(weights, average_returns):
    '''
    Calculate the expected return of a portfolio
    '''
    return np.dot(weights, average_returns)


def calculate_portfolio_variance(weights, covariance):
    '''
    Calculate the variance of a portfolio
    '''
    return np.dot(weights.T, np.dot(covariance, weights))


def calculate_portfolio_std(variance):
    '''
    Calculate the standard deviation of a portfolio
    '''
    return variance ** 0.5


def generate_portfolios(number_of_assets, number_of_portfolios):
    '''
    Generate random portfolios weights
    '''
    portfolios = []
    for _ in range(number_of_portfolios):
        weights = np.random.random(number_of_assets)
        weights = weights / np.sum(weights)
        portfolios.append(weights)

    return portfolios


def simulate_portfolios(portfolios, average_returns, covariance):
    '''
    Simulate portfolios and calculate their returns and risks
    '''

    average_returns = average_returns.loc[covariance.index]
    covariance = covariance.loc[covariance.index, covariance.index]

    results = []

    for weights in portfolios:
        portfolio_return = calculate_portfolio_return(weights, average_returns)
        portfolio_variance = calculate_portfolio_variance(weights, covariance)
        portfolio_std = calculate_portfolio_std(portfolio_variance)

        results.append({
            'Return': portfolio_return,
            'Variance': portfolio_variance,
            'Standard deviation': portfolio_std,
            'Weights': weights
        })

    return pd.DataFrame(results)


def optimize_portfolio(average_returns, covariance):
    '''
    Optimize the portfolio to find the minimum variance
    '''
    average_returns = average_returns.loc[covariance.index]
    covariance = covariance.loc[covariance.index, covariance.index]
    number_of_assets = len(covariance.index)
    initial_weights = np.ones(number_of_assets) / number_of_assets
    constraints = [
        {'type': 'eq', 'fun': lambda weights: np.sum(weights) - 1}
    ]
    bounds = tuple((0, 1) for _ in range(number_of_assets))

    scale = 1e4
    cov_values = covariance.values

    result = minimize(
        lambda weights: calculate_portfolio_variance(weights, cov_values) * scale,
        initial_weights,
        method='SLSQP',
        bounds=bounds,
        constraints=constraints,
        options={'ftol': 1e-9, 'maxiter': 1000}
    )

    if not result.success:
        raise ValueError(result.message)

    weights = pd.Series(
        result.x,
        index=covariance.index,
        name='Weight'
    )

    portfolio_return = calculate_portfolio_return(weights, average_returns)
    portfolio_variance = calculate_portfolio_variance(weights, covariance)
    portfolio_std = calculate_portfolio_std(portfolio_variance)

    return {
        'Return': portfolio_return,
        'Variance': portfolio_variance,
        'Standard deviation': portfolio_std,
        'Weights': weights
    }


def generate_target_returns(minimum_return, maximum_return, number_of_points):
    '''
    Generate target returns for the efficient frontier
    '''
    return np.linspace(
        minimum_return,
        maximum_return, 
        number_of_points
    )


def optimize_portfolio_for_target_return(average_returns, covariance, target_return):
    '''
    Optimize the portfolio for a specific target return
    '''
    average_returns = average_returns.loc[covariance.index]
    covariance = covariance.loc[covariance.index, covariance.index]
    number_of_assets = len(covariance.index)
    initial_weights = np.ones(number_of_assets) / number_of_assets

    scale = 1e4
    cov_values = covariance.values
    returns_values = average_returns.values

    constraints = [
        {'type': 'eq', 'fun': lambda weights: np.sum(weights) - 1},
        {'type': 'eq', 'fun': lambda weights: (np.dot(weights, returns_values) - target_return) * scale}
    ]

    bounds = tuple((0, 1) for _ in range(number_of_assets))

    result = minimize(
        lambda weights: calculate_portfolio_variance(weights, cov_values) * scale,
        initial_weights,
        method='SLSQP',
        bounds=bounds,
        constraints=constraints,
        options={'ftol': 1e-9, 'maxiter': 1000}
    )
    if not result.success:
        raise ValueError(result.message)

    weights = pd.Series(
        result.x,
        index=covariance.index,
        name='Weight'
    )

    portfolio_return = calculate_portfolio_return(weights, average_returns)
    portfolio_variance = calculate_portfolio_variance(weights, covariance)
    portfolio_std = calculate_portfolio_std(portfolio_variance)

    return {
        'Return': portfolio_return,
        'Variance': portfolio_variance,
        'Standard deviation': portfolio_std,
        'Weights': weights
    }


def calculate_efficient_frontier(average_returns, covariance, number_of_points):
    '''
    Calculate the efficient frontier
    '''
    average_returns = average_returns.loc[covariance.index]
    minimum_variance = optimize_portfolio(average_returns, covariance)

    minimum_return = minimum_variance['Return']
    maximum_return = average_returns.max()
    return_range = maximum_return - minimum_return

    if return_range <= 1e-12:
        return pd.DataFrame([minimum_variance])

    upper = maximum_return - 0.01 * return_range
    target_returns = generate_target_returns(minimum_return, upper, number_of_points)

    portfolios = [minimum_variance]

    for target_return in target_returns[1:]:
        try:
            portfolio = optimize_portfolio_for_target_return(average_returns, covariance, target_return)
        except ValueError:
            continue
        portfolios.append(portfolio)

    return pd.DataFrame(portfolios)


def calculate_sharpe_ratio(portfolio_return, portfolio_std, risk_free_rate):
    '''
    Calculate the Sharpe ratio of a portfolio
    '''
    return (portfolio_return - risk_free_rate) / portfolio_std


def optimize_max_sharpe_portfolio(average_returns, covariance, risk_free_rate):
    '''
    Optimize the portfolio to find the maximum Sharpe ratio
    '''
    average_returns = average_returns.loc[covariance.index]
    covariance = covariance.loc[covariance.index, covariance.index]
    number_of_assets = len(covariance.index)
    initial_weights = np.ones(number_of_assets) / number_of_assets

    cov_values = covariance.values
    returns_values = average_returns.values

    def negative_sharpe(weights):
        portfolio_return = np.dot(weights, returns_values)
        portfolio_std = np.sqrt(np.dot(weights, np.dot(cov_values, weights)))
        return -(portfolio_return - risk_free_rate) / portfolio_std

    constraints = [
        {'type': 'eq', 'fun': lambda weights: np.sum(weights) - 1}
    ]

    bounds = tuple((0, 1) for _ in range(number_of_assets))

    result = minimize(
        negative_sharpe,
        initial_weights,
        method='SLSQP',
        bounds=bounds,
        constraints=constraints,
        options={'ftol': 1e-9, 'maxiter': 1000}
    ) 

    if not result.success:
        raise ValueError(result.message)

    weights = pd.Series(result.x, index=covariance.index, name='Weight')

    portfolio_return = calculate_portfolio_return(weights, average_returns)
    portfolio_variance = calculate_portfolio_variance(weights, covariance)
    portfolio_std = calculate_portfolio_std(portfolio_variance)

    return {
        'Return': portfolio_return,
        'Variance': portfolio_variance,
        'Standard deviation': portfolio_std,
        'Sharpe': calculate_sharpe_ratio(portfolio_return, portfolio_std, risk_free_rate),
        'Weights': weights
    }