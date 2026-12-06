"""Global Education Inequality — standalone Dash application."""
import os
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
from dash import Dash, html, dcc, Input, Output

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "global_education.db"
if not DB_PATH.is_file():
    raise FileNotFoundError(f"Required database not found: {DB_PATH}")

# Import interactive visualization libraries
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# Set the default visualization theme
pio.templates.default = "plotly_white"

# Define consistent colors for education indicators
SECONDARY_COLOR = "#2563EB"
TERTIARY_COLOR = "#0D9488"

# Define the logical order of income groups
INCOME_ORDER = [
    "Low income",
    "Lower middle income",
    "Upper middle income",
    "High income"
]

# Define colors for income groups
INCOME_COLORS = {
    "Low income": "#E76F51",
    "Lower middle income": "#E9C46A",
    "Upper middle income": "#2A9D8F",
    "High income": "#457B9D"
}

def create_trend_chart(data):
    """Create an interactive chart of annual enrollment trends."""

    # Calculate annual averages and valid observation counts
    trends = (
        data.groupby("year", as_index=False)
        .agg(
            avg_secondary=("secondary_enrollment", "mean"),
            avg_tertiary=("tertiary_enrollment", "mean"),
            secondary_count=("secondary_enrollment", "count"),
            tertiary_count=("tertiary_enrollment", "count")
        )
        .sort_values("year")
    )

    fig = go.Figure()

    # Secondary enrollment trend
    fig.add_trace(
        go.Scatter(
            x=trends["year"],
            y=trends["avg_secondary"],
            mode="lines+markers",
            name="Secondary Enrollment",
            line=dict(color=SECONDARY_COLOR, width=3),
            marker=dict(size=6),
            customdata=trends["secondary_count"],
            hovertemplate=(
                "Year: %{x}<br>"
                "Enrollment: %{y:.2f}%<br>"
                "Valid observations: %{customdata}"
                "<extra></extra>"
            )
        )
    )

    # Tertiary enrollment trend
    fig.add_trace(
        go.Scatter(
            x=trends["year"],
            y=trends["avg_tertiary"],
            mode="lines+markers",
            name="Tertiary Enrollment",
            line=dict(color=TERTIARY_COLOR, width=3),
            marker=dict(size=6),
            customdata=trends["tertiary_count"],
            hovertemplate=(
                "Year: %{x}<br>"
                "Enrollment: %{y:.2f}%<br>"
                "Valid observations: %{customdata}"
                "<extra></extra>"
            )
        )
    )

    # Customize chart layout
    fig.update_layout(
        title="Global Educational Enrollment Trends",
        xaxis_title="Year",
        yaxis_title="Average Gross Enrollment Ratio (%)",
        legend_title="Education Level",
        hovermode="x unified",
        height=500,
        template="plotly_white",
        margin=dict(l=60, r=30, t=80, b=60)
    )

    fig.update_xaxes(dtick=2)
    fig.update_yaxes(rangemode="tozero")

    return fig

def create_income_chart(data):
    """Create a grouped bar chart comparing enrollment by income group."""

    # Retain the four standard World Bank income groups
    filtered = data[data["income_group"].isin(INCOME_ORDER)]

    # Calculate average enrollment and observation counts
    summary = (
        filtered.groupby("income_group", as_index=False)
        .agg(
            avg_secondary=("secondary_enrollment", "mean"),
            avg_tertiary=("tertiary_enrollment", "mean"),
            secondary_count=("secondary_enrollment", "count"),
            tertiary_count=("tertiary_enrollment", "count"),
            country_count=("country_code", "nunique")
        )
    )

    fig = go.Figure()

    # Secondary enrollment bars
    fig.add_trace(
        go.Bar(
            x=summary["income_group"],
            y=summary["avg_secondary"],
            name="Secondary Enrollment",
            marker_color=SECONDARY_COLOR,
            customdata=summary[
                ["secondary_count", "country_count"]
            ].to_numpy(),
            hovertemplate=(
                "Income group: %{x}<br>"
                "Average enrollment: %{y:.2f}%<br>"
                "Valid observations: %{customdata[0]}<br>"
                "Economies in group: %{customdata[1]}"
                "<extra></extra>"
            )
        )
    )

    # Tertiary enrollment bars
    fig.add_trace(
        go.Bar(
            x=summary["income_group"],
            y=summary["avg_tertiary"],
            name="Tertiary Enrollment",
            marker_color=TERTIARY_COLOR,
            customdata=summary[
                ["tertiary_count", "country_count"]
            ].to_numpy(),
            hovertemplate=(
                "Income group: %{x}<br>"
                "Average enrollment: %{y:.2f}%<br>"
                "Valid observations: %{customdata[0]}<br>"
                "Economies in group: %{customdata[1]}"
                "<extra></extra>"
            )
        )
    )

    # Customize chart layout
    fig.update_layout(
        title="Educational Enrollment by Income Group",
        xaxis_title="World Bank Income Group",
        yaxis_title="Average Gross Enrollment Ratio (%)",
        legend_title="Education Level",
        barmode="group",
        bargap=0.25,
        height=500,
        template="plotly_white",
        margin=dict(l=60, r=30, t=80, b=60)
    )

    # Apply a logical income group order
    fig.update_xaxes(
        categoryorder="array",
        categoryarray=INCOME_ORDER
    )

    fig.update_yaxes(rangemode="tozero")

    return fig

import numpy as np

INDICATOR_LABELS = {
    "secondary_enrollment": "Secondary Enrollment",
    "tertiary_enrollment": "Tertiary Enrollment",
    "enrollment_gap": "Enrollment Gap"
}

def create_scatter_chart(data, indicator="tertiary_enrollment"):
    """Explore the association between GDP and enrollment."""

    indicator_label = INDICATOR_LABELS[indicator]

    # Retain valid observations for both variables
    filtered = data.dropna(
        subset=["gdp_per_capita", indicator]
    ).copy()

    filtered = filtered[
        filtered["gdp_per_capita"] > 0
    ].copy()

    # Handle empty filter results
    if filtered.empty:
        fig = go.Figure()

        fig.add_annotation(
            text="No data available for the selected filters.",
            showarrow=False
        )

        fig.update_layout(
            title="GDP per Capita and Educational Access",
            template="plotly_white",
            height=500
        )

        return fig

    # Create the interactive scatter plot
    fig = px.scatter(
        filtered,
        x="gdp_per_capita",
        y=indicator,
        color="income_group",
        color_discrete_map=INCOME_COLORS,
        category_orders={
            "income_group": INCOME_ORDER
        },
        hover_name="country_name",
        hover_data={
            "year": True,
            "region": True,
            "income_group": True,
            "gdp_per_capita": ":,.2f",
            indicator: ":.2f"
        },
        log_x=True,
        opacity=0.55,
        labels={
            "gdp_per_capita": "GDP per Capita (Constant 2015 US$)",
            indicator: f"{indicator_label} (%)",
            "income_group": "Income Group",
            "year": "Year",
            "region": "Region"
        }
    )

    # Calculate log-transformed GDP
    x = np.log10(
        filtered["gdp_per_capita"].to_numpy()
    )

    y = filtered[indicator].to_numpy()

    # Add an overall OLS regression trendline
    if len(filtered) >= 2 and np.std(x) > 0:

        slope, intercept = np.polyfit(x, y, 1)

        x_line = np.linspace(
            x.min(), x.max(), 100
        )

        y_line = slope * x_line + intercept

        fig.add_trace(
            go.Scatter(
                x=10 ** x_line,
                y=y_line,
                mode="lines",
                name="Overall OLS Trend",
                line=dict(
                    color="#334155",
                    width=3,
                    dash="dash"
                ),
                hoverinfo="skip"
            )
        )

    # Calculate Pearson correlation
    if (
        len(filtered) >= 2
        and np.std(x) > 0
        and np.std(y) > 0
    ):
        correlation = np.corrcoef(x, y)[0, 1]
        correlation_text = f"{correlation:.3f}"
    else:
        correlation_text = "N/A"

    # Display statistical information
    fig.add_annotation(
        x=0.02,
        y=0.98,
        xref="paper",
        yref="paper",
        text=(
            f"Pearson r (log GDP): {correlation_text}"
            f"<br>Observations: {len(filtered):,}"
        ),
        showarrow=False,
        align="left",
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#CBD5E1",
        borderwidth=1,
        borderpad=6
    )

    # Customize the chart layout
    fig.update_layout(
        title=f"GDP per Capita and {indicator_label}",
        xaxis_title="GDP per Capita (Constant 2015 US$, Log Scale)",
        yaxis_title=(
            "Enrollment Gap (Percentage Points)"
            if indicator == "enrollment_gap"
            else f"{indicator_label} (%)"
        ),
        legend_title="Income Group",
        height=550,
        template="plotly_white",
        margin=dict(l=60, r=30, t=80, b=60)
    )

    return fig

def create_map_chart(
    data,
    indicator="tertiary_enrollment",
    year=2020
):
    """Create an interactive world map of educational access."""

    indicator_label = INDICATOR_LABELS[indicator]

    # Filter data by the selected year and indicator
    filtered = data.loc[
        data["year"] == year
    ].dropna(subset=[indicator]).copy()

    # Define the appropriate measurement unit
    unit = (
        "Percentage Points"
        if indicator == "enrollment_gap"
        else "%"
    )

    # Handle empty filter results
    if filtered.empty:
        fig = go.Figure()

        fig.add_annotation(
            text="No data available for the selected filters.",
            showarrow=False
        )

        fig.update_layout(
            title=f"{indicator_label} in {year}",
            template="plotly_white",
            height=550
        )

        return fig

    # Use a consistent color range across years
    if indicator == "enrollment_gap":
        color_limit = max(
            abs(data[indicator].min()),
            abs(data[indicator].max()),
            1
        )

        color_range = [-color_limit, color_limit]
        color_scale = "RdBu"

    else:
        color_range = [
            0,
            max(100, data[indicator].max())
        ]

        color_scale = "Viridis"

    # Create the interactive choropleth map
    fig = px.choropleth(
        filtered,
        locations="country_code",
        locationmode="ISO-3",
        color=indicator,
        hover_name="country_name",
        hover_data={
            "country_code": False,
            "region": True,
            "income_group": True,
            "year": True,
            indicator: ":.2f",
            "gdp_per_capita": ":,.2f"
        },
        color_continuous_scale=color_scale,
        range_color=color_range,
        projection="natural earth",
        labels={
            indicator: f"{indicator_label} ({unit})",
            "region": "Region",
            "income_group": "Income Group",
            "year": "Year",
            "gdp_per_capita": "GDP per Capita (US$)"
        }
    )

    # Customize geographic appearance
    fig.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#94A3B8",
        showcountries=True,
        countrycolor="#FFFFFF",
        showland=True,
        landcolor="#E5E7EB",
        showocean=True,
        oceancolor="#F8FAFC"
    )

    # Customize chart layout
    fig.update_layout(
        title=f"Global Distribution of {indicator_label} ({year})",
        height=550,
        template="plotly_white",
        coloraxis_colorbar=dict(
            title=unit,
            thickness=15,
            len=0.75
        ),
        margin=dict(l=20, r=20, t=80, b=30)
    )

    return fig

def create_box_chart(
    data,
    indicator="tertiary_enrollment"
):
    """Compare educational distributions across income groups."""

    indicator_label = INDICATOR_LABELS[indicator]

    unit = (
        "Percentage Points"
        if indicator == "enrollment_gap"
        else "%"
    )

    # Retain valid observations and standard income groups
    filtered = data.loc[
        data["income_group"].isin(INCOME_ORDER)
    ].dropna(subset=[indicator]).copy()

    # Handle empty filter results
    if filtered.empty:
        fig = go.Figure()

        fig.add_annotation(
            text="No data available for the selected filters.",
            showarrow=False
        )

        fig.update_layout(
            title=f"Distribution of {indicator_label}",
            template="plotly_white",
            height=550
        )

        return fig

    # Create the interactive box plot
    fig = px.box(
        filtered,
        x="income_group",
        y=indicator,
        color="income_group",
        color_discrete_map=INCOME_COLORS,
        category_orders={
            "income_group": INCOME_ORDER
        },
        points="outliers",
        hover_name="country_name",
        hover_data={
            "year": True,
            "region": True,
            indicator: ":.2f"
        },
        labels={
            "income_group": "World Bank Income Group",
            indicator: f"{indicator_label} ({unit})",
            "year": "Year",
            "region": "Region"
        }
    )

    # Display mean and standard deviation
    fig.update_traces(
        boxmean="sd",
        quartilemethod="linear",
        marker=dict(size=5, opacity=0.65)
    )

    # Calculate valid observation counts
    counts = filtered.groupby("income_group")[indicator].count()

    # Display sample sizes in the category labels
    fig.update_xaxes(
        categoryorder="array",
        categoryarray=INCOME_ORDER,
        tickmode="array",
        tickvals=INCOME_ORDER,
        ticktext=[
            f"{group}<br>(n={counts.get(group, 0):,})"
            for group in INCOME_ORDER
        ]
    )

    # Customize chart layout
    fig.update_layout(
        title=f"Distribution of {indicator_label} by Income Group",
        xaxis_title="World Bank Income Group",
        yaxis_title=f"{indicator_label} ({unit})",
        legend_title="Income Group",
        showlegend=True,
        height=550,
        template="plotly_white",
        margin=dict(l=60, r=30, t=80, b=90)
    )

    return fig

app = Dash(__name__, assets_folder=str(BASE_DIR / "assets"))
app.title = "Global Education Inequality"
server = app.server

# Define a reusable function to retrieve dashboard data
def load_dashboard_data():
    query = """
    SELECT
        e.country_code,
        c.country_name,
        c.region,
        c.income_group,
        e.year,
        e.secondary_enrollment,
        e.tertiary_enrollment,
        e.gdp_per_capita,
        e.enrollment_gap,
        e.log_gdp_per_capita
    FROM education_indicators AS e
    INNER JOIN countries AS c
        ON e.country_code = c.country_code
    ORDER BY e.country_code, e.year
    """

    # Retrieve data directly from the SQLite database
    with sqlite3.connect(DB_PATH) as connection:
        data = pd.read_sql_query(query, connection)

    return data


# Load the dashboard dataset
app_data = load_dashboard_data()

# Generate available geographic regions
available_regions = sorted(
    app_data["region"].dropna().unique().tolist()
)

# Generate income groups in logical order
available_income_groups = [
    group for group in INCOME_ORDER
    if group in app_data["income_group"].unique()
]

# Determine the available year range
min_year = int(app_data["year"].min())
max_year = int(app_data["year"].max())

# Define available education indicators
EDUCATION_OPTIONS = [
    {
        "label": "Secondary Enrollment",
        "value": "secondary_enrollment"
    },
    {
        "label": "Tertiary Enrollment",
        "value": "tertiary_enrollment"
    }
]

fig_trends = create_trend_chart(app_data)
fig_income = create_income_chart(app_data)
fig_scatter = create_scatter_chart(app_data)
fig_map = create_map_chart(app_data)
fig_box = create_box_chart(app_data)

# Define the dashboard header
dashboard_header = html.Div(
    [
        html.P(
            "GLOBAL EDUCATION ANALYTICS",
            className="header-eyebrow"
        ),

        html.H1(
            "Global Education Inequality",
            className="header-title"
        ),

        html.P(
            "Exploring educational access and economic "
            "disparities across the world.",
            className="header-subtitle"
        ),

        html.P(
            "World Bank Open Data | 2000-2023",
            className="header-source"
        )
    ],
    className="dashboard-header"
)


# Define a reusable KPI card component
def create_kpi_card(title, value, description, card_id, color):

    return html.Div(
        [
            html.P(
                title,
                className="kpi-title"
            ),

            html.H2(
                value,
                id=card_id,
                className="kpi-value",
                style={"color": color}
            ),

            html.P(
                description,
                className="kpi-description"
            )
        ],
        className="kpi-card",
        style={"borderTop": f"4px solid {color}"}
    )


# Calculate initial summary statistics
initial_economies = app_data["country_code"].nunique()

initial_records = len(app_data)

initial_secondary = app_data[
    "secondary_enrollment"
].mean()

initial_tertiary = app_data[
    "tertiary_enrollment"
].mean()


# Construct the KPI card container
kpi_container = html.Div(
    [
        create_kpi_card(
            "Economies Covered",
            f"{initial_economies:,}",
            "Unique economies in the selected data",
            "kpi-economies",
            "#457B9D"
        ),

        create_kpi_card(
            "Country-Year Records",
            f"{initial_records:,}",
            "Available country-year observations",
            "kpi-records",
            "#457B9D"
        ),

        create_kpi_card(
            "Average Secondary Enrollment",
            f"{initial_secondary:.1f}%",
            "Mean gross enrollment ratio",
            "kpi-secondary",
            SECONDARY_COLOR
        ),

        create_kpi_card(
            "Average Tertiary Enrollment",
            f"{initial_tertiary:.1f}%",
            "Mean gross enrollment ratio",
            "kpi-tertiary",
            TERTIARY_COLOR
        )
    ],
    className="kpi-container"
)

# Construct the interactive dashboard control panel
control_panel = html.Div(
    [
        html.H2(
            "Explore the Data",
            className="section-title"
        ),

        html.P(
            "Customize the filters below to explore "
            "educational inequality across countries and time.",
            className="section-description"
        ),

        # Geographic and economic filters
        html.Div(
            [
                # Geographic region dropdown
                html.Div(
                    [
                        html.Label("Geographic Region"),

                        dcc.Dropdown(
                            id="region-filter",
                            options=[
                                {"label": region, "value": region}
                                for region in available_regions
                            ],
                            value=available_regions.copy(),
                            multi=True,
                            clearable=True,
                            placeholder="Select geographic regions"
                        )
                    ],
                    className="filter-item"
                ),

                # Income group dropdown
                html.Div(
                    [
                        html.Label("Income Group"),

                        dcc.Dropdown(
                            id="income-filter",
                            options=[
                                {"label": group, "value": group}
                                for group in available_income_groups
                            ],
                            value=available_income_groups.copy(),
                            multi=True,
                            clearable=True,
                            placeholder="Select income groups"
                        )
                    ],
                    className="filter-item"
                ),

                # Education indicator selection
                html.Div(
                    [
                        html.Label("Education Level"),

                        dcc.RadioItems(
                            id="education-filter",
                            options=EDUCATION_OPTIONS,
                            value="tertiary_enrollment",
                            inline=False,
                            className="education-radio"
                        )
                    ],
                    className="filter-item"
                )
            ],
            className="filter-grid"
        ),

        # Year range slider
        html.Div(
            [
                html.Label("Year Range"),

                dcc.RangeSlider(
                    id="year-filter",
                    min=min_year,
                    max=max_year,
                    step=1,
                    value=[min_year, max_year],
                    marks={
                        year: str(year)
                        for year in sorted(
                            set(
                                list(range(min_year, max_year + 1, 5))
                                + [max_year]
                            )
                        )
                    },
                    allowCross=False,
                    tooltip={
                        "placement": "bottom",
                        "always_visible": False
                    }
                )
            ],
            className="year-filter-container"
        )
    ],
    className="control-panel"
)

# Create a reusable container for dashboard charts
def create_chart_card(graph_id, figure):
    return html.Div(
        [
            dcc.Graph(
                id=graph_id,
                figure=figure,
                config={
                    "displaylogo": False,
                    "responsive": True
                },
                responsive=True
            )
        ],
        className="chart-card"
    )


# Construct the dashboard visualization layout
chart_layout = html.Div(
    [
        # Section 1: Historical and socioeconomic comparisons
        html.H2(
            "Historical and Socioeconomic Comparisons",
            className="section-title"
        ),

        html.Div(
            [
                create_chart_card(
                    "trend-chart",
                    fig_trends
                ),

                create_chart_card(
                    "income-chart",
                    fig_income
                )
            ],
            className="chart-grid"
        ),

        # Section 2: Geographic distribution
        html.H2(
            "Geographic Distribution",
            className="section-title"
        ),

        html.Div(
            [
                create_chart_card(
                    "map-chart",
                    fig_map
                )
            ],
            className="full-width-chart"
        ),

        # Section 3: Economic relationships and variability
        html.H2(
            "Economic Relationships and Enrollment Variability",
            className="section-title"
        ),

        html.Div(
            [
                create_chart_card(
                    "scatter-chart",
                    fig_scatter
                ),

                create_chart_card(
                    "box-chart",
                    fig_box
                )
            ],
            className="chart-grid"
        )
    ],
    className="visualization-section"
)

# Create the dashboard footer
dashboard_footer = html.Footer(
    [
        html.P(
            "Data Source: World Bank Open Data | "
            "Analysis Period: 2000–2023"
        ),

        html.P(
            "Gross enrollment ratios may exceed 100%. "
            "Missing observations are excluded from relevant calculations. "
            "Reported averages are unweighted."
        ),

        html.P(
            "Income groups reflect the retrieved World Bank classifications. "
            "Observed relationships do not imply causation."
        ),

        html.P(
            "HUDM 5001 | Comprehensive Final Project | "
            "Teachers College, Columbia University"
        ),

        html.A(
            "Explore World Bank Open Data",
            href="https://data.worldbank.org/",
            target="_blank"
        )
    ],
    className="dashboard-footer"
)

# Assemble all dashboard components
app.layout = html.Div(
    [
        dashboard_header,
        kpi_container,
        control_panel,
        chart_layout,
        dashboard_footer
    ],
    className="dashboard-container"
)

def filter_dashboard_data(
    data,
    selected_regions=None,
    selected_income_groups=None,
    selected_years=None
):
    # Preserve the original dataset
    filtered_data = data.copy()

    # Apply geographic region filter
    if selected_regions:
        if isinstance(selected_regions, str):
            selected_regions = [selected_regions]

        filtered_data = filtered_data[
            filtered_data["region"].isin(selected_regions)
        ]

    # Apply income group filter
    if selected_income_groups:
        if isinstance(selected_income_groups, str):
            selected_income_groups = [selected_income_groups]

        filtered_data = filtered_data[
            filtered_data["income_group"].isin(
                selected_income_groups
            )
        ]

    # Apply year range filter
    if selected_years is not None:
        start_year, end_year = selected_years

        filtered_data = filtered_data[
            filtered_data["year"].between(
                start_year, end_year
            )
        ]

    return filtered_data

def calculate_kpis(data):

    country_count = data["country_code"].nunique()
    record_count = len(data)

    avg_secondary = data["secondary_enrollment"].mean()
    avg_tertiary = data["tertiary_enrollment"].mean()

    return (
        f"{country_count:,}",
        f"{record_count:,}",
        f"{avg_secondary:.2f}%" if pd.notna(avg_secondary) else "N/A",
        f"{avg_tertiary:.2f}%" if pd.notna(avg_tertiary) else "N/A"
    )

@app.callback(
    [
        Output("kpi-economies", "children"),
        Output("kpi-records", "children"),
        Output("kpi-secondary", "children"),
        Output("kpi-tertiary", "children")
    ],
    [
        Input("region-filter", "value"),
        Input("income-filter", "value"),
        Input("year-filter", "value")
    ]
)
def update_kpis(
    selected_regions,
    selected_income_groups,
    selected_years
):
    # Filter the dataset based on user selections
    filtered_data = filter_dashboard_data(
        app_data,
        selected_regions,
        selected_income_groups,
        selected_years
    )

    # Return updated KPI values
    return calculate_kpis(filtered_data)

import plotly.graph_objects as go

def create_empty_figure(title):
    fig = go.Figure()

    fig.add_annotation(
        text="No data available for the selected filters.",
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(size=16, color="gray")
    )

    fig.update_layout(
        title=title,
        template="plotly_white",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False)
    )

    return fig

@app.callback(
    [
        Output("trend-chart", "figure"),
        Output("income-chart", "figure"),
        Output("map-chart", "figure"),
        Output("scatter-chart", "figure"),
        Output("box-chart", "figure")
    ],
    [
        Input("region-filter", "value"),
        Input("income-filter", "value"),
        Input("education-filter", "value"),
        Input("year-filter", "value")
    ]
)
def update_charts(
    selected_regions,
    selected_income_groups,
    selected_indicator,
    selected_years
):
    # Apply dashboard filters
    filtered_data = filter_dashboard_data(
        app_data,
        selected_regions,
        selected_income_groups,
        selected_years
    )

    # Handle empty datasets
    if filtered_data.empty:
        return (
            create_empty_figure("Historical Enrollment Trends"),
            create_empty_figure("Enrollment by Income Group"),
            create_empty_figure("Global Enrollment Map"),
            create_empty_figure("GDP and Educational Enrollment"),
            create_empty_figure("Enrollment Distribution")
        )

    # Validate the selected education indicator
    if selected_indicator not in [
        "secondary_enrollment",
        "tertiary_enrollment"
    ]:
        selected_indicator = "tertiary_enrollment"

    # Generate comparison charts
    enrollment_data = filtered_data.dropna(
        subset=["secondary_enrollment", "tertiary_enrollment"],
        how="all"
    )

    if not enrollment_data.empty:
        trend_fig = create_trend_chart(filtered_data)
        income_fig = create_income_chart(filtered_data)
    else:
        trend_fig = create_empty_figure(
            "Historical Enrollment Trends"
        )
        income_fig = create_empty_figure(
            "Enrollment by Income Group"
        )

    # Identify valid observations for the selected indicator
    valid_data = filtered_data.dropna(
        subset=[selected_indicator]
    )

    # Generate the geographic map
    if not valid_data.empty:
        map_year = int(valid_data["year"].max())

        map_fig = create_map_chart(
            filtered_data,
            indicator=selected_indicator,
            year=map_year
        )
    else:
        map_fig = create_empty_figure(
            "Global Enrollment Map"
        )

    # Generate the GDP scatter plot
    scatter_data = filtered_data.dropna(
        subset=[
            "log_gdp_per_capita",
            selected_indicator
        ]
    )

    if (
        len(scatter_data) >= 3
        and scatter_data["log_gdp_per_capita"].nunique() > 1
        and scatter_data[selected_indicator].nunique() > 1
    ):
        scatter_fig = create_scatter_chart(
            scatter_data,
            indicator=selected_indicator
        )
    else:
        scatter_fig = create_empty_figure(
            "GDP and Educational Enrollment"
        )

    # Generate the enrollment distribution chart
    if not valid_data.empty:
        box_fig = create_box_chart(
            filtered_data,
            indicator=selected_indicator
        )
    else:
        box_fig = create_empty_figure(
            "Enrollment Distribution"
        )

    return (
        trend_fig,
        income_fig,
        map_fig,
        scatter_fig,
        box_fig
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8050")), debug=False)
