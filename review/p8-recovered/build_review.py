"""Reproduce the exact reviewed P8 candidate offline; never deploy or mark LIVE."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

# Every executable, import, manifest and initial fixture is pinned before execution.
SOURCES = {
    'review/freejsonl-candidate.html': 'd3637922e48c2d3ff260be1cfe623a57716eabf5',
    'review/p8-recovered/prepare_freejsonl_brand.mjs': '4b19a01260786022a4bf9bd01492f11050d53e18',
    'review/p8-recovered/brand.mjs': '2ccccbb26cc9309456920cc2ff24c75e5394c0ef',
    'review/p8-recovered/review/freejsonl-brand.json': '6c37171fca7e6fa8817c7cadb397306ff1cc8069',
    'review/p8-recovered/prepare_freejsonl_output_copy.mjs': 'a80c826e54314530741ce965715db71c395b10c2',
    'review/p8-recovered/prepare_freejsonl_bounded_errors.mjs': '9179e0c8da1caa1d1ad5de3bd77640e0c5861f2b',
    'review/p8-recovered/prepare_freejsonl_visual.py': 'e2135f50919ef70d85ea42aa4632c4447ea1958f',
}
STAGES = (
    ('node', 'prepare_freejsonl_brand.mjs', 'd39ee489b2fb26e31b055f49ad6500f0a66be885'),
    ('node', 'prepare_freejsonl_output_copy.mjs', 'f3bcdc01c0c38e634dd71872319cc2769b3b6679'),
    ('node', 'prepare_freejsonl_bounded_errors.mjs', '797fdb9369d74ee6ccc84b5eb33af8daa8964bdb'),
    ('python', 'prepare_freejsonl_visual.py', '94af87746e4dbb9df9d7e2f9560d027730808e9f'),
)


def blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


def build(root, output):
    output = Path(output).absolute()
    if os.path.lexists(output):
        raise FileExistsError(f'Refusing existing output: {output}')
    if not output.parent.is_dir():
        raise ValueError('Output parent must already exist')
    node = shutil.which('node')
    if not node:
        raise RuntimeError('Existing Node.js 20+ required; no installation attempted')
    # Snapshot verified bytes into an isolated staging directory. Never execute
    # directly from the checkout or write partial output on a failed stage.
    env = dict(os.environ)
    env.pop('NODE_OPTIONS', None)
    env.pop('NODE_PATH', None)
    with tempfile.TemporaryDirectory(prefix='.p8-review-', dir=output.parent) as tmp:
        stage = Path(tmp)
        for relative, expected in SOURCES.items():
            raw = (root / relative).read_bytes()
            if blob(raw) != expected:
                raise ValueError(f'Source blob mismatch: {relative}')
            dest = stage / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        previous = stage / 'review/freejsonl-candidate.html'
        for i, (runtime, script, expected) in enumerate(STAGES, 1):
            target = stage / f'stage-{i}.html'
            cmd = [node] if runtime == 'node' else [sys.executable, '-I']
            subprocess.run(cmd + [str(stage / 'review/p8-recovered' / script),
                                  str(previous), str(target)], cwd=stage, env=env,
                           check=True, timeout=60)
            if blob(target.read_bytes()) != expected:
                raise ValueError(f'Stage {i} blob mismatch')
            print(f'Verified stage {i}: {expected}', flush=True)
            previous = target
        # Atomic no-clobber publication of the local file only (same filesystem).
        os.link(previous, output)
    print(f'REVIEW ONLY, NOT DEPLOYED. Git blob: {STAGES[-1][2]}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: build_review.py <new-output.html>')
    try:
        build(Path(__file__).resolve().parents[2], sys.argv[1])
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        raise SystemExit(f'BLOCKED: {error}') from None
