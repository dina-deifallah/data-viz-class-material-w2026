#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 15:29:42 2026

@author: dina.deifallah
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import datetime

# ---Data Ingestion-------------------------------------------------
# @st.cache_data: Streamlit reruns the entire script on every widget interaction.
# Without caching, the CSV is read from disk on every interaction — slow and wasteful.
# cache_data stores the result after the first run and reuses it until the file changes

@st.cache_data
def load_data():
    path = Path(__file__).resolve().parent.parent / 'data' / 'co2_emissions.csv'
    df = pd.read_csv(path)
    df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-01-01')
    return df

df = load_data()

# --- Page Configutration and title ------------------------------------------

st.set_page_config(page_title="CO2 Emissions Dashboard", page_icon="🌱", layout="wide")
st.title("🌱 CO2 Emissions Explorer")
# add data source 
st.caption("Source: [Our World in Data — CO₂ emissions](https://ourworldindata.org/co2-emissions)")


# --- Add sidebar ----------------------------
# Filters: Chained [1. Select box for Region, 2. Multi-select for countries], 
#                 [3. Slider for years OR 4. date range], 5.Radio select for metric

with st.sidebar:
    st.header("Filters")
    
    # select box
    regions = ['All regions'] + sorted(df['Region'].unique())
    selected_region = st.selectbox(label="Region", options=regions)

    if selected_region == 'All regions':
        country_options = sorted(df['Country'].unique())
    else:
        country_options = sorted(df[df['Region']==selected_region]['Country'].unique())

    # chained Multi-select
    selected_countries = st.multiselect(
        label="Countries", 
        options=country_options, 
        default=country_options[:3])
    # handle incorrect use of filter with warning
    if not selected_countries:
            st.warning("Select at least one country.")
            st.stop()
            
    # Tuple default → two-handle range slider
    year_range = st.slider(
        label="Year range",
        min_value=int(df['Year'].min()), 
        max_value=int(df['Year'].max()), 
        value=(2000, 2022))
    
    st.divider()
 #  radio: 2-4 exclusive options — clearer than selectbox
    metric = st.radio("Metric", ["Total CO2 (Mt)", "CO2 per capita"])
    

# filter data
filtered = (df[df['Country'].isin(selected_countries)].query("@year_range[0] <= Year <= @year_range[1]"))

# adapt the visualizations
y_col = 'CO2_Mt' if metric == "Total CO2 (Mt)" else 'CO2_per_capita'
y_label = 'CO2 Emissions (Mt)' if y_col == 'CO2_Mt' else 'CO2 per Capita'

# show selections for clarity
st.caption(f"{len(selected_countries)} countries | {selected_region} | {year_range[0]}–{year_range[1]} | {metric}")

col1, col2 = st.columns(2)
with col1:
    fig1 = px.line(filtered, x='Year', y=y_col, color='Country',
                   labels={y_col: y_label},
                   title=f'{metric} over time',
                  template='plotly_white', 
                  hover_name='Country', hover_data={'Country': False},
                  color_discrete_sequence=px.colors.qualitative.Safe)

    fig1.update_layout(font=dict(family='Arial'),
                      xaxis=dict(title=''),
                      showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    max_year = filtered['Year'].max()
    latest = filtered[filtered['Year']==max_year].sort_values(y_col)
    fig2 = px.bar(latest, x=y_col, y='Country', orientation='h',
                  color_discrete_sequence=['#2E75B6'], labels={y_col: y_label},
                  title=f"{max_year} ranking",
                  template='plotly_white')
    
    fig2.update_layout(font=dict(family='Arial'),
                       xaxis=dict(range=[0, latest[y_col].max()*1.15]))
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, use_container_width=True)








