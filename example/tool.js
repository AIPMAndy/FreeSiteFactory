"use strict";
const input=document.querySelector("#input"),output=document.querySelector("#output"),status=document.querySelector("#status");
function transform(fn){try{output.value=fn(input.value);status.textContent="Done.";}catch{output.value="";status.textContent="Invalid input or malformed percent encoding.";}}
document.querySelector("#encode").addEventListener("click",()=>transform(encodeURIComponent));
document.querySelector("#decode").addEventListener("click",()=>transform(decodeURIComponent));
