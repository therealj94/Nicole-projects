const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for (const [f,w,h,pre] of [['mood.html',1920,1080,'Moodboard'],['story.html',1080,1920,'Historia']]){
 const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+process.cwd()+'/'+f);await p.waitForTimeout(800);
 const els=await p.$$('section');for(let i=0;i<els.length;i++)await els[i].screenshot({path:`out/${pre}_${i+1}.png`});await p.close();}
await b.close();})();
