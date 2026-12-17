"""Recreate the scenario inputs and intentionally dirty raw file. No real orders."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
rng=np.random.default_rng(20261217)
rows=[]
for cohort,lo,hi,route,wl,wh in [('threshold_below',3000,4999,'City',.2,4.9),('threshold_above',5000,6999,'City',.2,4.9),('route_city',10000,30000,'City',5.01,15),('route_national',10000,30000,'Kazakhstan',5.01,15)]:
    for j in range(600):
        rows.append([f'SIM{len(rows)+1:05d}',(pd.Timestamp('2026-01-01')+pd.Timedelta(days=int(rng.integers(0,181)))).strftime('%Y-%m-%d'),cohort,rng.choice(['Almaty','Astana','Shymkent']),rng.choice(['Home goods','Accessories','Sports goods'] if cohort.startswith('threshold') else ['Home goods','Sports goods','Small appliances']),route,int(rng.integers(lo,hi+1)),round(float(rng.uniform(wl,wh)),2)])
cols=['order_id','order_date','cohort','origin_city','product_category','delivery_route','order_value_kzt','weight_kg']
raw=pd.DataFrame(rows,columns=cols).astype({'order_value_kzt':str,'weight_kg':str})
# Realistic formatting issues, intentionally injected for cleaning practice.
for i in range(0,2400,31): raw.loc[i,'order_value_kzt']=f"{int(raw.loc[i,'order_value_kzt']):,}".replace(',',' ')+' KZT'
for i in range(1,2400,37): raw.loc[i,'weight_kg']=raw.loc[i,'weight_kg'].replace('.',',')+' kg'
for i in range(2,2400,41): raw.loc[i,'delivery_route']=' город ' if raw.loc[i,'delivery_route']=='City' else ' казахстан '
for i in range(3,2400,43): raw.loc[i,'order_date']=pd.Timestamp(raw.loc[i,'order_date']).strftime('%d.%m.%Y')
for i in range(4,2400,47): raw.loc[i,'origin_city']=' '+raw.loc[i,'origin_city'].lower()+' '
# Add incomplete/impossible records with distinct IDs; no invented imputation.
bad=raw.iloc[100:112].copy(); bad['order_id']=[f'BAD{i:03}' for i in range(12)]
bad.iloc[:4,bad.columns.get_loc('order_value_kzt')]=''; bad.iloc[4:8,bad.columns.get_loc('weight_kg')]='-2'; bad.iloc[8:,bad.columns.get_loc('order_date')]='invalid'
raw=pd.concat([raw,bad,raw.iloc[200:224]],ignore_index=True).sample(frac=1,random_state=2026).reset_index(drop=True)
raw.to_csv(ROOT/'data_raw.csv',index=False)
print(f'Raw: {len(raw)} rows')
