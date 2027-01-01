"""How long could each Danish municipality keep basic needs running on its own renewable electricity and a store?
Code behind universalbasicenergy.org/when-the-grid-fails/ (MIT licence, Sourabh Jogalekar).
Needs: pip install numpy pandas requests pyarrow. Run: python reproduce.py   (first run downloads about 7 million hourly rows)
Population: pass a CSV with columns municipality_no, people_2026_scaled (municipalities.csv from the same page works: it also holds the provinces)."""
import json, os, sys
import numpy as np, pandas as pd

KWH_A_YEAR = dict(health=179.5226, water=92.8621, waste_hygiene=31.0250, communication=105.4084, food=242.5347,
                  home_electricity=263.0479, heating_systems=103.3938, transport=166.6020, clothing=11.6991, home=5.3475)
GRID_LOSS, EFF = .0705, .9          # share of supply lost in the grid; efficiency each way in the store
ESSENTIALS = ['health', 'water', 'waste_hygiene', 'communication']
SETS = dict(essentials=ESSENTIALS, essentials_food=ESSENTIALS + ['food'], all_basics=list(KWH_A_YEAR))

def month(y, m, folder='eds'):
    f = f'{folder}/{y}-{m:02d}.parquet'
    if not os.path.exists(f):
        import requests
        os.makedirs(folder, exist_ok=True)
        a, b = pd.Timestamp(y, m, 1), pd.Timestamp(y, m, 1) + pd.offsets.MonthBegin()
        r = requests.get('https://api.energidataservice.dk/dataset/ReCoverageMunicipality', timeout=300,
                         params=dict(start=f'{a:%Y-%m-%dT00:00}', end=f'{b:%Y-%m-%dT00:00}', timezone='UTC', limit=0))
        r.raise_for_status(); pd.DataFrame(r.json()['records']).to_parquet(f)
    return pd.read_parquet(f)

def store_needed(local, need, starts, hours):
    """Smallest store, full when the cut begins and never above that level, that leaves no shortage. All starts at once."""
    now = np.zeros(len(starts)); most = now.copy(); net = local - need
    for h in range(hours):
        x = net[starts + h]
        now = np.maximum(0, now + np.where(x < 0, -x / EFF, -x * EFF)); most = np.maximum(most, now)
    return most

if __name__ == '__main__':
    table = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else 'municipalities.csv').set_index('municipality_no')
    pop, province = table.people_2026_scaled, table.province
    d = pd.concat([month(y, m) for y in range(2019, 2027) for m in range(1, 13)]).dropna(subset=['MunicipalityNo'])
    d['MunicipalityNo'] = pd.to_numeric(d.MunicipalityNo); d['t'] = pd.to_datetime(d.HourUTC); d = d[d.MunicipalityNo.isin(pop.index)]
    local = d.pivot_table(index='t', columns='MunicipalityNo', values='REekWhKeep', aggfunc='sum').asfreq('h').interpolate()
    use = d.groupby('t').ConsumptionkWh.sum().asfreq('h').interpolate()
    local, use = local['2019':], use['2019':]
    shape = (use / use.groupby(use.index.year).transform('mean')).values      # the national load shape
    starts = np.arange(0, len(use) - 720, 3); out = {}
    for name, keys in SETS.items():
        need = sum(KWH_A_YEAR[k] for k in keys) / 8766 / (1 - GRID_LOSS) * shape
        for days in (1, 3, 7):
            out[f'store_{name}_{days}d_kwh_person'] = {m: round(float(np.quantile(store_needed(local[m].values / pop[m], need, starts, 24 * days), .99)), 3) for m in local}
            # the same store when each province shares its local output
            shared = {p: round(float(np.quantile(store_needed(local[list(g.index)].sum(axis=1).values / g.sum(), need, starts, 24 * days), .99)), 3)
                      for p, g in pop.groupby(province)}
            out[f'store_{name}_{days}d_shared_in_province_kwh_person'] = {m: shared[province[m]] for m in local}
    out = pd.DataFrame(out).rename_axis('municipality_no'); out.to_csv('result.csv'); print('written result.csv')
    print('municipalities that get through, with 4.6 kWh stored a person (electric cars half full):'); print((out <= 4.6).sum().to_string())
