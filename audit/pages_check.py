"""Static integrity checks for GitHub Pages (docs/), JS syntax, and README links."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'


def check_docs_assets():
    errors = []
    if not (DOCS / '.nojekyll').is_file():
        errors.append('Missing docs/.nojekyll')

    attr_re = re.compile(r'\b(?:src|href)="([^"]+)"')
    ps_re = re.compile(r'\bdata-ps-path="([^"]+)"')
    for html_path in sorted(DOCS.glob('*.html')):
        text = html_path.read_text(encoding='utf-8')
        for ref in attr_re.findall(text):
            if ref.startswith(('http://', 'https://', 'mailto:', '#', 'data:')):
                continue
            if ref.startswith('/'):
                errors.append(f'{html_path.relative_to(ROOT)}: root-relative asset URL {ref!r}')
                continue
            clean = ref.split('#', 1)[0].split('?', 1)[0]
            if not clean:
                continue
            target = (html_path.parent / clean).resolve()
            if not target.is_file():
                errors.append(f'{html_path.relative_to(ROOT)}: missing asset {ref!r}')
        for ps_path in ps_re.findall(text):
            clean = ps_path.split('#', 1)[0]
            target = (ROOT / clean).resolve()
            if not target.is_file():
                errors.append(f'{html_path.relative_to(ROOT)}: missing data-ps-path {ps_path!r}')

    css_url_re = re.compile(r'url\(([^)]+)\)')
    for css_path in sorted(DOCS.glob('*.css')):
        text = css_path.read_text(encoding='utf-8')
        for raw in css_url_re.findall(text):
            ref = raw.strip().strip('"\'')
            if ref.startswith(('http://', 'https://', 'data:', '#')):
                continue
            if ref.startswith('/'):
                errors.append(f'{css_path.relative_to(ROOT)}: root-relative CSS url({ref})')
                continue
            clean = ref.split('#', 1)[0].split('?', 1)[0]
            target = (css_path.parent / clean).resolve()
            if not target.is_file():
                errors.append(f'{css_path.relative_to(ROOT)}: missing CSS asset {ref!r}')
    return errors


def check_readme_links():
    errors = []
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    bad = re.findall(r'\]\((docs/[^)]+#[^)]+)\)', readme)
    for link in bad:
        errors.append(f'README.md: raw interactive link {link!r} should use GitHub Pages URL')
    return errors


def check_js_syntax():
    errors = []
    scripts = sorted(DOCS.glob('*.js')) + sorted((ROOT / 'research').glob('*.cjs'))
    for script in scripts:
        proc = subprocess.run(['node', '--check', str(script)], capture_output=True, text=True)
        if proc.returncode != 0:
            errors.append(f'{script.relative_to(ROOT)}: node --check failed: {proc.stderr.strip()}')
    return errors, len(scripts)


def main():
    errors = []
    errors.extend(check_docs_assets())
    errors.extend(check_readme_links())
    js_errors, js_count = check_js_syntax()
    errors.extend(js_errors)
    if errors:
        for err in errors:
            print('ERROR:', err, file=sys.stderr)
        return 1
    print(f'PASS docs assets, README links, and {js_count} JS/CJS syntax checks')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
