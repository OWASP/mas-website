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

# mkdocs-redirects keeps the fragment. Some old headings are now links or have new IDs.
WRITING_GUIDE_ANCHORS = {
    f'{WRITING_GUIDES}/markdown-writing.md': {
        'markdown-content-rules': '#workflow',
        'validation-requirements': '#workflow',
        'comments': '#mkdocs-admonitions',
        'scannability': 'a[href$="/5_Style_Guide/#basic-principles"]',
        'content-length-and-organization': 'a[href$="/5_Style_Guide/#amount-of-content"]',
        'timeliness': 'a[href$="/5_Style_Guide/#timeliness-of-content"]',
        'gender-neutrality': 'a[href$="/5_Style_Guide/#gender-neutrality"]',
        'contractions': 'a[href$="/5_Style_Guide/#contractions"]',
        'plurals': 'a[href$="/5_Style_Guide/#plurals"]',
        'standardization': 'a[href$="/5_Style_Guide/#standardization"]',
        'abbreviations': 'a[href$="/5_Style_Guide/#abbreviations"]',
        'punctuation-and-typographic-conventions': 'a[href$="/5_Style_Guide/#6-punctuation-conventions"]',
        'technical-terms': 'a[href$="/5_Style_Guide/#technical-terms"]',
        'lint-friendly-whitespace-and-quotes': '#language-and-conventions + ul a[href$="/.markdownlint.jsonc"]',
    },
    f'{WRITING_GUIDES}/mastg-demo-tooling/frida.md': {
        'inspiration': '#reusing-external-frida-code',
    },
}


def on_page_content(html, page, **kwargs):
    guide = page.file.src_uri
    aliases = WRITING_GUIDE_ANCHORS.get(guide)
    if not aliases:
        return html

    soup = BeautifulSoup(html, 'html.parser')
    for old, selector in aliases.items():
        if soup.find(id=old):
            continue  # The original heading is still present in the legacy guide.
        target = soup.select_one(selector)
        if target is None:
            raise ValueError(f'{guide}#{old}: missing anchor target {selector}')
        if target.has_attr('id'):
            target.insert(0, soup.new_tag('span', id=old))
        else:
            target['id'] = old
    # MkDocs collects IDs for internal link validation before this hook runs.
    if page.present_anchor_ids is not None:
        page.present_anchor_ids.update(aliases)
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

    for old, new in WRITING_GUIDE_REDIRECTS.items():
        # mkdocs-redirects only warns about missing targets, leaving published links broken.
        if new not in config['extra']['writing_sources']:
            raise ValueError(f'Writing guide redirect from {old} needs a published target: {new}')
        redirects_dict[f'{WRITING_GUIDES}/{old}'] = f'{WRITING_GUIDES}/{new}'

    # Ensure the 'redirects' plugin is present
    plugin = config['plugins'].get("redirects")
    if plugin:
        if 'redirect_maps' in plugin.config:
            plugin.config['redirect_maps'].update(redirects_dict)
        elif plugin.name == 'redirects':
            plugin.config['redirect_maps'] = redirects_dict

