const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const [v,ar,t0,t1,out]=process.argv.slice(2);const FPS=30;const W=ar==='v'?1080:1920,H=ar==='v'?1920:1080;
 const b=await chromium.launch({args:['--allow-file-access-from-files','--autoplay-policy=no-user-gesture-required']});
 const pg=await b.newPage({viewport:{width:W,height:H}});pg.on('pageerror',e=>console.log('ERR',e.message));
 await pg.goto(`file://${process.cwd()}/film.html?v=${v}&ar=${ar}`);await pg.evaluate('window.READY');await pg.waitForTimeout(400);
 const tmp=out.replace('.mp4','.part.mp4');
 const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',String(FPS),tmp],{stdio:['pipe','inherit','inherit']});
 const n0=Math.round(+t0*FPS),n1=Math.round(+t1*FPS);const st=Date.now();
 for(let n=n0;n<n1;n++){await pg.evaluate(`render(${n/FPS})`);const buf=await pg.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();fs.renameSync(tmp,out);console.log(out,n1-n0,'frames',((Date.now()-st)/1000).toFixed(1)+'s')})();
