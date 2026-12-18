"""Exercise real source admission and capability-provenance refusals."""
import argparse
import json
from pathlib import Path
import sys
import types


def load(path):
    module = types.ModuleType("public60029_source_controls_target")
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--producer", type=Path, required=True)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = load(args.producer)
    source.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and __debug__ and not sys.flags.optimize, "isolated asserted source controls")
    args.output.mkdir()
    watch = source.Inputs()
    for path in source.source_paths(): watch.bind(path)
    watch.bind(Path(__file__).resolve())
    parent = watch.bind(args.parent, source.PARENT["sha256"])
    candidate = watch.bind(args.candidate, source.SOURCE["sha256"])
    produced, positive = source.transform(parent, watch.bind)
    restored, inverse = source.inverse(candidate, watch.bind)
    source.need(produced == candidate and restored == parent, "actual complete source positive and inverse")
    entry, specialize = source.modules(watch)
    functions = entry.functions(parent)
    helpers = {name: functions[name] for name in source.HELPERS}
    refusals = []
    def refused(name, callback, mutated):
        out = args.output / name
        out.mkdir()
        source.write(out / "mutation.bin", mutated)
        try:
            callback()
        except ValueError as error:
            result = dict(name=name, status="REFUSED", exception=str(error), whole_mutation=source.pin(mutated))
            source.write(out / "result.json", source.encoded(result))
            refusals.append(result)
        else:
            raise AssertionError("required source refusal did not occur: " + name)
    def helper_change(name, helper, old, new):
        raw = helpers[helper]
        source.need(raw.count(old) == 1, "one specific capability mutation")
        changed = raw.replace(old, new)
        values = dict(helpers)
        values[helper] = changed
        refused(name, lambda: specialize.derive(functions["command"], values, functions["getr"]), changed)
    helper_change("01_scratch_consumed_in_reachable_body", source.HELPERS[2],
                  b'  v7:u64 = call(v0,v4) {"function":"getr"}\n',
                  b'  scratch_use:usize = buffer.len(v3)\n  v7:u64 = call(v0,v4) {"function":"getr"}\n')
    helper_change("02_output_state_tail_arguments_swapped", source.HELPERS[0],
                  b'call(v85,v86,v87,v88,v89,v90,v91)', b'call(v85,v87,v86,v88,v89,v90,v91)')
    helper_change("03_scratch_alias_tail_substitution", source.HELPERS[1],
                  b'call(v29,v30,v31,v32,v33,v34,v35)', b'call(v29,v30,v31,v31,v33,v34,v35)')
    helper_change("04_tail_return_discarded", source.HELPERS[1], b'  ret(v36)\n', b'  ret(v35)\n')
    command = functions["command"].replace(b'const() {"value":60029}', b'const() {"value":60028}')
    refused("05_factory_selector_changed", lambda: specialize.derive(command, helpers, functions["getr"]), command)
    reader = functions["getr"].replace(b'  v2:u64 = const() {"value":0}\n', b'  read_effect:u64 = call(v0,v1) {"function":"external_effect"}\n  v2:u64 = const() {"value":0}\n')
    refused("06_reader_has_side_effecting_call", lambda: specialize.derive(functions["command"], helpers, reader), reader)
    refused("07_original_aliased_source_as_candidate", lambda: source.inverse(parent, watch.bind), parent)
    current = entry.functions(candidate)
    changes = (
        ("08_factory_parser_argument_replaced", b'call(ff_body_v399,ff_body_v401,ff_body_v407,ff_body_v408,ff_body_v405)', b'call(ff_body_v399,ff_body_v401,ff_body_v408,ff_body_v407,ff_body_v405)'),
        ("09_final_response_pointer_replaced", b'  ret(ff_body_v1676)\n', b'  ret(ff_body_v1653)\n'),
        ("10_original_error_guard_changed", b'compare.ne(ff_body_v1613,ff_body_v1612)', b'compare.eq(ff_body_v1613,ff_body_v1612)'),
    )
    for name, old, new in changes:
        source.need(current["command"].count(old) == 1, "one exact preserved instruction mutation")
        mutated = candidate.replace(old, new)
        refused(name, lambda mutated=mutated: source.inverse(mutated, watch.bind), mutated)
    different = candidate.replace(functions["terror"], functions["terror"].replace(b'  ret(v13)\n', b'  ret(v11)\n'))
    source.need(different != candidate, "original complete error helper mutation")
    refused("11_unchanged_original_function_changed", lambda: source.inverse(different, watch.bind), different)
    watch.recheck()
    report = dict(status="PASS_PUBLIC60029_SOURCE_AND_CAPABILITY_PROVENANCE_CONTROLS_ONLY", positive_cases=1,
                  required_refusals=len(refusals), refusals=refusals, parent=source.PARENT, source=source.SOURCE,
                  positive=positive, inverse=inverse, inputs=watch.records, all_complete_inputs_unchanged=True,
                  compiler_executed=False, native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
    source.need(len(refusals) == 11, "all required refusal populations")
    source.write(args.output / "report.json", source.encoded(report))
    print(json.dumps({key: report[key] for key in ("status", "positive_cases", "required_refusals", "source")}, sort_keys=True), flush=True)


if __name__ == "__main__": main()
