#    NYPD 911 Calls for Service Dashboard
#    MGS 627: Final Project

# Business question: Where is NYPD 911 demand highest, and what kinds of calls
# drive it, so precinct commanders can plan staffing?

import requests
import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
from datetime import datetime

# NYPD 911 API (no key needed).
API_URL = 'https://data.cityofnewyork.us/resource/n2zq-pubd.json'

# The dataset is year to date (2026), so dates start on Jan 1.
START_DATE = '2026-01-01'

# Dropdown choices (the key is how the API spells it, the value is what users see).
BOROUGHS = {'ALL': 'All of NYC',
            'BRONX': 'Bronx',
            'BROOKLYN': 'Brooklyn',
            'MANHATTAN': 'Manhattan',
            'QUEENS': 'Queens',
            'STATEN ISLAND': 'Staten Island'}


def get_911_counts(column):
    """
    Counts this year's 911 calls by one column, split by borough and
    crime-in-progress level. This is our automation function, the dashboard
    uses it for every chart.

    Args:
        column (string): Column to count by, e.g. 'typ_desc'.

    Returns:
        A DataFrame of call counts.
    """
    # Use the saved copy if we already downloaded this one (much faster).
    filename = column + '.csv'
    try:
        return pd.read_csv(filename)
    except FileNotFoundError:
        pass

    # Ask the API to do the counting for us (like GROUP BY in SQL).
    # One request covers every borough, so we only need 3 requests total.
    print('Downloading ' + column + ' counts...')
    params = {'$select': column + ', boro_nm, cip_jobs, count(*) AS calls',
              '$where': "incident_date >= '" + START_DATE + "'",
              '$group': column + ', boro_nm, cip_jobs',
              '$limit': 50000}
    r = requests.get(API_URL, params=params)
    counts = pd.DataFrame(r.json())

    # Clean up the data. The API sends numbers as text, so convert them.
    counts = counts[[column, 'boro_nm', 'cip_jobs', 'calls']].dropna()
    counts.columns = [column, 'boro_nm', 'cip_jobs', 'Calls']
    counts['Calls'] = counts['Calls'].astype(int)

    # True if the call was a crime in progress.
    counts['in_progress'] = counts['cip_jobs'] != 'Non CIP'

    # Save a copy so next time is instant.
    counts.to_csv(filename, index=False)
    return counts


def calls_by(data, column):
    """Adds up the calls for each value of a column, most calls first."""
    totals = data.groupby(column)['Calls'].sum().reset_index(name='Calls')
    return totals.sort_values('Calls', ascending=False)


# Download everything once at startup. The first run takes a minute,
# after that it loads from the saved files.
try:
    for column in ['incident_date', 'typ_desc', 'nypd_pct_cd']:
        get_911_counts(column)
except:
    print('Could not download the data. Check your internet connection.')
