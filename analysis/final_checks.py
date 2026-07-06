import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== first message template diversity ===')
print(con.execute("SELECT count(DISTINCT first_msg) n_unique_first, count(*) total FROM complaints").df().to_string())
print(con.execute("""SELECT problem_subcategory, count(DISTINCT first_msg) n_templates, count(*) n
FROM complaints GROUP BY 1 ORDER BY 2 DESC LIMIT 8""").df().to_string())

print('=== billing complaint months: bill vs customer average ===')
print(con.execute("""
WITH avgb AS (SELECT customer_id, avg(bill_amount) ab FROM spending GROUP BY 1),
bc AS (SELECT DISTINCT customer_id, billing_year_month FROM complaints WHERE problem_category='billing')
SELECT
 avg(CASE WHEN bc.customer_id IS NOT NULL THEN s.bill_amount/a.ab END) ratio_complaint_months,
 avg(CASE WHEN bc.customer_id IS NULL THEN s.bill_amount/a.ab END) ratio_normal_months
FROM spending s JOIN avgb a USING (customer_id)
LEFT JOIN bc ON bc.customer_id = s.customer_id AND bc.billing_year_month = s.billing_year_month""").df().to_string())

print('=== data complaint months: usage vs customer average ===')
print(con.execute("""
WITH avgu AS (SELECT customer_id, avg(data_usage) au FROM spending GROUP BY 1),
dc AS (SELECT DISTINCT customer_id, billing_year_month FROM complaints WHERE problem_category IN ('data','speed'))
SELECT
 avg(CASE WHEN dc.customer_id IS NOT NULL THEN s.data_usage/a.au END) ratio_complaint_months,
 avg(CASE WHEN dc.customer_id IS NULL THEN s.data_usage/a.au END) ratio_normal_months
FROM spending s JOIN avgu a USING (customer_id)
LEFT JOIN dc ON dc.customer_id = s.customer_id AND dc.billing_year_month = s.billing_year_month""").df().to_string())

print('=== repeat complaint (same subcat within 2 months) by closing type ===')
print(con.execute("""
WITH c AS (SELECT customer_id, problem_subcategory,
    CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m,
    CASE WHEN last_msg LIKE 'Bir teknisyen%' THEN 'escalated' ELSE 'closed_resolved' END closing
  FROM complaints),
r AS (SELECT c1.closing, count(*) n,
   sum(CASE WHEN EXISTS (SELECT 1 FROM c c2 WHERE c2.customer_id=c1.customer_id AND c2.problem_subcategory=c1.problem_subcategory AND c2.m > c1.m AND c2.m <= c1.m+2) THEN 1 ELSE 0 END) repeats
 FROM c c1 GROUP BY 1)
SELECT closing, n, repeats, round(repeats*1.0/n,4) repeat_rate FROM r""").df().to_string())

print('=== churn: complaint in final active month? ===')
print(con.execute("""
WITH last AS (SELECT customer_id, max(billing_year_month) lm, count(*) n FROM spending GROUP BY 1),
lab AS (SELECT customer_id, lm, (lm < '202512') churned FROM last),
fc AS (SELECT DISTINCT c.customer_id FROM complaints c JOIN lab l USING (customer_id) WHERE c.billing_year_month = l.lm)
SELECT l.churned, count(*) n, sum(CASE WHEN fc.customer_id IS NOT NULL THEN 1 ELSE 0 END) had_complaint_final_month
FROM lab l LEFT JOIN fc USING (customer_id) GROUP BY 1""").df().to_string())
