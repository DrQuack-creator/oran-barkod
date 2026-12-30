# Oran Barkod · Otomatik Güncellenen Site Kurulumu (Ücretsiz)

Bu klasördeki dosyalar **GitHub Pages + GitHub Actions** ile tamamen ücretsiz ve otomatik güncellenen bir web sitesi olarak çalışır.

## 4 Adımda Kurulum

1. **GitHub'da yeni depo (repository) aç:**
   - [github.com](https://github.com) hesabına giriş yap (yoksa ücretsiz oluştur).
   - Sağ üstteki **+** simgesinden **New repository** de, adını örneğin `oran-barkod` koy, **Public** seç ve **Create repository**'e tıkla.

2. **Dosyaları yükle:**
   - Açılan sayfada **uploading an existing file** bağlantısına tıkla.
   - Bu zip'ten çıkardığın tüm dosya ve klasörleri (`index.html`, `data/`, `scripts/`, `.github/` ve `KURULUM.md`) sürükleyip bırak ve **Commit changes** de.
   - *Not:* `.github` klasörü gizli dosya olarak görünmüyorsa, dosya yöneticinde "Gizli dosyaları göster" seçeneğini aç (Windows: Görünüm → Gizli öğeler, Mac: `Cmd + Shift + .`).

3. **Web sitesini aktif et (GitHub Pages):**
   - Depoda **Settings → Pages** menüsüne gir.
   - **Branch** kısmından `main` ve `/ (root)` seçip **Save** de.
   - 1–2 dakika içinde siten `https://<kullanici-adin>.github.io/oran-barkod/` adresinde yayına girer. Bu linki telefonunda açıp **Ana Ekrana Ekle** diyerek uygulama gibi kullanabilirsin.

4. **Otomatik güncellemeyi aç (GitHub Actions):**
   - Depoda **Settings → Actions → General** menüsüne gir.
   - En altta **Workflow permissions** bölümünde **Read and write permissions** seçeneğini işaretleyip **Save** de.
   - Artık her **Pazartesi ve Perşembe** sabahı sistem `football-data.co.uk` üzerinden yeni oynanan maçları kendisi indirip siteni otomatik güncelleyecek. İstediğin zaman **Actions → Mac Verilerini Otomatik Guncelle → Run workflow** diyerek anında da güncelleyebilirsin.
