#!/usr/bin/env python3
"""Restore all frozen capacity originals and independently check complete public byte streams."""
from pathlib import Path
import argparse,base64,hashlib,io,json,lzma,os,stat,struct,sys,tarfile
MANIFEST={"bytes":5102,"sha256":"fe507f0b76dab2831c4ef36cf35e7429b0f344f7f38b89dcbddb8b3b25ed0560"}
INDEX={"bytes":934621,"sha256":"6ff7fec2e5fb4f5663ae0b43e68c8ee99a305813e9b4f08fcab13daa6233a2c8"}
REPLAY={"bytes":772663,"sha256":"d11be0aefd90a9536b4ef3bed08d869a3d0ed5f5cd0cf78e47a535b4f41b9194"}
COLD={"bytes":203101,"sha256":"923a8da4b1f9c9b425bb3baa7839ce71ce536840c115342676be8e7790406f66"}
BASELINES={"bytes":33923,"sha256":"c2d58357e6d2c21ac19b5ff57eda2dd6294d3a26b44d74a5508649629cd00e25"}
PREFIX="/tmp/HeptaTorch-capacity-refinement3838-public-replay-H-v1/"
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def js(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(value,message):
 if not value:raise ValueError(message)
def frames(raw,magic):
 result=[];offset=0
 while offset<len(raw):
  need(offset+16<=len(raw)and raw[offset:offset+8]==magic,"complete fixed frame header")
  length=int.from_bytes(raw[offset+8:offset+16],"little");need(length<=1048576 and offset+16+length<=len(raw),"complete bounded frame")
  result.append(raw[offset:offset+16+length]);offset+=16+length
 need(offset==len(raw),"complete stream");return result
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked reader")
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp")or event.startswith("os.exec"):raise RuntimeError("pure archive reader cannot execute a producer")
 sys.addaudithook(audit)
 ap=argparse.ArgumentParser();ap.add_argument("--input",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
 def current(path,expected=None):
  p=Path(path);s=p.lstat();need(p.resolve(strict=True)==p.absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular independent physical file")
  b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns),"stable complete file")
  if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"whole input pin")
  return b
 manifest_raw=current(a.input/"archive-manifest.json",MANIFEST);manifest=json.loads(manifest_raw);need(manifest["index"]==INDEX and len(manifest["parts"])==20,"complete archive manifest")
 archive=bytearray()
 for n,row in enumerate(manifest["parts"]):
  need(row["path"]=="archive-part-%04d.b64"%n,"contiguous exact parts")
  encoded=current(a.input/row["path"],row["encoded"]);need(encoded.endswith(b"\n")and b"\n"not in encoded[:-1],"canonical encoded part")
  raw=base64.b64decode(encoded[:-1],validate=True);need(pin(raw)==row["raw"],"whole decoded part");archive.extend(raw)
 need(pin(archive)==manifest["archive"],"complete compressed archive")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);expanded=decoder.decompress(archive);need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64,"one complete CRC64 XZ stream")
 contents={};embedded=None
 with tarfile.open(fileobj=io.BytesIO(expanded),mode="r:")as tar:
  for member in tar:
   need(member.isfile()and member.mode==0o644 and member.uid==member.gid==0 and member.mtime==0,"exact regular tar entry")
   raw=tar.extractfile(member).read();need(len(raw)==member.size,"whole member")
   if member.name=="archive-index.json":need(embedded is None,"unique complete index");embedded=raw
   else:
    need(member.name.startswith("content/")and len(member.name)==72,"exact content member")
    sha=member.name[8:];need(hashlib.sha256(raw).hexdigest()==sha and sha not in contents,"unique whole content");contents[sha]=raw
 need(embedded is not None and pin(embedded)==INDEX and current(a.input/"archive-index.json",INDEX)==embedded,"both complete original index copies")
 index=json.loads(embedded);need(index["file_count"]==len(index["files"])==1742 and index["total_original_bytes"]==375626273,"entire original population")
 need(set(contents)==set(index["contents"])and len(contents)==index["unique_content_count"]==913,"entire content population")
 need(all(pin(contents[sha])==row for sha,row in index["contents"].items()),"whole content index")
 by_path={};logical=set()
 for row in index["files"]:
  old=row["original_path"];relative=Path(row["record_path"]);need(not relative.is_absolute()and".."not in relative.parts and str(relative)not in logical and old not in by_path,"unique safe original mapping")
  need(row["content"]=="content/"+row["sha256"]and pin(contents[row["sha256"]])=={k:row[k]for k in("bytes","sha256")},"each original byte identity")
  physical=row["physical_identity"];need(len(physical)==7 and physical[2]==row["bytes"]and physical[3]==row["mode"]and physical[4]==1,"original identity ordering and single link")
  dest=a.output/"originals"/relative;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb")as f:f.write(contents[row["sha256"]])
  dest.chmod(row["mode"]);need(current(dest,row)==contents[row["sha256"]]and stat.S_IMODE(dest.stat().st_mode)==row["mode"],"entire restored bytes and modes")
  by_path[old]=(row,dest);logical.add(str(relative))
 def original(path,expected=None):
  need(str(path)in by_path,"complete original path retained");row,dest=by_path[str(path)];raw=current(dest,row)
  if expected is not None:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"exact original report child")
  return raw
 replay=json.loads(original(PREFIX+"actual/replay/report.json",REPLAY))
 need(replay["status"]=="PASS_EXACT_COMPLETE_PUBLIC_RAW_REPLAY"and replay["sessions"]==112 and replay["frames"]==3539 and replay["difference_count"]==0 and replay["differences"]==[],"complete actual replay result")
 baseline_paths=[p for p,row in replay["inputs"].items()if Path(p).name=="baselines.json"and{k:row[k]for k in("bytes","sha256")}==BASELINES];need(len(baseline_paths)==1,"unique fully bound original case index")
 baseline=json.loads(original(baseline_paths[0],BASELINES));standards={x["name"]:x for x in baseline["standard_library_cases"]}
 cold=json.loads(original(str(Path(baseline["candidate"]["root"])/"report.json"),COLD))
 need(cold["status"]=="PASS_UNCHANGED_BODY_PAIRED_NATIVE_AND_ACTUAL_RELOCATION_CAPACITY"and cold["units"]==31 and cold["products_count"]==66 and cold["compiler_linker_processes"]==64 and cold["actual_external_relocations"]==30805,"complete source and native capacity result")
 need(cold["native"]==replay["candidate_native"]and replay["baseline_native"]==baseline["baseline_native"],"both exact native images")
 for report in(cold,replay):
  for path,wanted in report["inputs"].items():
   row,dest=by_path[path];need(all(row[k]==wanted[k]for k in("bytes","sha256","mode","physical_identity")),"complete historical physical ledger retained");original(path,wanted)
 total=0;groups={};known=[]
 for row in replay["cases"]:
  name=row["case"];new=PREFIX+"actual/replay/cases/"+name
  if row["group"]=="ad84":
   n=int(name.removeprefix("ad84--case-"));old=str(Path(baseline["original_ad84"]["root"])/"native"/("case-%03d"%n))
   events=json.loads(original(old+"/frames.json"));base_result=json.loads(original(old+"/result.json"));need(base_result["status"]==row["baseline_status"],"original case status retained")
   if row["baseline_status"]=="NATIVE_PUBLIC_REFUSAL":known.append(n)
  else:
   planned=standards[name];need(planned["group"]==row["group"],"exact standard case group");old=planned["directory"];events=[json.loads(x)for x in original(old+"/frames.jsonl").splitlines()]
  req=original(new+"/requests.frames.bin",row["requests"]);resp=original(new+"/responses.frames.bin",row["responses"])
  need(req==original(old+"/requests.frames.bin")and resp==original(old+"/responses.frames.bin"),"every whole old and new stream equal")
  requests=frames(req,b"HTOWNR01");responses=frames(resp,b"HTOWNS01");need(len(requests)==len(responses)==len(events)==row["frames"]==len(row["statuses"]),"whole frame population")
  for n,(rq,rp,event)in enumerate(zip(requests,responses,events)):
   need(event["frame"]==n+1 and event["request"]==pin(rq)and event["response"]==pin(rp),"each complete original frame pin")
   need(len(rp)>=48 and rp[16:24]==b"HTORSP03"and int.from_bytes(rp[24:32],"little")==3 and int.from_bytes(rp[40:48],"little")==row["statuses"][n],"each actual response status")
  transport=json.loads(original(new+"/transport.json",row["transport"]))
  need(transport["binary_before"]==transport["binary_after"]==cold["native"]and transport["pid"]==row["pid"]and transport["exit_code"]==row["exit_code"]==0,"each complete native exit")
  need(transport["clean_eof"]and transport["process_stopped"]and not transport["cleanup_errors"]and transport["error"]is None and transport["automatic_request_retry"]is False,"all complete transport gates")
  need(transport["attempted_frames"]==transport["completed_frames"]==row["frames"]and original(new+"/stderr.bin")==original(new+"/stdout-after-responses.bin")==b"","all frames and dual terminal streams")
  total+=row["frames"];groups[row["group"]]=groups.get(row["group"],0)+row["frames"]
 need(total==3539 and groups=={"session49":49,"tensor358":358,"ad84":3132}and known==[72,73,74,75,76,77],"exact entire suite census and preserved failures")
 (a.output/"archive-index.json").write_bytes(embedded)
 result={"schema":"heptatorch.capacity3838.independent-full-archive-and-frame-readback.v1","status":"PASS_COMPLETE_1742_ORIGINALS_AND_3539_EXACT_FRAMES","originals":1742,"original_bytes":375626273,"unique_contents":913,"complete_inputs_joined":len(replay["inputs"]),"groups":groups,"frames":total,"sessions":len(replay["cases"]),"differences":0,"historical_AD84_refusals_preserved":known,"archive":manifest["archive"],"index":INDEX,"full_replay":REPLAY,"full_cold":COLD,"every_original_mode_restored":True,"historical_physical_identities_preserved_but_not_transferred":True,"native_executed":False,"Torch_executed":False,"original35_qualification_granted":False}
 (a.output/"report.json").write_bytes(js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
