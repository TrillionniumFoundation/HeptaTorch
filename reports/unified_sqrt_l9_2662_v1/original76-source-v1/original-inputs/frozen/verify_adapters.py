"""Pure source/binding gate for the original76 on the actual Integral699 image.

No reader main, Tensor child, compiler, emitter, Torch, network or process is
started. This gate checks exact original bytes, the five source inverses and
the already-executed real build. The separate original readers perform every
comparison when root schedules their actual commands.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
SUM_ROOT = Path("/home/qian-qi/heptatorch-continuation-20261116/runs/sum-integral-native24-source-01")
SUM_MANIFEST = "6eee1fcd26367af3fba97488118e419788d64f41f90901b37cc594fe38154a9f"
PARENT_ROOT = Path("/home/qian-qi/heptatorch-continuation-20261116/runs/sum-dims-native32-source-03")
PARENT_MANIFEST = "f13a204f5071c07b34ab35ee1b4a6dc90163137b0762fb57bd8c34abb0c8b277"
PARENT_ADAPTER = Path("/home/qian-qi/heptatorch-continuation-20261116/runs/sum-source03-original76-adapter-source-01")
PARENT_ADAPTER_MANIFEST = "1a3eb0d5cf86f7f2059c70cf49f01ad631e00d6686589c20a087ebb96694aeee"
ACTUAL_BINDING = Path("/home/qian-qi/heptatorch-continuation-20261116/runs/sum-integral-native24-binding-01/actual-build-binding.json")
ACTUAL_BINDING_SHA = "f4c01d40a9c59fdcc8b5b3d794b3aaff332ec56a01a8d20361681080d18d82e0"
ADMISSION_MODULES = {
    "admit_reference24.py":"51574abd55b8ddae6e6dfe5b0a8acdaf70c4a508d8c5303901ad59d95982e99c",
    "admit_integral_build.py":"ff912896c2442ff18057ca1853c2da707c944fc24e70a0906c571bd4b0d82293",
    "replay_integral24.py":"359a1bcd46488ff223db6b9bdd35906ce97a40c92f020e4c21cca673ac651f3d"}
READERS = {
    "view26":"replay_shape26_epoch_r1.py",
    "scalar32":"replay_wrapped_scalar32_r1.py",
    "view14":"replay_direct_view14_profile.py",
    "input4":"replay_input_boundaries4.py"}
COUNTS = {"view26":26,"scalar32":32,"view14":14,"input4":4}
FORBIDDEN = []
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(value, label, **facts):
    if not value:
        raise AssertionError({"adapter_rule":label,**facts})


def audit(event, args):
    bad = event.startswith(("subprocess.","socket.","os.exec","os.spawn","os.fork","pty.")) or event == "os.system"
    if event == "open" and args and isinstance(args[0], str):
        bad = bad or args[0] == "/proc" or args[0].startswith("/proc/")
    if event == "import" and args:
        bad = bad or str(args[0]).split(".")[0] in ("torch","numpy")
    if bad:
        FORBIDDEN.append({"event":event,"args":repr(args)})
        raise RuntimeError("forbidden pure adapter action: " + event)


def write_json(path, value):
    with Path(path).open("x",encoding="utf-8") as stream:
        json.dump(value,stream,indent=2,allow_nan=False)
        stream.write("\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def bootstrap(inputs):
    # Bind code before import. Later file_bytes records every original mode,
    # stable identity and exact raw bytes in the common checked-input inventory.
    pins = {SUM_ROOT/"source-manifest.json":SUM_MANIFEST,
            ACTUAL_BINDING:ACTUAL_BINDING_SHA,
            PARENT_ROOT/"source-manifest.json":PARENT_MANIFEST}
    pins.update({SUM_ROOT/name:digest for name,digest in ADMISSION_MODULES.items()})
    for path, digest in pins.items():
        need(not path.is_symlink() and stat.S_ISREG(path.stat().st_mode),
             "regular-frozen-admission-input",path=str(path))
        need(sha(path.read_bytes()) == digest,"frozen-admission-code-before-import",path=str(path))
    sys.path.insert(0,str(SUM_ROOT))
    reference = load(SUM_ROOT/"admit_reference24.py","old76_reference_file_helpers")
    replay = load(SUM_ROOT/"replay_integral24.py","old76_source03_package_admission")
    build = load(SUM_ROOT/"admit_integral_build.py","old76_source03_build_admission")
    for path,digest in pins.items():
        reference.file_bytes(path,digest,inputs)
    replay.admit_integral_package(SUM_ROOT,SUM_MANIFEST,PARENT_ROOT,inputs)
    binding,report,summary = build.admit_build(ACTUAL_BINDING,ACTUAL_BINDING_SHA,inputs)
    return reference,replay,binding,report,summary


def verify_parent_adapter(inputs, read, member):
    raw,_ = read(HERE/"parent-adapter-manifest.json",PARENT_ADAPTER_MANIFEST,inputs)
    original,_ = read(PARENT_ADAPTER/"source-manifest.json",PARENT_ADAPTER_MANIFEST,inputs)
    need(raw == original,"complete-original696-adapter-manifest")
    manifest = json.loads(raw)
    proof = json.loads(member("parent-adapter-inverse.json"))
    need(proof["parent_manifest_sha256"] == PARENT_ADAPTER_MANIFEST and
         set(proof["files"]) == set(manifest["files"]) and len(proof["files"]) == 10,
         "all-ten-parent-adapter-files-have-exact-lineage")
    for name,pin in manifest["files"].items():
        old,record = read(PARENT_ADAPTER/name,pin["sha256"],inputs)
        need({k:record[k] for k in ("bytes","sha256","mode")} == pin,
             "original696-adapter-byte-mode",name=name)
        item = proof["files"][name]
        expected_name = "native_observer_integral_legacy.py" if name == "native_observer_sum03_legacy.py" else name
        need(item["current_path"] == expected_name,"exact-parent-adapter-path-map",name=name)
        current = member(item["current_path"])
        need(sha(old) == item["before_sha256"] and sha(current) == item["after_sha256"],
             "parent-adapter-two-source-pins",name=name)
        forward = old
        for change in item["edits"]:
            a,b = change["before"].encode(),change["after"].encode()
            need(a and b and type(change["count"]) is int and change["count"] > 0 and
                 forward.count(a) == change["count"],"parent-adapter-forward-count",name=name)
            forward = forward.replace(a,b)
        need(forward == current,"whole-parent-adapter-forward",name=name)
        reverse = current
        for change in reversed(item["edits"]):
            a,b = change["before"].encode(),change["after"].encode()
            need(reverse.count(b) == change["count"],"parent-adapter-reverse-count",name=name)
            reverse = reverse.replace(b,a)
        need(reverse == old,"whole-parent-adapter-inverse",name=name)
        if name in READERS.values():
            need(not item["edits"] and current == old,
                 "entire-four-original-reader-files-byte-identical-to696",name=name)
    return 10


def run(args, inputs):
    reference,replay,binding,build,build_summary = bootstrap(inputs)
    read = reference.file_bytes
    raw,_ = read(HERE/"source-manifest.json",args.package_sha256,inputs)
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.sum-integral.original76-adapter-source.v1"
         and manifest["status"] == "SOURCE_ONLY_NOT_EXECUTED",
         "exact-source-only-adapter-manifest")
    required = set(READERS.values()) | {
        "native_observer_integral_legacy.py","configuration.json","source-inverse.json",
        "execution-candidates.json","verify_adapters.py","README.md",
        "parent-adapter-manifest.json","parent-adapter-inverse.json"}
    need(set(manifest["files"]) == required and manifest["file_count"] == 12,
         "all-twelve-adapter-payloads")
    total = 0
    for name,pin in manifest["files"].items():
        need(Path(name).name == name,"safe-adapter-member")
        value,actual = read(HERE/name,pin["sha256"],inputs)
        need({k:actual[k] for k in ("bytes","sha256","mode")} == pin,
             "complete-adapter-byte-mode",name=name)
        total += len(value)
    need(total == manifest["payload_bytes"],"complete-adapter-byte-total")
    def member(name):
        return inputs[str((HERE/name).resolve())]["raw"]
    parent_members = verify_parent_adapter(inputs,read,member)
    cfg = json.loads(member("configuration.json"))
    inverse = json.loads(member("source-inverse.json"))
    candidates = json.loads(member("execution-candidates.json"))
    need(cfg["status"] == "SOURCE_ONLY_NOT_EXECUTED" and cfg["expected_cases"] == 76
         and cfg["case_filter"] is False and cfg["old_results_transferred"] is False
         and cfg["expectations_modified"] is False,"no-transfer-no-filter")
    for field,pin in (("new_native32_source_package",cfg["new_native32_source_package"]),
                      ("actual_binding",cfg["actual_binding"])):
        value,actual = read(pin["path"],pin["sha256"],inputs)
        need(actual == pin,"exact-external-admission-pin",field=field)
    p = cfg["profile"]
    need(p == {
        "source_sha256":binding["runtime"]["sha256"],
        "native_sha256":binding["binary"]["sha256"],
        "build_sha256":binding["build_report"]["sha256"],
        "functions":699,"units":14,"descriptor_bytes":672,
        "state_format":"HTSINT01","backing_format":"HTOSIN01",
        "build_schema":"heptatorch.sum-integral.native-build.v1","driver_revision":"01"},
        "one-actual-integral699-image-for-all76")
    dependencies = cfg["fixed_dependencies"]
    expected_deps = {
        "replay_direct_view14.py":"52c3b3242a73fb412102c83c5ba47cf8d95a4eb3c01e56f41bfe593066506d05",
        "protocol.py":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
        "owner_client.py":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
        "native_observer_shape02.py":"59019b5c4aeae0d7e04b362354bd9ca55917d2196791d3d18c4908a05fdbba8b",
        "identity_epochs.py":"225472f6c7b00e8a7feefa876b025548d55aeca8a4ec5ffbf909a3e5d4d6d20b",
        "replay_shape26_r3.py":"af290dad8ed2c815a1fe17c98296a39a451ba2de7673c16b97608ad16fc645a2"}
    need(set(dependencies) == set(expected_deps),"complete-fixed-helper-set")
    for name,pin in dependencies.items():
        value,actual = read(pin["path"],expected_deps[name],inputs)
        need(actual == pin,"original-helper-full-bytes-and-mode",name=name)
    need(set(inverse["files"]) == set(READERS.values()) | {"native_observer_integral_legacy.py"},
         "all-five-whole-source-inverses")
    for name,proof in inverse["files"].items():
        old,_ = read(proof["parent_path"],proof["before_sha256"],inputs)
        current = member(name)
        need(sha(current) == proof["after_sha256"]
             and len(old) == proof["before_bytes"] and len(current) == proof["after_bytes"],
             "inverse-complete-member-identities",name=name)
        forward = old
        for edit in proof["edits"]:
            a,b = edit["before"].encode(),edit["after"].encode()
            need(a and b and edit["count"] == 1 and forward.count(a) == 1,
                 "exact-forward-literal-occurrence",name=name)
            forward = forward.replace(a,b)
        need(forward == current,"whole-forward-original-to-adapter",name=name)
        restored = current
        for edit in reversed(proof["edits"]):
            a,b = edit["before"].encode(),edit["after"].encode()
            need(restored.count(b) == 1,"exact-reverse-literal-occurrence",name=name)
            restored = restored.replace(b,a)
        need(restored == old,"whole-inverse-adapter-to-original",name=name)
        if name in READERS.values():
            need(len(proof["edits"]) == 1,"one-status-edit-only",name=name)
            edit = proof["edits"][0]
            need(edit["before"].replace(" ","") == "build['status']=='PASS'"
                 and edit["after"].replace(" ","") == "build['status']=='PASS_NATIVE_BUILD_ONLY'",
                 "only-real-build-status-spelling",name=name)
            end = old.index(b"def main(")
            need(current[:end] == old[:end] and sha(old[:end]) == proof["prefix_before_main_sha256"],
                 "entire-comparison-and-reference-prefix-byte-identical",name=name)
        else:
            need(proof["edits"] == [
                {"before":"HTVSHP02","after":"HTSINT01","count":1,"label":"state format only"},
                {"before":"HTOVSHP2","after":"HTOSIN01","count":1,"label":"backing format only"}],
                "observer-only-two-tags")
    suites = cfg["suites"]
    need([x["name"] for x in suites] == list(COUNTS) and
         [x["cases"] for x in suites] == list(COUNTS.values())
         and sum(x["cases"] for x in suites) == 76,"exact-four-original-denominators")
    need(candidates["status"] == "SOURCE_ONLY_NOT_SUBMITTED" and
         candidates["expected_total_cases"] == 76 and candidates["case_filter"] is False,
         "requests-are-not-execution-results")
    commands = candidates["ordered_suites"]
    need(len(commands) == 4 and [x["suite"] for x in commands] == list(COUNTS),
         "four-ordered-command-candidates")
    for suite,command in zip(suites,commands):
        name = suite["name"]
        need(suite["reader"] == READERS[name] and command["cases"] == COUNTS[name]
             and command["submitted"] is False and command["job_id"] is None
             and command["executor"] == "root only","root-only-future-command",suite=name)
        for key in ("original_reader","reference","probe"):
            pin = suite[key]
            raw,actual = read(pin["path"],pin["sha256"],inputs)
            need(actual == pin,"complete-original-reference-input-bytes-mode",suite=name,role=key)
        need(suite["original_reader"]["sha256"] ==
             inverse["files"][suite["reader"]]["before_sha256"],
             "suite-original-reader-lineage",suite=name)
        argv = command["actual_argv"]
        need(command["executable"] == "/usr/bin/python3" and command["cwd"] == str(HERE)
             and argv[:4] == ["-E","-S","-B",str(HERE/suite["reader"])]
             and "--case-index" not in argv and "--prepare-only" not in argv
             and (len(argv)-4)%2 == 0,"unfiltered-actual-argv",suite=name)
        pairs = dict(zip(argv[4::2],argv[5::2]))
        need(len(pairs)*2 == len(argv)-4,"no-duplicate-argv-flags",suite=name)
        expected = {
            "--binary":binding["binary"]["path"],"--source":binding["runtime"]["path"],
            "--build-report":binding["build_report"]["path"],
            "--protocol":dependencies["protocol.py"]["path"],
            "--observer":str(HERE/"native_observer_integral_legacy.py"),
            "--reference":suite["reference"]["path"],"--probe":suite["probe"]["path"],
            "--expected-source-sha256":binding["runtime"]["sha256"],
            "--expected-native-sha256":binding["binary"]["sha256"],
            "--expected-observer-sha256":manifest["files"]["native_observer_integral_legacy.py"]["sha256"],
            "--expected-functions":"699","--expected-native-units":"14"}
        if name != "view14":
            expected["--support-reader"] = dependencies["replay_direct_view14.py"]["path"]
        if name in ("view26","input4"):
            expected["--expected-reference-sha256"] = suite["reference"]["sha256"]
        if name == "view26":
            expected["--identity-adapter"] = dependencies["identity_epochs.py"]["path"]
            expected["--parent-reader"] = dependencies["replay_shape26_r3.py"]["path"]
        need(set(pairs) == set(expected) | {"--output"}
             and all(pairs[k] == value for k,value in expected.items()),
             "exact-new-profile-and-original-case-input-argv",suite=name)
        future = Path(pairs["--output"]).resolve()
        need(future != HERE and not future.is_relative_to(HERE)
             and future != Path(binding["build_report"]["path"]).parent.resolve(),
             "new-output-independent-from-inputs",suite=name)
        pargv = list(argv)
        pargv[pargv.index("--output")+1] = command["prepare_argv"][command["prepare_argv"].index("--output")+1]
        pargv.append("--prepare-only")
        need(pargv == command["prepare_argv"] and
             command["reader_sha256"] == manifest["files"][suite["reader"]]["sha256"],
             "prepare-only-differs-by-output-and-flag",suite=name)
    need(not FORBIDDEN,"zero-forbidden-actions")
    return {"status":"PREPARED_OLD76_BINDING_NOT_RUN","build_admission":build_summary,
            "source_sha256":p["source_sha256"],"native_sha256":p["native_sha256"],
            "build_sha256":p["build_sha256"],"expected_cases":76,
            "suites":[{"name":x["name"],"cases":x["cases"],"status":"NOT_RUN"} for x in suites],
            "whole_source_inverses_verified":5,"old_case_prefixes_byte_identical":4,
            "immediate_parent_adapter_files_verified":parent_members,
            "whole_four_696_reader_files_unchanged":True,
            "original_reference_bytes_verified":4,
            "original_reference_structural_checks_rerun_here":False,
            "native_executed":False,"Torch_executed":False,"compiler_executed":False,
            "old_PASS_transferred":False,"full_project_status":"HOLD"}


def main():
    need(not sys.flags.optimize and sys.dont_write_bytecode,
         "assertions-and-B-required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    sys.addaudithook(audit)
    output = args.output.resolve()
    need(output != HERE and not output.is_relative_to(HERE)
         and output != SUM_ROOT and not output.is_relative_to(SUM_ROOT),
         "independent-pure-output")
    output.mkdir(parents=True,exist_ok=False)
    inputs,result,code = {},{},1
    try:
        result = run(args,inputs)
        code = 0
    except BaseException as error:
        result.update(status="FAIL_PURE_ADAPTER_ADMISSION",error=repr(error),
                      traceback=traceback.format_exc())
    finally:
        errors = []
        for path,item in inputs.items():
            try:
                p = Path(path)
                raw = p.read_bytes()
                need(raw == item["raw"] and stat.S_IMODE(p.stat().st_mode) ==
                     item["record"]["mode"],"bound-input-unchanged",path=path)
            except BaseException as error:
                errors.append({"path":path,"error":repr(error)})
        result.update(schema="heptatorch.sum-integral.original76-adapter-admission.v1",
                      checked_inputs={path:item["record"] for path,item in inputs.items()},
                      all_inputs_unchanged=not errors,input_recheck_errors=errors,
                      forbidden_actions=FORBIDDEN,process_invocations=0,
                      source_manifest_sha256=args.package_sha256)
        if errors or FORBIDDEN:
            result["status"],code = "FAIL_PURE_ADAPTER_ADMISSION",1
        write_json(output/"report.json",result)
    print(json.dumps({"status":result["status"],"report":str(output/"report.json")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
