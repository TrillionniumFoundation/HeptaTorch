"""Exact source-domain bridge for the original35 on Bool2044.

Historical source is an explicit ancestor only. Actual build/body identities
are never projected to800. The original full Owner checker and every original
numeric/transition/refusal predicate remain unchanged. Recorded journals must
also satisfy the finite rank/public/offset domain used by this source proof.
"""
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import stat
from binding import ROOT, FUNCTION, require, sha

HERE = Path(__file__).resolve().parent
DOMAIN = {"bytes":111260,"sha256":"56fae203fe37e041f1c521458402d1098b1fbf80eff4b9964a00f592685818b5","git_blob_sha1":"14816a9e50927b59adc725c95581dc930f8697ce"}
OLD_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
OLD_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
SOURCE = "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a"
IMAGE = "061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14"
ROUTE_ROOTS = ("private_tensor", "so_tensor_live", "getw", "dptr", "so_slot_lookup",
               "so_storage_live", "so_version_live", "so_uget",
               "so_f64_empty_offset_live", "graph_collect", "terror")


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def checked(path, expected, inputs):
    raw = inputs.bind(path, expected["sha256"])
    require(pin(raw) == {key: expected[key] for key in ("bytes", "sha256", "git_blob_sha1")},
            "complete frozen source-domain input: " + str(path))
    return raw


def functions(raw, expected):
    matches = list(FUNCTION.finditer(raw))
    require(len(matches) == expected, "whole source-domain function count")
    names = [m[2].decode("ascii") for m in matches]
    bodies = {m[2].decode("ascii"): m[1] for m in matches}
    require(len(bodies) == expected
            and raw[:matches[0].start()] + b"".join(bodies[name] for name in names) == raw,
            "complete ordered source-domain bodies, no skipped bytes")
    return bodies


def source_domain(build, bodies, inputs):
    table = json.loads(checked(HERE / "source-domain.json", DOMAIN, inputs))
    require(table["schema"] == "heptatorch.successor2044.original35-source-domain.v1"
            and table["status"] == "FROZEN_SOURCE_RELATION_NOT_RUNTIME_RESULT",
            "exact source-domain contract")
    require((build["source_sha256"], build["native_sha256"], build["functions"], build["units_planned"])
            == (SOURCE, IMAGE, 2044, 37), "actual complete successor build; no historical build projection")
    old_raw = checked(ROOT / table["ancestor_source"]["path"], table["ancestor_source"], inputs)
    new_raw = checked(ROOT / table["candidate_source"]["path"], table["candidate_source"], inputs)
    ancestor = functions(old_raw, 800)
    current = functions(new_raw, 2044)
    require(sha(old_raw) == OLD_SOURCE and sha(new_raw) == SOURCE and current == bodies,
            "actual admitted bodies equal the entire frozen current source")
    for name, row in table["source_bodies"].items():
        require(name in current and pin(current[name]) == row["after"],
                "complete current source-domain body: " + name)
        if row["before"] is not None:
            require(name in ancestor and pin(ancestor[name]) == row["before"]
                    and row["unchanged"] is (ancestor[name] == current[name]),
                    "complete explicit ancestor/current distinction: " + name)
        else:
            require(name not in ancestor and row["unchanged"] is False,
                    "explicitly added current helper: " + name)
    closure, pending = set(), list(ROUTE_ROOTS)
    while pending:
        name = pending.pop()
        if name in closure or name not in ancestor:
            continue
        closure.add(name)
        pending.extend(x.decode("ascii") for x in re.findall(rb'"function":"([^"]+)"', ancestor[name])
                       if x.decode("ascii") in ancestor)
    require(sorted(closure) == table["original_release_and_private_lookup_closure"]
            and len(closure) == 53, "complete original release/private lookup closure")
    same = sorted(name for name in closure if ancestor[name] == current[name])
    changed = sorted(closure - set(same))
    require(len(same) == 48 and changed == ["private_tensor", "retained_row_release_original",
            "so_saved_live", "so_tensor_live", "to_view_base_release"],
            "all five changed private/release dependencies remain explicit")
    whole = []
    for row in table["whole_adaptations"]:
        a, b = ancestor[row["before_name"]], current[row["after_name"]]
        require(a == row["before"]["text"].encode() and b == row["after"]["text"].encode()
                and pin(a) == {k: row["before"][k] for k in pin(a)}
                and pin(b) == {k: row["after"][k] for k in pin(b)}, "whole source inverse endpoints")
        forward, inverse = a, b
        for edit in row["edits"]:
            before, after = edit["before"].encode(), edit["after"].encode()
            require(forward.count(before) == edit["count"], "unique whole source forward site")
            forward = forward.replace(before, after)
        for edit in reversed(row["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            require(inverse.count(after) == edit["count"], "unique whole source inverse site")
            inverse = inverse.replace(after, before)
        require(forward == b and inverse == a, "complete source forward and inverse equality")
        whole.append(dict(before=row["before_name"], after=row["after_name"],
                          edits=len(row["edits"]), whole_bytes_equal=True))
    require(len(whole) == 7 and sum(x["edits"] for x in whole) == 8,
            "all seven complete source relations and eight edit sites")
    for relative, expected in table["existing_domain_sources"].items():
        checked(ROOT / relative, expected, inputs)
    proof = dict(schema=table["schema"], status="PASS_SOURCE_RELATION_ONLY",
        ancestor_source_sha256=OLD_SOURCE, current_source_sha256=SOURCE,
        current_native_sha256=IMAGE, current_functions=2044, current_units=37,
        complete_body_pins=table["source_bodies"], original_route_functions=53,
        unchanged_route_functions=48, changed_route_functions=changed, whole_adaptations=whole,
        frozen_conditions=table["conditions"],
        original_owner_rank_public_dtype_predicates_unchanged=True,
        new_recorded_offset_domain_must_pass=True, recorded_domain_pass=None,
        all75_changed_body_semantics_equated=False, numerical_qualification_transferred=False,
        native_executed_by_source_check=False, Torch_executed_by_source_check=False)
    return ancestor, table, proof


def checked_viewinfo(build, bodies, published_pins, names, inputs):
    ancestor, table, proof = source_domain(build, bodies, inputs)
    require(list(names) == table["viewinfo_roots"], "all original six ViewInfo root functions")
    observed = {}
    for name in names:
        require(sha(ancestor[name]) == published_pins[name],
                "unchanged published ancestral ViewInfo root body: " + name)
        observed[name] = sha(bodies[name])
    return observed, proof


def recorded_domain(rows, journal_root, inputs):
    """Read every original compressed snapshot and event, without rewriting it."""
    journal_root = Path(journal_root).resolve(strict=True)
    require(len(rows) == 35 and not journal_root.is_symlink(), "all35 real journal roots")
    directories, files, results = set(), set(), []
    total_frames = total_snapshots = 0
    for row in rows:
        observation = row["private_node_observer"]
        directory = Path(observation["snapshot_directory"]).absolute()
        require(directory.resolve(strict=True) == directory and directory.parent == journal_root
                and directory not in directories
                and directory.name == sha(row["case"].encode())[:16],
                "exact distinct case-addressed original journal directory")
        event_path, snapshot_path = directory / "events.json", directory / "snapshots.jsonl.gz"
        for path in (event_path, snapshot_path):
            state = path.lstat()
            require(stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
                    "ordinary single-link original journal file")
        event_raw = inputs.bind(event_path)
        events = json.loads(event_raw)
        require(isinstance(events, list) and len(events) == observation["frames_checked"],
                "all complete actual original35 events")
        wanted = set()
        for event in events:
            require(event.get("error") is None, "all original Owner observations actually passed")
            wanted.update((event["before"], event["after"]))
            if event["expected_status"] == 0:
                require(all(len(command) == 8 and 1 <= command[0] <= 56
                            for command in event["commands"]), "unchanged successful original35 command domain")
        packed = inputs.bind(snapshot_path)
        seen, live_nodes, tensor_rows, saved_rows = set(), 0, 0, 0
        with gzip.GzipFile(fileobj=io.BytesIO(packed), mode="rb") as stream:
            for line in stream:
                require(line.endswith(b"\n"), "complete original snapshot JSONL record")
                item = json.loads(line)
                require(set(item) == {"sha256", "snapshot"}, "exact original Journal record schema")
                snapshot = item["snapshot"]
                raw = json.dumps(snapshot, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
                digest = sha(raw)
                require(digest == item["sha256"] and digest not in seen and digest in wanted,
                        "whole original snapshot digest and exact journal membership")
                seen.add(digest)
                require(snapshot["source_sha256"] == SOURCE and snapshot["native_sha256"] == IMAGE,
                        "actual current snapshot source/image")
                for node in snapshot["nodes"].values():
                    require(len(node) == 84 and all(type(v) is int and 0 <= v < 1 << 64 for v in node),
                            "complete original84-word descriptor, no projection")
                    require(node[25] in (0, 1) and node[72] == 0, "original F32 public-state domain")
                    if node[38]:
                        require(node[0] <= 4, "original inline-rank domain")
                        live_nodes += 1
                if snapshot["length"]:
                    require(set(snapshot["tables"]) == {str(k) for k in range(1, 9)},
                            "all eight complete original Owner tables")
                    for kind, offset_index in (("1", 4), ("5", 5)):
                        for record in snapshot["tables"][kind]:
                            require(len(record) == 8, "complete original Owner record width")
                            if record[1]:
                                require(record[offset_index] <= 1 << 30,
                                        "actual original35 ordinary byte-offset domain")
                                if kind == "1":
                                    tensor_rows += 1
                                else:
                                    saved_rows += 1
        require(seen == wanted, "every referenced snapshot present and no unreferenced snapshot")
        directories.add(directory)
        files.update((event_path, snapshot_path))
        total_frames += len(events)
        total_snapshots += len(seen)
        results.append(dict(case=row["case"], events=str(event_path), events_sha256=sha(event_raw),
                            snapshots=str(snapshot_path), snapshots_sha256=sha(packed),
                            frames=len(events), unique_snapshots=len(seen), live_descriptors=live_nodes,
                            tensor_records=tensor_rows, saved_records=saved_rows))
    actual_files, actual_directories = set(), set()
    for path in journal_root.rglob("*"):
        state = path.lstat()
        require(not path.is_symlink(), "journal tree has no undeclared symlink")
        if stat.S_ISDIR(state.st_mode):
            actual_directories.add(path)
        else:
            require(stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
                    "journal tree contains only ordinary declared files")
            actual_files.add(path)
    require(actual_files == files and actual_directories == directories
            and len(directories) == 35 and total_frames == 6344,
            "complete original35 journal file/directory census and frame denominator")
    return dict(schema="heptatorch.successor2044.original35-recorded-source-domain.v1",
                status="PASS_RECORDED_SOURCE_DOMAIN_ONLY", cases=35, frames=6344,
                unique_snapshots=total_snapshots, complete_journal_files=70, rows=results,
                all_snapshot_bytes_unmodified=True, original_numeric_or_Owner_predicates_replaced=False)
