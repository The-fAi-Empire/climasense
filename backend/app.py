from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# API endpoints and configurations
OPEN_METEO_API = "https://archive-api.open-meteo.com/v1"
EMISSIONS_DATA_URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"

# Country coordinates mapping (capital cities or central points)
COUNTRY_COORDINATES = {
    "United States": {"lat": 40.7128, "lon": -74.0060},
    "United Kingdom": {"lat": 51.5074, "lon": -0.1278},
    "India": {"lat": 28.6139, "lon": 77.2090},
    "China": {"lat": 39.9042, "lon": 116.4074},
    "Japan": {"lat": 35.6762, "lon": 139.6503},
    "Germany": {"lat": 52.5200, "lon": 13.4050},
    "France": {"lat": 48.8566, "lon": 2.3522},
    "Brazil": {"lat": -15.7975, "lon": -47.8919},
    "Australia": {"lat": -35.2809, "lon": 149.1300},
    "Canada": {"lat": 45.4215, "lon": -75.6972}
}

@app.route('/api/countries', methods=['GET'])
def get_countries():
    return jsonify(list(COUNTRY_COORDINATES.keys()))

@app.route('/api/temperature/historical', methods=['GET'])
def get_historical_temperature():
    try:
        country = request.args.get('country', 'United States')
        coordinates = COUNTRY_COORDINATES.get(country, COUNTRY_COORDINATES['United States'])
        start_date = request.args.get('start_date', (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'))
        end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))

        params = {
            'latitude': coordinates['lat'],
            'longitude': coordinates['lon'],
            'start_date': start_date,
            'end_date': end_date,
            'daily': 'temperature_2m_mean,temperature_2m_max,temperature_2m_min',
            'timezone': 'auto'
        }

        response = requests.get(f"{OPEN_METEO_API}/archive", params=params)
        return jsonify({'data': response.json(), 'country': country})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/emissions/historical', methods=['GET'])
def get_historical_emissions():
    try:
        country = request.args.get('country')
        df = pd.read_csv(EMISSIONS_DATA_URL)
        
        # Filter for relevant columns
        columns = ['country', 'year', 'co2', 'co2_per_capita', 'population']
        df_filtered = df[columns].dropna()
        
        # Group by year for global emissions
        global_emissions = df.groupby('year')['co2'].sum().reset_index()
        
        # If country is specified, get country-specific data
        country_data = None
        if country:
            country_data = df_filtered[df_filtered['country'] == country].to_dict(orient='records')
        
        return jsonify({
            'global_emissions': global_emissions.to_dict(orient='records'),
            'country_data': country_data if country else df_filtered.to_dict(orient='records')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/precipitation/historical', methods=['GET'])
def get_historical_precipitation():
    try:
        country = request.args.get('country', 'United States')
        coordinates = COUNTRY_COORDINATES.get(country, COUNTRY_COORDINATES['United States'])
        start_date = request.args.get('start_date', (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'))
        end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))

        params = {
            'latitude': coordinates['lat'],
            'longitude': coordinates['lon'],
            'start_date': start_date,
            'end_date': end_date,
            'daily': 'precipitation_sum',
            'timezone': 'auto'
        }

        response = requests.get(f"{OPEN_METEO_API}/archive", params=params)
        return jsonify({'data': response.json(), 'country': country})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True) 