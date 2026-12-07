import {readFile, mkdir, writeFile} from "node:fs/promises";
import {resolve, dirname, join} from "node:path";
const css=await readFile(new URL("./design-system/apple.css",import.meta.url),"utf8");
const brandJS=await readFile(new URL("./design-system/brand.js",import.meta.url),"utf8");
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
 const jsonLd=JSON.stringify({"@context":"https://schema.org","@type":"WebPage",name:m.title,description:m.description,url:m.canonical,author:{"@type":"Person",name:"AI 酋长 Andy",url:"https://metaver.vip/"}}).replace(/</g,"\\u003c");
 const html='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark"><title>'+e(m.title)+'</title><meta name="description" content="'+e(m.description)+'"><link rel="canonical" href="'+e(m.canonical)+'"><meta name="robots" content="index,follow"><meta property="og:type" content="website"><meta property="og:title" content="'+e(m.title)+'"><meta property="og:description" content="'+e(m.description)+'"><meta property="og:url" content="'+e(m.canonical)+'"><meta name="author" content="AI 酋长 Andy"><script type="application/ld+json">'+jsonLd+'</script><link rel="stylesheet" href="style.css"><script src="app.js" defer></script><script src="brand.js" defer></script></head><body class="asf-page"><a class="asf-skip" href="#asf-workspace">Skip to tool</a><nav class="asf-nav" aria-label="Site navigation"><div class="asf-nav-inner"><a class="asf-brand" href="'+e(m.canonical)+'">Free tools · Andy</a><a href="https://github.com/AIPMAndy/FreeSiteFactory">Source factory ↗</a></div></nav><main class="asf-main"><header class="asf-hero"><p class="eyebrow">FREE ONLINE TOOL</p><h1>'+e(m.title)+'</h1><p class="asf-intro">'+e(m.intro)+'</p><a class="asf-primary" data-asf-primary href="#asf-workspace">Use the tool <span aria-hidden="true">→</span></a></header><section class="asf-workspace" id="asf-workspace" tabindex="-1" aria-label="Tool">'+toolHTML+'</section><footer class="asf-footer"><p>Designed to work in your browser. Review the tool implementation before submitting sensitive data.</p><p>Built by AI 酋长 Andy · 星觉科技</p><div class="asf-contact"><span>WeChat: <strong>AIPMAndy</strong></span><button type="button" data-asf-copy>Copy WeChat ID</button></div><p data-asf-status role="status" aria-live="polite"></p><nav class="asf-links" aria-label="Author and project links"><a href="https://metaver.vip/">Personal site ↗</a><a href="https://www.a6no1.cn/">Company site ↗</a><a href="https://metaver.vip/services">Services ↗</a><a href="https://github.com/AIPMAndy/FreeSiteFactory">Open-source site factory ↗</a></nav></footer></main></body></html>\n';

 const sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+e(m.canonical)+'</loc></url></urlset>\n';
 const config=JSON.stringify({name:m.slug,compatibility_date:"2026-12-04",assets:{directory:"./public"}},null,2)+"\n";
 const files={"public/index.html":html,"public/style.css":css,"public/app.js":toolJS,"public/brand.js":brandJS,"public/sitemap.xml":sitemap,"wrangler.json":config};
 if(new URL(m.canonical).pathname==="/")files["public/robots.txt"]="User-agent: *\nAllow: /\nSitemap: "+m.canonical+"sitemap.xml\n";
 return files;
}
function selfTest(){
 const m={slug:"url-codec",title:"URL Encoder & Decoder",description:"Encode or decode URL components.",intro:"Paste a value to transform it locally.",canonical:"https://example.com/url-codec/",cash_budget_usd:0};
 const a=render(m,"<label>Input</label>","console.log('test')");
 if(!a["public/index.html"].includes("URL Encoder &amp; Decoder")||!a["public/sitemap.xml"].includes(m.canonical)||JSON.parse(a["wrangler.json"]).assets.directory!=="./public")throw Error("Render regression");
 if((a["public/index.html"].match(/data-asf-primary/g)||[]).length!==1||!a["public/index.html"].includes('AIPMAndy')||!a["public/brand.js"].includes("navigator.clipboard")||!a["public/style.css"].includes("prefers-reduced-motion"))throw Error("Design system regression");
 const root=render({...m,canonical:"https://fixture.account.workers.dev/"},"<p>Tool</p>","x");
 if(!root["public/robots.txt"].includes("https://fixture.account.workers.dev/sitemap.xml")||a["public/robots.txt"])throw Error("Root robots boundary regression");
 const injection=render({...m,title:"</script><x>"},"<p>Tool</p>","x");
 if(injection["public/index.html"].includes("</script><x>"))throw Error("Structured data escaping regression");
 for(const bad of [{...m,slug:"../escape"},{...m,cash_budget_usd:1},{...m,canonical:"http://example.com/"},{...m,canonical:"https://user:pass@example.com/"},{...m,canonical:"https://example.com/../"}]){
 let rejected=false;try{render(bad,"<p>Tool</p>","x")}catch{rejected=true}if(!rejected)throw Error("Invalid input accepted");
 }
 let rejected=false;try{render(m,"<script>alert(1)</script>","x")}catch{rejected=true}if(!rejected)throw Error("Inline script accepted");
 return "PASS: metadata/JSON-LD escaping, design system, single CTA, brand, root robots, sitemap, static deploy config and 6 rejection cases";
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
