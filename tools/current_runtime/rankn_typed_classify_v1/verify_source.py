#!/usr/bin/env python3
"""Verify complete composition and actual HIA syntax/Core without native execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent
PARSER_SHA256 = "e37095496bf159ad573a31214d4d73e916648b4f0664edb541014f54681fbc03"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--hepta-checkout", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
    assert hashlib.sha256((args.hepta_checkout / "hepta/hia_agent_assembly.py").read_bytes()).hexdigest() == PARSER_SHA256
    sys.path.insert(0, str(args.hepta_checkout.resolve()))
    from hepta.hia_agent_assembly import diagnose_assembly
    spec = importlib.util.spec_from_file_location("typed_classify_source_verifier", HERE / "compose.py")
    composer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(composer)
    source, admission = composer.compose(args.parent)
    bodies = composer.functions(source)
    names = ["command", *admission["added_functions"]]
    assert len(names) == 8 and len(set(names)) == 8
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    started = time.monotonic()
    for name in names:
        body = bodies[name]
        callees = sorted(set(x.decode() for x in composer.CALLEE.findall(body)))
        stubs = []
        for callee in callees:
            declaration = bodies[callee].split(b"\n", 1)[0]
            match = re.fullmatch(rb"fn (\w+)\(([^\n]*)\) -> \(u64\) effects\(read,write,trap\) entry\(\w+\)", declaration)
            assert match and match[1].decode() == callee
            signature = match[2]
            stubs.append(b"fn " + match[1] + b"(" + signature + b") -> (u64) effects(read,write,trap) entry(stub)\nblock stub(" + signature + b")\n  diagnostic_zero:u64 = const() {\"value\":0}\n  ret(diagnostic_zero)\nend\n")
        diagnostic_source = b"hia-asm.v1 hepta.hia.program.v8 typed_classify_syntax_only\n" + body + b"".join(stubs)
        (args.output / (name + ".hepta")).write_bytes(diagnostic_source)
        result = diagnose_assembly(diagnostic_source)
        rows.append(dict(function=name, native_body_sha256=composer.sha(body),
                         dependency_signature_only_stubs=callees, diagnostic=result))
    report = dict(schema="heptatorch.rankn-typed-classify.source-verification.v1",
                  status="PASS_COMPLETE_SOURCE_AND_SYNTAX" if all(r["diagnostic"]["accepted"] for r in rows) else "FAIL_HIA_SYNTAX",
                  functions=len(rows), rows=rows, parser_sha256=PARSER_SHA256,
                  complete_source_sha256=admission["source_sha256"], complete_parent_inverse=True,
                  transitive_native_dependencies=admission["transitive_native_dependencies"],
                  complete_source_admission=admission, elapsed_seconds=time.monotonic() - started,
                  signature_stubs_not_numeric_models=True, native_executed=False,
                  native_artifact_created=False, runtime_qualified=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "complete_source_sha256", "transitive_native_dependencies", "native_executed")}, sort_keys=True))
    if report["status"] != "PASS_COMPLETE_SOURCE_AND_SYNTAX":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
