#!/usr/bin/env python3
"""Check complete streamed file identity against the original byte identity."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ORIGINAL = "c9aac79a528ad4fd3ce4e6f29f36d1d5c94809f9cc3649b46e7b6a862b5461ca"
OLD_IDENTITY = "def identity(path):\n    return pin(Path(path).read_bytes())\n"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load_build():
    spec = importlib.util.spec_from_file_location("recovery2077_identity", HERE / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--large-file", type=Path, required=True)
    parser.add_argument("--probe", choices=("original", "streamed"))
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use Python -I -S -B without -O")
    build = load_build()
    large = args.large_file.resolve(strict=True)
    if args.probe:
        started = time.monotonic()
        value = (build.pin(large.read_bytes()) if args.probe == "original" else build.identity(large))
        row = dict(mode=args.probe, identity=value,
                   peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   elapsed_seconds=time.monotonic() - started)
        with args.output.open("x") as stream:
            json.dump(row, stream, sort_keys=True)
            stream.write("\n")
        return

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    before = {str(p): build.identity(p) for p in (HERE / "build.py", Path(__file__).resolve(), large)}
    source = (HERE / "build.py").read_text()
    first = source.index("def identity(path):\n")
    last = source.index("\n\ndef write(path, raw):", first)
    restored = source[:first] + OLD_IDENTITY + source[last:]
    need(restored.count("import os\n") == 1, "one added os import")
    restored = restored.replace("import os\n", "", 1).encode()
    need(hashlib.sha256(restored).hexdigest() == ORIGINAL, "complete original build source inverse")

    sizes = (0, 1, 63, 64, 65535, 1048575, 1048576, 1048577, 2097169)
    block = bytes(range(256)) * 4096
    cases = []
    for size in sizes:
        path = output / ("bytes-" + str(size))
        with path.open("xb") as stream:
            remaining = size
            while remaining:
                value = block[:min(remaining, len(block))]
                stream.write(value)
                remaining -= len(value)
        expected = build.pin(path.read_bytes())
        observed = build.identity(path)
        need(observed == expected, "original complete-byte identity at size " + str(size))
        cases.append(dict(size=size, identity=observed))

    controls = []
    original_open = Path.open
    for mode in ("rewrite", "truncate", "replace"):
        target = output / (mode + ".bin")
        target.write_bytes(block + block + b"last")
        replacement = output / (mode + "-replacement.bin")
        replacement.write_bytes(block + block + b"last")
        stats = dict(read_calls=0, bytes_read=0, max_request=0, changed=False)

        class Reader:
            def __init__(self, raw):
                self.raw = raw

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                self.raw.close()

            def fileno(self):
                return self.raw.fileno()

            def read(self, size):
                need(0 < size <= 1048576, "bounded positive read size")
                value = self.raw.read(size)
                stats["read_calls"] += 1
                stats["bytes_read"] += len(value)
                stats["max_request"] = max(stats["max_request"], size)
                if not stats["changed"]:
                    stats["changed"] = True
                    if mode == "replace":
                        os.replace(replacement, target)
                    else:
                        with original_open(target, "r+b") as changed:
                            if mode == "rewrite":
                                changed.seek(-1, os.SEEK_END)
                                changed.write(b"X")
                            else:
                                changed.truncate(1048577)
                        info = target.stat()
                        os.utime(target, ns=(info.st_atime_ns, info.st_mtime_ns + 1))
                return value

        def tracked_open(path, *args, **kwargs):
            raw = original_open(path, *args, **kwargs)
            return Reader(raw) if path == target and args == ("rb",) else raw

        message = None
        with patch.object(Path, "open", tracked_open):
            try:
                build.identity(target)
            except ValueError as exc:
                message = str(exc)
        need(message is not None and message.startswith("complete file unchanged during identity read:"),
             "mutation rejected: " + mode)
        controls.append(dict(mode=mode, status="PASS_REJECTED_MUTATION", message=message, **stats))

    probes = []
    for mode in ("original", "streamed"):
        path = output / (mode + ".json")
        command = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
                   "--output", str(path), "--large-file", str(large), "--probe", mode]
        with (output / (mode + ".stdout")).open("xb") as stdout, (output / (mode + ".stderr")).open("xb") as stderr:
            completed = subprocess.run(command, stdout=stdout, stderr=stderr, timeout=180, check=False)
        need(completed.returncode == 0, "fresh large-file identity process: " + mode)
        probes.append(dict(argv=command, exit_code=completed.returncode, **json.loads(path.read_text())))
    need(probes[0]["identity"] == probes[1]["identity"] == before[str(large)],
         "fresh large-file probes preserve every identity field")
    need(before == {path: build.identity(path) for path in before}, "complete source and large file unchanged")
    report = dict(schema="heptatorch.chain2077.streamed-identity.v1",
                  status="PASS_COMPLETE_IDENTITY_EQUIVALENCE_AND_MUTATION_CONTROLS",
                  complete_original_source_inverse=True, original_source_sha256=ORIGINAL,
                  inputs=before, all_inputs_unchanged=True, boundary_cases=cases,
                  mutation_controls=controls, large_file_probes=probes,
                  runtime_qualified=False, default_reconstruction_qualified=False)
    with (output / "report.json").open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], boundary_cases=len(cases), mutation_controls=len(controls),
                          large_file_bytes=probes[0]["identity"]["bytes"],
                          original_peak_rss_kib=probes[0]["peak_rss_kib"],
                          streamed_peak_rss_kib=probes[1]["peak_rss_kib"]), sort_keys=True))


if __name__ == "__main__":
    main()
