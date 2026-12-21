"""Public authored calls shared by search and validation. Never expand a macro."""
import re

COORDINATE_QUIZZES = (
    ('ConstructionQuiz3D', 'Konstruktionsquiz3D', 'CombinedConstructionQuiz3D', 'KombiniertesKonstruktionsquiz3D'),
    ('CreatePoint', 'ErzeugePunkt'),
    ('Reconstruction', 'Rekonstruktion', 'ReconstructionWithOptions', 'RekonstruktionMitOptionen'),
    ('PointOnGraph', 'PunktGraph', 'PointOnGraphWithOptions', 'PunktGraphMitOptionen'),
    ('PointsOnGraph', 'PunkteAufGraph', 'PointsOnGraphWithOptions', 'PunkteAufGraphMitOptionen'),
    ('KoordQuiz', 'GeometrieQuiz', 'CoordinateQuiz', 'GeometryQuiz'),
    ('KonstruktionQuiz', 'ConstructionQuiz'),
    ('FlaecheQuiz', 'AreaQuiz'), ('UmfangQuiz', 'PerimeterQuiz'),
)
# Public subset exported by lia-coordinate/README.static.md.
STATIC_DISPLAY = (
    ('CoordinateSystem', 'Koordinatensystem'), ('AxisLabel', 'AchsenBeschriftung'),
    ('Point', 'Punkt'), ('PlotFunction', 'PlotFunktion'), ('CoordText', 'KoordText'),
    ('Strecke', 'distance'), ('Line', 'Gerade'), ('Ray', 'Strahl'), ('Arc', 'Bogen'),
    ('Vector', 'Vektor'), ('Circle', 'Kreis'), ('Area', 'Flaeche'), ('angle', 'Winkel'),
    ('Perpendicular', 'Orthogonale'), ('Parallel', 'Parallele'), ('Midpoint', 'Mittelpunkt'),
    ('CircularSector', 'Sector', 'Kreissektor'), ('CircleSegment', 'CircularSegment', 'Kreissegment'),
)
STATIC_COORDINATE = {name for group in STATIC_DISPLAY for name in group}
COORDINATE_DISPLAY = STATIC_DISPLAY + (
    ('Point3D', 'Punkt3D'), ('Vollbildnotiz', 'FullscreenNote'), ('DGS',), ('Schar',),
    ('Regression', 'Regession', 'PlotZeichnen'), ('Table', 'Tabelle'), ('PlotInput', 'PlotEingabeLatex'),
)
ALIASES = {name.casefold(): group for group in COORDINATE_QUIZZES + COORDINATE_DISPLAY for name in group}
COORDINATE = {name for group in COORDINATE_QUIZZES + COORDINATE_DISPLAY for name in group}
QUIZ_NAMES = {name for group in COORDINATE_QUIZZES for name in group} | {
    'BerechneOCR', 'LLMQuiz', 'LLMQuiz.question', 'TextmarkerQuiz', 'Kachelfolge', 'KachelfolgeN',
    'orthography', 'orthographytext', 'diktat', 'PentominoQuiz', 'PentominoDockQuiz',
    'PentominoDockQuizN', 'PentominoDockQuizAuswahl', 'PentominoDockQuizAuswahlN', 'PentominoQuizN',
    'circleQuiz', 'circleQuizC', 'rectQuiz', 'rectQuizC', 'liaQuiz', 'liaQuizC',
    'spreadsheet.quiz',
}
QUIZ_RE = re.compile(r'@(?:' + '|'.join(map(re.escape, sorted(QUIZ_NAMES))) + r')(?![\w.])')
NOTE_RE = re.compile(
    r'@(?:Vollbildnotiz|FullscreenNote)\(\s*`?[^,\n]+,\s*(?P<quote>```|`)'
    r'(?P<body>.*?)(?P=quote)\s*\)', re.DOTALL
)


def macro_aliases(name: str) -> tuple[str, ...]:
    name = name.lstrip('@')
    return ALIASES.get(name.casefold(), (name,))


def macro_role(name: str) -> str:
    name = name.lstrip('@')
    if name in QUIZ_NAMES:
        return 'template_quiz'
    if name in COORDINATE or name in {'spreadsheet', 'spreadsheet.quiz.table', 'calculator', 'calculator.with'}:
        return 'display'
    if name == 'Explain':
        return 'hint'
    return 'other'
