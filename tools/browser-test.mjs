import {spawn} from 'node:child_process';
import {writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const args=['--headless','--hide-scrollbars','--disable-gpu','--disable-background-networking','--disable-sync','--disable-extensions','--no-first-run','--no-default-browser-check','--user-data-dir='+resolve('sample-profile'),'--remote-debugging-pipe','--no-startup-window'];
if(process.getuid()===0)throw Error('Use an unprivileged test account');
const b=spawn('google-chrome',args,{stdio:['ignore','ignore','ignore','pipe','pipe']});
let seq=0,buf='',pending=new Map(),sid;
const send=(method,params={},sessionId=sid)=>new Promise((resolve,reject)=>{
 const id=++seq;pending.set(id,{resolve,reject});
 b.stdio[3].write(JSON.stringify({method,id,sessionId,params})+'\0');
});
b.stdio[4].setEncoding('utf8');
b.stdio[4].on('data',chunk=>{
 buf+=chunk;
 while(buf.includes('\0')){
 const pos=buf.indexOf('\0');const msg=JSON.parse(buf.slice(0,pos));buf=buf.slice(pos+1);
 if(msg.id){let p=pending.get(msg.id);pending.delete(msg.id);if(msg.error)p.reject(Error(JSON.stringify(msg.error)));else p.resolve(msg.result);}
 }
});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const js=async expression=>{let r=await send('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.result.description);return r.result.value};
const shot=async name=>{await wait(80);let snap=await send('Page.captureScreenshot',{format:'png'});writeFileSync(name+'.png',Buffer.from(snap.data,'base64'));};
const size=(width,height)=>send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
try{
 const {targetId}=await send('Target.createTarget',{url:'about:blank'});
 sid=(await send('Target.attachToTarget',{targetId,flatten:true})).sessionId;
 await size(1280,720);
 await send('Network.enable');await send('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
 await send('Page.navigate',{url:pathToFileURL(resolve(process.argv[2] || 'DraftCheck.html')).href});
 await wait(500);
 assert.equal(await js('el("badge").textContent'),'Ready to check');
 await shot('start');
 await js('el("check").click()');assert.equal(await js('el("list").childElementCount'),3);await shot('issues');
 await js('document.querySelector(".finding").click()');
 assert.equal(await js('el("draft").value.slice(el("draft").selectionStart,el("draft").selectionEnd)'),"All pads present");
 await shot('select');
 await js('el("draft").setRangeText("Missing felt pad");el("draft").dispatchEvent(new Event("input"))');
 assert.equal(await js('el("badge").textContent'),'Draft changed');
 await js('el("check").click()');assert.equal(await js('el("list").childElementCount'),1);await shot('one');
 await js('el("draft").value="One bookend.\\nMissing felt pad.\\nReserved.";el("check").click()');
 assert.equal(await js('el("badge").className'),'pass');await shot('fixed');
 writeFileSync("quick-card.json",JSON.stringify(await js('card()')));
 await js('el("draft").value+=" Handmade.";el("check").click()');assert.equal(await js('el("badge").className'),'review');
 await shot('review');
 await js('el("clear").click();el("check").click()');assert.equal(await js('el("badge").textContent'),'Check your inputs');
 await js('el("example").click();el("check").click()');
 for(const width of [390,760,1024,1280]){
   await size(width,844);assert.equal(await js('document.documentElement.scrollWidth<=document.documentElement.clientWidth'),true);
   if(width===390)await shot("mobile");
 }
 console.log("PASS offline quick check: sample, exact selection, edit, correction, review, clear, reload, four widths");
}finally{b.kill();}
