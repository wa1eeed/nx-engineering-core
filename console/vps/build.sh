#!/bin/sh
set -eu
mkdir -p public
cp index.html login.html fonts.css public/
cp -R fonts public/
cp ../app/page.tsx ../app/globals.css ../app/LiveOffice.tsx ../app/live-office.css .
mkdir -p vendor
cp -R ../app/vendor/affectui vendor/
cp -R ../app/vendor/shadcn vendor/
cp ../app/vendor/affectui/LICENSE public/affectui-LICENSE.txt
trap 'rm -f page.tsx globals.css LiveOffice.tsx live-office.css catalog.json main.tsx; rm -rf vendor/affectui vendor/shadcn; rmdir vendor 2>/dev/null || true' EXIT
python3 ../../scripts/nx_console.py > catalog.json
cat > main.tsx <<'JS'
import {createRoot} from 'react-dom/client'
import Page from './page'
import './globals.css'
createRoot(document.getElementById('root')!).render(<Page/>)
JS
./node_modules/.bin/esbuild main.tsx --bundle --jsx=automatic --minify --outfile=public/app.js
# D75: console CSP (default-src 'self', no unsafe-inline) blocks vendor
# components' injected <style> elements, which left EmptyState icons giant
# and avatars blank. Extract each vendored component's css template into the
# served stylesheet instead of weakening CSP.
python3 - <<'PYEOF'
import pathlib,re
out=[]
for f in sorted(pathlib.Path('vendor/affectui').glob('*.tsx')):
    m=re.search(r'const css = /\* css \*/ `(.*?)`;',f.read_text(),re.S)
    if m: out.append('/* affectui:'+f.name+' */\n'+m.group(1))
assert len(out)>=10, len(out)
with open('public/app.css','a') as fh: fh.write('\n'+'\n'.join(out))
PYEOF
STAMP=$(python3 -c "import hashlib;print(hashlib.sha256(open('public/app.js','rb').read()).hexdigest()[:12])")
python3 - "$STAMP" <<'PYEOF'
import pathlib,sys
p=pathlib.Path('public/index.html');t=p.read_text()
t=t.replace('/app.css','/app.css?v='+sys.argv[1]).replace('/app.js','/app.js?v='+sys.argv[1])
p.write_text(t)
PYEOF
