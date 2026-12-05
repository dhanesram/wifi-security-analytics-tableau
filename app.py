import os
from flask import Flask, render_template, request, send_file
from analytics import load_data, apply_filters, build_summary, export_filtered_csv

app = Flask(__name__)

@app.route("/")
def dashboard():
    df = load_data()
    filtered = apply_filters(
        df, request.args.get("date_from", ""), request.args.get("date_to", ""),
        request.args.get("risk", "All"), request.args.get("security", "All")
    )
    return render_template(
        "dashboard.html",
        summary=build_summary(filtered),
        risks=["All"] + sorted(df["RISK_LEVEL"].dropna().unique().tolist()),
        securities=["All"] + sorted(df["SECURITY"].dropna().unique().tolist()),
        date_from=request.args.get("date_from", ""),
        date_to=request.args.get("date_to", ""),
        risk=request.args.get("risk", "All"),
        security=request.args.get("security", "All"),
        rows=filtered.head(100).to_dict(orient="records"),
        total_available=len(df)
    )

@app.route("/tableau-data")
def tableau_data():
    df = load_data()
    filtered = apply_filters(
        df, request.args.get("date_from", ""), request.args.get("date_to", ""),
        request.args.get("risk", "All"), request.args.get("security", "All")
    )
    path = export_filtered_csv(filtered)
    return send_file(path, as_attachment=True, download_name="wifi_tableau_data.csv")

if __name__ == "__main__":
    app.run(debug=True)
