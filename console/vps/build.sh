#!/bin/sh
set -eu
mkdir -p public
cp index.html login.html fonts.css public/
cp -R fonts public/
cp ../app/page.tsx ../app/globals.css ../app/LiveOffice.tsx ../app/live-office.css .
mkdir -p vendor
cp -R ../app/vendor/affectui vendor/
cp ../app/vendor/affectui/LICENSE public/affectui-LICENSE.txt
trap 'rm -f page.tsx globals.css LiveOffice.tsx live-office.css catalog.json main.tsx; rm -rf vendor/affectui; rmdir vendor 2>/dev/null || true' EXIT
python3 ../../scripts/nx_console.py > catalog.json
cat > main.tsx <<'JS'
import {createRoot} from 'react-dom/client'
import Page from './page'
import './globals.css'
createRoot(document.getElementById('root')!).render(<Page/>)
JS
./node_modules/.bin/esbuild main.tsx --bundle --jsx=automatic --minify --outfile=public/app.js
STAMP=$(python3 -c "import hashlib;print(hashlib.sha256(open('public/app.js','rb').read()).hexdigest()[:12])")
python3 - "$STAMP" <<'PYEOF'
import pathlib,sys
p=pathlib.Path('public/index.html');t=p.read_text()
t=t.replace('/app.css','/app.css?v='+sys.argv[1]).replace('/app.js','/app.js?v='+sys.argv[1])
p.write_text(t)
PYEOF
