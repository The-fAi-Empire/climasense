import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from datetime import datetime, timedelta
import json

# Configure the page
st.set_page_config(
    page_title="ClimateSense",
    page_icon="🌍",
    layout="wide"
)

# API endpoint
API_BASE_URL = "http://localhost:5000/api"

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTitle {
        color: #2c3e50;
    }
    .stPlotlyChart {
        background-color: white;
        border-radius: 5px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Title and description
st.title("🌍 ClimateSense Dashboard")
st.markdown("""
    Explore historical climate data, analyze trends, and understand climate change impacts
    through interactive visualizations and data analysis.
""")

# Fetch available countries
def fetch_countries():
    try:
        response = requests.get(f"{API_BASE_URL}/countries")
        return response.json()
    except Exception as e:
        st.error(f"Error fetching countries: {str(e)}")
        return []

# Sidebar for controls
st.sidebar.title("Controls")
selected_view = st.sidebar.selectbox(
    "Select View",
    ["Temperature Analysis", "CO₂ Emissions", "Precipitation Patterns"]
)

# Country selector
countries = fetch_countries()
selected_country = st.sidebar.selectbox(
    "Select Country",
    countries,
    index=0
)

# Date range selector
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(datetime.now() - timedelta(days=365), datetime.now()),
    max_value=datetime.now()
)

def fetch_temperature_data():
    params = {
        'country': selected_country,
        'start_date': date_range[0].strftime('%Y-%m-%d'),
        'end_date': date_range[1].strftime('%Y-%m-%d')
    }
    response = requests.get(f"{API_BASE_URL}/temperature/historical", params=params)
    return response.json()

def fetch_emissions_data():
    params = {
        'country': selected_country
    }
    response = requests.get(f"{API_BASE_URL}/emissions/historical", params=params)
    return response.json()

def fetch_precipitation_data():
    params = {
        'country': selected_country,
        'start_date': date_range[0].strftime('%Y-%m-%d'),
        'end_date': date_range[1].strftime('%Y-%m-%d')
    }
    response = requests.get(f"{API_BASE_URL}/precipitation/historical", params=params)
    return response.json()

if selected_view == "Temperature Analysis":
    st.header(f"Temperature Analysis - {selected_country}")
    
    try:
        temp_data = fetch_temperature_data()
        
        if 'data' in temp_data and 'daily' in temp_data['data']:
            df_temp = pd.DataFrame({
                'date': pd.to_datetime(temp_data['data']['daily']['time']),
                'mean_temp': temp_data['data']['daily']['temperature_2m_mean'],
                'max_temp': temp_data['data']['daily']['temperature_2m_max'],
                'min_temp': temp_data['data']['daily']['temperature_2m_min']
            })
            
            # Temperature trend plot with min, max, and mean
            fig_temp = go.Figure()
            
            fig_temp.add_trace(go.Scatter(
                x=df_temp['date'],
                y=df_temp['max_temp'],
                name='Maximum',
                line=dict(color='red'),
                fill=None
            ))
            
            fig_temp.add_trace(go.Scatter(
                x=df_temp['date'],
                y=df_temp['mean_temp'],
                name='Mean',
                line=dict(color='green'),
                fill=None
            ))
            
            fig_temp.add_trace(go.Scatter(
                x=df_temp['date'],
                y=df_temp['min_temp'],
                name='Minimum',
                line=dict(color='blue'),
                fill=None
            ))
            
            fig_temp.update_layout(
                title=f'Daily Temperature Trends in {selected_country}',
                xaxis_title='Date',
                yaxis_title='Temperature (°C)',
                hovermode='x unified'
            )
            
            st.plotly_chart(fig_temp, use_container_width=True)
            
            # Temperature statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Temperature", f"{df_temp['mean_temp'].mean():.1f}°C")
            with col2:
                st.metric("Maximum Temperature", f"{df_temp['max_temp'].max():.1f}°C")
            with col3:
                st.metric("Minimum Temperature", f"{df_temp['min_temp'].min():.1f}°C")
            
            # Monthly temperature trends
            df_temp['month'] = df_temp['date'].dt.strftime('%B %Y')
            monthly_temp = df_temp.groupby('month').agg({
                'mean_temp': 'mean',
                'max_temp': 'max',
                'min_temp': 'min'
            }).reset_index()
            
            fig_monthly = go.Figure()
            
            fig_monthly.add_trace(go.Bar(
                x=monthly_temp['month'],
                y=monthly_temp['mean_temp'],
                name='Mean Temperature',
                marker_color='green'
            ))
            
            fig_monthly.update_layout(
                title=f'Monthly Temperature Averages in {selected_country}',
                xaxis_title='Month',
                yaxis_title='Temperature (°C)',
                barmode='group'
            )
            
            st.plotly_chart(fig_monthly, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error fetching temperature data: {str(e)}")

elif selected_view == "CO₂ Emissions":
    st.header(f"CO₂ Emissions Analysis - {selected_country}")
    
    try:
        emissions_data = fetch_emissions_data()
        
        if 'country_data' in emissions_data and emissions_data['country_data']:
            df_country = pd.DataFrame(emissions_data['country_data'])
            df_global = pd.DataFrame(emissions_data['global_emissions'])
            
            # Country emissions trend
            fig_emissions = go.Figure()
            
            fig_emissions.add_trace(go.Scatter(
                x=df_country['year'],
                y=df_country['co2'],
                name=f'{selected_country} Emissions',
                line=dict(color='blue')
            ))
            
            fig_emissions.add_trace(go.Scatter(
                x=df_global['year'],
                y=df_global['co2'],
                name='Global Emissions',
                line=dict(color='red', dash='dot')
            ))
            
            fig_emissions.update_layout(
                title=f'CO₂ Emissions Over Time - {selected_country} vs Global',
                xaxis_title='Year',
                yaxis_title='CO₂ Emissions (million tonnes)',
                hovermode='x unified'
            )
            
            st.plotly_chart(fig_emissions, use_container_width=True)
            
            # Per capita emissions
            fig_per_capita = px.line(
                df_country,
                x='year',
                y='co2_per_capita',
                title=f'CO₂ Emissions per Capita - {selected_country}',
                labels={'co2_per_capita': 'CO₂ Emissions per Capita', 'year': 'Year'}
            )
            
            st.plotly_chart(fig_per_capita, use_container_width=True)
            
            # Emissions statistics
            latest_year = df_country['year'].max()
            latest_data = df_country[df_country['year'] == latest_year].iloc[0]
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total CO₂ Emissions", f"{latest_data['co2']:.1f}M tonnes")
            with col2:
                st.metric("Per Capita Emissions", f"{latest_data['co2_per_capita']:.1f} tonnes")
            with col3:
                st.metric("Population", f"{latest_data['population']:,.0f}")
    
    except Exception as e:
        st.error(f"Error fetching emissions data: {str(e)}")

else:  # Precipitation Patterns
    st.header(f"Precipitation Analysis - {selected_country}")
    
    try:
        precip_data = fetch_precipitation_data()
        
        if 'data' in precip_data and 'daily' in precip_data['data']:
            df_precip = pd.DataFrame({
                'date': pd.to_datetime(precip_data['data']['daily']['time']),
                'precipitation': precip_data['data']['daily']['precipitation_sum']
            })
            
            # Precipitation trend plot
            fig_precip = px.bar(
                df_precip,
                x='date',
                y='precipitation',
                title=f'Daily Precipitation in {selected_country}',
                labels={'precipitation': 'Precipitation (mm)', 'date': 'Date'}
            )
            
            st.plotly_chart(fig_precip, use_container_width=True)
            
            # Precipitation statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Precipitation", f"{df_precip['precipitation'].sum():.1f}mm")
            with col2:
                st.metric("Average Daily Precipitation", f"{df_precip['precipitation'].mean():.1f}mm")
            with col3:
                st.metric("Maximum Daily Precipitation", f"{df_precip['precipitation'].max():.1f}mm")
            
            # Monthly aggregation
            df_precip['month'] = df_precip['date'].dt.strftime('%B %Y')
            monthly_precip = df_precip.groupby('month')['precipitation'].sum().reset_index()
            
            fig_monthly = px.bar(
                monthly_precip,
                x='month',
                y='precipitation',
                title=f'Monthly Precipitation Totals in {selected_country}',
                labels={'precipitation': 'Total Precipitation (mm)', 'month': 'Month'}
            )
            
            st.plotly_chart(fig_monthly, use_container_width=True)
            
            # Rainy days analysis
            rainy_days = len(df_precip[df_precip['precipitation'] > 0])
            total_days = len(df_precip)
            
            st.subheader("Precipitation Pattern Analysis")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Rainy Days", f"{rainy_days} days")
            with col2:
                st.metric("Precipitation Frequency", f"{(rainy_days/total_days*100):.1f}%")
    
    except Exception as e:
        st.error(f"Error fetching precipitation data: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center'>
        <p>Data sources: Open-Meteo API, Our World in Data</p>
        <p>© 2024 ClimateSense</p>
    </div>
""", unsafe_allow_html=True) 