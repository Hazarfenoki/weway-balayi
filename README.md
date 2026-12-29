# Weway Balayı — weway.com.tr

Weway Balayı web sitesinin kaynak dosyaları.

- `main` dalına gönderilen her değişiklik GitHub Actions ile FTP üzerinden weway.com.tr'ye otomatik yayınlanır (`.github/workflows/yayinla.yml`).
- Yalnızca değişen dosyalar gönderilir. Sunucuda bu depoda olmayan dosyalar (eski fotoğraflar, videolar, `_blob/` fotoğraf paketleri) silinmez.
- FTP bilgileri depo ayarlarındaki gizli değişkenlerde (Secrets) durur: `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`.

## Yayın nasıl çalışıyor (29 Aralık 2026'dan beri)

EclitGO FTP'yi kapattı. `main` dalına gönderilen her değişiklikte `liste.yml` dosya listesini `yayin-listesi` dalına yazar.
Sunucudaki cron (`/home/wewaycom/weway-guncelle.php`, 5 dakikada bir) listeyi okuyup yalnızca değişen dosyaları GitHub'dan alır.
Sonuç: https://weway.com.tr/yayin-durumu.txt (TAMAM + sürüm, ya da HATA + neden).
