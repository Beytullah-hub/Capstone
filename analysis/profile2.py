import duckdb
con = duckdb.connect()
D = 'data/'
con.execute(f"CREATE VIEW sp AS SELECT * FROM read_json_auto('{D}customer_spending.json.gz', format='newline_delimited')")

print('--- months-per-customer distribution (top/bottom) ---')
q = """WITH m AS (SELECT customer_id, count(*) AS n_months FROM sp GROUP BY 1)
  SELECT n_months, count(*) AS n_customers FROM m GROUP BY 1 ORDER BY 1"""
print(con.execute(q).df().to_string())

print('--- duplicate (customer,month) rows ---')
print(con.execute("SELECT count(*) FROM (SELECT customer_id, billing_year_month, count(*) c FROM sp GROUP BY 1,2 HAVING c>1)").df().to_string())

print('--- rows per calendar month ---')
print(con.execute("SELECT billing_year_month, count(*) n FROM sp GROUP BY 1 ORDER BY 1").df().to_string())

print('--- are gaps internal or terminal? sample: customers with <36 months, check contiguity ---')
q = """
WITH m AS (
  SELECT customer_id,
         min(billing_year_month) AS first_m,
         max(billing_year_month) AS last_m,
         count(*) AS n_months,
         (CAST(substr(max(billing_year_month),1,4) AS INT)*12 + CAST(substr(max(billing_year_month),5,2) AS INT))
       - (CAST(substr(min(billing_year_month),1,4) AS INT)*12 + CAST(substr(min(billing_year_month),5,2) AS INT)) + 1 AS span
  FROM sp GROUP BY 1)
SELECT
  sum(CASE WHEN n_months = span THEN 1 ELSE 0 END) AS contiguous,
  sum(CASE WHEN n_months < span THEN 1 ELSE 0 END) AS has_internal_gaps,
  sum(CASE WHEN first_m > '202301' THEN 1 ELSE 0 END) AS late_start,
  sum(CASE WHEN last_m < '202512' THEN 1 ELSE 0 END) AS early_stop_churn
FROM m"""
print(con.execute(q).df().to_string())
