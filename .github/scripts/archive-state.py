#!/usr/bin/env python3
"""Print the state of the TemplateFlow Archive as JSON, for the website.

The website (templateflow/www.templateflow.org) uses it to show when each template
last changed, and committing it there triggers a rebuild of the template gallery.

Usage: archive-state.py [<superdataset>]  (installed tpl-* subdatasets are read)
"""

import json
import subprocess
import sys
from pathlib import Path


def last_commit(path: Path) -> dict[str, str]:
    out = subprocess.run(
        ['git', '-C', str(path), 'log', '-1', '--format=%H %cI'],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return {'commit': out[0], 'date': out[1]}


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    state = {'superdataset': last_commit(root), 'templates': {}}
    for tpl in sorted(root.glob('tpl-*')):
        if (tpl / '.git').exists():
            state['templates'][tpl.name] = last_commit(tpl)
    print(json.dumps(state, indent=1))


if __name__ == '__main__':
    main()
