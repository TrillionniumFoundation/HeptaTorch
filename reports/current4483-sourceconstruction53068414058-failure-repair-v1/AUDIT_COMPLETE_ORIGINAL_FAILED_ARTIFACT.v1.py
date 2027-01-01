#!/usr/bin/env python3
import base64,binascii,hashlib,json,os,stat,struct,time,zipfile,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-construction53068414058-audit-v1")
ZIP=ROOT/"original.zip"
EXPECTED={"bytes":4490299,"sha256":"d63fd626d422f06bf97c0f7ece443246f01b6dfa3e83f1d3d2eee125c787ab2d"}
RUN="53068414058"; HEAD="aad7c71daf5d46908a67d48df7bf8be91ed8ac02"
UNIT="heptatorch-current4483-semantic-owner-source-"+RUN+"-1.service"
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def need(x,label):
 if not x: raise AssertionError(label)
def emit(p,b):
 with p.open("xb") as f:f.write(b)
 return pin(b)
def main():
 started=time.monotonic();before=ZIP.lstat();raw=ZIP.read_bytes();after=ZIP.lstat()
 need(before==after and stat.S_ISREG(before.st_mode) and not ZIP.is_symlink(),"one complete unchanged regular ZIP")
 need(all(pin(raw)[k]==v for k,v in EXPECTED.items()),"complete official ZIP")
 need(len(raw)>=22 and raw[-22:-18]==b"PK\x05\x06","exact final EOCD without tail")
 disk,cd_disk,n_disk,n_total,cd_size,cd_offset,comment=struct.unpack_from("<4H2LH",raw,len(raw)-18)
 need((disk,cd_disk,n_disk,n_total,comment)==(0,0,23,23,0) and cd_offset+cd_size==len(raw)-22,"single disk complete central directory")
 out=ROOT/"actual-whole-read-v1";out.mkdir(mode=0o700)
 members=out/"members";members.mkdir()
 rows=[];bodies={};ranges=[]
 with zipfile.ZipFile(ZIP) as z:
  infos=z.infolist();need(len(infos)==23 and len({i.filename for i in infos})==23,"all23 unique members")
  for info in infos:
   p=Path(info.filename)
   need(not p.is_absolute() and all(s not in ("",".","..") for s in p.parts) and "\\" not in info.filename and "\0" not in info.filename and not info.is_dir(),"ordinary relative member path")
   need(not info.flag_bits&1 and info.compress_type in (0,8),"unencrypted supported complete member")
   need(not stat.S_ISLNK(info.external_attr>>16),"no symlink member")
   h=info.header_offset
   need(raw[h:h+4]==b"PK\x03\x04","local header")
   name_len,extra_len=struct.unpack_from("<HH",raw,h+26)
   start=h+30+name_len+extra_len;end=start+info.compress_size
   need(0<=h<start<=end<=cd_offset,"complete local member range")
   name=raw[h+30:h+30+name_len].decode("utf-8" if info.flag_bits&0x800 else "cp437")
   need(name==info.filename,"local/central names equal")
   compressed=raw[start:end]
   if info.compress_type==8:
    d=zlib.decompressobj(-15);body=d.decompress(compressed,info.file_size+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,"single complete deflate stream")
    body+=d.flush()
   else:body=compressed
   need(len(body)==info.file_size and binascii.crc32(body)&0xffffffff==info.CRC and z.read(info)==body,"complete independent member CRC/size/read")
   body.decode("utf-8")
   target=members/p;target.parent.mkdir(parents=True,exist_ok=True);emit(target,body)
   bodies[info.filename]=body
   rows.append({"name":info.filename,**pin(body),"CRC32":format(info.CRC,"08x"),"compressed_bytes":info.compress_size,"local_header_offset":h,"body_offset":start,"body_end":end,"complete_member_EOF":True})
   ranges.append((h,end))
 need(all(a[1]<=b[0] for a,b in zip(sorted(ranges),sorted(ranges)[1:])),"nonoverlapping member ranges")
 inventory=json.loads(bodies["COMPLETE_OUTPUT_INVENTORY.json"])
 need(inventory["file_count"]==22 and inventory["total_bytes"]==6232263 and inventory["inventory_self_excluded_to_avoid_circular_hash"] is True,"exact original complete inventory")
 need({x["name"] for x in inventory["files"]}==set(bodies)-{"COMPLETE_OUTPUT_INVENTORY.json"},"entire original census")
 for row in inventory["files"]:
  need(row["whole_EOF"] is True and all(pin(bodies[row["name"]])[k]==row[k] for k in ("bytes","sha256")),"full original census bytes/hash")
 need(sum(len(v) for k,v in bodies.items() if k!="COMPLETE_OUTPUT_INVENTORY.json")==6232263,"all original bytes")
 failure=json.loads(bodies["actual/FAILURE.json"]);request=json.loads(bodies["UNIT_REQUEST.json"]);wait=json.loads(bodies["UNIT_WAIT.json"]);terminal=json.loads(bodies["TERMINAL_CAPTURE.json"])
 need(failure["run_id"]==RUN and failure["head"]==HEAD and failure["attempt"]=="1" and failure["unit"]==UNIT,"actual unique attempt")
 need(failure["phase"]=="source-input-preparation" and "origin,origin_rows = H.bind_delivery" in failure["traceback"] and "'COMPLETE_DELIVERY.json'" in failure["traceback"],"exact actual missing origin ledger")
 need(request["unit"]==UNIT and request["head"]==HEAD and request["CPU_seconds"]==60 and request["wall_seconds"]==90 and request["address_space_bytes"]==request["aggregate_memory_bytes"]==2147483648,"original requested limits")
 need(wait["unit"]==UNIT and wait["exit_code"]==1 and wait["wait_returned"] is True and wait["stdout_EOF_after_wait"] is True and wait["stderr_EOF_after_wait"] is True,"actual terminal double EOF")
 need(bodies["UNIT.stdout"]==b"" and json.loads(bodies["UNIT.stderr"])["status"]==failure["status"],"whole actual process streams")
 need(terminal["wait"]==wait and terminal["status"]=="CAPTURED_FAILURE_OR_INCOMPLETE_COMPONENT","terminal role join")
 for key in ("Core_gate_grant_issued","native_executed","runtime_qualified"):need(failure[key] is False,"failure has no authority "+key)
 need(failure["full_SOURCE_admission"] is None,"no SOURCE admission")
 observation=failure["observations"];need(len(observation)==1,"only actual initial observation")
 props=observation[0]["properties"]
 need(props["MemoryMax"]=="2147483648" and props["LimitCPU"]=="60" and props["LimitAS"]=="2147483648" and props["RuntimeMaxUSec"]=="1min 30s","actual original manager budget")
 need(terminal["manager_properties"]["Result"]=="exit-code" and terminal["manager_properties"]["ExecMainStatus"]=="1" and terminal["manager_properties"]["MemoryPeak"]=="12812288","actual failure cause not OOM")
 report={"schema":"heptatorch.current4483.sourceconstruction53068414058.full-failure-readback.v1","status":"PASS_COMPLETE_ORIGINAL_FAILED_ARTIFACT_CUSTODY","artifact":pin(raw),"artifact_id":18376885408,"run_id":RUN,"job_id":164329950966,"head":HEAD,"members":rows,"complete_members":23,"complete_decoded_bytes":sum(map(len,bodies.values())),"original_inventory_files":22,"original_inventory_bytes":6232263,"all_member_CRC_SHA256_EOF":True,"exact_missing_path":"reports/current110-fresh-origin53040658054-complete-v1/COMPLETE_DELIVERY.json","original_failure":failure,"original_terminal":terminal,"actual_no_model_start":True,"capacity_or_OOM_cause_supported":False,"old_SOURCE_qualification":False,"Core_gate_grant_issued":False,"native_executed":False,"new_constructor_execution_started":False,"elapsed_seconds":time.monotonic()-started}
 rp=emit(out/"REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
 enc=base64.b64encode(raw);parts=[];transport=out/"zip-transport";transport.mkdir()
 for i,start in enumerate(range(0,len(enc),524288)):
  b=enc[start:start+524288];name="part-"+str(i).zfill(3)+".base64";p=emit(transport/name,b);parts.append({"name":name,"offset":start,**p})
 t={"schema":"heptatorch.complete-original-ZIP.canonical-base64.v1","artifact":pin(raw),"canonical_base64":pin(enc),"parts":parts,"decoded_member_count":23,"decoded_member_bytes":sum(map(len,bodies.values()))}
 tp=emit(transport/"TRANSPORT.json",(json.dumps(t,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps({"status":report["status"],"report":rp,"transport":tp,"parts":len(parts),"elapsed_seconds":time.monotonic()-started},sort_keys=True))
if __name__=="__main__":main()
