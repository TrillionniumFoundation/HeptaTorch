"""Frozen shared transport and complete image/reference/source identities."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import profile

HERE = Path(__file__).resolve().parent


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'ordinary complete input: ' + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, 'file stable through full read: ' + str(path))
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, sha=None):
    path = Path(path)
    before = identity(path)
    need(sha is None or before['sha256'] == sha, 'whole fixed source: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    need(identity(path) == before, 'complete producer stable through loading')
    return value


def save(path, value):
    with Path(path).open('x') as out:
        out.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def configure():
    frozen = load(profile.BOUNDARY / 'binding.py', 'clone720_whole_original_boundaries_binding',
        '87d9a6cd3b21277907367806605f21db766dbe678d498b4d226d1d16b2cffba8')
    old_profile, native, replay, controls, proof, sources = frozen.configure()
    need(old_profile.SOURCE == profile.PARENT_SOURCE and old_profile.NATIVE == profile.PARENT_NATIVE
         and old_profile.RETAINED == 60024 and profile.RETAINED == 60025, 'explicit original2611 retained profile')
    package = profile.REFERENCE_SOURCE / 'tests/rankn_clone_retain_grad_v1'
    cases = load(package / 'cases.py', 'clone720_complete_fixed_population',
        '6750da85152f3fff89f18fa7eb6a32bd14e240c630a3f42ad1098069ac39b0b7')
    reader = load(package / 'reference_rows.py', 'clone720_complete_original_actual_reader')
    recipes = cases.cases()
    need(len(recipes) == 720 and cases.digest(recipes) == profile.POPULATION, 'every pre-frozen clone720 case')
    actual, reference = reader.read(profile.REFERENCE, recipes)
    paths = {p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    paths |= {profile.REFERENCE_SOURCE / name for name in reader.SOURCE_NAMES}
    paths |= {profile.COMMON_READER, profile.BOUNDARY / 'binding.py', profile.PARENT_READER,
              profile.PARENT_READER.with_name('basis-build-reader.py'),
              profile.PARENT_READER.with_name('build-reader-edits.json'),
              profile.PARENT_READER.with_name('source_replay.py')}
    sources.update({str(p.resolve(strict=True)): identity(p) for p in sorted(paths)})
    return native, replay, cases, reader, recipes, actual, reference, proof, sources


def binary(image):
    return profile.BINARY if image == 'common2696' else profile.PARENT / 'paired-v1/native-first/heptatorch'


def recheck(image, directory):
    directory.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, '-I', '-S', '-B', str(HERE / 'recheck.py'), '--image', image,
            '--output', str(directory / 'proof.json')]
    result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    (directory / 'stdout.bin').write_bytes(result.stdout)
    (directory / 'stderr.bin').write_bytes(result.stderr)
    save(directory / 'process.json', dict(argv=argv, exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True,
        stdout=identity(directory / 'stdout.bin'), stderr=identity(directory / 'stderr.bin')))
    need(result.returncode == 0 and not result.stderr, 'complete image reader terminal exit0, both EOF and no stderr')
    proof = json.loads((directory / 'proof.json').read_bytes())
    source, native = ((profile.SOURCE, profile.NATIVE) if image == 'common2696'
                      else (profile.PARENT_SOURCE, profile.PARENT_NATIVE))
    need(proof['source_sha256'] == source and proof['native_sha256'] == native
         and identity(binary(image))['sha256'] == native, 'exact whole actually selected source and ELF')
    build_report = profile.BUILD if image == 'common2696' else profile.PARENT / 'paired-v1/report.json'
    return dict(image=image, binary=str(binary(image)), build_report=dict(path=str(build_report), **identity(build_report)),
        source_sha256=source, native_sha256=native,
        complete_build_recheck=proof, route=dict(clone=profile.CLONE, retained=profile.RETAINED))
