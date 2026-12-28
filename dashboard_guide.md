# Power BI dashboard

## 1. Load
Get Data > Text/CSV > `sessions.csv` and `events.csv`.
Relationship: sessions[session_id] 1 -> * events[session_id].

## 2. Calculated columns (on sessions)
    Hour = HOUR(sessions[session_start])
    Time of Day = SWITCH(TRUE(), sessions[Hour]<6,"1. Night", sessions[Hour]<12,"2. Morning", sessions[Hour]<18,"3. Afternoon", "4. Evening")

Set events[step_name] > Sort by column > step_no.

## 3. Measures
    Users = DISTINCTCOUNT(events[session_id])
    Carts = CALCULATE([Users], events[step_no] = 2)
    Purchases = CALCULATE([Users], events[step_no] = 6)
    Abandonment % = DIVIDE([Carts] - [Purchases], [Carts])
    Step Drop-off % =
    VAR s = SELECTEDVALUE(events[step_no])
    VAR prev = CALCULATE([Users], REMOVEFILTERS(events[step_no], events[step_name]), events[step_no] = s - 1)
    RETURN IF(s > 1, DIVIDE(prev - [Users], prev))

Format both % measures as percentages.

## 4. One-page layout
- Top: cards for Carts, Purchases, Abandonment %
- Left: Funnel visual (step_name, Users)
- Right: table (step_name, Users, Step Drop-off %)
- Bottom: bar charts by device and category, line chart by Hour
- Slicers: device, category, Time of Day
