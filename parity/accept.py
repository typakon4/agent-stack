"""Run only after review, from inside the isolated synthetic trial checkout."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from normalize import normalize
from unique import unique

values = [' A\tB ', 'A B', 'a\n B', '   ', '']
normalized = [normalize(v) for v in values]
if normalized != ['A B', 'A B', 'a B', '', ''] or normalize('') != '':
    raise SystemExit('normalization failed')
if unique(normalized) != ['A B', 'a B', ''] or unique([]) != []:
    raise SystemExit('deduplication failed')
if normalized != ['A B', 'A B', 'a B', '', '']:
    raise SystemExit('input mutated')
print('combined oracle passed')
