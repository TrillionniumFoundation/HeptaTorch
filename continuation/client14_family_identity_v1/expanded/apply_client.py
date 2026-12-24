#!/usr/bin/env python3
"""Compose reviewed scalar, unary and comparison interfaces over one complete client."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/client14_family_identity_v1/expanded/"


def bootstrap(repository, input_path, digest):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if path != root / PREFIX / "input.json":
        raise ValueError("fixed complete input path")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("caller-bound whole input SHA256")
    value = json.loads(raw)
    pin = value["common"]
    file = root / pin["path"]
    body = file.read_bytes()
    expected = dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                    blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest())
    if {key: pin[key] for key in expected} != expected:
        raise ValueError("whole original public utility identity")
    A = types.ModuleType("fixed_i64_rankn_original_utility")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir(), "canonical current repository")
    custody.read(file, pin, 1 << 20)
    A.need(A.same(A.decode(custody.read(path)), value), "strict whole current input")
    A.need(value["schema"] == "heptatorch.i64-expanded-public-client.input.v1", "fixed input schema")
    A.need(Path(__file__).absolute() == root / value["program"]["path"], "fixed current program path")
    custody.read(Path(__file__).absolute(), value["program"], 1 << 20)
    return A, custody, root, value


FAMILIES = ("scalar", "unary", "comparison")


def read_json(A, custody, root, pin):
    return A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))


def load_fixed(A, custody, root, pin, tag):
    path = A.relative(root, pin["path"])
    return A.load_module(custody.read(path, pin, 1 << 20), path, tag)


def literal_edits(family, delta):
    if family == "scalar":
        return [dict(file=delta["target"], before=e["before"], after=e["after"])
                for e in delta["edits"]]
    if family == "unary":
        return [dict(file=row["path"], before=e["before"], after=e["after"])
                for row in delta["files"] for e in row["literal_edits"]]
    if family == "comparison":
        return [dict(file=e["file"], before=e["before"], after=e["after"])
                for e in delta["routes"]]
    raise ValueError("unknown exact interface family")


def normalize(A, family, before14, edits):
    records = []
    for index, edit in enumerate(edits):
        old, new = edit["before"].encode(), edit["after"].encode()
        raw = before14[edit["file"]]
        A.need(old and old != new and old.isascii() and new.isascii()
               and raw.count(old) == 1, "one exact common original literal")
        left = 0
        while left < len(old) and left < len(new) and old[left] == new[left]:
            left += 1
        right = 0
        while (right < len(old) - left and right < len(new) - left
               and old[len(old) - right - 1] == new[len(new) - right - 1]):
            right += 1
        start = raw.index(old) + left
        before = old[left:len(old) - right]
        after = new[left:len(new) - right]
        A.need(before != after, "nonempty normalized edit")
        records.append(dict(family=family, index=index, file=edit["file"],
                            start=start, end=start + len(before),
                            before=before.decode(), after=after.decode(),
                            original_literal_before=A.identity(old),
                            original_literal_after=A.identity(new)))
    return records


def splice(A, before14, records):
    result = {}
    for name, raw in before14.items():
        edits = sorted((r for r in records if r["file"] == name),
                       key=lambda r: (r["start"], r["end"]))
        pieces, position, previous_start = [], 0, None
        for edit in edits:
            start, end = edit["start"], edit["end"]
            A.need(type(start) is int and type(end) is int
                   and 0 <= position <= start <= end <= len(raw)
                   and start != previous_start, "nonoverlapping original byte intervals")
            A.need(raw[start:end] == edit["before"].encode(), "complete original interval")
            pieces.extend((raw[position:start], edit["after"].encode()))
            position, previous_start = end, start
        pieces.append(raw[position:])
        result[name] = b"".join(pieces)
    return result


def full_inverse(A, before14, after14, records):
    inverse = dict(after14)
    for name in before14:
        shift, positions = 0, []
        for edit in sorted((r for r in records if r["file"] == name), key=lambda r: r["start"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            positions.append((edit["start"] + shift, old, new))
            shift += len(new) - len(old)
        for start, old, new in reversed(positions):
            raw = inverse[name]
            A.need(raw[start:start + len(new)] == new, "entire inserted inverse interval")
            inverse[name] = raw[:start] + old + raw[start + len(new):]
        A.need(inverse[name] == before14[name], "complete original fourteen-file inverse")


def derive_expanded_client(A, custody, repository, I, before14):
    root = Path(repository).absolute()
    plan = read_json(A, custody, root, I["composition"])
    A.need(I["schema"] == "heptatorch.i64-expanded-public-client.input.v1"
           and plan["schema"] == "heptatorch.i64-expanded-public-client.disjoint-composition.v1",
           "fixed expanded input and original-interval composition schemas")
    A.need(type(before14) is dict and len(before14) == 14
           and set(before14) == set(I["source_files"]) == set(plan["common_before"])
           and set(before14) == set(plan["after"]), "complete common original fourteen modules")
    for name, raw in before14.items():
        A.need(type(raw) is bytes and A.same(A.identity(raw), plan["common_before"][name]),
               "exact complete common original module " + name)
    A.need(set(I["families"]) == set(plan["families"]) == set(FAMILIES),
           "three exact independent interface families")
    inputs, independent, reports, intervals, original_hia = {}, {}, {}, [], {}
    for family in FAMILIES:
        pin = I["families"][family]
        A.need(A.same(pin, plan["families"][family]["input"]), "exact standalone input pin")
        current = read_json(A, custody, root, pin)
        inputs[family] = current
        A.need(A.same(current["common"], I["common"])
               and A.same(current["parent_controls"], I["parent_controls"])
               and A.same(current["source_files"], I["source_files"])
               and A.same(current["delta"], plan["families"][family]["delta"]),
               "all families use the same complete original14 and utility")
        module = load_fixed(A, custody, root, current["program"], "expanded_" + family + "_apply")
        if family == "scalar":
            final14, source = module.derive_scalar_client(A, custody, root, current, before14)
        elif family == "unary":
            final14, source, hia = module.derive_unary_client(A, custody, root, current, before14)
            original_hia[family] = A.decode(A.encode(hia))
        else:
            final14, source = module.derive_comparison_client(A, custody, root, current, before14)
        independent[family], reports[family] = final14, A.decode(A.encode(source))
        delta = read_json(A, custody, root, current["delta"])
        A.need(A.same(delta["before"], plan["common_before"])
               and A.same(delta["after"], plan["families"][family]["standalone_after"]),
               "complete exact standalone before/after endpoints")
        edits = literal_edits(family, delta)
        A.need(len(edits) == {"scalar": 3, "unary": 6, "comparison": 4}[family]
               == plan["families"][family]["literal_groups"], "all original literal groups")
        records = normalize(A, family, before14, edits)
        A.need(splice(A, before14, records) == final14,
               "normalized intervals reproduce all complete standalone fourteen modules")
        full_inverse(A, before14, final14, records)
        intervals.extend(records)
    A.need(len(intervals) == 13 and A.same(intervals, plan["intervals"]),
           "all thirteen exact independently derived original-byte intervals")
    after14 = splice(A, before14, intervals)
    full_inverse(A, before14, after14, intervals)
    A.need(A.same({name: A.identity(raw) for name, raw in after14.items()}, plan["after"]),
           "entire combined fourteen-file endpoint")
    changed = [name for name in before14 if before14[name] != after14[name]]
    A.need(changed == plan["changed_files"] and len(changed) == 4
           and set(I["candidate_sources"]) == set(plan["candidate_sources"]) == set(changed),
           "exact four changed modules and ten original modules")
    for name, pin in I["candidate_sources"].items():
        A.need(A.same(pin, plan["candidate_sources"][name])
               and custody.read(A.relative(root, pin["path"]), pin, 1 << 20) == after14[name],
               "complete combined source carrier " + name)
    for name, raw in after14.items():
        compile(raw, name, "exec", dont_inherit=True, optimize=0)

    parent = load_fixed(A, custody, root, I["parent_controls"], "expanded_parent_controls")
    original_bodies = parent.existing_bodies(before14)
    expected_bodies, replacements, additions = dict(original_bodies), {}, {}
    for family in FAMILIES:
        bodies = parent.existing_bodies(independent[family])
        A.need(set(original_bodies) <= set(bodies), "no removed complete standalone callables")
        for key, body in bodies.items():
            if key in original_bodies and body != original_bodies[key]:
                A.need(key not in replacements, "independent families cannot replace the same callable")
                replacements[key] = family
                expected_bodies[key] = body
            elif key not in original_bodies:
                A.need(key not in additions, "independent families cannot add the same callable")
                additions[key] = family
                expected_bodies[key] = body
    T = "heptatorch/_tensor.py"
    A.need(set(replacements) == {(T, "Tensor", "_binary", ()),
                                 (T, "Tensor", "__neg__", ()), (T, "Tensor", "abs", ())}
           and len(additions) == 24, "exact three revised and twenty-four added callables")
    A.need(parent.existing_bodies(after14) == expected_bodies,
           "complete combined callable AST equals the independent family union")

    scalar = load_fixed(A, custody, root, inputs["scalar"]["controls"], "expanded_scalar_controls")
    pairs = load_fixed(A, custody, root, inputs["scalar"]["tensor_controls"], "expanded_pair_controls")
    unary = load_fixed(A, custody, root, inputs["unary"]["controls"], "expanded_unary_controls")
    comparison = load_fixed(A, custody, root, inputs["comparison"]["controls"], "expanded_comparison_controls")
    merged = dict(
        legacy_binary=parent.exercise_routes(after14, "expanded_old_eight"),
        tensor_pairs=pairs.exercise(parent, after14, "expanded_pair95", repaired=True),
        scalar=scalar.exercise(parent, after14, "expanded_scalar302", enabled=True),
        unary=unary.exercise(parent, after14, "expanded_unary361", candidate=True),
        comparison=comparison.exercise(parent, after14, "expanded_comparison469"))
    standalone_domains = dict(
        legacy_binary=reports["scalar"]["legacy_eight_routes"],
        tensor_pairs=reports["scalar"]["unaffected_tensor_routes95"],
        scalar=reports["scalar"]["candidate_scalar"],
        unary=reports["unary"]["current_unary_SOURCE"],
        comparison=reports["comparison"]["current_comparison_SOURCE"])
    A.need(A.same(merged, standalone_domains),
           "all complete combined observations equal the independent standalone observations")
    population = dict(legacy_binary=merged["legacy_binary"]["all_controls"],
                      tensor_pairs=merged["tensor_pairs"]["controls"],
                      scalar=merged["scalar"]["controls"], unary=merged["unary"]["controls"],
                      comparison=merged["comparison"]["all_controls"])
    A.need(population == dict(legacy_binary=396, tensor_pairs=95, scalar=302,
                              unary=361, comparison=469) and sum(population.values()) == 1623,
           "all exact five combined SOURCE domains")
    source = dict(
        schema="heptatorch.i64-expanded-public-client.source-controls.v1",
        status="PASS_COMPLETE_EXPANDED_I64_CLIENT_SOURCE_ONLY",
        complete_before14=plan["common_before"], complete_after14=plan["after"],
        standalone_families=reports, original_unary_HIA_source=original_hia,
        complete_original_intervals=intervals, complete_forward_inverse=True,
        all14_combined_modules_compiled=True, changed_modules=changed,
        unchanged_module_count=10,
        changed_existing_callables=A.decode(A.encode(list(replacements))),
        added_callables=A.decode(A.encode(list(additions))),
        complete_callable_union_verified=True,
        merged_controls=merged, merged_population=population, merged_control_total=1623,
        standalone_observations_equal_combined=True,
        original_rankn101_retained_on_common_baseline_and_unary_comparison_candidates=True,
        six_old_scalar_refusals_deliberately_expanded=True,
        raw_literal_application_order_commutes_claimed=False,
        actual_HIA=False, actual_Torch=False, numeric_qualification=False,
        full_PyTorch_qualification=False)
    A.need(A.same(A.decode(A.encode(source)), source), "complete JSON-native combined SOURCE result")
    custody.stable()
    return after14, source


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for field in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual isolated CPython3.12 -I -S -B required")
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh separate actual SOURCE output")
    A.need(root != output and root not in output.parents and output not in root.parents,
           "source output cannot overlap original repository")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-expanded-public-client.actual-source.v1",
                  status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False,
                  actual_Torch=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False, current_source_only=True)
    failure = None
    try:
        A.need(type(I["source_files"]) is dict and len(I["source_files"]) == 14,
               "all complete fixed original source carriers")
        before14 = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                    for name, pin in I["source_files"].items()}
        after14, source = derive_expanded_client(A, custody, root, I, before14)
        output_pins = {name: A.put(A.relative(output / "client14", name), raw)
                       for name, raw in after14.items()}
        A.need(A.inventory(output / "client14") == sorted(after14),
               "exact complete emitted fourteen-file client")
        reread = {name: custody.read(A.relative(output / "client14", name), pin, 1 << 20)
                  for name, pin in output_pins.items()}
        A.need(reread == after14, "all complete written client source readback")
        custody.stable()
        report.update(status="PASS_ACTUAL_EXPANDED_I64_CLIENT_SOURCE_ONLY",
                      complete_controls=source, complete_client14=output_pins,
                      complete_input_custody=A.decode(A.encode(custody.files)))
    except BaseException as error:
        failure = error
        report.update(status="FAIL_ACTUAL_EXPANDED_I64_CLIENT_SOURCE",
                      error=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
    complete_report = (json.dumps(report, sort_keys=True, separators=(",", ":"),
                                  allow_nan=False) + "\n").encode()
    A.need(A.same(A.decode(complete_report), report), "entire compact report roundtrip")
    pin = A.put(output / "report.json", complete_report)
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
