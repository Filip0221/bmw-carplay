// SVG -> PNG 192x192 (tyle najwięcej przyjmuje nbt_carplay)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:192,height:192}});
for(const n of [1,2,3]){await p.setContent('<style>*{margin:0}svg{display:block;width:192px;height:192px}</style>'+fs.readFileSync(path.join(__dirname,`ikona-${n}.svg`),'utf8'));
await p.screenshot({path:path.join(__dirname,`ikona-${n}.png`)});}await b.close();})();
