"""Mine a HAR export into the facts an automation needs.

Usage:
  python har_mine.py <file.har> [--summary] [--out DIR] [--grep PATTERN]

Prints: body-presence verdict (a capture with ~1 body was taken without response-body
logging and is useless), encoding, cookies/headers sent, hrefs, forms, onclick handlers,
element ids + classes, inline `var NAME = value` pairs. With --out, saves each text/html
response as <name>.html in DIR (gitignore that DIR before committing).
Stdlib only.
"""
import json, re, sys, os, html
from urllib.parse import urlparse


def main():
    args = [a for a in sys.argv[1:]]
    if not args:
        print(__doc__); return 1
    path = args[0]
    summary = '--summary' in args
    out = None
    if '--out' in args:
        out = args[args.index('--out') + 1]
        os.makedirs(out, exist_ok=True)

    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        har = json.load(f)
    entries = har['log']['entries']

    print("entries:", len(entries))
    bodies = []
    for i, e in enumerate(entries):
        c = e['response']['content']
        t = c.get('text') or ''
        if t:
            bodies.append(i)
    print("entries WITH response body:", len(bodies))
    if len(bodies) <= 2:
        print("VERDICT: capture lacks response bodies -> ask for 'Log request and response "
              "bodies' (Firefox) and re-capture; selector work is impossible.")
    if summary:
        return 0

    print("\n=== non-asset documents ===")
    for i in bodies:
        e = entries[i]
        url = e['request']['url']
        mime = e['response']['content'].get('mimeType', '')
        print(f"  [{i}] {e['request']['method']} {e['response']['status']} {url} ({mime}) "
              f"body={len(e['response']['content'].get('text') or '')}")

    for i in bodies:
        e = entries[i]
        mime = e['response']['content'].get('mimeType', '')
        if 'html' not in mime:
            continue
        text = e['response']['content']['text']
        url = e['request']['url']
        name = os.path.basename(urlparse(url).path) or 'index'
        cs = re.search(r'charset[="\s]+([\w-]+)', text[:3000], re.I)
        print(f"\n########## {name}  ({url})  charset={cs.group(1) if cs else 'unknown'} ##########")
        if out:
            p = os.path.join(out, f"har-{name}.html")
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text)
            print("saved:", p)

        print("-- cookies sent --")
        for c in e['request'].get('cookies', []):
            print(f"  {c['name']} = {c['value'][:16]}...")

        print("-- forms --")
        for m in re.finditer(r'<form[^>]*action=(["\'])(.*?)\1(.*?)</form>', text, re.S | re.I):
            fields = re.findall(r'<(?:input|select|textarea|button)[^>]*name=(["\'])(.*?)\1',
                                m.group(3), re.I)
            print(f"  action={m.group(2)} fields={[f[1] for f in fields]}")

        print("-- hrefs (.php/.cgi/.json/.do) --")
        hrefs = sorted(set(m.group(2) for m in re.finditer(r'href=(["\'])([^"\']+\.(?:php|cgi|json|do|aspx)[^"\']*)\1', text, re.I)))
        for h in hrefs[:80]:
            print("  ", h)

        print("-- onclick handlers --")
        for o in list(dict.fromkeys(m.group(2) for m in re.finditer(r'onclick=(["\'])(.*?)\1', text, re.S)))[:60]:
            print("  ", re.sub(r'\s+', ' ', o)[:160])

        print("-- element ids --")
        ids = [m.group(2) for m in re.finditer(r'id=(["\'])([^"\']*)\1', text)]
        print("  ", ', '.join(list(dict.fromkeys(ids)))[:200])

        print("-- classes --")
        cls = set()
        for c in re.finditer(r'class=(["\'])([^"\']+)\1', text):
            cls.update(c.group(2).split())
        print("  ", ', '.join(sorted(cls))[:3000])

        print("-- inline JS vars (state/tokens/config) --")
        for m in re.finditer(r'\bvar\s+([A-Za-z_$][\w$]*)\s*=\s*([^{<;]{0,120});', text):
            print(f"  {m.group(1)} = {m.group(2).strip()}")

        if '--grep' in args:
            pat = args[args.index('--grep') + 1]
            print(f"-- grep {pat!r} --")
            for m in re.finditer(pat, text, re.I):
                print("  ...", re.sub(r'\s+', ' ', text[max(0, m.start()-120):m.start()+200]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
