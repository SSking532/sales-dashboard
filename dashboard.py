import dash
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px

# Load data
df = pd.read_csv("data/sales.csv")

# Create app
app = dash.Dash(__name__)

# Layout
app.layout = html.Div([
    html.H1("Sales & Revenue Dashboard"),

    # Filters
    html.Div([
        html.Label("Select Product:"),
        dcc.Dropdown(
            options=[{"label": p, "value": p} for p in df["Product"].unique()],
            value=None,
            id="product-filter",
            multi=True
        ),
        html.Label("Select Region:"),
        dcc.Dropdown(
            options=[{"label": r, "value": r} for r in df["Region"].unique()],
            value=None,
            id="region-filter",
            multi=True
        ),
        html.Label("Select Date Range:"),
        dcc.DatePickerRange(
            id="date-filter",
            start_date=df["Date"].min(),
            end_date=df["Date"].max()
        )
    ], style={"margin-bottom": "20px"}),

    # KPI cards
    html.Div(id="kpi-cards"),

    # Charts
    dcc.Graph(id="revenue-trend"),
    dcc.Graph(id="top-products"),
    dcc.Graph(id="regional-sales")
])

# Callbacks
@app.callback(
    [Output("kpi-cards", "children"),
     Output("revenue-trend", "figure"),
     Output("top-products", "figure"),
     Output("regional-sales", "figure")],
    [Input("product-filter", "value"),
     Input("region-filter", "value"),
     Input("date-filter", "start_date"),
     Input("date-filter", "end_date")]
)
def update_dashboard(selected_products, selected_regions, start_date, end_date):
    # Filter data
    dff = df[(df["Date"] >= start_date) & (df["Date"] <= end_date)]
    if selected_products:
        dff = dff[dff["Product"].isin(selected_products)]
    if selected_regions:
        dff = dff[dff["Region"].isin(selected_regions)]

    # KPIs
    total_sales = dff["Sales"].sum()
    total_revenue = dff["Revenue"].sum()
    avg_order_value = (total_revenue / total_sales) if total_sales else 0

    kpi_cards = html.Div([
        html.H3(f"Total Sales: {total_sales}"),
        html.H3(f"Total Revenue: {total_revenue}"),
        html.H3(f"Avg Order Value: {avg_order_value:.2f}")
    ])

    # Revenue trend
    revenue_trend = px.line(dff, x="Date", y="Revenue", title="Revenue Trend")

    # Top products
    top_products = px.bar(
        dff.groupby("Product")["Revenue"].sum().reset_index(),
        x="Product", y="Revenue", title="Top Products"
    )

    # Regional sales
    regional_sales = px.bar(
        dff.groupby("Region")["Revenue"].sum().reset_index(),
        x="Region", y="Revenue", title="Regional Sales"
    )

    return kpi_cards, revenue_trend, top_products, regional_sales

if __name__ == "__main__":
    app.run(debug=True)

