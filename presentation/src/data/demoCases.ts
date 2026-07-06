// Copilot demosu icin 3 gercek-veri-tabanli vaka.
// Dokuman ID'leri gercek bilgi bankasindan; risk skorlari WP2 test skorlarindan alinmis temsili degerlerdir.
export type DemoDoc = { document_id: string; title: string; score: number; excerpt: string };
export type DemoCase = {
  id: string;
  label: string;
  riskLevel: 'high' | 'medium' | 'low';
  message: string;
  category: string;
  risk: number; // 0-1
  riskReasons: string[];
  topDocs: DemoDoc[];
  suggestedAction: string;
  agentReply: string;
};

export const demoCases: DemoCase[] = [
  {
    id: 'roaming-high',
    label: 'Yüksek risk · Roaming',
    riskLevel: 'high',
    message: 'Yurt dışındayım, internet paketim çalışmıyor ve faturam çok yüksek geldi.',
    category: 'roaming / roaming_charges',
    risk: 0.33,
    riskReasons: [
      'Son 3 ayda 4 şikâyet (2\'si roaming — kritik kategori)',
      'Yüksek plan seviyesi: 281 birim/ay (kayıp maliyeti yüksek)',
      'Görüşmeler uzuyor: son görüşme 8 tur',
    ],
    topDocs: [
      { document_id: 'DOC000012', title: 'Roaming Ücretleri', score: 0.86, excerpt: 'Yurtdışı kullanımı için beklenenden yüksek ücret yansıtıldı.' },
      { document_id: 'DOC000017', title: 'Roaming Ücretleri', score: 0.84, excerpt: 'Yurtdışı kullanımı için beklenenden yüksek ücret yansıtıldı.' },
      { document_id: 'DOC000092', title: 'Roaming Ücretleri', score: 0.83, excerpt: 'Yurtdışı kullanımı için beklenenden yüksek ücret yansıtıldı.' },
    ],
    suggestedAction: 'VIP kanala aktar + jest teklif et + teknik kayıt aç',
    agentReply:
      'Merhaba, yurt dışında yaşadığınız bağlantı ve fatura sorununu görüyorum; öncelikle yaşattığımız deneyim için özür dilerim. Roaming ücretlerinizle ilgili hesabınızı VIP önceliğiyle incelemeye aldım ve bağlantı sorununuz için teknik kayıt oluşturdum. Mağduriyetiniz için faturanıza bir jest tanımlamayı da değerlendiriyoruz — 24 saat içinde size dönüş yapacağız.',
  },
  {
    id: 'coverage-medium',
    label: 'Orta risk · Kapsama',
    riskLevel: 'medium',
    message: 'Evde telefon hiç çekmiyor, bu konuda üçüncü kez arıyorum artık.',
    category: 'coverage / indoor_coverage',
    risk: 0.13,
    riskReasons: [
      'Aynı sorun 3. kez tekrar ediyor (kronik sorun: ayrılma riski 2 kat)',
      'Kapsama kritik kategori: ayrılma tetikleyicisi %17,2',
      'Orta plan seviyesi: 52 birim/ay',
    ],
    topDocs: [
      { document_id: 'DOC000006', title: 'Bina İçi Kapsama', score: 0.81, excerpt: 'Bina içinde sinyal seviyesi çok düşük veya yok.' },
      { document_id: 'DOC000049', title: 'Bina İçi Kapsama', score: 0.79, excerpt: 'Bina içinde sinyal seviyesi çok düşük veya yok.' },
      { document_id: 'DOC000103', title: 'Bina İçi Kapsama', score: 0.78, excerpt: 'Bina içinde sinyal seviyesi çok düşük veya yok.' },
    ],
    suggestedAction: 'Teknik öncelik ver + çözüm sonrası jest düşün',
    agentReply:
      'Merhaba, bina içi kapsama sorununuzun üçüncü kez tekrar ettiğini görüyorum ve bunun için içtenlikle özür dilerim. Konuyu bu kez öncelikli müdahale kuyruğuna aldım; teknik ekibimiz sinyal ölçümü için sizinle bugün iletişime geçecek. Sorun çözüldükten sonra memnuniyetinizi teyit etmek için sizi ayrıca arayacağız.',
  },
  {
    id: 'billing-low',
    label: 'Düşük risk · Fatura',
    riskLevel: 'low',
    message: 'Faturamda "servis ücreti" diye bir kalem var, bu nedir acaba?',
    category: 'billing / unexpected_fee',
    risk: 0.02,
    riskReasons: [
      'İlk şikâyeti — geçmişte kritik kategori yok',
      'Sorun tipi self-servis: fatura kalemi açıklaması',
      'Düşük ayrılma riski: standart akış yeterli',
    ],
    topDocs: [
      { document_id: 'DOC000038', title: 'Beklenmeyen Ücret', score: 0.83, excerpt: 'Faturada açıklaması olmayan beklenmedik bir kalem görünüyor.' },
      { document_id: 'DOC000060', title: 'Beklenmeyen Ücret', score: 0.82, excerpt: 'Faturada açıklaması olmayan beklenmedik bir kalem görünüyor.' },
      { document_id: 'DOC000104', title: 'Beklenmeyen Ücret', score: 0.80, excerpt: 'Faturada açıklaması olmayan beklenmedik bir kalem görünüyor.' },
    ],
    suggestedAction: 'Bot / self-servis yönlendirmesi uygun',
    agentReply:
      'Merhaba! Faturanızdaki "servis ücreti" kalemi, fatura detay sayfanızda dökümüyle birlikte açıklanmaktadır. Hesabım > Fatura Detayı adımından ilgili kalemin hangi kullanım için yansıdığını anında görebilirsiniz. Dilerseniz detayı birlikte de inceleyebiliriz.',
  },
];
