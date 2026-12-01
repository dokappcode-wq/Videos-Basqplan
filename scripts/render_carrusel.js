const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+require('path').resolve(__dirname,'../carrusel/carrusel.html'));await p.waitForTimeout(800);
for(let i=1;i<=6;i++)await (await p.$('#s'+i)).screenshot({path:require('path').resolve(__dirname,`../carrusel/slide_0${i}.png`)});await b.close()})()
