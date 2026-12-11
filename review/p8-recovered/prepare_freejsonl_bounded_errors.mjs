// Review-only P8 successor; bounded diagnostic retention, no UI/hosting changes.
// Run against the exact output of prepare_freejsonl_output_copy.mjs.
import {createHash} from "node:crypto";
import {readFile,writeFile} from "node:fs/promises";
const INPUT="f3bcdc01c0c38e634dd71872319cc2769b3b6679", OUTPUT="797fdb9369d74ee6ccc84b5eb33af8daa8964bdb";
const before="const lines=raw.split('\\n');if(lines[lines.length-1]==='')lines.pop();const good=[],bad=[];for(let i=0;i<lines.length;i++){const line=lines[i];try{if(!line.trim())throw Error('Blank line is not a JSON value');JSON.parse(line);good.push(line.trim())}catch(e){bad.push('Line '+(i+1)+': '+(i===0&&line.charCodeAt(0)===0xFEFF?'UTF-8 BOM is not allowed':e.message))}}status.textContent=good.length+' valid / '+bad.length+' invalid / '+lines.length+' total';if(bad.length){errors.textContent=bad.slice(0,100).join('\\n')+(bad.length>100?'\\n… showing first 100 errors':'');return}";
const after="const good=[],bad=[];let total=0,valid=0,invalid=0;function reject(message){invalid++;if(invalid===1)good.length=0;if(bad.length<100)bad.push('Line '+total+': '+message)}for(let start=0;start<raw.length;){const end=raw.indexOf('\\n',start),line=raw.slice(start,end===-1?raw.length:end);start=end===-1?raw.length:end+1;total++;const trimmed=line.trim();if(!trimmed){reject('Blank line is not a JSON value');continue}try{JSON.parse(line);valid++;if(!invalid)good.push(trimmed)}catch(e){reject(total===1&&line.charCodeAt(0)===0xFEFF?'UTF-8 BOM is not allowed':e.message)}}status.textContent=valid+' valid / '+invalid+' invalid / '+total+' total';if(invalid){errors.textContent=bad.join('\\n')+(invalid>100?'\\n… showing first 100 errors':'');return}";
function blob(bytes){return createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex")}
function run(html,encode){const core=html.match(/<script>\n('use strict';const \$=id=>[\s\S]*?)\n<\/script>/)[1];const el={};const get=id=>el[id]??={value:"",textContent:"",disabled:false,addEventListener(n,f){this[n]=f}};new Function("document","TextEncoder",core)({getElementById:get},encode);return raw=>{get("input").value=raw;get("validate").onclick();return [get("status").textContent,get("errors").textContent,get("output").value,get("download").disabled,get("copy").disabled]}}
const inputs=["","{}","\n","\n\n","{}\n","{}\n\n","{}\r\nnull\r\n","{\"id\":9007199254740993}\nnull\n42\n","\"中文\"\n","{}\n{","﻿{}","{}\n﻿{}","\n".repeat(100),"\n".repeat(101),"\n".repeat(100000),"{}\n"+"\n".repeat(1000)+"42\n","x".repeat(5*1024*1024+1)];
async function main(){
 const [input,output,extra]=process.argv.slice(2);
 if(!input||!output||extra!==undefined)throw Error("Usage: node prepare_freejsonl_bounded_errors.mjs <previous-reviewed.html> <new-output.html>");
 const bytes=await readFile(input);if(blob(bytes)!==INPUT)throw Error("Input blob mismatch");
 const original=bytes.toString("utf8");if(original.split(before).length!==2)throw Error("Expected unique markup");
 const fixed=original.replace(before,()=>after), result=Buffer.from(fixed,"utf8");if(blob(result)!==OUTPUT)throw Error("Unexpected output blob");
 const baseline=run(original,TextEncoder),candidate=run(fixed,TextEncoder);
 for(let i=0;i<inputs.length;i++)if(JSON.stringify(baseline(inputs[i]))!==JSON.stringify(candidate(inputs[i])))throw Error("Behavior mismatch case "+(i+1));
 console.log("PASS: "+inputs.length+" exact-output comparisons (mock DOM); REVIEW ONLY, NOT DEPLOYED.");
 await writeFile(output,result,{flag:"wx"});console.log("Git blob "+OUTPUT);
}
main().catch(e=>{console.error(e.message);process.exitCode=1});
