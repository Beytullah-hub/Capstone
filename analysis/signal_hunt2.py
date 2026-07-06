import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== T5. Gorusme uzunlugu (tur sayisi) o ay -> ertesi ay ayrilma ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) leaves FROM nxt WHERE m < 24312),
cm AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m, max(n_turns) mx FROM complaints GROUP BY 1,2)
SELECT cm.mx max_turns, count(*) n, round(avg(CASE WHEN leaves THEN 1.0 ELSE 0 END),4) p_leave
FROM lab JOIN cm ON cm.customer_id=lab.customer_id AND cm.m=lab.m GROUP BY 1 ORDER BY 1""").df().to_string())

print()
print('=== T6. Tutarlilik: data_limit_exceeded sikayetcileri gercekten cok mu kullaniyor? ===')
print(con.execute("""
WITH u AS (SELECT customer_id, avg(data_usage) au FROM spending GROUP BY 1),
d AS (SELECT DISTINCT customer_id FROM complaints WHERE problem_subcategory = 'data_limit_exceeded')
SELECT (d.customer_id IS NOT NULL) kota_sikayetcisi, round(avg(u.au),1) ort_gb, count(*) n
FROM u LEFT JOIN d USING (customer_id) GROUP BY 1""").df().to_string())

print()
print('=== T7a. Win-back: dondurma suresi uzadikca donme sansi dusuyor mu? ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
-- her ayrilma olayi: geri dondu mu? (next_m var = dondu). Sag-sansur: son aylardaki ayrilmalarda donus penceresi kisa,
-- bu yuzden sadece 202412 oncesi ayrilmalari al (en az 12 ay donus sansi)
ev AS (SELECT customer_id, m, next_m, (next_m IS NOT NULL) returned,
              CASE WHEN next_m IS NOT NULL THEN next_m - m - 1 END gap_len
       FROM nxt WHERE (next_m IS NULL OR next_m > m+1) AND m <= 24300)
SELECT round(avg(CASE WHEN returned THEN 1.0 ELSE 0 END),4) genel_donus_orani, count(*) n_ayrilma FROM ev""").df().to_string())
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
ev AS (SELECT next_m - m - 1 gap_len FROM nxt WHERE next_m IS NOT NULL AND next_m > m+1)
SELECT CASE WHEN gap_len <= 3 THEN '1-3 ay' WHEN gap_len <= 6 THEN '4-6 ay' WHEN gap_len <= 12 THEN '7-12 ay' ELSE '13+ ay' END donus_suresi,
       count(*) n FROM ev GROUP BY 1 ORDER BY 1""").df().to_string())

print()
print('=== T7b. Geri donenler ikinci hayatlarinda nasil? (tekrar ayrilma hizi) ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m,
        (m - lag(m) OVER (PARTITION BY customer_id ORDER BY m)) prev_diff FROM sp),
-- ay bazinda: bu ay "donus sonrasi ilk 6 ay" ise vs normalse, ayrilma orani
tagged AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) leaves,
           max(CASE WHEN prev_diff > 1 THEN m END) OVER (PARTITION BY customer_id ORDER BY m ROWS UNBOUNDED PRECEDING) last_return
           FROM nxt)
SELECT CASE WHEN last_return IS NOT NULL AND m - last_return < 6 THEN 'donus sonrasi ilk 6 ay' ELSE 'normal donem' END donem,
       count(*) n, round(avg(CASE WHEN leaves THEN 1.0 ELSE 0 END),4) p_leave
FROM tagged WHERE m < 24312 GROUP BY 1""").df().to_string())

print()
print('=== T8. Ilk sikayet zamanlamasi: erken sikayet eden erken mi gider? ===')
print(con.execute("""
WITH f AS (SELECT customer_id, min(CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT)) - 24276 first_cmp_month FROM complaints GROUP BY 1)
SELECT CASE WHEN f.first_cmp_month IS NULL THEN 'hic sikayet yok'
            WHEN f.first_cmp_month <= 3 THEN 'ilk 3 ayda sikayet'
            WHEN f.first_cmp_month <= 12 THEN '4-12. ayda' ELSE '13.+ ayda' END ilk_sikayet,
       count(*) n, round(avg(CASE WHEN l.churned THEN 1.0 ELSE 0 END),4) churn_rate,
       round(avg(l.n_active),1) ort_aktif_ay
FROM churn_labels l LEFT JOIN f USING (customer_id) GROUP BY 1 ORDER BY 3 DESC""").df().to_string())
