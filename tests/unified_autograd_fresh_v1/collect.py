#!/usr/bin/env python3
"""Execute the finite frozen30 reference in a real isolated Torch child and retain both streams."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

HERE = Path(__file__).resolve().parent


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("torch-python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__
    output = args.output.absolute()
    assert not output.exists(), "new reference output required"
    output.parent.mkdir(parents=True, exist_ok=True)
    # Keep the venv invocation path; resolving its executable changes sys.prefix.
    python = args.torch_python.expanduser().absolute()
    assert python.is_file()
    producer = HERE / "reference.py"
    before = identity(producer.read_bytes())
    argv = [str(python), "-I", "-B", str(producer), "--wheel",
            str(args.wheel.absolute()), "--output", str(output)]
    env = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    start = time.monotonic()
    receipt = dict(argv=argv, started=False, exit_code=None, stdout_EOF=False,
                   stderr_EOF=False, collector=identity(Path(__file__).read_bytes()),
                   reference_producer=before, timeout_seconds=600, timed_out=False)
    stdout = stderr = b""
    try:
        process = subprocess.run(argv, capture_output=True, env=env, timeout=600)
        stdout, stderr = process.stdout, process.stderr
        receipt.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        receipt.update(started=True, timed_out=True, error=repr(error))
        raise
    except OSError as error:
        receipt["error"] = repr(error)
        raise
    finally:
        output.mkdir(exist_ok=True)
        (output / "capture.stdout").write_bytes(stdout)
        (output / "capture.stderr").write_bytes(stderr)
        receipt.update(elapsed_seconds=time.monotonic() - start,
                       stdout=identity(stdout), stderr=identity(stderr))
        (output / "capture-process.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    assert identity(producer.read_bytes()) == before, "reference producer changed during execution"
    assert receipt["exit_code"] == 0, "actual Torch reference failed; inspect captured stderr"
    report = json.loads((output / "report.json").read_bytes())
    assert report["status"] == "PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE"
    print(json.dumps(dict(status=report["status"], cases=report["cases"],
                         actual_counts=report["actual_counts"], output=str(output)), sort_keys=True))


if __name__ == "__main__":
    main()
