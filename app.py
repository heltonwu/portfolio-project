import streamlit as st
from src.data.yfinance_data import get_stock_history

st.set_page_config(
    page_title='Projeto de finanças',
    layout='wide'
)

st.title('Projeto de finanças')

stocks_selected = st.multiselect(
    'Selecione as ações: ',
    ["PETR4.SA",  # Petrobras
    "VALE3.SA",  # Vale
    "ITUB4.SA",  # Itaú Unibanco
    "BBDC4.SA",  # Bradesco
    "BBAS3.SA",  # Banco do Brasil
    "ABEV3.SA",  # Ambev
    "WEGE3.SA",  # WEG
    "B3SA3.SA",  # B3
    "ITSA4.SA",  # Itaúsa
    "BPAC11.SA", # BTG Pactual
    "PRIO3.SA",  # PRIO
    "SUZB3.SA",  # Suzano
    "RENT3.SA",  # Localiza
    "MGLU3.SA",  # Magazine Luiza
    "EMBJ3.SA",  # Embraer
    "VIVT3.SA",  # Telefônica Brasil
    "EQTL3.SA",  # Equatorial Energia
    "SBSP3.SA",  # Sabesp
    "GGBR4.SA",  # Gerdau
    "RADL3.SA"   # Raia Drogasil
]
)

st.dataframe(get_stock_history(stocks_selected, '3y', '1d'))