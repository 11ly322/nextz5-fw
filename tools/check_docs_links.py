#!/usr/bin/env python3
"""Check relative links in this repository's Markdown (and optionally HTML).

Exit status: 0 when every relative link resolves to an existing path, 1 otherwise.
External URLs, anchors, mailto: and absolute site paths are not checked.
"""
import argparse
import pathlib
import re
import sys

LINK_MD = re.compile(r'\[[^\]]*\]\(([^)\s]+)\)')
LINK_HTML = re.compile(r'(?:href|src)="([^"]+)"')
SKIP_DIRS = {'.git', '__pycache__'}


def iter_files(root, include_html):
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p.suffix not in ('.md', '.html'):
            continue
        if not include_html and p.suffix == '.html':
            continue
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        yield p


def check(root, include_html):
    root = root.resolve()
    bad = []
    total = 0
    for path in iter_files(root, include_html):
        text = path.read_text(encoding='utf-8', errors='replace')
        regex = LINK_HTML if path.suffix == '.html' else LINK_MD
        for lineno, line in enumerate(text.splitlines(), 1):
            for target in regex.findall(line):
                target = target.strip()
                if not target or target.startswith(('#', 'mailto:')):
                    continue
                if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
                    continue
                if target.startswith('/'):
                    continue
                rel = target.split('#', 1)[0].split('?', 1)[0]
                if not rel:
                    continue
                total += 1
                if not (path.parent / rel).exists():
                    bad.append((path.relative_to(root).as_posix(), lineno, target))
    return total, bad


def main(argv=None):
    ap = argparse.ArgumentParser(description='check relative links in Markdown/HTML')
    ap.add_argument('--root', type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent,
                    help='repository root (default: parent of tools/)')
    ap.add_argument('--include-html', action='store_true', help='also check .html href/src')
    ap.add_argument('--quiet', action='store_true', help='only print failures')
    args = ap.parse_args(argv)

    total, bad = check(args.root, args.include_html)
    if not args.quiet:
        print('checked %d relative links in %s' % (total, args.root))
    for f, line, target in bad:
        print('%s:%d: %s' % (f, line, target))
    if bad:
        print('%d broken link(s)' % len(bad))
        return 1
    if not args.quiet:
        print('OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
