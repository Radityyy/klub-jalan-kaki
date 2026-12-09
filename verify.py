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
