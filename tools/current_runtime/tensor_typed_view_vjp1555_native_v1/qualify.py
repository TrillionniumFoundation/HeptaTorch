#!/usr/bin/env python3
"""Execute only the original fixed24 through complete actual own1555 admission."""
import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

def need(value, message):
    if not value:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, ("duplicate JSON key", key))
        result[key] = value
    return result

def first_read(path, expected_sha256, maximum):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "fixed initial package path")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(descriptor)
        signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                               s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and stat.S_IMODE(before.st_mode) == 0o600 and 0 < before.st_size <= maximum,
             "bounded single-link0600 initial package body")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read(maximum+1)
        need(len(raw) == before.st_size and signature(before) ==
             signature(os.fstat(descriptor)) == signature(path.lstat()),
             "whole initial package body and stable exact inode")
    finally:
        os.close(descriptor)
    need(hashlib.sha256(raw).hexdigest() == expected_sha256, "full initial package SHA256")
    return raw

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--source-authority-sha256", required=True)
    parser.add_argument("--reference-binding-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "unchanged isolated Python3.12 and complete assertion semantics")
    root = Path(__file__).absolute().parent
    contract_raw = first_read(root/"source-contract.json", args.expected_contract_sha256, 1 << 20)
    contract = json.loads(contract_raw, object_pairs_hook=unique)
    bootstrap_raw = first_read(root/"bootstrap.py",
                              contract["files"]["bootstrap.py"]["sha256"], 1 << 20)
    namespace = dict(__name__="own1555_native_bootstrap", __file__=str(root/"bootstrap.py"))
    exec(compile(bootstrap_raw, str(root/"bootstrap.py"), "exec", dont_inherit=True, optimize=0), namespace)
    with namespace["opened"](root, args.expected_contract_sha256) as context:
        import candidate_admission
        import source_binding
        import reference_admission
        import producer
        import vjp_cases
        io = context["io"]
        inputs = context["inputs"]
        c = context["contract"]
        need(args.output == Path(c["paths"]["native_output"])
             and c["native_resources"] == dict(timeout_seconds=7200, cpu_quota_percent=100,
                 memory_max_bytes=8*(1 << 30), env={}, Session_timeout_seconds=120),
             "one native output and the unchanged original7200/100/8GiB budget")
        own_source = source_binding.admit(context, args.source_authority_sha256)
        own = candidate_admission.admit(root, c, inputs)
        reference = reference_admission.admit(root, c, inputs, args.reference_binding_sha256)
        plan = vjp_cases.plan(reference["recipes_raw"])
        binding = dict(source={key: own["source"][key] for key in ("bytes", "sha256")},
            binary=Path(own["binary"]["path"]), binary_identity=io.physical(own["binary"]),
            recipes_raw=reference["recipes_raw"], rows=reference["rows"], plan=plan,
            reference_report=reference["reference_report"],
            reference_report_identity=reference["reference_report_identity"],
            reference_observations_raw=reference["reference_observations_raw"],
            reference_observations_identity=reference["reference_observations_identity"],
            timeout_seconds=c["native_resources"]["timeout_seconds"],
            actual_evidence=dict(candidate_SOURCE=own["candidate_SOURCE"], candidate_cold=own["candidate_cold"],
                reference_SOURCE=reference["reference_SOURCE"], reference_H=reference["reference_H"],
                reference_custody=reference["reference_custody"], producer_SOURCE=own_source))
        need("torch" not in sys.modules, "native qualification only reads original reference records")
        inputs.recheck()
        def final_recheck():
            rows = inputs.recheck()
            return dict(schema="heptatorch.typed-vjp1555.native-complete-input-reread.v1",
                input_count=len(rows), inputs=rows, all_whole_bytes_and_metadata_unchanged=True,
                original_reference_reexecuted=False, SOURCE_reexecuted=False, compiler_executed=False)
        old_umask = os.umask(0o077)
        try:
            producer.execute(args.output, binding, final_recheck=final_recheck)
        finally:
            os.umask(old_umask)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
