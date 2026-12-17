#!/usr/bin/env python3
"""Reconstruct every source layer and admit its complete native source envelope."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
PARENT = "4eb29e3aa3a0cfe34b7174f2c7933fff4552d17cb0212e7f310c11c0ac949e4c"
PARSER = "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
KEYS = {"parent-source", "predecessor-package", "native-parser", "predecessor-configuration"}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", re.M)

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

def strict_envelope_preflight(raw, parser_path):
    """Use the unchanged partition parser on all bytes, never a function-only regex."""
    parser_path = Path(parser_path).resolve(strict=True)
    producer = parser_path.read_bytes()
    need(identity(producer) == dict(bytes=18770, sha256=PARSER), "complete fixed native partition parser")
    parser = module(parser_path, "unified_envelope_fixed_native_partition_parser")
    parsed = parser.parse_source(raw)
    need(not parsed["imports"] and not parsed["exports"], "complete aggregate has no imports or exports")
    first = re.match(rb"hia-asm.v1 hepta.hia.program.v8 " + parser.NAME + rb"\n", raw)
    need(first is not None and first.group() + b"".join(parsed["definitions"].values()) == raw,
         "native parser consumes the entire source and preserves every complete function")
    support_inputs, support_exports = {}, set()
    for label, expected_sha256 in parser.SUPPORT.items():
        path = parser_path.parent / (label + ".hepta")
        support_raw = path.read_bytes()
        need(identity(support_raw)["sha256"] == expected_sha256, "complete original fixed support: " + label)
        support = parser.parse_source(support_raw, unit=True)
        need(not (support_exports & set(support["exports"])), "unique original support exports")
        support_exports.update(support["exports"])
        support_inputs[str(path.resolve(strict=True))] = identity(support_raw)
        need(path.read_bytes() == support_raw, "complete original support unchanged")
    need(not (support_exports & parsed["definitions"].keys()), "core and fixed support exports distinct")
    external = set()
    for name, targets in parsed["calls"].items():
        external.update(targets - parsed["definitions"].keys())
        need(targets <= parsed["definitions"].keys() | support_exports,
             "all direct native callees defined or from exact original support: " + name)
    need(parser_path.read_bytes() == producer, "original complete parser remains unchanged")
    proof = dict(parser=identity(producer), functions=parsed["functions"], blocks=parsed["blocks"],
        instructions=parsed["instructions"], source=identity(raw), complete_source_consumed=True,
        complete_functions_roundtrip=True, aggregate_imports=[], aggregate_exports=[],
        all_direct_callees_defined_or_fixed_support=True, original_parser_unchanged=True,
        fixed_support_inputs=support_inputs, fixed_support_exports=sorted(support_exports),
        original_external_callees=sorted(external))
    return parsed, proof

def compose(configuration, output):
    need(isinstance(configuration, dict) and set(configuration) == KEYS, "complete explicit envelope configuration")
    need(isinstance(configuration["predecessor-configuration"], dict), "complete nested predecessor configuration")
    paths = {name:Path(configuration[name]).resolve(strict=True) for name in KEYS if name != "predecessor-configuration"}
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    report = dict(schema="heptatorch.unified-native-envelope.source-admission.v1",
        status="FAIL_INCOMPLETE_ENVELOPE_COMPOSITION", source_only=True, native_executed=False,
        native_compiler_started=False, torch_executed=False, native_qualified=False,
        numerical_qualification_transferred=False, default_runtime_changed=False,
        original_strict_AD597_failures_preserved=True, strict_MKL_parity_claimed=False,
        full_pytorch_rewrite_complete=False,
        complete_configuration={**{key:str(path) for key,path in sorted(paths.items())},
                                "predecessor-configuration":configuration["predecessor-configuration"]})
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(path.is_file() and not path.is_symlink(), "ordinary complete source input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
        need(all(getattr(before,k) == getattr(after,k) for k in fields) and len(raw) == before.st_size,
             "every whole source input stable")
        pin = identity(raw)
        need(expected is None or pin == expected, "whole fixed source input: " + str(path))
        need(inputs.setdefault(str(path), pin) == pin, "repeated complete source input agrees")
        return raw
    try:
        for path in sorted(HERE.iterdir()):
            if path.is_file():
                capture(path)
        lock = json.loads(capture(HERE/"source-lock.json"))
        parent = capture(paths["parent-source"], lock["parent_source"])
        need(identity(parent)["sha256"] == PARENT, "complete first shared2611 source")
        pins = lock["predecessor_package"]
        package = paths["predecessor-package"]
        need({path.name for path in package.iterdir() if path.is_file()} == set(pins),
             "complete frozen predecessor package census")
        for name,pin in pins.items():
            raw = capture(package/name,pin)
            if name.endswith(".py"):
                ast.parse(raw)
                compile(raw,str(package/name),"exec")
        capture(paths["native-parser"],lock["native_parser"])
        previous = module(package/"compose.py","unified_envelope_complete_shared_predecessor")
        reconstructed, prior = previous.compose(configuration["predecessor-configuration"],
                                                output/"predecessor-reconstruction")
        need(reconstructed == parent and prior["source"] == identity(parent)
             and prior["status"] == "PASS_SOURCE_ONLY_UNIFIED_SHARED_TANH_DONOR_INVERSES"
             and prior["complete_parent_inverse"] and prior["complete_shared_donor_projection"]
             and prior["source_composition_stages"] == 14 and prior["all_complete_inputs_unchanged"],
             "entire fourteen-stage predecessor actually regenerated")
        report["predecessor_reconstruction"] = prior
        for path,pin in prior["inputs"].items():
            capture(path,pin)
        capture(output/"predecessor-reconstruction/source-admission.json")
        parser = module(paths["native-parser"],"unified_envelope_old_source_parser")
        first = re.match(rb"hia-asm.v1 hepta.hia.program.v8 " + parser.NAME + rb"\n",parent)
        need(first is not None, "original aggregate header")
        matches = list(FUNCTION.finditer(parent))
        names = [match[1].decode("ascii") for match in matches]
        need(len(matches) == len(set(names)) == len(re.findall(rb"^fn ",parent,re.M)) == 2611,
             "all original complete functions and order")
        cursor = first.end()
        gaps, bodies = [], []
        for index,match in enumerate(matches):
            need(match.start() >= cursor, "ordered complete original functions")
            gap = parent[cursor:match.start()]
            need(gap == b"\n"*len(gap), "only empty top-level LF bytes may be removed")
            if gap:
                gaps.append(dict(before_function_index=index,before_function=names[index],
                    original_offset=cursor,hex=gap.hex(),**identity(gap)))
            bodies.append(match.group())
            cursor = match.end()
        trailing = parent[cursor:]
        need(trailing == b"\n"*len(trailing), "only empty trailing top-level LF bytes")
        if trailing:
            gaps.append(dict(before_function_index=len(bodies),before_function=None,
                original_offset=cursor,hex=trailing.hex(),**identity(trailing)))
        need(gaps, "preserve the observed nonempty source-envelope defect")
        source = first.group() + b"".join(bodies)
        gap_by_index = {gap["before_function_index"]:bytes.fromhex(gap["hex"]) for gap in gaps}
        need(len(gap_by_index) == len(gaps), "every original top-level gap has one position")
        inverse = first.group() + b"".join(gap_by_index.get(i,b"")+body for i,body in enumerate(bodies))
        inverse += gap_by_index.get(len(bodies),b"")
        need(inverse == parent, "full original source including every exact gap restored")
        original_failure = None
        try:
            parser.parse_source(parent)
        except ValueError as error:
            original_failure = str(error)
        need(original_failure is not None and original_failure.startswith("unparsed HIA top-level bytes at "),
             "unchanged native parser independently reproduces original source refusal")
        parsed, preflight = strict_envelope_preflight(source,paths["native-parser"])
        for path,pin in preflight["fixed_support_inputs"].items():
            capture(path,pin)
        expected = dict(zip(names,bodies))
        need(parsed["functions"] == 2611 and list(parsed["definitions"]) == names
             and parsed["definitions"] == expected, "every native function byte and its order unchanged")
        direct = {name:sorted(targets) for name,targets in parsed["calls"].items()}
        old_direct = {name:sorted({target.decode("ascii") for target in parser.CALL.findall(body)})
                      for name,body in expected.items()}
        need(direct == old_direct, "all direct callee sets unchanged")
        report.update(status="PASS_COMPLETE_UNIFIED_NATIVE_ENVELOPE_SOURCE_INVERSE",
            source=identity(source), source_sha256=identity(source)["sha256"], source_bytes=len(source),
            parent=identity(parent), functions=2611, source_composition_stages=15,
            complete_parent_inverse=True, complete_shared_donor_projection=True,
            entire_predecessor_actually_reconstructed=True, whole_parent_inverse=identity(inverse),
            all_complete_function_bytes_unchanged=True,
            all_function_order_and_direct_callees_unchanged=True, no_new_externals=True,
            changed_functions=[], added_functions=[], removed_functions=[],
            unchanged_parent_functions=len(bodies), removed_top_level_LF_bytes=len(parent)-len(source),
            original_gaps=gaps, original_native_parser_failure=original_failure,
            original_candidate_compiler_started=False,
            original_parser_full_new_source_admission=True, native_source_preflight=preflight,
            complete_function_identities={name:identity(body) for name,body in expected.items()},
            complete_direct_callees=direct, readonly_closures=prior["readonly_closures"],
            retained_opcode=60024, layout_opcode=60021,
            new_same_image_forward_parity_and_all_numerical_gates_pending=True)
        (output/"aggregate.hepta").write_bytes(source)
        for path,pin in list(inputs.items()):
            need(identity(capture(path)) == pin, "every complete source input unchanged after envelope validation")
        report["all_complete_inputs_unchanged"] = True
    except BaseException as error:
        report.update(status="FAIL_UNIFIED_NATIVE_ENVELOPE_SOURCE_INVERSE",
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        report["inputs"] = inputs
        (output/"source-admission.json").write_bytes(encoded(report))
    return source, report

def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--configuration",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source composition with assertions and no bytecode writes")
    _,report = compose(json.loads(args.configuration.read_bytes()),args.output)
    print(json.dumps({key:report[key] for key in ("status","source","functions","removed_top_level_LF_bytes",
        "complete_parent_inverse","original_parser_full_new_source_admission","native_executed")},sort_keys=True))
if __name__ == "__main__":
    main()
