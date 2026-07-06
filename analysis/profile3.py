import duckdb
con = duckdb.connect()
D = 'data/'
con.execute(f"CREATE VIEW c AS SELECT * FROM read_json_auto('{D}customer_complaints.json.gz', format='newline_delimited', maximum_object_size=10000000)")

print('--- schema ---')
print(con.execute("DESCRIBE c").df().to_string())
print('--- counts ---')
print(con.execute("SELECT count(*) n, count(DISTINCT customer_id) uniq FROM c").df().to_string())
print('--- nulls / label gaps ---')
print(con.execute("""SELECT
 sum(CASE WHEN problem_category IS NULL OR problem_category='' THEN 1 ELSE 0 END) null_cat,
 sum(CASE WHEN problem_subcategory IS NULL OR problem_subcategory='' THEN 1 ELSE 0 END) null_sub,
 sum(CASE WHEN billing_year_month IS NULL THEN 1 ELSE 0 END) null_month,
 sum(CASE WHEN chat_history IS NULL OR len(chat_history)=0 THEN 1 ELSE 0 END) empty_chat
FROM c""").df().to_string())
print('--- category dist ---')
print(con.execute("SELECT problem_category, count(*) n FROM c GROUP BY 1 ORDER BY 2 DESC").df().to_string())
print('--- subcategory count ---')
print(con.execute("SELECT count(DISTINCT problem_subcategory) FROM c").df().to_string())
