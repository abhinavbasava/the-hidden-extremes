import fs from "node:fs";
import crypto from "node:crypto";
import {TextDecoder} from "node:util";
import {parseCSV,urlKey,reviewGate} from "./review_gate.mjs";

// Local private workspace only. Hashes detect changes relative to preserved locks;
// they do not authenticate people, timestamps, evidence, or regenerated locks.
const MAX_BYTES=16*1024*1024;
const sha=b=>crypto.createHash("sha256").update(b).digest("hex");
const decoder=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
const [mode,...p]=process.argv.slice(2);
const now=new Date(),today=now.toISOString().slice(0,10);
function bytes(file){
  const before=fs.lstatSync(file);
  if(!before.isFile()||before.isSymbolicLink())throw Error("input must be a regular non-symlink file");
  const fd=fs.openSync(file,fs.constants.O_RDONLY|(fs.constants.O_NOFOLLOW||0)|(fs.constants.O_NONBLOCK||0));
  try{
    const st=fs.fstatSync(fd);
    if(!st.isFile()||st.dev!==before.dev||st.ino!==before.ino)throw Error("input changed while opening");
    if(st.size>MAX_BYTES)throw Error("input exceeds size limit");
    // Read at most MAX_BYTES+1 even if the file grows after fstat.
    const b=Buffer.alloc(Math.min(st.size+1,MAX_BYTES+1));
    let n=0;while(n<b.length){const k=fs.readSync(fd,b,n,b.length-n,null);if(!k)break;n+=k;}
    const after=fs.fstatSync(fd);
    if(n!==st.size||after.size!==st.size||after.mtimeMs!==st.mtimeMs||after.ctimeMs!==st.ctimeMs)throw Error("input changed while reading");
    return b.subarray(0,n);
  }finally{fs.closeSync(fd);}
}
function decode(b){const t=decoder.decode(b);if(t.includes("\0"))throw Error("NUL character in input");return t;}
function read(f){const b=bytes(f);return {hash:sha(b),tab:parseCSV(decode(b))};}
function canonical(z){return JSON.stringify({version:z.version,role:z.role,roster_sha256:z.roster_sha256,review_sha256:z.review_sha256,locked_utc:z.locked_utc},null,2)+"\n";}
function verify(file,role,r,a){
  const raw=decode(bytes(file)),z=JSON.parse(raw);
  if(!z||Array.isArray(z)||typeof z!=="object"||Object.keys(z).length!==5||raw!==canonical(z))throw Error("noncanonical lock encoding or schema: "+role);
  const ts=typeof z.locked_utc==="string"?new Date(z.locked_utc):new Date(NaN);
  if(!Number.isFinite(ts.getTime())||ts.toISOString()!==z.locked_utc||ts>now)throw Error("invalid lock timestamp: "+role);
  if(z.version!==2||z.role!==role||z.roster_sha256!==r.hash||z.review_sha256!==a.hash)throw Error("lock mismatch "+role);
  if(a.tab.rows.some(row=>String(row.review_date??"").trim()>z.locked_utc.slice(0,10)))throw Error("review date after lock: "+role);
}
function writeLock(out,z){
  const fd=fs.openSync(out,"wx",0o600);
  try{fs.writeFileSync(fd,canonical(z),"utf8");fs.fsyncSync(fd);}finally{fs.closeSync(fd);}
}
try{
  if(mode==="lock"&&p.length===4){
    const [rp,ap,role,out]=p;if(!["A","B"].includes(role))throw Error("role must be A or B");
    const r=read(rp),a=read(ap),v=reviewGate(r.tab,a.tab,null,null,null,today,urlKey);
    if(v.errors.length)throw Error(v.errors.join("\n"));
    writeLock(out,{version:2,role,roster_sha256:r.hash,review_sha256:a.hash,locked_utc:new Date().toISOString()});
    console.log("LOCKED: preserve privately; structural checks only");
  }else if((mode==="compare"&&p.length===5)||(mode==="final"&&p.length===7)){
    const [rp,ap,bp,la,lb,fp,mp]=p,r=read(rp),a=read(ap),b=read(bp);
    verify(la,"A",r,a);verify(lb,"B",r,b);
    const f=fp?read(fp):null,m=mp?read(mp):null,v=reviewGate(r.tab,a.tab,b.tab,f?.tab,m?.tab,today,urlKey);
    console.log(JSON.stringify(v,null,2));
    if(v.errors.length)process.exitCode=1;
    else if(mode==="final")console.log("FINAL STRUCTURAL PASS; merged SHA256 "+m.hash+"; not scientific approval");
    else console.log("COMPARE ONLY; flags require resolution");
  }else throw Error("usage: lock ROSTER REVIEW A|B LOCK.json | compare ROSTER A B LOCK_A LOCK_B | final ROSTER A B LOCK_A LOCK_B RESOLUTION MERGED");
}catch(e){console.error("REFUSED: "+e.message);process.exitCode=1;}
