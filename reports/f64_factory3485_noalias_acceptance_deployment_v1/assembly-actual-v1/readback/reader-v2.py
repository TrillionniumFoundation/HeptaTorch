#!/usr/bin/env python3
"""Read the complete actual 610b report against all four original fixed manifests."""
import argparse,hashlib,importlib.util,json,stat,zlib
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError("complete actual input-report readback: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--program",type=Path,required=True);p.add_argument("--report-gzip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 producer=a.program/"assemble.py";body=producer.read_bytes()
 need((len(body),sha(body))==(15921,"a1026b95fffb1830d9b1cf13ed56c6c0f4fe5ed86bd62970caa79949018a7c63"),"whole published assembly implementation")
 spec=importlib.util.spec_from_file_location("fixed_input_assembly_reader",producer);module=importlib.util.module_from_spec(spec)
 exec(compile(body,str(producer),"exec",dont_inherit=True,optimize=0),module.__dict__)
 f,data,physical_inputs=module.load_inputs();groups,merged,prior,overlap=module.inventory(f,data)
 packed=a.report_gzip.read_bytes();need((len(packed),sha(packed))==(511862,"7e3ab233f54409b45b6b72891f4680cb2e534bcdb68d766244754f21cabd62ec"),"entire original gzip")
 need(hashlib.sha1(b"blob "+str(len(packed)).encode()+b"\0"+packed).hexdigest()=="75170a8926d89fce276c27855fca031a7b9fa555","same entire Git blob")
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"full gzip CRC EOF")
 need((len(raw),sha(raw))==(3991427,"e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2"),"complete raw report")
 report=json.loads(raw)
 need(report["status"]=="PASS_COMPLETE_FIXED_INPUT_ASSEMBLY_ONLY"and report["complete_files"]==2907
  and report["complete_bytes"]==75748810 and report["materializer_source_files"]==496
  and report["materializer_tool_dependency_paths"]==486,"all complete original and current source populations")
 expected_root="/tmp/heptatorch-noalias-original35-integration-c10d-v1/repository"
 need(report["repository"]==expected_root and report["overlapping_origins"]==overlap,"actual independent output root and all11 equal overlaps")
 need(len(report["files"])==len(merged)and len({r["relative"]for r in report["files"]})==len(merged),"unique complete output files")
 outputs={r["relative"]:r for r in report["files"]};need(set(outputs)==set(merged),"entire exact output membership")
 entities=set()
 def physical(row):
  value=row["physical"]
  need(set(value)==set(module.FOUNDATION_FIELDS)if hasattr(module,"FOUNDATION_FIELDS")else
   set(value)=={"st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"},"complete physical fields")
  need(all(type(x)is int and 0<=x<1<<64 for x in value.values()),"original exact integer physical fields")
  need(stat.S_ISREG(value["st_mode"])and stat.S_IMODE(value["st_mode"])==row["mode"]
   and value["st_nlink"]==1 and value["st_size"]==row["bytes"]and value["st_ino"]>0,"ordinary original mode size and single-link entity")
  return value["st_dev"],value["st_ino"]
 for name,pin in merged.items():
  row=outputs[name];need(row["path"]==expected_root+"/"+name,"canonical actual output spelling")
  need(all(row[k]==pin[k]for k in("bytes","sha256","git_blob_sha1","mode","origins")),"complete declared original byte and mode identity")
  entity=physical(row);need(entity not in entities,"all2907 independent physical entities");entities.add(entity)
 need(report["complete_census"]==dict(files=len(merged),directories=len({p.as_posix()for name in merged for p in Path(name).parents if p!=Path(".")})),"complete output census")
 need(set(report["inputs"])==set(module.LOCKS),"all six complete immutable source inputs")
 for name,pin in module.LOCKS.items():
  row=report["inputs"][name];need((row["bytes"],row["sha256"])==pin,"entire original input identity")
  need(row["path"]=="/tmp/heptatorch-noalias-original35-integration-program-c10d-v1/"+name,"actual stage input spelling")
 observed={}
 for row in report["source_observations"]:
  role=row["role"];root=str(module.FOUNDATION if role=="foundation"else module.COMPONENTS)
  need(role in("foundation","components")and row["path"].startswith(root+"/"),"original source role")
  name=row["path"][len(root)+1:];pin=groups[role][name]
  need((role,name)not in observed and all(row[k]==pin[k]for k in("bytes","sha256","git_blob_sha1","mode")),"entire original source observation")
  need(physical(row)not in entities,"all output entities remain separate from all source inputs")
  if role=="foundation":need(row["physical"]==prior[name]["physical"],"all2130 original source physical identities unchanged")
  observed[role,name]=row
 need(set(observed)=={(role,name)for role in("foundation","components")for name in groups[role]},"all2339 original source postreads")
 for role in("foundation","components"):
  need(report["source_censuses"][role]==dict(files=len(groups[role]),directories=len({p.as_posix()for name in groups[role]for p in Path(name).parents if p!=Path(".")})),"complete original source census")
 processes=report["processes"];need(report["git_calls"]==len(processes)==26,"all26 actual subprocesses")
 for process in processes:
  need(process["exit_code"]==0 and process["timed_out"]is False and process["stdout_EOF"]is True
   and process["stderr_EOF"]is True,"all original complete child streams and normal results")
 for role,count in(("supplement",3),("materializer",8)):
  record=report["bounded_object_requests"][role]
  need(len(record["batches"])==count and record["max_objects"]==32 and record["max_bytes"]==8*(1<<20)
   and record["automatic_retries"]==0,"all original bounded object requests and budgets")
 need(all(report[k]is True for k in("all_complete_original_and_new_source_bytes_modes_git_physical_and_census_postreads",
  "git_local_index_exact","independent_files","original_populations_preserved")),"complete actual original postread assertions")
 need(all(report[k]is False for k in("compiler_executed","native_executed","Torch_executed","original33_executed","original35_executed",
  "F64_executed","original_reference_or_qualification_credited","git_remote_refs_written","credential_values_read_or_printed")),"exact input-only scope")
 need(a.report_gzip.read_bytes()==packed and producer.read_bytes()==body,"local complete archived sources unchanged")
 for name,content in data.items():need((a.program/name).read_bytes()==content,"all fixed original input bytes unchanged")
 result=dict(schema="heptatorch.noalias-acceptance.actual-assembly-report-independent-readback.v1",
  status="PASS_COMPLETE_ACTUAL_INPUT_REPORT_READBACK_ONLY",complete_files=2907,complete_bytes=75748810,
  independent_file_entities=2907,original_source_postreads=2339,original_foundation_physical_records_unchanged=2130,
  original_input_groups={role:len(rows)for role,rows in groups.items()},identical_overlaps=11,successful_Git_processes=26,
  complete_bounded_object_requests=11,original_report_bytes=len(raw),original_report_sha256=sha(raw),gzip_bytes=len(packed),gzip_sha256=sha(packed),
  full_gzip_CRC_EOF=True,exact_original_unsigned_integer_physical_records=True,all_file_bytes_SHA_Git_modes_match_fixed_inputs=True,
  remote_files_read_by_this_reader=False,scope="Complete archived actual report plus immutable published source inputs; actual remote file postreads were performed by610b",
  original33_executed=False,original35_executed=False,F64_executed=False,Torch_executed=False,native_executed=False)
 with a.output.open("x")as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
