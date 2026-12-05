import {readFile, mkdir, writeFile} from "node:fs/promises";
import {resolve, dirname, join} from "node:path";
function escapeHTML(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]))}
function validate(m){
 if(!m||typeof m.slug!=="string"||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(m.slug)||m.slug.length>63)throw Error("Invalid slug");
 for(const k of ["title","description","intro","canonical"])if(typeof m[k]!=="string"||!m[k].trim())throw Error("Missing "+k);
 if(m.title.length>80||m.description.length>180)throw Error("Metadata too long");
 if(!/^https:\/\/(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\/(?:[a-zA-Z0-9._~-]+\/)*$/.test(m.canonical)||m.canonical.split("/").some(x=>x==="."||x===".."))throw Error("Canonical must be a public HTTPS directory URL without credentials, query or fragment");
 if(m.cash_budget_usd!==0)throw Error("Factory requires cash_budget_usd=0");
 return m;
}
function render(m,toolHTML,toolJS){
 validate(m);
 if(typeof toolHTML!=="string"||!toolHTML.trim()||typeof toolJS!=="string"||!toolJS.trim())throw Error("A real tool implementation is required");
 if(/<script\b|<iframe\b|\son\w+\s*=/i.test(toolHTML))throw Error("Tool markup must not contain scripts, iframes or inline event handlers");
 const e=escapeHTML;
 const html='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+e(m.title)+'</title><meta name="description" content="'+e(m.description)+'"><link rel="canonical" href="'+e(m.canonical)+'"><meta name="robots" content="index,follow"><link rel="stylesheet" href="style.css"><script src="app.js" defer></script></head><body><main><header><p class="eyebrow">FREE ONLINE TOOL</p><h1>'+e(m.title)+'</h1><p>'+e(m.intro)+'</p></header><section aria-label="Tool">'+toolHTML+'</section><footer><p>Designed to work in your browser. Review the tool implementation before submitting sensitive data.</p><a href="https://github.com/AIPMAndy/AIPMAndy/tree/main/docs/site-factory">Open-source site factory</a></footer></main></body></html>\n';
 const css="*{box-sizing:border-box}body{margin:0;background:#f5f5f7;color:#1d1d1f;font:16px/1.55 system-ui,sans-serif}main{max-width:760px;margin:auto;padding:clamp(16px,5vw,48px)}header,section,footer{margin-bottom:28px}section{background:white;border:1px solid #ddd;border-radius:18px;padding:clamp(16px,4vw,28px)}h1{font-size:clamp(28px,6vw,44px);line-height:1.15;letter-spacing:-.03em}p{overflow-wrap:anywhere}.eyebrow{font-size:12px;letter-spacing:.1em;font-weight:700;color:#555}label{display:block;margin:12px 0 6px;font-weight:600}textarea{width:100%;min-height:130px;font:14px/1.5 monospace;border:1px solid #aaa;border-radius:10px;padding:12px}button{font:inherit;background:#ae2028;color:white;border:0;border-radius:9px;padding:10px 15px;margin:8px 6px 0 0;cursor:pointer}button:focus-visible,a:focus-visible,textarea:focus-visible{outline:3px solid #005fcc;outline-offset:2px}footer{font-size:14px;color:#555}a{color:#9d1420}";
 const sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+e(m.canonical)+'</loc></url></urlset>\n';
 const config=JSON.stringify({name:m.slug,compatibility_date:"2026-12-04",assets:{directory:"./public"}},null,2)+"\n";
 return {"public/index.html":html,"public/style.css":css,"public/app.js":toolJS,"public/sitemap.xml":sitemap,"wrangler.json":config};
}
function selfTest(){
 const m={slug:"url-codec",title:"URL Encoder & Decoder",description:"Encode or decode URL components.",intro:"Paste a value to transform it locally.",canonical:"https://example.com/url-codec/",cash_budget_usd:0};
 const a=render(m,"<label>Input</label>","console.log('test')");
 if(!a["public/index.html"].includes("URL Encoder &amp; Decoder")||!a["public/sitemap.xml"].includes(m.canonical)||JSON.parse(a["wrangler.json"]).assets.directory!=="./public")throw Error("Render regression");
 for(const bad of [{...m,slug:"../escape"},{...m,cash_budget_usd:1},{...m,canonical:"http://example.com/"},{...m,canonical:"https://user:pass@example.com/"},{...m,canonical:"https://example.com/../"}]){
 let rejected=false;try{render(bad,"<p>Tool</p>","x")}catch{rejected=true}if(!rejected)throw Error("Invalid input accepted");
 }
 let rejected=false;try{render(m,"<script>alert(1)</script>","x")}catch{rejected=true}if(!rejected)throw Error("Inline script accepted");
 return "PASS: metadata escaping, sitemap, static deploy config and 6 rejection cases";
}
const [command, manifestFile, outputRoot] = process.argv.slice(2);
async function main(){
 if(command==="test"){console.log(selfTest());return;}
 if(command!=="build"||!manifestFile||!outputRoot)throw Error("Usage: node factory.mjs test | build <manifest.json> <output-dir>");
 const manifestPath=resolve(manifestFile), source=dirname(manifestPath);
 const m=validate(JSON.parse(await readFile(manifestPath,"utf8")));
 const files=render(m,await readFile(join(source,"tool.html"),"utf8"),await readFile(join(source,"tool.js"),"utf8"));
 const root=resolve(outputRoot);await mkdir(root,{recursive:true});
 const target=join(root,m.slug);await mkdir(target);
 for(const [name,content] of Object.entries(files)){const dest=join(target,name);await mkdir(dirname(dest),{recursive:true});await writeFile(dest,content,{flag:"wx"});}
 console.log("BUILT (not deployed): "+target);
}
main().catch(err=>{console.error(err.message);process.exitCode=1;});
