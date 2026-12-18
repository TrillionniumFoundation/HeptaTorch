"""Invoke a complete3485 cold reader in a separate, bounded Python process.

The unchanged source-only stage supervisor owns the child and its full streams.
Its permanent producer audit hooks remain in that child. This adapter never
imports or executes binding.bind in a subsequent native workload process.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
BASIS_CUSTODY={"bytes":6107,"sha256":"901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}
BASIS_STAGE={"bytes":9765,"sha256":"dd4d6f6143ce06b35de0f8661c4714a5e05a0ac505ce86daf242f94d89b84c15"}
OWN_FILES={"reader.py","basis-custody.py","basis-stage.py"}
FALSE_FIELDS=("historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","original876_35_F64_qualified","full_argument_domain_qualification")

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def custody():
    path=HERE/"basis-custody.py";raw=path.read_bytes()
    need(pin(raw)==BASIS_CUSTODY and not path.is_symlink(),"whole unchanged original physical custody")
    spec=importlib.util.spec_from_file_location("isolated3485_original_custody",path)
    K=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),K.__dict__)
    K.read(path,BASIS_CUSTODY,0o644)
    return K

def source_paths():
    return [HERE/n for n in sorted(OWN_FILES|{"inputs.json"})]

def bootstrap(expected_lock):
    K=custody()
    raw,lockrow=K.read(HERE/"inputs.json",mode=0o644)
    need(type(expected_lock) is str and len(expected_lock)==64 and pin(raw)["sha256"]==expected_lock,"caller-fixed complete isolated reader")
    lock=K.parse_json(raw)
    need(set(lock)=={"schema","files","scope"} and lock["schema"]=="heptatorch.factory3485.isolated-reader-inputs.v1" and lock["scope"]=="ISOLATED_COMPLETE_READER_NO_NATIVE_EXECUTION","explicit isolation scope")
    need(set(lock["files"])==OWN_FILES,"complete helper population")
    rows={"inputs.json":lockrow}
    for name,want in lock["files"].items():rows[name]=K.read(HERE/name,want,0o644)[1]
    need(K.same(lock["files"]["basis-custody.py"],BASIS_CUSTODY) and K.same(lock["files"]["basis-stage.py"],BASIS_STAGE),"both full unchanged original helpers")
    C=K.load(HERE/"basis-stage.py","isolated3485_original_bounded_stage")
    return K,C,rows

def canonical(K,path,kind):
    path=Path(path)
    K.need(path.is_absolute() and path.resolve(strict=True)==path and (path.is_dir() if kind=="directory" else path.is_file()),"canonical "+kind)
    return path

def current_inputs(K,args):
    consumer=canonical(K,args.consumer,"directory")
    cold=canonical(K,args.build,"directory")
    source_package=canonical(K,args.source_package,"directory")
    raw,lockrow=K.read(consumer/"inputs.json",mode=0o644)
    need(type(args.expected_consumer_lock_sha256) is str and len(args.expected_consumer_lock_sha256)==64 and pin(raw)["sha256"]==args.expected_consumer_lock_sha256,"whole caller-fixed cold consumer lock")
    lock=K.parse_json(raw)
    need(type(lock["files"]) is dict and {"build.py","binding.py","custody.py","derivation.py"}.issubset(lock["files"]),"complete explicit cold reader closure")
    need(all(type(n) is str and n and Path(n).name==n and n not in (".","..","inputs.json") for n in lock["files"]),"canonical direct code inputs")
    files={"inputs.json":lockrow}
    for name,want in lock["files"].items():files[name]=K.read(consumer/name,want,0o644)[1]
    CK=K.load(consumer/"custody.py","isolated3485_selected_exact_cold_custody")
    _,verified=CK.bootstrap(consumer,args.expected_consumer_lock_sha256)
    need(K.same(files,verified) and CK.PROFILE==args.expected_profile,"every selected cold source byte and actual profile")
    need(type(CK.SOURCE["bytes"]) is int and K.same(CK.SOURCE,{"bytes":args.expected_source_bytes,"sha256":args.expected_source_sha256}),"explicit complete source identity")
    raw,toprow=K.read(cold/"build.json",mode=0o644)
    need(type(args.expected_build_report_sha256) is str and len(args.expected_build_report_sha256)==64 and pin(raw)["sha256"]==args.expected_build_report_sha256,"complete caller-fixed actual cold report")
    top=K.parse_json(raw)
    need(top["profile"]==CK.PROFILE and top["consumer_package"]==str(consumer) and top["consumer_lock_sha256"]==args.expected_consumer_lock_sha256,"actual selected cold producer")
    need(top["source_package"]==str(source_package) and top["source_report_sha256"]==args.expected_source_report_sha256 and top["successor_source_report_sha256"]==args.expected_successor_report_sha256,"exact original and successor admission reports")
    for n,want in (("functions",3485),("units",30),("native_processes",31)):
        need(type(top[n]) is int and top[n]==want,"complete cold population "+n)
    binary=canonical(K,args.binary,"file")
    need(binary==cold/"native/heptatorch","actual image from selected cold")
    need(type(args.expected_native_bytes) is int and args.expected_native_bytes>0 and type(args.expected_native_sha256) is str and len(args.expected_native_sha256)==64,"explicit actual image pin")
    native=K.read(binary,{"bytes":args.expected_native_bytes,"sha256":args.expected_native_sha256},0o755)[1]
    need(top["native"]["path"]==str(binary) and K.same({n:top["native"][n] for n in ("bytes","sha256")},{n:native[n] for n in ("bytes","sha256")}),"whole actual image matches original cold report")
    return {"cold_consumer":files,"selected_profile":CK.PROFILE,"selected_source":CK.SOURCE,"actual_build":toprow,"actual_native":native,"source_package":str(source_package)}

def command(args,result):
    return [sys.executable,"-I","-S","-B",str(args.consumer/"binding.py"),"--build",str(args.build),"--source-package",str(args.source_package),"--expected-source-report-sha256",args.expected_source_report_sha256,"--expected-successor-report-sha256",args.expected_successor_report_sha256,"--expected-lock-sha256",args.expected_consumer_lock_sha256,"--output",str(result)]

def validate_result(K,args,inputs,result):
    need(result["status"]==args.expected_binding_status and result["profile"]==args.expected_profile,"complete caller-expected binding status")
    need(K.same(result["source"],inputs["selected_source"]) and result["native_sha256"]==args.expected_native_sha256,"same complete source and actual image")
    for n,want in (("functions",3485),("units",30),("native_compile_and_link_processes",31),("source_input_count",77),("original_direct_roles",33)):
        need(type(result[n]) is int and result[n]==want,"strict complete reader population "+n)
    need(K.same(result["build_report"],inputs["actual_build"]) and K.same(result["consumer_inputs"],inputs["cold_consumer"]),"full original report and every actual consumer field")
    for n in FALSE_FIELDS:need(result[n] is False,"no numerical or historical qualification transfer "+n)
    need(result["complete_native_artifact_binding"]["native_sha256"]==args.expected_native_sha256,"whole artifact reader identity")
    source=result["complete_source_replay"]
    need(source["all_original_fields_and_physical_identities_equal"] is True and K.same(source["source"],inputs["selected_source"]),"actual independent complete source replay")
    need(set(result["explicit_source_replay_processes"])=={"before","after"} and len(result["original_outer_processes"])==3,"both original full-source boundaries and three original stages")
    return result

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated caller with active assertions")
    K,C,own=bootstrap(args.expected_reader_lock_sha256)
    args.consumer=canonical(K,args.consumer,"directory")
    args.build=canonical(K,args.build,"directory")
    args.source_package=canonical(K,args.source_package,"directory")
    args.binary=canonical(K,args.binary,"file")
    out=args.output
    need(out.is_absolute() and out.parent.resolve(strict=True)==out.parent and not out.exists() and not out.is_symlink(),"fresh separate reader evidence")
    for directory in (args.consumer,args.build,args.source_package,HERE):
        need(not out.is_relative_to(directory) and not directory.is_relative_to(out),"reader evidence outside every immutable input")
    inputs=current_inputs(K,args)
    out.mkdir(exist_ok=False)
    result_path=out/"complete-binding.json";argv=command(args,result_path)
    _,python=K.read(Path(sys.executable).resolve(strict=True))
    plan={"schema":"heptatorch.factory3485.isolated-full-reader-plan.v1","argv":argv,"cwd":str(args.build),"timeout_seconds":1200,"cleanup_timeout_seconds":15,"address_space_limit_bytes":4*(1<<30),"cpu_affinity_count":1,"file_creation_umask":0o022,"python":python,"inputs":inputs,"reader_inputs":own,"binding_status":args.expected_binding_status,"profile":args.expected_profile,"permanent_producer_hooks_confined_to_child":True,"native_executed":False}
    K.save(out/"plan.json",plan)
    try:
        terminal=C.stage(K,argv,args.build,out/"process",1200)
        process=C.read_stage(K,out/"process",argv,args.build,terminal)
        raw,resultrow=K.read(result_path,mode=0o644)
        result=validate_result(K,args,inputs,K.parse_json(raw))
        ending=current_inputs(K,args);_,_,own_after=bootstrap(args.expected_reader_lock_sha256)
        need(K.same(ending,inputs) and K.same(own_after,own),"all original source and image identities unchanged after full child")
        report={"schema":"heptatorch.factory3485.isolated-full-reader.v1","status":"PASS_COMPLETE3485_READER_IN_SEPARATE_PROCESS_ONLY","profile":args.expected_profile,"source":inputs["selected_source"],"native_sha256":args.expected_native_sha256,"complete_binding":resultrow,"complete_original_binding_result":result,"actual_reader_process":process,"inputs_before":inputs,"inputs_after":ending,"reader_inputs":own,"permanent_producer_hooks_confined_to_child":True,"native_executed":False,"Torch_executed":False,"numerical_qualification_transferred":False}
        K.save(out/"report.json",report)
        return report
    except BaseException:
        if not (out/"failure.json").exists():K.save(out/"failure.json",{"status":"FAIL_COMPLETE3485_ISOLATED_READER","traceback":traceback.format_exc(),"native_executed":False})
        raise

def arguments():
    p=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    for n in ("consumer","build","binary","source-package","output"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("expected-reader-lock-sha256","expected-consumer-lock-sha256","expected-build-report-sha256","expected-source-report-sha256","expected-successor-report-sha256","expected-source-sha256","expected-native-sha256","expected-profile","expected-binding-status"):p.add_argument("--"+n,required=True)
    for n in ("expected-source-bytes","expected-native-bytes"):p.add_argument("--"+n,type=int,required=True)
    return p.parse_args()

if __name__=="__main__":
    result=run(arguments());print(result["status"],flush=True)
