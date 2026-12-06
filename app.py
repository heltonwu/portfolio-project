import streamlit as st
import plotly.express as px
from datetime import date
from dateutil.relativedelta import relativedelta
from src.data.yfinance_data import get_stock_history, get_closing_prices, get_trading_volume
from src.calculations.returns import calculate_returns, calculate_average_return, calculate_cumulative_return, calculate_total_return
from src.calculations.risk import calculate_variance, calculate_standard_deviation

st.set_page_config(
    page_title='Projeto de finanças',
    layout='wide'
)

st.title('Projeto de finanças')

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

    st.divider()

    st.subheader('3. Configurações')

    col3, col4 = st.columns(2)

    with col3:
        interval_type = st.selectbox(
            'Selecione o tipo de intervalo: ',
            options=['Dia', 'Semana', 'Mês']
        )

    with col4:
        interval_number = st.number_input(
            'Frequência',
            min_value=1,
            value=1,
            step=1
        )

    tickers = [
        ticker.strip().upper() + '.SA'
        for ticker in tickers_input.split(',')
        if ticker.strip()
    ]

    intervals = {
        'Dia': 'd',
        'Semana': 'wk',
        'Mês': 'mo'
    }

    interval = str(interval_number) + intervals[interval_type]

    st.divider()

    if st.button('Analisar carteira', type='primary'):
        if not tickers:
            st.warning('Digite pelo menos um ticker.')
        elif start_date >= end_date:
            st.error('A data inicial deve ser anterior à data final.')
        else:
            data = get_stock_history(tickers, start_date, end_date, interval)
            if data.empty:
                st.error('Nenhum dado encontrado para os ativos selecionados')
            else:
                st.success('Dados carregados!')
                st.markdown('### Tabela dos dados')
                st.dataframe(data)

                prices = data['Close']
                returns = calculate_returns(prices)
                returns = returns.dropna()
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

    return

def main():
    run_analysis()



    return

if __name__ == '__main__':
    main()