from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent

def clean_data():
    raw=pd.read_csv(ROOT/'data_raw.csv',dtype=str,keep_default_na=False)
    d=raw.drop_duplicates().copy(); duplicate_count=len(raw)-len(d)
    assert not d.order_id.duplicated().any(), 'Conflicting IDs require review'
    dates=d.order_date.str.strip(); d['order_date']=pd.to_datetime(dates,format='%Y-%m-%d',errors='coerce').fillna(pd.to_datetime(dates,format='%d.%m.%Y',errors='coerce'))
    d['order_value_kzt']=pd.to_numeric(d.order_value_kzt.str.replace(r'\s|KZT','',regex=True),errors='coerce')
    d['weight_kg']=pd.to_numeric(d.weight_kg.str.replace('kg','',regex=False).str.strip().str.replace(',','.',regex=False),errors='coerce')
    d['delivery_route']=d.delivery_route.str.strip().str.lower().map({'city':'City','город':'City','kazakhstan':'Kazakhstan','казахстан':'Kazakhstan'})
    d['origin_city']=d.origin_city.str.strip().str.title()
    valid=d.order_date.between('2026-01-01','2026-06-30') & d.order_value_kzt.between(3000,30000) & d.weight_kg.between(.2,15) & d.delivery_route.notna() & d.origin_city.isin(['Almaty','Astana','Shymkent']) & d.product_category.ne('')
    invalid=d.loc[~valid].copy(); invalid.to_csv(ROOT/'excluded_rows.csv',index=False)
    d=d.loc[valid].copy(); d['order_value_kzt']=d.order_value_kzt.astype(int)
    assert (d.cohort.value_counts()==600).all()
    assert ((d.cohort=='threshold_below') == d.order_value_kzt.between(3000,4999)).all()
    assert ((d.cohort=='threshold_above') == d.order_value_kzt.between(5000,6999)).all()
    assert (d.loc[d.cohort.str.startswith('route'),'weight_kg']>5).all()
    def band(r):
        v,w=r.order_value_kzt,r.weight_kg
        if v<10000: return 'value_0_999' if v<1000 else 'value_1000_2999' if v<3000 else 'value_3000_4999' if v<5000 else 'value_5000_9999'
        return 'weight_le_5' if w<=5 else 'weight_gt5_le15' if w<=15 else 'weight_gt15_le30' if w<=30 else 'weight_gt30_le60' if w<=60 else 'weight_gt60_le100' if w<=100 else 'weight_gt100'
    tariff=pd.read_csv(ROOT/'tariff_reference.csv').set_index('band')
    d['tariff_band']=d.apply(band,axis=1)
    d['delivery_fee_ex_vat_kzt']=[tariff.loc[b,'city_ex_vat_kzt' if r=='City' else 'national_ex_vat_kzt'] for b,r in zip(d.tariff_band,d.delivery_route)]
    d['delivery_fee_inc_vat_kzt']=(d.delivery_fee_ex_vat_kzt*1.16).round(2)
    d['delivery_burden_pct']=100*d.delivery_fee_inc_vat_kzt/d.order_value_kzt
    d=d.sort_values('order_id').reset_index(drop=True)
    assert d.shape==(2400,12) and not d.isna().any().any() and not d.duplicated().any()
    d.to_csv(ROOT/'data_clean.csv',index=False,float_format='%.8f')
    # IQR flags by cohort: valid extremes are retained; no arbitrary trimming.
    outliers={}
    for c,g in d.groupby('cohort'):
        q1,q3=g.delivery_burden_pct.quantile([.25,.75]); iqr=q3-q1
        outliers[c]=int(((g.delivery_burden_pct<q1-1.5*iqr)|(g.delivery_burden_pct>q3+1.5*iqr)).sum())
    audit={'raw_rows':len(raw),'duplicates_removed':duplicate_count,'invalid_removed':len(invalid),'clean_rows':len(d),'columns':len(d.columns),'remaining_missing':int(d.isna().sum().sum()),'iqr_flags_retained':outliers}
    return d,audit

def run_tests(d):
    results=[]
    for name,high,low in [('H1: 5,000 KZT threshold','threshold_above','threshold_below'),('H2: national versus city','route_national','route_city')]:
        a=d.loc[d.cohort==high,'delivery_burden_pct']; b=d.loc[d.cohort==low,'delivery_burden_pct']
        t=stats.ttest_ind(a,b,equal_var=False,alternative='two-sided')
        va=a.var(ddof=1)/len(a); vb=b.var(ddof=1)/len(b); se=np.sqrt(va+vb); df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1)); diff=a.mean()-b.mean(); crit=stats.t.ppf(.975,df)
        results.append(dict(test=name,group_a=high,group_b=low,n_a=len(a),n_b=len(b),mean_a_pct=a.mean(),mean_b_pct=b.mean(),difference_pp=diff,ci95_low_pp=diff-crit*se,ci95_high_pp=diff+crit*se,t_stat=t.statistic,df=df,p_value=t.pvalue,decision='H0 rejected' if t.pvalue<.05 else 'H0 not rejected',supports_direction=bool(t.pvalue<.05 and diff>0)))
    r=pd.DataFrame(results); r.to_csv(ROOT/'hypothesis_results.csv',index=False); return r

def make_chart(d):
    order=['threshold_below','threshold_above','route_city','route_national']; means=d.groupby('cohort').delivery_burden_pct.mean().reindex(order)
    fig,ax=plt.subplots(figsize=(8,4)); bars=ax.bar(['3,000–4,999\nCity','5,000–6,999\nCity','10–30k\nCity','10–30k\nNational'],means,color=['#7894ad','#174c69','#7894ad','#174c69']); ax.bar_label(bars,fmt='%.2f%%',padding=3); ax.set_ylabel('Mean delivery charge / order value (%)'); ax.set_title('Delivery burden under published 2026 tariffs'); ax.set_ylim(0,max(means)*1.24); ax.spines[['top','right']].set_visible(False); fig.text(.5,.01,'Simulated orders; actual public tariff schedule. n = 600 per group.',ha='center',fontsize=9); fig.tight_layout(rect=[0,.05,1,1]); fig.savefig(ROOT/'delivery_burden.png',dpi=160); plt.close(fig)

if __name__=='__main__':
    d,audit=clean_data(); print(audit); print(run_tests(d).to_string(index=False)); make_chart(d)
