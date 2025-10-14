# Production & Inventory Alert Dashboard

## Overview
This Streamlit application provides a clean, business-friendly interface for monitoring production needs, ingredient requirements, and packaging inventory alerts.

## Features
- **Executive Summary Dashboard**: Overview of all alerts at a glance
- **Production Alerts**: Shows which products need to be produced and when
- **Ingredient Alerts**: Displays ingredients that need to be ordered immediately
- **Single Pack Alerts**: Monitors single bar packaging inventory
- **Multi-Pack Alerts**: Tracks multi-pack box inventory

## Data Files
The app reads from CSV files in the `/workspace/DataApp/` directory:
- `production_gap.csv`: Production forecasts and needs
- `Ingredient_needs.csv`: Ingredient inventory and requirements
- `single_pack_forecast.csv`: Single bar packaging data
- `multi_pack_forecast.csv`: Multi-pack box data

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Running the App

### Standalone Test Version
To run the standalone test version (without helper utilities):
```bash
streamlit run test_inventory_alerts.py
```

### Production Version
The production version (`inventory_alerts.py`) is designed to work with your existing helper utilities framework.

## Alert Types

### Critical Alerts (🚨 Red)
- Ingredients that need immediate ordering
- High-volume production requirements (>5,000 units)

### Warning Alerts (⚠️ Orange)  
- Standard production requirements
- Packaging shortages

### Success Messages (✅ Green)
- Sufficient inventory levels
- No action needed

## Business-Friendly Features

1. **Clean Language**: All alerts use simple, actionable business language
2. **Prioritized Display**: Critical alerts appear first
3. **Downloadable Reports**: Each section has CSV export functionality
4. **Visual Metrics**: Easy-to-read summary cards showing alert counts
5. **Tabbed Interface**: Organized sections for different alert categories

## Sample Alert Messages

- **Ingredient Alert**: "URGENT: Order 11.3 lbs of Almond Butter"
- **Production Alert**: "Production needed for ROC Yo! Inside Out Choco Chip"
- **Packaging Alert**: "Packaging shortage for Raspberry Lemon"

## Customization

The app filters out all "Sufficient" status items to focus only on items requiring action. To modify alert thresholds or add new alert types, edit the respective `create_*_alert()` functions in the code.