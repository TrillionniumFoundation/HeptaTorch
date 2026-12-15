#!/usr/bin/env python3
"""One new2303 same-image coexistence capture, or exact nonexecuting replay."""
import argparse, ast, hashlib, importlib.util, json, os, resource, stat, sys, traceback, types
from pathlib import Path
HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(s):
    return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def regular(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input " + str(path))
    raw = path.read_bytes()
    need(physical(before) == physical(path.lstat()) and len(raw) == before.st_size, "stable complete input")
    return raw, dict(**pin(raw), path=str(path), physical=physical(before))

def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(raw)
    return pin(raw)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

def sources():
    raw, manifest_row = regular(HERE / "source-manifest.json")
    manifest = json.loads(raw)
    actual = set()
    for path in HERE.rglob("*"):
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            continue
        regular(path)
        actual.add(path.relative_to(HERE).as_posix())
    need(actual == set(manifest["files"]) | {"source-manifest.json"}, "complete coexistence source census")
    inventory = {}
    for name, expected in manifest["files"].items():
        raw,row = regular(HERE / name)
        need(pin(raw) == expected, "whole frozen source " + name)
        if name.endswith(".py"):
            ast.parse(raw,filename=str(HERE/name))
        inventory[name] = row
    inventory["source-manifest.json"] = manifest_row
    return inventory

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "isolated stdlib assertions enabled")
    ap = argparse.ArgumentParser()
    ap.add_argument("--build",required=True)
    ap.add_argument("--output",required=True)
    ap.add_argument("--replay",type=Path)
    ap.add_argument("--only-case")
    args = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
    resource.setrlimit(resource.RLIMIT_CPU,(1800,1800))
    resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
    out = Path(args.output).resolve()
    need(not out.exists() and out.parent.is_dir(), "fresh existing-parent output")
    vfs = os.statvfs(out.parent)
    need(vfs.f_bavail * vfs.f_frsize >= 512 << 20, "unchanged512MiB minimum output capacity")
    inventory = sources()
    binding = load(HERE/"original-saved/qualify.py","coexist_original_admission2303")
    binary,before = binding.bind(args.build)
    capture = load(HERE/"capture.py","coexist_exact_capture")
    branch_dir = HERE/"original-repository/tests/typed_backward_branching_v1"
    sys.path.insert(0,str(branch_dir))
    branch = load(branch_dir/"run.py","coexist_original_branching")
    isolation = load(HERE/"original-repository/tests/unified_autograd_isolation_v1/run.py","coexist_original_isolation")
    core = load(HERE/"original-saved/adleaf_core.py","coexist_original_saved_core")
    wire,observer,dependencies = branch.dependencies(HERE/"original-repository")
    logic = load(HERE/"coexist.py","coexist_same_image_logic")
    Family,F32,Typed = logic.classes(branch,isolation,core)
    plan = json.loads(regular(HERE/"plan.json")[0])
    rows = plan["cases"]
    need(len(rows) == 16 and len({r["name"] for r in rows}) == 16, "entire fixed finite16 coexistence plan")
    selected = rows if args.only_case is None else [r for r in rows if r["name"] == args.only_case]
    need(len(selected) == (16 if args.only_case is None else 1), "explicit valid diagnostic selection")
    reference = None
    replay_root = None
    if args.replay is not None:
        replay_root = args.replay.resolve(strict=True)
        reference = json.loads(regular(replay_root/"report.json")[0])
        need(reference["status"] == "PASS_2303_SAME_IMAGE_COEXISTENCE_NATIVE_ONLY"
             and reference["complete16"] == (args.only_case is None)
             and reference["selected"] == selected and reference["errors"] == []
             and reference["source_sha256"] == binding.SOURCE[1]
             and reference["ELF_sha256"] == binding.ELF[1], "exact original successful finite execution")
    out.mkdir()
    for name in inventory:
        target = out/"source"/name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:
            f.write(regular(HERE/name)[0])
    dump(out/"preflight.json",dict(inputs=inventory,own_cold_binding=before,selected=selected,
                                  original_family_body_unchanged=True,reference_Torch_executed=False))
    current = None
    results,errors = [],[]
    binary_digest = binding.ELF[1]
    original_session = wire.Session
    def session_factory(executable, directory):
        if replay_root is None:
            return capture.CaptureSession(original_session, executable, directory)
        name = Path(directory).parent.name
        return capture.ReplaySession(replay_root/name/"transport",binary_digest)
    proxy = types.SimpleNamespace(**{k:v for k,v in vars(wire).items() if not k.startswith("__")})
    proxy.Session = session_factory
    try:
        for row in selected:
            name = row["name"]
            try:
                if row["kind"] == "family":
                    current = Family(row["dtype"],row["rank"],row["family"],proxy,observer,binary,out/name)
                elif row["kind"] == "same-F32":
                    current = F32(row["save_first"],row["saved_last"],proxy,observer,binary,out/name)
                else:
                    need(row["kind"] == "kind3", "exact declared case kind")
                    current = Typed(row["dtype"],row["rank"],proxy,observer,binary,out/name)
                result = current.execute()
                need(current.session.finished and current.session.exit_code == 0, "actual or original child completed without forced cleanup")
                result.update(owner_reads=current.session.owner_reads, whole_eight_table_audits=len(current.audit_records))
                dump(out/name/"bridge-images.json",current.bridge_images)
                dump(out/name/"audit-records.json",current.audit_records)
                dump(out/name/"case.json",result)
                if replay_root is not None:
                    for filename in ("case.json","calls.json","owners.json","events.json","bridge-images.json","audit-records.json"):
                        need(regular(out/name/filename)[0] == regular(replay_root/name/filename)[0],
                             "complete original semantic/Owner report replay " + filename)
                results.append(result)
                print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
                current = None
            except BaseException as error:
                failure = dict(case=name,error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
                if current is not None:
                    current.save()
                    dump(out/name/"bridge-images.json",current.bridge_images)
                    dump(out/name/"audit-records.json",current.audit_records)
                    try:
                        if not current.session.finished:
                            current.session.finish()
                        failure["child_exit_after_failure"] = current.session.exit_code
                    except BaseException:
                        failure["finish_error"] = traceback.format_exc()
                errors.append(failure)
                dump(out/("failure-"+name+".json"),failure)
                break
        _,after = binding.bind(args.build)
        need(before == after and sources() == inventory, "all132 build artifacts and complete frozen source unchanged")
        success = len(results) == len(selected) and not errors
        report = dict(schema="heptatorch.main2303.same-image-coexistence16.v1",
            status=("PASS_2303_SAME_IMAGE_COEXISTENCE_REPLAY" if replay_root else "PASS_2303_SAME_IMAGE_COEXISTENCE_NATIVE_ONLY") if success else "FAILED",
            complete16=args.only_case is None,selected=selected,cases=results,errors=errors,
            source_sha256=binding.SOURCE[1],ELF_sha256=binding.ELF[1],
            frames=sum(r["frames"] for r in results),owner_reads=sum(r["owner_reads"] for r in results),
            declared_case_count=16,completed_cases=len(results),
            actual_native_executed=replay_root is None,actual_Torch_executed=False,
            original_family_8_body_and25_refusals_per_case_unchanged=True,
            no_old2296_or2276_qualification_transferred=True,all_case_child_exit0=success)
        dump(out/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("selected","cases")},sort_keys=True,allow_nan=False),flush=True)
        return 0 if success else 1
    except BaseException:
        dump(out/"outer-failure.json",dict(traceback=traceback.format_exc(),cases=results,errors=errors))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
