"""Review-only visual adaptation of the exact bounded-diagnostics P8 artifact."""
import hashlib
import sys
from pathlib import Path

INPUT = '797fdb9369d74ee6ccc84b5eb33af8daa8964bdb'
OUTPUT = '94af87746e4dbb9df9d7e2f9560d027730808e9f'
# Tokens follow the original shared design-system/apple.css v1.
CSS = '''
:root{color-scheme:light dark;--asf-bg:#f5f5f7;--asf-paper:#fff;--asf-ink:#1d1d1f;--asf-muted:#52525b;--asf-line:#d2d2d7;--asf-control:#77777e;--asf-action:#0066cc;--asf-link:#005fbd;--asf-focus:#0066cc;--asf-error:#a41932}
@media(prefers-color-scheme:dark){:root{--asf-bg:#171719;--asf-paper:#232326;--asf-ink:#f5f5f7;--asf-muted:#b5b5bd;--asf-line:#424247;--asf-control:#a1a1a9;--asf-link:#8ac5ff;--asf-focus:#8ac5ff;--asf-error:#ff9eb0}}
*{box-sizing:border-box}body{margin:0;background:var(--asf-bg);color:var(--asf-ink);font:16px/1.55 system-ui,sans-serif;letter-spacing:-.008em}main{max-width:1120px;margin:auto;padding:clamp(20px,4vw,48px) clamp(16px,4vw,40px)}header{margin:0 auto 32px;max-width:760px;text-align:center}h1{font-size:clamp(32px,5.6vw,60px);line-height:1.06;letter-spacing:-.045em;margin:12px 0 16px;overflow-wrap:anywhere}h2{font-size:21px;line-height:1.2;margin:0 0 12px}p{margin:8px 0;overflow-wrap:anywhere}.brand{font-size:12px;font-weight:650;letter-spacing:.08em;text-transform:uppercase;color:var(--asf-muted)}.panel{background:var(--asf-paper);border:1px solid var(--asf-line);border-radius:24px;padding:clamp(16px,3vw,32px);margin-bottom:24px}.panel:not([aria-label="Tool"]){background:transparent;border:0;padding:16px 0;margin-bottom:12px;max-width:75ch}.panel:not([aria-label="Tool"]) h2:not(:first-child){margin-top:24px}.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}.cols>div{min-width:0}.actions{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}button,input,textarea{font:inherit;max-width:100%}button{min-height:44px;font-weight:600;cursor:pointer;padding:9px 14px;border:1px solid var(--asf-control);border-radius:12px;background:var(--asf-paper);color:var(--asf-ink)}button.primary{background:var(--asf-action);color:white;border-color:var(--asf-action)}button:disabled{opacity:.55;cursor:not-allowed}:is(a,button,textarea,input):focus-visible{outline:3px solid var(--asf-focus);outline-offset:3px}textarea{display:block;width:100%;min-height:250px;resize:vertical;border:1px solid var(--asf-control);border-radius:12px;padding:12px;font:14px/1.5 ui-monospace,monospace;background:var(--asf-paper);color:var(--asf-ink)}textarea::placeholder{color:var(--asf-muted)}input[type=file]{display:block;min-height:44px;margin-top:6px}input::file-selector-button{min-height:44px;font:inherit;color:var(--asf-ink);background:var(--asf-paper);border:1px solid var(--asf-control);border-radius:8px;padding:6px 10px;cursor:pointer}#errors{white-space:pre-wrap;overflow-wrap:anywhere;color:var(--asf-error);font:13px/1.5 ui-monospace,monospace}#errors:empty{margin:0}#status{font-weight:600}.small{font-size:14px;color:var(--asf-muted)}a{color:var(--asf-link);text-underline-offset:.2em;overflow-wrap:anywhere}footer{font-size:14px;border-top:1px solid var(--asf-line);padding:24px 0 12px;margin:32px 0 0;color:var(--asf-muted)}.factory-brand,.factory-wechat{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px}.factory-brand{margin-bottom:8px}.factory-brand a{min-height:44px;display:inline-flex;align-items:center}.factory-wechat input{width:8rem;min-height:44px;padding:8px;border:1px solid var(--asf-control);border-radius:12px;background:var(--asf-paper);color:var(--asf-ink)}#factory-wechat-status:empty{margin:0}.factory-wechat-note{margin-bottom:8px}@media(max-width:680px){.cols{grid-template-columns:minmax(0,1fr);gap:20px}.panel{border-radius:18px}textarea{min-height:180px}header{text-align:left;margin-bottom:24px}}@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
'''

def blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()


def unique(s, old, new):
    if s.count(old) != 1:
        raise ValueError('Expected unique reviewed markup')
    return s.replace(old, new, 1)


def build(raw):
    if blob(raw) != INPUT:
        raise ValueError('P8 input blob mismatch')
    html = raw.decode('utf-8')
    start, end = html.index('<style>'), html.index('</style>')
    html = html[:start]+'<style>'+CSS+html[end:]
    html = unique(html, '<title>', '<meta name="color-scheme" content="light dark"><title>')
    # Retain the original brand links, copy field, note and script; move them below the tool.
    start = html.index('<nav class="factory-brand"')
    end = html.index('</header>', start)
    brand = html[start:end]
    brand = unique(brand, '</nav>', '  <a href="https://metaver.vip/services" target="_blank" rel="noopener">Author services</a>\n</nav>')
    html = html[:start]+html[end:]
    html = unique(html, '<footer>', '<footer>'+brand)
    # The original FreeAPI reference remains a secondary text link, not the primary task.
    html = unique(html, 'class="factory-primary-cta" ', '')
    raw = html.encode('utf-8')
    if blob(raw) != OUTPUT:
        raise ValueError('Unexpected visual artifact blob')
    return raw


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: prepare_freejsonl_visual.py <bounded-reviewed.html> <new-output.html>')
    result = build(Path(sys.argv[1]).read_bytes())
    with Path(sys.argv[2]).open('xb') as f:
        f.write(result)
    print('REVIEW ONLY, NOT DEPLOYED. Git blob:', blob(result))
