#!/usr/bin/env python3
"""Read all original wire60001 bodies and regenerate registered source only."""
import ast, base64, hashlib, json, lzma, os, stat, subprocess, sys, tarfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUNDLE=(14638,"b3e0f0b6701b135cc867de2d63a882c3025dd60758f3936a16aa517f191a4759")
PACKAGE="tools/current_runtime/typed_saved_adleaf60001_v1"
ELF="30ddae7a2b5e3ac713aace7fe22c45e16e9539e350e920829705d272c0147b72"
SOURCE="7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25"

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def unique(rows):
    out={}
    for k,v in rows:
        assert k not in out,("duplicate JSON field",k)
        out[k]=v
    return out
def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def identity(path):
    a=path.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink()
    fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
    h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(a.st_size).encode()+b"\0");n=0
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):
            h.update(b);g.update(b);n+=len(b)
    assert n==a.st_size and fields(a)==fields(path.lstat()),str(path)
    return dict(bytes=n,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest(),physical=fields(a))
def check(raw,expected):
    p=pin(raw)
    for k in ("bytes","sha256","git_blob_sha1"):
        if k in expected:assert p[k]==expected[k],(k,p[k],expected[k])
    return p
def safe(path):
    assert path and not path.startswith("/") and all(p not in ("",".","..") for p in path.split("/"))
    return path
def replace(text,before,after,count):
    assert before and text.count(before)==count,("whole source occurrence count",text.count(before),count)
    return text.replace(before,after)
def derivation(row):
    before=row["before"]["text"];after=row["after"]["text"]
    check(before.encode(),row["before"]);check(after.encode(),row["after"])
    actual=before
    for e in row["edits"]:actual=replace(actual,e["before"],e["after"],e["count"])
    assert actual==after
    for e in reversed(row["edits"]):actual=replace(actual,e["after"],e["before"],e["count"])
    assert actual==before
    return dict(before=pin(before.encode()),after=pin(after.encode()),edits=len(row["edits"]),whole_forward=True,whole_inverse=True)
def assemble(label,parts,expected):
    p=ROOT/(label+".tar.xz");offset=0;rows=[]
    with p.open("xb") as f:
        for i,part in enumerate(parts):
            raw=(ROOT/"carriers"/(label+"-"+str(i).zfill(2)+".json")).read_bytes()
            carrier=check(raw,part["carrier"]);value=parse(raw)
            assert value["offset"]==part["raw"]["offset"]==offset
            data=base64.b64decode(value["data_base64"],validate=True)
            q=check(data,part["raw"]);assert q["bytes"]==value["bytes"] and q["sha256"]==value["sha256"]
            f.write(data);rows.append(dict(index=i,offset=offset,carrier=carrier,payload=q));offset+=len(data)
        f.flush();os.fsync(f.fileno())
    actual=identity(p)
    assert all(actual[k]==expected[k] for k in ("bytes","sha256","git_blob_sha1"))
    return p,actual,rows
def read_archive(path,manifest,enclosed):
    wanted=manifest["members"];assert len(wanted)==manifest["files"]
    seen=set();rows=[];selected={};total=0
    with lzma.open(path,"rb") as f:
        with tarfile.open(fileobj=f,mode="r|") as t:
            for member in t:
                name=safe(member.name)
                assert member.isfile() and not member.issym() and not member.islnk()
                assert name in wanted and name not in seen,("complete member set",name)
                expected=wanted[name]
                assert (member.size,member.mode)==(expected["bytes"],expected["mode"]),name
                h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(member.size).encode()+b"\0");n=0
                stream=t.extractfile(member);assert stream is not None
                keep=name in enclosed;pieces=[] if keep else None
                for b in iter(lambda:stream.read(1<<20),b""):
                    h.update(b);g.update(b);n+=len(b)
                    if keep:pieces.append(b)
                actual=dict(bytes=n,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest())
                assert all(actual[k]==expected[k] for k in actual),name
                if keep:
                    body=b"".join(pieces);assert body==enclosed[name],("entire enclosed original",name)
                    selected[name]=actual
                seen.add(name);total+=n;rows.append(dict(path=name,mode=member.mode,**actual))
    assert seen==set(wanted) and total==manifest["bytes"]
    return dict(files=len(seen),bytes=total,members=rows,complete_enclosed_results_equal=selected)
def main():
    started=time.monotonic()
    raw=(ROOT/"bundle.json").read_bytes();assert (len(raw),hashlib.sha256(raw).hexdigest())==BUNDLE
    bundle=parse(raw);inputs_before={}
    for row in bundle["sources"]+bundle["documents"]:
        path=safe(row["path"]);actual=identity(ROOT/path)
        assert all(actual[k]==row[k] for k in ("bytes","sha256","git_blob_sha1")),path
        inputs_before[path]=actual
    inputs_before["bundle.json"]=identity(ROOT/"bundle.json");inputs_before["check.py"]=identity(ROOT/"check.py")
    def doc(name):return parse((ROOT/"documents"/(name+".json")).read_bytes())
    master,cold,native,registration,initial=[doc(x) for x in ("master","cold-index","native-capsule","registration-review","initial-checkpoint")]
    assert master["fixed_main"]=="fa111912acc9165225b956e16284feefad056a53"
    assert master["old228_qualification_transferred"] is False and master["main2210_image16_qualification_transferred"] is False
    assert master["formal_source"] is None and master["formal_first_cold"] is None and master["formal_second_cold"] is None
    ast_files=[]
    for name,expected in master["files"].items():
        path=ROOT/"repository"/PACKAGE/name;raw=path.read_bytes();check(raw,expected)
        if name.endswith(".py"):
            ast.parse(raw,filename=name);ast_files.append(name)
    check((ROOT/"repository"/PACKAGE/"aggregate.hepta").read_bytes(),master["aggregate"])
    pieces=[];offset=0;api_parts=[]
    for i,expected in enumerate(master["complete_current_main_original_API"]["complete_parts"]):
        raw=(ROOT/"original-api"/("part-"+str(i)+".json")).read_bytes();carrier=check(raw,expected);part=parse(raw)
        body=part["text"].encode()
        assert part["index"]==i and part["offset_utf8"]==offset and expected["offset_utf8"]==offset
        assert part["part_bytes"]==expected["part_bytes"]==len(body)
        assert part["part_sha256"]==expected["part_sha256"]==hashlib.sha256(body).hexdigest()
        pieces.append(body);offset+=len(body);api_parts.append(dict(index=i,offset_utf8=part["offset_utf8"],carrier=carrier,payload=pin(body)))
    whole=b"".join(pieces);api_pin=check(whole,master["complete_current_main_original_API"]["whole"])
    parse(whole)
    assert master["complete_current_main_original_API"]["whole_blob_direct_readback"] is None
    assert len(master["complete_current_main_original_API"]["whole_direct_readback_original_SDKs"])==2
    output=ROOT/"registered-generated"
    argv=[sys.executable,"-I","-B","-S",str(ROOT/"repository"/PACKAGE/"compose-registered.py"),
          "--root",str(ROOT/"repository"),"--output",str(output)]
    process=subprocess.run(argv,capture_output=True,timeout=120)
    actual_generator=dict(argv=argv,returncode=process.returncode,stdout=process.stdout.decode(),stderr=process.stderr.decode())
    assert process.returncode==0,actual_generator
    outputs={}
    expected_outputs={"aggregate.hepta":ROOT/"repository"/PACKAGE/"aggregate.hepta",
        "whole-inverse.json":ROOT/"repository"/PACKAGE/"generated-v1/whole-inverse.json",
        "source-report.json":ROOT/"repository"/PACKAGE/"registered-source-v2/source-report.json"}
    for name,target in expected_outputs.items():
        generated=(output/name).read_bytes();assert generated==target.read_bytes(),("entire source generation",name)
        outputs[name]=pin(generated)
    assert process.stdout==(output/"source-report.json").read_bytes()
    generated_report=parse(process.stdout)
    assert generated_report["status"]=="PASS_COMPLETE_SOURCE_INVERSE_AND_FIXED_MAIN_REGISTRATION"
    assert generated_report["functions"]==2136 and generated_report["main"]==master["fixed_main"]
    cold_manifest=parse(cold["all186_manifest_text"]);cold_report=parse(cold["actual_report_text"])
    native_manifest=parse(native["actual_full_texts"]["native20-execution-v1/complete-manifest.json"])
    assert (cold_manifest["files"],cold_manifest["bytes"])==(186,66024194)
    assert (native_manifest["files"],native_manifest["bytes"])==(823,28030727)
    cold_path,cold_pin,cold_carriers=assemble("cold",cold["carrier_parts"],cold["archive"])
    native_path,native_pin,native_carriers=assemble("native",native["carrier_parts"],native["archive"])
    cold_expected={"own-cold-v1/report.json":cold["actual_report_text"].encode(),
                   "own-cold-v1/source-policy.json":cold["source_policy_text"].encode(),
                   "cold-process-v1/runner.json":cold["original_process_text"].encode()}
    cold_read=read_archive(cold_path,cold_manifest,cold_expected)
    native_expected={k:v.encode() for k,v in native["actual_full_texts"].items() if k in native_manifest["members"]}
    for path,row in native["native24"].items():
        raw=row["text"].encode();check(raw,row);native_expected["execution-source/"+path]=raw
        if path.endswith(".py"):ast.parse(raw,filename="native24/"+path)
    assert all(path in native_manifest["members"] for path in native_expected)
    native_read=read_archive(native_path,native_manifest,native_expected)
    assert len(cold_read["complete_enclosed_results_equal"])==3
    rows=native["derivation"]["native_changes"];source_inverses={}
    assert set(rows)=={"native/adleaf_core.py","native/qualify.py","run-native-supervised.py","source-manifest.json"}
    for path,row in rows.items():
        assert row["after"]["text"]==native["native24"][path]["text"]
        if row["edits"] is not None:source_inverses[path]=derivation(row)
    manifest_change=rows["source-manifest.json"]
    old_manifest=parse(manifest_change["before"]["text"]);new_manifest=parse(manifest_change["after"]["text"])
    assert old_manifest["schema"]=="heptatorch.saved-adleaf228.native-sources.v3"
    assert new_manifest["schema"]=="heptatorch.saved-adleaf60001.native-sources.v1"
    old_files={};new_files={}
    for path,row in native["native24"].items():
        if path=="source-manifest.json":continue
        new_files[path]=pin(row["text"].encode())
        original=rows[path]["before"]["text"] if path in rows else row["text"]
        old_files[path]=pin(original.encode())
    assert old_manifest["files"]==old_files and new_manifest["files"]==new_files
    assert len(old_files)==len(new_files)==23 and len(native["derivation"]["unchanged_native20"])==20
    assert set(native["derivation"]["unchanged_native20"])==set(native["native24"])-set(rows)
    pure_inverse=derivation(native["derivation"]["pure_change"])
    assert native["pure3"]["replay.py"]["text"]==native["derivation"]["pure_change"]["after"]["text"]
    for path,row in native["pure3"].items():
        check(row["text"].encode(),row)
        if path.endswith(".py"):ast.parse(row["text"],filename="pure3/"+path)
    report=parse(native["actual_full_texts"]["native20-execution-v1/native/report.json"])
    preflight=parse(native["actual_full_texts"]["native20-execution-v1/native/preflight.json"])
    pure=parse(native["actual_full_texts"]["pure20-result-v1/report.json"])
    assert report["status"]=="PASS_NATIVE_ADLEAF_OWNER_ONLY" and report["errors"]==[]
    assert report["complete_plan_run"] and report["completed_cases"]==report["original_plan_cases"]==20
    assert report["build"]==preflight["build"] and report["build"]["historical_cold_report"]==cold_report
    binding=cold_report["full_native_binding"]["all123_artifacts"];artifacts=report["build"]["artifacts"]
    assert len(binding["artifacts"])==123 and len(artifacts)==125
    for name,expected in binding["artifacts"].items():
        assert artifacts[name]["bytes"]==expected["bytes"] and artifacts[name]["sha256"]==expected["sha256"],name
    assert (artifacts["heptatorch"]["bytes"],artifacts["heptatorch"]["sha256"],artifacts["heptatorch"]["mode"])==(8232960,ELF,0o500)
    assert cold_report["status"]=="PASS_OWN2136_LOCAL_COLD_ONLY" and cold_report["objects"]==39 and cold_report["tool_processes"]==40 and cold_report["artifacts"]==123
    assert cold["original_SDK"]["final"]["exit_code"]==0
    assert native["original_execution_SDKs"]["native_read1_sdk"]["exit_code"]==0
    assert native["original_execution_SDKs"]["pure_final_sdk"]["exit_code"]==0
    assert pure["status"]=="PASS_FULL_NATIVE_RECORD_REPLAY_ONLY" and pure["source_sha256"]==SOURCE and pure["elf_sha256"]==ELF
    expected_counts=dict(cases=20,frames=1320,owners=4220,controls=620,snapshots=2670,snapshot_fields=45390,
        alias_relations=5165,decoded_owner_bytes=426404640,readonly_bytes=41941440,rollback_bytes=433394880,unique_owner_objects=630)
    assert pure["counts"]==expected_counts
    for name in ("frames","owners","controls","snapshots","snapshot_fields","alias_relations","readonly_bytes","rollback_bytes"):
        assert report[name]==expected_counts[name]
    assert master["formal_same_run_native"] is None and master["formal_same_run_official_reference"] is None
    assert native["official20_executed"] is False
    for path,expected in inputs_before.items():assert identity(ROOT/path)==expected,("complete original input changed",path)
    assert identity(cold_path)==cold_pin and identity(native_path)==native_pin
    out=dict(schema="heptatorch.saved-adleaf60001.root-source-archive-binding.v611",
        status="PASS_REGISTERED_SOURCE_REGENERATION_AND_COMPLETE_ORIGINAL_COLD_NATIVE_PURE_BINDING",
        original_master=pin((ROOT/"documents/master.json").read_bytes()),fixed_main=master["fixed_main"],
        source_files=29,source_ast_files=ast_files,actual_registered_generator=actual_generator,full_generated_outputs=outputs,
        original_API_complete_reassembly=api_pin,original_API_parts=api_parts,original_API_direct_readback_failures_preserved=2,
        archives=dict(cold=dict(pin=cold_pin,carriers=cold_carriers,**cold_read),native=dict(pin=native_pin,carriers=native_carriers,**native_read)),
        complete_source_inverses=source_inverses,complete_source_manifest_old_and_new_pin_maps_equal=True,
        pure_complete_inverse=pure_inverse,unchanged_native_source_bodies=20,all123_cold_native_artifact_bindings=True,
        complete_native_before_after_build_report_equal=True,original_counts=expected_counts,
        actual_original_elf=dict(bytes=8232960,sha256=ELF),source=dict(bytes=6749142,sha256=SOURCE),
        complete_inputs_before_after=inputs_before,
        root_cold_executed=False,root_native_executed=False,root_Torch_executed=False,root_product_semantic_replay_executed=False,
        original_228_qualification_transferred=False,main_image16_qualification_transferred=False,
        formal_future_qualification=False,latest_main_merge_qualified=False,original_physical_inode_recreated=False,
        elapsed_seconds=time.monotonic()-started)
    body=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode()
    with (ROOT/"report.json").open("xb") as f:f.write(body)
    print(json.dumps(dict(status=out["status"],source_files=29,
        archive_files=cold_read["files"]+native_read["files"],archive_bytes=cold_read["bytes"]+native_read["bytes"],
        functions=2136,cold_artifacts_bound=123,cases=20,frames=1320,owners=4220,report=pin(body),
        root_native_executed=False,root_Torch_executed=False,elapsed_seconds=out["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()
