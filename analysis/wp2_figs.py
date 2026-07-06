import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FIG = 'analysis/figs/'
plt.rcParams.update({'figure.dpi':130, 'axes.grid':True, 'grid.alpha':0.3, 'axes.spines.top':False, 'axes.spines.right':False})
res = json.load(open('analysis/wp2_results.json'))
sc = pd.read_parquet('analysis/wp2_test_scores.parquet')

def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG+name, bbox_inches='tight'); plt.close(fig); print('saved', name)

# ---- 09. Cumulative gains (capture curve)
sc_sorted = sc.sort_values('score', ascending=False).reset_index(drop=True)
cum = sc_sorted.leaves_next.cumsum() / sc_sorted.leaves_next.sum()
frac = np.arange(1, len(sc_sorted)+1) / len(sc_sorted)
step = max(len(sc_sorted)//2000, 1)
fig, ax = plt.subplots(figsize=(7,4.5))
ax.plot(frac[::step]*100, cum.values[::step]*100, color='#1a6faf', lw=2.5, label='Model')
ax.plot([0,100],[0,100], color='gray', ls=':', lw=1.5, label='Rastgele arama')
for k, cap in [(5,29.4),(10,44.6),(20,64.8)]:
    ax.scatter([k],[cap], color='#c44e52', zorder=5)
    ax.annotate(f'top %{k}: gidenlerin %{cap:.0f}\'i', (k, cap), textcoords='offset points',
                xytext=(10,-4), fontsize=9)
ax.set_xlabel('Aranan musteri orani (%)'); ax.set_ylabel('Yakalanan churn orani (%)')
ax.set_title('Kazanc egrisi: en riskli %10\'u arayarak gidenlerin %45\'ini yakala')
ax.legend(loc='lower right')
save(fig, '09_gains_curve.png')

# ---- 10. Model comparison incl. decoy proof
names = ['Lojistik\nregresyon', 'Gradient\nBoosting', 'GB + sehir\n+ dogum yili']
prs = [res['results']['logreg']['pr'], res['results']['histgb']['pr'], res['results']['histgb_decoy']['pr']]
fig, ax = plt.subplots(figsize=(7,4))
bars = ax.bar(names, prs, color=['#7fb3d5','#1a6faf','#95a5a6'])
for b,v in zip(bars, prs): ax.text(b.get_x()+b.get_width()/2, v+0.002, f'{v:.4f}', ha='center', fontsize=10)
ax.axhline(0.0395, color='#c44e52', ls='--', lw=1.5)
ax.text(1.6, 0.045, 'temel oran (rastgele): 0.0395', color='#c44e52', fontsize=9)
ax.set_ylabel('PR-AUC (test: 2025-07 .. 2025-11)')
ax.set_title('Demografi eklemek modele HICBIR sey katmiyor (tuzak kaniti)')
save(fig, '10_model_comparison.png')

# ---- 11. Permutation importance
imp = res['perm_importance']
labels = {'killer_1m':'Kritik sikayet (roaming/coverage/billing) - bu ay',
          'avg_bill_to_date':'Plan seviyesi (bugune kadarki ort. fatura)',
          'bill_amount':'Bu ayki fatura', 'tier_1m':'Bu ay jest/VIP kapanisi aldi',
          'tier_3m':'Son 3 ayda jest/VIP', 'killer_3m':'Kritik sikayet - son 3 ay',
          'turns_1m':'Gorusme uzunlugu (tur)', 'cmp_3m':'Sikayet sayisi - son 3 ay',
          'cmp_6m':'Sikayet sayisi - son 6 ay', 'active_months':'Aktif ay sayisi',
          'had_pause':'Gecmiste dondurma', 'tenure':'Abonelik yasi',
          'roaming_1m':'Roaming sikayeti - bu ay','coverage_1m':'Kapsama sikayeti - bu ay',
          'billing_1m':'Fatura sikayeti - bu ay','cmp_1m':'Sikayet sayisi - bu ay'}
top = [(k,v) for k,v in imp.items()][:8]
fig, ax = plt.subplots(figsize=(8,4.5))
ax.barh([labels[k] for k,_ in top][::-1], [v for _,v in top][::-1], color='#1a6faf')
ax.set_xlabel('Onem (PR-AUC katkisi, permutasyon)')
ax.set_title('Modeli ne calistiriyor: kritik sikayetler + plan seviyesi')
save(fig, '11_feature_importance.png')

# ---- 12. Score decile vs realized churn (business-friendly calibration)
sc['decile'] = pd.qcut(sc.score, 10, labels=False, duplicates='drop')
d = sc.groupby('decile').agg(rate=('leaves_next','mean'), n=('leaves_next','size')).reset_index()
fig, ax = plt.subplots(figsize=(7,4))
ax.bar([str(int(x)+1) for x in d.decile], d.rate*100, color='#1a6faf')
ax.axhline(3.95, color='#c44e52', ls='--', lw=1.5)
ax.text(0.2, 4.4, 'ortalama: %3.95', color='#c44e52', fontsize=9)
ax.set_xlabel('Risk skoru dilimi (1=en dusuk, 10=en yuksek)')
ax.set_ylabel('Gerceklesen ayrilma (%)')
ax.set_title('Skor dilimlerine gore gerceklesen churn - siralama tutarli')
save(fig, '12_score_deciles.png')
print('DONE')
