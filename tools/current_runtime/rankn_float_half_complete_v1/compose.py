#!/usr/bin/env python3
"""Compose three complete floating/half extensions with exact whole-parent inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source file: " + str(path))
    raw = path.read_bytes()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size,
         "complete stable source file: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed entire source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique complete HIA function population")
    return result


def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def renamed(command, alias):
    need(command.startswith(b"fn command(") and command.count(b"fn command(") == 1,
         "one whole command definition")
    return command.replace(b"fn command(", ("fn " + alias + "(").encode("ascii"), 1)


def compose(parent_paths=None):
    need(__debug__, "assertions enabled")
    captured, inherited = {}, {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        record = dict(bytes=len(raw), sha256=sha(raw))
        need(str(path) not in captured or captured[str(path)] == record, "consistent captured source")
        captured[str(path)] = record
        return raw

    contract = json.loads(capture(HERE / "parents.json"))
    need(contract["schema"] == "heptatorch.rankn-float-half-complete.parents.v1",
         "explicit three-parent source contract")
    need(contract["base_functions"] == 1593 and contract["functions"] == 1646,
         "complete base and successor populations")
    entries = contract["parents"]
    need([entry["name"] for entry in entries] == ["copysign", "half_compare", "half_classify"],
         "explicit extension layering order")
    if parent_paths is not None:
        need(set(parent_paths) == {entry["name"] for entry in entries},
             "all three complete pinned standalone aggregates required together")
    originals, maps, tails, common = {}, {}, {}, None
    all_added = []
    for entry in entries:
        name = entry["name"]
        directory = HERE.parent / entry["directory"]
        profile = json.loads(capture(directory / "profile.json", entry["profile_sha256"]))
        need(profile["source_sha256"] == entry["source_sha256"]
             and profile["functions"] == entry["functions"]
             and profile["parent_source_sha256"] == contract["base_source_sha256"]
             and profile["complete_parent_inverse"] is True
             and profile["runtime_qualified"] is False
             and profile["full_pytorch_rewrite_complete"] is False,
             "entire fixed standalone profile and finite scope")
        composer_path = directory / "compose.py"
        composer_raw = capture(composer_path, entry["composer_sha256"])
        need(profile["composer_sha256"] == entry["composer_sha256"], "profile/composer identity")
        capture(directory / "derive.py", profile["derivation_sha256"])
        for relative, expected in profile["hia_sources"].items():
            capture(directory / relative, expected)
        if parent_paths is None:
            raw, prior = load(composer_path, composer_raw, "half_complete_" + name).compose()
            need(prior["complete_parent_inverse"] is True, "whole standalone predecessor inverse")
            for path, record in {**prior["parent_inputs"], **prior["inputs"]}.items():
                need(path not in inherited or inherited[path] == record,
                     "same source identity across complete ancestors")
                inherited[path] = record
        else:
            raw = capture(parent_paths[name], entry["source_sha256"])
        need(sha(raw) == entry["source_sha256"] and len(raw) == profile["source_bytes"],
             "entire fixed standalone aggregate")
        bodies = functions(raw)
        need(len(bodies) == entry["functions"], "standalone function census")
        names = entry["added_functions"]
        need(len(names) == entry["functions"] - contract["base_functions"]
             and len(set(names)) == len(names) and not set(names).intersection(all_added),
             "disjoint complete extension function populations")
        need(names[0] == entry["fallback_alias"], "complete old dispatcher is first added function")
        for added in names:
            need(bodies[added] == capture(directory / "added" / (added + ".hepta"),
                                         profile["hia_sources"]["added/" + added + ".hepta"]),
                 "exact entire added function")
        before = capture(directory / "before/command.hepta")
        after = capture(directory / "after/command.hepta")
        need(bodies["command"] == after and bodies[entry["fallback_alias"]] == renamed(before, entry["fallback_alias"]),
             "standalone dispatcher and complete fallback")
        tail = b"".join(bodies[added] for added in names)
        need(raw.endswith(tail), "entire extension tail in declared order")
        prefix = raw[:-len(tail)]
        need(prefix.count(after) == 1, "one exact standalone dispatcher")
        recovered = prefix.replace(after, before, 1)
        need(sha(recovered) == contract["base_source_sha256"], "whole base inverse from standalone")
        if common is None:
            common = recovered
        else:
            need(recovered == common, "all three entire base images byte-identical")
        need(len(functions(recovered)) == contract["base_functions"], "complete common base census")
        originals[name], maps[name], tails[name] = raw, bodies, tail
        all_added.extend(names)

    common_map = functions(common)
    need(len(all_added) == 53 and not set(all_added).intersection(common_map),
         "exact disjoint 53-function addition")
    source = originals["copysign"]
    patched_aliases, composed_tails = {}, [tails["copysign"]]
    for entry in entries[1:]:
        name, alias = entry["name"], entry["fallback_alias"]
        current_command = functions(source)["command"]
        need(source.count(current_command) == 1, "one whole current dispatcher")
        alias_before = maps[name][alias]
        alias_after = renamed(current_command, alias)
        need(functions(alias_after) == {alias: alias_after}, "one renamed entire dispatcher")
        tail = tails[name]
        need(tail.count(alias_before) == 1, "one exact fallback body in standalone tail")
        patched_tail = tail.replace(alias_before, alias_after, 1)
        source = source.replace(current_command, maps[name]["command"], 1) + patched_tail
        patched_aliases[alias] = dict(before=alias_before, after=alias_after)
        composed_tails.append(patched_tail)

    current = functions(source)
    need(len(current) == contract["functions"]
         and set(current) == set(common_map) | set(all_added), "complete successor function population")
    need([name for name in common_map if common_map[name] != current[name]] == ["command"],
         "all 1592 other original base functions byte-identical")
    need(set(patched_aliases) == {"rankn_half_compare_previous_command", "rankn_half_classify_previous_command"},
         "exactly the two explicit new fallback aliases changed")
    for entry in entries:
        for name in entry["added_functions"]:
            expected = patched_aliases[name]["after"] if name in patched_aliases else maps[entry["name"]][name]
            need(current[name] == expected, "entire numeric/layout/lifetime function unchanged: " + name)
    combined_tail = b"".join(composed_tails)
    need(source.endswith(combined_tail), "exact complete combined tail")
    prefix = source[:-len(combined_tail)]
    final_command = current["command"]
    need(prefix.count(final_command) == 1, "one complete final dispatcher in common prefix")
    need(prefix.replace(final_command, common_map["command"], 1) == common,
         "complete byte inverse to common1593 base")

    inverses = {}
    for entry in entries:
        name = entry["name"]
        recovered_tail = b"".join(current[added] for added in entry["added_functions"])
        alias = entry["fallback_alias"]
        if alias in patched_aliases:
            patch = patched_aliases[alias]
            need(recovered_tail.count(patch["after"]) == 1, "one explicit changed fallback in inverse")
            recovered_tail = recovered_tail.replace(patch["after"], patch["before"], 1)
        recovered = prefix.replace(final_command, maps[name]["command"], 1) + recovered_tail
        need(recovered == originals[name], "entire source byte inverse to standalone " + name)
        inverses[name] = dict(source_sha256=sha(recovered), source_bytes=len(recovered),
                              functions=entry["functions"], entire_byte_inverse=True)
    for entry, dispatcher in zip(entries, ("rankn_half_compare_previous_command",
                                           "rankn_half_classify_previous_command", "command")):
        body = current[dispatcher]
        for handler in entry["handlers"]:
            need(body.count(('"function":"' + handler + '"').encode()) == 1,
                 "one explicit final route to " + handler)
        need(body.count(('"function":"' + entry["fallback_alias"] + '"').encode()) == 1,
             "one explicit whole previous dispatcher route")
    for name in all_added:
        body = current[name]
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        parameters = [parameter.split(b":", 1)[0] for signature in
            re.findall(rb"^block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)$", body, re.M)
            for parameter in signature.split(b",") if parameter]
        need(len(assigned + parameters) == len(set(assigned + parameters)), "complete unique SSA definitions")
    for path, record in {**inherited, **captured}.items():
        need(len(read(Path(path), record["sha256"])) == record["bytes"], "all complete source inputs unchanged")
    return source, dict(schema="heptatorch.rankn-float-half-complete.source-admission.v1",
        status="PASS_THREE_COMPLETE_STANDALONE_AND_BASE_BYTE_INVERSES",
        source_sha256=sha(source), source_bytes=len(source), functions=len(current),
        parent_functions=1593, parent_source_sha256=contract["base_source_sha256"],
        complete_parent_inverse=True, standalone_inverses=inverses,
        changed_parent_functions=["command"], unchanged_parent_functions=1592,
        added_functions=all_added, changed_extension_functions=list(patched_aliases),
        patch_kind="complete fallback dispatcher renaming only",
        all_other_extension_function_bodies_unchanged=True,
        dispatcher_layers=[entry["name"] for entry in entries],
        added_opcodes=[175, 176, 177, 178, 179, 180], maximum_rank=64, cpu_only=True,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        parent_mode="three entire fixed aggregates" if parent_paths else "complete standalone ancestries",
        inputs=captured, parent_inputs=inherited)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copysign", type=Path)
    parser.add_argument("--half-compare", type=Path)
    parser.add_argument("--half-classify", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    options = dict(copysign=args.copysign, half_compare=args.half_compare, half_classify=args.half_classify)
    need(all(value is not None for value in options.values()) or all(value is None for value in options.values()),
         "supply all three complete parents or reconstruct every ancestor")
    source, report = compose(options if args.copysign is not None else None)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
