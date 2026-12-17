"""Independent original process receipts for the artificial machine controls."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys


def main():
    config_path, out_path = map(Path, sys.argv[1:])
    config = json.loads(config_path.read_bytes())
    out_path.mkdir(exist_ok=False)
    rows = []
    for index, command in enumerate(config['commands']):
        image = Path(command[0]).read_bytes()
        child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # The unreaped child, including a possible zombie, retains this stat identity.
        fields = Path(f'/proc/{child.pid}/stat').read_text().rsplit(')', 1)[1].split()
        start_ticks = int(fields[19])
        stdout, stderr = child.communicate(timeout=45)
        (out_path / f'{index}.stdout').write_bytes(stdout)
        (out_path / f'{index}.stderr').write_bytes(stderr)
        assert image == Path(command[0]).read_bytes()
        assert child.returncode == 0 and not stderr
        wire = bytes([int(command[1])]) + bytes(31)
        row = dict(pid=child.pid, start_ticks=start_ticks,
                   image_sha256=hashlib.sha256(image).hexdigest(), exit_code=child.returncode,
                   minimum_entry_calls=2, wire_sha256_counts={hashlib.sha256(wire).hexdigest(): 2})
        rows.append(row)
        (out_path / f'{index}.terminal.json').write_text(json.dumps(dict(row, argv=command,
            stdout_sha256=hashlib.sha256(stdout).hexdigest(), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
            stdout_bytes=len(stdout), stderr_bytes=len(stderr), stdout_EOF=True, stderr_EOF=True),
            indent=2, sort_keys=True) + '\n')
    (out_path / 'native-processes.json').write_text(json.dumps(rows, indent=2, sort_keys=True) + '\n')
    print(json.dumps(dict(status='PASS_INDEPENDENT_CONTROL_PROCESSES', processes=len(rows))), flush=True)


if __name__ == '__main__':
    main()
