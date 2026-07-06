import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== 1. subcategory -> category nesting in complaints (is it clean?) ===')
print(con.execute("""SELECT problem_subcategory, count(DISTINCT problem_category) n_cats,
  string_agg(DISTINCT problem_category, ',') cats
FROM complaints GROUP BY 1 HAVING n_cats > 1 ORDER BY 1""").df().to_string())

print('=== 2. doc subcat vs complaint subcat overlap ===')
print(con.execute("""SELECT
 (SELECT count(DISTINCT subcat) FROM ref_docs) doc_subcats,
 (SELECT count(DISTINCT problem_subcategory) FROM complaints) complaint_subcats,
 (SELECT count(*) FROM (SELECT DISTINCT subcat FROM ref_docs) d
   WHERE subcat NOT IN (SELECT DISTINCT problem_subcategory FROM complaints)) doc_only,
 (SELECT count(*) FROM (SELECT DISTINCT problem_subcategory s FROM complaints) c
   WHERE s NOT IN (SELECT DISTINCT subcat FROM ref_docs)) complaint_only""").df().to_string())

print('=== 3. doc kategori (TR) vs complaint category via subcat bridge ===')
print(con.execute("""SELECT d.kategori, c.problem_category, count(DISTINCT d.subcat) n_subcats, count(DISTINCT d.document_id) n_docs
FROM ref_docs d JOIN (SELECT DISTINCT problem_category, problem_subcategory FROM complaints) c
  ON d.subcat = c.problem_subcategory
GROUP BY 1,2 ORDER BY 1,4 DESC""").df().to_string())

print('=== 4. complaints without spending row same month (ghost complaints) ===')
print(con.execute("""SELECT count(*) FROM complaints c
LEFT JOIN spending s USING (customer_id, billing_year_month)
WHERE s.customer_id IS NULL""").df().to_string())

print('=== 5. complaints AFTER last spending month (post-churn complaints) ===')
print(con.execute("""WITH last AS (SELECT customer_id, max(billing_year_month) lm FROM spending GROUP BY 1)
SELECT count(*) FROM complaints c JOIN last l USING (customer_id) WHERE c.billing_year_month > l.lm""").df().to_string())

print('=== 6. last agent message samples (resolution signal?) ===')
print(con.execute("SELECT last_site, count(*) FROM complaints GROUP BY 1").df().to_string())
print(con.execute("SELECT last_msg, count(*) n FROM complaints WHERE last_site='agent' GROUP BY 1 ORDER BY 2 DESC LIMIT 15").df().to_string())

print('=== 7. turn count dist ===')
print(con.execute("SELECT n_turns, count(*) FROM complaints GROUP BY 1 ORDER BY 1").df().to_string())
