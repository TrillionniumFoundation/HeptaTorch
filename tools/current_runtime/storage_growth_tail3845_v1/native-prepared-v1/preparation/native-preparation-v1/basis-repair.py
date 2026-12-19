#!/usr/bin/env python3
"""Repair the exact 3844 partition using whole-body refinement and the unchanged capacity DP."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,time
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=11467620,sha256="985e92519d736ec0b3519a9c7e3e26178583fbfafa6753c7f4b5594309c3378a")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 ap=argparse.ArgumentParser();ap.add_argument("--capacity-basis",type=Path,required=True);ap.add_argument("--original-partition",type=Path,required=True);ap.add_argument("--runtime",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();inputs={}
 def read(path):
  p=Path(path).absolute();s=p.lstat();assert p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
  raw=p.read_bytes();t=p.lstat();identity=lambda q:[q.st_dev,q.st_ino,q.st_size,stat.S_IMODE(q.st_mode),q.st_nlink,q.st_mtime_ns,q.st_ctime_ns]
  assert identity(s)==identity(t)and len(raw)==s.st_size
  row={**pin(raw),"mode":0o644,"physical_identity":identity(s)};key=str(p);assert key not in inputs or inputs[key]==row;inputs[key]=row;return raw
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 assert set(index["files"])=={"repair.py","refine_partition_v3.py","repack.py","original-repack-v1.py","repack-whole-inverse.json"}
 assert {p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(index["files"])|{"source-index.json"}
 source_bytes={name:read(HERE/name)for name in index["files"]}
 assert all(pin(source_bytes[name])==expected for name,expected in index["files"].items())
 assert pin(source_bytes["refine_partition_v3.py"])==dict(bytes=11339,sha256="b505de30d00bc9e7ff7df386a86fa1dd3c8aaaacf129e7101de4c905c1b2d009")
 inverse=json.loads(source_bytes["repack-whole-inverse.json"]);recovered=source_bytes["repack.py"]
 assert pin(recovered)==inverse["current"]and pin(source_bytes["original-repack-v1.py"])==inverse["original"]
 for edit in reversed(inverse["edits"]):
  before=edit["before"].encode();after=edit["after"].encode();assert recovered.count(after)==edit["occurrences"]==1;recovered=recovered.replace(after,before,1)
 assert recovered==source_bytes["original-repack-v1.py"]
 assert pin(read(a.runtime))==SOURCE
 builder=a.capacity_basis/"frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
 assert pin(read(builder))==dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71")
 assert pin(read(a.capacity_basis/"partition.py"))==dict(bytes=9154,sha256="a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563")
 original_raw=read(a.original_partition/"partition.json");original=json.loads(original_raw)
 assert original["partition_capacity"]["units"]==32 and original["partition_capacity"]["source"]==SOURCE
 refine=module(HERE/"refine_partition_v3.py","exact_refinement")
 repack=module(HERE/"repack.py","explicit_original_dp")
 stages=[(refine,["--builder",str(builder),"--input",str(a.original_partition),"--runtime",str(a.runtime),"--output",str(a.output/"refined32"),"--max-moves","512"]),
         (repack,["--basis",str(a.capacity_basis),"--input",str(a.output/"refined32"),"--output",str(a.output/"partition")])]
 original_argv=sys.argv
 try:
  for m,argv in stages:
   sys.argv=[m.__file__]+argv;m.main()
 finally:sys.argv=original_argv
 refined_raw=read(a.output/"refined32/report.json");final_raw=read(a.output/"partition/report.json")
 refined=json.loads(refined_raw);final=json.loads(final_raw)
 assert refined["whole_original_capacity_report_reproduced"]and refined["whole_original_unit_sources_reproduced"]
 assert refined["source"]==final["source"]==SOURCE and final["units"]==31 and final["functions"]==3640
 assert final["external_calls"]==30931 and final["external_calls"]<=32768
 assert final["additional_instruction_limit"]==7000 and final["all_current_aggregate_and_function_bytes_unchanged"]
 assert all(x["whole_original_unit_inverse"]for x in final["whole_input_unit_inverse"].values())
 manifest_raw=read(a.output/"partition/manifest.json");manifest=json.loads(manifest_raw)
 assert len(manifest["units"])==31 and pin(read(a.output/"partition/runtime.hepta"))==SOURCE
 for row in manifest["units"]:assert pin(read(a.output/"partition"/row["path"]))["sha256"]==row["sha256"]
 for path,row in list(inputs.items()):assert pin(read(path))=={k:row[k]for k in("bytes","sha256")}
 report=dict(schema="heptatorch.complete-whole-function-repair3844.v2",status="PASS_SOURCE_ONLY_31_UNITS_AND_ALL_ORIGINAL_SOURCE_GATES",source=SOURCE,functions=3640,original_units=32,units=31,external_calls=30931,global_patch_capacity=32768,headroom=1837,additional_instruction_limit=7000,original_source_limits=final["original_limits"],all_function_bytes_and_aggregate_unchanged=True,original32_failure_preserved=True,complete_original_partition_and_capacity_reproduced=True,whole_original_unit_inverse_two_stages=True,original_unmodified_topological_order_preserved=False,refined_topological_order_validated_by_original_algorithm=True,original_report=pin(original_raw),refinement_report=pin(refined_raw),repack_report=pin(final_raw),manifest=pin(manifest_raw),source_package_index=pin(index_raw),source_package_whole_inverse=True,inputs=inputs,elapsed=time.monotonic()-started,compiler_executed=False,linker_executed=False,native_executed=False,numerical_qualification_granted=False)
 (a.output/"report.json").write_bytes(js(report));print(json.dumps({k:report[k]for k in("status","units","external_calls","headroom","elapsed")},sort_keys=True),flush=True)
if __name__=="__main__":main()
