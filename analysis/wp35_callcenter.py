"""Cagri merkezi maliyet & deflection analizi.
39 alt kategori uc kovaya ayrilir (isin dogasina gore, seffaf gerekce):
  A self_service : cevap bilgi/ayar adimi -> bot ucu uca cozebilir
  B triage_ticket: saha/uzaktan mudahale gerek -> bot on isi yapar, kayit acar (kismi tasarruf)
  C human_only   : para iadesi / istisna karari -> insan gerekli
"""
import json
import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

con = duckdb.connect('analysis/bundlekom.duckdb')

BUCKET = {
 # A: self-servis (bilgi / nasil-yapilir / ayar)
 'sim_activation':'A','esim_setup':'A','device_unlock':'A','tethering_issue':'A',
 'data_limit_exceeded':'A','voicemail_issue':'A','firmware_issue':'A',
 'roaming_activation':'A','roaming_charges':'A','plan_mismatch':'A','unexpected_fee':'A',
 # B: bot karsilar + otomatik tani/ticket, cozum saha-uzaktan
 'no_signal':'B','weak_signal':'B','indoor_coverage':'B','dropped_calls':'B',
 'no_internet':'B','intermittent_outage':'B','line_drop':'B','dns_failure':'B',
 'slow_download':'B','slow_upload':'B','peak_hour_slowdown':'B','bandwidth_throttling':'B',
 'no_data':'B','slow_data':'B',
 'router_malfunction':'B','modem_overheating':'B','faulty_cable':'B',
 'delayed_installation':'B','technician_no_show':'B','relocation_request':'B','faulty_setup':'B',
 'call_quality':'B','cannot_make_calls':'B','one_way_audio':'B',
 'sim_damaged':'B','roaming_not_working':'B',
 # C: insan karari sart
 'refund_request':'C','overcharge':'C'}

subs = [r[0] for r in con.execute('SELECT DISTINCT problem_subcategory FROM complaints').fetchall()]
missing = [s for s in subs if s not in BUCKET]
assert not missing, f'kovasiz alt kategori: {missing}'

# Son 12 ay (2025) hacimleri — kuculen taban ile guncel resim
df = con.execute("""
SELECT problem_subcategory sub, count(*)/12.0 monthly
FROM complaints WHERE billing_year_month >= '202501'
GROUP BY 1""").df()
df['bucket'] = df['sub'].map(BUCKET)
vol = df.groupby('bucket').monthly.sum()
total = vol.sum()
print('2025 ortalama aylik sikayet hacmi:', round(total))
for b in 'ABC':
    print(f'  {b}: {vol[b]:8.0f}/ay  ({vol[b]/total:.0%})')

# Deflection varsayimlari (seffaf):
#  A: retrieval isabeti 0.77 x musterinin botla cozume ulasma orani 0.65 = ~0.50
#  B: chat kismi otomatiklesir (tani+ticket), insan/saha isi devam eder -> 0.25
#  C: 0
DEFL = {'A': 0.50, 'B': 0.25, 'C': 0.0}
deflected = sum(vol[b] * DEFL[b] for b in 'ABC')
print(f'\nSaptirilan gorusme: {deflected:,.0f}/ay ({deflected/total:.0%} of {total:,.0f})')

# Maliyet senaryolari (gorusme basina, birim). ARPU ~52 birim/ay referans.
print('\nAylik tasarruf senaryolari:')
rows = []
for cost in (10, 15, 25):
    save = deflected * cost
    rows.append((cost, save))
    print(f'  gorusme maliyeti {cost:2d} birim -> {save:10,.0f} birim/ay  (~yillik {save*12/1e6:.1f}M)')

# Gelirle kiyas
rev = con.execute("SELECT avg(monthly_rev) FROM (SELECT billing_year_month, sum(bill_amount) monthly_rev FROM spending WHERE billing_year_month >= '202501' GROUP BY 1)").fetchone()[0]
print(f'\n2025 ortalama aylik gelir: {rev:,.0f} birim')
for cost, save in rows:
    print(f'  maliyet {cost} birim senaryosunda tasarruf, gelirin %{save/rev*100:.1f}\'i')

json.dump({'monthly_volume': {b: float(vol[b]) for b in 'ABC'},
           'deflection_rates': DEFL,
           'deflected_per_month': float(deflected),
           'scenarios': [{'cost_per_contact': c, 'monthly_saving': s} for c, s in rows],
           'monthly_revenue_2025': float(rev)},
          open('analysis/wp35_callcenter_results.json', 'w'), indent=1)

# --- figure 14
plt.rcParams.update({'figure.dpi':130, 'axes.grid':True, 'grid.alpha':0.3,
                     'axes.spines.top':False, 'axes.spines.right':False})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11,4.2))
labels = ['A: Self-servis\n(bot tam cozer)', 'B: Tani+ticket\n(bot on isi yapar)', 'C: Insan karari\n(iade/istisna)']
colors = ['#2e7d32', '#f0a05a', '#c44e52']
b1 = ax1.bar(labels, [vol['A'], vol['B'], vol['C']], color=colors)
for b, v, d in zip(b1, [vol['A'],vol['B'],vol['C']], [DEFL['A'],DEFL['B'],DEFL['C']]):
    ax1.text(b.get_x()+b.get_width()/2, v+600, f'{v:,.0f}/ay', ha='center', fontsize=10, fontweight='bold')
    ax1.text(b.get_x()+b.get_width()/2, v/2, f'saptirma\n%{d*100:.0f}', ha='center', fontsize=9, color='white')
ax1.set_ylabel('Aylik gorusme (2025 ort.)')
ax1.set_title('Sikayet hacmi is turune gore')
costs = [r[0] for r in rows]; saves = [r[1]/1000 for r in rows]
b2 = ax2.bar([f'{c} birim/gorusme' for c in costs], saves, color='#1a6faf')
for b, s in zip(b2, saves):
    ax2.text(b.get_x()+b.get_width()/2, s+8, f'{s:,.0f}k/ay', ha='center', fontsize=10, fontweight='bold')
ax2.set_ylabel('Tasarruf (bin birim/ay)')
ax2.set_title(f'Bot deflection tasarrufu ({deflected:,.0f} gorusme/ay saptirilir)')
fig.suptitle('Ikinci is problemi: cagri merkezi maliyeti — ayni RAG, ikinci kapi', y=1.02)
fig.tight_layout()
fig.savefig('analysis/figs/14_callcenter.png', bbox_inches='tight')
print('saved figs/14_callcenter.png ve wp35_callcenter_results.json')
