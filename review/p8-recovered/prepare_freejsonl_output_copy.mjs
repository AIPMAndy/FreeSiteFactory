import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";

// Review-only successor to the recovered P8 WeChat fix. Never rewrite the input,
// original generator, or deployed artifact. Only the exact known P8 HTML is accepted.
const INPUT = "d39ee489b2fb26e31b055f49ad6500f0a66be885";
const OUTPUT = "f3bcdc01c0c38e634dd71872319cc2769b3b6679";
const changes = [
  ["let uploadGeneration=0;function reset(){",
   "let uploadGeneration=0,copyAttempt=0;function reset(){copyAttempt++;"],
  ["$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(output.value);status.textContent='JSON copied.'}catch{output.select();status.textContent='Select and copy the output manually.'}};",
   "$('copy').onclick=async()=>{const attempt=++copyAttempt;try{await navigator.clipboard.writeText(output.value);if(attempt===copyAttempt)status.textContent='JSON copied.'}catch{if(attempt!==copyAttempt)return;output.select();status.textContent='Select and copy the output manually.'}};"]
];
function gitBlob(bytes) {
  return createHash("sha1").update("blob " + bytes.length + "\0").update(bytes).digest("hex");
}
function patch(html) {
  for (const [before, after] of changes) {
    if (html.split(before).length !== 2) throw Error("Expected unique reviewed markup");
    html = html.replace(before, () => after);
  }
  return html;
}

// Only evaluate the core script of the exact hash-checked input or output.
// This controlled DOM/clipboard simulation is not a security sandbox or browser test.
function setup(html) {
  const core = html.match(/<script>\n('use strict';const \$=id=>[\s\S]*?)\n<\/script>/)?.[1];
  if (!core) throw Error("Missing reviewed core");
  const el = {};
  for (const id of ["input","output","status","errors","download","copy","validate","sample","clear","file"]) {
    el[id] = {value:"",textContent:"",disabled:false,selected:0,
      select(){this.selected++},addEventListener(name,fn){this[name]=fn}};
  }
  const q = [];
  const document = {getElementById:id=>el[id]};
  const navigator = {clipboard:{writeText(value){
    return new Promise((res,rej)=>q.push({value,res,rej}));
  }}};
  new Function("document","navigator","TextEncoder",core)(document,navigator,TextEncoder);
  el.sample.onclick();
  return {el,q};
}
async function run(html) {
  const result = [];
  const check = async(name,fn) => {
    const {el,q} = setup(html);
    result.push({name,pass:!!(await fn(el,q))});
  };
  await check("current success",async(e,q)=>{
    const p=e.copy.onclick();q[0].res();await p;
    return e.status.textContent==="JSON copied.";
  });
  await check("current denial",async(e,q)=>{
    const p=e.copy.onclick();q[0].rej(Error("denied"));await p;
    return e.output.selected===1&&e.status.textContent==="Select and copy the output manually.";
  });
  await check("clear invalidates pending success",async(e,q)=>{
    const p=e.copy.onclick();e.clear.onclick();q[0].res();await p;
    return e.status.textContent==="Paste or open a file to start."&&e.output.value==="";
  });
  await check("input edit invalidates pending denial",async(e,q)=>{
    const p=e.copy.onclick();e.input.value='{}';e.input.input();q[0].rej(Error("denied"));await p;
    return e.status.textContent==="Input changed. Validate to refresh."&&e.output.selected===0;
  });
  await check("new validation invalidates pending denial",async(e,q)=>{
    const p=e.copy.onclick();e.input.value='{}';e.validate.onclick();const status=e.status.textContent;
    q[0].rej(Error("denied"));await p;
    return e.status.textContent===status&&e.output.selected===0;
  });
  await check("older denial cannot overwrite newer success",async(e,q)=>{
    const p=e.copy.onclick(),r=e.copy.onclick();q[1].res();await r;q[0].rej(Error("denied"));await p;
    return e.status.textContent==="JSON copied."&&e.output.selected===0;
  });
  await check("older success cannot overwrite newer denial",async(e,q)=>{
    const p=e.copy.onclick(),r=e.copy.onclick();q[1].rej(Error("denied"));await r;q[0].res();await p;
    return e.status.textContent==="Select and copy the output manually."&&e.output.selected===1;
  });
  await check("file selection invalidates pending success",async(e,q)=>{
    const p=e.copy.onclick();
    e.file.onchange({target:{files:[{size:1,arrayBuffer:()=>new Promise(()=>{})}]}});
    q[0].res();await p;
    return e.status.textContent==="Reading file..."&&e.copy.disabled;
  });
  return result;
}
async function main(){
  const [input,output,extra]=process.argv.slice(2);
  if(!input||!output||extra!==undefined)throw Error("Usage: node prepare_freejsonl_output_copy.mjs <p8-race-fixed.html> <new-output.html>");
  const bytes=await readFile(input);
  if(gitBlob(bytes)!==INPUT)throw Error("P8 input Git blob mismatch");
  const html=bytes.toString("utf8"), fixed=patch(html), next=Buffer.from(fixed,"utf8");
  if(gitBlob(next)!==OUTPUT)throw Error("Unexpected output Git blob");
  const baseline=await run(html), after=await run(fixed);
  console.log(JSON.stringify({baseline,after},null,2));
  if(baseline.map(x=>x.pass).join(",")!=="true,true,false,false,false,false,false,false"||
     after.length!==8||!after.every(x=>x.pass))throw Error("Output-copy regression mismatch");
  await writeFile(output,next,{flag:"wx"});
  console.log("REVIEW ONLY, NOT DEPLOYED. Git blob: "+OUTPUT);
}
main().catch(error=>{console.error(error.message);process.exitCode=1;});
