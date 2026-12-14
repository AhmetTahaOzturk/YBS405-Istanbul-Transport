"""YBS405 Project - Istanbul public transport usage patterns (IBB Hourly Public Transport Data Set).
Usage: python analyze.py <csv> [<csv> ...]   (raw monthly files from data.ibb.gov.tr)
Reads the big files in chunks, cleans them, writes small aggregated tables + charts."""
import sys, os, re
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))
AGG, CH = os.path.join(OUT, "data_aggregated"), os.path.join(OUT, "charts")
MODE = {1: "Road (bus etc.)", 2: "Rail", 3: "Marine"}
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
COLS = ["transition_date", "transition_hour", "transport_type_id", "road_type", "line_name",
        "town", "product_kind", "number_of_passage", "number_of_passenger"]

def clean(df):
    n0 = len(df)
    df = df.dropna(subset=["transition_date", "transition_hour", "transport_type_id", "number_of_passenger"])
    df["transition_hour"] = pd.to_numeric(df["transition_hour"], errors="coerce")
    df["number_of_passenger"] = pd.to_numeric(df["number_of_passenger"], errors="coerce")
    df["number_of_passage"] = pd.to_numeric(df["number_of_passage"], errors="coerce")
    df = df[df["transition_hour"].between(0, 23) & (df["number_of_passenger"] > 0)]
    df["line_name"] = df["line_name"].astype(str).str.strip()
    df["town"] = df["town"].astype(str).str.strip().str.upper()
    return df, n0 - len(df)

def run(files):
    parts = {k: [] for k in ["hour", "line", "town", "prod"]}
    rows = dropped = 0
    for f in files:
        for ch in pd.read_csv(f, usecols=COLS, dtype=str, chunksize=2_000_000):
            rows += len(ch)
            ch, d = clean(ch); dropped += d
            ch["month"] = ch["transition_date"].str[:7]
            g = ["month", "transition_date", "transition_hour", "transport_type_id"]
            parts["hour"].append(ch.groupby(g)["number_of_passenger"].sum().reset_index())
            parts["line"].append(ch.groupby(["month", "transport_type_id", "line_name"])["number_of_passenger"].sum().reset_index())
            parts["town"].append(ch.groupby(["month", "town"])["number_of_passenger"].sum().reset_index())
            parts["prod"].append(ch.groupby(["month", "product_kind"])["number_of_passenger"].sum().reset_index())
        print("read", f, flush=True)
    res = {}
    for k, v in parts.items():
        d = pd.concat(v)
        res[k] = d.groupby([c for c in d.columns if c != "number_of_passenger"])["number_of_passenger"].sum().reset_index()
    h = res["hour"]
    # the published monthly files can end mid-month / mid-day: keep only fully covered days
    cov = h.groupby("transition_date")["transition_hour"].agg(lambda x: x.astype(int).nunique())
    full = cov[cov >= 22].index
    partial = sorted(set(cov.index) - set(full))
    h = h[h["transition_date"].isin(full)].copy()
    global PARTIAL; PARTIAL = partial
    h["transport_type_id"] = h["transport_type_id"].astype(int)
    h["mode"] = h["transport_type_id"].map(MODE)
    h["date"] = pd.to_datetime(h["transition_date"])
    h["weekday"] = h["date"].dt.dayofweek
    h["day_type"] = h["weekday"].map(lambda x: "Weekend" if x >= 5 else "Weekday")
    h["hour"] = h["transition_hour"].astype(int)
    h = h.rename(columns={"number_of_passenger": "passengers"})
    h[["month", "transition_date", "hour", "mode", "day_type", "weekday", "passengers"]].to_csv(f"{AGG}/hourly_by_mode.csv", index=False)
    for k in ["line", "town", "prod"]:
        res[k].to_csv(f"{AGG}/{k}_totals.csv", index=False)
    charts(h, res, rows, dropped)

def charts(h, res, rows, dropped):
    plt.rcParams.update({"figure.figsize": (9, 4.8), "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
    months = sorted(h["month"].unique())
    lines = [f"Raw rows read: {rows:,}", f"Rows dropped in cleaning: {dropped:,}",
             f"Months: {', '.join(months)}", f"Days used: {h['transition_date'].nunique()} ({h['transition_date'].min()} .. {h['transition_date'].max()}); partial days dropped: {', '.join(PARTIAL) or 'none'}", f"Total validations (passengers): {h['passengers'].sum():,}", ""]

    # 1 hourly profile weekday vs weekend (average per day)
    days = h.groupby("day_type")["date"].nunique()
    hp = h.groupby(["day_type", "hour"])["passengers"].sum().reset_index()
    hp["avg_per_day"] = hp.apply(lambda r: r["passengers"] / days[r["day_type"]], axis=1)
    fig, ax = plt.subplots()
    for t, c in [("Weekday", "#1f5fa8"), ("Weekend", "#d9822b")]:
        s = hp[hp.day_type == t]; ax.plot(s["hour"], s["avg_per_day"] / 1000, marker="o", color=c, label=t)
    ax.set(xlabel="Hour of day", ylabel="Avg validations per day (thousand)", title="Hourly profile: weekday vs weekend", xticks=range(0, 24, 2))
    ax.legend(); fig.tight_layout(); fig.savefig(f"{CH}/01_hourly_weekday_weekend.png", dpi=150); plt.close(fig)
    wd = hp[hp.day_type == "Weekday"].sort_values("avg_per_day", ascending=False)
    lines.append("Weekday peak hours: " + ", ".join(f"{int(r.hour):02d}:00 ({r.avg_per_day:,.0f}/day)" for r in wd.head(3).itertuples()))
    we = hp[hp.day_type == "Weekend"].sort_values("avg_per_day", ascending=False)
    lines.append("Weekend peak hours: " + ", ".join(f"{int(r.hour):02d}:00 ({r.avg_per_day:,.0f}/day)" for r in we.head(3).itertuples()))

    # 2 day of week
    dd = h.groupby(["weekday", "date"])["passengers"].sum().reset_index().groupby("weekday")["passengers"].mean()
    fig, ax = plt.subplots(); ax.bar([DAYS[i] for i in dd.index], dd.values / 1e6, color="#1f5fa8")
    ax.set(ylabel="Avg validations per day (million)", title="Average daily ridership by day of week"); fig.tight_layout()
    fig.savefig(f"{CH}/02_day_of_week.png", dpi=150); plt.close(fig)
    lines.append("Avg daily validations by weekday: " + ", ".join(f"{DAYS[i]} {v:,.0f}" for i, v in dd.items()))
    lines.append(f"Weekend vs weekday average: {dd[[5,6]].mean()/dd[[0,1,2,3,4]].mean()-1:+.1%}")

    # 3 mode share
    ms = h.groupby("mode")["passengers"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(6, 5)); ax.pie(ms.values, labels=ms.index, autopct="%1.1f%%", colors=["#1f5fa8", "#d9822b", "#4aa37a"], startangle=90)
    ax.set_title("Share of validations by transport mode"); fig.tight_layout(); fig.savefig(f"{CH}/03_mode_share.png", dpi=150); plt.close(fig)
    lines.append("Mode share: " + ", ".join(f"{k} {v/ms.sum():.1%}" for k, v in ms.items()))

    # 4 mode by hour (weekday)
    mh = h[h.day_type == "Weekday"].groupby(["hour", "mode"])["passengers"].sum().unstack().fillna(0)
    fig, ax = plt.subplots(); mh.plot.area(ax=ax, color=["#1f5fa8", "#d9822b", "#4aa37a"][:mh.shape[1]], alpha=.85)
    ax.set(xlabel="Hour", ylabel="Validations (all weekdays)", title="Weekday ridership by hour and mode"); fig.tight_layout()
    fig.savefig(f"{CH}/04_mode_by_hour.png", dpi=150); plt.close(fig)

    # 5 busiest lines
    ln = res["line"].groupby("line_name")["number_of_passenger"].sum().sort_values(ascending=False)
    ln = ln[~ln.index.isin(["nan", ""])]
    top = ln.head(15)[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.5)); ax.barh(top.index, top.values / 1e3, color="#1f5fa8")
    ax.set(xlabel="Validations (thousand)", title="15 busiest lines"); fig.tight_layout(); fig.savefig(f"{CH}/05_top_lines.png", dpi=150); plt.close(fig)
    lines.append("Top 10 lines: " + ", ".join(f"{k} ({v:,})" for k, v in ln.head(10).items()))

    # 6 districts
    tw = res["town"].groupby("town")["number_of_passenger"].sum().sort_values(ascending=False)
    tw = tw[~tw.index.isin(["NAN", "", "UNKNOWN", "BILINMIYOR"])].head(12)[::-1]
    fig, ax = plt.subplots(figsize=(9, 5)); ax.barh(tw.index, tw.values / 1e3, color="#4aa37a")
    ax.set(xlabel="Validations (thousand)", title="Top 12 districts by validations"); fig.tight_layout(); fig.savefig(f"{CH}/06_top_districts.png", dpi=150); plt.close(fig)
    lines.append("Top districts: " + ", ".join(f"{k} ({v:,})" for k, v in tw[::-1].head(5).items()))

    # 7 fare type
    pk = res["prod"].groupby("product_kind")["number_of_passenger"].sum().sort_values(ascending=False).head(8)[::-1]
    fig, ax = plt.subplots(); ax.barh(pk.index, pk.values / 1e6, color="#d9822b"); ax.set(xlabel="Validations (million)", title="Card / fare type")
    fig.tight_layout(); fig.savefig(f"{CH}/07_fare_type.png", dpi=150); plt.close(fig)

    # 8 month comparison if >1 month
    if len(months) > 1:
        mm = h.groupby(["month", "day_type"]).agg(p=("passengers", "sum"), d=("date", "nunique")).reset_index()
        mm["avg"] = mm.p / mm.d
        pv = mm.pivot(index="month", columns="day_type", values="avg")
        fig, ax = plt.subplots(); pv.plot.bar(ax=ax, color=["#d9822b", "#1f5fa8"][:pv.shape[1]] if list(pv.columns) == ["Weekend", "Weekday"] else None, rot=0)
        ax.set(ylabel="Avg validations per day", title="Month comparison"); fig.tight_layout(); fig.savefig(f"{CH}/08_month_comparison.png", dpi=150); plt.close(fig)
        lines.append("Monthly avg per day: " + "; ".join(f"{m}: weekday {pv.loc[m].get('Weekday',0):,.0f}, weekend {pv.loc[m].get('Weekend',0):,.0f}" for m in pv.index))
    open(f"{OUT}/findings.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    run(sys.argv[1:])
