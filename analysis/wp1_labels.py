import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

# --- churn label table: one row per customer ---
con.execute("""
CREATE OR REPLACE TABLE churn_labels AS
WITH sp AS (
  SELECT customer_id,
         CAST(substr(billing_year_month,1,4) AS INT)*12 + CAST(substr(billing_year_month,5,2) AS INT) AS m
  FROM spending),
agg AS (
  SELECT customer_id,
         min(m) AS first_m, max(m) AS last_m, count(*) AS n_active,
         (max(m)-min(m)+1) - count(*) AS gap_months
  FROM sp GROUP BY 1),
bill AS (SELECT customer_id, avg(bill_amount) AS avg_bill FROM spending GROUP BY 1),
lastbill AS (
  SELECT s.customer_id, s.bill_amount AS last_bill
  FROM spending s JOIN agg a ON s.customer_id=a.customer_id
   AND CAST(substr(s.billing_year_month,1,4) AS INT)*12+CAST(substr(s.billing_year_month,5,2) AS INT) = a.last_m)
SELECT a.customer_id,
       a.last_m, a.n_active, a.gap_months,
       (a.last_m < 24312) AS churned,                -- 2025*12+12 = 24312 = 202512
       (a.gap_months > 0) AS had_pause,
       CASE WHEN a.last_m < 24312 AND a.gap_months = 0 THEN 'churned_clean'
            WHEN a.last_m < 24312 AND a.gap_months > 0 THEN 'churned_after_pause'
            WHEN a.last_m = 24312 AND a.gap_months > 0 THEN 'active_winback'
            ELSE 'active_loyal' END AS segment,
       b.avg_bill, lb.last_bill,
       c.city, c.birth_year
FROM agg a JOIN bill b USING (customer_id) JOIN lastbill lb USING (customer_id) JOIN customer c USING (customer_id)
""")
print(con.execute("""SELECT segment, count(*) n, round(avg(n_active),1) avg_active_months,
 round(avg(gap_months),1) avg_gap_months, round(avg(avg_bill),2) avg_bill
FROM churn_labels GROUP BY 1 ORDER BY 2 DESC""").df().to_string())

print()
print(con.execute("SELECT churned, count(*) n, round(sum(last_bill),0) monthly_rev FROM churn_labels GROUP BY 1").df().to_string())
