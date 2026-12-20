#!/bin/sh
set -eu
mkdir -p public
cp index.html login.html public/
cp ../app/page.tsx ../app/globals.css .
trap 'rm -f page.tsx globals.css catalog.json main.tsx' EXIT
python3 ../../scripts/nx_console.py > catalog.json
cat > main.tsx <<'JS'
import {createRoot} from 'react-dom/client'
import Page from './page'
import './globals.css'
createRoot(document.getElementById('root')!).render(<Page/>)
JS
./node_modules/.bin/esbuild main.tsx --bundle --jsx=automatic --minify --outfile=public/app.js
