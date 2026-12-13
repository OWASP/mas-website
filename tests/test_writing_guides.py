from importlib import import_module
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


# Match the import path MkDocs uses for the repository's hooks.
with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[1] / 'docs/hooks'), *sys.path]):
    structure_writing_guides = import_module('combine-repos').structure_writing_guides
    redirects = import_module('add_redirects')


class WritingGuidesTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.docs = self.repo / 'docs'
        self.output = self.docs / 'contributing/writing-content'
        self.skills = self.repo / '.agents/skills'

    def guide(self, path, publish='"true"', body='# Guide'):
        file = self.skills / path
        file.parent.mkdir(parents=True, exist_ok=True)
        header = f'name: {file.parent.name}\ndescription: Write guides.\n' if file.name == 'SKILL.md' else ''
        if publish is not None:
            header += f'metadata:\n  publish: {publish}\n'
        file.write_text(f'---\n{header}---\n\n{body}\n', encoding='utf-8')

    def test_public_references_are_independent_of_their_skill(self):
        self.guide('internal/SKILL.md', '"false"')
        self.guide('internal/references/topic.md', body='# Topic')
        (self.repo / 'AGENTS.md').write_text('# Rules\n', encoding='utf-8')
        self.guide('public/SKILL.md', body='# Public\n\n[Topic](../internal/references/topic.md#part)\n\n[Rules](../../../AGENTS.md)')
        self.guide('public/references/topic.md', '"false"')
        sources = structure_writing_guides(self.repo, self.docs)
        self.assertEqual(sources, {
            'public.md': '.agents/skills/public/SKILL.md',
            'internal/topic.md': '.agents/skills/internal/references/topic.md',
        })
        self.assertIn('[Topic](internal/topic.md)', (self.output / 'index.md').read_text())
        page = (self.output / 'public.md').read_text()
        self.assertIn('[Topic](internal/topic.md#part)', page)
        self.assertIn('[Rules](https://github.com/OWASP/mastg/blob/master/AGENTS.md)', page)
        self.assertFalse((self.output / 'internal.md').exists())
        self.assertFalse((self.output / 'public/topic.md').exists())

    def test_link_examples_stay_literal_inside_code_fences(self):
        link = '[Topic](references/topic.md)'
        self.guide('sample/references/topic.md')
        for example in (
            f'```markdown\n{link}\n```',
            f'    ~~~markdown\n    {link}\n    ~~~',
            f'````markdown\n```text\n```\n{link}\n````',
        ):
            with self.subTest(example=example):
                self.guide('sample/SKILL.md', body=f'# Sample\n\n{example}\n\n{link}')
                structure_writing_guides(self.repo, self.docs)
                page = (self.output / 'sample.md').read_text()
                self.assertIn(example, page)
                self.assertIn('[Topic](sample/topic.md)', page)

    def test_invalid_publication_settings_stop_the_build(self):
        for value, body in [(None, '# Title'), ('true', '# Title'), ('"yes"', '# Title'), ('"true"', 'No title')]:
            with self.subTest(value=value, body=body):
                self.guide('sample/SKILL.md', value, body)
                with self.assertRaisesRegex(ValueError, 'sample/SKILL.md'):
                    structure_writing_guides(self.repo, self.docs)

    def test_missing_section_for_an_old_link_stops_the_build(self):
        page = SimpleNamespace(file=SimpleNamespace(src_uri='contributing/writing-content/mastg-demo-tooling/frida.md'))
        with self.assertRaisesRegex(ValueError, 'inspiration'):
            redirects.on_page_content('<h2 id="other">Other section</h2>', page=page)

    def test_guide_cannot_replace_the_landing_page(self):
        self.guide('index/SKILL.md')
        with self.assertRaisesRegex(ValueError, 'index/SKILL.md'):
            structure_writing_guides(self.repo, self.docs)

    def test_link_to_unpublished_reference_stops_the_build(self):
        self.guide('sample/SKILL.md', body='# Sample\n\n[Private](references/internal.md)')
        self.guide('sample/references/internal.md', '"false"')
        with self.assertRaisesRegex(ValueError, 'references/internal.md'):
            structure_writing_guides(self.repo, self.docs)
