# Weway Balayı — weway.com.tr

Weway Balayı web sitesinin kaynak dosyaları.

- `main` dalına gönderilen her değişiklik GitHub Actions ile FTP üzerinden weway.com.tr'ye otomatik yayınlanır (`.github/workflows/yayinla.yml`).
- Yalnızca değişen dosyalar gönderilir. Sunucuda bu depoda olmayan dosyalar (eski fotoğraflar, videolar, `_blob/` fotoğraf paketleri) silinmez.
- FTP bilgileri depo ayarlarındaki gizli değişkenlerde (Secrets) durur: `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`.
