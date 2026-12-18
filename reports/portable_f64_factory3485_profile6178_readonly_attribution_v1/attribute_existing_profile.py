"""Read the already preserved 6178 cProfile output; never execute its producers."""
import ast
import hashlib
import json
import math
import pathlib
import stat

ROOT = pathlib.Path(__file__).resolve().parent
PROFILE = (14527428, "400bd4f7fe6714e2688bea642eedcf5c61f522417fb6bb4c5eabf3aae6f9f0ab")
PATTERN_FINDALL = "<method 'findall' of 're.Pattern' objects>"
SOURCE_INPUTS = [
    ("join3470", "/dev/shm/heptatorch-noalias-replay-cache-c10d-v1/basis/join3470.py", 20757, "40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3", ["functions"]),
    ("guard_relations", "/dev/shm/heptatorch-noalias-replay-cache-c10d-v1/basis/guard_relations.py", 14660, "e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf", ["funcs"]),
    ("factory_source", "/dev/shm/heptatorch-noalias-replay-cache-c10d-v1/basis/factory_source.py", 15231, "ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956", ["functions"]),
    ("entry_source", "/dev/shm/heptatorch-noalias-replay-cache-c10d-v1/basis/entry_source.py", 18806, "60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d", ["functions", "entry_inventory"]),
    ("source_checker", "/dev/shm/heptatorch-noalias-replay-cache-c10d-v1/basis/source_checker.py", 9493, "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7", ["functions", "check_function"]),
    ("dense_parser", "/dev/shm/heptatorch-ng6-broadcast3405-r158-v1/source/gates/basis-dense-parser.py", 18770, "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71", ["signature", "parse_source"]),
]


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1
    return {key: getattr(s, key) for key in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read_fixed(path, expected):
    before = physical(path)
    raw = path.read_bytes()
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == expected
    assert physical(path) == before
    return raw, dict(path=str(path), **pin(raw), physical_identity=before)


def wrapped_findall(code):
    return code.get("kind") == "python" and code.get("function") == "findall" and code.get("filename", "").endswith("/re/__init__.py")


def direct_findall(code):
    return code.get("description") == PATTERN_FINDALL


def measure(rows):
    return {"callcount": sum(row["callcount"] for row in rows),
            "self_seconds": math.fsum(row["inlinetime"] for row in rows),
            "cumulative_seconds": math.fsum(row["totaltime"] for row in rows)}


def source_snapshot():
    result = []
    for role, name, size, sha, functions in SOURCE_INPUTS:
        raw, record = read_fixed(pathlib.Path(name), (size, sha))
        lines = raw.decode().splitlines(keepends=True)
        selected = []
        for node in ast.parse(raw).body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in functions:
                body = "".join(lines[node.lineno - 1:node.end_lineno]).encode()
                selected.append(dict(name=node.name, first_line=node.lineno, end_line=node.end_lineno,
                                     **pin(body), complete_original_definition=body.decode()))
        assert sorted(row["name"] for row in selected) == sorted(functions)
        result.append(dict(role=role, original_source=record, selected_complete_definitions=selected))
    return result


def main():
    raw, input_record = read_fixed(ROOT / "all-call-timings.json", PROFILE)
    original = json.loads(raw)
    entries = original["entries"]
    assert original["entry_count"] == len(entries) == 5264
    assert original["diagnostic_only"] is True
    assert original["repeated_filename_and_line_code_objects_preserved"] is True
    assert original["original_reader_result_not_replaced_by_profile"] is True
    assert len({entry["index"] for entry in entries}) == len(entries)
    sources = source_snapshot()
    grouped = {}
    for entry in entries:
        code = entry["code"]
        if code["kind"] != "python":
            continue
        key = (code["function"], code["bytecode_sha256"])
        grouped.setdefault(key, []).append(entry)
    groups = []
    for (name, bytecode), rows in grouped.items():
        wrapped = [edge for row in rows for edge in row["calls"] or [] if wrapped_findall(edge["code"])]
        direct = [edge for row in rows for edge in row["calls"] or [] if direct_findall(edge["code"])]
        groups.append(dict(function=name, bytecode_sha256=bytecode, code_object_count=len(rows),
                           original_entry_indices=[row["index"] for row in rows],
                           original_code_objects=[row["code"] for row in rows],
                           all_filenames=sorted({row["code"]["filename"] for row in rows}),
                           totals=measure(rows), re_findall_edges=measure(wrapped),
                           direct_pattern_findall_edges=measure(direct)))
    groups.sort(key=lambda row: row["re_findall_edges"]["cumulative_seconds"] + row["direct_pattern_findall_edges"]["cumulative_seconds"], reverse=True)

    builtin = [entry for entry in entries if direct_findall(entry["code"])]
    wrapper = [entry for entry in entries if wrapped_findall(entry["code"])]
    assert len(builtin) == len(wrapper) == 1
    incoming = {}
    for name, predicate, original_entry in (("pattern_findall", direct_findall, builtin[0]), ("re_findall", wrapped_findall, wrapper[0])):
        edges = []
        for entry in entries:
            for edge in entry["calls"] or []:
                if predicate(edge["code"]):
                    edges.append(dict(caller_index=entry["index"], caller_code=entry["code"], original_edge=edge))
        totals = measure([row["original_edge"] for row in edges])
        assert totals["callcount"] == original_entry["callcount"]
        assert math.isclose(totals["cumulative_seconds"], original_entry["totaltime"], rel_tol=0, abs_tol=1e-10)
        incoming[name] = dict(original_entry=original_entry, edge_count=len(edges), complete_edges=edges, sum=totals)
    assert incoming["pattern_findall"]["edge_count"] == 64
    assert incoming["re_findall"]["edge_count"] == 185

    join = next(row for row in groups if row["bytecode_sha256"] == "91ca875c6c62bf94851a61178004efe7b67e1f1362a4c9e374750a6b9ada7790")
    dense = next(row for row in groups if row["bytecode_sha256"] == "81e5da1585ec59be938483d47e6257fd307b7dea3ddac490a843c9549812a2ac")
    selected_names = {"functions", "funcs", "bodies", "parse_source", "check_function", "entry_inventory"}
    selected = [entry for entry in entries if entry["code"].get("function") in selected_names]
    notes = [
        "This is a new read-only analysis of immutable old profiling files, not a new profiling, binding, compiler, HIA, Torch, numeric, pair, or profile execution.",
        "All original code-object identities, paths and entry indices are retained. Grouping by function name and bytecode digest is descriptive only; matching bytecode does not prove identical globals, source identity or interchangeable parsers.",
        "Cumulative parent and child times overlap. re.findall's cumulative 51.789925538 seconds includes re._compile and the pattern.findall edge of 48.824480141 seconds; it must not be added to the builtin's 51.610744775 seconds.",
        "The original profiler has no per-call raw-argument population or cache-hit observations. No numerical speedup, hit rate, warm-run timing, or total-budget acceptance follows from this report.",
        "join3470's current cache changes only the first match collection. The still-executed original re.findall(^fn) population check alone accounts for 9.639181793 cumulative seconds; the reported 31.522556717 total is not a removable cost.",
        "Dense parse_source returns fresh nested dicts, mutable sets and a list and checks unit-specific limits. Sharing its entire returned object or bypassing validation on a hit has not been proved equivalent.",
        "The narrow dense-parser candidate is caching only its three fixed regex collection expressions with exact raw bytes, fixed pattern/flags/tag and fresh outer lists, leaving every original require/count/header/arity/limit check active. This candidate has not been implemented or tested here.",
        "factory and entry functions use Match.start/end plus group0/group1 and full source reconstruction. Their safe candidate would need all four immutable match values and a fresh dict, while keeping every gap/count/header/reconstruction rejection; a two-group substitute is insufficient.",
        "check_function is a validator with name-dependent error text and per-block requirements. Whole-success memoization would suppress repeated checks; this report proposes no such replacement.",
        "The recovered profiler and source copies have new local physical identities, not the original execution's inode identity. All six source files and the preserved profiling bytes are reread unchanged below.",
    ]
    for row in sources:
        record = row["original_source"]
        data, after = read_fixed(pathlib.Path(record["path"]), (record["bytes"], record["sha256"]))
        assert after == record
        row["after"] = after
    _, after = read_fixed(ROOT / "all-call-timings.json", PROFILE)
    assert after == input_record
    result = dict(schema="heptatorch.pair633f.existing6178.readonly-cost-attribution.v1",
                  status="PASS_EXISTING_BYTES_AND_COMPLETE_CALL_EDGE_ATTRIBUTION_ONLY",
                  original_profile_input=input_record, original_profile_input_after=after,
                  original_entry_count=len(entries), sources=sources, groups=groups,
                  complete_regex_incoming_edges=incoming, selected_original_entries=selected,
                  join3470=join, dense_parser=dense, limitations=notes,
                  new_profiling_executed=False, source_producer_executed=False,
                  original_reader_executed=False, native_or_numeric_executed=False,
                  optimized_binding_or_pair_qualified=False)
    output = ROOT / "attribution-v1.json"
    assert not output.exists()
    blob = (json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    output.write_bytes(blob)
    assert output.read_bytes() == blob
    print(json.dumps(dict(status=result["status"], report=pin(blob),
                          join3470=join["totals"], join_uncached_census=join["re_findall_edges"],
                          dense_parser=dense["totals"], dense_regex=dense["re_findall_edges"],
                          dense_direct_regex=dense["direct_pattern_findall_edges"],
                          complete_regex_incoming_edge_counts={k: v["edge_count"] for k,v in incoming.items()}), sort_keys=True))


if __name__ == "__main__":
    main()
