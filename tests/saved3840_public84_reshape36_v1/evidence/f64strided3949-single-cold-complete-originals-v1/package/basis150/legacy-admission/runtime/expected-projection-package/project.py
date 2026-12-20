#!/usr/bin/env python3
"""Retain original800 definitions outside the unchanged Owner-reachability projector."""
import argparse, contextlib, hashlib, importlib.util, io, json, os, runpy, stat, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    return pin(raw)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "whole regular single-link input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_nlink, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable whole input: " + str(path))
    return raw

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def check_package(expected):
    raw = read(HERE / "source-lock.json")
    need(pin(raw)["sha256"] == expected, "explicit complete adapter source-lock")
    index = json.loads(raw)
    need(index["schema"] == "heptatorch.original800.retain-projection-source.v1", "adapter source-lock schema")
    rows = index["files"]
    names = [row["path"] for row in rows]
    need(len(names) == len(set(names)), "unique source package paths")
    actual = {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(actual == set(names) | {"source-lock.json"}, "closed complete adapter source package")
    for row in rows:
        path = HERE / row["path"]
        need(not path.is_symlink() and stat.S_IMODE(path.stat().st_mode) == 0o644, "source mode0644")
        need(pin(read(path)) == {k: row[k] for k in ("bytes", "sha256")}, "whole source file: " + row["path"])
    return pin(raw)

def check_pin(raw, row, label):
    need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "complete fixed " + label)

def original_main(project_path, argv, output):
    previous = sys.argv
    stdout, stderr = io.StringIO(), io.StringIO()
    sys.argv = [str(project_path), *argv]
    code = None
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                runpy.run_path(str(project_path), run_name="__main__")
            except SystemExit as outcome:
                code = 0 if outcome.code is None else outcome.code
            else:
                code = 0
    finally:
        sys.argv = previous
        (output / "original-project.stdout").write_text(stdout.getvalue())
        (output / "original-project.stderr").write_text(stderr.getvalue())
    need(code == 0 and not stderr.getvalue(), "complete unchanged original project main succeeded")
    return dict(mode="complete_original_main_in_same_checked_process",
                argv=[str(project_path), *argv], exit_code=code,
                stdout=pin(stdout.getvalue().encode()), stderr=pin(stderr.getvalue().encode()),
                original_source_rewritten=False, original_globals_patched=False)

def augmented_closure(P, B, parent, owners, rng, names):
    modules, definitions, edges, old_roots, old_reached = P.graph(B, parent, owners, rng)
    roots = [("core", name) for name in names]
    need(all(key in definitions for key in roots), "all explicitly retained roots defined")
    reached, pending = set(old_reached), list(roots)
    added_reached = set()
    while pending:
        key = pending.pop()
        if key in added_reached:
            continue
        need(key in definitions, "defined transitive retained dependency")
        added_reached.add(key)
        pending.extend(edges[key])
    reached.update(added_reached)
    return modules["core"]["definitions"], definitions, edges, old_roots, old_reached, roots, reached

def verify(P, B, parent, original, candidate, owners, rng, removed, canonical, roots, added):
    old_proof = P.verify(B, parent, original, owners, rng, removed)
    core, definitions, edges, old_roots, old_reached, keys, reached = augmented_closure(P, B, parent, owners, rng, roots)
    base = B.parse_source(original)["definitions"]
    new = B.parse_source(candidate)["definitions"]
    old800 = B.parse_source(canonical)["definitions"]
    need(len(old800) == 800 and set(old800) <= set(core), "all original800 definitions in full parent")
    need(sorted(set(old800) - set(base)) == sorted(roots), "only the two explicit original800 root gaps")
    expected = {name for module, name in reached if module == "core"}
    additions = expected - set(base)
    need(set(new) == expected, "exact original reachable closure plus explicit retained-root closure")
    need(set(old800) <= set(new), "every original800 definition remains in actual compiled projection")
    need(set(added) == additions, "whole complete added-body inventory")
    for name, body in new.items():
        need(body == core[name], "whole retained parent body unchanged: " + name)
    for name, body in added.items():
        need(body == core[name], "whole inverse addition body unchanged: " + name)
    header = parent[:parent.index(b"fn ")]
    need(candidate == header + b"".join(body for name, body in core.items() if name in expected),
         "complete candidate order and nonfunction bytes preserved")
    first_inverse = header + b"".join(body for name, body in new.items() if name not in additions)
    need(first_inverse == original, "first complete inverse restores original3630 projection")
    second_inverse = header + b"".join(base[name] if name in base else removed[name] for name in core)
    need(second_inverse == parent, "second complete inverse restores full3836 source")
    need(all(target in reached for key in reached for target in edges[key]), "whole augmented static call closure")
    old_reject = None
    try:
        P.verify(B, parent, candidate, owners, rng,
                 {name: body for name, body in removed.items() if name not in additions})
    except ValueError as error:
        old_reject = str(error)
    need(old_reject == "retain exactly the complete reachable core closure",
         "original projector still rejects unreachable reinsertion")
    return dict(original_proof=old_proof, original_public_roots=["::".join(k) for k in old_roots],
                additional_roots=roots, all_effective_roots=["::".join(k) for k in [*old_roots, *keys]],
                complete_added_closure=sorted("::".join(k) for k in reached - old_reached),
                added_core_functions=[name for name in core if name in additions],
                original800_functions=len(old800), original800_missing=[],
                full_parent_functions=len(core), original_projection_functions=len(base),
                candidate_functions=len(new), original_projector_reinsertion_refusal=old_reject,
                first_whole_inverse=True, second_whole_inverse=True,
                original_all_bodies_byte_identical=True, every_added_body_byte_identical=True,
                complete_static_call_closure=True, original_source_transition_membership_unchanged=True)

def project(source, source_sha256, output, builder, canonical_source, expected_source_lock_sha256):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "checked Python -I -S -B")
    lock = check_package(expected_source_lock_sha256)
    policy_raw = read(HERE / "policy.json")
    policy = json.loads(policy_raw)
    paths = dict(source=Path(source).absolute(), builder=Path(builder).absolute(),
                 canonical=Path(canonical_source).absolute(), project=HERE / "basis-project.py",
                 policy=HERE / "policy.json")
    paths["owners"] = paths["builder"].parent / "owners.hepta"
    paths["rng03"] = paths["builder"].parent / "rng03.hepta"
    inputs = {name: read(path) for name, path in paths.items()}
    for name, key in (("source", "source"), ("builder", "original_builder"), ("canonical", "canonical"),
                      ("project", "original_project"), ("owners", "owners"), ("rng03", "rng03")):
        check_pin(inputs[name], policy[key], name)
    need(source_sha256 == policy["source"]["sha256"], "explicit full3836 source identity")
    out = Path(output).absolute()
    out.mkdir(parents=True, exist_ok=False)
    argv = ["--source", str(paths["source"]), "--source-sha256", source_sha256,
            "--output", str(out / "original-project"), "--builder", str(paths["builder"])]
    execution = original_main(paths["project"], argv, out)
    old_report_raw = read(out / "original-project/report.json")
    old_report = json.loads(old_report_raw)
    need(old_report["schema"] == "heptatorch.owner-static-reachability.v1"
         and old_report["status"] == "PASS_COMPLETE_SOURCE_PROJECTION_ONLY", "whole original projector result")
    need(old_report["negative_controls"] == policy["original_negative_controls"], "all five original refusals actually executed")
    original = read(out / "original-project/aggregate.hepta")
    check_pin(original, policy["original_projection"], "original3630 projection")
    need(old_report["projected"] == pin(original) and old_report["source"] == pin(inputs["source"]), "original report whole source pins")
    B = load_module("retain800_original_envelope", paths["builder"])
    P = load_module("retain800_unchanged_project_graph", paths["project"])
    removed = {}
    for name, expected in old_report["removed"].items():
        body = read(out / "original-project/removed" / (name + ".hepta"))
        check_pin(body, expected, "original removed " + name)
        removed[name] = body
    core, _, _, _, reached, _, augmented = augmented_closure(
        P, B, inputs["source"], inputs["owners"], inputs["rng03"], policy["additional_roots"])
    names = {name for module, name in augmented if module == "core"}
    header = inputs["source"][:inputs["source"].index(b"fn ")]
    candidate = header + b"".join(body for name, body in core.items() if name in names)
    added = {name: body for name, body in core.items() if name in names and ("core", name) not in reached}
    proof = verify(P, B, inputs["source"], original, candidate, inputs["owners"], inputs["rng03"],
                   removed, inputs["canonical"], policy["additional_roots"], added)
    need(proof["original_proof"] == old_report["proof"], "entire original proof independently replayed unchanged")
    refused = []
    def negative(name, raw=candidate, extras=None):
        try:
            verify(P, B, inputs["source"], original, raw, inputs["owners"], inputs["rng03"],
                   removed, inputs["canonical"], policy["additional_roots"], added if extras is None else extras)
        except (ValueError, AssertionError, KeyError):
            refused.append(name)
            return
        raise ValueError("adapter negative control accepted: " + name)
    base = B.parse_source(original)["definitions"]
    live = next(iter(base))
    root = policy["additional_roots"][0]
    negative("remove-original-reachable-body", candidate.replace(base[live], b"", 1))
    negative("omit-required-retained-root", candidate.replace(core[root], b"", 1))
    negative("reuse-original-projection-with-missing800", original)
    altered = core[root].replace(b"effects(", b"effects(trap,", 1)
    negative("alter-complete-added-body", candidate.replace(core[root], altered, 1))
    negative("alter-complete-inverse-added-body", extras={**added, root: added[root] + b"\n"})
    dead = next(name for name in core if name not in names)
    negative("reinsert-unrequested-unreachable-body", candidate + core[dead])
    (out / "aggregate.hepta").write_bytes(candidate)
    (out / "added").mkdir()
    for name, body in added.items():
        (out / "added" / (name + ".hepta")).write_bytes(body)
    inverse = dict(schema="heptatorch.original800.two-layer-projection-inverse.v1",
                   parent=pin(inputs["source"]), original_projection=pin(original), candidate=pin(candidate),
                   original_order=list(core), candidate_order=list(B.parse_source(candidate)["definitions"]),
                   added={name: dict(**pin(body), body=body.decode("ascii")) for name, body in added.items()},
                   original_removed={name: pin(body) for name, body in removed.items()},
                   original_removed_files_directory="original-project/removed",
                   original_projection_file="original-project/aggregate.hepta",
                   first_whole_inverse=True, second_whole_inverse=True, proof=proof)
    inverse_pin = save(out / "inverse.json", inverse)
    for name, path in paths.items():
        need(read(path) == inputs[name], "whole input unchanged at completion: " + name)
    need(check_package(expected_source_lock_sha256) == lock, "complete adapter package unchanged")
    report = dict(schema="heptatorch.original800.explicit-retained-projection.v1",
                  status="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY",
                  source=pin(inputs["source"]), original_projection=pin(original), projected=pin(candidate),
                  functions=proof["candidate_functions"], source_lock=lock, policy=pin(policy_raw),
                  original_project_execution=execution, original_project_report=pin(old_report_raw),
                  original_negative_controls=old_report["negative_controls"],
                  adapter_negative_controls=refused, proof=proof, inverse=inverse_pin,
                  inputs={name: dict(path=str(paths[name]), **pin(raw)) for name, raw in inputs.items()},
                  original_project_source_unchanged=True, original_800_membership_requirement_unchanged=True,
                  full_source_3836_bytes_unchanged=True, compiler_executed=False, linker_executed=False,
                  native_executed=False, Torch_executed=False, image_capacity_actually_measured=False,
                  numerical_qualification_granted=False, original35_qualified=False, whole_pytorch_rewrite_complete=False)
    save(out / "report.json", report)
    return report

def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--canonical-source", type=Path, required=True)
    parser.add_argument("--expected-source-lock-sha256", required=True)
    args = parser.parse_args(argv)
    result = project(**vars(args))
    print(json.dumps({key: result[key] for key in ("status", "source", "original_projection", "projected", "functions",
                                                 "original_negative_controls", "adapter_negative_controls")}, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
