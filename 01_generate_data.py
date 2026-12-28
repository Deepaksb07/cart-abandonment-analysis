"""Creates SYNTHETIC practice data (patterns are built in on purpose)."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
N = 20000
STEPS = ["Product View", "Add to Cart", "Checkout Start", "Shipping", "Payment", "Purchase"]
BASE = [0.45, 0.62, 0.78, 0.74, 0.80]  # chance of moving to the next step

device = rng.choice(["Mobile", "Desktop", "Tablet"], N, p=[0.60, 0.32, 0.08])
category = rng.choice(["Electronics", "Fashion", "Home", "Beauty", "Sports"], N)
hour_w = np.array([2,1,1,1,1,2,3,4,5,6,6,6,7,6,5,5,6,7,8,9,10,9,6,4], float)
hour = rng.choice(24, N, p=hour_w / hour_w.sum())
start = (pd.Timestamp("2026-09-01")
         + pd.to_timedelta(rng.integers(0, 90, N), unit="D")
         + pd.to_timedelta(hour, unit="h")
         + pd.to_timedelta(rng.integers(0, 3600, N), unit="s"))

sessions, events = [], []
for i in range(N):
    sid = i + 1
    sessions.append((sid, start[i], device[i], category[i]))
    for step, name in enumerate(STEPS, 1):
        events.append((sid, step, name))
        if step == len(STEPS):
            break
        p = BASE[step - 1]
        if device[i] == "Mobile" and step >= 3: p -= 0.09
        if category[i] == "Electronics" and step >= 2: p -= 0.06
        if hour[i] < 6: p -= 0.07
        if rng.random() > p:
            break

pd.DataFrame(sessions, columns=["session_id", "session_start", "device", "category"]).to_csv(ROOT/"data/sessions.csv", index=False)
pd.DataFrame(events, columns=["session_id", "step_no", "step_name"]).to_csv(ROOT/"data/events.csv", index=False)
print("Data saved:", N, "sessions,", len(events), "events")
