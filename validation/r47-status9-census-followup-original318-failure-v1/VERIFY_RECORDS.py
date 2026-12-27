#!/usr/bin/env python3
"""Verify immutable failed-execution records. This program never executes native code."""
import argparse,base64,hashlib,json,lzma,pathlib,struct,sys,types,zlib
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(x,m):
 if not x:raise ValueError(m)
def verify(root,host_inputs=False):
 root=pathlib.Path(root);lock=json.loads((root/"LOCK.json").read_bytes())
 mb=(root/"MANIFEST.json").read_bytes();need(pin(mb)==lock["manifest"],"manifest identity")
 need(pin(pathlib.Path(__file__).read_bytes())==lock["verifier"],"verifier identity")
 m=json.loads(mb)
 def local(q):
  p=pathlib.PurePosixPath(q["path"]);need(not p.is_absolute()and ".."not in p.parts,"relative package path")
  b=(root/str(p)).read_bytes();need(pin(b)=={k:q[k]for k in("bytes","sha256")},"package member "+str(p));return b
 encoded=b"".join(local(x)for x in m["archive"]["parts"])
 need(pin(encoded)==m["archive"]["encoded"],"complete transport")
 compressed=base64.b64decode(encoded,validate=True)
 need(pin(compressed)==m["archive"]["compressed"],"compressed identity")
 dec=zlib.decompressobj();raw=dec.decompress(compressed)+dec.flush()
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"single complete zlib stream")
 need(pin(raw)==m["archive"]["decoded"],"decoded archive")
 archive=json.loads(raw);index=json.loads(local(m["index"]))
 need(archive["schema"]=="r47.status9.failed318.content-addressed-originals.v1","archive schema")
 objects={k:base64.b64decode(v,validate=True)for k,v in archive["objects"].items()}
 need(set(objects)=={v["sha256"]for v in index["files"].values()},"no omitted or extra content")
 for h,b in objects.items():need(hashlib.sha256(b).hexdigest()==h,"content identity")
 for p,q in index["files"].items():need(pin(objects[q["sha256"]])==q,"complete original "+p)
 if host_inputs:
  for p,q in index["files"].items():need(pin(pathlib.Path(p).read_bytes())==q,"unchanged host original "+p)
 def read(q):
  p=q["path"];want={k:q[k]for k in("bytes","sha256")}
  if p in index["files"]:
   need(index["files"][p]==want,"mapped original identity");return objects[want["sha256"]]
  need(host_inputs,"external original requires --host-inputs: "+p)
  b=pathlib.Path(p).read_bytes();need(pin(b)==want,"external original identity");return b
 def js(q):return json.loads(read(q))
 ref=js(index["reference_projection"])
 need(ref["reference"]=={"path":"/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/reference-v1/OBSERVATIONS.json","bytes":93185648,"sha256":"368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f"},"frozen reference identity")
 need([x["case_id"]for x in ref["selected"]]==[396,397,398,399],"exact four recorded reference observations")
 if host_inputs:
  allref=js(ref["reference"]);selected=[x for x in allref if x["case_id"]in(396,397,398,399)]
  need(selected==ref["selected"],"exact whole reference projection")
 roles={};opresults={};wire_totals={};owner_count=owner_bytes=0
 for role,info in index["roles"].items():
  r=js(info["report"]);a=r["artifacts"]
  need(r["native"]==index["native"]and r["source_index"]==index["source_index"],"one actual endpoint")
  need(r["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION"and r["failure"]["type"]=="NativeError","preserved execution failure")
  need(r["counts"]=={"cases":318,"errors":0,"fields":12,"matched":3,"mismatched":1,"observed":4,"values":4},"actual incomplete counts")
  need(len(a)==103 and set(a)==set(info["native_artifact_names"]),"all original artifacts")
  for q in a.values():read(q)
  need(len(r["actual_children"])==1 and len(r["batches"])==1 and r["batches"][0]["status"]=="RUNNING","incomplete batch and absent replay retained")
  obs=js(r["observations"]);dif=js(r["differences"]);ev=js(r["evidence"]);cp=js(r["autograd_owner_checkpoints"])
  need([x["case_id"]for x in obs]==[396,397,398,399]and[x["case_id"]for x in ev]==[396,397,398,399],"completed cases")
  custody=js(a["ORIGINAL_FUNCTION_CUSTODY.json"]);g={};exec(compile(custody["whole_original_diff"],"<original pure comparer>","exec"),g)
  fresh=[]
  for want,got in zip(ref["selected"],obs):
   ds=g["diff"](want,got)
   if ds:fresh.append({"case":dif[0]["case"],"fields":ds,"expected":want,"actual":got})
  need(fresh==dif and len(dif)==1 and dif[0]["case"]["id"]==397 and len(dif[0]["fields"])==12,"original strict complete field differences")
  need(cp[-1]["case_id"]==400 and cp[-1]["label"]=="backward-2-after","actual failure context")
  rows=[json.loads(x)for x in read(a["batches/0000/native/frames.jsonl"]).splitlines()]
  need([x["frame"]for x in rows]==list(range(1,len(rows)+1)),"complete ordered frame index")
  expected_frames=5265 if role=="canonical"else 7830
  need(len(rows)==expected_frames and rows[-1]["status"]==9,"actual complete frame count and failure")
  lasts={}
  for direction,magic in(("request",b"HTOWNR01"),("response",b"HTOWNS01")):
   stream=read(a["batches/0000/native/"+direction+"s.frames.bin"]);at=0
   for row in rows:
    need(at+16<=len(stream),"frame header");mg,n=struct.unpack_from("<8sQ",stream,at)
    need(mg==magic and at+16+n<=len(stream),"complete frame envelope")
    whole=stream[at:at+16+n];need(pin(whole)==row[direction],"every full frame hash")
    lasts[direction]=whole;at+=len(whole)
   need(at==len(stream),"no extra wire bytes")
  request_words=struct.unpack("<12Q",lasts["request"][16:])
  need(request_words[4:6]==(41,21491613699),"actual failed release handle")
  need(pin(lasts["request"])=={"bytes":112,"sha256":"b434afeae04d6547d2aaf36ebfcb8a0049d88403c810a7e74efcdaad2d48e053"},"exact final request")
  need(pin(lasts["response"])=={"bytes":48,"sha256":"0f2e6e04d5e08316f6bd9b10b23c98c014edfff939a4771316f54387302030c2"},"exact final response")
  role_owners=role_decoded=0
  for name,q in a.items():
   if name.endswith(".owner.xz"):
    x=read(q);de=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);body=de.decompress(x)
    need(de.eof and not de.unused_data,"complete single Owner XZ")
    need(hashlib.sha256(body).hexdigest()==pathlib.PurePosixPath(name).name[:-9],"complete decoded Owner identity")
    role_owners+=1;role_decoded+=len(body)
   if "/census-"in name:
    census=js(q);need(set(census["all_eight_live_tables"])==set(map(str,range(1,9))),"all eight original tables")
    need([len(census["all_eight_live_tables"][str(i)])for i in range(1,9)]==census["live_counts"],"all live table counts")
    need(all(len(v)==84 for v in census["all_live_descriptors84"].values()),"complete 84-word descriptors")
  owner_count+=role_owners;owner_bytes+=role_decoded;wire_totals[role]=len(rows)
  files=info["operator_files"];need(len(files)==17,"all original operator files")
  for q in files.values():read(q)
  allfiles=js(files["ALL_ARTIFACTS.json"])["files"]
  need(set(allfiles)==set(files)-{"ALL_ARTIFACTS.json","HANDOFF.json"},"original operator index closure")
  need(all(allfiles[k]==files[k]for k in allfiles),"original operator member pins")
  R=js(files["RECEIPT.json"]);Q=js(files["REQUEST.json"]);O=js(files["OBSERVED_CGROUP.json"]);plan=js(files["INPUT_PLAN.json"])
  need(R["exit_code"]==1 and R["error"]is None and R["cleanup"]==[]and not R["supervisor_timeout"]and R["output_complete"],"actual failure preserved, no timeout")
  need(R["timeout_seconds"]==1200 and R["memory_max_bytes"]==4294967296 and O["memory_max"]=="4294967296"and O["runtime_max_seconds"]==1200,"original actual resources")
  need(R["command"]==Q["command"]==O["actual_command"]==plan["original_command"],"exact original command")
  need(R["stdin"]==files["stdin.bin"]and R["stdout"]==files["stdout.log"]and R["stderr"]==files["stderr.log"],"complete actual streams")
  need(read(files["stderr.log"])==b"","actual empty outer stderr")
  output=json.loads(read(files["stdout.log"]));need(output["report"]==info["report"]and output["counts"]==r["counts"],"actual producer result")
  expected=dict(task_kind="native318",timeout_seconds=1200,memory_max_bytes=4294967296,command=Q["command"],cwd=Q["cwd"],env=Q["env"],controller=Q["controller"],execution_mode=Q["execution_mode"],interpreter=Q["interpreter"],original_launch=Q["original_launch"],stdin=R["stdin"],exit_code=1,unit=R["unit"])
  if host_inputs:
   module=types.ModuleType("original_operator_records");exec(compile(read(plan["record_verifier"]),plan["record_verifier"]["path"],"exec"),module.__dict__)
   fact=module.verify(read,{"receipt":files["RECEIPT.json"],"observer":plan["observer"]},expected)
   need(fact==js(files["RECORD_VERIFICATION.json"]),"exact original operator predicate replay")
   opresults[role]=fact
  roles[role]={"counts":r["counts"],"failure_case_context":400,"failure_opcode":41,"failure_handle":"21491613699","native_artifacts":len(a),"complete_frames":len(rows),"owner_xz_files":role_owners,"decoded_owner_bytes":role_decoded,"recorded_outer_exit":1,"actual_elapsed_seconds":R["elapsed_seconds"],"new_native_pass":False}
 need(set(roles)=={"canonical","matching"},"both roles")
 return {"schema":"r47.status9.followup-complete-record-review.v1","status":"PASS_RECORD_VERIFICATION_ONLY","roles":roles,"original_files":len(index["files"]),"original_bytes":sum(q["bytes"]for q in index["files"].values()),"unique_contents":len(objects),"unique_bytes":sum(map(len,objects.values())),"owner_xz_files":owner_count,"decoded_owner_bytes":owner_bytes,"wire":wire_totals,"host_originals_rechecked":host_inputs,"original_operator_predicate_reexecuted":host_inputs,"operator_results":opresults,"native_executed":False,"new_native_qualification":None,"source_or_cold_qualification_inferred":False,"failed_native_status_preserved":True,"watched_upstream_payloads_archived":False}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=pathlib.Path,default=pathlib.Path(__file__).parent);p.add_argument("--host-inputs",action="store_true");a=p.parse_args()
 def deny(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record verifier cannot execute native or network")
 sys.addaudithook(deny)
 print(json.dumps(verify(a.root,a.host_inputs),sort_keys=True,indent=2))
if __name__=="__main__":main()
