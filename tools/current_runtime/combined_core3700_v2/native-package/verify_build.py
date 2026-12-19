#!/usr/bin/env python3
"""Verify the entire inherited builder chain and the complete physical3700 source gate."""
import argparse,ast,contextlib,copy,hashlib,importlib.util,io,json,stat,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ADAM_NATIVE_MANIFEST={"bytes":4401,"sha256":"152a07f6c0b01542712d074440d78dca8b3bb502dab3761c885a8efaec07c177"}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"whole ordinary input")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
    return raw
def module(path,label):
    sp=importlib.util.spec_from_file_location(label,path);v=importlib.util.module_from_spec(sp);sp.loader.exec_module(v);return v
def main(argv=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked verifier")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("basis-native","adam-native","adam-package","mse-package","parent","actual-parent","source-output"):
        ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args(argv);inputs={};modes={}
    def capture(path,want=None):
        path=Path(path).resolve();raw=read(path)
        if want is not None:need(pin(raw)==want,"whole frozen input: "+str(path))
        if str(path) in inputs:need(inputs[str(path)]==raw,"whole repeated input unchanged")
        inputs[str(path)]=raw;modes[str(path)]=stat.S_IMODE(path.stat().st_mode)
        return raw
    def whole_package(root,manifest_name,wanted,count):
        root=Path(root);raw=capture(root/manifest_name,wanted);doc=json.loads(raw)
        expected={**doc["files"],manifest_name:pin(raw)};paths=list(root.rglob("*"))
        need(len(expected)==count and all(not p.is_symlink() for p in paths) and
             {p.relative_to(root).as_posix() for p in paths if p.is_file()}==set(expected),"complete closed native package")
        for name,want in expected.items():
            rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"ordinary package member")
            capture(root/rel,want);need(stat.S_IMODE((root/rel).stat().st_mode)==0o644,"original0644 source mode")
            if name.endswith(".py"):ast.parse(inputs[str((root/rel).resolve())],filename=name)
        return doc
    manifest=whole_package(HERE,"native-source-manifest.json",None,16)
    need(manifest["functions"]==3700 and manifest["source_input_count"]==5,"full new source inventory")
    whole_package(a.adam_native,"native-source-manifest.json",ADAM_NATIVE_MANIFEST,22)
    S=module(HERE/"source_admission.py","core3700_full_admission")
    S.admit_basis(a.basis_native,capture)
    original=module(a.adam_native/"verify_build.py","core3700_complete_original_Adam_verifier")
    inherited_out=io.StringIO()
    with contextlib.redirect_stdout(inherited_out):
        original.main(["--basis-native",str(a.basis_native),"--source-proof",str(a.source_output/"adam3695/source-admission.json")])
    inherited=json.loads(inherited_out.getvalue())
    need(inherited["status"]=="PASS_COMPLETE_ADAM3695_BUILD_SOURCE_ONLY" and inherited["source_files"]==22 and
         inherited["source_component_files"]==12 and inherited["total_build_inverses"]==12 and
         inherited["all_inputs_unchanged"] and inherited["all_source_modes_preserved"] and
         inherited["original1200s_phase_implementation_unchanged"] and inherited["original3600s_resource_profile_unchanged"] and
         inherited["whole_original_supervisor_and_resource_unchanged"] and
         inherited["all_original_limits_and_terminal_predicates_unchanged"] and
         inherited["original3675_builder_gate_still_required"],"entire original22 and364-source verifiers and all12 inverses")
    inverse_reports=[]
    for target,record_name in (("build.py","joint3700-build-derivation.json"),("resource_build.py","joint3700-resource-derivation.json")):
        row=json.loads(capture(HERE/record_name));before=capture(a.adam_native/target,row["original"]);after=capture(HERE/target,row["derived"])
        text=before.decode()
        for edit in row["changes"]:
            need(text.count(edit["before"])==edit["count"],"exact whole forward edit occurrence")
            text=text.replace(edit["before"],edit["after"])
        need(text.encode()==after,"whole new controller reproduced")
        for edit in reversed(row["changes"]):
            need(text.count(edit["after"])==edit["count"],"exact whole inverse edit occurrence")
            text=text.replace(edit["after"],edit["before"])
        need(text.encode()==before,"whole original controller recovered")
        oldtree,newtree=ast.parse(before),ast.parse(after)
        for variable in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
            def values(tree):
                return [ast.dump(n.value,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign)
                  and any(isinstance(t,ast.Name) and t.id==variable for t in n.targets)]
            need(values(oldtree)==values(newtree),"entire original limit/error predicate "+variable)
        if target=="build.py":
            def phases(tree):return [ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="phase"]
            need(len(phases(oldtree))==1 and phases(oldtree)==phases(newtree),"entire original phase1200/streams/cleanup")
            first=before.index(b"        need(successor['status']")
            last=before.index(b"        part=builder",first)
            frozen=before[first:last]
            need(after.count(frozen)==1,"entire original3675/common3670/ND complete source gate remains byte-equal")
        inverse_reports.append({"target":target,"original":row["original"],"derived":row["derived"],"complete_inverse":True,"edits":len(row["changes"])})
    for name in ("native-builder-lock.json","native-basis-process.py","native-basis-resource.py"):
        need(capture(HERE/name)==capture(a.adam_native/name)==capture(a.basis_native/name),"whole original toolchain/resource/supervisor "+name)
    need(capture(HERE/"basis-adam-source-admission.py")==capture(a.adam_native/"source_admission.py"),"entire previous admission reader retained")
    common,physical=S.admit(a.source_output,HERE/"source-package",a.basis_native,a.adam_package,a.mse_package,capture,
                           saved_parent=a.parent,actual_parent=a.actual_parent)
    need(common["source"]==S.COMMON and physical["status"]=="PASS_COMPLETE_PHYSICAL3700_AND_UNCHANGED_PARENT_ADMISSION",
         "actual complete physical3700 gate and original3675 result")
    proof_raw=capture(a.source_output/"source-admission.json");proof=json.loads(proof_raw)
    old_admission=module(a.basis_native/"source_admission.py","core3700_original3692_validate")
    legacy=S.legacy(capture)
    tests=[("wrong_joint_source",lambda p:p["source"].update(bytes=1)),
      ("lost_MSE_projection",lambda p:p["whole_component_projections"]["whole_MSE3697_projection"].update(bytes=1)),
      ("lost_parent_inverse",lambda p:p["all_seventeen_direct_whole_source_inverses"].pop()),
      ("lost_Adam_input",lambda p:p["Adam_source_inputs"].pop(next(iter(p["Adam_source_inputs"])))),
      ("lost_MSE_control",lambda p:p["complete_MSE_source_proof"]["negative_controls"].pop()),
      ("weakened_partition_capacity",lambda p:p["complete_original_partition_report"]["partition_capacity"].update(global_patch_capacity=32769)),
      ("numeric_transfer",lambda p:p.update(numerical_qualification_transferred=True))]
    rejected=[]
    for name,mutate in tests:
        changed=copy.deepcopy(proof);mutate(changed)
        try:S.validate(changed,old_admission,legacy)
        except (ValueError,KeyError,TypeError) as error:rejected.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupted source proof admitted: "+name)
    directory_controls=[]
    with tempfile.TemporaryDirectory(prefix="HeptaTorch-core3700-source-controls-") as directory:
        root=Path(directory)
        for name in ("compose.py","component-lock.json","contract.json","README.md","source-lock.json"):
            target=root/name;target.write_bytes(read(HERE/"source-package"/name));target.chmod(0o644)
        def temporary_capture(path,wanted=None):
            value=read(path)
            if wanted is not None:need(pin(value)==wanted,"whole temporary source control")
            return value
        S.closed(root,temporary_capture,None,5)
        extra=root/"undeclared.txt";extra.write_bytes(b"undeclared ordinary source\n");extra.chmod(0o644)
        try:S.closed(root,temporary_capture,None,5)
        except ValueError as error:directory_controls.append({"name":"undeclared_complete_source_member","status":"REJECTED","error":str(error)})
        else:raise ValueError("undeclared source member admitted")
        extra.unlink();changed=root/"README.md";changed.chmod(0o600)
        try:S.closed(root,temporary_capture,None,5)
        except ValueError as error:directory_controls.append({"name":"changed_original_source_mode","status":"REJECTED","error":str(error)})
        else:raise ValueError("changed original source mode admitted")
        changed.chmod(0o644);S.closed(root,temporary_capture,None,5)
    helps=[]
    for name in ("build.py","resource_build.py"):
        argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"]
        result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
        need(result.returncode==0 and not result.stderr,"real isolated new CLI help")
        for flag in (b"--adam-package",b"--mse-package",b"--basis-native",b"--compiler",b"--output"):
            need(flag in result.stdout,"actual complete new CLI argument "+flag.decode())
        helps.append({"script":name,"argv":argv,"exit_code":result.returncode,"stdout":pin(result.stdout),"stderr":pin(result.stderr)})
    for path,wanted in inputs.items():
        need(read(path)==wanted and stat.S_IMODE(Path(path).stat().st_mode)==modes[path],"entire final source ledger and modes unchanged")
    report={"schema":"heptatorch.core3700.complete-build-source-check.v1",
      "status":"PASS_COMPLETE_CORE3700_BUILD_SOURCE_ONLY","source_files":len(manifest["files"])+1,
      "source_component_files":5,"original_Adam_native_source_files":22,"original_native_source_files":364,
      "original_source_component_files":353,"total_build_inverses":14,
      "complete_original_verifier_result":inherited,"complete_original_verifier_stdout":pin(inherited_out.getvalue().encode()),
      "new_complete_controller_inverses":inverse_reports,"source_proof_corruption_controls":rejected,
      "closed_directory_and_mode_controls":directory_controls,"actual_cli_help":helps,
      "complete_physical_source_admission":physical,
      "original1200s_phase_implementation_unchanged":True,"original3600s_resource_profile_unchanged":True,
      "whole_original_supervisor_and_resource_unchanged":True,
      "all_original_limits_and_terminal_predicates_unchanged":True,"original3675_builder_gate_still_required":True,
      "all_inputs_unchanged":True,"all_source_modes_preserved":True,
      "inputs":{p:dict(pin(raw),mode=modes[p]) for p,raw in inputs.items()},
      "compiler_executed":False,"linker_executed":False,"new_native_executed":False,
      "Torch_reference_executed":False,"numerical_qualification_transferred":False,"full35_status":"OPEN"}
    print(json.dumps(report,sort_keys=True,indent=2,allow_nan=False))
    return report
if __name__=="__main__":main()
