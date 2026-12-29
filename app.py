import streamlit as st
import plotly.express as px
from datetime import date
from dateutil.relativedelta import relativedelta
from src.data.yfinance_data import get_stock_history
from src.calculations.returns import calculate_returns, calculate_average_return
from src.calculations.risk import calculate_variance, calculate_standard_deviation, calculate_covariance, calculate_correlation
from src.models.markowitz import generate_portfolios, simulate_portfolios, optimize_portfolio, calculate_efficient_frontier, calculate_sharpe_ratio, optimize_max_sharpe_portfolio
from src.data.bcb_data import get_risk_free_annual_rate, SERIES_CODES

PERIODS_PER_YEAR = 252

st.set_page_config(
    page_title='Projeto de finanças',
    layout='wide'
)

st.title('Projeto de finanças')

if 'average_returns' not in st.session_state:
    st.session_state.average_returns = None

if 'covariance' not in st.session_state:
    st.session_state.covariance = None

if 'tickers' not in st.session_state:
    st.session_state.tickers = None

if 'start_date' not in st.session_state:
    st.session_state.start_date = None

if 'end_date' not in st.session_state:
    st.session_state.end_date = None

@st.cache_data(show_spinner='Buscando taxa livre de risco...')
def load_risk_free_rate(name, start_date, end_date):
    return get_risk_free_annual_rate(name, start_date, end_date)


def run_analysis():

    st.subheader('1. Seleção dos ativos')

    tickers_input = st.text_input(
        'Digite as ações desejadas para a análise (separadas por vírgulas)', 
        placeholder="Ex: ITUB4, VALE3, PETR4"
    )

    st.divider()

    st.subheader('2. Período de análise')

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            'Selecione a data de início',
            value=date.today() - relativedelta(years=5),
            min_value=date(2000,1,1),
            format='DD/MM/YYYY'
        )

    with col2:
        end_date = st.date_input(
            'Selecione a data de fim: ',
            max_value=date.today(),
            format='DD/MM/YYYY'
        )

    tickers = [
        ticker.strip().upper() + '.SA'
        for ticker in tickers_input.split(',')
        if ticker.strip()
    ]

    st.divider()

    if st.button('Analisar carteira', type='primary'):
        if not tickers:
            st.warning('Digite pelo menos um ticker.')
        elif start_date >= end_date:
            st.error('A data inicial deve ser anterior à data final.')
        else:
            data = get_stock_history(tickers, start_date, end_date)
            if data.empty:
                st.error('Nenhum dado encontrado para os ativos selecionados')
            else:
                st.success('Dados carregados!')
                st.markdown('### Tabela dos dados')
                st.dataframe(data)

                prices = data['Close']
                prices = prices.dropna(axis=1, how='all')

                removed = [ticker for ticker in tickers if ticker not in prices.columns]
                if removed:
                    st.warning(f"Sem dados para: {', '.join(removed)}. Esses ativos foram removidos.")

                missing = prices.isna().mean()
                too_missing = missing[missing > 0.05]
                if not too_missing.empty:
                    st.warning('Mais de 5% de preços ausentes em: ' + ', '.join(too_missing.index))

                if prices.shape[1] < 2:
                    st.error('É necessário pelo menos dois ativos com dados válidos')
                    st.stop()

                

                returns = calculate_returns(prices)
                returns = returns.dropna()

                if len(returns) < 30:
                    st.error('Poucas observações no período. Aumente o intervalo de datas.')
                    st.stop()

                st.markdown('### Tabela dos retornos')
                st.dataframe(returns)

                average_returns = calculate_average_return(returns)
                average_returns = average_returns.sort_values(ascending=False)
                st.markdown('### Tabela dos retornos médios')
                st.dataframe(average_returns)
                fig = px.bar(
                    x=average_returns.index,
                    y=average_returns.values,
                    labels={
                        'x': 'Ações',
                        'y': 'Retornos médios'
                    },
                    title='Retornos médios por ação em %'
                )
                fig.update_layout(
                    yaxis={'tickformat': '.2%'}
                )
                st.plotly_chart(fig, use_container_width=True)


                variance = calculate_variance(returns)
                variance = variance.sort_values(ascending=False)
                st.markdown('### Tabela das variâncias das ações')
                st.dataframe(variance)
                fig = px.bar(
                    x=variance.index,
                    y=variance.values,
                    labels={
                        'x': 'Ações',
                        'y': 'Variância'
                    },
                    title='Variâncias por ação'
                )
                st.plotly_chart(fig, use_container_width=True)


                std = calculate_standard_deviation(variance)
                std = std.sort_values(ascending=False)
                st.markdown('### Tabela dos desvios padrão')
                st.dataframe(std)
                fig = px.bar(
                    x=std.index,
                    y=std.values,
                    labels={
                        'x': 'Ações',
                        'y': 'Desvio padrão'
                    },
                title='Desvios padrão por ação em %'
                )
                fig.update_layout(
                    yaxis={'tickformat': '.2%'}
                )
                st.plotly_chart(fig, use_container_width=True)

                st.divider()

                covariance = calculate_covariance(returns)

                if covariance.isna().any().any():
                    st.error('A matriz de covariância contém valores ausentes. Verifique os dados.')
                    st.stop()

                st.markdown('### Matriz de covariâncias')
                st.dataframe(covariance)

                st.divider()

                correlation = calculate_correlation(returns)
                st.markdown('### Matriz de correlação')
                st.dataframe(correlation)

                st.divider()

                st.session_state.average_returns = average_returns
                st.session_state.covariance = covariance
                st.session_state.tickers = list(prices.columns)
                st.session_state.start_date = start_date
                st.session_state.end_date = end_date

    return

def run_models(average_returns, covariance):
    tab1, tab2 = st.tabs(['Markowitz', 'Modelo de Índice Único'], width='stretch')

    with tab1:
        st.subheader('Modelo de Markowitz')
        number_of_portfolios = st.number_input(
            'Digite o número de carteiras para gerar: ',
            min_value=100,
            max_value=10000,
            value=1000,
            step=100
        )

        rf_source = st.selectbox(
            'Taxa livre de risco',
            options=list(SERIES_CODES.keys()) + ['Manual']
        )

        if rf_source == 'Manual':
            annual_rf = st.number_input('Taxa livre de risco anual (%)', min_value=0.0, value=10.0, step=0.25) / 100
        else:
            try:
                annual_rf = load_risk_free_rate(rf_source, st.session_state.start_date, st.session_state.end_date)
            except Exception as error:
                st.error(f'Não foi possível buscar a taxa {error}')
                st.stop()

        periods_per_year = PERIODS_PER_YEAR
        risk_free_rate = (1 + annual_rf) ** (1 / periods_per_year) - 1
        st.caption(f'Taxa anual no período: {annual_rf:.2%} | taxa diária: {risk_free_rate:.4%}')

        if st.button('Executar o modelo de Markowitz', type='primary'):
            portfolios = generate_portfolios(len(covariance.index), number_of_portfolios)
            portfolio_results = simulate_portfolios(portfolios, average_returns, covariance)
            optimized_portfolio = optimize_portfolio(average_returns, covariance)
            efficient_frontier = calculate_efficient_frontier(average_returns, covariance, 50)
            if len(efficient_frontier) < 50:
                st.warning(f'{50 - len(efficient_frontier)} ponto(s) da fronteira não convergiram e foram ignorados.')
                
            gmv_sharpe = calculate_sharpe_ratio(optimized_portfolio['Return'], optimized_portfolio['Standard deviation'], risk_free_rate)
            max_sharpe = optimize_max_sharpe_portfolio(average_returns, covariance, risk_free_rate)
            sharpe_annual_gmv = gmv_sharpe * periods_per_year ** 0.5
            sharpe_annual_max = max_sharpe['Sharpe'] * periods_per_year ** 0.5

            st.subheader('Simulação de carteiras')

            fig = px.scatter(
                portfolio_results,
                x='Standard deviation',
                y='Return',
                hover_data=['Variance'],
                title='Risco vs Retorno'
            )

            fig.add_scatter(
                x=efficient_frontier['Standard deviation'],
                y=efficient_frontier['Return'],
                mode='lines',
                name='Fronteira Eficiente'
            )

            fig.add_scatter(
                x=[optimized_portfolio['Standard deviation']],
                y=[optimized_portfolio['Return']],
                mode='markers',
                marker=dict(size=14, symbol='star'),
                name='Carteira Otimizada de Variância Mínima'
            )

            fig.add_scatter(
                x=[max_sharpe['Standard deviation']],
                y=[max_sharpe['Return']],
                mode='markers',
                marker=dict(size=14, symbol='diamond'),
                name='Carteira de Máximo Sharpe'
            )

            max_std = portfolio_results['Standard deviation'].max()
            fig.add_scatter(
                x=[0, max_std],
                y=[risk_free_rate, risk_free_rate + max_sharpe['Sharpe'] * max_std],
                mode='lines',
                line=dict(dash='dash'),
                name='Linha do Mercado de Capitais'
            )

            fig.update_layout(
                xaxis_title='Risco (desvio padrão)',
                yaxis_title='Retorno esperado',
                xaxis_tickformat='.2%',
                yaxis_tickformat='.2%'
            )


            st.plotly_chart(fig, use_container_width=True)

            left, right = st.columns(2)

            with left:
                st.subheader('Carteira de Mínima Variância')
                m1, m2 = st.columns(2)
                m1.metric('Retorno esperado (diário)', f"{optimized_portfolio['Return']:.4%}")
                m2.metric('Risco - desvio padrão (diário)', f"{optimized_portfolio['Standard deviation']:.4%}")
                m3, m4 = st.columns(2)
                m3.metric('Índice de Sharpe (diário)', f"{gmv_sharpe:.4f}")
                m4.metric('Índice de Sharpe (anualizado)', f"{sharpe_annual_gmv:.2f}")
                st.dataframe(optimized_portfolio['Weights'], use_container_width=True)

            with right:
                st.subheader('Carteira de Máximo Sharpe')
                m5, m6 = st.columns(2)
                m5.metric('Retorno esperado (diário)', f"{max_sharpe['Return']:.4%}")
                m6.metric('Risco - desvio padrão (diário)', f"{max_sharpe['Standard deviation']:.4%}")
                m7, m8 = st.columns(2)
                m7.metric('Índice de Sharpe (diário)', f"{max_sharpe['Sharpe']:.4f}")
                m8.metric('Índice de Sharpe (anualizado)', f"{sharpe_annual_max:.2f}")
                st.dataframe(max_sharpe['Weights'], use_container_width=True)

            st.caption(
                'Retorno esperado, risco e Sharpe diário calculados com dados diários. '
                'Índice de Sharpe anualizado = Sharpe diário × raiz de 252, para facilitar comparações.'
            )

    with tab2:
        st.subheader('Modelo de Índice Único')

    return


def main():
    run_analysis()
    if (
        st.session_state.average_returns is not None
        and st.session_state.covariance is not None
        and st.session_state.start_date is not None
        and st.session_state.end_date is not None
    ):
        run_models(
            st.session_state.average_returns,
            st.session_state.covariance
        )

    return

if __name__ == '__main__':
    main()