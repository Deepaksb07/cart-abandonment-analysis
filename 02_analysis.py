from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parents[1]
sessions = pd.read_csv(ROOT/"data/sessions.csv", parse_dates=["session_start"])
events = pd.read_csv(ROOT/"data/events.csv")

# Run the SQL file
con = sqlite3.connect(":memory:")
sessions.to_sql("sessions", con, index=False)
events.to_sql("events", con, index=False)
for stmt in (ROOT/"sql/analysis.sql").read_text().split(";"):
    if not stmt.strip():
        continue
    cur = con.execute(stmt)
    if cur.description:
        print(pd.DataFrame(cur.fetchall(), columns=[c[0] for c in cur.description]).to_string(index=False), "\n")

df = sessions.merge(events.groupby("session_id").step_no.max().rename("last_step"), on="session_id")
df["hour"] = df.session_start.dt.hour
carts = df[df.last_step >= 2].copy()
carts["abandoned"] = (carts.last_step < 6).astype(int)

def save(series, title, ylabel, name, kind="bar"):
    ax = series.plot(kind=kind, figsize=(8, 4.5), title=title)
    ax.set_ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(ROOT/"outputs"/name, dpi=150)
    plt.close()

funnel = events.groupby(["step_no", "step_name"]).size().droplevel(0)
save(funnel, "Checkout funnel", "Sessions", "funnel.png")
for col in ["device", "category"]:
    save(carts.groupby(col).abandoned.mean().mul(100).sort_values(), f"Abandonment by {col}", "%", f"{col}.png")
    p = chi2_contingency(pd.crosstab(carts[col], carts.abandoned))[1]
    print(f"Chi-square test, {col}: p-value = {p:.2g}")
save(carts.groupby("hour").abandoned.mean().mul(100), "Abandonment by hour", "%", "hour.png", "line")
