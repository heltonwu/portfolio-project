import streamlit as st

def show_prices(prices):
    st.subheader('Tabela de preços')
    st.dataframe(prices)

def show_returns(returns):
    st.subheader('Tabela de retornos')
    st.dataframe(returns)

def show_variance(variance):
    st.subheader('Tabela da variância')
    st.dataframe(variance)

def show_std(std):
    st.subheader('Tabela de desvio padrão')
    st.dataframe(std)