#!/usr/bin/env python3
"""Actually run the unchanged portable record reader on the relocated files."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

F = Path('/tmp/heptatorch-f64-final972-publication-v1')
E = F / 'files/tools/current_runtime/f64_tensor_exha_972/evidence/original279-final972-20261209'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def write(path, raw):
    with path.open('xb') as stream:
        stream.write(raw)


def identity(path):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw))


def main():
    executable = Path(sys.executable).resolve(strict=True)
    reader = E / 'read_selected_archive.py'
    assert sha(reader.read_bytes()) == 'bebdd845ce1109abd4a313afbdb724b98a3e7f238ebc32022c0d0eb451de39fe'
    output = F / 'portable-readback.json'
    directory = F / 'portable-readback-process-v1'
    directory.mkdir(exist_ok=False)
    argv = [str(executable), '-I', '-S', '-B', str(reader), str(E), '--output', str(output)]
    environment = dict(PATH='/usr/bin:/bin', LANG='C', LC_ALL='C', TZ='UTC')
    intent = dict(schema='heptatorch.f64-final972-279.relocated-serialization-process.v1',
        argv=argv, cwd='/tmp', environment=environment, timeout_seconds=120,
        python=identity(executable), script=identity(reader), supervisor=identity(__file__),
        supervisor_pid=os.getpid(), started=False, stdout_EOF=False, stderr_EOF=False)
    write(directory / 'intent.json', encoded(intent))
    write(directory / 'supervisor.py', Path(__file__).read_bytes())
    begin = time.monotonic()
    proc = subprocess.Popen(argv, cwd='/tmp', env=environment, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = proc.communicate(timeout=120)
    process = dict(intent, started=True, pid=proc.pid, exit_code=proc.returncode,
        timed_out=False, forced_cleanup=False, seconds=time.monotonic() - begin,
        stdout_EOF=True, stderr_EOF=True, stdout_bytes=len(stdout), stdout_sha256=sha(stdout),
        stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
    write(directory / 'runner.stdout', stdout)
    write(directory / 'runner.stderr', stderr)
    write(directory / 'process.json', encoded(process))
    assert proc.returncode == 0 and stderr == b''
    raw = output.read_bytes()
    report = json.loads(raw)
    assert report['status'] == 'PASS_COMPLETE_SELECTED_RECORD_SERIALIZATION'
    assert report['selected_files'] == 519 and report['selected_bytes'] == 47125606
    assert report['recorded_case_count'] == 279 and report['recorded_elements'] == 620524
    assert report['recorded_native_exact_torch_qualification'] == 'PASS'
    assert report['recorded_native_rne_qualification'] == 'FAIL' and report['recorded_rne_deviations'] == 10260
    assert report['native_or_Torch_or_compiler_executed'] is False
    assert raw == (E / 'readback.json').read_bytes()
    receipt = dict(status='PASS_RELOCATED_COMPLETE_SELECTED_RECORD_SERIALIZATION',
        report=identity(output), process=identity(directory / 'process.json'),
        original_remote_readback=identity(E / 'readback.json'), complete_report_byte_equal=True,
        publication=identity(E / 'publication.json'), complete_local_manifest=identity(F / 'local-complete-files-manifest.json'),
        all140_files_cached=True, selected_files=519, selected_bytes=47125606,
        archived_source_executed=False, native_or_Torch_or_compiler_executed=False,
        numerical_or_full_physical_predicate_qualification_reexecuted=False,
        github_requests_performed=False, git_ref_changed=False)
    write(directory / 'receipt.json', encoded(receipt))
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()
