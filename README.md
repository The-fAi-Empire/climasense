# ClimateSense

ClimateSense is a web-based application designed to analyze historical and real-time climate data, offering visual insights into temperature trends, CO₂ emissions, and precipitation changes. The platform provides interactive dashboards and predictive models to support data-driven climate policies and awareness initiatives.

## Features

- Historical temperature trend analysis
- CO₂ emissions tracking and visualization
- Precipitation pattern analysis
- Interactive data dashboards
- Climate prediction models
- Data export capabilities

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/climatesense.git
cd climatesense
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask backend:
```bash
python backend/app.py
```

2. In a new terminal, start the Streamlit frontend:
```bash
streamlit run frontend/app.py
```

3. Open your browser and navigate to:
- Frontend: http://localhost:8501
- Backend API: http://localhost:5000

## Data Sources

- NOAA Climate.gov API
- Open-Meteo API
- Our World in Data
- Copernicus Climate Data Store

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details. 