#!/usr/bin/env python3
"""Check every changed/added whole HIA body with the pinned real HIA parser."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
PARSER = "e37095496bf159ad573a31214d4d73e916648b4f0664edb541014f54681fbc03"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--hepta-checkout", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__):
        raise ValueError("actual isolated Python -I -S -B")
    parser_path = args.hepta_checkout / "hepta/hia_agent_assembly.py"
    if hashlib.sha256(parser_path.read_bytes()).hexdigest() != PARSER:
        raise ValueError("complete original HIA parser")
    sys.path.insert(0, str(args.hepta_checkout.resolve()))
    from hepta.hia_agent_assembly import diagnose_assembly
    spec = importlib.util.spec_from_file_location("clone_overlap_complete_source_verification", HERE / "compose.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(status="FAIL_SOURCE_SYNTAX_ATTEMPT_PRESERVED", native_executed=False)
    try:
        source, admission = c.compose(args.parent)
        bodies = c.functions(source)
        names = sorted(admission["proof"]["changed_functions"] + admission["proof"]["added_functions"])
        rows = []
        for name in names:
            body = bodies[name]
            callees = sorted(set(value.decode() for value in re.findall(rb'"function":"([^"]+)"', body)))
            stubs = []
            for callee in callees:
                declaration = bodies[callee].split(b"\n", 1)[0]
                match = re.fullmatch(rb"fn (\w+)\(([^\n]*)\) -> \(u64\) effects\(read,write,trap\) entry\(\w+\)", declaration)
                c.need(match is not None and match[1].decode() == callee, "whole actual dependency ABI")
                signature = match[2]
                stubs.append(b"fn " + match[1] + b"(" + signature + b") -> (u64) effects(read,write,trap) entry(stub)\nblock stub(" + signature + b")\n  diagnostic_zero:u64 = const() {\"value\":0}\n  ret(diagnostic_zero)\nend\n")
            diagnostic = b"hia-asm.v1 hepta.hia.program.v8 clone_overlap_syntax_only\n" + body + b"".join(stubs)
            (args.output / (name + ".hepta")).write_bytes(diagnostic)
            rows.append(dict(function=name, native_body=c.identity(body), dependency_signature_stubs=callees,
                             diagnostic=diagnose_assembly(diagnostic)))
        report.update(status="PASS_COMPLETE_SOURCE_AND_REAL_HIA_PARSER" if all(row["diagnostic"]["accepted"] for row in rows)
                      else "FAIL_HIA_SYNTAX_PRESERVED", rows=rows, functions=len(rows),
                      complete_source_sha256=admission["source_sha256"], complete_source_admission=admission,
                      parser_sha256=PARSER, actual_parser_executed=True,
                      signature_stubs_are_not_native_or_numerical_qualification=True)
        c.need(all(row["diagnostic"]["accepted"] for row in rows), "all complete new or changed bodies accepted")
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "complete_source_sha256", "native_executed")}))


if __name__ == "__main__":
    main()
