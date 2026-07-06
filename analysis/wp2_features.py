import duckdb

con = duckdb.connect('analysis/bundlekom.duckdb')

# Customer-month feature table. All features use information available at end of month m.
# Target: customer has no bill in m+1 (either definitive churn or pause start).
con.execute("""
CREATE OR REPLACE TABLE features AS
WITH sp AS (
  SELECT customer_id,
         CAST(substr(billing_year_month,1,4) AS INT)*12 + CAST(substr(billing_year_month,5,2) AS INT) AS m,
         bill_amount
  FROM spending),
cm AS (  -- monthly complaint aggregates
  SELECT customer_id,
         CAST(substr(billing_year_month,1,4) AS INT)*12 + CAST(substr(billing_year_month,5,2) AS INT) AS m,
         count(*) AS n_cmp,
         sum(CASE WHEN problem_category IN ('roaming','coverage','billing') THEN 1 ELSE 0 END) AS n_killer,
         sum(CASE WHEN problem_category = 'billing' THEN 1 ELSE 0 END) AS n_billing,
         sum(CASE WHEN problem_category = 'coverage' THEN 1 ELSE 0 END) AS n_coverage,
         sum(CASE WHEN problem_category = 'roaming' THEN 1 ELSE 0 END) AS n_roaming,
         avg(n_turns) AS avg_turns,
         max(CASE
              WHEN last_msg LIKE 'Sorununuz cozulmustur%' OR last_msg LIKE 'Bir teknisyen%'
                OR last_msg LIKE 'Kendi tarafimizdan%' OR last_msg LIKE 'Hesabinizda gerekli%' THEN 1
              WHEN last_msg LIKE 'Konu cozuldu%' OR last_msg LIKE 'Cozumu tamamladik%'
                OR last_msg LIKE 'Sorununuzu cozduk%' OR last_msg LIKE 'Duzeltme uygulandi%' THEN 2
              ELSE 3 END) AS max_tier
  FROM complaints GROUP BY 1,2),
base AS (
  SELECT s.customer_id, s.m, s.bill_amount,
         coalesce(cm.n_cmp,0) AS cmp_1m,
         coalesce(cm.n_killer,0) AS killer_1m,
         coalesce(cm.n_billing,0) AS billing_1m,
         coalesce(cm.n_coverage,0) AS coverage_1m,
         coalesce(cm.n_roaming,0) AS roaming_1m,
         coalesce(cm.avg_turns,0) AS turns_1m,
         coalesce(cm.max_tier,0) AS tier_1m
  FROM sp s LEFT JOIN cm ON cm.customer_id = s.customer_id AND cm.m = s.m),
win AS (
  SELECT *,
         lead(m)  OVER w_full AS next_m,
         row_number() OVER w_full AS active_months,
         sum(cmp_1m)    OVER w3 AS cmp_3m,
         sum(killer_1m) OVER w3 AS killer_3m,
         sum(cmp_1m)    OVER w6 AS cmp_6m,
         max(tier_1m)   OVER w3 AS tier_3m,
         avg(bill_amount) OVER w_hist AS avg_bill_to_date
  FROM base
  WINDOW
    w_full AS (PARTITION BY customer_id ORDER BY m),
    w3 AS (PARTITION BY customer_id ORDER BY m RANGE BETWEEN 2 PRECEDING AND CURRENT ROW),
    w6 AS (PARTITION BY customer_id ORDER BY m RANGE BETWEEN 5 PRECEDING AND CURRENT ROW),
    w_hist AS (PARTITION BY customer_id ORDER BY m ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW))
SELECT w.customer_id, w.m,
       (w.m - 24276) AS tenure,
       w.active_months,
       CAST(w.m - 24276 > w.active_months AS INT) AS had_pause,
       w.bill_amount, w.avg_bill_to_date,
       w.cmp_1m, w.cmp_3m, w.cmp_6m,
       w.killer_1m, w.killer_3m,
       w.billing_1m, w.coverage_1m, w.roaming_1m,
       w.turns_1m, w.tier_1m, w.tier_3m,
       c.city, c.birth_year,
       CAST(w.next_m IS NULL OR w.next_m > w.m + 1 AS INT) AS leaves_next
FROM win w JOIN customer c USING (customer_id)
WHERE w.m < 24312  -- 202512 has no observable next month
""")

print(con.execute("SELECT count(*) rows, sum(leaves_next) positives, round(avg(leaves_next),4) rate FROM features").df().to_string())
print(con.execute("SELECT (m <= 24306) AS is_train, count(*) n, round(avg(leaves_next),4) rate FROM features GROUP BY 1").df().to_string())
