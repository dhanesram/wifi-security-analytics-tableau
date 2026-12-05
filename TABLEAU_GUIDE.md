# Tableau visualization guide

This project uses **Tableau** as the visualization tool. Flask/Python cleans the data and offers a CSV for Tableau; the charts are created in Tableau Desktop or Tableau Public.

## Connect Tableau
1. Run the Flask app and load your records.
2. Click **Download Tableau CSV** to download `wifi_tableau_data.csv`.
3. Open Tableau Desktop or Tableau Public.
4. Choose **Connect > Text file** and select the downloaded CSV.
5. Check that `SCAN_DATE` is a Date/DateTime, `SIGNAL` and `RISK_SCORE` are numeric, and `RISK_LEVEL` / `SECURITY` are dimensions.
6. Create worksheets using the ideas below, then assemble them into a dashboard.

## Suggested dashboard layout
Top KPI tiles:
- Total Networks: `COUNTD([BSSID])` (or `COUNT([SSID])` if each row is one unique scan)
- High Risk Networks: `SUM(IIF([RISK_LEVEL] = "High", 1, 0))`
- High Risk %: `SUM(IIF([RISK_LEVEL] = "High", 1, 0)) / COUNT([SSID])`
- Average Risk Score: `AVG([RISK_SCORE])`
- Average Signal: `AVG([SIGNAL])`

Charts:
1. **Risk Distribution**: `RISK_LEVEL` on Color and `Number of Records` on Angle; use a pie/donut chart.
2. **Networks by Security Type**: `SECURITY` on Columns and `Number of Records` on Rows; sort descending and use bar chart.
3. **Risk Score by Security Type**: `SECURITY` on Columns, `AVG(RISK_SCORE)` on Rows, `RISK_LEVEL` on Color.
4. **Signal Strength Distribution**: `SIGNAL` on Columns, `Number of Records` on Rows; choose Histogram.
5. **Scan Trend**: `SCAN_DATE` on Columns (Day or Week), `Number of Records` on Rows; line chart.
6. **Detailed Records**: SSID, BSSID, SECURITY, SIGNAL, RISK_SCORE, RISK_LEVEL, SCAN_DATE in a table.

Dashboard filters:
- Scan date
- Risk level
- Security type

Add filter actions so selecting a chart category filters the other worksheets. Use clear titles, labels, and a consistent risk color scheme. Do not publish actual nearby network identifiers or sensitive scan data to a public Tableau workbook.

## Calculated fields
Create these in Tableau (Analysis > Create Calculated Field):

**High Risk Flag**
```
IF [RISK_LEVEL] = "High" THEN 1 ELSE 0 END
```

**Risk Category Sort**
```
CASE [RISK_LEVEL]
WHEN "High" THEN 3
WHEN "Medium" THEN 2
WHEN "Low" THEN 1
ELSE 0
END
```

**High Risk Percentage**
```
SUM([High Risk Flag]) / COUNT([SSID])
```

Format High Risk Percentage as Percentage.

## Run the Flask data-prep app
```
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000, then download the Tableau CSV.

## Data fields expected
SSID, BSSID, SIGNAL or SIGNAL_STRENGTH/RSSI, SECURITY or SECURITY_TYPE, RISK_SCORE or SCORE, RISK_LEVEL or RISK, SCAN_DATE or TIMESTAMP/CREATED_AT.

Update `ORACLE_QUERY` to match the real table and field names in the original Wi-Fi project. Never commit database credentials.
