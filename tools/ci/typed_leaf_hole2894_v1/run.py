#!/usr/bin/env python3
"""One independent public-input2895 cold build and the complete fresh storage-hole4 gate."""
import argparse,ast,hashlib,importlib.util,json,os,shutil,sys,traceback
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve().parent
BUILDER="tools/current_runtime/typed_leaf_hole2894_v1/build.py"
BINDING="tests/typed_leaf_hole2894_v1/binding.py"
CI="tools/ci/typed_leaf_hole2894_v1"
TEST="tests/typed_leaf_hole2894_v1"
ARTIFACT="artifacts/current_runtime/typed_leaf_hole2894_v1"
SOURCE="c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556"
NATIVE="c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc"
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path);a=path.stat()
    with path.open("rb")as h:r=dict(bytes=a.st_size,sha256=hashlib.file_digest(h,"sha256").hexdigest())
    b=path.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_mode),"whole file immutable read "+str(path))
    return r
def save(path,value):
    with path.open("x")as h:json.dump(value,h,indent=2,sort_keys=True,allow_nan=False);h.write("\n")
def census(repo,pins):
    result={}
    for name,expected in sorted(pins.items()):
        path=repo/name;need(path.is_file() and not path.is_symlink(),"regular source "+name)
        result[name]=pin(path);need(result[name]==expected,"entire locked input "+name)
    return result
def load(repo,name,pins,label):
    need(pin(repo/name)==pins[name],"whole pinned module before import")
    spec=importlib.util.spec_from_file_location(label,repo/name);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(pin(repo/name)==pins[name],"whole pinned module after import");return m
def main():
    q=argparse.ArgumentParser(allow_abbrev=False)
    q.add_argument("--repository",type=Path,required=True);q.add_argument("--source-lock",type=Path,required=True)
    q.add_argument("--source-lock-sha256",required=True);q.add_argument("--output",type=Path,required=True)
    q.add_argument("--reference-prefix",type=Path);q.add_argument("--plan",action="store_true")
    a=q.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use -I -S -B")
    repo=a.repository.resolve(strict=True);lockpath=a.source_lock.resolve(strict=True)
    need(pin(lockpath)["sha256"]==a.source_lock_sha256,"entire explicitly pinned source lock")
    lock=json.loads(lockpath.read_bytes())
    need(lock["schema"]=="heptatorch.hole2895.ci-source-lock.v1" and lock["functions"]==2895
         and lock["source_sha256"]==SOURCE and lock["native_sha256"]==NATIVE,"fixed final public candidate identity")
    pins=lock["files"]
    need(len(pins)>40 and len(pins)==len(set(pins)),"whole source support population")
    for name,identity in pins.items():
        p=PurePosixPath(name)
        need(not p.is_absolute() and ".." not in p.parts and str(p)==name
             and set(identity)=={"bytes","sha256"},"canonical exact source entry")
    need(Path(__file__).resolve()==repo/CI/"run.py" and pin(Path(__file__))==pins[CI+"/run.py"],"complete executing coordinator source")
    before=census(repo,pins);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    save(out/"source-inputs-before.json",before);shutil.copy2(lockpath,out/"source-lock.json")
    copied=out/"repository";copied.mkdir()
    for name in sorted(pins):
        target=copied/name;target.parent.mkdir(parents=True,exist_ok=True)
        with (repo/name).open("rb")as src,target.open("xb")as dst:shutil.copyfileobj(src,dst,1<<20)
        target.chmod(0o644)
    need(census(copied,pins)==before,"whole independent locked repository copy")
    parsed=[]
    for name in pins:
        if name.endswith(".py"):ast.parse((copied/name).read_bytes(),filename=name);parsed.append(name)
    inverse=json.loads((copied/CI/"cold-fixed-source-inverse.json").read_bytes())
    current=(copied/CI/"cold-fixed.py").read_text()
    for edit in reversed(inverse["edits"]):
        need(current.count(edit["after"])==edit["count"],"every complete cold coordinator inverse selector")
        current=current.replace(edit["after"],edit["before"])
    need(current.encode()==(copied/CI/"cold.py").read_bytes() and inverse["complete_original_cold_driver_byte_inverse"],
         "entire original source-chain/cold coordinator inverse")
    save(out/"complete-cold-driver-source-inverse.json",dict(complete_original_cold_driver_byte_inverse=True,
        old_source=pin(copied/CI/"cold.py"),current_source=pin(copied/CI/"cold-fixed.py"),edits=len(inverse["edits"])))
    stages=[
        dict(name="one-cold2895",source_chain=[2849,2873,2876,2885,2894],actual_cold_builds=1,functions=2895,objects=55,native_processes=56),
        dict(name="fresh-reference-environment",fixed_python=True,fixed_official_Torch_wheel=True,complete_private17467_claimed=False),
        dict(name="fresh-original-hole4-reference",cases=4,backward_calls=12,complete_three_loaded_members=True),
        dict(name="actual-hole4-native",cases=4,backward_calls=12,all_original_numeric_Version_Storage_Owner_release_predicates=True)]
    save(out/"plan.json",dict(status="PASS_COMPLETE_LOCKED_INPUT_PLAN_ONLY",stages=stages,files=len(pins),
                              python_sources_AST_parsed=len(parsed),actual_HIA_executed=False,actual_Torch_executed=False,
                              old_unknown816_restarted=False,full_pytorch_rewrite_complete=False))
    if a.plan:
        after=census(repo,pins);need(after==before and census(copied,pins)==before,"entire source plan inputs unchanged")
        save(out/"source-inputs-after.json",after)
        print(json.dumps(dict(status="PASS_COMPLETE_LOCKED_INPUT_PLAN_ONLY",files=len(pins),stages=len(stages))),flush=True);return
    need(a.reference_prefix is not None and not a.reference_prefix.exists(),"fresh explicit reference prefix")
    builder=load(copied,BUILDER,pins,"hole2895_exact_original_complete_process_capture")
    terminals=[];bound_before=None;bound_after=None
    try:
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/CI/"cold-fixed.py"),
            "--repository",str(copied),"--capsule",str(copied/ARTIFACT/"parent2849-and-exact-toolchain.tar.xz"),
            "--output",str(out/"build")],out/"processes/01-complete-cold",3000))
        cold_report=json.loads((out/"build/report.json").read_bytes())
        need(cold_report["status"]=="PASS_PUBLIC_SOURCE_CHAIN_AND_ONE_ACTUAL2895_COLD_BUILD"
             and cold_report["actual_cold_builds"]==1 and cold_report["source_only_parent_chain"]==[2849,2873,2876,2885,2894],
             "one real final cold build after all complete parent inverses")
        cold=out/"build/cold";binding=load(copied,BINDING,pins,"hole2895_whole_cold_reader")
        bound_before=binding.bind(cold/"build.json",cold/"native/heptatorch")
        save(out/"complete-build-binding-before.json",bound_before)
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/CI/"environment.py"),
            "--repository",str(copied),"--prefix",str(a.reference_prefix.absolute()),"--output",str(out/"environment")],
            out/"processes/02-reference-environment",5400))
        environment=json.loads((out/"environment/report.json").read_bytes())
        need(environment["status"]=="PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT","actual private reference installation")
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/TEST/"reference.py"),
            "--python",environment["python"],"--wheel",environment["wheel"],"--fixture",str(copied/TEST/"fixture/hole4.py"),
            "--basis",str(copied/"tests/typed_leaf_three_active4_v1/fixture/three-active4.py"),
            "--source-admission",str(copied/TEST/"source-admission.json"),"--output",str(out/"reference")],
            out/"processes/03-fresh-reference4",1200))
        reference=json.loads((out/"reference/qualification.json").read_bytes())
        need(reference["status"]=="PASS_FRESH_LEAF_HOLE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE"
             and reference["cases"]==4 and reference["backward_calls"]==12,"all original fresh reference observations")
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/TEST/"run-fixed.py"),
            "--build",str(cold),"--binding",str(copied/BINDING),"--fixture",str(copied/TEST/"fixture/hole4.py"),
            "--reference",str(out/"reference/actual/report.json"),"--output",str(out/"native4")],
            out/"processes/04-actual-native4",1200))
        native=json.loads((out/"native4/qualification.json").read_bytes())
        need(native["status"]=="PASS_ACTUAL2895_LEAF_HOLE4_COMPLETE_NATIVE_PREDICATES"
             and native["cases"]==4 and native["backward_calls"]==12
             and native["complete_build_binding_before_after_identical"] and native["all_owner_gzip_crc_and_EOF"],
             "all original fresh numerical, Version, physical Storage, retained, release and whole Owner predicates")
        bound_after=binding.bind(cold/"build.json",cold/"native/heptatorch")
        save(out/"complete-build-binding-after.json",bound_after)
        need(bound_after==bound_before,"all55 objects,56 native build processes,15inputs,3outer processes and full source inverse unchanged")
    except BaseException:
        save(out/"failure.json",dict(status="FAIL_PUBLIC_HOLE2895_FRESH_REFERENCE_AND_NATIVE4",traceback=traceback.format_exc(),terminals=terminals))
        raise
    finally:
        after=census(repo,pins);copied_after=census(copied,pins)
        save(out/"source-inputs-after.json",after);save(out/"copied-source-inputs-after.json",copied_after)
        need(after==before and copied_after==before and pin(lockpath)["sha256"]==a.source_lock_sha256,
             "every whole original and copied producer/observer/toolchain capsule unchanged")
    report=dict(status="PASS_PUBLIC_ACTUAL2895_COLD_FRESH_REFERENCE_AND_COMPLETE_HOLE4",source_sha256=SOURCE,native_sha256=NATIVE,
        functions=2895,objects=55,native_build_processes=56,actual_cold_builds=1,source_only_parent_chain=[2849,2873,2876,2885,2894],
        cases=4,backward_calls=12,frames=native["frames"],owner_observations=native["owner_observations"],
        unique_owner_files=native["unique_owner_files"],all_unique_owner_bytes_read=native["all_unique_owner_bytes_read"],
        actual_Torch_executed=True,actual_HIA_application_executed=True,complete_three_loaded_Torch_members_before_after=True,
        whole_official_wheel_and_exact_Python=True,complete_original_observer_source_inverse=True,
        complete_native_predicates_and_entire_Owner_readback=True,complete_cold_binding_before_after=True,
        complete_locked_repository_before_after=True,terminals=terminals,
        inherited816_qualification_transferred=False,earlier_unknown816_restarted=False,
        full_fixed_private17467_qualification=False,full_pytorch_rewrite_complete=False)
    save(out/"qualification.json",report);print(json.dumps(report),flush=True)
if __name__=="__main__":main()
