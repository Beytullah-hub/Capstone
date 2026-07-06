import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== subcategory full list ===')
print(con.execute("SELECT problem_category, string_agg(DISTINCT problem_subcategory, ', ') FROM complaints GROUP BY 1").df().to_string(max_colwidth=200))

print('=== internal gap length distribution ===')
print(con.execute("""
WITH s AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12 + CAST(substr(billing_year_month,5,2) AS INT) AS m FROM spending),
d AS (SELECT customer_id, m - lag(m) OVER (PARTITION BY customer_id ORDER BY m) - 1 AS gap FROM s)
SELECT gap, count(*) FROM d WHERE gap > 0 GROUP BY 1 ORDER BY 1""").df().to_string())

print('=== churn vs complaints: complaint count in last 3 active months ===')
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm FROM spending GROUP BY 1),
lab AS (SELECT customer_id, lm, (lm < '202512') AS churned FROM last),
cmp AS (SELECT customer_id, count(*) n_total FROM complaints GROUP BY 1),
act AS (SELECT customer_id, count(*) n_active FROM spending GROUP BY 1)
SELECT churned, count(*) n_cust, avg(coalesce(n_total,0)) avg_complaints_total,
       avg(coalesce(n_total,0)/n_active) avg_complaints_per_active_month
FROM lab LEFT JOIN cmp USING (customer_id) JOIN act USING (customer_id) GROUP BY 1""").df().to_string())

print('=== complaint rate in final 3 months vs earlier (churned custs) ===')
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm, count(*) n_active FROM spending GROUP BY 1 HAVING n_active >= 6),
lab AS (SELECT customer_id, lm, (lm < '202512') churned, n_active FROM last),
c2 AS (SELECT c.customer_id,
   sum(CASE WHEN (CAST(substr(l.lm,1,4) AS INT)*12+CAST(substr(l.lm,5,2) AS INT)) - (CAST(substr(c.billing_year_month,1,4) AS INT)*12+CAST(substr(c.billing_year_month,5,2) AS INT)) < 3 THEN 1 ELSE 0 END) last3,
   count(*) tot
 FROM complaints c JOIN lab l USING (customer_id) GROUP BY 1)
SELECT l.churned, avg(coalesce(c2.last3,0)) avg_last3, avg(coalesce(c2.tot,0)/l.n_active*3) expected_3mo_rate
FROM lab l LEFT JOIN c2 USING (customer_id) GROUP BY 1""").df().to_string())

print('=== bill trend before churn: avg bill last month vs customer avg ===')
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm, count(*) n FROM spending GROUP BY 1 HAVING n >= 6),
lab AS (SELECT customer_id, lm, (lm < '202512') churned FROM last),
j AS (SELECT s.customer_id, l.churned,
        avg(CASE WHEN s.billing_year_month = l.lm THEN s.bill_amount END) last_bill,
        avg(s.bill_amount) avg_bill
      FROM spending s JOIN lab l USING (customer_id) GROUP BY 1,2)
SELECT churned, avg(last_bill/avg_bill) ratio_last_to_avg, count(*) FROM j GROUP BY 1""").df().to_string())

print('=== city / age vs churn ===')
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm FROM spending GROUP BY 1)
SELECT c.city, avg(CASE WHEN lm < '202512' THEN 1.0 ELSE 0 END) churn_rate, count(*) n
FROM customer c JOIN last USING (customer_id) GROUP BY 1 ORDER BY 2 DESC""").df().to_string())
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm FROM spending GROUP BY 1)
SELECT CASE WHEN birth_year >= 1997 THEN 'genz' WHEN birth_year >= 1981 THEN 'millennial' WHEN birth_year >= 1965 THEN 'genx' ELSE 'boomer' END band,
 avg(CASE WHEN lm < '202512' THEN 1.0 ELSE 0 END) churn_rate, count(*) n
FROM customer c JOIN last USING (customer_id) GROUP BY 1 ORDER BY 2 DESC""").df().to_string())
