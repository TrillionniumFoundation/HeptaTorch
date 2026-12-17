#!/usr/bin/env python3
"""Read the exact complete H3056 cold tree without running HIA or Torch.

This is a supplemental read-only entry into the frozen complete114 admission.
It does not accept a reference report and cannot grant numerical qualification.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
COORDINATOR = dict(bytes=52354, sha256="d8fe88ed8dab9ebe84c0b309cfe7da00c1bb57700fba9e4441ed10f6f36634ea")
COLD_ROOT = Path("/tmp/HeptaTorch-unified3056-native-v1")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def parser():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True,
                   help="actual repository containing this reader and the fixed complete114 sources")
    p.add_argument("--resource-repository", type=Path, required=True,
                   help="repository containing the original7709 resource and9586 process sources")
    p.add_argument("--build", type=Path, required=True,
                   help="only the actual original H3056 build/native tree")
    p.add_argument("--cold-report", type=Path, required=True,
                   help="only the actual20733-byte H3056 report")
    p.add_argument("--output", type=Path, required=True,
                   help="new private result directory outside every input tree")
    return p


def install_read_only_audit(out, attempts):
    """Permit new evidence only under out; reject process, network and Oracle imports."""
    def deny(event, detail):
        attempts.append(dict(event=event, detail=str(detail)))
        raise RuntimeError("cold-only forbidden operation: " + event)

    def writable(path):
        if not isinstance(path, (str, bytes, os.PathLike)):
            return False
        candidate = Path(os.fsdecode(path)).resolve(strict=False)
        return candidate == out or candidate.is_relative_to(out)

    def audit(event, args):
        if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn",
                     "os.fork", "os.forkpty", "pty.spawn") or event.startswith("socket."):
            deny(event, args)
        if event == "import" and args and str(args[0]).split(".")[0] in ("torch", "numpy"):
            deny(event, args[0])
        if event == "open":
            path, mode, flags = args
            writes = (isinstance(mode, str) and any(x in mode for x in "wax+"))
            writes = writes or bool(isinstance(flags, int) and flags &
                                    (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if writes and not writable(path):
                deny(event, path)
        if event == "os.mkdir" and not writable(args[0]):
            deny(event, args[0])
        if event in ("os.remove", "os.rmdir", "os.rename", "os.link", "os.symlink",
                     "os.chmod", "os.chown", "os.truncate", "os.utime",
                     "os.setxattr", "os.removexattr"):
            deny(event, args)
    sys.addaudithook(audit)


def main():
    args = parser().parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "python -I -S -B and all assertions enabled")
    need("torch" not in sys.modules and "numpy" not in sys.modules, "no imported Oracle")
    root = args.repository.resolve(strict=True)
    resources = args.resource_repository.resolve(strict=True)
    need(HERE == root / "tests/unified_training3056_canonical_v1", "actual reader repository")
    native = args.build.absolute()
    cold_report = args.cold_report.absolute()
    need(native == COLD_ROOT / "build/native" and cold_report == COLD_ROOT / "report.json",
         "only exact original H3056 physical paths, without relocation")
    out = args.output.absolute()
    need(out.parent.is_dir() and out.parent.resolve(strict=True) == out.parent,
         "existing physical output parent without path aliases")
    need(not out.exists(), "new private read-only-admission output")
    for protected in (root, resources, COLD_ROOT):
        need(out != protected and not out.is_relative_to(protected), "output outside every input tree")
    out.mkdir(mode=0o700)
    started = time.monotonic()
    attempts = []
    report = dict(schema="heptatorch.unified3056.canonical114.complete-cold-only-readback.v1",
                  status="RUNNING", actual_H_cold_tree=str(COLD_ROOT),
                  reference_report_required=False, reference_admission_executed=False,
                  native_executed=False, Torch_executed=False, new_cold_build=False,
                  numerical_qualification=False, complete114_executed=False,
                  full_future114_admission_or_predicates_modified=False)
    book = None
    install_read_only_audit(out, attempts)
    try:
        path = HERE / "run_native.py"
        need(stat.S_ISREG(path.lstat().st_mode) and not path.is_symlink(),
             "complete fixed coordinator ordinary source")
        raw = path.read_bytes()
        need(pin(raw) == COORDINATOR, "whole fixed complete114 coordinator")
        spec = importlib.util.spec_from_file_location("canonical114_complete_cold_only", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        need(path.read_bytes() == raw, "entire coordinator stable across import")
        book = m.Inputs()
        book.add(Path(__file__).resolve())
        lock, source, resource, inverse = m.source_inputs(root, resources, book)
        save(out / "complete-original-process-inverse.json", inverse)
        save(out / "source-inputs-before.json", book.files)
        complete = m.cold_admission(cold_report, native, lock, book, resource)
        save(out / "inputs-before.json", book.files)
        save(out / "input-trees-before.json", book.trees)
        after = book.verify()
        save(out / "inputs-after.json", after)
        need(not attempts and "torch" not in sys.modules and "numpy" not in sys.modules,
             "pure complete readback without attempted execution")
        report.update(status="PASS_COMPLETE_ORIGINAL_H3056_COLD_READBACK_ONLY",
                      complete_cold_admission=complete, complete_original_source_lock=m.SOURCE_LOCK,
                      source_input_count=len(source["original_inputs"]) + len(source["derived_files"]),
                      original_source_inputs=22, derived_source_inputs=5,
                      complete_input_count=len(book.files), complete_input_tree_count=len(book.trees),
                      actual_complete_source_and_product_bytes=sum(row["bytes"] for row in book.files.values()),
                      all_complete_inputs_unchanged=True,
                      original58_units_and59_compiler_linker_streams_preserved=True,
                      original_source_partition_stack_ABI_and_fresh_object_predicates_preserved=True,
                      complete_process_source_inverse=inverse)
        return 0
    except BaseException:
        report.update(status="FAIL_COMPLETE_ORIGINAL_H3056_COLD_READBACK_RETAINED",
                      traceback=traceback.format_exc())
        if book is not None:
            save(out / "partial-inputs.json", book.files)
            save(out / "partial-input-trees.json", book.trees)
            try:
                after = book.verify()
                if not (out / "inputs-after.json").exists():
                    save(out / "inputs-after.json", after)
                report["all_captured_inputs_unchanged_after_failure"] = True
            except BaseException:
                report["after_failure_verification_error"] = traceback.format_exc()
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        report["fixed_complete114_coordinator"] = COORDINATOR
        report["blocked_operation_attempts"] = attempts
        save(out / "report.json", report)
        print(json.dumps({key: report.get(key) for key in
                          ("status", "complete_input_count", "elapsed_seconds",
                           "native_executed", "Torch_executed", "numerical_qualification")}), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
