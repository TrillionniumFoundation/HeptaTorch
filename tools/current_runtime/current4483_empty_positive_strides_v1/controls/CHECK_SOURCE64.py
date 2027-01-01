#!/usr/bin/env python3
"""Whole original/candidate 64-unit source relation through the unmodified fixed builder."""
import ast,base64,copy,gzip,hashlib,importlib.util,json,re,resource,signal,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"actual-source64-v1"
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def checked(path,digest):
    b=path.read_bytes();need(hashlib.sha256(b).hexdigest()==digest,str(path));return b
def timeout(*_):raise TimeoutError("source checker 120s wall bound")
signal.signal(signal.SIGALRM,timeout);signal.alarm(120);resource.setrlimit(resource.RLIMIT_CPU,(90,90))
OUT.mkdir(mode=0o700);started=time.monotonic()
raw=checked(ROOT/"SOURCE_TRANSPORT.json","967d2c5b8e3c8e91e09ca82046dc7bdaaee2bf1403242efb428a8719d674c83f")
transport=json.loads(raw);need(len(transport["members"])==65,"all original units and manifest")
before=checked(ROOT/"te_empty_contiguous.before.hepta","9d831f485d1e552469c59e6d59880aeabd5d3ecee317297374bf0f7081cc4b3a")
after=checked(ROOT/"te_empty_contiguous.after.hepta","8a4b156422e2e04adeae15cf20bf212a7294cb326c7657dd80a98f60c7e7c372")
source_before=OUT/"before";source_after=OUT/"after";source_before.mkdir();source_after.mkdir()
originals={}
for row in transport["members"]:
    packed=base64.b64decode(row["deflate_base64"],validate=True)
    need(len(packed)==row["compressed_bytes"] and hashlib.sha256(packed).hexdigest()==row["compressed_sha256"],"original compressed member")
    d=zlib.decompressobj(-15);b=d.decompress(packed,row["bytes"]+1)+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail,"single complete deflate stream EOF")
    need(pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]) and zlib.crc32(b)&0xffffffff==int(row["crc32"],16),"complete member SHA/CRC")
    relative=row["name"].split("/source82/",1)[1]
    need(".." not in Path(relative).parts and not Path(relative).is_absolute(),"relative source path")
    for root in(source_before,source_after):
        p=root/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    originals[relative]=b
packed=checked(ROOT/"runtime.deflate","e4c5ca7a74f857dac71377a53f01ce522f38ac1dfc19b971a3ea164808ae8783")
d=zlib.decompressobj(-15);runtime=d.decompress(packed,15674965)+d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(runtime)==dict(bytes=15674964,sha256="917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"),"whole runtime source")
manifest_rel="tools/current_runtime/source/manifest.json";manifest=json.loads(originals[manifest_rel])
need(manifest["runtime"]["sha256"]==pin(runtime)["sha256"] and len(manifest["units"])==64,"original manifest")
runtime_rel=manifest["runtime"]["path"]
for root in(source_before,source_after):
    p=root/runtime_rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(runtime)
originals[runtime_rel]=runtime
builder=checked(ROOT/"ORIGINAL_BUILDER.py","e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")
ast.parse(builder);sp=importlib.util.spec_from_file_location("unchanged_builder",ROOT/"ORIGINAL_BUILDER.py")
B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
expected_limits={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
need(B.LIMITS==expected_limits,"all fourteen original limits")
def binder(path,expected=None):
    raw=B.read_file(path,expected);return raw
old_runtime,old_units,old_summary=B.check_sources(manifest,source_before,binder)
unit_name="alpha_f64_partition_r39_v1"
unit_entry=next(x for x in manifest["units"] if x["name"]==unit_name)
unit_rel=unit_entry["path"];unit=originals[unit_rel]
need(runtime.count(before)==1 and unit.count(before)==1,"one target in runtime and physical source")
candidate_runtime=runtime.replace(before,after);candidate_unit=unit.replace(before,after)
need(candidate_runtime.replace(after,before)==runtime and candidate_unit.replace(after,before)==unit,"two whole-file inverse relations")
(source_after/runtime_rel).write_bytes(candidate_runtime);(source_after/unit_rel).write_bytes(candidate_unit)
new_manifest=copy.deepcopy(manifest)
new_manifest["name"]=manifest["name"]+"__empty_positive_strides_v1"
new_manifest["runtime"]["sha256"]=pin(candidate_runtime)["sha256"]
next(x for x in new_manifest["units"] if x["name"]==unit_name)["sha256"]=pin(candidate_unit)["sha256"]
need(not any("expected_object_sha256" in x for x in new_manifest["units"]),"no historical object qualification inherited")
need("expected_native_sha256" not in new_manifest,"no historical image qualification inherited")
(source_after/manifest_rel).write_bytes(enc(new_manifest))
new_runtime,new_units,new_summary=B.check_sources(new_manifest,source_after,binder)
need(old_summary["functions"]==new_summary["functions"]==4483,"whole function population")
for key in("functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"):
    need(old_summary[key]==new_summary[key],"whole unchanged "+key)
file_rows=[]
for (old_entry,old_raw,old_parsed),(new_entry,new_raw,new_parsed) in zip(old_units,new_units):
    need(old_entry["name"]==new_entry["name"],"ordered unit identity")
    for key in("imports","signatures","exports","calls","functions","blocks","instructions"):
        need(old_parsed[key]==new_parsed[key],"ABI/count/call equality "+old_entry["name"]+" "+key)
    changes=[n for n in old_parsed["definitions"] if old_parsed["definitions"][n]!=new_parsed["definitions"][n]]
    need(changes==(["te_empty_contiguous"] if old_entry["name"]==unit_name else []),"complete body partition relation")
    file_rows.append({"name":old_entry["name"],"before":pin(old_raw),"after":pin(new_raw),"changed_functions":changes,
       "definitions":old_parsed["functions"],"signatures":len(old_parsed["signatures"]),
       "imports":len(old_parsed["imports"]),"blocks":old_parsed["blocks"],"instructions":old_parsed["instructions"]})
# Full CFG caller census; every introduced admission remains behind existing complete validators.
defs=B.parse_source(runtime)["definitions"]
callers=sorted(n for n,b in defs.items() if b'"function":"te_contiguous"' in b)
need(callers==sorted(["tb221_contiguous","te220_empty_admit","tosgd_momentum_valid","typedviewinline2776_previous_bound_gradient","typedviewinline2776_bound_gradient"]),"entire direct caller census")
safety_names=callers+["te_contiguous","rankn_geometry_count","u1555_rankn_geometry_count","u1542_rankn_adview_geometry_valid","tb220_grad_layout","tosgd_momentum_layout"]
safety={}
for name in safety_names:
    body=defs[name];p=OUT/"caller-source"/(name+".hepta");p.parent.mkdir(exist_ok=True);p.write_bytes(body);safety[name]=pin(body)
report={"schema":"current4483.empty-positive-strides.full-source64.v1","status":"PASS_ORIGINAL_BUILDER_WHOLE_64_SOURCE",
 "before":old_summary,"after":new_summary,"limits":B.LIMITS,"units":file_rows,"caller_sources":safety,
 "whole_runtime_before":pin(runtime),"whole_runtime_after":pin(candidate_runtime),
 "whole_runtime_inverse":True,"whole_unit_inverse":True,"unchanged_complete_functions":4482,
 "unchanged_physical_units":63,"source_files_rechecked":len(originals),"native_compiler_or_linker_executed":False,
 "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"full_pytorch_rewrite_complete":False,
 "native_entry":{"builder_sha256":pin(builder)["sha256"],"manifest":str(source_after/manifest_rel),
  "source_root":str(source_after),"required_original_compiler_sha256":B.COMPILER,"required_original_linker_sha256":B.LINKER,
  "arguments":["--manifest",str(source_after/manifest_rel),"--source-root",str(source_after),"--compiler","FIXED_ORIGINAL_COMPILER","--linker","FIXED_ORIGINAL_LINKER","--output","FRESH_OUTPUT"],
  "instruction":"Full unchanged 64-object builder entry; all original image and stack checks required. No native qualification from this Mac source check."},
 "elapsed_seconds":time.monotonic()-started}
for relative,body in originals.items():need((source_before/relative).read_bytes()==body,"whole source reread "+relative)
(OUT/"REPORT.json").write_bytes(enc(report));signal.alarm(0)
print(json.dumps({"status":report["status"],"report":str(OUT/"REPORT.json"),"pin":pin(enc(report)),"elapsed":report["elapsed_seconds"]}),flush=True)
