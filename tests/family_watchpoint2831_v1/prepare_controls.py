"""Stage controls into a new Linux x86-64 directory and run both complete suites."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    assert platform.system() == 'Linux' and platform.machine() == 'x86_64'
    out = args.output.absolute(); out.mkdir(parents=True, exist_ok=False)
    repo = args.repository.resolve()
    paths = {n: repo / 'tests/family_watchpoint2831_v1' / n for n in
             ('probe.c', 'run_controls.py', 'launch_controls.py', 'run_consumer_controls.py')}
    for local, name in [('watchpoint.py', 'family_watchpoint.py'), ('family_observation.py', 'family_observation.py')]:
        paths[local] = repo / 'tools/current_runtime/successor_image16_v1' / name
    original = {n: p.read_bytes() for n, p in paths.items()}
    for n, raw in original.items(): (out / n).write_bytes(raw)
    source = '#include <stddef.h>\n#include <stdio.h>\n#include <sys/user.h>\nint main(void) { printf("%zu %zu %zu\\n", offsetof(struct user,u_debugreg), sizeof(((struct user *)0)->u_debugreg[0]), sizeof(struct user)); return 0; }\n'
    (out / 'offset.c').write_text(source)
    def run(argv, label):
        p = subprocess.run(argv, cwd=out, capture_output=True, timeout=240)
        (out / (label + '.stdout')).write_bytes(p.stdout)
        (out / (label + '.stderr')).write_bytes(p.stderr)
        (out / (label + '.terminal.json')).write_text(json.dumps(dict(argv=argv, exit_code=p.returncode,
            stdout_bytes=len(p.stdout), stderr_bytes=len(p.stderr), stdout_EOF=True, stderr_EOF=True,
            stdout_sha256=hashlib.sha256(p.stdout).hexdigest(), stderr_sha256=hashlib.sha256(p.stderr).hexdigest()),
            indent=2, sort_keys=True) + '\n')
        assert p.returncode == 0, (label, p.stderr)
        return p.stdout
    run(['/usr/bin/cc', '-std=c11', '-O0', '-Wall', '-Wextra', '-Werror', str(out / 'offset.c'),
         '-o', str(out / 'offset')], 'compile-offset')
    values = list(map(int, run([str(out / 'offset')], 'offset').split()))
    assert values == [848, 8, 912]
    layout = dict(offsets=dict(zip(['debug_offset', 'debug_word_bytes', 'user_bytes'], values)),
                  platform=platform.platform(), source_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  binary_sha256=hashlib.sha256((out / 'offset').read_bytes()).hexdigest())
    (out / 'host-layout.json').write_text(json.dumps(layout, indent=2, sort_keys=True) + '\n')
    for n in ['run_controls.py', 'run_consumer_controls.py']:
        sys.stdout.buffer.write(run([sys.executable, '-I', '-S', '-B', str(out / n)], n))
        sys.stdout.buffer.flush()
    assert all(p.read_bytes() == original[n] == (out / n).read_bytes() for n, p in paths.items())
    (out / 'staged-source-identities.json').write_text(json.dumps({n: dict(path=str(paths[n]), bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest()) for n, raw in original.items()}, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
