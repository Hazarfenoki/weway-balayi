import json, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.route("**/*", lambda r: r.abort() if r.request.resource_type in ("image","media","font") or "googletagmanager" in r.request.url else r.continue_())
        await pg.goto("http://localhost:8811/index.html", wait_until="domcontentloaded", timeout=120000)
        await pg.wait_for_timeout(3000)
        data = await pg.evaluate("""() => {
          const H={};
          for (const k in HOTEL_LIST){ const h=HOTEL[k]||{}; H[k]={ad:HOTEL_LIST[k].ad, ulke:HOTEL_LIST[k].ulke, atol:HOTEL_LIST[k].atol||'',
             odalar:(h.odalar||[]).map(o=>o.ad), not:h.not||'', yildiz:HOTEL_LIST[k].yildiz||h.yildiz||'',
             kapak:(typeof KAPAK!=='undefined' && KAPAK['otel-'+k])?KAPAK['otel-'+k]:null,
             kisa:h.kisa||'', tanitim:h.tanitim||'', oduller:h.oduller||null, facts:h.facts||null, konum:h.konum||null, balayi:h.balayi||null, spa:h.spa||null, aktivite:h.aktivite||null, yemek:h.yemek||null, keys:Object.keys(h)} }
          const D={}; for(const d of DEST){ D[d.id]={c:COUNTRY[d.id]||null, v:VIZE[d.id]||null, r:REHBER[d.id]||null} } return {DEST, H, D, hasDI: typeof DESTINFO};
        }""")
        json.dump(data, open('/tmp/seo_data.json','w'), ensure_ascii=False, indent=1)
        await b.close()
asyncio.run(main())
