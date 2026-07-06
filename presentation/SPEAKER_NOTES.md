# Konuşma Notları — slide başına 30–45 saniye

## Slide 1 — Hero
Bundlekom, mobil ve interneti tek pakette satan bir operatör. Biz bu projede 3 yıllık operasyonel veriyi aldık ve tek bir soruya cevap ürettik: müşteri kaybını nasıl aksiyona dönüştürürüz? Dört sayı hikâyenin özeti: 200 bin müşteriyle başlıyoruz, üç yılda yüzde 61'i gidiyor, bu ayda 5,87 milyon birim gelir riski demek — ve kurduğumuz sistem gidenlerin yüzde 44,6'sını önceden yakalıyor.

## Slide 2 — Problem bize verilmedi
Önemli bir detay: bize hedef değişken ya da hazır bir problem verilmedi. İlk işimiz veriyi denetlemek ve içine bilinçli yerleştirilmiş tuzakları elemekti. Bu keşif yolculuğu bizi net bir iş problemine götürdü: müşteri kaybı. Sonrası klasik bir ürün zinciri: risk modeli, temsilci copilot'u ve yatırım getirisi hesabı.

## Slide 3 — Taban eriyor
Mavi alan aktif müşteri: 200 binden 77 bine iniyor. Kırmızı kesikli çizgi aylık gelir: 9,45 milyondan 4,35 milyona. Ve kritik detay: bu üç yılda tek bir yeni müşteri girişi yok — kayıp telafi edilmiyor. Sarı çizgiler Ocak zamları; birazdan onlara döneceğim.

## Slide 4 — Suçlu zam değil, deneyim
İlk şüpheli zamdı: her Ocak belirgin zam var. Ama zam aylarında ayrılma oranı kıpırdamıyor. Gerçek tetikleyici bu grafikte: şikâyetsiz ayda ayrılma binde 17. Bir şikâyet yüzde 6'ya, üç şikâyet yüzde 15'e, altı ve üzeri yüzde 31'e çıkarıyor. Müşteri zamdan değil, çözülmeyen deneyim biriktiği için gidiyor.

## Slide 5 — Her şikâyet eşit değil
Peki her şikâyet aynı mı? Hayır. Roaming, kapsama ve fatura şikâyetleri müşteriyi kaybettiriyor — yüzde 16 ile 18 arası. Diğer yedi kategori yüzde 8'de kümeleniyor. Bunun operasyonel anlamı şu: önceliği çağrı hacmine göre değil, kaybettirme gücüne göre vermek gerekiyor.

## Slide 6 — Doğru churn tanımı
Teknik görünen ama iş sonucu olan bir karar: churn'ü nasıl tanımlarsınız? "Bu ay fatura yok, gitti" derseniz yanılırsınız — 42 bin müşteri ara verip geri dönüyor. Dört segment görüyorsunuz. Dikkat: sadık müşteriler ayda 62 birim öderken dondurup gidenler 33 birim ödüyor. Ucuz paket müşterisi kaygan. Ve geri dönenler kampanyaya değer: döndükten sonra normal müşteri kadar sadıklar.

## Slide 7 — Erken uyarı
Her ay, her aktif müşteriye bir risk skoru veriyoruz. Bu grafik modelin sınav sonucu — model hiç görmediği beş ayda test edildi. En riskli dilimde gerçekleşen ayrılma yüzde 17,6; en güvenli dilimde binde 2. Operasyon karşılığı: ayda sadece 8 bin kişiyi arayarak gidenlerin yüzde 44,6'sını yakalıyorsunuz. Rastgele aramanın dört buçuk katı.

## Slide 8 — Risk açıklanabilir
Bu bir kara kutu değil. Modeli iki şey besliyor: bu ayki kritik kategori şikâyeti ve müşterinin plan seviyesi. Yani formül basit: kötü deneyim artı düşük plan, yüksek kayıp riski. Bir de ne beslemiyor: şehir ve doğum yılı. Veriye bilinçli konmuş tuzaklardı; ölçtük, sıfır katkı, modele almadık.

## Slide 9 — Aksiyon motoru
Risk skoru tek başına aksiyon değildir. Skoru müşteri değeriyle ve şikâyet kategorisiyle birleştirip önceliğe çeviriyoruz. Sonuç çarpıcı: aynı çağrı kapasitesiyle, değer bazlı sıralama yüzde 46 daha fazla gelir kurtarıyor. Üç kural görüyorsunuz: yüksek risk ve değerde VIP artı jest; orta riskte bot yönlendirmesi; düşük riskte standart akış. Kasım ayı için müşteri müşteri liste hazır.

## Slide 10 — Copilot demo
Şimdi bunu temsilcinin ekranında görelim. [Vaka 1'i seç] Müşteri yurt dışında, internet çalışmıyor, fatura şişmiş. Copilot üç şeyi aynı anda getiriyor: doğru çözüm dokümanları, müşterinin churn riski — yüzde 33, yüksek — ve önerilen aksiyon: VIP kanal artı jest artı teknik kayıt. Taslak yanıt da hazır. [Mesajı değiştirip "Copilot'a sor"a basılabilir — canlı arama çalışır; API yoksa kayıtlı demo devreye girer.]

## Slide 11 — Anlam araması neden değerli
Sistemin arkasındaki bilgi motorunu dürüstçe test ettik. Verideki mesajlar şablon olduğu için o sınavda herkes yüz alıyor — bir şey ölçmüyor. Gerçekçi, günlük dille yazılmış mesajlar ürettik ve sınavı onlarla yaptık: kelime eşleştirme yüzde 50'ye düşüyor, anlam araması yüzde 77'de kalıyor. Gerçek müşteriler şablonla yazmadığı için bu 27 puanlık fark, yatırımın gerekçesi.

## Slide 12 — Bot ekonomisi
Aynı bilgi motorunun ikinci kapısı: müşteri ekranı. Ayda 42 bin canlı görüşme var — müşteri başına sektör normunun on katı. Görüşmeleri üçe ayırdık: bilgi ve ayar işleri botla tamamen çözülür; arıza işlerinde bot karşılayıp kaydı açar; iade kararlarını bilinçli olarak insanda bıraktık. Net sonuç: ayda 12 buçuk bin görüşme, yani yüzde 29, temsilciye hiç düşmez. Yıllık tasarruf 1,5 ile 3,8 milyon birim arası.

## Slide 13 — Yapmadıklarımız
Bu slide bizim için sunumun en önemli sayfalarından biri. Teknik olarak yapılabilir ama iş değeri sıfır beş projeyi bilinçli reddettik: demografi modeli, metin sınıflandırıcı — 2 milyon şikâyette sadece 78 cümle var, ezberden yüz alınır —, sentiment, anomali tespiti ve zaman serisi tahmini. Her "yapmadık" kararının arkasında ölçülmüş bir test var.

## Slide 14 — Mimari
Çözümün tamamı üç soruya cevap veren üç motor: kim gidecek, hangi çözüm, kime hangi aksiyon. Ve iki ekran: temsilci copilot'u ile müşteri self-servisi. Teknoloji detayı bilinçli olarak yok — bu bir iş mimarisi.

## Slide 15 — İş etkisi
Üç etki kanalı: gelir koruma, maliyet azaltma, hizmet kalitesi. Alttaki hesap makinesi canlı: görüşme maliyetini, jest etkisini, kapasiteyi siz seçin — etki anında güncellenir. Bir dürüstlük notu: jest etkisi gözlemsel bir bulgu, nedensel kanıt değil. O yüzden ilk önerimiz büyük yatırım değil; modelin listesi üzerinde küçük bir A/B testi.

## Slide 16 — Final
Kapanış cümlemiz şu: Bundlekom artık şikâyetleri sadece kaydetmiyor; müşteri kaybını önleyen aksiyona dönüştürüyor. Sorularınızı memnuniyetle alırız.
