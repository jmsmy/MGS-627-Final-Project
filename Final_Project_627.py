
# ===== Part 2: Layout and Styling (Member C) =====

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
