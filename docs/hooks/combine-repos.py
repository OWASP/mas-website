from pathlib import Path

import shutil
import logging
import posixpath
import re

from mkdocs.utils import meta
from add_redirects import WRITING_GUIDE_REDIRECTS

log = logging.getLogger('mkdocs')

def on_pre_build(config):

    docs_dir = Path("docs")

    mastg_repo = structure_mastg(docs_dir)
    config['extra']['writing_sources'] = structure_writing_guides(mastg_repo, docs_dir)
    maswe_repo = structure_maswe(docs_dir)
    masvs_repo = structure_masvs(docs_dir)

    # Save the values so they can dynamically be watched for changes later
    config['extra']['mastg_repo'] = mastg_repo
    config['extra']['maswe_repo'] = maswe_repo
    config['extra']['masvs_repo'] = masvs_repo

def structure_maswe(docs_dir):
    # Copy MASWE into docs folder
    maswe_repo_dir = locate_external_repo("maswe")
    maswe_local_dir = docs_dir / "MASWE"
    clean_and_copy(maswe_repo_dir / "weaknesses", maswe_local_dir)

    # MASWE fixes
    batch_replace(find_md_files(maswe_local_dir), [
        ("Document/", "MASTG/")
    ])

    return maswe_repo_dir

def structure_masvs(docs_dir):
    # Copy MASVS into docs folder
    masvs_repo_dir = locate_external_repo("masvs")
    masvs_local_dir = docs_dir / "MASVS"
    clean_and_copy(masvs_repo_dir / "Document", masvs_local_dir)

    # Move the MASVS/controls folder into the docs/MASVS/controls folder
    clean_and_copy(masvs_repo_dir / "controls", masvs_local_dir / "controls")

    # Move the images to the correct location
    masvs_images_dir = docs_dir / "assets" / "MASVS" / "Images"
    masvs_images_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(masvs_local_dir / "images", masvs_images_dir, dirs_exist_ok=True)

    # Replacement patterns
    for md_path in Path(masvs_local_dir).rglob("*.md"):
        if "controls" in str(md_path):
            replace_in_file(md_path, "images/", "../../../assets/MASVS/Images/")
        else:
            replace_in_file(md_path, "images/", "../../assets/MASVS/Images/")

    # The controls pages are prettyfied with some styling
    MAS_BLUE = "499FFF"
    for md_path in Path(masvs_local_dir).rglob("controls/*.md"):
        control_id = md_path.stem
        control_regex = r"## Control\n\n([^#]*)\n\n"
        description_regex = r"## Description\n\n(.*?)(?=\n## |\Z)"

        content = md_path.read_text(encoding="utf-8")
        # Extract the control content
        control_content = re.search(control_regex, content, re.DOTALL).group(1).strip()
        description_content = re.search(description_regex, content, re.DOTALL).group(1).strip()

        content = f'# {control_id}\n\n'
        content += f'<p style="font-size: 2em">{control_content}</p>\n\n'
        # add html thick separation line in blue
        content += f'<hr style="height: 0.2em; background-color: #{MAS_BLUE}; border: 0;" />\n\n'
        content += f'{description_content}\n'

        md_path.write_text(content, encoding="utf-8")

    return masvs_repo_dir

def structure_mastg(docs_dir):
    # Move all MASTG folders into the docs folder
    mastg_repo_dir = locate_external_repo("mastg")
    mastg_local_dir = docs_dir / "MASTG"
    images_dir = docs_dir / "assets" / "Images"

    mastg_local_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)

    log.info(f"Using MASTG directory: {mastg_repo_dir}")
    
    directories = ["knowledge", "tests", "techniques", "tools", "apps", "demos", "rules", "utils", "best-practices"]
    
    for d in directories:
        src = mastg_repo_dir / d
        dest = mastg_local_dir / d
        clean_and_copy(src, dest)

    # Copy beta tests if the directory exists
    tests_beta_dir = mastg_repo_dir / "tests-beta"
    if tests_beta_dir.exists():
        for file in tests_beta_dir.rglob("*"):
            if file.is_file():
                rel_path = file.relative_to(tests_beta_dir)
                dest_path = mastg_local_dir / "tests" / rel_path
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(file, dest_path)

    # Copy top-level .md files from mastg_repo_dir/Document
    document_dir = mastg_repo_dir / "Document"
    
    # If Document directory doesn't exist, try docs directory
    if not document_dir.exists():
        document_dir = mastg_repo_dir / "docs"
        log.info(f"Document directory not found, trying: {document_dir}")
    
    # Create minimal structure if needed
    if not document_dir.exists() or not (document_dir / "index.md").exists():
        log.warning(f"Document directory or index.md not found, creating minimal structure")
        with open(mastg_local_dir / "index.md", "w") as f:
            f.write("# Mobile Application Security Testing Guide\n\nThis is the MASTG index page.\n")
    else:
        # Copy the index file if it exists
        shutil.copy(document_dir / "index.md", mastg_local_dir / "index.md")
    
    # Try to copy 0x0* files if they exist
    if document_dir.exists():
        for mdfile in document_dir.glob("0x0*.md"):
            shutil.copy(mdfile, mastg_local_dir / mdfile.name)
    
    # Copy the Images directory if it exists
    images_src = document_dir / "Images"
    if images_src.exists():
        shutil.copytree(images_src, images_dir, dirs_exist_ok=True)
    else:
        log.warning(f"Images directory not found at {images_src}")
        # Create empty Images directory
        images_dir.mkdir(parents=True, exist_ok=True)

    # Specific subdir replacements
    rel_paths = {
        "knowledge": "../../../../../assets/Images/",
        "tests": "../../../../../assets/Images/",
        "techniques": "../../../../../assets/Images/",
        "tools": "../../../../../assets/Images/",
        "apps": "../../../../../assets/Images/",
        "best-practices": "../../../../../assets/Images/",
        "demos": "../../../../../../assets/Images/",
    }

    for subdir, rel_img in rel_paths.items():
        files = find_md_files(mastg_local_dir / subdir)
        batch_replace(files, [("src=\"Images/", f"src=\"{rel_img}")])

    # Generic MASTG markdown fix
    batch_replace(find_md_files(mastg_local_dir), [
        ("src=\"Images/", "src=\"../../../assets/Images/"),
        ("Document/", "")
    ])

    return mastg_repo_dir


MASTG_SOURCE = 'https://github.com/OWASP/mastg/blob/master'
GUIDE_LINK = re.compile(r'(?<=\]\()[\w./-]+\.(?:md|jsonc)(?=[)#\s])')
GUIDE_FENCE = re.compile(r'^[ \t>]*(?:`{3,}|~{3,})')


def skill_guides(skills):
    # References can be public even when the skill itself is an internal workflow.
    for file in sorted([*skills.glob('*/SKILL.md'), *skills.glob('*/references/*.md')]):
        content, front_matter = meta.get_data(file.read_text(encoding='utf-8'))
        metadata = front_matter.get('metadata')
        if not isinstance(metadata, dict) or metadata.get('publish') not in ('true', 'false'):
            raise ValueError(f'{file}: expected metadata.publish to be "true" or "false" (quoted)')
        if metadata['publish'] == 'false':
            continue

        path = file.relative_to(skills)
        skill = path.parts[0]
        filename = f'{skill}.md' if len(path.parts) == 2 else f'{skill}/{file.name}'
        if Path(filename).stem.lower() in ('index', 'readme'):
            raise ValueError(f'{file}: choose a guide name that does not overwrite a directory index')
        heading, _, body = content.partition('\n')
        if not heading.startswith('# ') or not heading[2:].strip():
            raise ValueError(f'{file}: expected an H1 heading after the front matter')
        skill_url = f'{MASTG_SOURCE}/.agents/skills/{skill}/SKILL.md'
        body = body.lstrip('\n')  # Keep the indentation of a leading code fence.
        # The old guides covered both topics. Keep a way to reach the sections that moved.
        if filename == 'markdown-writing.md':
            body = 'For writing style, see [Technical Writing](technical-writing.md#owasp-mas-style-guide-rules).\n\n' + body
        elif filename == 'technical-writing.md':
            body = 'For Markdown formatting, see [Style and Formatting for MASTG Markdown Files](markdown-writing.md).\n\n' + body
        yield path.as_posix(), filename, f'''{heading}

!!! info "About These Guidelines"
    These guidelines are intended for contributors and maintainers of the OWASP MASTG.

    They are also available as an [Agent Skill](https://agentskills.io/what-are-skills), allowing AI coding agents to follow the same instructions and conventions when contributing to the project.

    You can find the original skill in the [MASTG repository]({skill_url}).

{body}'''


def legacy_guides(source):
    # Keep the new URLs usable before MASTG switches to skills (OWASP/mas-website#122).
    for file in sorted(source.glob('*.instructions.md')):
        content, metadata = meta.get_data(file.read_text(encoding='utf-8'))
        filename = WRITING_GUIDE_REDIRECTS.get(file.name, file.name.replace('.instructions.md', '.md'))
        yield file.name, filename, f"# {metadata['name']}\n\n{content}"


def rewrite_guide_links(content, path, pages, repo):
    def replace_link(match):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), match[0]))
        if target in pages:
            return posixpath.relpath(pages[target], posixpath.dirname(pages[path]) or '.')
        if target.startswith(('/', '../')) or not (repo / target).is_file():
            return match[0]
        if target.startswith(('.agents/skills/', '.github/instructions/')):
            raise ValueError(f'{path}: link to unpublished guide {target}')
        # Files such as AGENTS.md and the lint configuration live only in MASTG.
        return f'{MASTG_SOURCE}/{target}'

    # SuperFences closes a block with the same indentation, marker and length.
    fence = None
    lines = content.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if fence is not None:
            if line.rstrip() == fence:
                fence = None
        elif opening := GUIDE_FENCE.match(line):
            fence = opening[0]
        else:
            lines[i] = GUIDE_LINK.sub(replace_link, line)
    return ''.join(lines)


def structure_writing_guides(mastg_repo_dir, docs_dir):
    source = mastg_repo_dir / '.agents' / 'skills'
    # Choose one source per checkout so a legacy file can't republish an internal skill.
    using_skills = source.is_dir()
    if using_skills:
        guides = skill_guides(source)
    else:
        source = mastg_repo_dir / '.github' / 'instructions'
        guides = legacy_guides(source)

    destination = docs_dir / 'contributing' / 'writing-content'
    # Resolve links only after every public source has a destination.
    pages = {}
    documents = {}
    for path, filename, content in guides:
        if filename in documents or filename in WRITING_GUIDE_REDIRECTS:
            raise ValueError(f'{path}: duplicate writing guide URL for {filename}')
        pages[(source / path).relative_to(mastg_repo_dir).as_posix()] = filename
        documents[filename] = content

    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    # Keep the existing section anchors on the Writing Content landing page.
    links = {'Core Content Types': [], 'Scripts and Automation': [], 'General Guidelines': []}
    for path, filename in pages.items():
        content = documents[filename]
        title = content.partition('\n')[0].removeprefix('# ')
        if filename.startswith('mastg-demo-tooling/'):
            section = 'Scripts and Automation'
        elif filename.startswith('mastg-'):
            section = 'Core Content Types'
        else:
            section = 'General Guidelines'
        links[section].append(f'- [{title}]({filename})')
        output = destination / filename
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rewrite_guide_links(content, path, pages, mastg_repo_dir), encoding='utf-8')

    templates = Path(__file__).parents[2] / 'templates'
    if not using_skills:
        # The original Style Guide lives in mas-website until OWASP/mas-website#122.
        shutil.copyfile(templates / 'legacy-style-guide.md', destination / 'technical-writing.md')
        pages['templates/legacy-style-guide.md'] = 'technical-writing.md'
        links['General Guidelines'].append('- [Style Guide](technical-writing.md)')

    sections = [f'### {name}\n\n' + '\n'.join(sorted(items)) for name, items in links.items() if items]
    index = (templates / 'writing-content.md').read_text(encoding='utf-8').replace('<!-- guides -->', '\n\n'.join(sections))
    (destination / 'index.md').write_text(index, encoding='utf-8')
    return {filename: path for path, filename in pages.items()}


def locate_external_repo(repo_name):
    # Check multiple possible locations
    repo_candidates = [
        Path("repos") / repo_name,  # New primary location in repos/ subdirectory
        Path("..") / repo_name,     # Parent directory (original location)
        Path(".") / repo_name,      # Current directory
    ]
    
    # Log which paths we're checking
    for candidate in repo_candidates:
        log.info(f"Checking {repo_name} at: {candidate.absolute()}, exists: {candidate.is_dir()}")
    
    repo_location = next((p for p in repo_candidates if p.is_dir()), None)

    if not repo_location:
        # If we couldn't find the repo, provide a helpful error
        raise Exception(f"Error: Could not find {repo_name} repository. Expected in {[str(p.absolute()) for p in repo_candidates]}")

    log.info(f"Using {repo_name.upper()} directory: {repo_location}")

    return repo_location


def clean_and_copy(source, destination):
    if destination.exists():
        shutil.rmtree(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    
    # Check if source exists before copying
    if not source.exists():
        log.warning(f"Source directory does not exist: {source}")
        destination.mkdir(parents=True, exist_ok=True)
        return
    
    shutil.copytree(source, destination, dirs_exist_ok=True)

def clean_and_move(source, destination):
    if destination.exists():
        shutil.rmtree(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(source, destination)


def find_md_files(base_dir):
    # Get all md files but strip out md files in node_modules or anything inside hidden directories
    return [p for p in Path(base_dir).rglob("*.md") if not "/node_modules/" in str(p) and not "/." in str(p)]

def batch_replace(filepaths, replacements):
    for file in filepaths:
        for old, new in replacements:
            replace_in_file(file, old, new)


def replace_in_file(file_path, old, new):
    path = Path(file_path)
    content = path.read_text(encoding="utf-8").replace(old, new)
    path.write_text(content, encoding="utf-8")
