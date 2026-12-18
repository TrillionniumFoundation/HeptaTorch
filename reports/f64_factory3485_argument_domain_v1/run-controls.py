"""Preserve a complete ordinary-Python argument source-controls invocation."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

def digest(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    import argparse
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--module", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--canonical", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    producer = args.module.read_bytes()
    (args.output / "argument-controls-producer.py").write_bytes(producer)
    compile(ast.parse(producer), str(args.module), "exec", dont_inherit=True, optimize=0)
    command = [sys.executable, "-I", "-S", "-B", str(args.module),
               "--module", str(args.module.with_name("argument_domain.py")),
               "--source", str(args.source), "--canonical", str(args.canonical),
               "--output", str(args.output / "actual")]
    request = dict(argv=command, timeout_seconds=120, producer=digest(producer),
                   native_executed=False, Torch_executed=False)
    (args.output / "request.json").write_text(json.dumps(request, sort_keys=True, indent=2)+"\n")
    started = time.monotonic()
    with (args.output / "stdout").open("xb") as out, (args.output / "stderr").open("xb") as err:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
        timed_out = False
        try:
            exit_code = process.wait(timeout=120)
        except subprocess.TimeoutExpired:
            timed_out = True
            process.kill()
            exit_code = process.wait()
    stdout = (args.output / "stdout").read_bytes()
    stderr = (args.output / "stderr").read_bytes()
    terminal = dict(pid=process.pid, exit_code=exit_code, timed_out=timed_out,
                    elapsed_seconds=time.monotonic()-started,
                    stdout=digest(stdout), stderr=digest(stderr),
                    stdout_eof=True, stderr_eof=True,
                    producer_unchanged=args.module.read_bytes()==producer,
                    native_executed=False, Torch_executed=False)
    (args.output / "terminal.json").write_text(json.dumps(terminal, sort_keys=True, indent=2)+"\n")
    print(json.dumps(terminal, sort_keys=True))
    if exit_code or timed_out or stderr or not terminal["producer_unchanged"]:
        if stderr:
            print(stderr.decode(errors="replace"), file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
