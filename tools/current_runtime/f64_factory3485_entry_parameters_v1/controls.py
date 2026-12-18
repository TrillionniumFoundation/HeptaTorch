#!/usr/bin/env python3
"""Finite complete-source refusal controls for the eight entry-header repair."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
PRODUCER = "60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
    output = args.output.absolute()
    assert output.parent.resolve(strict=True) == output.parent and not output.exists()
    output.mkdir()
    path = HERE / "source.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PRODUCER
    source = types.ModuleType("fixed_entry_parameter_source_for_controls")
    source.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),source.__dict__)
    watch = source.Inputs()
    watch.bind(path,PRODUCER)
    watch.bind(Path(__file__).resolve())
    parent = watch.bind(args.parent,source.PARENT["sha256"])
    candidate = watch.bind(args.candidate,source.SOURCE["sha256"])
    lock, dependencies = source.fixed(watch.bind)
    produced, forward = source.transform(parent,watch.bind)
    restored, reverse = source.inverse(candidate,watch.bind)
    assert produced == candidate and restored == parent
    gate = source.check_entry_parameters(candidate)
    assert gate["functions"] == 3485
    failures = []
    def reject(label, call):
        try:
            call()
        except ValueError:
            failures.append(dict(name=label,rejected=True,complete_exception=traceback.format_exc()))
        else:
            raise AssertionError("accepted required rejection: " + label)
    def changed_header(raw_source,name,new_header):
        functions = source.functions(raw_source)
        old = functions[name]
        header = old.splitlines(keepends=True)[0]
        functions[name] = new_header + old[len(header):]
        return source.HEADER + b"".join(functions.values())
    reject("unrepaired_complete_parent_has_exactly_eight_refusals",lambda:source.check_entry_parameters(parent))
    for row in lock["changed_functions"]:
        mutated = changed_header(candidate,row["name"],row["before_header"].encode())
        bad = [r["name"] for r in source.entry_inventory(mutated) if not r["same_ordered_names_and_types"]]
        assert bad == [row["name"]]
        reject("one_header_reverted_" + row["name"],lambda mutated=mutated:source.check_entry_parameters(mutated))
    all_functions = source.functions(candidate)
    untouched = next(name for name,body in all_functions.items() if name not in source.CHANGED
                     and source.HEAD.fullmatch(body.splitlines(keepends=True)[0])[2])
    original_header = all_functions[untouched].splitlines(keepends=True)[0]
    header = source.HEAD.fullmatch(original_header)
    declared = source.parameters(header[2])
    renamed = ",".join(name + ("_unbound_control" if i == 0 else "") + ":" + kind
                       for i,(name,kind) in enumerate(declared)).encode()
    mutated = changed_header(candidate,untouched,original_header[:header.start(2)] + renamed + original_header[header.end(2):])
    reject("uniform_gate_checks_an_unchanged_function_outside_the_eight",lambda:source.check_entry_parameters(mutated))
    row = lock["changed_functions"][0]
    header = row["after_header"].encode()
    parsed = source.HEAD.fullmatch(header)
    params = source.parameters(parsed[2])
    def with_parameters(parts):
        body = ",".join(name + ":" + kind for name,kind in parts).encode()
        return changed_header(candidate,row["name"],header[:parsed.start(2)] + body + header[parsed.end(2):])
    reject("same_names_in_wrong_order",lambda:source.check_entry_parameters(with_parameters(list(reversed(params)))))
    reject("entry_type_changed_only_in_header",lambda:source.check_entry_parameters(with_parameters([(params[0][0],"readbuf"),*params[1:]])))
    reject("one_formal_parameter_omitted",lambda:source.check_entry_parameters(with_parameters(params[:-1])))
    reject("one_formal_parameter_added",lambda:source.check_entry_parameters(with_parameters([*params,("extra_parameter_control","u64")])))
    reject("duplicate_formal_name",lambda:source.check_entry_parameters(with_parameters([(params[0][0],kind) for _,kind in params])))
    missing = header.replace(("entry(" + row["entry_block"] + ")").encode(),b"entry(absent_entry_control)")
    reject("declared_entry_missing",lambda:source.check_entry_parameters(changed_header(candidate,row["name"],missing)))
    duplicated = dict(all_functions)
    entry = b"block " + row["entry_block"].encode() + b"(" + row["entry_parameters"].encode() + b")\n"
    assert duplicated[row["name"]].count(entry) == 1
    duplicated[row["name"]] = duplicated[row["name"]].replace(entry,entry+entry,1)
    reject("duplicate_declared_entry_block",lambda:source.check_entry_parameters(source.HEADER+b"".join(duplicated.values())))
    reject("one_whole_function_omitted",lambda:source.check_entry_parameters(source.HEADER+b"".join(list(all_functions.values())[1:])))
    reject("one_whole_function_duplicated",lambda:source.check_entry_parameters(candidate+next(iter(all_functions.values()))))
    reject("extra_top_level_byte",lambda:source.check_entry_parameters(candidate+b"\n"))
    reject("truncated_complete_parent",lambda:source.transform(parent[:-1]))
    reject("truncated_complete_candidate_inverse",lambda:source.inverse(candidate[:-1]))
    changed = candidate.replace(b'{"value":0}',b'{"value":1}',1)
    assert changed != candidate
    reject("body_tampering_has_no_inverse",lambda:source.inverse(changed))
    reject("body_tampering_cannot_receive_full_proof",lambda:source.prove(parent,changed))
    def wrong_basis(path,expected=None):
        value = Path(path).read_bytes()
        return value+b"\n" if Path(path).name == "basis-source-checker.py" else value
    reject("original_checker_bytes_cannot_be_substituted_by_a_delegate",lambda:source.fixed(wrong_basis))
    physical = output / "physical-original"
    physical.write_bytes(b"complete unchanged physical input\n")
    observed = source.Inputs()
    observed.bind(physical)
    linked = output / "physical-symlink"
    linked.symlink_to(physical)
    reject("symbolic_input_link",lambda:source.Inputs().bind(linked))
    hard = output / "physical-hardlink"
    os.link(physical,hard)
    reject("shared_input_inode",lambda:source.Inputs().bind(hard))
    hard.unlink()
    physical.write_bytes(b"complete modified physical input\n")
    reject("bound_input_changed_after_read",observed.recheck)
    assert len(failures) == 28
    dependencies.recheck()
    watch.recheck()
    report = dict(schema="heptatorch.final3485.entry-parameter-controls.v1",
        status="PASS_COMPLETE_ENTRY_PARAMETER_SOURCE_CONTROLS_ONLY",
        parent=source.PARENT,source=source.SOURCE,producer_sha256=PRODUCER,
        positive_complete_forward_transforms=1,positive_complete_inverses=1,
        positive_complete_entry_function_census=gate["functions"],
        original_parent_refusals=[r["name"] for r in source.entry_inventory(parent) if not r["same_ordered_names_and_types"]],
        rejection_controls=len(failures),controls=failures,inputs=watch.records,
        all_original_source_inputs_unchanged=True,compiler_executed=False,native_executed=False,
        Torch_executed=False,original35_qualified=False,numerical_qualification_transferred=False)
    source.write(output/"report.json",source.encoded(report))
    print(json.dumps(dict(status=report["status"],rejection_controls=len(failures),
                         complete_entry_functions=gate["functions"]),sort_keys=True),flush=True)


if __name__ == "__main__":
    main()

