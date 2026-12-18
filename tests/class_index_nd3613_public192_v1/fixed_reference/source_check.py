"""Validate the complete old custody package and frozen spatial reference matrix."""
import argparse, ast, hashlib, json, math, stat, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(), "ordinary complete source")
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")), "stable full source")
    return raw

def inverse(before, after, rule):
    need(pin(before) == rule["original"] and pin(after) == rule["derived"], "whole reference source identities")
    s = before.decode()
    for e in rule["edits"]:
        need(s.count(e["before"]) == e["count"], "complete forward reference edit")
        s = s.replace(e["before"], e["after"])
    need(s.encode() == after, "entire derived reference file")
    for e in reversed(rule["edits"]):
        need(s.count(e["after"]) == e["count"], "complete inverse reference edit")
        s = s.replace(e["after"], e["before"])
    need(s.encode() == before, "every original reference file byte recovered")

def previous(files):
    prefix = "basis-weighted96-"
    old = {n[len(prefix):]: b for n, b in files.items() if n.startswith(prefix)}
    index = json.loads(old["source-index.json"])
    need(len(old) == 23 and set(old) == set(index["files"]) | {"source-index.json"}, "entire original weighted96 source population")
    for name, wanted in index["files"].items():
        need(pin(old[name]) == wanted, "whole weighted96 source " + name)
    namespace = {"__file__": str(HERE / "basis-weighted96-source_check.py"),
                 "__name__": "spatial_complete_weighted96_validator"}
    exec(compile(old["source_check.py"], "complete-original-weighted96-source-checker", "exec"), namespace)
    return old, namespace

def logical_labels(value):
    raw = bytes.fromhex(value["raw_hex"])
    shape = value["shape"]
    if "strides" not in value:
        return list(struct.unpack("<" + "q" * math.prod(shape), raw))
    result = []
    for linear in range(math.prod(shape)):
        cursor = linear
        address = value["offset"]
        for axis in range(len(shape) - 1, -1, -1):
            coordinate = cursor % shape[axis]
            cursor //= shape[axis]
            address += coordinate * value["strides"][axis]
        result.append(struct.unpack_from("<q", raw, address * 8)[0])
    return result

def validate(files):
    old, original = previous(files)
    prior = original["validate"](old)
    rules = json.loads(files["reference-inverses.json"])
    need(rules["schema"] == "heptatorch.class-index-spatial.whole-reference-inverses.v1" and
         set(rules["files"]) == {"run.py", "collect.py", "driver.py"}, "three complete custody/worker/driver inverses")
    for name, rule in rules["files"].items():
        need(rule["basis"] == "basis-weighted96-" + name, "exact entire reference basis")
        inverse(old[name], files[name], rule)
    need(files["observer.py"] == old["observer.py"] and pin(files["observer.py"]) == rules["original_observer_unchanged"], "all fourteen original reference fields unchanged")
    namespace = {"__name__": "spatial_frozen_raw_input_generator"}
    exec(compile(files["make_cases.py"], "complete-spatial-raw-input-generator", "exec"), namespace)
    plan = namespace["plan"]()
    need((json.dumps(plan, sort_keys=True, indent=2) + "\n").encode() == files["cases.json"], "every frozen raw spatial input byte regenerated")
    need(plan["schema"] == "heptatorch.class-index-spatial.public192.plan.v1" and
         plan["expected_case_count"] == len(plan["cases"]) == len({c["name"] for c in plan["cases"]}) == 192,
         "all 192 unique predeclared cases")
    need(plan["expected_cycle_count"] == sum(c["cycles"] for c in plan["cases"]) == 384 and
         plan["expected_snapshot_count"] == sum(c["expected_snapshot_count"] for c in plan["cases"]) == 2850,
         "all declared backwards and observations")
    need(plan["original_tensor_fields"] == prior["original_tensor_fields"] and len(plan["original_tensor_fields"]) == 14,
         "entire original reference observation contract")
    need(not plan["expected_outputs_computed"] and not plan["original96_recollected"] and not plan["original203_recollected"] and
         not plan["old_fourteen_field_native_qualification"], "independent normal public numerical scope")
    for case in plan["cases"]:
        f = plan["fixtures"][case["fixture"]]
        shape = f["input"]["shape"]
        need(len(shape) in (3, 4) and shape[1] > 0 and f["input"]["dtype"] == 0 and f["input"]["requires"] == 1 and
             "strides" not in f["input"], "frozen spatial input domain")
        need(f["target"]["dtype"] == 2 and f["target"]["requires"] == 0 and f["target"]["shape"] == shape[:1] + shape[2:],
             "I64 spatial target geometry")
        need(f["weight"]["dtype"] == 0 and f["weight"]["requires"] == 0 and f["weight"]["shape"] == [shape[1]],
             "constant class weights")
        need(type(case["weighted"]) is bool and case["entry"] == ("weighted_version2" if case["weighted"] else "unweighted_version1"),
             "exact original two public weighted/unweighted ABI versions")
        need(case["kernel"] in ("nll", "ce") and case["reduction"] in (0, 1, 2) and case["lifecycle"] == "normal" and
             not case["expect_forward_error"] and not case["expect_backward_error"] and case["cycles"] == 2,
             "ordinary successful public ML calls only")
        need(case["grad_mode"] in ("none", "prezero", "clear_after_first"), "ordinary gradient states")
        need(-(1 << 63) <= f["ignore_index"] < (1 << 63), "complete signed ignore index")
        need(case["seed"]["shape"] == (f["target"]["shape"] if case["reduction"] == 0 else []), "complete spatial VJP seed")
        for value in (f["input"], f["target"], f["weight"], case["seed"]):
            width = {0: 4, 2: 8}[value["dtype"]]
            count = value["storage_count"] if "strides" in value else math.prod(value["shape"])
            need(len(bytes.fromhex(value["raw_hex"])) == count * width, "all raw typed storage bytes")
            if "strides" in value:
                need(len(value["shape"]) == len(value["strides"]) and all(type(n) is int and n >= 0 for n in value["shape"] + value["strides"]) and
                     value["offset"] >= 0, "ordinary complete public view geometry")
                if math.prod(value["shape"]):
                    need(value["offset"] + sum((n - 1) * s for n, s in zip(value["shape"], value["strides"])) < count,
                         "whole public view physical extent")
        need(all(label == f["ignore_index"] or 0 <= label < shape[1] for label in logical_labels(f["target"])), "all literal class labels or exact ignore sentinel")
        base = 2 + int(case["weighted"]) + int("strides" in f["target"]) + int(case["weighted"] and "strides" in f["weight"])
        need(case["expected_snapshot_count"] == 3 * base + 7 + int(case["grad_mode"] == "prezero"), "snapshot population fixed before execution")
    return plan

def original_controls(files):
    old, O = previous(files)
    prior, P = O["previous"](old)
    def tests(raw):
        node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == "main")
        return next(ast.literal_eval(n.value) for n in node.body if isinstance(n, ast.Assign) and
                    any(isinstance(t, ast.Name) and t.id == "tests" for t in n.targets) and isinstance(n.value, ast.List))
    controls = []
    for scope, source, check, mutations in (("original", prior, P["validate"], tests(prior["source_check.py"])),
                                            ("weighted96", old, O["validate"], tests(old["source_check.py"]))):
        for name, before, after in mutations:
            bad = dict(source)
            need(before in bad[name], "whole old corruption target")
            bad[name] = bad[name].replace(before, after, 1)
            try:
                check(bad)
            except (ValueError, AssertionError):
                controls.append(dict(scope=scope, file=name, status="REJECTED"))
            else:
                raise ValueError("old complete source corruption admitted")
    need(len(controls) == 15, "all original seven and weighted eight controls preserved")
    return controls

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated complete spatial reference gate")
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    raw = read(HERE / "source-index.json")
    index = json.loads(raw)
    need(index["schema"] == "heptatorch.class-index-spatial.fixed-reference-source-index.v1", "spatial source index")
    need(set(index["files"]) | {"source-index.json"} == {x.name for x in HERE.iterdir()}, "whole flat source population")
    files = {n: read(HERE / n) for n in index["files"]}
    for name, body in files.items():
        need(pin(body) == index["files"][name], "whole declared source " + name)
        if name.endswith(".py"):
            ast.parse(body, filename=name)
    plan = validate(files)
    controls = original_controls(files)
    tests = [("run.py", b"fcntl.flock(lock,fcntl.LOCK_EX)", b"pass"),
             ("run.py", b"after=custody.verify(a.environment,a.environment_sha256)", b"after={}"),
             ("run.py", b"process.execute(command,directory,1200", b"process.execute(command,directory,1199"),
             ("collect.py", b'need(O.main()==0,"actual unchanged eleven predicates")', b"pass"),
             ("collect.py", b"sys.addaudithook(audit)", b"pass"),
             ("observer.py", b'"torch.int64": 2', b'"torch.int64": 0'),
             ("driver.py", b'if spec["weighted"] else None', b"if False else None"),
             ("driver.py", b'weight=weight,reduction=', b'weight=None,reduction='),
             ("cases.json", b'"expected_case_count": 192', b'"expected_case_count": 191'),
             ("cases.json", b'"expected_snapshot_count": 2850', b'"expected_snapshot_count": 2849'),
             ("cases.json", b'"original96_recollected": false', b'"original96_recollected": true')]
    for name, before, after in tests:
        bad = dict(files)
        need(before in bad[name], "real spatial source corruption")
        bad[name] = bad[name].replace(before, after, 1)
        try:
            validate(bad)
        except (ValueError, AssertionError):
            controls.append(dict(scope="spatial", file=name, status="REJECTED"))
        else:
            raise ValueError("spatial complete source corruption admitted")
    need(len(controls) == 26 and read(HERE / "source-index.json") == raw and all(read(HERE / n) == b for n, b in files.items()),
         "all original fifteen/new eleven controls and complete source reread")
    report = dict(schema="heptatorch.class-index-spatial.fixed-reference-source.v1", status="PASS_COMPLETE_SPATIAL_REFERENCE_SOURCE_ONLY",
                  inputs={n: pin(b) for n, b in files.items()}, source_index=pin(raw), cases=192, cycles=384, snapshots=2850,
                  whole_reference_inverses=3, original_source_controls_reexecuted=15, negative_controls=controls,
                  complete_original_observer_fields=plan["original_tensor_fields"], Torch_executed=False, native_executed=False,
                  original96_recollected=False, original203_recollected=False)
    with a.report.open("x") as out:
        out.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "cases", "cycles", "snapshots")}))

if __name__ == "__main__":
    main()
