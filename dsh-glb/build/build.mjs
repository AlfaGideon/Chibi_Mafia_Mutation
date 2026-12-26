import {build} from 'esbuild-wasm'
import {copyFileSync} from 'node:fs'
copyFileSync('node_modules/three/LICENSE','../plugin/THREE-LICENSE')
await build({entryPoints:['view.jsx'],outfile:'../plugin/client.js',bundle:true,minify:true,format:'iife',globalName:'viewer',target:'es2022',banner:{js:`window.__ModuleLoader__.load({id:'@local/glb-viewer',factory(require){const React=require('react');`},footer:{js:'return viewer;}});'}})
