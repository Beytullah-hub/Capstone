"""Retention Action Optimizer:
WP2 risk skorunu beklenen is degerine (EV) cevirir, kapasite senaryolarini
risk-sirali vs EV-sirali karsilastirir, aksiyon kurallari uretir.

Varsayimlar (raporda acik):
  SAVE_RATE = 0.22   # jest goreli kurtarma orani (T1 %10.2 -> T3 %8.0, gozlemsel!)
  REMAIN    = 25     # kurtarilan musterinin beklenen kalan omru (ay) ~ 1 / aylik hazard (%4)
  COST      = 5 + 0.10 * fatura  # arama maliyeti + jest (bir faturanin %10'u, tek seferlik)
"""
import duckdb, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SAVE_RATE, REMAIN = 0.22, 25.0

sc = pd.read_parquet('analysis/wp2_test_scores.parquet')  # customer_id, m, score, leaves_next, bill_amount
sc['retention_cost'] = 5.0 + 0.10 * sc.bill_amount
sc['ev'] = sc.score * sc.bill_amount * REMAIN * SAVE_RATE - sc.retention_cost

# ---- kapasite tablosu: iki siralama, gerceklesen sonuclarla
def capacity_table(df, sort_col):
    rows = []
    for k in (0.05, 0.10, 0.15, 0.20):
        tgt, caught, bill_at_risk, saved_ltv, cost = 0, 0, 0.0, 0.0, 0.0
        for m, g in df.groupby('m'):
            top = g.nlargest(int(len(g) * k), sort_col)
            tgt += len(top)
            lv = top[top.leaves_next == 1]
            caught += len(lv)
            bill_at_risk += lv.bill_amount.sum()
            saved_ltv += lv.bill_amount.sum() * SAVE_RATE * REMAIN
            cost += top.retention_cost.sum()
        n_months = df.m.nunique()
        rows.append({
            'kapasite': f'top %{int(k*100)}',
            'aranan_kisi_ay': round(tgt / n_months),
            'yakalanan_churn': caught,
            'recall': round(caught / df.leaves_next.sum(), 3),
            'riskteki_aylik_fatura': round(bill_at_risk / n_months),
            'kurtarilan_LTV_net': round((saved_ltv - cost) / n_months),
        })
    return pd.DataFrame(rows)

t_risk = capacity_table(sc, 'score')
t_ev = capacity_table(sc, 'ev')
print('=== RISK sirali ===');  print(t_risk.to_string(index=False))
print('=== EV sirali ===');    print(t_ev.to_string(index=False))
print()
cmp = t_risk[['kapasite']].copy()
cmp['LTV_risk'] = t_risk.kurtarilan_LTV_net
cmp['LTV_ev'] = t_ev.kurtarilan_LTV_net
cmp['kazanc_%'] = ((t_ev.kurtarilan_LTV_net / t_risk.kurtarilan_LTV_net - 1) * 100).round(1)
print('=== EV siralamasinin katkisi (ayni kapasite, net kurtarilan LTV/ay) ===')
print(cmp.to_string(index=False))

# ---- kapasite egrisi figuru
def curve(df, sort_col, pts=40):
    ks = np.linspace(0.01, 0.30, pts)
    vals = []
    for k in ks:
        vs = []
        for m, g in df.groupby('m'):
            top = g.nlargest(int(len(g) * k), sort_col)
            lv = top[top.leaves_next == 1]
            vs.append(lv.bill_amount.sum() * SAVE_RATE * REMAIN - top.retention_cost.sum())
        vals.append(np.mean(vs))
    return ks * 100, np.array(vals) / 1000

plt.rcParams.update({'figure.dpi': 130, 'axes.grid': True, 'grid.alpha': 0.3,
                     'axes.spines.top': False, 'axes.spines.right': False})
fig, ax = plt.subplots(figsize=(8, 4.5))
x1, y1 = curve(sc, 'score'); x2, y2 = curve(sc, 'ev')
ax.plot(x1, y1, lw=2.2, color='#95a5a6', label='Risk skoruna gore sirala')
ax.plot(x2, y2, lw=2.5, color='#1a6faf', label='Beklenen degere (EV) gore sirala')
best = x2[np.argmax(y2)]
ax.axvline(best, color='#c44e52', ls=':', lw=1.5)
ax.text(best + 0.5, y2.min() + 5, f'optimum kapasite ~%{best:.0f}', color='#c44e52', fontsize=9)
ax.set_xlabel('Aranan musteri orani (%)')
ax.set_ylabel('Net kurtarilan LTV (bin birim/ay)')
ax.set_title('Ayni cagri kapasitesi, daha cok kurtarilan gelir: EV siralamasi')
ax.legend(loc='lower right')
fig.tight_layout(); fig.savefig('analysis/figs/action_capacity_curve.png', bbox_inches='tight')
print('saved figs/action_capacity_curve.png')

# ---- aksiyon kurallari: son test ayi (202511) icin oncelik listesi
con = duckdb.connect('analysis/bundlekom.duckdb')
last_m = int(sc.m.max())
month = sc[sc.m == last_m].copy()
flags = con.execute(f"""
SELECT customer_id,
  max(CASE WHEN problem_category IN ('roaming','coverage') THEN 1 ELSE 0 END) tech_killer,
  max(CASE WHEN problem_category = 'billing' THEN 1 ELSE 0 END) billing_cmp,
  max(CASE WHEN problem_subcategory IN ('sim_activation','esim_setup','device_unlock','tethering_issue',
        'data_limit_exceeded','voicemail_issue','firmware_issue','roaming_activation','roaming_charges',
        'plan_mismatch','unexpected_fee') THEN 1 ELSE 0 END) selfserve_cmp
FROM complaints
WHERE CAST(substr(billing_year_month,1,4) AS INT)*12 + CAST(substr(billing_year_month,5,2) AS INT) = {last_m}
GROUP BY 1""").df()
month = month.merge(flags, on='customer_id', how='left').fillna(0)
med_bill = month.bill_amount.median()

def action(r):
    if r.score > 0.15 and r.tech_killer:                 return 'teknik oncelik + jest'
    if r.score > 0.15 and (r.billing_cmp or r.bill_amount > med_bill): return 'VIP kanal + jest'
    if r.score > 0.15:                                   return 'jest teklifi'
    if r.score > 0.07 and r.selfserve_cmp:               return 'bot / self-servis yonlendir'
    if r.score > 0.07:                                   return 'cozum sonrasi jest dusun'
    return 'standart akis'

month['action'] = month.apply(action, axis=1)
month = month.sort_values('ev', ascending=False)
out_cols = ['customer_id', 'm', 'score', 'bill_amount', 'ev', 'action']
month[out_cols].to_parquet('analysis/action_priority_list.parquet', index=False)
print('saved action_priority_list.parquet |', len(month), 'musteri | ay:', last_m)
print(month.action.value_counts().to_string())
print()
print('=== ornek: EV listesinin ilk 8 satiri ===')
print(month[out_cols].head(8).round(3).to_string(index=False))

json.dump({'assumptions': {'save_rate': SAVE_RATE, 'remain_months': REMAIN, 'cost': '5 + 0.10*fatura'},
           'risk_sorted': t_risk.to_dict('records'), 'ev_sorted': t_ev.to_dict('records')},
          open('analysis/wp4_action_optimizer_results.json', 'w'), indent=1)
print('saved wp4_action_optimizer_results.json')
