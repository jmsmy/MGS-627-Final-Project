



app = dash.Dash(__name__)

# Dashboard colors
NAVY = '#1f4e79'
LIGHT_BLUE = '#eaf1f8'


# Reusable KPI box so we don't copy the same code four times.
def make_kpi(label, value):
    kpi = html.Div(children=[
        html.P(label, style={'margin': '0px', 'color': 'gray'}),
        html.H2(value, style={'margin': '5px 0px', 'color': NAVY})],
        style={'display': 'inline-block',
               'width': '21%',
               'margin': '10px',
               'padding': '15px',
               'border-radius': '8px',
               'background-color': LIGHT_BLUE,
               'text-align': 'center',
               'vertical-align': 'top'})
    return kpi


# Turn the BOROUGHS dictionary into dropdown options.
boro_options = []
for value, label in BOROUGHS.items():
    boro_options.append({'label': label, 'value': value})

app.layout = html.Div(children=[
    # Header
    html.Div(children=[
        html.H1('NYPD 911 Calls for Service Dashboard', style={'margin': '0px'}),
        html.P('Where is 911 demand highest, and what kinds of calls drive it?')],
        style={'background-color': NAVY, 'color': 'white', 'padding': '20px'}),

    # Borough dropdown
    html.Div(children=[
        html.B('Borough'),
        dcc.Dropdown(id='boro_dd', options=boro_options,
                     value='QUEENS', clearable=False)],
        style={'display': 'inline-block', 'width': '300px', 'margin': '20px'}),

    # Call filter
    html.Div(children=[
        html.B('Calls to include'),
        dcc.RadioItems(id='call_filter',
                       options=[{'label': ' All calls', 'value': 'ALL'},
                                {'label': ' Crimes in progress only', 'value': 'CIP'}],
                       value='ALL')],
        style={'display': 'inline-block', 'margin': '20px', 'vertical-align': 'top'}),

    # The callback fills this with the KPIs and charts.
    html.Div(id='dashboard'),

    # Footer
    html.P(f'Data: NYC Open Data, NYPD Calls for Service (Year to Date). '
           f'Prepared {datetime.now().date()}.',
           style={'color': 'gray', 'margin': '20px'})],
    style={'width': '90%', 'margin': '0 auto', 'font-family': 'Arial'})

    # rebuild the kpis and charts whenever the borough or filter changes
@app.callback( 
    Output(component_id='dashboard',component_property='children'),
    Input(component_id='boro_dd',component_property='value'),
    Input(component_id='call_filter',component_property='value') )
def update_dashboard(borough, call_filter):
    area = BOROUGHS[borough]

    # retrieve call counts by date, call type, and precinct
    try:
        daily = get_911_counts('incident_date')
        types = get_911_counts('typ_desc')
        precincts = get_911_counts('nypd_pct_cd')

    # display an error message if the data cannot be loaded
    except:
        return html.P('Could not load the data. '
                      'Check your internet connection and try again.')
    # filter the data by the selected borough
    if borough != 'ALL':
        daily = daily[daily['boro_nm'] == borough]
        types = types[types['boro_nm'] == borough]
        precincts = precincts[precincts['boro_nm'] == borough]
        
    # calculate the percentage of calls that were crimes in progress
    cip_calls = daily[daily['in_progress']]['Calls'].sum()
    pct_in_progress = round(cip_calls / daily['Calls'].sum() * 100, 1)

    # filter the data to crimes in progress if selected
    if call_filter == 'CIP':
        daily =daily[daily['in_progress']]
        types =types[types['in_progress']]
        precincts =precincts[precincts['in_progress']]
        
    # calculate total calls by date, call type, and precinct
    daily = calls_by(daily, 'incident_date')
    types = calls_by(types,'typ_desc')
    precincts = calls_by(precincts, 'nypd_pct_cd')   
  
    # calculate the total calls, daily average, and busiest day
    total_calls = daily['Calls'].sum()
    avg_per_day = round(daily['Calls'].mean())
    busiest = daily.iloc[0]

    # create a bar chart of the 10 most common call types
    top_types = types.head(10)
    top_types.columns = ['Call Type', 'Calls']
    type_fig = px.bar(top_types, x='Calls', y='Call Type', orientation='h',
                      title=f'Top 10 Call Types: {area}',
                      template='plotly_white', color_discrete_sequence=[NAVY])
    type_fig.update_layout({'yaxis': {'categoryorder': 'total ascending'}})
    
    # create a bar chart of the 15 busiest precincts
    top_pcts = precincts.head(15)
    top_pcts.columns = ['Precinct', 'Calls']
    pct_fig = px.bar(top_pcts, x='Precinct', y='Calls',
                     title=f'Busiest Precincts: {area}',
                     template='plotly_white', color_discrete_sequence=[NAVY])
    pct_fig.update_layout({'xaxis': {'type': 'category'}})

    # create a line chart showing daily call volume over time
    trend = daily.sort_values('incident_date')
    trend.columns = ['Date', 'Calls']
    trend_fig = px.line(trend, x='Date', y='Calls',
                        title=f'Calls per Day: {area}',
                        template='plotly_white', color_discrete_sequence=[NAVY])

    # identify the first and last dates in the data
    start = trend['Date'].min()[:10]
    end = trend['Date'].max()[:10]

    # display two charts side by side, with space in the middle
    half_width = {'display': 'inline-block', 'width': '49%'}

    # display the date range, kpis, and charts on the dashboard
    return [
        html.P(f'{area}: every call from {start} to {end}.',
               style={'margin': '0px 20px'}),
        make_kpi('Total Calls', f'{total_calls:,}'),
        make_kpi('Average Calls per Day', f'{avg_per_day:,}'),
        make_kpi(f'Busiest Day ({busiest["incident_date"][:10]})',
                 f'{busiest["Calls"]:,}'),
        make_kpi('% Crime in Progress', f'{pct_in_progress}%'),
        dcc.Graph(figure=type_fig),
        dcc.Graph(figure=pct_fig, style=half_width),
        dcc.Graph(figure=trend_fig, style=half_width) ]
# run the dashboard
if __name__ == '__main__':
    app.run(debug=False)

