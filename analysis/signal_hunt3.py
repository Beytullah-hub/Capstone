"""Kronik-sorun feature'ini (son 3 ayda ayni alt kategoride max sikayet) WP2 modeline ekle,
PR-AUC katkisini olc."""
import duckdb, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score

con = duckdb.connect('analysis/bundlekom.duckdb')

# per customer-month: max complaints on a single subcategory within [m-2, m]
con.execute("""
CREATE OR REPLACE TABLE chronic AS
WITH cm AS (
  SELECT customer_id, problem_subcategory sub,
         CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m,
         count(*) cnt
  FROM complaints GROUP BY 1,2,3),
win AS (
  SELECT f.customer_id, f.m, cm.sub, sum(cm.cnt) cnt3
  FROM (SELECT DISTINCT customer_id, m FROM features) f
  JOIN cm ON cm.customer_id = f.customer_id AND cm.m BETWEEN f.m-2 AND f.m
  GROUP BY 1,2,3)
SELECT customer_id, m, max(cnt3) max_same_sub_3m FROM win GROUP BY 1,2""")

df = con.execute("""
SELECT f.*, coalesce(c.max_same_sub_3m, 0) AS max_same_sub_3m
FROM features f LEFT JOIN chronic c USING (customer_id, m)""").df()

CORE = ['tenure','active_months','had_pause','bill_amount','avg_bill_to_date',
        'cmp_1m','cmp_3m','cmp_6m','killer_1m','killer_3m',
        'billing_1m','coverage_1m','roaming_1m','turns_1m','tier_1m','tier_3m']
for c in CORE + ['max_same_sub_3m']:
    df[c] = df[c].astype('float32')
train, test = df[df.m <= 24306], df[df.m > 24306]
ytr, yte = train.leaves_next.values, test.leaves_next.values

for name, cols in [('mevcut (16 feature)', CORE), ('+ kronik sorun', CORE + ['max_same_sub_3m'])]:
    gb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.1,
                                        early_stopping=True, validation_fraction=0.1, random_state=42)
    gb.fit(train[cols].values, ytr)
    p = gb.predict_proba(test[cols].values)[:, 1]
    print(f'{name:22s} ROC {roc_auc_score(yte,p):.4f}  PR-AUC {average_precision_score(yte,p):.4f}')

# ayrica ciplak iliski: kronik seviyesi -> gerceklesen ayrilma (test doneminde)
t = test.copy()
print()
print(t.groupby(t.max_same_sub_3m.clip(0, 4).astype(int)).agg(
    n=('leaves_next','size'), p_leave=('leaves_next','mean')).round(4).to_string())
