import duckdb, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

con = duckdb.connect('analysis/bundlekom.duckdb')
FIG = 'analysis/figs/'
plt.rcParams.update({'figure.dpi':130, 'axes.grid':True, 'grid.alpha':0.3, 'axes.spines.top':False, 'axes.spines.right':False})

def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG+name, bbox_inches='tight'); plt.close(fig); print('saved', name)

# ---- 1. Active base + revenue over time
df = con.execute("""SELECT billing_year_month ym, count(*) n, sum(bill_amount) rev
FROM spending GROUP BY 1 ORDER BY 1""").df()
x = range(len(df))
fig, ax1 = plt.subplots(figsize=(9,4))
ax1.plot(x, df.n/1000, color='#1a6faf', lw=2.5, label='Aktif musteri (bin)')
ax1.set_ylabel('Aktif musteri (bin)', color='#1a6faf'); ax1.set_ylim(0, 210)
ax2 = ax1.twinx(); ax2.grid(False)
ax2.plot(x, df.rev/1e6, color='#c44e52', lw=2.5, ls='--', label='Aylik gelir (M)')
ax2.set_ylabel('Aylik gelir (milyon birim)', color='#c44e52'); ax2.set_ylim(0, 10.5)
ax1.set_xticks(list(x)[::6]); ax1.set_xticklabels(df.ym[::6], rotation=45)
ax1.set_title('Aktif musteri tabani ve aylik gelir eriyor (Oca 2023 - Ara 2025)')
save(fig, '01_active_base_revenue.png')

# ---- 2. Monthly churn hazard by calendar month (definitive churn)
haz = con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
mx AS (SELECT customer_id, max(m) last_m FROM sp GROUP BY 1)
SELECT s.m, count(*) active,
  sum(CASE WHEN s.m = x.last_m AND x.last_m < 24312 THEN 1 ELSE 0 END) churn_events
FROM sp s JOIN mx x USING (customer_id) GROUP BY 1 ORDER BY 1""").df()
haz['rate'] = haz.churn_events/haz.active*100
lbl = [f"{(m-1)//12}{str((m-1)%12+1).zfill(2)}" for m in haz.m]
fig, ax = plt.subplots(figsize=(9,3.5))
ax.bar(range(len(haz)-1), haz.rate[:-1], color='#c44e52')
ax.set_xticks(range(0,len(haz)-1,6)); ax.set_xticklabels(lbl[:-1:6], rotation=45)
ax.set_ylabel('Kesin churn orani (%/ay)')
ax.set_title("Churn tehlikesi her ay artiyor: %2,3'ten %4,0'a - kanama hizlaniyor")
save(fig, '02_monthly_hazard.png')

# ---- 3. Survival curve by tenure
surv = con.execute("""
WITH t AS (SELECT n_active + gap_months AS span, churned FROM churn_labels)
SELECT span, count(*) n, sum(CASE WHEN churned THEN 1 ELSE 0 END) churned_n FROM t GROUP BY 1 ORDER BY 1""").df()
total = surv.n.sum()
alive = [1.0]
cum = 0
for _, row in surv.iterrows():
    cum += row.churned_n
    alive.append(1 - cum/total)
fig, ax = plt.subplots(figsize=(9,3.5))
ax.step(range(len(alive)), [a*100 for a in alive], where='post', color='#1a6faf', lw=2.5)
ax.set_xlabel('Abonelik suresi (ay)'); ax.set_ylabel('Hayatta kalan (%)'); ax.set_ylim(0,105)
ax.axhline(39, color='gray', ls=':', lw=1); ax.text(0.5, 42, '36. ay sonunda %39', fontsize=9, color='gray')
ax.set_title("Hayatta kalma egrisi - 3 yilda musterilerin %61'i kayboluyor")
save(fig, '03_survival.png')

# ---- 4. Dose-response
dr = con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) AS leaves FROM nxt WHERE m < 24312),
cm AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m, count(*) k FROM complaints GROUP BY 1,2)
SELECT least(coalesce(cm.k,0), 6) nc, count(*) n, avg(CASE WHEN leaves THEN 1.0 ELSE 0 END)*100 p
FROM lab LEFT JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1 ORDER BY 1""").df()
fig, ax = plt.subplots(figsize=(7,4))
bars = ax.bar([str(int(v)) if v<6 else '6+' for v in dr.nc], dr.p, color=['#7fb3d5']+['#c44e52']*6)
for b,v in zip(bars, dr.p): ax.text(b.get_x()+b.get_width()/2, v+0.4, f'%{v:.1f}', ha='center', fontsize=9)
ax.set_xlabel('O ayki sikayet sayisi'); ax.set_ylabel('Ertesi ay ayrilma olasiligi (%)')
ax.set_title('Doz-yanit: her ek sikayet ayrilma riskini katliyor')
save(fig, '04_dose_response.png')

# ---- 5. Category hazard
cat = con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) AS leaves FROM nxt WHERE m < 24312),
cm AS (SELECT DISTINCT customer_id, problem_category, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM complaints)
SELECT cm.problem_category cat, count(*) n, avg(CASE WHEN leaves THEN 1.0 ELSE 0 END)*100 p
FROM lab JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1 ORDER BY 3""").df()
fig, ax = plt.subplots(figsize=(8,4.5))
colors = ['#c44e52' if p > 12 else '#7fb3d5' for p in cat.p]
ax.barh(cat.cat, cat.p, color=colors)
for i,(p,n) in enumerate(zip(cat.p, cat.n)): ax.text(p+0.2, i, f'%{p:.1f}', va='center', fontsize=9)
ax.axvline(1.7, color='gray', ls=':', lw=1.5); ax.text(1.9, 8.4, 'sikayetsiz ay: %1.7', fontsize=8, color='gray')
ax.set_xlabel('Ertesi ay ayrilma olasiligi (%)')
ax.set_title('Hangi sikayet turu musteri kaybettiriyor?')
save(fig, '05_category_hazard.png')

# ---- 6. Decoy evidence
d1 = con.execute("SELECT city, avg(CASE WHEN churned THEN 1.0 ELSE 0 END)*100 p FROM churn_labels GROUP BY 1 ORDER BY 2").df()
d2 = con.execute("""SELECT CASE WHEN birth_year>=1997 THEN 'Gen Z' WHEN birth_year>=1981 THEN 'Milenyal' WHEN birth_year>=1965 THEN 'Gen X' ELSE 'Boomer' END b,
 avg(CASE WHEN churned THEN 1.0 ELSE 0 END)*100 p FROM churn_labels GROUP BY 1 ORDER BY 2""").df()
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10,3.5), sharey=True)
ax1.bar(d1.city, d1.p, color='#95a5a6'); ax1.set_ylim(0,100); ax1.tick_params(axis='x', rotation=45)
ax1.axhline(61.2, color='#c44e52', ls='--', lw=1)
ax1.set_ylabel('Churn orani (%)'); ax1.set_title('Sehre gore churn - fark yok')
ax2.bar(d2.b, d2.p, color='#95a5a6'); ax2.axhline(61.2, color='#c44e52', ls='--', lw=1)
ax2.set_title('Yas bandina gore churn - fark yok')
fig.suptitle("Tuzak kaniti: demografi churn'u aciklamiyor", y=1.03)
save(fig, '06_decoy_city_age.png')

# ---- 7. Segments & bill levels
seg = con.execute("SELECT segment, count(*) n, avg(avg_bill) ab FROM churn_labels GROUP BY 1 ORDER BY ab DESC").df()
names = {'active_loyal':'Sadik aktif','churned_clean':'Duz churn','active_winback':'Geri kazanilan','churned_after_pause':'Dondurup giden'}
fig, ax = plt.subplots(figsize=(8,4))
bars = ax.bar([names[s] for s in seg.segment], seg.ab, color=['#2e7d32','#c44e52','#f0a05a','#8e44ad'])
for b,(v,n) in zip(bars, zip(seg.ab, seg.n)):
    ax.text(b.get_x()+b.get_width()/2, v+0.8, f'{v:.1f}', ha='center', fontsize=10, fontweight='bold')
    ax.text(b.get_x()+b.get_width()/2, 3, f'{n:,} kisi', ha='center', fontsize=8, color='white')
ax.set_ylabel('Ortalama aylik fatura (birim)')
ax.set_title('Fatura seviyesi sadakatle guclu iliskili: ucuz paket = kaygan musteri')
save(fig, '07_segments_bill.png')

# ---- 8. Cumulative lost monthly revenue
lost = con.execute("SELECT last_m, sum(last_bill) lost FROM churn_labels WHERE churned GROUP BY 1 ORDER BY 1").df()
lost['cum'] = lost.lost.cumsum()/1e6
lbl2 = [f"{(m-1)//12}{str((m-1)%12+1).zfill(2)}" for m in lost.last_m]
fig, ax = plt.subplots(figsize=(9,3.5))
ax.fill_between(range(len(lost)), lost.cum, color='#c44e52', alpha=0.35)
ax.plot(range(len(lost)), lost.cum, color='#c44e52', lw=2)
ax.set_xticks(range(0,len(lost),6)); ax.set_xticklabels(lbl2[::6], rotation=45)
ax.set_ylabel('Kayip aylik gelir (M birim)')
ax.set_title('Churn kumulatif faturasi: ayda 5,9M birim gelir buhar oldu')
save(fig, '08_lost_revenue.png')
print('ALL DONE')
