import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== avg bill / usage by city ===')
print(con.execute("""SELECT c.city, avg(s.bill_amount) avg_bill, avg(s.data_usage) avg_gb, count(DISTINCT s.customer_id) n
FROM spending s JOIN customer c USING (customer_id) GROUP BY 1 ORDER BY 2 DESC""").df().to_string())

print('=== avg bill / usage by age band ===')
print(con.execute("""SELECT CASE WHEN birth_year >= 1997 THEN 'genz' WHEN birth_year >= 1981 THEN 'millennial' WHEN birth_year >= 1965 THEN 'genx' ELSE 'boomer' END band,
 avg(s.bill_amount) avg_bill, avg(s.data_usage) avg_gb
FROM spending s JOIN customer c USING (customer_id) GROUP BY 1 ORDER BY 2 DESC""").df().to_string())

print('=== complaint category mix by city (top rates) ===')
print(con.execute("""WITH tot AS (SELECT c2.city, count(*) t FROM complaints cm JOIN customer c2 USING (customer_id) GROUP BY 1)
SELECT c2.city, cm.problem_category, count(*)*1.0/max(t) share
FROM complaints cm JOIN customer c2 USING (customer_id) JOIN tot USING (city)
WHERE cm.problem_category IN ('coverage','billing')
GROUP BY 1,2 ORDER BY 2,3 DESC""").df().to_string())

print('=== closing-template tier vs customer value ===')
print(con.execute("""
WITH t AS (SELECT customer_id, last_msg,
  CASE
   WHEN last_msg LIKE 'Sorununuz cozulmustur%' OR last_msg LIKE 'Bir teknisyen%' OR last_msg LIKE 'Kendi tarafimizdan%' OR last_msg LIKE 'Hesabinizda gerekli%' THEN 'T1_standard'
   WHEN last_msg LIKE 'Konu cozuldu%' OR last_msg LIKE 'Cozumu tamamladik%' OR last_msg LIKE 'Sorununuzu cozduk%' OR last_msg LIKE 'Duzeltme uygulandi%' THEN 'T2_loyalty'
   ELSE 'T3_vip' END tier
 FROM complaints),
custtier AS (SELECT customer_id, tier, count(*) n FROM t GROUP BY 1,2),
-- does one customer always get same tier?
consistency AS (SELECT customer_id, count(DISTINCT tier) n_tiers FROM t GROUP BY 1)
SELECT n_tiers, count(*) FROM consistency GROUP BY 1 ORDER BY 1""").df().to_string())

print('=== tier vs avg bill ===')
print(con.execute("""
WITH t AS (SELECT customer_id,
  CASE
   WHEN last_msg LIKE 'Sorununuz cozulmustur%' OR last_msg LIKE 'Bir teknisyen%' OR last_msg LIKE 'Kendi tarafimizdan%' OR last_msg LIKE 'Hesabinizda gerekli%' THEN 'T1_standard'
   WHEN last_msg LIKE 'Konu cozuldu%' OR last_msg LIKE 'Cozumu tamamladik%' OR last_msg LIKE 'Sorununuzu cozduk%' OR last_msg LIKE 'Duzeltme uygulandi%' THEN 'T2_loyalty'
   ELSE 'T3_vip' END tier
 FROM complaints),
mode_tier AS (SELECT customer_id, tier FROM (SELECT customer_id, tier, count(*) n, row_number() OVER (PARTITION BY customer_id ORDER BY count(*) DESC) r FROM t GROUP BY 1,2) WHERE r=1),
bill AS (SELECT customer_id, avg(bill_amount) ab, avg(data_usage) au, count(*) n_months FROM spending GROUP BY 1),
last AS (SELECT customer_id, max(billing_year_month) < '202512' churned FROM spending GROUP BY 1)
SELECT m.tier, count(*) n_cust, avg(b.ab) avg_bill, avg(b.au) avg_gb, avg(b.n_months) avg_active_months, avg(CASE WHEN l.churned THEN 1.0 ELSE 0 END) churn_rate
FROM mode_tier m JOIN bill b USING (customer_id) JOIN last l USING (customer_id) GROUP BY 1 ORDER BY 1""").df().to_string())
