import os
import mkdocs.plugins
from pathlib import Path

from bs4 import BeautifulSoup

WRITING_GUIDES = 'contributing/writing-content'

# Only URLs published before the skills migration need redirects.
WRITING_GUIDE_REDIRECTS = {
    'markdown.instructions.md': 'markdown-writing.md',
    'mastg-apps.instructions.md': 'mastg-apps.md',
    'mastg-best-practice.instructions.md': 'mastg-best-practice.md',
    'mastg-demo.instructions.md': 'mastg-demo.md',
    'mastg-frida-scripts.instructions.md': 'mastg-demo-tooling/frida.md',
    'mastg-frooky-hooks.instructions.md': 'mastg-demo-tooling/frooky.md',
    'mastg-knowledge.instructions.md': 'mastg-knowledge.md',
    'mastg-mitmproxy-scripts.instructions.md': 'mastg-demo-tooling/mitmproxy.md',
    'mastg-r2-scripts.instructions.md': 'mastg-demo-tooling/radare2.md',
    'mastg-rules.instructions.md': 'mastg-rules.md',
    'mastg-techniques.instructions.md': 'mastg-techniques.md',
    'mastg-test.instructions.md': 'mastg-test.md',
    'mastg-tools.instructions.md': 'mastg-tools.md',
    'porting-mastg-v1-tests-to-v2.instructions.md': 'porting-mastg-v1-tests-to-v2.md',
}

# mkdocs-redirects keeps the fragment. Group old IDs by their current heading or link.
WRITING_GUIDE_ANCHORS = {
    f'{WRITING_GUIDES}/markdown-writing.md': {
        '#workflow': ('markdown-content-rules', 'validation-requirements', 'lint-friendly-whitespace-and-quotes'),
        '#mkdocs-admonitions': ('comments',),
        '#references-within-the-guide': ('in-project-identifiers',),
        '#web-links': ('references-section-links',),
        'a[href$="technical-writing/#owasp-mas-style-guide-rules"]': (
            'writing-style-and-tone', 'scannability', 'technical-writing-resources',
            'content-length-and-organization', 'timeliness', 'gender-neutrality',
            'language-and-conventions', 'contractions', 'plurals', 'standardization',
            'abbreviations', 'punctuation-and-typographic-conventions', 'technical-terms',
        ),
    },
    f'{WRITING_GUIDES}/technical-writing.md': {
        '#technical-writing': ('style-guide',),
        '#fundamental-asd-ste100-rules': ('basic-principles', 'gender-neutrality'),
        '#timeliness': ('timeliness-of-content',),
        '#owasp-mas-style-guide-rules': (
            '1-how-to-write-content', 'amount-of-content', 'use-short-pages',
            'for-very-large-sections-of-information', 'content-for-the-digital-platform-versus-for-print',
            'audience', 'context-and-orientation', 'write-so-people-will-read-with-joy',
            'effective-use-of-lists', 'numbering-conventions', '2-language',
            'american-spelling-and-terminology', 'plurals', 'title-capitalization', 'standardization',
            'contractions', 'abbreviations', 'referencing-android-versions', 'addressing-the-reader-in-test-cases',
            '6-punctuation-conventions', 'lowercase-or-capital-letter-after-a-colon', 'serial-comma-use',
            'quote-marks-and-apostrophes', 'technical-terms',
        ),
        'a[href$="markdown-writing/"]': (
            '3-external-references', 'web-links', 'books-and-papers', '4-references-within-the-guide',
            '5-insert-pictures', '7-comments', '8-code-and-shell-commands', 'in-text-keywords', 'navigation',
        ),
    },
    f'{WRITING_GUIDES}/mastg-demo-tooling/frida.md': {
        '#reusing-external-frida-code': ('inspiration',),
    },
}


def on_page_content(html, page, **kwargs):
    guide = page.file.src_uri
    aliases = WRITING_GUIDE_ANCHORS.get(guide)
    if not aliases:
        return html

    soup = BeautifulSoup(html, 'html.parser')
    for selector, old_ids in aliases.items():
        missing = [old for old in old_ids if not soup.find(id=old)]
        if not missing:
            continue  # The legacy guide still has its original headings.
        target = soup.select_one(selector)
        if target is None:
            raise ValueError(f'{guide}#{missing[0]}: missing anchor target {selector}')
        for old in missing:
            target.insert(0, soup.new_tag('span', id=old))
        # MkDocs collects IDs for internal link validation before this hook runs.
        if page.present_anchor_ids is not None:
            page.present_anchor_ids.update(missing)
    return str(soup)


# Lower priority so it runs after the restructure scripts
@mkdocs.plugins.event_priority(-10)
def on_pre_build(config):
    folders = [
        {"base": "docs/MASTG", "subfolders": ["knowledge", "tools", "apps", "techniques", "tests", "rules", "demos", "best-practices"]},
        {"base": "docs/MASWE", "subfolders": [""]},
        {"base": "docs/MASVS", "subfolders": ["controls"]}
    ]

    redirects_dict = {}

    for folder_group in folders:
        base_dir = folder_group["base"]
        for subfolder in folder_group["subfolders"]:
            folder_path = os.path.join(base_dir, subfolder)
            for root, _, files in os.walk(folder_path):
                for file in files:
                    if "index.md" in file.lower() or "readme.md" in file.lower():
                        continue
                    if file.endswith('.md'):
                        relative_path = os.path.relpath(os.path.join(root, file), "docs")
                        redirects_dict[file] = relative_path.replace(os.sep, "/")

    # Some hardcoding for MASVS as they have id prefixes
    mapping = {
        "MASVS-STORAGE.md": "05-MASVS-STORAGE.md",
        "MASVS-CRYPTO.md": "06-MASVS-CRYPTO.md",
        "MASVS-AUTH.md": "07-MASVS-AUTH.md",
        "MASVS-NETWORK.md": "08-MASVS-NETWORK.md",
        "MASVS-PLATFORM.md": "09-MASVS-PLATFORM.md",
        "MASVS-CODE.md": "10-MASVS-CODE.md",
        "MASVS-RESILIENCE.md": "11-MASVS-RESILIENCE.md",
        "MASVS-PRIVACY.md": "12-MASVS-PRIVACY.md",
    }
    # loop over mappings and add a redirect for each key-value pair:
    for key, value in mapping.items():
        redirects_dict[key] = f"MASVS/{value}"

    # The MAS Checklist pages were removed with MASTG v2. Send their URLs to the news
    # post explaining the change instead of leaving them as 404s.
    checklists_removal_post = "https://mas.owasp.org/news/2026/07/14/checklists-removal/"
    redirects_dict["checklists/index.md"] = checklists_removal_post
    for key in mapping:
        redirects_dict[f"checklists/{key}"] = checklists_removal_post

    # MAS Testing Profiles used to be a single page nested under
    # MASTG > General Concepts. It has been split into an intro/examples
    # page, a usage-guidance page, and one page per profile (L1, L2, R, P),
    # and now lives in its own top-level "MAS Profiles" navigation section (docs/Profiles).
    redirects_dict["MASTG/0x03b-Testing-Profiles.md"] = "Profiles/index.md"

    guides = {f'{WRITING_GUIDES}/{old}': new for old, new in WRITING_GUIDE_REDIRECTS.items()}
    guides['contributing/5_Style_Guide.md'] = 'technical-writing.md'
    for old, new in guides.items():
        # mkdocs-redirects only warns about missing targets, leaving published links broken.
        if new not in config['extra']['writing_sources']:
            raise ValueError(f'Writing guide redirect from {old} needs a published target: {new}')
        redirects_dict[old] = f'{WRITING_GUIDES}/{new}'

    # Ensure the 'redirects' plugin is present
    plugin = config['plugins'].get("redirects")
    if plugin:
        if 'redirect_maps' in plugin.config:
            plugin.config['redirect_maps'].update(redirects_dict)
        elif plugin.name == 'redirects':
            plugin.config['redirect_maps'] = redirects_dict

