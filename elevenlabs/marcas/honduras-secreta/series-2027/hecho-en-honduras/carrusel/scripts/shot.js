const {chromium}=require('playwright');
(async()=>{const [f,pre]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+process.cwd()+'/'+f);await p.waitForTimeout(1000);
const els=await p.$$('section');for(let i=0;i<els.length;i++)await els[i].screenshot({path:`out/${pre}_${String(i+1).padStart(2,'0')}.png`});await b.close();})();
