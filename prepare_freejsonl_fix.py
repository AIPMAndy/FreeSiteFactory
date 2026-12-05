#!/usr/bin/env python3
"""Create an offline, review-only FreeJSONL upload race fix from the pinned source."""
import hashlib
import sys
from pathlib import Path

PIN = '59ec1add782061cce7631fe94f15aa3bd2f5a2e5'


def git_blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def prepare(data):
    if git_blob(data) != PIN:
        raise ValueError('Source differs from the reviewed pilot')
    s = data.decode('utf-8')
    edits = [
        ('limit=5*1024*1024;function reset()', 'limit=5*1024*1024;let uploadGeneration=0;function reset()'),
        ("input.addEventListener('input',()=>{reset()", "input.addEventListener('input',()=>{uploadGeneration++;reset()"),
        ("$('sample').onclick=()=>{input.value=", "$('sample').onclick=()=>{uploadGeneration++;input.value="),
        ("$('clear').onclick=()=>{input.value=", "$('clear').onclick=()=>{uploadGeneration++;input.value="),
        ("$('file').onchange=async e=>{const f=", "$('file').onchange=async e=>{const generation=++uploadGeneration;const f="),
        ("const f=e.target.files[0];if(!f)return;if(f.size>limit)", "const f=e.target.files[0];if(!f)return;input.value='';reset();status.textContent='Reading file...';if(f.size>limit)"),
        ("try{input.value=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(await f.arrayBuffer());run()}catch{fail('Invalid UTF-8 file.')}",
         "try{const bytes=await f.arrayBuffer();if(generation!==uploadGeneration)return;input.value=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);run()}catch{if(generation===uploadGeneration)fail('Invalid UTF-8 file.')}"),
    ]
    for old, new in edits:
        if s.count(old) != 1:
            raise ValueError('Unexpected source markup; stop for review')
        s = s.replace(old, new)
    return s.encode('utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 prepare_freejsonl_fix.py <pinned-index.html> <new-candidate.html>')
    result = prepare(Path(sys.argv[1]).read_bytes())
    with Path(sys.argv[2]).open('xb') as f:
        f.write(result)
    print('REVIEW ONLY, NOT DEPLOYED; candidate Git blob: ' + git_blob(result))
