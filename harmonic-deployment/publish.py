"""Publish the harmonic instrument via the configured gurtiamy SSH alias."""
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

SLUG = 'harmonic-observatory'
URL = '/observatories/' + SLUG + '/'
APP = URL.strip('/') + '/index.html'
LIB = 'library/observatories/index.html'
DIRECTORY = 'observatories/index.html'
REG = 'observatories/registry.json'
TITLE = 'Harmonic Observatory'
PREVIOUS_SHAS = {'8c79145ec37b4e4e021c319dea01971421b139811be5a5d0025393ac0ef00b0a', '67f942387030c02e7f4eb3243f810ac5d6abfcfa47057f8fd7ea3e8f24d6ba69', '9b6678eacce25be9961a4bbbd2111e3fafebcbbae67d3879c269015abebb9f14'}


def insert(text, anchor, snippet):
    if snippet in text:
        return text
    if URL in text or text.count(anchor) != 1:
        raise ValueError('Review existing catalog before inserting the harmonic entry')
    return text.replace(anchor, anchor + snippet, 1)


def install(root, html):
    registry = json.loads((root / REG).read_bytes())
    row = dict(id=SLUG, title=TITLE, entrypoint=SLUG+'/index.html',
               url='https://aletheos.ai'+URL, artifact_sha256=hashlib.sha256(html).hexdigest(),
               research_program='Harmonic transport', mathematical_organism='12 × 12 pitch–contact torus',
               proof_status='unclassified', physical_interpretation_status='unclassified',
               provenance=[], dependencies=[], certification=None)
    matches = [r for r in registry['instruments'] if r['id'] == SLUG]
    if len(matches) == 1 and matches[0]['artifact_sha256'] in PREVIOUS_SHAS:
        matches[0]['artifact_sha256'] = row['artifact_sha256']
    if matches and matches[0].get('artifact_sha256') != row['artifact_sha256'] or len(matches) > 1:
        raise ValueError('Conflicting harmonic registry record')
    if not matches:
        registry['instruments'].append(row)
        registry['generated_at_utc'] = RELEASE_DATE
    directory = insert((root / DIRECTORY).read_text(), '<div class="grid">',
                       f'<a class="card" href="{URL}"><strong>{TITLE}</strong><span class="sub">Pitch torus and UFT4‑Ω field</span></a>')
    directory = directory.replace('Fourteen deployed instrument entry points.', 'Browse the deployed instruments.')
    library = insert((root / LIB).read_text(), '<section><h2>Graphs and transport</h2><dl>',
                     f'<dt><a class="title" href="{URL}">{TITLE}</a></dt><dd>Hear two voices meet halfway around the circle of fifths and inspect the UFT4‑Ω field on their torus.</dd>')
    target = root / APP
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() not in PREVIOUS_SHAS | {row['artifact_sha256']}:
        raise ValueError('An existing harmonic instrument differs from this release')
    updates = [(APP,html), (REG,(json.dumps(registry,ensure_ascii=False,indent=2)+'\n').encode()),
               (DIRECTORY,directory.encode()), (LIB,library.encode())]
    for name, data in updates:
        path = root / name
        if path.exists() and path.read_bytes() == data:
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
            stream.write(data)
            os.fchmod(stream.fileno(),path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(stream.name,path)


RELEASE_DATE = '2026-11-30T00:00:00Z'
if __name__ == '__main__':
    if sys.argv[1:] == ['--install']:
        with (Path.home()/'.harmonic-release.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            install(Path.home()/'www',base64.b64decode(sys.stdin.buffer.read(),validate=True))
    else:
        root = Path(__file__).resolve().parents[1]/'public_html'
        source = Path(__file__).read_text()
        subprocess.run(['ssh','-T','gurtiamy','python3 -c '+shlex.quote(source)+' --install'],
                       input=base64.b64encode((root/APP).read_bytes()), check=True)
