const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/video.html');await p.waitForLoadState('networkidle');await p.evaluate(()=>document.fonts.ready);
const fps=30,D=16,n=fps*D;const only=process.argv[2];
if(only){for(const t of only.split(',')){await p.evaluate(x=>setT(x),+t);await p.screenshot({path:__dirname+'/prev_'+t+'.png'})}}
else for(let i=0;i<n;i++){await p.evaluate(x=>setT(x),i/fps);await p.screenshot({path:__dirname+'/frames/f'+String(i).padStart(4,'0')+'.jpg',type:'jpeg',quality:92})}
await b.close()})();
