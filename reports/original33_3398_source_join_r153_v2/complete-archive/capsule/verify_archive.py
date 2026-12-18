"""Verify the complete retained source33 archive and actual execution evidence."""
import argparse,base64,gzip,hashlib,json,tarfile
from pathlib import Path
def need(value,message):
 if not value:raise ValueError("complete source33 readback: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def file_pin(path):
 h=hashlib.sha256();size=0
 with path.open("rb") as source:
  while True:
   block=source.read(1048576)
   if not block:break
   h.update(block);size+=len(block)
 return dict(bytes=size,sha256=h.hexdigest())
def tool_json(result):
 need(result.get("isError") is not True,"successful complete tool result")
 return json.loads(result["content"][0]["text"])
def terminal(record,key,expected_job,expected_exit):
 state=tool_json(record["status"]);streams=tool_json(record["streams"]);launch=tool_json(record["launch"])
 need(state["job_id"]==streams["job_id"]==launch["job"]["id"]==expected_job,"same actual process")
 need(state["exit_code"]==expected_exit and state["state"]==("succeeded" if expected_exit==0 else "failed"),"actual completed exit")
 need(all(state[k] is True for k in ("output_complete","output_durable","terminal_publication_confirmed")),"complete durable terminal")
 need(all(state[k] is False for k in ("automatic_retry","cancelled","timed_out")),"no retry, cancellation or timeout")
 for name in ("stdout","stderr"):
  s=streams[name];raw=s["text"].encode()
  need(s["offset"]==0 and s["next_offset"]==s["size"]==len(raw) and s["eof"] is True and bytes.fromhex(s["bytes_hex"])==raw,"whole actual stream")
  need(state["log_synced"][name] is True and state["log_truncated"][name] is False and state["log_errors"][name] is None,"untruncated durable stream")
 need(streams["stderr"]["size"]==0,"actual stderr empty")
 return json.loads(streams["stdout"]["text"])
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--inputs",required=True,type=Path);ap.add_argument("--freeze-sha256",required=True);ap.add_argument("--output",required=True,type=Path);args=ap.parse_args()
 root=args.inputs.resolve();out=args.output.absolute()
 need(not out.exists(),"fresh independent readback directory")
 freeze_raw=(root/"input-freeze.json").read_bytes();need(pin(freeze_raw)["sha256"]==args.freeze_sha256,"complete frozen input index")
 freeze=json.loads(freeze_raw)
 need(freeze["schema"]=="heptatorch.original33-8773-archive-readback-inputs.r153.v2","exact input index")
 for name,expected in freeze["files"].items():
  relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts,"declared relative input")
  p=root/relative;need(p.resolve(strict=True)==p and not p.is_symlink() and p.is_file(),"regular frozen input")
  need(file_pin(p)==expected,"complete frozen input "+name)
 index_raw=(root/"archive-index.json").read_bytes()
 need(pin(index_raw)==dict(bytes=49721,sha256="9db85ea4216ba76afcd7a5f265a4d1857bf9cb8dc3c3dfc0a7f33de76fda2d04"),"entire actual H archive index")
 index=json.loads(index_raw);parts=index["transport"]["parts"]
 need(index["file_count"]==36 and len(index["files"])==36 and len(parts)==114,"entire declared population")
 out.mkdir(mode=0o700);archive=out/"complete-results.tar.gz";offset=0;used=set();groups=[]
 with archive.open("xb") as stream:
  for g in range(29):
   meta=json.loads((root/"archive-groups"/("group-%03d.json"%g)).read_bytes())
   expected=parts[g*4:g*4+4]
   need(meta["group"]==g and meta["source_offset"]==offset and len(meta["members"])==len(expected),"complete group order")
   record_names=meta.get("h_read_records",[meta.get("h_read_record")]);physical=[]
   for name in record_names:
    need(isinstance(name,str) and name not in used,"one complete physical read")
    used.add(name);record=tool_json(json.loads((root/name).read_bytes()))
    need(record["truncated"] is False and record["encoding"]=="utf-8","complete physical UTF8 read")
    physical.extend(record["files"])
   need(len(physical)==len(expected),"all group members")
   texts=[];decoded=[]
   for declared,member,actual in zip(expected,meta["members"],physical):
    need({k:member[k] for k in declared}==declared,"complete part metadata")
    raw=actual["text"].encode()
    need(actual["path"]=="/data/heptatorch-original35-8773-source33-r153-v2/complete-archive-v2/"+declared["path"],"exact physical part")
    need(actual["eof"] is True and actual["size"]==len(raw)==declared["base64"]["bytes"] and actual["sha256"]==declared["base64"]["sha256"] and pin(raw)==declared["base64"],"whole physical base64")
    need(actual["version"]==member["physical_version"],"bound physical version")
    value=base64.b64decode(raw,validate=True)
    need(pin(value)==declared["raw"] and base64.b64encode(value)==raw and declared["offset"]==offset,"whole canonical consecutive binary part")
    stream.write(value);offset+=len(value);texts.append(raw);decoded.append(value)
   text=b"".join(texts);data=b"".join(decoded)
   need(pin(text)==meta["base64"] and len(data)==meta["raw_bytes"],"complete Git transport body")
   git=hashlib.sha1(b"blob "+str(len(text)).encode()+b"\0"+text).hexdigest()
   need(git==meta["git_blob_sha"] and meta["whole_Git_POST_GET_equal"] is True,"exact published Git object identity")
   need((root/meta["path"]).read_bytes()==text,"complete frozen Git transport file")
   groups.append(dict(group=g,git_blob_sha=git,base64=pin(text),binary=pin(data)))
 need(offset==5127953 and file_pin(archive)==index["archive"],"complete recovered compressed archive")
 record_files={p.relative_to(root).as_posix() for p in (root/"archive-read-records").glob("*.json")}
 refused=sorted(record_files-used)
 need(len(refused)==3 and all(json.loads((root/n).read_bytes()).get("isError") is True for n in refused),"all original interface refusals retained")
 recovered={};raw_total=0
 with gzip.open(archive,"rb") as compressed:
  with tarfile.open(fileobj=compressed,mode="r|") as tar:
   for member in tar:
    name=member.name;relative=Path(name)
    need(name in index["files"] and name not in recovered and member.isfile() and not relative.is_absolute() and ".." not in relative.parts,"exact unique regular archived result")
    need(member.size==index["files"][name]["bytes"] and member.mode==0o644 and member.uid==member.gid==0 and member.mtime==0,"canonical archived result metadata")
    destination=out/"files"/relative;destination.parent.mkdir(parents=True,exist_ok=True)
    source=tar.extractfile(member);h=hashlib.sha256();size=0
    with destination.open("xb") as output:
     while True:
      block=source.read(1048576)
      if not block:break
      output.write(block);h.update(block);size+=len(block)
    actual=dict(bytes=size,sha256=h.hexdigest());need(actual==index["files"][name],"every complete original file "+name)
    recovered[name]=actual;raw_total+=size
  while compressed.read(1048576):pass
 need(recovered==index["files"] and raw_total==139062551,"complete archive population and bytes")
 execution=json.loads((out/"files/execution-report.json").read_bytes());original=json.loads((out/"files/source33/report.json").read_bytes())
 need(execution["stages"]==original["stages"] and execution["failures"]==original["failures"] and execution["actual_exit_code"]==1,"complete original outcomes preserved")
 need(len(original["stages"])==33 and sum(r["status"]=="PASS_SOURCE_ADMISSION_ONLY" for r in original["stages"])==31 and len(original["failures"])==2,"all33 actual31/2 outcomes")
 need(original["status"]=="FAIL_SOURCE_PREFLIGHT" and execution["status"]=="FAIL_COMPLETE_ACTUAL_SOURCE33","original failed qualification retained")
 need(len(original["inputs"])==1136,"all bound source inputs retained")
 bound=json.loads((out/"files/source33/all-bound-inputs-unchanged.json").read_bytes())
 need(bound==dict(all_inputs_unchanged=True,bound_input_count=1136) and execution["all188_overlay_inputs_unchanged"] is True,"all original inputs unchanged")
 need((original["original_group_count"],original["original_case_count"],original["mandatory_f64_cases"],original["mandatory_f64_sessions"])==(35,16365,1124,1175),"all original denominators")
 need(execution["universal_family_noninterference_proved"] is False and execution["native_executed"] is False and execution["Torch_executed"] is False and execution["original35_qualified"] is False and execution["default_promoted"] is False,"unqualified premises and source-only scope retained")
 source_summary=terminal(json.loads((root/"H-complete-terminal-readback.json").read_bytes()),"source","1a2897304c5-774e-585e",1)
 archive_summary=terminal(json.loads((root/"archive-complete-terminal.json").read_bytes()),"archive","1a28985b8ee-774e-5918",0)
 need(source_summary["failures"]==original["failures"] and source_summary["complete_original_report"]==recovered["source33/report.json"] and source_summary["original_stages"]==33,"source supervisor matches every original outcome")
 need(archive_summary["archive"]==index["archive"] and archive_summary["file_count"]==36 and archive_summary["raw_file_bytes"]==raw_total,"archive supervisor matches complete restored files")
 for name,expected in freeze["files"].items():need(file_pin(root/name)==expected,"all frozen inputs still unchanged")
 need((root/"input-freeze.json").read_bytes()==freeze_raw,"freeze index unchanged")
 report=dict(schema="heptatorch.original33-8773-independent-full-archive-readback.r153.v2",status="PASS_COMPLETE_ORIGINAL33_ARCHIVE_READBACK",freeze=pin(freeze_raw),archive=index["archive"],files=recovered,file_count=36,raw_file_bytes=raw_total,complete_H_parts=114,complete_Git_groups=groups,retained_interface_refusals=refused,original_source_exit_code=1,archive_process_exit_code=0,original_stages=33,source_admission_passes=31,source_failures=original["failures"],all1136_bound_inputs_unchanged=True,all188_overlay_inputs_unchanged=True,all_frozen_readback_inputs_unchanged=True,universal_family_noninterference_proved=False,original_proofs_reexecuted=False,native_executed=False,Torch_executed=False,original35_qualified=False,default_promoted=False)
 (out/"report.json").write_bytes(enc(report))
 print(json.dumps({k:report[k] for k in ("status","file_count","raw_file_bytes","archive","original_stages","source_admission_passes","source_failures")},sort_keys=True),flush=True)
if __name__=="__main__":main()
