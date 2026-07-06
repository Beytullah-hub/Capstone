import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')
D = 'data/'
con.execute(f"CREATE OR REPLACE TABLE customer AS SELECT * FROM read_json_auto('{D}customer.json.gz', format='newline_delimited')")
con.execute(f"CREATE OR REPLACE TABLE spending AS SELECT * FROM read_json_auto('{D}customer_spending.json.gz', format='newline_delimited')")
# complaints: keep labels + chat stats + first customer message (for NLP sampling), not full text (kept in raw file)
con.execute(f"""CREATE OR REPLACE TABLE complaints AS
SELECT customer_id, billing_year_month, problem_category, problem_subcategory,
       len(chat_history) AS n_turns,
       chat_history[1].text AS first_msg,
       chat_history[-1].site AS last_site,
       chat_history[-1].text AS last_msg
FROM read_json_auto('{D}customer_complaints.json.gz', format='newline_delimited', maximum_object_size=10000000)""")
con.execute("""CREATE OR REPLACE TABLE ref_docs AS
SELECT * FROM read_csv_auto('analysis/reference_parsed.csv', header=true)""")
print(con.execute("SELECT 'customer', count(*) FROM customer UNION ALL SELECT 'spending', count(*) FROM spending UNION ALL SELECT 'complaints', count(*) FROM complaints UNION ALL SELECT 'ref_docs', count(*) FROM ref_docs").df().to_string())
