"""Offline regressions for the public authoring audit."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import validate_lia as v
import search_knowledge as search
from test_authoring import HEAD, PREFIX, part

TOPICS = frozenset({'gleichung', 'tutorial', 'addition', 'großen'})
TEXT = PREFIX + part('**a)**', 'Nenne den Nachfolger von 4.').replace('Grundrechenarten', 'Addition')
GAP = TEXT.replace('Addition', 'Nachfolger').replace('[[?]] @Explain', '[[?]] Zähle vom Ausgangswert einen Schritt weiter.')
BOARD = r"""@CoordinateSystem(`id=A;xmin=0;xmax=4`)
@DGS(`A;tools=[910;920;930]`)
@Rekonstruktion(`A;x+1;0.1`)
"""


def check(text, gaps=(), profile='task', **kwargs):
    if gaps:
        text = text.replace('@ADetails(1=BE; Nachfolger)', '@ADetails(1=BE; Nachfolger)\n\n<!-- explain-gap: ' + gaps[0] + ' -->')
    return {i.code: i.severity for i in v.validate(text, profile, topics=TOPICS, **kwargs)}


class Audit(unittest.TestCase):
    def test_planned_drawing_requires_a_pen_and_a_check_on_the_same_board(self):
        def planned(text):
            part = {'response': 'drawing', 'action': 'Ableitungsgraph zeichnen',
                    'lines': [1, len(text.splitlines())]}
            return {i.code for i in v.validate_planned_responses(text, [part])}

        self.assertEqual(planned(BOARD), set())
        self.assertIn('plan.drawing', planned('Lies zwei Werte ab.\n\n[[ 2 ]]\n[[ 4 ]]'))
        self.assertIn('plan.drawing', planned(BOARD.replace('910;', '')))
        self.assertIn('plan.drawing', planned(BOARD.replace('@DGS(`A', '@DGS(`B')))
        self.assertIn('plan.drawing', planned('********\n' + BOARD + '********'))
        self.assertIn('plan.choice', planned(BOARD + '\n[[X]] Alternative'))

    def test_planned_open_and_ocr_responses_cannot_be_substituted(self):
        def planned(text, response):
            part = {'response': response, 'action': 'Bearbeite die Aufgabe',
                    'lines': [1, len(text.splitlines())]}
            return {i.code for i in v.validate_planned_responses(text, [part])}

        llm = '[[Begründung]]\n```text @LLMQuiz(0.66,`Begründe`)\nText\n```'
        self.assertEqual(planned(llm, 'reasoning'), set())
        self.assertIn('plan.reasoning', planned(llm.split('\n', 1)[1], 'reasoning'))
        self.assertIn('plan.reasoning', planned('[[X]] Schon formuliert', 'reasoning'))
        self.assertIn('plan.choice', planned('[[X]] Schon formuliert', 'reasoning'))
        self.assertEqual(planned('@BerechneOCR(`2x=4`,`aufgabe=gleichung`)', 'ocr-work'), set())
        self.assertIn('plan.ocr', planned('[[ 2 ]]', 'ocr-work'))
        self.assertIn('plan.choice', planned('[[ a | (b) ]]', 'other'))

    def test_authoring_plan_checks_pinned_sources_and_original_tasks(self):
        import hashlib
        import json
        import sqlite3
        from contextlib import closing
        from authoring_plan import load_plan

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'references').mkdir()
            (root / 'references' / 'detail.md').touch()
            coordinate = 'ghrepo:mint-the-gap/lia-coordinate'
            readme = b'Use @Rekonstruktion in the drawing task.\n'
            digest = hashlib.sha256(readme).hexdigest()
            (root / 'references' / 'template-catalog.json').write_text(json.dumps({'templates': [{
                'source_id': coordinate, 'reviewed_revision': 'template-rev',
                'readme_sha256': digest, 'reference': 'detail.md',
            }]}), encoding='utf-8')
            (root / 'template.md').write_bytes(readme)
            template = {'source_id': coordinate, 'path': 'README.md', 'revision': 'template-rev',
                        'line': 1, 'quote': '@Rekonstruktion'}
            originals = []
            with closing(sqlite3.connect(root / 'index.sqlite')) as db, db:
                db.execute('CREATE TABLE documents(document_id, source_id, path, revision_sha, '
                           'local_relpath, encoding, usage_context, content_sha256)')
                db.execute('CREATE TABLE tasks(task_id, document_id, start_line, end_line, usage_context)')
                db.execute('INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                           ('readme', coordinate, 'README.md', 'template-rev',
                            'template.md', 'utf-8', 'documentation', digest))
                for index in range(3):
                    name = f'example-{index}.md'
                    raw = b'Zeichne den gesamten Ableitungsgraphen.\n'
                    (root / name).write_bytes(raw)
                    db.execute('INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                               (name, 'public', name, 'original-rev', name, 'utf-8',
                                'task-content', hashlib.sha256(raw).hexdigest()))
                    db.execute('INSERT INTO tasks VALUES (?, ?, 1, 1, ?)',
                               (name, name, 'task-content'))
                    originals.append({'source_id': 'public', 'path': name, 'revision': 'original-rev',
                                      'line': 1, 'quote': 'Zeichne den gesamten Ableitungsgraphen.'})
            parts = [{'response': 'drawing', 'action': 'Zeichne f′', 'original': 1,
                      'transfer': 'Kurve mit dem Stift auf einer neuen Aufgabe rekonstruieren',
                      'templates': [coordinate]}]
            plan = {'originals': originals, 'templates': [template], 'parts': parts}
            path = root / 'plan.json'
            with patch('authoring_plan.ROOT', root):
                path.write_text(json.dumps(plan), encoding='utf-8')
                self.assertEqual(load_plan(path, root), parts)
                path.write_text(json.dumps(dict(plan, originals=[originals[0]] * 3)), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'drei verschiedene'):
                    load_plan(path, root)
                path.write_text(json.dumps(plan), encoding='utf-8')
                (root / 'template.md').write_bytes(readme.replace(b'Use', b'Had'))
                with self.assertRaisesRegex(ValueError, 'Originaldatei'):
                    load_plan(path, root)

    def test_ocr_equations(self):
        for term in ('7x-9=3x+19', '0.5x+1=5', 'x^2-5x+4=0', '-x+1=2'):
            self.assertTrue(v.known_template_solution(f'@BerechneOCR(`{term}`,`aufgabe=gleichung;zeilenrueckmeldung=1`)'))
        for term in ('3x^4-x-10=0', 'x+y=12', 'x/0=7','x+','=8','2x-5=3=2'):
            self.assertFalse(v.known_template_solution(f'@BerechneOCR(`{term}`,`aufgabe=gleichung`)'))

    def test_operator_at_macro_location(self):
        import sqlite3
        db = sqlite3.connect(':memory:')
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE tasks(document_id, start_line, end_line, operator_detected_json, operator_declared_json, quiz_types_json);
            INSERT INTO tasks VALUES ('a',2,5,'["ziehen"]','[]','[]'),('a',6,11,'["lesen"]','[]','[]');
        """)
        hit = dict(document_id='a', start_line=3, role='template_quiz')
        args = search.parse_args(['search', '--macro', 'ErzeugePunkt','--operator','ziehen'])
        self.assertTrue(search.passes_structured_filters(search.macro_context(db, hit), args))
        self.assertFalse(search.passes_structured_filters(search.macro_context(db, dict(hit,start_line=7)), args))
        self.assertNotIn('operator_detected', hit)

    def test_missing_dependencies(self):
        for call in ('@Schar(`f;x;mx+n;A`)', '@tooltip(on)', '@ResetterReconstruction(`A;x;0.1`)'):
            with self.subTest(call=call):
                self.assertIn('import.missing', check(HEAD + call, profile='course'))
        self.assertTrue(v.has_quiz('@KachelgruppenCheck(teil)'))
        self.assertIn('coordinate.interaction', check(PREFIX + BOARD.replace('@DGS(`A;tools=[910;920;930]`)', '')))
        self.assertNotIn('coordinate.interaction', check(PREFIX + BOARD.replace('@DGS(`A;tools=[910;920;930]`)', '@Schar(`f;x;mx+n;A`)')))

    def test_evidence_and_unrelated_escapes(self):
        self.assertIn('explain.gap-hint', check(GAP.replace('Zähle vom Ausgangswert einen Schritt weiter.', '...'), ('Nachfolger',)))
        self.assertIn('explain.generic-topic', check(TEXT.replace('Addition','Tutorial').replace('Nenne den Nachfolger von 4.',
            'Lies das Tutorial. **Nenne** das Subjekt in „Ida geht“.')))
        self.assertIn('quiz.order', check(TEXT.replace('@ADetails(1=BE; Addition)\n','').replace('[[ 5 ]]', '@ADetails(1=BE; Addition)\n\n[[ 5 ]]')))
        self.assertIn('assessment.chain', check(TEXT + '\nNenne eine Zahl.\n\n[[ 4 ]]\n'))
        self.assertNotIn('assessment.chain', check(TEXT.replace('[[ 5 ]]','[[ 4 ]] und [[ 5 ]]')))

    def test_route_and_single_contract(self):
        root = Path(__file__).resolve().parents[1]
        skill = (root / 'SKILL.md').read_text('utf8')
        rules = (root / 'references/authoring-contract.md').read_text('utf8')
        for token in ('explain_catalog.py', 'explain-gap:', '--language-only', '--compact'):
            self.assertIn(token, skill)
        for token in ('explain-gap:', 'Kataloglücke', 'vollständige Musterlösung', 'review'):
            self.assertIn(token, rules)
        for document in ('authoring-style', 'authoring-acceptance'):
            self.assertIn('Kataloglücke', (root / f'references/{document}.md').read_text('utf8'))
        options = (root / 'references/template-options.md').read_text('utf8')
        for token in ('zweiten korrekten', 'KachelgruppenCheck', 'Lernpfad'):
            self.assertIn(token, options)

    def test_no_hidden_or_split_fallback(self):
        false_hint = GAP.replace('Zähle vom Ausgangswert einen Schritt weiter.', 'Sieh genau hin.')
        self.assertIn('explain.gap-hint', check(false_hint, ('Nachfolger',)))
        hidden = GAP.replace('[[ 5 ]]', '[[ 5 ]]\n[[?]] @Explain(NichtBelegt)')
        self.assertIn('explain.manual', check(hidden, ('Nachfolger',)))
        self.assertIn('explain.gap-invalid', check(hidden, ('Nachfolger',)))
        self.assertNotIn('explain.generic-topic', check(TEXT.replace('Addition','Tutorial').replace(
            'Nenne den Nachfolger von 4.', 'Nenne die LiaScript-Taste für die Kursbedienung im Tutorial zu Satzgliedern.')))
        self.assertIn('explain.gap-hint', check(GAP.replace('[[?]] Zähle', '[[?]] `Zähle').replace('weiter.', 'weiter.`'), ('Nachfolger',)))

    def test_missing_and_incomplete_board(self):
        self.assertIn('coordinate.target', check(PREFIX + BOARD.replace('0.1', '-0.1')))
        self.assertIn('coordinate.point', check(PREFIX + BOARD + '@ErzeugePunkt(`A;P;4`)'))
        self.assertIn('coordinate.unknown-id', check(HEAD + BOARD + '@Point(`B;P;4;3;fix`)', profile='course'))
        self.assertIn('coordinate.fullscreen', check(PREFIX + BOARD + '@Vollbildnotiz(`A`,``)'))
        self.assertEqual(check(HEAD + BOARD + '@DGS(`B`)', profile='course')['coordinate.unknown-id'], 'error')

    def test_import_identity(self):
        template = (Path(__file__).resolve().parents[1] / 'assets/schullia-collection-template.md').read_text('utf8')
        for wrong in ('other/lia-coordinate/main/README.md', 'MINT-the-GAP/lia-coordinate/main/other.md'):
            amended = template.replace('MINT-the-GAP/lia-coordinate/main/README.md', wrong)
            self.assertIn('import.collection-source', check(amended, profile='course', collection=True))
        self.assertNotIn('import.collection-source', check(template, profile='course', collection=True))

    def test_tutorial_as_only_catalog_match(self):
        for tags in ('Satzglieder, Tutorial', 'Tutorial, Massenbestimmung', 'Umstellprobe, Tutorial'):
            text = TEXT.replace('Addition', tags).replace('Nenne den Nachfolger von 4.',
                'Öffne in LiaScript den Regler. Nenne das Subjekt der Hilfekarte.')
            with self.subTest(tags=tags):
                self.assertEqual(check(text)['explain.tutorial-conflict'], 'warning')
        actual = TEXT.replace('Addition', 'Tutorial, Kursbedienung').replace('Nenne den Nachfolger von 4.',
            'Nenne den Schalter für die Kursbedienung in LiaScript.')
        self.assertNotIn('explain.tutorial-conflict', check(actual))

    def test_reset_requires_documented_reconstruction(self):
        for name in ('Reconstruction','Rekonstruktion','ReconstructionWithOptions','RekonstruktionMitOptionen'):
            text = PREFIX + BOARD.replace('Rekonstruktion', name)
            with self.subTest(name=name):
                self.assertNotIn('reset.reconstruction', check(text))
                self.assertEqual(check(text + '\n@resetter\n')['reset.reconstruction'], 'error')
                self.assertNotIn('reset.reconstruction', check(text + '\n[[ 5 ]]\n\n@resetter\n'))
        for name in ('ResetterReconstruction', 'ResetterRekonstruktion'):
            text = PREFIX + BOARD.replace('Rekonstruktion', name)
            with self.subTest(name=name):
                self.assertTrue(v.has_quiz(text))
                self.assertIn('reset.required', check(text))
                self.assertNotIn('reset.required', check(text + '\n@resetter\n'))
                self.assertNotIn('reset.reconstruction', check(text + '\n@resetter\n'))
                self.assertIn('reset.required', check(text + '\n[[ 5 ]]\n\n@resetter\n'))
                self.assertIn('operator.missing', check(text + '\n@resetter\n'))

    def test_syntax_evidence_revision(self):
        import json
        import re
        root = Path(__file__).resolve().parents[1]
        links = set()
        for name in ('authoring-contract.md', 'liascript-basics.md'):
            source = (root / 'references' / name).read_text('utf8')
            cited = set(re.findall(r'LiaScript/docs/blob/([0-9a-f]{40})/README\.md#L\d+', source))
            self.assertEqual(len(cited), 1)
            links.update(cited)
        self.assertEqual(len(links), 1)
        snapshots = list((root / 'corpus/sources').glob('ghfile-liascript-docs-*/source.json'))
        if not snapshots:
            self.skipTest('No synchronized LiaScript documentation')
        self.assertEqual(len(snapshots), 1)
        source = json.loads(snapshots[0].read_text('utf8'))
        self.assertEqual(links, {source['revision_sha']},
                         'Review the cited syntax sections before updating the evidence revision.')

    def test_known(self):
        for args in ('1=BE;Größen, Abstand', '`points=1,5|2;tags=Größen, Zahl`',
                     '`Punkte: 2;Addition`', '0=BE;addition', '1; Addition'):
            with self.subTest(args=args):
                self.assertEqual(check(TEXT.replace('1=BE; Addition', args)), {})
        self.assertIn('explain.topic', check(TEXT.replace('Addition', 'Zahl')))
        self.assertIn('explain.manual', check(TEXT + '\n@Explain(Nirgends)\n'))
        self.assertIn('assessment.points', check(TEXT.replace('1=BE', '-1=BE')))
        self.assertIn('assessment.tags', check(TEXT.replace('; Addition', '')))

    def test_confirmed_exception_only(self):
        self.assertIn('task.explain', check(GAP))
        self.assertIn('task.explain', check(GAP, ('anderes',)))
        self.assertEqual(check(GAP, ('Nachfolger',)), {'explain.gap': 'review'})
        self.assertIn('task.explain', check(GAP.replace('Nachfolger)', 'Nachfolger, Addition)'), ('Nachfolger',)))
        self.assertIn('task.explain', check(GAP.replace('Nachfolger)', 'Addition)'), ('Addition',)))
        self.assertIn('explain.gap-hint', check(GAP.replace('Zähle vom Ausgangswert einen Schritt weiter.', 'Tipp.'), ('Nachfolger',)))
        self.assertIn('solution.missing', check(GAP.split('*****')[0] + '\n@ADetails(1=BE; Nachfolger)\n', ('Nachfolger',)))
        self.assertIn('explain.topic', check(TEXT.replace('Addition', 'Nachfolger'), ('Nachfolger',)))

    def test_each_part_independent(self):
        text = GAP + '\n' + TEXT.removeprefix(PREFIX).replace('a)', 'b)').replace('[[?]] @Explain\n', '')
        self.assertIn('task.explain', check(text, ('Nachfolger',)))
        self.assertIn('quiz.order', check(TEXT.replace('[[?]] @Explain\n', '').replace('\n@resetter', '[[?]] @Explain\n\n@resetter')))
        self.assertIn('reset.duplicate', check(TEXT.replace('@resetter', '@resetter\n\n@resetter')))

    def test_tutorial_not_a_hint_or_tag_escape(self):
        fake = TEXT.replace('Addition','Tutorial').replace('[[?]]', '[[?]] Lies das LiaScript-Tutorial.\n[[?]]')
        self.assertIn('explain.generic-topic', check(fake))
        real = TEXT.replace('Addition', 'Tutorial').replace('den Nachfolger von 4','die Taste für die LiaScript-Kursbedienung')
        self.assertNotIn('explain.generic-topic', check(real))
        self.assertIn('explain.tutorial-review', check(real))

    def test_board_identity_scope(self):
        base = PREFIX + BOARD
        self.assertIn('coordinate.duplicate-id', check(base + BOARD))
        self.assertIn('coordinate.unknown-id', check(HEAD + BOARD.replace('A;x+', 'B;x+'), profile='course'))
        self.assertNotIn('coordinate.duplicate-id', check(base + '\n## Aufgabe 2: Weiter\n\n' + BOARD))
        self.assertNotIn('coordinate.duplicate-id', check(base + '\n```text\n' + BOARD + '```\n'))
        self.assertIn('coordinate.target', check(base.replace(';0.1', ';')))
        self.assertIn('coordinate.tools', check(base.replace('910;', '')))
        self.assertEqual(check(base)['coordinate.fullscreen'], 'review')
        self.assertNotIn('coordinate.fullscreen', check(base + '@FullscreenNote(`A`,`Zeichne den Graphen.`)\n'))
        self.assertIn('reset.board', check(base + '\n@resetter\n\n@Reconstruction(`A;x;0.1`)\n\n@resetter\n'))

    def test_preferences_do_not_block(self):
        self.assertEqual(check(HEAD + TEXT, profile='course', collection=True)['style.label'], 'review')
        self.assertNotIn('style.label', check(TEXT))
        self.assertEqual(check(TEXT.replace('@resetter\n\n',''))['reset.review'], 'review')
        self.assertNotIn('import.complete-core', check(HEAD, profile='course'))
        self.assertIn('import.complete-core', check(HEAD.replace('lia-board-mode/', 'lia-board-mode-other/'), profile='course'))
        self.assertIn('import.complete-core', check(HEAD.replace('lia-board-mode/', 'wrong/?v=lia-board-mode/'), profile='course'))

    def test_pinned_catalog(self):
        from explain_catalog import parse_topics, key, load_topics
        self.assertEqual(key('  GRÖẞEN '), 'großen')
        sample = '| Größen | https://example.org/k | \n| Thema | Link |\n| Test | |\n| Text | javascript:void(0) |'
        self.assertEqual(parse_topics(sample), {'großen'})
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                load_topics(Path(d))

    def test_language_only_requires_identical_interaction(self):
        src = HEAD + 'Wähle die größere Zahl aus.\n\n[[(4)|3]]\n'
        dst = src.replace('größere Zahl', 'größere der beiden Zahlen')
        self.assertIn('solution.missing', check(dst, profile='course', reference_text=src))
        opts = dict(profile='course', reference_text=src, language_only=True)
        self.assertEqual(check(dst, **opts), {'shell.inherited': 'review'})
        self.assertIn('shell.interaction', check(dst.replace('(4)', '(3)'), **opts))
        self.assertIn('shell.interaction', check(dst.replace('Zahlen', '$x$'), **opts))

    def test_short_result_keeps_proof(self):
        args = search.parse_args(['search','--examples','single','--compact','--json'])
        self.assertTrue(args.compact)
        doc = {'revision_sha':'rev','source_id':'source','path':'file','web_url':'url','raw_url':'raw'}
        source = {'source_id':'source','collection':'set','state':'current','owner':'org','repo':'r','configured_ref':'main'}
        from unittest.mock import Mock
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = source
        with patch.object(search, 'document_for_item', side_effect=AssertionError):
            result = search.provenance(conn, 'task', 'x', document=doc)
        self.assertEqual(result['resolved_revision'], 'rev')
        details = {'context':{'heading':'h'}, 'start_line':2,'raw_text':'z'*1000,'end_line':4}
        self.assertEqual(search.compact_details(details), {'context':{'heading':'h'},'start_line':2,'end_line':4})


if __name__ == '__main__':
    unittest.main()
