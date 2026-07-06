import duckdb
con = duckdb.connect('analysis/bundlekom.duckdb')

print('=== T1. Kullanim gidisati: churn oncesi son aylarda GB dusuyor mu? ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m, data_usage FROM spending),
last AS (SELECT customer_id, max(m) lm, count(*) n FROM sp GROUP BY 1 HAVING n >= 8),
lab AS (SELECT customer_id, lm, (lm < 24312) churned FROM last),
j AS (SELECT s.customer_id, l.churned,
        avg(CASE WHEN s.m > l.lm - 3 THEN s.data_usage END) last3_gb,
        avg(CASE WHEN s.m <= l.lm - 3 THEN s.data_usage END) before_gb
      FROM sp s JOIN lab l USING (customer_id) GROUP BY 1,2)
SELECT churned, round(avg(last3_gb/before_gb),4) usage_ratio_last3_vs_before, count(*) n
FROM j GROUP BY 1""").df().to_string())

print()
print('=== T2. Kronik ayni-sorun vs cesitli sorunlar: hangisi daha cok kacirir? ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
lab AS (SELECT customer_id, m, (next_m IS NULL OR next_m > m+1) leaves FROM nxt WHERE m < 24312),
-- son 3 ayda 3+ sikayeti olanlar: hepsi ayni subcat mi (kronik) yoksa farkli mi (cesitli)?
cm AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m, problem_subcategory FROM complaints),
w AS (SELECT l.customer_id, l.m, l.leaves, count(*) n_cmp, count(DISTINCT c.problem_subcategory) n_subs,
             max(cnt_same.mx) max_same
      FROM lab l JOIN cm c ON c.customer_id=l.customer_id AND c.m BETWEEN l.m-2 AND l.m
      JOIN LATERAL (SELECT max(cnt) mx FROM (SELECT count(*) cnt FROM cm c2 WHERE c2.customer_id=l.customer_id AND c2.m BETWEEN l.m-2 AND l.m GROUP BY c2.problem_subcategory)) cnt_same ON TRUE
      GROUP BY 1,2,3 HAVING n_cmp >= 3)
SELECT CASE WHEN max_same >= 3 THEN 'kronik (ayni sorun 3+)'
            WHEN n_subs = n_cmp THEN 'cesitli (hepsi farkli)' ELSE 'karisik' END profil,
       count(*) n, round(avg(CASE WHEN leaves THEN 1.0 ELSE 0 END),4) p_leave
FROM w GROUP BY 1 ORDER BY 3 DESC""").df().to_string())

print()
print('=== T3. Ofke varyanti gercek tekrar isareti mi? (ayni subcat gecmisiyle iliskisi) ===')
print(con.execute("""
WITH cm AS (SELECT customer_id, problem_subcategory,
              CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m,
              (first_msg LIKE 'Bu konuda%') angry,
              row_number() OVER (PARTITION BY customer_id, problem_subcategory ORDER BY billing_year_month) nth_same
            FROM complaints)
SELECT CASE WHEN nth_same = 1 THEN 'ilk kez bu sorun' WHEN nth_same = 2 THEN '2. kez' ELSE '3.+ kez' END sira,
       round(avg(CASE WHEN angry THEN 1.0 ELSE 0 END),4) ofke_varyanti_orani, count(*) n
FROM cm GROUP BY 1 ORDER BY 1""").df().to_string())

print()
print('=== T4a. Mevsimsellik: roaming yazin artiyor mu? ===')
print(con.execute("""
WITH c AS (SELECT substr(billing_year_month,5,2) mon, problem_category FROM complaints)
SELECT mon, round(avg(CASE WHEN problem_category='roaming' THEN 1.0 ELSE 0 END),4) roaming_payi,
       count(*) n FROM c GROUP BY 1 ORDER BY 1""").df().to_string())

print()
print('=== T4b. Dondurma girisleri mevsimsel mi? (gap baslangic aylari) ===')
print(con.execute("""
WITH sp AS (SELECT customer_id, CAST(substr(billing_year_month,1,4) AS INT)*12+CAST(substr(billing_year_month,5,2) AS INT) m FROM spending),
nxt AS (SELECT customer_id, m, lead(m) OVER (PARTITION BY customer_id ORDER BY m) next_m FROM sp),
gapstart AS (SELECT ((m) % 12) + 1 gap_month FROM nxt WHERE next_m IS NOT NULL AND next_m > m+1)
SELECT gap_month, count(*) n FROM gapstart GROUP BY 1 ORDER BY 1""").df().to_string())
