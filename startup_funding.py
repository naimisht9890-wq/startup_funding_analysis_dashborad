import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(
    page_title='Startup Funding Dashboard',
    layout='wide'
)

# ---------------- LOAD DATA ---------------- #
df = pd.read_csv('startup_funding.csv')

# ---------------- CLEANING ---------------- #
df.drop(columns=['Sr No', 'Remarks'], inplace=True)

df.rename(columns={
    'Date dd/mm/yyyy': 'date',
    'Startup Name': 'startup',
    'Industry Vertical': 'vertical',
    'SubVertical': 'subvertical',
    'City  Location': 'city',
    'Investors Name': 'investor',
    'InvestmentnType': 'round',
    'Amount in USD': 'amount'
}, inplace=True)

# date cleaning
df['date'] = pd.to_datetime(df['date'], errors='coerce')

df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month

# amount cleaning
df['amount'] = (
    df['amount']
    .astype(str)
    .str.replace(',', '', regex=False)
    .str.replace('$', '', regex=False)
)

df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

# investor cleaning
df['investor'] = (
    df['investor']
    .astype(str)
    .str.lower()
    .str.replace(r'\(.*?\)', '', regex=True)
    .str.replace(r'\s+', ' ', regex=True)
    .str.strip()
)

# startup cleaning
df['startup'] = (
    df['startup']
    .astype(str)
    .str.lower()
    .str.replace(r'xe2x80x99', '', regex=True)
    .str.replace(r'[^a-zA-Z0-9 ]', '', regex=True)
    .str.replace(r'\s+', ' ', regex=True)
    .str.strip()
)

# ---------------- LISTS ---------------- #
startup_list = sorted(df['startup'].dropna().unique().tolist())
investor_list = sorted(df['investor'].dropna().unique().tolist())

# ---------------- SIDEBAR ---------------- #
st.sidebar.title('Indian Startup Funding Analysis')

option = st.sidebar.selectbox(
    'Select One',
    ['Overall Analysis', 'Startup', 'Investor']
)

# =========================================================
# OVERALL ANALYSIS
# =========================================================
if option == 'Overall Analysis':

    st.title('Overall Startup Funding Analysis')

    # ---------------- KPI CARDS ---------------- #
    total = round(df['amount'].sum())

    max_funding = round(
        df.groupby('startup')['amount']
        .sum()
        .sort_values(ascending=False)
        .values[0]
    )

    avg_funding = round(
        df.groupby('startup')['amount']
        .sum()
        .mean()
    )

    total_startups = df['startup'].nunique()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric('Total Funding', f'${total:,}')
    col2.metric('Max Funding', f'${max_funding:,}')
    col3.metric('Average Funding', f'${avg_funding:,}')
    col4.metric('Total Startups', f'{total_startups:,}')

    # ---------------- MONTHLY TREND ---------------- #
    st.subheader('Monthly Funding Trend')

    temp = df.groupby(['year', 'month'])['startup'].count().reset_index()

    temp['x'] = pd.to_datetime(
        temp[['year', 'month']].assign(day=1)
    )

    fig = px.line(
        temp,
        x='x',
        y='startup',
        markers=True
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- TOP SECTORS ---------------- #
    st.subheader('Top Sectors')

    sector = (
        df.groupby('vertical')['amount']
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig = px.pie(
        values=sector.values,
        names=sector.index
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- FUNDING TYPES ---------------- #
    st.subheader('Funding Types')

    funding_type = df['round'].value_counts().head(10)

    fig = px.bar(
        x=funding_type.index,
        y=funding_type.values,
        labels={'x': 'Funding Type', 'y': 'Count'}
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- CITY WISE FUNDING ---------------- #
    st.subheader('Top Cities')

    city = (
        df.groupby('city')['amount']
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig = px.bar(
        x=city.index,
        y=city.values,
        labels={'x': 'City', 'y': 'Funding'}
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- TOP STARTUPS ---------------- #
    st.subheader('Top Startups')

    top_startup = (
        df.groupby('startup')['amount']
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.dataframe(top_startup)

    # ---------------- TOP INVESTORS ---------------- #
    st.subheader('Top Investors')

    top_investors = (
        df.groupby('investor')['amount']
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.dataframe(top_investors)

    # ---------------- HEATMAP TABLE ---------------- #
    st.subheader('Funding Heatmap')

    heatmap = df.pivot_table(
        index='startup',
        columns='investor',
        values='amount',
        aggfunc='sum'
    )
    st.dataframe(heatmap.head(20).style.format('{:,.0f}'))

# =========================================================
# STARTUP ANALYSIS
# =========================================================
elif option == 'Startup':

    selected_startup = st.sidebar.selectbox(
        'Select Startup',
        startup_list
    )

    startup_df = df[df['startup'] == selected_startup]

    st.title(selected_startup.upper())

    # ---------------- BASIC DETAILS ---------------- #
    st.subheader('Basic Details')

    st.write('Industry:', startup_df['vertical'].iloc[0])
    st.write('Subindustry:', startup_df['subvertical'].iloc[0])
    st.write('Location:', startup_df['city'].iloc[0])

    # ---------------- FUNDING ROUNDS ---------------- #
    st.subheader('Funding Rounds')

    st.dataframe(
        startup_df[['date', 'round', 'investor', 'amount']]
    )

    # ---------------- TOTAL FUNDING ---------------- #
    st.subheader('Total Funding')

    st.metric(
        'Funding Raised',
        f"${round(startup_df['amount'].sum()):,}"
    )

    # ---------------- SIMILAR STARTUPS ---------------- #
    st.subheader('Similar Startups')

    similar = df[
        (df['vertical'] == startup_df['vertical'].iloc[0]) &
        (df['startup'] != selected_startup)
    ]['startup'].unique()

    st.write(similar)

# =========================================================
# INVESTOR ANALYSIS
# =========================================================
elif option == 'Investor':

    selected_investor = st.sidebar.selectbox(
        'Select Investor',
        investor_list
    )

    investor_df = df[df['investor'] == selected_investor]

    st.title(selected_investor.upper())

    # ---------------- RECENT INVESTMENTS ---------------- #
    st.subheader('Recent Investments')

    recent = investor_df.sort_values(
        'date',
        ascending=False
    )[['date', 'startup', 'vertical', 'city', 'amount']]

    st.dataframe(recent)

    # ---------------- BIGGEST INVESTMENTS ---------------- #
    st.subheader('Biggest Investments')

    biggest = investor_df.sort_values(
        'amount',
        ascending=False
    )[['startup', 'amount']].head(10)

    st.dataframe(biggest)

    # ---------------- MOST INVESTED SECTOR ---------------- #
    st.subheader('Most Invested Sector')

    st.write(
        investor_df['vertical'].mode()[0]
    )

    # ---------------- SECTOR DISTRIBUTION ---------------- #
    st.subheader('Sector Distribution')

    sector = investor_df['vertical'].value_counts().head(10)

    fig = px.pie(
        values=sector.values,
        names=sector.index
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- FUNDING STAGE ---------------- #
    st.subheader('Funding Stage Distribution')

    stage = investor_df['round'].value_counts().head(10)

    fig = px.pie(
        values=stage.values,
        names=stage.index
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- CITY DISTRIBUTION ---------------- #
    st.subheader('City Distribution')

    city = investor_df['city'].value_counts().head(10)

    fig = px.pie(
        values=city.values,
        names=city.index
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- YOY INVESTMENTS ---------------- #
    st.subheader('Year On Year Investments')

    yoy = investor_df.groupby('year')['amount'].sum().reset_index()

    fig = px.line(
        yoy,
        x='year',
        y='amount',
        markers=True
    )

    st.plotly_chart(fig, use_container_width=True)

    # ---------------- SIMILAR INVESTORS ---------------- #
    st.subheader('Similar Investors')

    similar = (
        df[
            df['vertical'].isin(
                investor_df['vertical'].unique()
            )
        ]['investor']
        .value_counts()
        .head(10)
    )

    st.write(similar)

