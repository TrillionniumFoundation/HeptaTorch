python3.12 -I -S -B - <<'PYSOURCE'
import importlib.util, json, os, shutil, subprocess
from pathlib import Path
repo = Path(os.environ['SOURCE_ROOT'])
out = Path(os.environ['EVIDENCE_ROOT']) / 'initial-producers'
out.mkdir(parents=True, exist_ok=False)
path = repo / 'tools/ci/common2699_original_logical_v1/run.py'
spec = importlib.util.spec_from_file_location('common2699_logical147_initial_input_custody', path)
ci = importlib.util.module_from_spec(spec); spec.loader.exec_module(ci)
lock, rows = ci.fixed_inputs()
for relative, pin in rows.items():
    source, target = repo / relative, out / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    assert ci.identity(target) == pin and source.stat().st_mode == target.stat().st_mode
(out / 'manifest.json').write_text(json.dumps(rows, indent=2, sort_keys=True) + '\n')
commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=repo, capture_output=True, check=True)
assert not commit.stderr
runner = dict(commit=commit.stdout.decode().strip(), run_id=os.environ['GITHUB_RUN_ID'],
              run_attempt=os.environ['GITHUB_RUN_ATTEMPT'], repository=os.environ['GITHUB_REPOSITORY'],
              runner_os=os.environ['RUNNER_OS'], source_count=len(rows), fresh_Torch=False)
(out / 'runner.json').write_text(json.dumps(runner, indent=2, sort_keys=True) + '\n')
print(json.dumps(runner, sort_keys=True))
PYSOURCE
