// 사용: node render.js jobs.json   (jobs: [{out, spec}])  — 서버 루트는 ROOT 환경변수
const { chromium } = require('playwright');
const fs = require('fs'); const http = require('http'); const path = require('path');
const ROOT = process.env.ROOT; const HERE = __dirname;
const types = {'.html':'text/html','.js':'text/javascript','.png':'image/png','.gltf':'model/gltf+json','.glb':'model/gltf-binary','.bin':'application/octet-stream','.json':'application/json'};
const srv = http.createServer((req,res)=>{
  let u = decodeURIComponent(req.url.split('?')[0]);
  let f = u==='/render.html' ? path.join(HERE,'render.html') : path.join(ROOT, u);
  fs.readFile(f,(e,d)=>{ if(e){res.writeHead(404);res.end();return;} res.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'}); res.end(d); });
}).listen(0, async ()=>{
  const port = srv.address().port;
  const browser = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const page = await browser.newPage();
  page.on('console', m=>{ if(m.type()==='error') console.error('[page]', m.text()); });
  page.on('pageerror', e=>console.error('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/render.html`);
  await page.waitForFunction('window.ready===true');
  const arg = process.argv[2];
  if (arg === 'inspect') { console.log(JSON.stringify(await page.evaluate(u=>window.inspect(u), process.argv[3]))); }
  else {
    const jobs = JSON.parse(fs.readFileSync(arg));
    for (const j of jobs) {
      const url = await page.evaluate(s=>window.renderSpec(s), j.spec);
      fs.mkdirSync(path.dirname(j.out),{recursive:true});
      fs.writeFileSync(j.out, Buffer.from(url.split(',')[1],'base64'));
    }
    console.log('rendered', jobs.length);
  }
  await browser.close(); srv.close();
});
