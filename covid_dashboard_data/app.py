import dash
from dash import dcc, html
import pandas as pd
import plotly.express as px
import dash_bootstrap_components as dbc

#-----------> LOAD DATASET
usecols = ['location', 'continent', 'date', 'total_cases', 'total_deaths', 'total_vaccinations', 'gender', 'age_group']
df = pd.read_csv(
    "covid_full_merged_1.csv",
    usecols=usecols,
    parse_dates=['date'],
    low_memory=True
)


#-----------> DROP MISSING CONTINENT
df = df.dropna(subset=['continent'])



# -----------> GET LATEST DATA PER COUNTRY
latest_data = df.sort_values('date').groupby('location', as_index=False).last()

# -----------> FILTEROUT NON-COUNTRY ROWS
country_summary = latest_data[~latest_data['location'].isin([
    'World', 'Africa', 'Asia', 'Europe', 'European Union', 'North America', 'Oceania', 'South America'
])]


# -----------> GROUP BY CONTINENT
continent_summary = latest_data.groupby('continent').agg({
    'total_cases': 'sum',
    'total_deaths': 'sum',
    'total_vaccinations': 'sum'
}).reset_index()

# -----------> GENDER-WISE TOTAL CASES
# Filter out rows where gender is available
gender_summary = df.dropna(subset=['gender'])

# Group by gender and sum total cases
gender_totals = gender_summary.groupby('gender')['total_cases'].sum().reset_index()
gender_totals.columns = ['gender', 'total_cases']


# -----------> AGE-GROUP-WISE TOTAL CASES
age_summary = df.groupby('age_group')['total_cases'].sum().reset_index()
age_summary = age_summary.sort_values(by='total_cases', ascending=False)

# -----------> Calculate total recovered for each continent
continent_summary['total_recovered'] = continent_summary['total_cases'] - continent_summary['total_deaths']

# -----------> GLOBAL KPI STATS
global_total_cases = df['total_cases'].max()
global_total_deaths = df['total_deaths'].max()
global_total_vaccinations = df['total_vaccinations'].max()
global_total_recovered = global_total_cases - global_total_deaths


#-----------> Choropleth map for country-level total cases
country_map_fig = px.choropleth(
    country_summary,
    locations="location",
    locationmode="country names",
    color="total_cases",
    hover_name="location",
    color_continuous_scale="OrRd",
    title="Total COVID-19 Cases by Country"
)
country_map_fig.update_layout(template="plotly_white", margin={"r":0,"t":50,"l":0,"b":0})

# -----------> GENDER-WISE TOTAL CASES
gender_fig = px.pie(
    gender_totals,
    values='total_cases',
    names='gender',
    title='Global COVID-19 Cases by Gender',
    color_discrete_map={
        'Male': '#3498DB',
        'Female': '#E91E63',
        'Other': '#9B59B6'  # Optional
    }
)

# -----------> AGE-GROUP BAR CHART
age_fig = px.bar(
    age_summary,
    x='age_group',
    y='total_cases',
    text_auto='.2s',
    color='age_group',
    title='Global COVID-19 Cases by Age Group',
    color_discrete_map={
        'Child': '#FFD700',
        'Adult': '#FF6347',
        'Elderly': '#9370DB'
    }
)
age_fig.update_layout(
    template='plotly_white',
    xaxis_title='Age Group',
    yaxis_title='Total Cases',
    bargap=0.3
)

# -----------> Bar chart: Deaths vs Recoveries by Continent
death_vs_recovery_fig = px.bar(
    continent_summary.melt(
        id_vars='continent',
        value_vars=['total_deaths', 'total_recovered'],
        var_name='Outcome',
        value_name='Count'
    ),
    x='continent',
    y='Count',
    color='Outcome',
    barmode='group',
    title="COVID-19 Deaths vs Recoveries by Continent",
    color_discrete_map={
        'total_deaths': '#E74C3C',
        'total_recovered': '#2ECC71'
    }
)
death_vs_recovery_fig.update_layout(template='plotly_white')


# ----------->  INITILIZE DASH APP
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.title = "COVID-19 Dashboard"

# -----------> APP LAYOUT
app.layout = dbc.Container([
    dbc.NavbarSimple(
        brand="🌍 COVID-19 Statistics",
        brand_href="#",
        color="dark",
        dark=True,
        className="mb-4"
    ),

    dbc.Row([
        dbc.Col([
            html.H2("COVID-19 Continent Dashboard", className="text-center mb-4")
        ])
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Total COVID-19 Cases by Continent"),
                dbc.CardBody([
                    dcc.Graph(
                        figure=px.bar(
                            continent_summary,
                            x='continent',
                            y='total_cases',
                            color='continent',
                            text_auto='.2s',
                            title=None,
                            color_discrete_map={
                              'Asia': '#2ECC71',
                              'Europe': '#FFB347',
                              'Africa': "#ED719C",
                              'North America': '#AF7AC5',
                              'South America': "#EF5E3D",
                              'Oceania': '#3498DB'
                            }
                        ).update_layout(
                            template='plotly_white',
                            bargap=0.1,
                            bargroupgap=0.05
                        )
                    )
                ])
            ])
        ])
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Total Vaccinations by Continent"),
                dbc.CardBody([
                    dcc.Graph(
                        figure=px.bar(
                            continent_summary,
                            x='continent',
                            y='total_vaccinations',
                            color='continent',
                            text_auto='.2s',
                            title=None,
                            color_discrete_map={
                              'Asia': '#2ECC71',
                              'Europe': '#FFB347',
                              'Africa': "#ED719C",
                              'North America': '#AF7AC5',
                              'South America': "#EF5E3D",
                              'Oceania': '#3498DB'
                             }
                        ).update_layout(
                            template='plotly_white',
                            bargap=0.1,
                            bargroupgap=0.05
                        )
                    )
                ])
            ])
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            html.H2("COVID-19 Country-wise Map", className="text-center mb-4")
        ])
    ]),
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Country-wise COVID-19 Map"),
                dbc.CardBody([
                    dcc.Graph(figure=country_map_fig)
                ])
            ])
        ])
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.H2("COVID-19 Gender-wise Cases", className="text-center mb-4")
        ])
    ]),
    
    dbc.Row([
    dbc.Col([
        dbc.Card([
            dbc.CardHeader("Gender-wise COVID-19 Cases (Global)"),
            dbc.CardBody([
                dcc.Graph(figure=gender_fig)
            ])
        ])
    ])
], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.H2("COVID-19 Age Group-wise Cases", className="text-center mb-4")
        ])
    ]),
    
    dbc.Row([
    dbc.Col([
        dbc.Card([
            dbc.CardHeader("Age Group-wise COVID-19 Cases (Global)"),
            dbc.CardBody([
                dcc.Graph(figure=age_fig)
            ])
        ])
    ])
], className="mb-4"),

    dbc.Row([
        dbc.Col([html.H2("COVID-19 Outcomes by Continent", className="text-center mb-4")])
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Deaths vs Recoveries by Continent"),
                dbc.CardBody([
                    dcc.Graph(figure=death_vs_recovery_fig),
                ])
            ])
        ])
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.H2("COVID-19 Global Data", className="text-center mb-4")
        ])
    ]),

    dbc.Row([
    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Total Cases", className="card-title"),
            html.H2(f"{int(global_total_cases):,}", className="card-text text-primary")
        ])
    ], color="light", outline=True), width=3),

    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Total Deaths", className="card-title"),
            html.H2(f"{int(global_total_deaths):,}", className="card-text text-danger")
        ])
    ], color="light", outline=True), width=3),

    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Total Recovered", className="card-title"),
            html.H2(f"{int(global_total_recovered):,}", className="card-text text-success")
        ])
    ], color="light", outline=True), width=3),

    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Total Vaccinations", className="card-title"),
            html.H2(f"{int(global_total_vaccinations):,}", className="card-text text-info")
        ])
    ], color="light", outline=True), width=3),
], className="mb-4")

    
], fluid=True)







# -----------> RUN SERVER
if __name__ == '__main__':
    app.run(debug=True)