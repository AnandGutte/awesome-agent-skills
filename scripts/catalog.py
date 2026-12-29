"""Read catalog data, validate evidence, and derive safe source links and commands."""
import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL = r'[a-z0-9]+(?:-[a-z0-9]+)*'
SEGMENT = r'[A-Za-z0-9_.-]+'
REPO = r'[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}'
REVISION = r'[a-f0-9]{40}'
GITHUB = 'https://github.com/'
SKILLS_SH = 'https://www.skills.sh/'
STATUSES = {'community-submitted': 'Community submitted', 'metadata-verified': 'Metadata verified'}
LICENSES = {'MIT', 'MIT-0', 'Apache-2.0', 'CC-BY-4.0', 'CC-BY-SA-4.0', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC',
            'MPL-2.0', 'GPL-3.0-only', 'GPL-3.0-or-later', 'AGPL-3.0-only', 'Unlicense', '0BSD',
            'MIT with Commons Clause v1.0', 'Figma Developer Terms', 'Proprietary (UNLICENSED)', 'No license found'}


def unique_keys(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f'duplicate JSON key {key}')
        value[key] = item
    return value


def read_json(path, maximum=256_000):
    if path.is_symlink() or path.stat().st_size > maximum:
        raise ValueError(f'invalid catalog file {path.name}')
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)


def require(test, message):
    if not test:
        raise ValueError(message)


def shape(value, required, optional=''):
    require(isinstance(value, dict), 'expected an object')
    keys = set(value)
    missing = set(required.split()) - keys
    extra = keys - set((required + ' ' + optional).split())
    require(not (missing or extra), f'missing {sorted(missing)}, unexpected {sorted(extra)}')


def matches(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def plain(value, limit, field):
    require(isinstance(value, str) and 0 < len(value) <= limit and value == value.strip()
            and not any(ord(char) < 32 or ord(char) == 127 for char in value), f'invalid {field}')


def valid_path(path):
    return matches(path, rf'{SEGMENT}(?:/{SEGMENT})*') and not {'.', '..'}.intersection(path.split('/'))


def iso_day(value):
    require(matches(value, r'\d{4}-\d{2}-\d{2}'), 'expected ISO date')
    date.fromisoformat(value)


def repo_url(skill):
    return GITHUB + skill['repo']


def pinned(skill, path):
    return f"{repo_url(skill)}/blob/{skill['revision']}/{path}"


def metric_url(skill):
    return f"{SKILLS_SH}{skill['repo'].lower()}/{skill.get('metric_slug', skill['skill'])}"


def metric_count(label):
    require(matches(label, r'(?:\d{1,10}|\d{1,7}(?:\.\d{1,4})?[KM])'), 'invalid public count label')
    scale = {'K': 1000, 'M': 1_000_000}.get(label[-1])
    result = round(Decimal(label[:-1]) * scale) if scale else int(label)
    require(0 <= result <= 1_000_000_000, 'invalid installation count')
    return result


def command(skill):
    method = skill['install']
    if method == 'upstream':
        return None
    target = repo_url(skill)
    if method == 'folder':
        target += f"/tree/{skill['revision']}/{skill['path'].rsplit('/', 1)[0]}"
    return f"npx skills add {target} --skill {skill['skill']}"


def evidence_list(skill, config):
    yield 'repository', repo_url(skill)
    yield 'skill', pinned(skill, skill['path'])
    for field, path in [('license', skill['license']['path']), ('publisher', skill.get('publisher_path')),
                        ('agent support', skill.get('agents_path')), ('install guide', skill.get('install_path'))]:
        if path:
            yield field, pinned(skill, path)
    verification = skill['verification']
    if verification.get('benchmark'):
        yield 'benchmark', pinned(skill, verification['benchmark']['path'])
    for test in verification.get('installation_tests', []):
        yield 'test evidence', pinned(skill, test['path'])


def validate_skill(skill, config):
    shape(skill, 'title description author repo revision path skill category origin added license install agents verification',
          'publisher_path agents_path install_path note legacy metric_slug maintainer_authored')
    for name, limit in [('title', 90), ('description', 320), ('author', 110)]:
        plain(skill[name], limit, name)
    require(matches(skill['repo'], REPO) and valid_path(skill['repo']), 'invalid GitHub repository')
    require(matches(skill['revision'], REVISION), 'revision must be a commit SHA')
    require(valid_path(skill['path']) and skill['path'].split('/')[-1] == 'SKILL.md', 'expected a SKILL.md path')
    require(matches(skill['skill'], SKILL) and len(skill['skill']) <= 64, 'invalid manifest name')
    require(skill['category'] in config['categories'], 'unknown category')
    require(skill['origin'] in ('official', 'community'), 'invalid publisher type')
    require(skill['install'] in ('repo', 'folder', 'upstream'), 'invalid install method')
    require(skill['install'] != 'folder' or '/' in skill['path'], 'folder installation requires a skill folder')
    require(skill['origin'] != 'official' or 'publisher_path' in skill, 'official listings need publisher evidence')
    iso_day(skill['added'])
    for field in ('publisher_path', 'agents_path', 'install_path'):
        if field in skill:
            require(valid_path(skill[field]), f'invalid evidence path for {field}')
    for field in ('legacy', 'maintainer_authored'):
        if field in skill:
            require(type(skill[field]) is bool, f'invalid {field}')
    if 'metric_slug' in skill:
        require(matches(skill['metric_slug'], SKILL), 'invalid skills.sh slug')
    if 'note' in skill:
        plain(skill['note'], 420, 'note')
    license_info = skill['license']
    shape(license_info, 'name path')
    require(license_info['name'] in LICENSES, 'license needs a supported label')
    require(valid_path(license_info['path']), 'license needs a source or scope reference')
    agents = skill['agents']
    shape(agents, '', 'documented installer_targets')
    for tier, ids in agents.items():
        require(isinstance(ids, list) and all(isinstance(item, str) and item in config['agents'] for item in ids)
                and len(set(ids)) == len(ids), f'invalid agents in {tier}')
    require(not set(agents.get('documented', [])).intersection(agents.get('installer_targets', [])),
            'agent evidence classes overlap')
    require(not agents.get('documented') or 'agents_path' in skill, 'documented agents need source evidence')
    require(not agents.get('installer_targets') or command(skill), 'installer targets need an installer command')
    verification = skill['verification']
    shape(verification, 'status', 'checked installation_tests benchmark')
    require(verification['status'] in STATUSES, 'invalid verification status')
    if verification['status'] == 'metadata-verified':
        require('checked' in verification, 'verified metadata needs a review date')
    if 'checked' in verification:
        iso_day(verification['checked'])
    if 'installation_tests' in verification:
        require(isinstance(verification['installation_tests'], list), 'installation_tests must be a list')
        tested = set()
        for test in verification['installation_tests']:
            shape(test, 'agent version date path by')
            require(test['agent'] in config['agents'] and test['agent'] not in tested, 'invalid or duplicate test agent')
            tested.add(test['agent'])
            plain(test['version'], 50, 'test version')
            iso_day(test['date'])
            require(valid_path(test['path']) and test['by'] in ('publisher', 'independent'), 'invalid test evidence')
    if 'benchmark' in verification:
        benchmark = verification['benchmark']
        shape(benchmark, 'path by scope')
        require(valid_path(benchmark['path']) and benchmark['by'] in ('publisher', 'independent'), 'invalid benchmark evidence')
        plain(benchmark['scope'], 240, 'benchmark scope')


def load_catalog(root=ROOT):
    directory = root / 'catalog' / 'skills'
    require(not directory.is_symlink() and not directory.parent.is_symlink(), 'catalog directory cannot be a symlink')
    config = read_json(root / 'catalog' / 'config.json')
    shape(config, 'repository website categories agents installer_docs')
    require(config['repository'].startswith(GITHUB) and matches(config['repository'][len(GITHUB):], REPO),
            'expected a GitHub repository URL')
    for name in ('website', 'installer_docs'):
        url = urlsplit(config[name])
        require(url.scheme == 'https' and url.netloc and not (url.username or url.password or url.query or url.fragment),
                f'invalid {name} URL')
    require(config['website'].endswith('/'), 'website URL needs trailing slash')
    for section in ('categories', 'agents'):
        values = config[section]
        require(isinstance(values, dict) and values, f'expected non-empty {section}')
        for key, label in values.items():
            require(matches(key, SKILL), f'invalid {section} key')
            plain(label, 50, section)
    entries = sorted(directory.iterdir())
    require(0 < len(entries) <= 2000, 'expected 1 to 2,000 skill files')
    skills, seen_sources, seen_names = [], set(), set()
    for path in entries:
        try:
            require(path.suffix == '.json' and matches(path.stem, SKILL) and len(path.stem) <= 120, 'expected a kebab-case JSON filename')
            skill = read_json(path, 12_000)
            validate_skill(skill, config)
            source = (skill['repo'].lower(), skill['path'].lower())
            name = (skill['repo'].lower(), skill['skill'].lower())
            require(source not in seen_sources and name not in seen_names, 'duplicate skill source or manifest name within a repository')
            seen_sources.add(source)
            seen_names.add(name)
            skills.append(dict(skill, id=path.stem))
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise ValueError(f'{path.name}: {error}') from error
    return config, sorted(skills, key=lambda s: (s['title'].casefold(), s['id']))


def load_metrics(path, skills):
    rows = read_json(path)
    require(isinstance(rows, dict), 'metrics must be an object')
    indexed = {s['id']: s for s in skills}
    for key, row in rows.items():
        require(key in indexed, f'metric refers to unknown skill {key}')
        shape(row, 'date installs label source')
        iso_day(row['date'])
        count = row['installs']
        require(type(count) is int and 0 <= count <= 1_000_000_000, 'invalid installation count')
        require(count == metric_count(row['label']), 'count label and ranking value differ')
        require(row['source'] == metric_url(indexed[key]), 'metric source does not match the skill')
    return rows
