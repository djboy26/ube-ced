"""Download measured Danish wind and sun output, and the registered capacity, and sum them over Denmark.

    python3 fetch_measured.py /path/to/inputs/eds

Source: Energinet, Energi Data Service (api.energidataservice.dk), datasets ProductionConsumptionSettlement and CapacityPerMunicipality.
Writes measured.csv (hourly MWh: on = wind on land, of = wind at sea, pv = sun, use = gross consumption) and capacity.csv (MW by month).
The study used 2009 to 11 December 2026 23:00 UTC, downloaded on 22 December 2026. Energinet revises recent months, so later downloads can differ a little.
Everything comes in two requests (about 115 MB), because the service limits how often it can be asked.
"""
import json, os, sys, time, urllib.error, urllib.request
import pandas as pd

API = "https://api.energidataservice.dk/dataset/"
OUT = sys.argv[1]; END = "2026-12-12"
COLS = ("HourUTC,PriceArea,OffshoreWindLt100MW_MWh,OffshoreWindGe100MW_MWh,OnshoreWindLt50kW_MWh,OnshoreWindGe50kW_MWh,SolarPowerLt10kW_MWh,"
        "SolarPowerGe10Lt40kW_MWh,SolarPowerGe40kW_MWh,SolarPowerSelfConMWh,GrossConsumptionMWh")


def get(q):
    """one request, tried again when the service is busy; it answers 429 with the seconds to wait"""
    for i in range(8):
        try:
            with urllib.request.urlopen(API + q, timeout=300) as r:
                return pd.DataFrame(json.load(r)["records"])
        except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
            if i == 7: raise
            wait = int((getattr(err, "headers", None) or {}).get("Retry-After", 10)) + 2
            print(err, "- waiting", wait, "s", flush=True); time.sleep(wait)


d = get(f"ProductionConsumptionSettlement?limit=0&start=2009-01-01&end={END}&timezone=utc&columns={COLS}").drop_duplicates(["HourUTC", "PriceArea"])
d["HourUTC"] = pd.to_datetime(d.HourUTC)
c = [x for x in d if x.endswith("MWh")]
d[c] = d[c].apply(pd.to_numeric)
assert (d.groupby("HourUTC").size() == 2).all()          # western and eastern Denmark in every hour
g = d.groupby("HourUTC")[c].sum()
m = pd.DataFrame({"on": g.filter(like="Onshore").sum(axis=1), "of": g.filter(like="Offshore").sum(axis=1), "pv": g.filter(like="Solar").sum(axis=1), "use": g.GrossConsumptionMWh})
assert len(pd.date_range(m.index.min(), m.index.max(), freq="h")) == len(m)
k = get("CapacityPerMunicipality?limit=0&columns=Month,OffshoreWindCapacity,OnshoreWindCapacity,SolarPowerCapacity")
k["Month"] = pd.to_datetime(k.Month)
v = [x for x in k if "Capacity" in x]
k[v] = k[v].apply(pd.to_numeric)
os.makedirs(OUT, exist_ok=True)
m.to_csv(os.path.join(OUT, "measured.csv")); k.groupby("Month")[v].sum().to_csv(os.path.join(OUT, "capacity.csv"))
print(m.index.min(), "to", m.index.max(), len(m), "hours")
