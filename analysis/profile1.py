import duckdb
con = duckdb.connect()
D = 'data/'

print('### CUSTOMER ###')
con.execute(f"CREATE VIEW cust AS SELECT * FROM read_json_auto('{D}customer.json.gz', format='newline_delimited')")
print(con.execute("DESCRIBE cust").df().to_string())
print(con.execute("SELECT count(*) n, count(DISTINCT customer_id) uniq, min(customer_id) mn, max(customer_id) mx FROM cust").df().to_string())
print(con.execute("SELECT city, count(*) FROM cust GROUP BY 1 ORDER BY 2 DESC").df().to_string())
print(con.execute("SELECT sum(CASE WHEN city IS NULL THEN 1 ELSE 0 END) null_city, sum(CASE WHEN birth_year IS NULL THEN 1 ELSE 0 END) null_by, min(birth_year), max(birth_year) FROM cust").df().to_string())

print('### SPENDING ###')
con.execute(f"CREATE VIEW sp AS SELECT * FROM read_json_auto('{D}customer_spending.json.gz', format='newline_delimited')")
print(con.execute("DESCRIBE sp").df().to_string())
print(con.execute("SELECT count(*) n, count(DISTINCT customer_id) uniq_cust, min(billing_year_month) mn, max(billing_year_month) mx FROM sp").df().to_string())
print(con.execute("""SELECT sum(CASE WHEN bill_amount IS NULL THEN 1 ELSE 0 END) null_bill,
  sum(CASE WHEN data_usage IS NULL THEN 1 ELSE 0 END) null_usage,
  sum(CASE WHEN bill_amount < 0 THEN 1 ELSE 0 END) neg_bill,
  sum(CASE WHEN data_usage < 0 THEN 1 ELSE 0 END) neg_usage,
  min(bill_amount), max(bill_amount), avg(bill_amount),
  min(data_usage), max(data_usage), avg(data_usage) FROM sp""").df().to_string())
# months per customer distribution
print(con.execute("""WITH m AS (SELECT customer_id, count(*) months FROM sp GROUP BY 1)
  SELECT months, count(*) n_customers FROM m GROUP BY 1 ORDER BY 1 DESC LIMIT 10""").df().to_string())
print(con.execute("""WITH m AS (SELECT customer_id, count(*) months FROM sp GROUP BY 1)
  SELECT months, count(*) n_customers FROM m GROUP BY 1 ORDER BY 1 ASC LIMIT 10""").df().to_string())
# duplicates
print(con.execute("SELECT count(*) FROM (SELECT customer_id, billing_year_month, count(*) c FROM sp GROUP BY 1,2 HAVING c>1)").df().to_string())
