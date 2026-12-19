#!/usr/bin/env python3
"""Verify versioned inspection source, inherited builders and every original limit."""
import argparse,ast,contextlib,copy,hashlib,importlib.util,io,json,stat,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"whole ordinary source input")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
    return raw
def module(path,label):
    sp=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main(argv=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked verifier")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("basis-native","adam-native","common-native","adam-package","mse-package","patch-package","parent","actual-parent","actual-common",
              "parent-output","parent-native","source-output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args(argv);inputs={};modes={}
    def capture(path,wanted=None):
        path=Path(path).resolve();raw=read(path)
        if wanted is not None:need(pin(raw)==wanted,"complete pinned input")
        key=str(path);mode=stat.S_IMODE(path.stat().st_mode)
        if key in inputs:need(inputs[key]==raw and modes[key]==mode,"complete repeated source unchanged")
        inputs[key]=raw;modes[key]=mode;return raw
    S=module(HERE/"source_admission.py","metadata3700_complete_admission")
    expected=S.closed(HERE,capture,"native-source-manifest.json",None,20)
    manifest=json.loads(capture(HERE/"native-source-manifest.json"))
    need(manifest["functions"]==3710 and manifest["source_input_count"]==10 and manifest["source"]==S.SOURCE and
         manifest["production_parent"]==S.SAVED and manifest["immediate_parent"]==S.PARENT_SOURCE,"complete new native source population")
    for name in expected:
        if name.endswith(".py"):ast.parse(capture(HERE/name),filename=name)
    old=S.legacy(a.parent_native,capture)
    S.admit_basis(a.basis_native,capture,a.common_native,a.parent_native)
    args,parent_request=S.check_arguments(a.parent_output,a.parent_native,capture,{"--parent":a.parent,"--basis-package":a.basis_native,
        "--actual-parent":a.actual_parent,"--common-package":a.common_native,"--adam-package":a.adam_package,
        "--mse-package":a.mse_package,"--patch-package":a.patch_package,"--actual-common":a.actual_common})
    original_verifier=module(a.parent_native/"verify_build.py","metadata3700_entire_original_verifier")
    original_out=io.StringIO()
    with contextlib.redirect_stdout(original_out):
        inherited=original_verifier.main(["--basis-native",str(a.basis_native),"--adam-native",str(a.adam_native),
            "--common-native",str(a.common_native),"--adam-package",str(a.adam_package),"--mse-package",str(a.mse_package),
            "--patch-package",str(a.patch_package),"--parent",str(a.parent),"--actual-parent",str(a.actual_parent),
            "--actual-common",str(a.actual_common),"--source-output",str(a.parent_output)])
    need(json.loads(original_out.getvalue())==inherited and inherited["status"]=="PASS_COMPLETE_CORE3700_ADAM_ORDER_BUILD_SOURCE_ONLY" and
         inherited["source_files"]==15 and inherited["source_component_files"]==5 and
         inherited["original_common_native_source_files"]==16 and inherited["original_Adam_native_source_files"]==22 and
         inherited["original_native_source_files"]==364 and inherited["patch_source_files"]==9 and
         inherited["total_build_inverses"]==16 and inherited["all_inputs_unchanged"] and inherited["all_source_modes_preserved"] and
         inherited["original1200s_phase_implementation_unchanged"] and inherited["original3600s_resource_profile_unchanged"] and
         inherited["whole_original_supervisor_and_resource_unchanged"] and
         inherited["all_original_limits_and_terminal_predicates_unchanged"] and inherited["original3675_builder_gate_still_required"] and
         len(inherited["source_proof_corruption_controls"])==8 and len(inherited["closed_directory_and_mode_controls"])==2,
         "entire original15/16/22/364 verifiers and all16 original build inverses")
    inverse_reports=[]
    for target,record in (("build.py","inspection-build-derivation.json"),("resource_build.py","inspection-resource-derivation.json")):
        d=json.loads(capture(HERE/record));before=capture(a.parent_native/target,d["original"]);after=capture(HERE/target,d["derived"])
        text=before.decode()
        for edit in d["changes"]:
            need(text.count(edit["before"])==edit["count"],"whole original forward edit occurrence")
            text=text.replace(edit["before"],edit["after"])
        need(text.encode()==after,"entire new controller reproduced")
        for edit in reversed(d["changes"]):
            need(text.count(edit["after"])==edit["count"],"whole inverse edit occurrence")
            text=text.replace(edit["after"],edit["before"])
        need(text.encode()==before and d["complete_original_file_inverse"],"entire original controller recovered")
        oldtree,newtree=ast.parse(before),ast.parse(after)
        for variable in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
            def values(tree):
                return [ast.dump(n.value,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign) and
                    any(isinstance(t,ast.Name) and t.id==variable for t in n.targets)]
            need(values(oldtree)==values(newtree),"whole original limit/error contract "+variable)
        if target=="build.py":
            def phases(tree):
                return [ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="phase"]
            need(len(phases(oldtree))==1 and phases(oldtree)==phases(newtree),"complete original1200 phase/streams/cleanup")
            start=before.index(b"        need(successor['status']");end=before.index(b"        part=builder",start)
            need(after.count(before[start:end])==1,"whole original3675/3670/ND builder gate is byte-identical")
        inverse_reports.append({"target":target,"original":d["original"],"derived":d["derived"],"edits":len(d["changes"]),"complete_inverse":True})
    for name in ("native-builder-lock.json","native-basis-process.py","native-basis-resource.py"):
        need(capture(HERE/name)==capture(a.parent_native/name)==capture(a.common_native/name)==capture(a.basis_native/name),
             "whole original tools/resource/supervisor through every parent")
    common,physical=S.admit(a.source_output,HERE/"source-package",a.parent_output,a.parent_native,capture)
    need(common["source"]==S.COMMON and physical["status"]=="PASS_COMPLETE_PHYSICAL_VERSIONED_INSPECTION_AND_ORIGINAL3700_CHAIN" and
         physical["complete_composer_physical_ledger_reproduced"],"entire new physical gate and unchanged original3675 result")
    proof=json.loads(capture(a.source_output/"source-admission.json"))
    original_common=old.legacy(a.common_native,capture)
    original_base=module(a.basis_native/"source_admission.py","metadata3700_original3692_validate")
    original_Adam=original_common.legacy(capture)
    tests=[
        ("wrong_actual_source",lambda p:p["source"].update(bytes=1)),
        ("changed_original_parent_proof",lambda p:p["complete_parent_source_proof"]["source"].update(bytes=1)),
        ("changed_original_parent_physical",lambda p:p["complete_parent_physical_admission"]["source"].update(bytes=1)),
        ("lost_whole_inverse",lambda p:p["whole_parent_projection"].update(whole_parent_inverse=False)),
        ("lost_changed_body",lambda p:p["changed_functions"].pop()),
        ("lost_direct_ancestor",lambda p:p["all_seventeen_direct_whole_source_inverses"].pop()),
        ("lost_source_input",lambda p:p["source_inputs"].pop(next(iter(p["source_inputs"])))),
        ("weakened_partition_capacity",lambda p:p["complete_original_partition_report"]["partition_capacity"].update(global_patch_capacity=32769)),
        ("old_mode_semantics_changed",lambda p:p.update(old_opcode96_all_modes_and_refusals_preserved=False)),
        ("legacy_entry_changed",lambda p:p.update(old_HTORCH03_complete_entry_and_frame_bodies_preserved=False)),
        ("wrong_new_magic",lambda p:p.update(new_protocol_magic="HTORCH03")),
        ("wrong_new_version",lambda p:p.update(new_protocol_version=0)),
        ("missing_private_body_inverse",lambda p:p["whole_parent_projection"]["whole_function_inverses"].pop()),
        ("unknown_new_operation_admitted",lambda p:p.update(new_protocol_single_read_only_metadata_command=False)),
        ("numeric_transfer",lambda p:p.update(numerical_qualification_transferred=True))]
    rejected=[]
    for name,mutate in tests:
        changed=copy.deepcopy(proof);mutate(changed)
        try:S.validate(changed,old,original_common,original_base,original_Adam)
        except (ValueError,KeyError,TypeError) as error:rejected.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupt successor source proof admitted: "+name)
    directory_controls=[]
    with tempfile.TemporaryDirectory(prefix="HeptaTorch-inspection3710-controls-") as directory:
        root=Path(directory)
        lock=json.loads(read(HERE/"source-package/source-lock.json"))
        for name in list(lock["files"])+["source-lock.json"]:
            p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(read(HERE/"source-package"/name));p.chmod(0o644)
        def temporary_capture(path,wanted=None):
            raw=read(path)
            if wanted is not None:need(pin(raw)==wanted,"whole temporary corruption input")
            return raw
        S.closed(root,temporary_capture,"source-lock.json",None,10)
        extra=root/"undeclared.txt";extra.write_bytes(b"undeclared frozen source\n");extra.chmod(0o644)
        try:S.closed(root,temporary_capture,"source-lock.json",None,10)
        except ValueError as error:directory_controls.append({"name":"undeclared_source_member","status":"REJECTED","error":str(error)})
        else:raise ValueError("extra source member admitted")
        extra.unlink();mode=root/"README.md";mode.chmod(0o600)
        try:S.closed(root,temporary_capture,"source-lock.json",None,10)
        except ValueError as error:directory_controls.append({"name":"changed_mode0644","status":"REJECTED","error":str(error)})
        else:raise ValueError("wrong source mode admitted")
        mode.chmod(0o644);S.closed(root,temporary_capture,"source-lock.json",None,10)
    helps=[]
    for name in ("build.py","resource_build.py"):
        argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"]
        r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
        need(r.returncode==0 and not r.stderr,"actual isolated new CLI help")
        for flag in (b"--common-native",b"--patch-package",b"--actual-common",b"--basis-native",b"--compiler",b"--parent-output",b"--parent-native",b"--output"):
            need(flag in r.stdout,"actual entire new CLI flag "+flag.decode())
        helps.append({"script":name,"argv":argv,"exit_code":r.returncode,"stdout":pin(r.stdout),"stderr":pin(r.stderr)})
    for path,wanted in inputs.items():
        need(read(path)==wanted and stat.S_IMODE(Path(path).stat().st_mode)==modes[path],"whole final source ledger and modes unchanged")
    result={"schema":"heptatorch.public-tensor-inspection.complete-build-source-check.v1",
        "status":"PASS_COMPLETE_VERSIONED_INSPECTION3710_BUILD_SOURCE_ONLY","source_files":len(expected),"source_component_files":10,
        "original_parent_native_source_files":15,"original_common_native_source_files":16,
        "original_Adam_native_source_files":22,"original_native_source_files":364,"patch_source_files":9,"total_build_inverses":18,
        "complete_original_verifier_result":inherited,"complete_original_verifier_stdout":pin(original_out.getvalue().encode()),
        "new_complete_controller_inverses":inverse_reports,"source_proof_corruption_controls":rejected,
        "closed_directory_and_mode_controls":directory_controls,"actual_cli_help":helps,"complete_physical_source_admission":physical,
        "original1200s_phase_implementation_unchanged":True,"original3600s_resource_profile_unchanged":True,
        "whole_original_supervisor_and_resource_unchanged":True,"all_original_limits_and_terminal_predicates_unchanged":True,
        "original3675_builder_gate_still_required":True,"all_inputs_unchanged":True,"all_source_modes_preserved":True,
        "inputs":{p:dict(pin(raw),mode=modes[p]) for p,raw in inputs.items()},"compiler_executed":False,"linker_executed":False,
        "new_native_executed":False,"Torch_reference_executed":False,"numerical_qualification_transferred":False,
        "Owner_capture_executed":False,"storage_hex_status":"OPEN_NOT_RETURNED","full35_status":"OPEN"}
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False));return result
if __name__=="__main__":main()
