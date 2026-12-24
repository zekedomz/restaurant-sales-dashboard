# Restaurant Sales Dashboard

An Excel dashboard and SQL analysis that answer three questions a restaurant manager asks: which days are busiest, whether staffing matches demand, and which menu items make the most money.

**The data is made up.** I work in hot pot restaurants, so the setting is familiar, but no real restaurant's numbers are used here.

![Dashboard preview](dashboard/preview.png)

## What the analysis shows

1. **Staffing doesn't follow demand.** From 6 PM to 9 PM, each scheduled server handles 1.16 orders per hour. From 2 PM to 5 PM, it's 0.23. Moving some afternoon hours to dinner would even that out without adding hours.
2. **Friday to Sunday brings in 60% of sales.** Saturday averages $6,139 a day, compared with $2,258 on Tuesday.
3. **Bestsellers aren't always the best earners.** Shrimp Plate is 4th in sales but 7th in gross profit, because it costs more to make. Udon Noodles has the best margin, at 82.2%.

I set up the random data with busier weekends and flat staffing on purpose, so these patterns were expected. The project shows the method, not a discovery about real restaurants.

## Using the dashboard

Open `dashboard/sales_dashboard.xlsx` and pick a month in the yellow cell. Every number and chart updates, because the dashboard is built from `SUMIFS` and `COUNTIFS` formulas on the data sheets.

## How it works

| File | What it does |
|---|---|
| `generate_data.py` | Creates 7,004 orders over six months, with a fixed seed so results repeat |
| `sql/schema.sql` | Four related tables with keys and checks |
| `sql/queries.sql` | Five commented queries using joins, CTEs and window functions |
| `run_analysis.py` | Loads the data into SQLite, confirms the totals agree, and prints every result |
| `build_dashboard.py` | Builds the Excel file |

```bash
pip install -r requirements.txt
python generate_data.py
python run_analysis.py
python build_dashboard.py
```

## What I'd add with real data

Labor cost per hour, wait times, and table turnover. Orders per server is only a rough measure of workload.

Built with help from Claude, an AI assistant.
