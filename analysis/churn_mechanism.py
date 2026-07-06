import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== P(churn immediately after month m | complaint in m vs not) ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, billing_year_month,
    CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) AS leaves_next FROM nxt WHERE m < 24312),  -- exclude 202512
cm AS (SELECT DISTINCT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM complaints)
SELECT (cm.customer_id IS NOT NULL) AS had_complaint, count(*) n, avg(CASE WHEN leaves_next THEN 1.0 ELSE 0 END) p_leave_next
FROM lab LEFT JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1""").df().to_string())

print('=== P(leave next) by complaint category that month ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) AS leaves_next FROM nxt WHERE m < 24312),
cm AS (SELECT DISTINCT customer_id, problem_category, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM complaints)
SELECT cm.problem_category, count(*) n, avg(CASE WHEN leaves_next THEN 1.0 ELSE 0 END) p_leave_next
FROM lab JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1 ORDER BY 3 DESC""").df().to_string())

print('=== number of complaints that month -> P(leave next) ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) AS leaves_next FROM nxt WHERE m < 24312),
cm AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m, count(*) k FROM complaints GROUP BY 1,2)
SELECT coalesce(cm.k,0) n_complaints, count(*) n, avg(CASE WHEN leaves_next THEN 1.0 ELSE 0 END) p_leave_next
FROM lab LEFT JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1 ORDER BY 1 LIMIT 8""").df().to_string())

print('=== closing tier that month -> P(leave next) (retention gesture effect) ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) AS leaves_next FROM nxt WHERE m < 24312),
cm AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m,
  max(CASE
   WHEN last_msg LIKE 'Sorununuz cozulmustur%' OR last_msg LIKE 'Bir teknisyen%' OR last_msg LIKE 'Kendi tarafimizdan%' OR last_msg LIKE 'Hesabinizda gerekli%' THEN 1
   WHEN last_msg LIKE 'Konu cozuldu%' OR last_msg LIKE 'Cozumu tamamladik%' OR last_msg LIKE 'Sorununuzu cozduk%' OR last_msg LIKE 'Duzeltme uygulandi%' THEN 2
   ELSE 3 END) tier
 FROM complaints GROUP BY 1,2)
SELECT cm.tier, count(*) n, avg(CASE WHEN leaves_next THEN 1.0 ELSE 0 END) p_leave_next
FROM lab JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1 ORDER BY 1""").df().to_string())

print('=== revenue at stake: monthly revenue lost to churn ===')
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm FROM spending GROUP BY 1),
churned AS (SELECT customer_id, lm FROM last WHERE lm < '202512'),
lastbill AS (SELECT s.customer_id, s.bill_amount FROM spending s JOIN churned c ON s.customer_id=c.customer_id AND s.billing_year_month=c.lm)
SELECT count(*) churned_customers, round(sum(bill_amount),0) monthly_revenue_lost, round(avg(bill_amount),2) avg_last_bill FROM lastbill""").df().to_string())
