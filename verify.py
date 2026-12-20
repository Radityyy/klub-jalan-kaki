<<<<<<< HEAD
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))

def fmt_km(cm):
    return str((Decimal(int(cm)) / Decimal(100000)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)).replace(".", ",")

# 1. Verifikasi Epoch (Reviewer A #1)
for ep in [1792036320, 1792401660]:
    dt_wib = datetime.fromtimestamp(ep, tz=WIB)
    print(f"Epoch {ep} -> {dt_wib.strftime('%Y-%m-%d %H:%M:%S WIB')}")

# 2. Normalisasi Garmin (DEVICE_ID 4 -> 6, kumulatif -> delta per menit)
gdf = pd.read_csv("GARMIN_ACTIVITY_SAMPLE_202612181453.csv")
gdf["dt_wib"] = pd.to_datetime(gdf["TIMESTAMP"], unit="s", utc=True).dt.tz_convert(WIB)
gdf["date"] = gdf["dt_wib"].dt.strftime("%Y-%m-%d")
g_nov = gdf[(gdf["date"] >= "2026-11-01") & (gdf["date"] <= "2026-11-15")].copy()

norm_rows = []
for date_str, grp in g_nov.groupby("date"):
    grp = grp.sort_values("TIMESTAMP")
    prev_s, prev_d = 0, 0
    for _, row in grp.iterrows():
        sr, dr = int(row["STEPS"]), int(row["DISTANCE_CM"])
        ds = max(0, sr - prev_s) if sr >= 0 else 0
        dd = max(0, dr - prev_d) if dr >= 0 else 0
        if sr >= 0: prev_s = max(prev_s, sr)
        if dr >= 0: prev_d = max(prev_d, dr)
        norm_rows.append({"TIMESTAMP": int(row["TIMESTAMP"]), "DEVICE_ID": 6, "STEPS": ds, "DISTANCE_CM": dd})

g_norm = pd.DataFrame(norm_rows)

# 3. Gabung dengan Xiaomi/Redmi (1-15 Nov 2026)
xdf = pd.read_csv("Distanace_dan_Steps.csv", sep=";")
xdf["dt_wib"] = pd.to_datetime(xdf["TIMESTAMP"], unit="s", utc=True).dt.tz_convert(WIB)
xdf["date"] = xdf["dt_wib"].dt.strftime("%Y-%m-%d")
x_nov = xdf[(xdf["date"] >= "2026-11-01") & (xdf["date"] <= "2026-11-15")][["TIMESTAMP", "DEVICE_ID", "STEPS", "DISTANCE_CM"]]

combined = pd.concat([x_nov, g_norm], ignore_index=True).sort_values(["TIMESTAMP", "DEVICE_ID"])
combined.to_csv("MultiVendor_Redmi_Garmin_1_15_Nov_2026.csv", sep=";", index=False)
print(f"\nTersimpan: MultiVendor_Redmi_Garmin_1_15_Nov_2026.csv ({len(combined)} baris)")

# 4. Verifikasi Baseline 24 Jam vs 05.00-19.00 WIB
combined["dt_wib"] = pd.to_datetime(combined["TIMESTAMP"], unit="s", utc=True).dt.tz_convert(WIB)
combined["hour"] = combined["dt_wib"].dt.hour
win = combined[(combined["hour"] >= 5) & (combined["hour"] < 19)]
print(f"Total 24 jam STEPS: {combined['STEPS'].sum()} | Jendela 05-19 WIB STEPS: {win['STEPS'].sum()}")
print(f"Redmi DISTANCE_CM jendela: {win[win['DEVICE_ID'] != 6]['DISTANCE_CM'].sum()} cm -> {fmt_km(win[win['DEVICE_ID'] != 6]['DISTANCE_CM'].sum())} km")
=======
import csv
from datetime import datetime, timezone, timedelta
from collections import defaultdict

WIB = timezone(timedelta(hours=7))

def parse(ts): return datetime.fromtimestamp(int(ts), tz=WIB)

rows = []
with open('Distanace_dan_Steps.csv', encoding='utf-8') as f:
    reader = csv.reader(f, delimiter=';')
    header = next(reader)
    for r in reader:
        if len(r) < 4: continue
        try:
            ts = int(r[0]); dev = int(r[1]); st = int(r[2]); dist = int(r[3])
        except ValueError: continue
        dt = parse(ts)
        rows.append((dt, dev, st, dist))

print(f"Total baris: {len(rows)}")           # harus 147090
print(f"Total steps: {sum(r[2] for r in rows)}")   # harus 115778
print(f"Total dist_cm: {sum(r[3] for r in rows)}") # harus 7236500
print(f"Menit aktif (steps>0): {sum(1 for r in rows if r[2]>0)}")  # harus 2929

# Filter 1-15 Nov 2026, window 05-19 WIB
filtered = [r for r in rows
            if datetime(2026,11,1,tzinfo=WIB) <= r[0] < datetime(2026,11,16,tzinfo=WIB)
            and 5 <= r[0].hour <= 18]
print(f"\nWindow 1-15 Nov 05-19 WIB:")
print(f"  Langkah: {sum(r[2] for r in filtered)}")   # klaim paper: 27609
print(f"  Jarak km: {sum(r[3] for r in filtered)/100000:.3f}")  # klaim: 17.281

per_dev = defaultdict(lambda: [0,0,0])
for dt, dev, st, dist in filtered:
    per_dev[dev][0] += st; per_dev[dev][1] += dist
    if st > 0: per_dev[dev][2] += 1
for dev, (st, dist, mins) in sorted(per_dev.items()):
    print(f"  Device {dev}: {st} langkah, {dist/100000:.3f} km, {mins} menit aktif")
>>>>>>> 64769b079fc1fb5d121d05a4a762e1637744c404
