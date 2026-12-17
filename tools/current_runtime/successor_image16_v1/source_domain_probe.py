#!/usr/bin/env python3
"""Read actual2831 source against complete unchanged original35 constructor/FE predicates."""
import argparse
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import stat
import sys
import traceback

CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ACTUAL = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
PINNED_COMMIT = "4ed6a7ca217da1935b91096d4c299aa38927e954"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def bodies(raw, count):
    found = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    result = {m[1].decode("ascii"): m[0] for m in found}
    need(len(found) == len(result) == count, "all complete unique HIA definitions")
    return result


def identity(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("inputs", "canonical", "cold-top", "support", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled source probe")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh separate evidence output")
    output.mkdir(parents=True)
    records = {}
    before = {}

    def bind(path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical ordinary physical source input")
        a = path.stat()
        need(stat.S_ISREG(a.st_mode), "regular complete source")
        raw = path.read_bytes()
        b = path.stat()
        need(identity(a) == identity(b), "complete input stable while reading")
        need(expected is None or sha(raw) == expected, "expected complete source bytes: " + str(path))
        key = str(path)
        if key in before:
            need(before[key] == (raw, identity(a)), "whole source input unchanged")
        before[key] = (raw, identity(a))
        records[key] = dict(bytes=len(raw), sha256=sha(raw), physical_identity=identity(a))
        return raw

    bind(Path(__file__).resolve())
    canonical_raw = bind(args.canonical)
    if args.canonical.suffix == ".xz":
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        canonical = decoder.decompress(canonical_raw, max_length=2664218)
        need(decoder.eof and not decoder.unused_data and len(canonical) == 2664217,
             "entire original800 single XZ stream, size, EOF and CRC")
    else:
        canonical = canonical_raw
    need(len(canonical) == 2664217 and sha(canonical) == CANONICAL, "entire fixed canonical800 bytes")
    top = args.cold_top.resolve(strict=True)
    actual = bind(top / "aggregate.hepta", ACTUAL)
    need(len(actual) == 9255978, "entire actual2831 source bytes")
    old, new = bodies(canonical, 800), bodies(actual, 2831)
    support = bind(args.support)
    linked = bodies(support, 18)
    inputs = args.inputs.resolve(strict=True)

    def fixed(name):
        return bind(inputs / name)

    ctor = json.loads(fixed("tools/current_runtime/canonical933_constructor_admission/source-contract.json"))
    owner = json.loads(fixed("tools/current_runtime/half_addsub_fe_owner_contract.json"))
    tombstone = json.loads(fixed("tools/current_runtime/half_addsub_fe_tombstone_contract.json"))
    policy = json.loads(fixed("tools/current_runtime/canonical927_integration/native-policy.json"))
    fe_path = inputs / "tools/current_runtime/canonical933_admission/fe_routes.py"
    fe_source = bind(fe_path)
    fe = type(sys)("complete_original_FE_reader")
    fe.__file__ = str(fe_path)
    exec(compile(fe_source, str(fe_path), "exec", dont_inherit=True, optimize=0), fe.__dict__)

    def census(names, expected=None):
        rows = []
        for name in sorted(names):
            canonical_body = old.get(name, linked.get(name))
            actual_body = new.get(name, linked.get(name))
            need(canonical_body is not None and actual_body is not None, "every requested body present: " + name)
            if expected is not None:
                need(sha(canonical_body) == expected[name], "unchanged historical body contract: " + name)
            aliases = []
            if actual_body != canonical_body and name in old:
                suffix = canonical_body.split(b"(", 1)[1]
                aliases = sorted(n for n, body in new.items()
                                 if body.split(b"(", 1)[1] == suffix and n != name)
                dst = output / "changed-bodies"
                dst.mkdir(exist_ok=True)
                (dst / (name + ".actual.hepta")).write_bytes(actual_body)
                (dst / (name + ".canonical.hepta")).write_bytes(canonical_body)
            rows.append(dict(name=name, complete_body_byte_equal=actual_body == canonical_body,
                canonical=dict(bytes=len(canonical_body), sha256=sha(canonical_body)),
                actual=dict(bytes=len(actual_body), sha256=sha(actual_body)),
                original_body_preserved_under_aliases=aliases))
        return dict(functions=len(rows), unchanged=sum(r["complete_body_byte_equal"] for r in rows),
                    changed=[r["name"] for r in rows if not r["complete_body_byte_equal"]], rows=rows)

    constructor = census(ctor["body_pins"], ctor["body_pins"])
    names = fe.selected_names(owner, tombstone)
    need(len(names) == 99, "whole original99 FE names")
    fe_census = census(names)
    try:
        proof = fe.prove_bodies(actual, canonical, support, owner, tombstone, names)
        fe_verdict = dict(status="PASS_UNCHANGED_ORIGINAL99_FE_SOURCE_READER", proof=proof)
    except Exception as error:
        fe_verdict = dict(status="BLOCKED_BY_UNCHANGED_ORIGINAL99_FE_SOURCE_READER",
                          error_type=type(error).__name__, reason=str(error), traceback=traceback.format_exc())
    policy_rows = []
    for name, pin in sorted(policy["required_functions"].items()):
        b = new.get(name)
        policy_rows.append(dict(name=name, present=b is not None,
            expected=pin, actual=None if b is None else dict(bytes=len(b), sha256=sha(b)),
            exact=b is not None and len(b) == pin["bytes"] and sha(b) == pin["sha256"]))
    command = new["command"]
    hooks = re.findall(rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', command)
    command_inverse = None
    if len(hooks) == 1:
        current = b'{"function":"' + hooks[0] + b'"}'
        if command.count(current) == 1:
            restored = command.replace(current, b'{"function":"native_parameterized_leaky_unary"}', 1)
            command_inverse = dict(actual_unary_hook=hooks[0].decode(), actual_command_sha256=sha(command),
                restored_command_sha256=sha(restored),
                expected_whole_command_sha256=policy["command_dispatch_body_sha256_at_initial_fixed933"],
                complete_original_one_hook_inverse_equal=sha(restored) == policy["command_dispatch_body_sha256_at_initial_fixed933"])
    layout = {}
    for relative in ("build.json", "native/build.json", "native/manifest.json", "source-admission.json"):
        value = json.loads(bind(top / relative))
        layout[relative] = dict(keys=sorted(value), schema=value.get("schema"), status=value.get("status"),
            functions=value.get("functions"), unit_count=(value.get("units") if isinstance(value.get("units"), int) else len(value.get("units", []))),
            process_count=len(value.get("processes", [])))
        if relative == "native/build.json":
            layout[relative]["manifest"] = value.get("manifest")
            layout[relative]["source"] = value.get("source")
            layout[relative]["input_count"] = len(value.get("inputs", []))
    for path, (raw, info) in list(before.items()):
        need(bind(Path(path), sha(raw)) == raw and records[path]["physical_identity"] == info,
             "all complete source and build-layout bytes reread unchanged")
    status = "SOURCE_DOMAIN_ADAPTER_REQUIRED" if constructor["changed"] or fe_census["changed"] or not all(r["exact"] for r in policy_rows) or not command_inverse or not command_inverse["complete_original_one_hook_inverse_equal"] else "PASS_ORIGINAL27_99_AND_PARAMETER_BODY_DOMAINS"
    report = dict(schema="heptatorch.original35.actual2831.source-domain-probe.v1", status=status,
        fixed_repository_commit=PINNED_COMMIT,
        source=dict(path=str(top / "aggregate.hepta"), bytes=len(actual), sha256=ACTUAL, functions=2831),
        canonical=dict(bytes=len(canonical), sha256=CANONICAL, functions=800),
        constructor27=constructor, FE99=fe_census, complete_original_FE_reader=fe_verdict,
        parameter_policy_functions=policy_rows, original_command_policy=command_inverse,
        actual_cold_layout=layout, complete_inputs=records, all_inputs_unchanged=True,
        original_source_predicates_modified=False, old_predicate_failure_reclassified=False,
        native_executed=False, Torch_executed=False, complete206_source_inverses_executed=False,
        full_original35_qualified=False, numerical_qualification_transferred=False)
    (output / "report.json").write_bytes(encoded(report))
    print(json.dumps(dict(status=status, constructor27_changed=constructor["changed"],
        FE99_changed=fe_census["changed"], full_original_FE_reader_status=fe_verdict["status"],
        parameter_policy_changed=[r["name"] for r in policy_rows if not r["exact"]],
        original_command_one_hook_inverse=command_inverse,
        native_or_Torch_executed=False, report=str(output / "report.json")), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
