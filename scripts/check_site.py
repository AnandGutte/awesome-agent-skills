"""Check generated routes, assets, fragments, and sitemap coverage."""
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree

from build import skill_page
from catalog import ROOT, load_catalog, require


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.canonical = set(), [], []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if 'id' in values:
            require(values['id'] not in self.ids, f'duplicate ID {values["id"]}')
            self.ids.add(values['id'])
        if tag == 'link' and values.get('rel') == 'canonical':
            self.canonical.append(values['href'])
        for name in ('href', 'src'):
            if name in values:
                self.links.append(values[name])


def main():
    config, skills = load_catalog()
    root = (ROOT / 'dist').resolve()
    paths = {root / 'index.html': config['website']}
    paths.update({root / skill_page(s) / 'index.html': config['website'] + skill_page(s) for s in skills})
    paths[root / 'weekly/index.html'] = config['website'] + 'weekly/'
    for key in config['categories']:
        paths[root / 'collections' / key / 'index.html'] = config['website'] + 'collections/' + key + '/'
    items = ElementTree.parse(root / 'feed.xml').findall('./channel/item')
    latest = sorted(skills, key=lambda s: s['added'], reverse=True)[:30]
    for field in ('guid', 'link'):
        require([i.findtext(field) for i in items] == [config['website'] + skill_page(s) for s in latest],
                'RSS must list the latest skill URLs in order')
    pages = {path: Page(path) for path in paths}
    for path, page in pages.items():
        require(page.canonical == [paths[path]], f'incorrect canonical on {path}')
        for url in page.links:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc:
                require(parts.scheme == 'https', f'unsafe link {url}')
                continue
            target = (path.parent / parts.path).resolve() if parts.path else path
            require(target.is_relative_to(root), f'local link escapes site: {url}')
            if target.is_dir():
                target /= 'index.html'
            require(target.is_file(), f'broken local link {url} in {path.relative_to(root)}')
            if parts.fragment:
                require(target in pages and parts.fragment in pages[target].ids, f'missing anchor {url}')
    sitemap = ElementTree.parse(root / 'sitemap.xml')
    require({node.text for node in sitemap.findall('.//{*}loc')} == set(paths.values()), 'incomplete sitemap')
    require(f'Sitemap: {config["website"]}sitemap.xml' in (root / 'robots.txt').read_text(encoding='utf-8'),
            'robots.txt must reference the sitemap')
    for asset in ('icon.png', 'social.png'):
        require((root / 'assets' / asset).is_file(), f'missing {asset}')
    print(f'{len(pages)} HTML routes verified, including canonical URLs, local links, and sitemap')


if __name__ == '__main__':
    main()
