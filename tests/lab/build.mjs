import {build} from 'vite';
await build({configFile:false,logLevel:"error",oxc:{jsx:{runtime:"automatic"}},build:{
  outDir:'.quality/fixture',copyPublicDir:false,
  rollupOptions:{input:'tests/lab/fixture.jsx',output:{entryFileNames:'lab.js'}}
}});
