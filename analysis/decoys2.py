import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== corr(bill, usage) overall and within-customer ===')
print(con.execute("SELECT corr(bill_amount, data_usage) FROM spending").df().to_string())
print(con.execute("""WITH c AS (SELECT customer_id, corr(bill_amount, data_usage) r, count(*) n FROM spending GROUP BY 1 HAVING n>=12)
SELECT avg(r), median(r) FROM c""").df().to_string())

print('=== corr(birth_year, usage) and (birth_year, bill) at customer level ===')
print(con.execute("""WITH a AS (SELECT customer_id, avg(bill_amount) ab, avg(data_usage) au FROM spending GROUP BY 1)
SELECT corr(c.birth_year, a.au) r_age_usage, corr(c.birth_year, a.ab) r_age_bill
FROM a JOIN customer c USING (customer_id)""").df().to_string())

print('=== complaint category mix by city ===')
print(con.execute("""WITH tot AS (SELECT c2.city AS city, count(*) AS t FROM complaints cm JOIN customer c2 USING (customer_id) GROUP BY 1)
SELECT c2.city AS city, cm.problem_category, round(count(*)*1.0/max(tot.t),4) AS share
FROM complaints cm JOIN customer c2 USING (customer_id) JOIN tot ON tot.city = c2.city
WHERE cm.problem_category IN ('coverage','billing','roaming')
GROUP BY 1,2 ORDER BY 2,3 DESC""").df().to_string())

print('=== monthly avg bill & usage over time (inflation/seasonality) ===')
print(con.execute("""SELECT billing_year_month, round(avg(bill_amount),2) avg_bill, round(avg(data_usage),1) avg_gb
FROM spending GROUP BY 1 ORDER BY 1""").df().to_string())
