import duckdb, numpy as np, json
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.inspection import permutation_importance

rng = np.random.default_rng(42)
con = duckdb.connect('analysis/bundlekom.duckdb')

CORE = ['tenure','active_months','had_pause','bill_amount','avg_bill_to_date',
        'cmp_1m','cmp_3m','cmp_6m','killer_1m','killer_3m',
        'billing_1m','coverage_1m','roaming_1m','turns_1m','tier_1m','tier_3m']
DECOY = ['birth_year','city_code']

df = con.execute("""
SELECT *, CASE city WHEN 'istanbul' THEN 0 WHEN 'ankara' THEN 1 WHEN 'izmir' THEN 2 WHEN 'bursa' THEN 3
  WHEN 'antalya' THEN 4 WHEN 'konya' THEN 5 WHEN 'adana' THEN 6 ELSE 7 END AS city_code
FROM features""").df()
for c in CORE + ['birth_year']:
    df[c] = df[c].astype('float32')

train = df[df.m <= 24306]
test  = df[df.m >  24306]
ytr, yte = train.leaves_next.values, test.leaves_next.values
print(f'train {len(train):,} ({ytr.mean():.4f})  test {len(test):,} ({yte.mean():.4f})')

results = {}

# ---- 1. Logistic regression (interpretable baseline) on 1.5M subsample
idx = rng.choice(len(train), size=1_500_000, replace=False)
sc = StandardScaler().fit(train[CORE].values[idx])
lr = LogisticRegression(max_iter=1000, C=1.0)
lr.fit(sc.transform(train[CORE].values[idx]), ytr[idx])
p_lr = lr.predict_proba(sc.transform(test[CORE].values))[:,1]
results['logreg'] = dict(roc=roc_auc_score(yte, p_lr), pr=average_precision_score(yte, p_lr))
coefs = sorted(zip(CORE, lr.coef_[0]), key=lambda t: -abs(t[1]))
print('logreg coefs (standardized):')
for k,v in coefs: print(f'  {k:18s} {v:+.3f}')

# ---- 2. HistGB on full train (core features)
gb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.1, max_depth=None,
                                    early_stopping=True, validation_fraction=0.1, random_state=42)
gb.fit(train[CORE].values, ytr)
p_gb = gb.predict_proba(test[CORE].values)[:,1]
results['histgb'] = dict(roc=roc_auc_score(yte, p_gb), pr=average_precision_score(yte, p_gb))

# ---- 3. HistGB + decoys (does demography add anything?)
gb2 = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.1,
                                     early_stopping=True, validation_fraction=0.1, random_state=42)
gb2.fit(train[CORE+DECOY].values, ytr)
p_gb2 = gb2.predict_proba(test[CORE+DECOY].values)[:,1]
results['histgb_decoy'] = dict(roc=roc_auc_score(yte, p_gb2), pr=average_precision_score(yte, p_gb2))

for k,v in results.items():
    print(f"{k:14s} ROC-AUC {v['roc']:.4f}  PR-AUC {v['pr']:.4f}")

# ---- 4. Business evaluation on GB scores: monthly top-k targeting
test = test.copy()
test['score'] = p_gb
biz = []
for k in [0.05, 0.10, 0.20]:
    caught_rev, caught_n, tot_n, target_n = 0.0, 0, 0, 0
    for m, g in test.groupby('m'):
        n_top = int(len(g)*k)
        top = g.nlargest(n_top, 'score')
        caught_n += int(top.leaves_next.sum())
        caught_rev += float(top.loc[top.leaves_next==1, 'bill_amount'].sum())
        tot_n += int(g.leaves_next.sum())
        target_n += n_top
    biz.append(dict(k=k, targeted=target_n, caught=caught_n, total_leavers=tot_n,
                    capture=caught_n/tot_n, precision=caught_n/target_n, monthly_rev_at_risk=caught_rev/5))
    print(f"top {k:.0%}: hedeflenen {target_n:,} kisi/5ay, yakalanan {caught_n:,}/{tot_n:,} "
          f"(capture {caught_n/tot_n:.1%}, precision {caught_n/target_n:.1%}), "
          f"riskteki aylik gelir ~{caught_rev/5:,.0f}")

# ---- 5. Permutation importance (GB, on 150k test subsample)
sub = rng.choice(len(test), size=150_000, replace=False)
pi = permutation_importance(gb, test[CORE].values[sub], yte[sub], scoring='average_precision',
                            n_repeats=3, random_state=42, n_jobs=-1)
imp = sorted(zip(CORE, pi.importances_mean), key=lambda t: -t[1])
print('permutation importance (PR-AUC drop):')
for k,v in imp: print(f'  {k:18s} {v:.4f}')

json.dump({'results': results, 'biz': biz,
           'coefs': {k: float(v) for k,v in coefs},
           'perm_importance': {k: float(v) for k,v in imp}},
          open('analysis/wp2_results.json','w'), indent=1)

# save scores for figures
test[['customer_id','m','score','leaves_next','bill_amount']].to_parquet('analysis/wp2_test_scores.parquet')
print('saved wp2_results.json, wp2_test_scores.parquet')
