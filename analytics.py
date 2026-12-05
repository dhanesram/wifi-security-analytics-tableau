import os
import tempfile
import pandas as pd

def load_data():
    source = os.getenv("DATA_SOURCE", "csv").lower()
    if source == "oracle":
        import oracledb
        conn = oracledb.connect(
            user=os.getenv("ORACLE_USER"),
            password=os.getenv("ORACLE_PASSWORD"),
            dsn=os.getenv("ORACLE_DSN", "localhost:1521/XEPDB1")
        )
        query = os.getenv(
            "ORACLE_QUERY",
            "SELECT SSID, BSSID, SIGNAL, SECURITY, RISK_SCORE, RISK_LEVEL, SCAN_DATE FROM WIFI_NETWORKS"
        )
        try:
            df = pd.read_sql(query, conn)
        finally:
            conn.close()
    else:
        path = os.getenv("CSV_PATH", "data/wifi_history.csv")
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"CSV not found: {path}. Export scan history from your original project "
                "and save it as data/wifi_history.csv. See README."
            )
        df = pd.read_csv(path)

    df.columns = [str(c).strip().upper() for c in df.columns]
    aliases = {
        "SIGNAL_STRENGTH": "SIGNAL", "RSSI": "SIGNAL",
        "SECURITY_TYPE": "SECURITY", "AUTH": "SECURITY",
        "SCORE": "RISK_SCORE", "RISK": "RISK_LEVEL",
        "MAC": "BSSID", "NETWORK_NAME": "SSID",
        "TIMESTAMP": "SCAN_DATE", "CREATED_AT": "SCAN_DATE",
        "DATE_SCANNED": "SCAN_DATE"
    }
    df = df.rename(columns={c: aliases[c] for c in df.columns if c in aliases})
    for col in ["SSID", "BSSID", "SECURITY", "RISK_LEVEL"]:
        if col not in df.columns:
            df[col] = "Unknown"
    for col in ["SIGNAL", "RISK_SCORE", "SCAN_DATE"]:
        if col not in df.columns:
            df[col] = pd.NA

    df["SIGNAL"] = pd.to_numeric(df["SIGNAL"], errors="coerce")
    df["RISK_SCORE"] = pd.to_numeric(df["RISK_SCORE"], errors="coerce")
    df["SCAN_DATE"] = pd.to_datetime(df["SCAN_DATE"], errors="coerce")
    df["RISK_LEVEL"] = df["RISK_LEVEL"].astype(str).str.title()
    df["SECURITY"] = df["SECURITY"].astype(str).str.upper()
    df["SSID"] = df["SSID"].fillna("[Hidden]").astype(str)
    df["BSSID"] = df["BSSID"].fillna("Unknown").astype(str)
    df["DATA_QUALITY_MISSING_SIGNAL"] = df["SIGNAL"].isna()
    df["DATA_QUALITY_MISSING_RISK_SCORE"] = df["RISK_SCORE"].isna()
    df["HIGH_RISK_FLAG"] = df["RISK_LEVEL"].eq("High")
    return df.drop_duplicates()

def apply_filters(df, date_from, date_to, risk, security):
    out = df.copy()
    if date_from and out["SCAN_DATE"].notna().any():
        out = out[out["SCAN_DATE"] >= pd.Timestamp(date_from)]
    if date_to and out["SCAN_DATE"].notna().any():
        out = out[out["SCAN_DATE"] < pd.Timestamp(date_to) + pd.Timedelta(days=1)]
    if risk and risk != "All":
        out = out[out["RISK_LEVEL"] == risk]
    if security and security != "All":
        out = out[out["SECURITY"] == security]
    return out

def build_summary(df):
    total = len(df)
    high = int(df["RISK_LEVEL"].eq("High").sum())
    medium = int(df["RISK_LEVEL"].eq("Medium").sum())
    low = int(df["RISK_LEVEL"].eq("Low").sum())
    avg_signal = df["SIGNAL"].mean()
    avg_score = df["RISK_SCORE"].mean()
    return {
        "total": total, "high": high, "medium": medium, "low": low,
        "avg_signal": round(float(avg_signal), 1) if pd.notna(avg_signal) else "N/A",
        "avg_score": round(float(avg_score), 1) if pd.notna(avg_score) else "N/A",
        "high_pct": round(high * 100 / total, 1) if total else 0
    }

def export_filtered_csv(df):
    fd, path = tempfile.mkstemp(suffix=".csv", prefix="wifi_tableau_")
    os.close(fd)
    df.to_csv(path, index=False)
    return path
