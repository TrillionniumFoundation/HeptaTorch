#!/usr/bin/env python3
"""Reopen the complete original Saved219 cold archive and bind all actual artifacts."""
import argparse, ast, hashlib, importlib.util, json, resource, stat, sys, tarfile
from pathlib import Path, PurePosixPath

def need(value, message):
    if not value: raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def same(raw, expected, message):
    actual=pin(raw)
    for key in ("bytes", "sha256", "git_blob_sha1"):
        if key in expected: need(actual[key]==expected[key], message+"/"+key)
    return actual

def signature(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)

def read(path):
    first=path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink==1, "ordinary single-link file "+str(path))
    raw=path.read_bytes()
    need(signature(first)==signature(path.lstat()) and len(raw)==first.st_size, "whole stable file "+str(path))
    return raw

def derive(item):
    before, after=item["before"],item["after"]
    same(before.encode(),item["original"],"inverse original")
    same(after.encode(),item["current"],"inverse current")
    forward=before
    for change in item["edits"]:
        need(forward.count(change["before"])==change["count"],"whole forward exact count")
        forward=forward.replace(change["before"],change["after"])
    need(forward==after,"whole forward exact body")
    backward=after
    for change in reversed(item["edits"]):
        need(backward.count(change["after"])==change["count"],"whole backward exact count")
        backward=backward.replace(change["after"],change["before"])
    need(backward==before,"whole backward exact body")
    return dict(original=item["original"],current=item["current"],edits=len(item["edits"]),complete_forward_and_inverse=True)

def main():
    ap=argparse.ArgumentParser()
    for name in ("inputs","archive","cold-root","repository","output"): ap.add_argument("--"+name,required=True,type=Path)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated complete reader")
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
    resource.setrlimit(resource.RLIMIT_CPU,(180,180))
    root=args.inputs.resolve(strict=True); output=args.output.resolve()
    need(not output.exists(),"new output only")
    source_raw=read(root/"source-master.json"); source=json.loads(source_raw)
    raw=read(root/"cold-master.json"); master=json.loads(raw)
    same(raw,dict(bytes=12465,sha256="344baacba30b20ff69decc51d73de189f289669e40c00ffefe4c6eb5d3f980c4",git_blob_sha1="14765f313dfe5623afa10ec5343eb4ec6478ef27"),"cold master")
    same(source_raw,dict(bytes=6654,sha256="40bbc9870c76f0775f829afbcfc8fca86ba6640877a907f514e684000fa173f5",git_blob_sha1="65bc90247aa73029d5d17e8be6d92c329dfca34f"),"source master")
    capraw=read(root/"actual-capsule.json"); same(capraw,master["actual_capsule"],"complete original cold capsule")
    cap=json.loads(capraw)
    manifest_raw=read(root/"complete-manifest.json"); manifest=json.loads(manifest_raw)
    need(cap["metadata_text"]["own-cold-complete-manifest.json"].encode()==manifest_raw,"whole original manifest")
    for metadata in master["metadata"]: same(cap["metadata_text"][metadata["name"]].encode(),metadata,"original metadata "+metadata["name"])
    inverse_raw=read(root/"whole-inverse.json"); inverse=json.loads(inverse_raw)
    inverse_proofs=[derive(inverse),derive(inverse["reader"])]
    need(inverse["whole_inverse"] is True and inverse["reader"]["ancestor2077_wrong_FUNCTIONS_literal_preserved"] is True,"original full inverse boundary")
    old_funcs={node.name:ast.dump(node,include_attributes=False) for node in ast.parse(inverse["before"]).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
    new_funcs={node.name:ast.dump(node,include_attributes=False) for node in ast.parse(inverse["after"]).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
    for name in inverse["unchanged_helpers"]: need(old_funcs[name]==new_funcs[name],"unchanged original helper "+name)
    transport=json.loads(read(root/"transport-proof.json"))
    need(transport["complete_contiguous_decoded_bytes"] is True and transport["archive"]["sha256"]==master["archive"]["sha256"],"complete separate transport decode")
    archive_raw=read(args.archive)
    same(archive_raw,master["archive"],"full original compressed cold archive")
    same(archive_raw,manifest["archive"],"original archived manifest identity")
    need(manifest["files"]==182 and manifest["bytes"]==64518292 and len(manifest["members"])==182,"entire cold population")
    need(manifest["complete_archive_reopened_every_member"] is True and manifest["original_files_unchanged"] is True,"original full archive closure")
    original_before=signature(args.archive.lstat())
    rows={}; small={}; native_signatures={}; compared_bytes=0; total=0
    with tarfile.open(args.archive,mode="r:xz") as stream:
        for member in stream:
            name=member.name; p=PurePosixPath(name)
            need(name==p.as_posix() and not p.is_absolute() and all(v not in ("","..",".") for v in p.parts),"canonical member")
            need(member.isreg() and name not in rows and name in manifest["members"],"unique declared regular member")
            expected=manifest["members"][name]
            need(0<=member.size<=64<<20 and member.size==expected["bytes"] and member.mode==expected["mode"],"whole declared member extent/mode")
            body=stream.extractfile(member).read(member.size+1)
            value=same(body,expected,"whole member "+name)
            physical=expected["physical"]
            need(len(physical)==7 and all(type(v) is int for v in physical) and stat.S_ISREG(physical[2]) and stat.S_IMODE(physical[2])==member.mode and physical[3]==member.size and physical[6]==1,"lossless original metadata")
            rows[name]=dict(**value,mode=member.mode);total+=len(body)
            if name.startswith("own-cold-v1/native/"):
                current=args.cold_root/name
                need(read(current)==body,"current original native file equals entire archived member "+name)
                native_signatures[str(current)]=signature(current.lstat());compared_bytes+=len(body)
            if name in cap["metadata_text"]: need(body==cap["metadata_text"][name].encode(),"entire metadata text "+name)
            if name.endswith(".json") or name.startswith("execution-source/") or name.startswith("cold-process-v1/"): small[name]=body
    need(rows.keys()==manifest["members"].keys() and total==64518292,"complete182 set and bytes")
    need(signature(args.archive.lstat())==original_before,"original archive unchanged during complete read")
    for item in master["execution_sources"]: same(small["execution-source/"+item["name"]],item,"complete execution source "+item["name"])
    need(small["execution-source/cold-source-v1/build.py"]==inverse["after"].encode(),"exact derived cold entry")
    need(small["execution-source/cold-source-v1/artifacts38.py"]==inverse["reader"]["after"].encode(),"exact derived all120 reader")
    need(small["execution-source/cold-source-v1/whole-inverse.json"]==inverse_raw,"whole inverse execution copy")
    report=json.loads(small["own-cold-v1/report.json"]); build=json.loads(small["own-cold-v1/native/build.json"])
    policy=json.loads(small["own-cold-v1/source-policy.json"])
    need(report["status"]=="PASS_OWN2090_LOCAL_COLD_ONLY" and report["phase"]=="complete","original cold completed")
    need((report["objects"],report["tool_processes"],report["artifacts"])==(38,39,120),"original declared cold counts")
    need((build["functions"],build["blocks"],build["instructions"],build["units_planned"])==(2090,22845,90104,38),"full original parser counts")
    need(build["objects_reused"] is False and build["all_inputs_unchanged"] is True and build["link_exit"]==0,"fresh original build")
    need(build["limits"]==dict(blocks=2560,blocks_per_function=256,functions=256,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096),"all original resource limits unchanged")
    need(policy["functions"]==2090 and policy["unchanged_bodies"]==2075 and len(policy["added"])==13 and policy["changed"]==["so_audit_records","command"],"complete2090 function body accounting")
    need(policy["candidate"]==report["candidate_source"] and policy["candidate"]["sha256"]==source["aggregate"]["sha256"],"same complete candidate source")
    for name in ("own-cold-v1/source.hepta","own-cold-v1/native/runtime.hepta","own-cold-v1/partition/runtime.hepta"):
        need({k:rows[name][k] for k in ("bytes","sha256","git_blob_sha1")}==policy["candidate"],"entire candidate copy "+name)
    artifact_binding=report["full_native_binding"]["all120_artifacts"]
    need(artifact_binding["functions"]==2090 and artifact_binding["units"]==38 and len(artifact_binding["artifacts"])==120,"all120 artifact binding")
    for name, expected in artifact_binding["artifacts"].items():
        actual=rows["own-cold-v1/native/"+name]
        need(all(actual[k]==expected[k] for k in ("bytes","sha256")),"original actual artifact "+name)
    runner=json.loads(small["cold-process-v1/runner.json"])
    need(runner==manifest["original_process"] and runner["started"] is True and runner["exit_code"]==0 and runner["forced_cleanup"] is False and not runner["cleanup_errors"] and not runner["running_descendants_after_cleanup"],"original natural cold completion")
    for name in ("stdout","stderr"):
        stream=small["cold-process-v1/runner."+name]
        need(runner[name+"_EOF"] is True and len(stream)==runner[name+"_bytes"] and hashlib.sha256(stream).hexdigest()==runner[name+"_sha256"],"complete original supervisor "+name)
    need(runner["stdout_bytes"]==944 and runner["stderr_bytes"]==0,"complete original original cold streams")
    need(cap["original_execution_sdk"]["first"]["session_id"]==83625 and cap["original_execution_sdk"]["terminal"]["exit_code"]==0,"original actual cold SDK identity")
    repository=args.repository.resolve(strict=True)
    original_path=repository/"tests/native_extensions_v3/cold_pair.py"
    original=read(original_path)
    same(original,dict(bytes=9857,sha256="4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",git_blob_sha1="30f02306a24beff1b8a9219f9baa1801bb0d6924"),"whole original120 reader")
    adapter_path=root/"artifacts38.py"; adapter=read(adapter_path)
    need(adapter==small["execution-source/cold-source-v1/artifacts38.py"],"complete original adapter")
    spec=importlib.util.spec_from_file_location("root_saved219_artifacts38",adapter_path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    derived_proof=module.proof(repository)
    actual=module.bind(args.cold_root/"own-cold-v1/native",2090,"typed_saved2090_v1",repository)
    need(actual==artifact_binding,"all original120 predicates replayed with whole original report equality")
    need(read(original_path)==original and read(adapter_path)==adapter,"original reader and adapter unchanged")
    for name, expected in native_signatures.items(): need(signature(Path(name).lstat())==expected,"native artifact unchanged after original reader")
    need(report["Torch_executed"] is False and report["result_executable_executed"] is False and report["runtime_qualified"] is False,"original build evidence boundary")
    result=dict(schema="heptatorch.root.saved219.whole-cold-review.v1",
        status="PASS_COMPLETE_ORIGINAL182_ARCHIVE_AND_ORIGINAL120_READER",
        cold_master=pin(raw),source_master=pin(source_raw),actual_capsule=pin(capraw),
        archive=pin(archive_raw),members=182,payload_bytes=total,
        all_members=rows,metadata_integers_lossless=True,
        complete_native_files_compared_byte_for_byte=len(native_signatures),
        complete_native_bytes_compared=compared_bytes,
        full_inverse_proofs=inverse_proofs,unchanged_helpers=inverse["unchanged_helpers"],
        original_reader=pin(original),original_adapter=pin(adapter),original_reader_derivation=derived_proof,
        all120_original_reader_result=actual,original_cold_process=runner,
        new_native_execution=False,new_compiler_execution=False,new_Torch_execution=False,
        default_profile_changed=False,full_SavedVariable_qualification=False)
    output.parent.mkdir(parents=True,exist_ok=True)
    encoded=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with output.open("xb") as stream: stream.write(encoded)
    print(json.dumps(dict(status=result["status"],report=pin(encoded),members=182,payload_bytes=total,native_files=len(native_signatures),original_artifacts=120),sort_keys=True))

if __name__=="__main__": main()
