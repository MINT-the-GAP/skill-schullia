"""Regression tests for the public authoring route (no corpus required)."""
import re
import sqlite3
import unittest
from pathlib import Path

import validate_lia as v
import search_knowledge as search

ROOT = Path(__file__).resolve().parents[1]
LABELS = (r'**$x)\;\;$**', r'__$x)\;\;$__', '**$x)$**', '**x)**')
HEAD = """<!--
author: Test
version: 1
language: de
comment: Test

import: https://raw.githubusercontent.com/MINT-the-GAP/lia-board-mode/main/README.md

tags: Mathematik
-->

# Beispiel

"""
PREFIX = '## Aufgabe 1: Zahlen\n\n'


def part(label, instruction, quiz='[[ 5 ]]'):
    return f'''{label} {instruction}

{quiz}
[[?]] @Explain
****************
Nach vier kommt die fünf.
****************

@resetter

@ADetails(1=BE; Grundrechenarten)
'''


def codes(text, profile='task', **kwargs):
    return [i.code for i in v.validate(text, profile, **kwargs)]


class Authoring(unittest.TestCase):
    def test_isolated_parts(self):
        for fmt in LABELS:
            with self.subTest(fmt=fmt):
                first = PREFIX + part(fmt.replace('x', 'a'), 'Nenne den Nachfolger von 4.') + '\n'
                second = part(fmt.replace('x', 'b'), 'Der Nachfolger von 4.')
                units = v.assessment_units(first + second, 1, 1)
                self.assertEqual([u.label for u in units], ['a', 'b'])
                self.assertEqual(codes(first + second), ['operator.missing'])
                second = second.replace('Der Nachfolger', 'Nenne den Nachfolger')
                self.assertEqual(codes(first + second), [])
                for token, code in [('[[?]] @Explain\n', 'task.explain'), ('@ADetails(1=BE; Grundrechenarten)', 'task.adetails')]:
                    self.assertIn(code, codes(first + second.replace(token, '')))
                self.assertIn('solution.missing', codes(first + re.sub(r'\*{16}.*?\*{16}\n', '', second, flags=re.S)))

    def test_scope_and_non_labels(self):
        body = part('**a)**', '4 + 1') + '\n' + part('**b)**', '2 + 3')
        self.assertNotIn('operator.missing', codes(PREFIX + 'Nenne jeweils das Ergebnis.\n\n' + body))
        self.assertIn('operator.missing', codes(PREFIX + 'Nenne die Werte für a).\n\n' + body))
        for snippet in ['Vergleiche mit **b)**.', '$f(a)=a+1$', '```text\n**b)** [[ 4 ]]\n```',
                        '****************\n**b)** [[ 4 ]]\n****************', '<!--\n**b)** [[ 4 ]]\n-->']:
            units = v.assessment_units(part('**a)**', 'Nenne eine Zahl.') + '\n' + snippet, 1, 1)
            self.assertEqual([u.label for u in units], ['a'])

    def test_coordinate_boundaries(self):
        for name in ('ErzeugePunkt', 'CreatePoint', 'Rekonstruktion', 'Reconstruction',
                     'RekonstruktionMitOptionen', 'ReconstructionWithOptions',
                     'GeometrieQuiz', 'KoordQuiz', 'CoordinateQuiz', 'GeometryQuiz',
                     'FlaecheQuiz', 'AreaQuiz', 'PerimeterQuiz', 'UmfangQuiz'):
            call = f'@{name}(`B;A;1;2`,`<!-- -->`)'
            with self.subTest(name=name):
                self.assertTrue(v.has_quiz(call))
                self.assertTrue(v.is_quiz_start(call))
                self.assertTrue(v.is_quiz_tail(call))
                self.assertIn('operator.missing', codes(PREFIX + call))
                self.assertIn('import.missing', codes(HEAD + call, 'course'))
        for label in ('Vollbildnotiz', 'FullscreenNote'):
            text = PREFIX
            for board in ('a', 'b'):
                note = '@%s(`%s`,`**$%s)$** **Zeichne** den Graphen.`)' % (label, board, board)
                text += part(note, '', f'@Rekonstruktion(`{board};2*x;0.1`)').replace(') \n', ')\n') + '\n'
            self.assertEqual([u.label for u in v.assessment_units(text, 1, 1)], ['a', 'b'])
            self.assertNotIn('operator.missing', codes(text))
            self.assertEqual(codes(text.replace('**Zeichne**', 'Hier', 1)).count('operator.missing'), 1)
            multiline = '@%s(`A`,```\n**$a)$** **Zeichne** den Graphen.\n```)' % label
            page = PREFIX + part(multiline, '', '@Rekonstruktion(`A;x;0.1`)').replace(') \n', ')\n')
            self.assertEqual([u.label for u in v.assessment_units(page, 1, 1)], ['a'])
            self.assertEqual(codes(page), [])
        for display in ('@Point(`B;A;1;2`)', '@PlotFunction(`B;f;x`)', '@Vollbildnotiz(`B`,`Text`)', '[[?]] @Explain'):
            self.assertFalse(v.has_quiz(display))

    def test_course_and_dynflex(self):
        body = part('**a)**', 'Nenne eine Zahl.') + '\n' + part('**b)**', 'Nenne eine Zahl.').replace('[[?]] @Explain\n', '')
        self.assertIn('task.explain', codes(HEAD + body, 'course'))
        flex = '<section class="dynFlex">\n\n<div class="flex-child">\n\nText\n\n</div>\n\n</section>\n'
        self.assertIn('import.missing', codes(HEAD + flex, 'course'))
        self.assertNotIn('import.missing', codes(HEAD + '```html\n' + flex + '```\n', 'course'))
        self.assertNotIn('import.missing', codes(PREFIX + flex))
        self.assertIn('placeholder', codes(HEAD + '## Aufgabe 1: Aufgabenplatzhalter\n', 'course'))

    def test_static_coordinate_is_a_separate_import(self):
        static = 'import: https://raw.githubusercontent.com/MINT-the-GAP/lia-coordinate/main/README.static.md'
        head = HEAD.replace('tags: Mathematik', static + '\n\ntags: Mathematik')
        board = '@Koordinatensystem(`id=A;statisch=1`)\n@Punkt(`A;P;1;2;fix`)\n'
        self.assertEqual(codes(head + board, 'course'), [])
        self.assertIn('import.coordinate-static', codes(head + board + '@DGS(`A`)', 'course'))
        self.assertIn('import.coordinate-static', codes(head + board.replace('statisch=1', 'border=0'), 'course'))
        self.assertIn('import.dependency', codes(head.replace('README.static.md', 'README.md') + board, 'course'))
        both = head.replace(static, static + '\n' + static.replace('README.static.md', 'README.md'))
        self.assertIn('import.provider-duplicate', codes(both + board, 'course'))
        template = (ROOT / 'assets/schullia-collection-template.md').read_text(encoding='utf-8')
        template = template.replace('lia-coordinate/main/README.md', 'lia-coordinate/main/README.static.md')
        self.assertIn('import.collection', codes(template, 'course', collection=True))

    def test_collection_contract(self):
        path = ROOT / 'assets/schullia-collection-template.md'
        text = re.sub(r'\{\{[^}]+\}\}', 'Test', path.read_text(encoding='utf-8'))
        imports = re.findall('^import: .*', text, re.M)
        self.assertEqual(len(imports), 16)
        self.assertEqual(codes(text, 'course', collection=True), [])
        for url in imports:
            self.assertIn('import.collection', codes(text.replace(url + '\n', ''), 'course', collection=True))
        self.assertIn('import.duplicate', codes(text.replace(imports[0], imports[0] + '\n' + imports[0]), 'course', collection=True))
        for early, late in [('algebrite', 'lia-canvas-ocr'), ('jsxgraph', 'lia-coordinate'), ('lia-freeze-v2', 'lia-mathpath')]:
            a, b = [next(u for u in imports if k in u.lower()) for k in (early, late)]
            swapped = text.replace(a, 'TMP').replace(b, a).replace('TMP', b)
            self.assertIn('import.order', codes(swapped, 'course', collection=True))
        self.assertIn('collection.profile', codes(text, 'weekly', collection=True))
        self.assertIn('collection.profile', codes(text, 'course', collection=True, reference_text=text))
        self.assertEqual(codes(HEAD + 'Text\n', 'course'), [])
        self.assertNotIn('import.collection', codes(HEAD + 'Text\n', 'course', reference_text=HEAD))

    def test_collection_arithmetic_and_explicit_native(self):
        template = (ROOT / 'assets/schullia-collection-template.md').read_text(encoding='utf-8')
        template = re.sub(r'\{\{[^}]+\}\}', 'Test', template)
        arithmetic = template.replace('# Test\n\nTest', '''# Addition

**Berechne** die Summe $4+1$.

[[ 5 ]] @canvas
@Algebrite.check(5)
[[?]] Zähle von vier aus einen Schritt weiter.
[[?]] @Explain
****************
$4+1=5$. Auf vier folgt fünf.
****************

@resetter

@ADetails(1=BE; Addition)''')
        self.assertIn('@canvas', arithmetic)
        self.assertEqual(codes(arithmetic, 'course', collection=True), [])
        self.assertIn('template.position.canvas', codes(arithmetic.replace('[[ 5 ]] @canvas', '@canvas [[ 5 ]]'), 'course'))
        self.assertIn('import.dependency', codes(re.sub('import: .*Algebrite.*\n', '', arithmetic), 'course'))
        native = HEAD + 'Wähle die größere Zahl aus.\n\n[[(5)|4]]\n****************\nFünf ist größer als vier.\n****************\n'
        self.assertEqual(codes(native, 'course'), [])
        self.assertEqual(codes(native, 'course', reference_text=native), [])
        self.assertIn('import.collection', codes(native, 'course', collection=True))
        self.assertEqual(codes(PREFIX + part('', 'Nenne den Nachfolger von 4.').lstrip()), [])
        loot = 'import: https://raw.githubusercontent.com/MINT-the-GAP/lia-loot/main/README.md\n'
        self.assertIn('import.collection-loot', codes(arithmetic.replace('tags:', loot + '\ntags:'), 'course', collection=True))

    def test_german_weekly_uses_its_own_profile(self):
        from test_validate_lia import VALID_WEEKLY
        text = VALID_WEEKLY.replace('Mathematik', 'Deutsch').replace('Klasse 7', 'Klasse 6')
        text = text[:text.index('## Aufgabe 1')] + '''## Aufgabe 1: Satzglieder

**Nenne** das Subjekt im Satz „Mia liest“.

[[ Mia ]]
[[?]] Wer liest?
****************
Mia liest. Das Subjekt ist „Mia“.
****************

@ADetails(1=BE; Satzglieder)

''' + text[text.index('## Letzte Station'):]
        # Without a verified Explain topic this case must stay visible.
        self.assertEqual(codes(text, 'weekly'), ['task.explain'])

    def test_manual_explain_is_separate_from_adaptive_hint(self):
        head = HEAD.replace('tags: Mathematik', 'import: https://raw.githubusercontent.com/MINT-the-GAP/lia-mathpath/refs/heads/master/README.md\n\ntags: Mathematik')
        self.assertEqual(codes(head + 'Bedienhilfe\n\n@Explain(Tutorial)\n', 'course'), [])
        self.assertIn('import.missing', codes(HEAD + '@Explain(Tutorial)\n', 'course'))
        self.assertIn('hint.explain-syntax', codes(head + '@Explain\n', 'course'))
        text = PREFIX + part('**a)**', 'Nenne den Nachfolger von 4.')
        self.assertIn('task.explain', codes(text.replace('[[?]] @Explain', '@Explain(Addition)')))

    def test_hidden_content_cannot_supply_a_chain(self):
        body = PREFIX + part('**a)**', 'Nenne eine Zahl.')
        for hidden in ('<!--\n{}\n-->', '```text\n{}\n```', '****************\n{}\n****************'):
            for marker, expected in [('[[?]] @Explain', 'task.explain'),
                                     ('@ADetails(1=BE; Grundrechenarten)', 'task.adetails')]:
                self.assertIn(expected, codes(body.replace(marker, hidden.format(marker))))
        self.assertNotIn('solution.missing', codes(body))
        fake = body.replace('****************\nNach vier kommt die fünf.\n****************',
                            '<!--\n****************\nRichtig.\n****************\n-->')
        self.assertIn('solution.missing', codes(fake))
        self.assertIn('operator.missing', codes(body.replace('Nenne', '`Nenne`')))
        self.assertNotIn('import.missing', codes(HEAD + '`@Rekonstruktion(...)`', 'course'))
        self.assertIn('task.explain', codes(body.replace('[[ 5 ]]\n[[?]] @Explain', '[[?]] @Explain\n[[ 5 ]]')))
        for literal in ('`[[ 4 ]]`', '`@ErzeugePunkt(...)`', '[[?]] @Explain'):
            self.assertFalse(v.has_quiz(literal))
        for marker in ('[(X)] Beispiel', '[->[_]]', '[[!]]'):
            self.assertTrue(v.has_quiz(marker))
            self.assertTrue(v.is_quiz_start(marker))
            self.assertTrue(v.is_quiz_tail(marker))
            self.assertFalse(v.detected_operator_ids(marker + '\nNenne eine Zahl.'))

    def test_weekly_rejects_an_empty_station(self):
        doc = dict(usage_context='task-content', document_kind='liascript', parse_warnings_json='[]',
                   source_id='ghrepo:mint-the-gap/wochenaufgabe', path='6/Deutsch/Lia6_02.md',
                   text='# Start\n## Aufgabe 1: Sätze\nNenne das Subjekt.\n[[ Mia ]]\n'
                        '## Aufgabe 2: Satzzeichen\n\n## Letzte Station: Selbsteinschätzung\n# Abgabe')
        self.assertIsNone(search.example_context(doc, 4, 'weekly'))
        self.assertIsNotNone(search.example_context(doc, 4, 'task'))
        self.assertIsNone(search.example_context(doc, 5, 'task'))

    def test_examples(self):
        examples = (ROOT / 'references/authoring-examples.md').read_text(encoding='utf-8')
        cases = re.findall(r'```markdown\n(.*?)```', examples, re.S)
        self.assertGreaterEqual(len(cases), 4)
        for text in cases:
            self.assertEqual(v.validate(text, 'task'), [], text[:70])
            self.assertNotRegex(text, r'@JSX\.|<script')
        draw, read, graphs, rectangle = cases[:4]
        self.assertEqual(draw.count('@ErzeugePunkt('), 3)
        self.assertEqual(draw.count('@Koordinatensystem('), 1)
        self.assertEqual(read.count('@Punkt('), 3)
        self.assertEqual(read.count('@Koordinatensystem('), 1)
        self.assertEqual(len(re.findall(r'\[\[ -?\d+ \]\]', read)), 6)
        self.assertNotIn('@ErzeugePunkt(', read)
        for macro in ('@DGS(', '@Vollbildnotiz(', '@Rekonstruktion('):
            self.assertEqual(graphs.count(macro), 3)
        self.assertRegex(rectangle, r'@GeometrieQuiz\([^\n]+Konstruktion\([^\n]+Flaeche\(')

    def test_examples_are_pages_not_series(self):
        doc = dict(usage_context='task-content', document_kind='liascript', parse_warnings_json='[]',
                   source_id='ghrepo:mint-the-gap/wochenaufgabe', path='5/Mathematik/Lia5_23.md',
                   text='# Start\n## Aufgabe 1: Zahl\n@Point(`B;A;1;2`)\nGib an.\n[[ 5 ]]\n'
                        '## Aufgabe 2: Aufgabenplatzhalter\n## Letzte Station: Selbsteinschätzung\n# Abgabe')
        self.assertIsNone(search.example_context(doc, 4, 'weekly'))
        self.assertEqual(search.example_context(doc, 4, 'task')[:2], (2, 5))
        self.assertIsNone(search.example_context(doc, 6, 'task'))
        doc['text'] = doc['text'].replace('Aufgabenplatzhalter', 'Addition\nBerechne.\n[[ 5 ]]')
        self.assertIsNone(search.example_context(doc, 4, 'weekly'))  # Empty submission page.
        doc['text'] += '\n@Abgabe\n@Auswertung(F12;Tab;Time)'
        self.assertIsNotNone(search.example_context(doc, 4, 'weekly'))
        self.assertIsNone(search.example_context(dict(doc, usage_context='definition'), 4, 'weekly'))
        self.assertIsNone(search.example_context(dict(doc, source_id='ghrepo:mint-the-gap/skill-schullia'), 4, 'weekly'))
        self.assertEqual(search.example_key('## Aufgabe 1: Terme I', {}), search.example_key('## Aufgabe 5: Terme II', {}))
        self.assertNotEqual(search.example_key('Punkte ablesen', {}), search.example_key('Punkte ziehen', {}))

    def test_filter_before_candidate_window(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE meta (key, value);
            INSERT INTO meta VALUES ('fts_available','0'),('parser_version','4');
            CREATE TABLE search_items (item_id, item_type, source_id, path, title, body, metadata);
            CREATE TABLE tasks (task_id, task_type);
        """)
        collection = 'ghrepo:mint-the-gap/aufgabensammlung'
        for i in range(110):
            db.execute("INSERT INTO search_items VALUES (?, 'task', ?, 'page', ?, '', '')",
                       (i, collection, str(i)))
            db.execute("INSERT INTO tasks VALUES (?, ?)", (i, 'text_input'))
        db.execute("INSERT INTO search_items VALUES (120,'task',?,'page','Ziel','','')", (collection,))
        db.execute("INSERT INTO tasks VALUES (120,'template_quiz')")
        args = search.parse_args(['search', '--examples', 'single', '--quiz-type', 'template_quiz', '--limit', '1'])
        self.assertIn(120, [row[0] for row in search.search_rows(db, args)])
        self.assertTrue(search.passes_structured_filters(dict(role='template_quiz'), args))

    def test_search_examples(self):
        args = search.parse_args(['search', '--examples', 'single', '--macro', 'Reconstruction'])
        self.assertEqual(args.examples, 'single')
        self.assertIn('RekonstruktionMitOptionen', search.macro_aliases(args.macro))
        self.assertNotIn('Vollbildnotiz', search.macro_aliases(args.macro))
        self.assertEqual(search.macro_role('ErzeugePunkt'), 'template_quiz')
        self.assertEqual(search.macro_role('PlotFunction'), 'display')
        self.assertNotEqual(search.macro_role('Point'), 'template_quiz')
        self.assertNotEqual(search.macro_role('Explain'), 'template_quiz')


if __name__ == '__main__':
    unittest.main()
