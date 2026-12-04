"""Check upstream links and refresh dated public skills.sh install snapshots."""
import argparse
import html
import json
import re
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from catalog import ROOT, SKILLS_SH, evidence_list, load_catalog, load_metrics, metric_count, metric_url

LIMIT = 2_500_000
HOSTS = {'github.com', 'raw.githubusercontent.com', 'www.skills.sh'}
RECORD = re.compile(r'\{"source":"([\w.-]+/[\w.-]+)","skillId":"([\w-]+)","name":"(?:[^"\\]|\\.)*","installs":(\d+)')
METRIC = re.compile(r'<span>Installs</span></div><div class="[^"]+">([\d.,]+[KM]?)</div>')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_get(url, limit=LIMIT):
    parts = urlsplit(url)
    if parts.scheme != 'https' or parts.netloc not in HOSTS:
        raise ValueError('unsupported network destination')
    req = Request(url, headers={'User-Agent': 'Awesome-Agent-Skills-Directory/1.0'})
    with build_opener(NoRedirect()).open(req, timeout=10) as response:
        return response.read(limit).decode('utf-8-sig', errors='replace')


def raw_link(url):
    match = re.fullmatch(r'https://github\.com/([^/]+/[^/]+)/blob/([a-f0-9]{40})/(.+)', url)
    if match:
        return 'https://raw.githubusercontent.com/' + '/'.join(match.groups())
    return url


def manifest_fields(content):
    match = re.match(r'\A---\r?\n(.+?)\r?\n---(?:\r?\n|$)', content, re.S)
    if not match:
        return None, False
    frontmatter = match[1]
    name = re.search(r'(?m)^name:[ \t]*([^\r\n]+)', frontmatter)
    description = re.search(r'(?m)^description:[ \t]*([^\r\n]*)([\s\S]*)', frontmatter)
    skill_name = re.split(r'[ \t]+#', name[1].strip(), 1)[0].strip('"\'') if name else None
    if not description:
        return skill_name, False
    value = description[1].strip()
    if not value or value.startswith(('|', '>')):
        body = re.match(r'(?:\r?\n[ \t]*)+\S[^\r\n]*', description[2])
        return skill_name, bool(body and re.search(r'\r?\n[ \t]+\S', body[0]))
    if value.startswith('#'):
        return skill_name, False
    value = re.split(r'[ \t]+#', value, 1)[0].strip('"\'').strip()
    return skill_name, value.lower() not in ('', '~', 'null')


def check_link(item):
    url, expected = item
    for attempt in range(2):
        try:
            content = http_get(raw_link(url), 65_536 if expected else 128)
            if expected and manifest_fields(content) != (expected, True):
                return (url, 'broken', 'SKILL.md name or required description did not match')
            return (url, 'ok', '')
        except HTTPError as error:
            if error.code in (404, 410):
                return (url, 'broken', f'HTTP {error.code}')
            if error.code in (301, 302, 307, 308):
                return (url, 'inconclusive', f'HTTP {error.code}; review redirected source')
            reason = f'HTTP {error.code}'
        except (URLError, OSError) as error:
            reason = type(error).__name__
        if attempt == 0:
            time.sleep(1)
    return (url, 'inconclusive', reason)


def check_links(config, skills, metrics, output):
    links = {}
    for skill in skills:
        for kind, url in evidence_list(skill, config):
            links[url] = skill['skill'] if kind == 'skill' else links.get(url)
    for row in metrics.values():
        links.setdefault(row['source'], None)
    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(check_link, sorted(links.items())))
    for url, status, reason in rows:
        if status != 'ok':
            print(f'{status}: {reason} {url}')
    totals = {status: sum(row[1] == status for row in rows) for status in ['ok', 'broken', 'inconclusive']}
    if output:
        output.write_text(json.dumps({'totals': totals, 'links': rows}, indent=2) + '\n', encoding='utf-8')
    print(f"External evidence: {totals['ok']} reachable, {totals['broken']} broken, {totals['inconclusive']} inconclusive")
    return int(bool(totals['broken']))


def leaderboard_counts(content):
    normalized = content.replace(r'\"', '"')
    counts = {}
    for repo, name, count in RECORD.findall(normalized):
        counts.setdefault((repo.lower(), name), count)
    return counts


def public_detail(url):
    try:
        match = METRIC.search(http_get(url))
        return html.unescape(match[1]).replace(',', '') if match else None
    except (HTTPError, URLError, OSError):
        return None


def metric_row(skill, label, day):
    if not label:
        return None
    try:
        count = metric_count(label)
    except ValueError:
        return None
    return {'date': day, 'installs': count, 'label': label, 'source': metric_url(skill)}


def refresh(skills, metrics, output):
    snapshot_day = datetime.now().astimezone().date().isoformat()
    try:
        counts = leaderboard_counts(http_get(SKILLS_SH))
    except (HTTPError, URLError, OSError):
        counts = {}
    # Bound requests. The leaderboard provides exact counts when present. A public
    # detail page can provide a rounded figure for skills outside its first slice.
    def missing(skill):
        return (skill['repo'].lower(), skill.get('metric_slug', skill['skill'])) not in counts

    fallback = sorted((s for s in skills if missing(s)),
                      key=lambda s: (metrics.get(s['id'], {}).get('date', ''), s['id']))[:40]
    with ThreadPoolExecutor(max_workers=6) as pool:
        details = dict(zip((s['id'] for s in fallback), pool.map(public_detail, map(metric_url, fallback))))
    updated = 0
    for skill in skills:
        key = (skill['repo'].lower(), skill.get('metric_slug', skill['skill']))
        row = metric_row(skill, counts.get(key) or details.get(skill['id']), snapshot_day)
        if row:
            metrics[skill['id']] = row
            updated += 1
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n', dir=output.parent, delete=False) as handle:
        handle.write(json.dumps(metrics, indent=2, sort_keys=True) + '\n')
    temporary = Path(handle.name)
    try:
        load_metrics(temporary, skills)
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f'Refreshed {updated} sourced counts; kept {len(metrics) - updated} earlier observations')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['metadata', 'links', 'refresh'])
    parser.add_argument('--output', type=Path, help='path for JSON link report or refreshed metrics')
    parser.add_argument('--ids', nargs='+', help='restrict the link check to changed skill IDs')
    args = parser.parse_args()
    config, skills = load_catalog()
    metrics = load_metrics(ROOT / 'catalog' / 'metrics.json', skills)
    if args.mode == 'metadata':
        print(f'Validated {len(skills)} skill entries and {len(metrics)} metric records')
    if args.mode == 'links':
        if args.ids:
            skills = [s for s in skills if s['id'] in args.ids]
            metrics = {s['id']: metrics[s['id']] for s in skills if s['id'] in metrics}
        raise SystemExit(check_links(config, skills, metrics, args.output))
    if args.mode == 'refresh':
        refresh(skills, metrics, args.output or ROOT / '.metrics-refresh.json')


if __name__ == '__main__':
    main()
