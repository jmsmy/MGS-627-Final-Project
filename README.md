# NYPD 911 Calls for Service Dashboard

MGS 627 Final Project

## Business Question
Where is NYPD 911 demand highest, and what kinds of calls drive it, so precinct
commanders can plan staffing?

## Data Source
NYPD Calls for Service (Year to Date), NYC Open Data
https://data.cityofnewyork.us/d/n2zq-pubd

API endpoint: `https://data.cityofnewyork.us/resource/n2zq-pubd.json`

No API key is needed. The data downloads once and is saved as CSV files
(caching), so every run after that loads instantly.

## Packages Needed
- requests
- pandas
- plotly
- dash

## How to Use
- Pick a borough (or All of NYC) from the dropdown.
- Choose "All calls" or "Crimes in progress only". A crime in progress is a
  call where the crime is happening right now, like a robbery or an assault.
- The KPIs and all three charts update to match.

## KPIs
- Total calls this year (sum)
- Average calls per day (mean)
- Busiest day and its date (max)
- % of calls that were a crime in progress

## Charts
- Top 10 call types
- 15 busiest precincts
- Calls per day across the year

## Team
- Member A: API connection and the `get_911_counts` automation function
- Member B: KPIs, charts, call filter, and the dashboard callback
- Member C: Dashboard layout and styling, README, repository setup
