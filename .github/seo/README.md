SEO açılış sayfaları üretimi (index.html verisinden):
  cd <repo> && (python3 -m http.server 8811 &) && pip install playwright && python3 -m playwright install chromium
  python3 .github/seo/seo_extract.py      # /tmp/seo_data.json
  python3 .github/seo/seo_build.py .      # /<dest>-balayi/, /otel/<slug>/, /balayi-destinasyonlari/, sitemap.xml, robots.txt
index.html'e otel/destinasyon eklendiğinde ya da metin değiştiğinde yeniden çalıştırın.
