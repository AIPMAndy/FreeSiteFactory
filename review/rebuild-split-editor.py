#!/usr/bin/env python3
"""Reproduce the pinned split-editor review patch, not an approved release."""
import argparse
import hashlib
from pathlib import Path

BASE = '7089c2e64151b322db3afbfd5863a0ee7a84ae5e'
CANDIDATE = 'a56213a549a32e3e145923d0fd7cd1d9935496c1'


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def rebuild(raw):
    if blob(raw) != BASE:
        raise ValueError('Unreviewed input blob; stop and reconcile the upstream source')
    source = raw.decode('utf-8')
    changes = [
        ('  const generation=++revision;\n  reset();',
         "  const generation=++revision;\n  input.value='';\n  reset();"),
        ("input.addEventListener('keydown',e=>{\n  if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();run();}",
         "function requestValidate(){\n  if($('open').getAttribute('aria-busy')==='true')return;\n  run();\n}\ninput.addEventListener('keydown',e=>{\n  if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();requestValidate();}"),
        ("$('validate').onclick=run;", "$('validate').onclick=requestValidate;"),
        ("$('copy').onclick=async()=>{\n  try{await navigator.clipboard.writeText(output.value);tell('已复制 JSON。','JSON copied.','good');}\n  catch{output.focus();output.select();tell('请手动复制选中的 JSON。','Copy the selected JSON manually.');}\n};",
         "let copyAttempt=0;\n$('copy').onclick=async()=>{\n  if($('copy').disabled)return;\n  const attempt=++copyAttempt, generation=revision;\n  const current=()=>attempt===copyAttempt&&generation===revision;\n  try{await navigator.clipboard.writeText(output.value);if(current())tell('已复制 JSON。','JSON copied.','good');}\n  catch{if(current()){output.focus();output.select();tell('请手动复制选中的 JSON。','Copy the selected JSON manually.');}}\n};"),
    ]
    for before, after in changes:
        if source.count(before) != 1:
            raise ValueError('Ambiguous patch anchor; do not apply')
        source = source.replace(before, after, 1)
    result = source.encode('utf-8')
    if blob(result) != CANDIDATE:
        raise ValueError('Unexpected candidate blob; do not use')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Exact pinned upstream editor.js')
    parser.add_argument('output', type=Path, help='New review-only file; must not exist')
    args = parser.parse_args()
    try:
        result = rebuild(args.source.read_bytes())
        with args.output.open('xb') as out:
            out.write(result)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f'REVIEW_ONLY {CANDIDATE}: {args.output}; not LIVE or deployment authorization')


if __name__ == '__main__':
    main()
