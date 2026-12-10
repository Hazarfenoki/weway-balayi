# FTP-Deploy-Action'ın sunucudaki senkron kaydını (.ftp-deploy-sync-state.json) yeniden oluşturur.
# Kullanım: python3 durum_olustur.py <yuklenmemis_dosya_listesi> <cikti>
# Listede yer alan dosyalar kayda yazılmaz (ya da yanlış özetle yazılır), böylece bir sonraki
# yayında yalnızca onlar gönderilir.
import os, sys, json, hashlib, time, fnmatch
skip = set(l.strip() for l in open(sys.argv[1]) if l.strip())
out = sys.argv[2]
def excluded(p):
    parts = p.split('/')
    if any(x.startswith('.git') for x in parts): return True
    if p == 'README.md': return True
    return False
recs = []
for root, dirs, files in os.walk('.'):
    rel = os.path.relpath(root, '.').replace(os.sep, '/')
    rel = '' if rel == '.' else rel
    dirs[:] = sorted(d for d in dirs if not excluded((rel + '/' + d).lstrip('/')))
    for d in dirs:
        recs.append({"type": "folder", "name": (rel + '/' + d).lstrip('/')})
    for f in sorted(files):
        p = (rel + '/' + f).lstrip('/')
        if excluded(p) or p == '.ftp-deploy-sync-state.json': continue
        fp = os.path.join(root, f)
        if p in skip:
            continue
        h = hashlib.sha256()
        with open(fp, 'rb') as fh:
            for ch in iter(lambda: fh.read(1 << 20), b''): h.update(ch)
        recs.append({"type": "file", "name": p, "size": os.path.getsize(fp), "hash": h.hexdigest()})
state = {"description": "DO NOT DELETE THIS FILE. This file is used to keep track of which files have been synced in the most recent deployment. If you delete this file a resync will need to be done (which can take a while) - read more: https://github.com/SamKirkland/FTP-Deploy-Action",
         "version": "1.0.0", "generatedTime": int(time.time() * 1000), "data": recs}
json.dump(state, open(out, 'w'), indent=4)
print(len(recs), 'kayıt;', len(skip), 'dosya gönderilmek üzere dışarıda bırakıldı')
