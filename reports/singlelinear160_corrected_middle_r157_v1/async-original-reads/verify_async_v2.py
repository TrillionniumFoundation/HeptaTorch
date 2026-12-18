#!/usr/bin/env python3
"""Pure independent join of immutable original native SDK read payloads."""
import argparse,base64,hashlib,json,pathlib,stat,sys
from decimal import Decimal
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def pairs(items):
 out={}
 for k,v in items:
  need(k not in out,"unique complete JSON keys");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_int=int,parse_float=Decimal,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2)+"\n").encode()
def body(r):
 if r.get("structuredContent") is not None:return r["structuredContent"]
 texts=[v["text"] for v in r["content"] if v["type"]=="text"]
 need(len(texts)==1,"one complete original MCP text");return parse(texts[0])
def main():
 p=argparse.ArgumentParser();p.add_argument("--config",required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 cp=pathlib.Path(a.config);cb=cp.read_bytes();need(hashlib.sha256(cb).hexdigest()==a.sha256,"whole frozen config")
 cfg=parse(cb);root=pathlib.Path(cfg["root"]);out=pathlib.Path(cfg["output"])
 need(not out.exists(),"fresh independent SDK readback output");out.mkdir(parents=True,mode=0o700)
 audit={"network_attempts":0,"process_attempts":0,"Torch_import_attempts":0}
 def hook(event,args):
  if event.startswith("socket."):audit["network_attempts"]+=1;raise RuntimeError("offline data-only reader")
  if event.startswith("subprocess.") or event in ("os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp"):
   audit["process_attempts"]+=1;raise RuntimeError("offline data-only reader")
  if event=="import" and args and str(args[0]).split(".")[0]=="torch":
   audit["Torch_import_attempts"]+=1;raise RuntimeError("offline data-only reader")
 sys.addaudithook(hook)
 before={}
 def read(row):
  name=row["path"];path=root/name;s=path.lstat()
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link input")
  raw=path.read_bytes();t=path.lstat()
  need(all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")),"whole immutable input during read")
  need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole source/response pin")
  if row.get("blob") is not None:need(blob(raw)==row["blob"],"whole Git blob SHA1")
  if name in before:need(before[name]==raw,"same input locator");before[name]=raw
  else:before[name]=raw
  return raw
 need(pin(pathlib.Path(__file__).read_bytes())==cfg["reader"],"whole independent SDK reader")
 index=parse(read(cfg["index"]));plan=parse(read(cfg["plan"]))
 need(plan["spec"]==index["scope"],"same complete assigned source/version scope")
 requests={r["part"]:r for r in plan["requests"]}
 need(len(requests)==len(plan["requests"]),"unique originally frozen read requests")
 for part,item in requests.items():
  need(100<=part<=174 and item["request"]["operation"]=={"tool":"binary_read","arguments":{"host":"desktop","path":index["scope"]["files"]["tar"]["path"],"offset":part*65536,"limit":65536,"expected_version":index["scope"]["fixed_version"]}},"closed original read only; exact frozen bytes and version")
  need(isinstance(item["request"]["idempotency_key"],str) and 1<=len(item["request"]["idempotency_key"].encode())<=128,"original fixed private idempotency key")
 catalog={r["path"]:r for r in cfg["artifacts"]}
 need(len(catalog)==len(cfg["artifacts"]),"unique exact SDK artifact paths")
 carriers=[]
 for crow in cfg.get("carriers",[]):
  cr=read(crow);c=parse(cr);checked=[]
  for name,item in c["files"].items():
   need(pin(item["text"].encode())=={k:item[k] for k in ("bytes","sha256")},"whole embedded original SDK artifact")
   if name in catalog:
    actual=read(catalog[name]);need(actual==item["text"].encode(),"entire original carrier member exact");checked.append(name)
  carriers.append({"carrier":crow,"complete_members_checked":checked})
 source_pins=set()
 for row in cfg["sources"]:
  source_raw=read(row);source_pins.add((len(source_raw),hashlib.sha256(source_raw).hexdigest()))
 modules={}
 for row in cfg.get("whole_inverse_files",[]):
  d=parse(read(row));old=d["before"];new=d["after"]
  need(pin(old.encode())==d["before_pin"] and pin(new.encode())==d["after_pin"],"entire adapter version sources")
  need((d["before_pin"]["bytes"],d["before_pin"]["sha256"]) in source_pins and (d["after_pin"]["bytes"],d["after_pin"]["sha256"]) in source_pins,"both whole inverse endpoints bind actual complete source files")
  forward=old
  for edit in d["edits"]:
   need(forward.count(edit["old_text"])==1,"unique complete forward edit")
   forward=forward.replace(edit["old_text"],edit["new_text"])
  restored=new
  for edit in reversed(d["edits"]):
   need(restored.count(edit["new_text"])==1,"unique complete inverse edit")
   restored=restored.replace(edit["new_text"],edit["old_text"])
  need(forward==new and restored==old,"whole adapter inverse and forward remain exact")
  modules[row["path"]]={"before":d["before_pin"],"after":d["after_pin"],"whole_inverse_exact":True,"whole_forward_exact":True}
 results=[];operation_ids=set();success=failed=page_count=0
 for row in index["responses"]:
  chain=row.get("async_original_read")
  if chain is None:continue
  item=requests[row["part"]];operation=chain["operation_id"]
  need(operation not in operation_ids,"one captured original read result per operation");operation_ids.add(operation)
  need(item["attempt"]==row["attempt"] and item["request"]["idempotency_key"]==chain["idempotency_key"],"exact original attempt and idempotency binding")
  j={r["name"]:r for r in chain["journal"]};need(len(j)==len(chain["journal"]),"unique original operation artifacts")
  parsed={}
  for name,r in j.items():
   need(r["path"] in catalog,"every complete operation artifact is frozen")
   raw=read(catalog[r["path"]]);need(pin(raw)=={k:r[k] for k in ("bytes","sha256")},"entire captured operation artifact")
   parsed[name]=raw if name=="original-sdk-payload" else parse(raw)
  launch=parsed["launch"];need(not launch.get("isError",False),"actual original operation admitted")
  ld=body(launch);need(ld["operation_id"]==operation and ld["tool_name"]=="binary_read" and ld["automatic_retry"] is False,"same original closed read admission")
  terminals=[]
  for name,r in parsed.items():
   if not name.startswith("status-") or r.get("isError",False):continue
   sd=body(r);need(sd["operation_id"]==operation and sd["tool_name"]=="binary_read","each original status identity")
   if sd["async_state"] in ("completed","failed") and sd["payload_available"] is True:
    need(sd["owned_future_active"] is False,"original read handler is terminal");terminals.append(sd["async_state"])
  need(terminals and len(set(terminals))==1,"actual terminal read outcome preserved")
  pages=sorted((int(name[7:]),r) for name,r in parsed.items() if name.startswith("result-") and name[7:].isdigit())
  assembled=bytearray();sha=None;total=None;details=[]
  for at,r in pages:
   need(not r.get("isError",False),"complete original native result page")
   d=body(r);b=base64.b64decode(d["data_base64"],validate=True)
   need(base64.b64encode(b).decode()==d["data_base64"],"canonical exact SDK page base64")
   need(d["operation_id"]==operation and d["offset"]==at==len(assembled) and d["next_offset"]==at+len(b) and 0<len(b)<=16384,"complete ordered original SDK page")
   need(d["immutable_snapshot"] is True and d["payload_kind"]=="native_result" and d["format"]=="serialized_original_native_sdk_payload_before_operation_metadata_and_transport_normalization","original native payload only")
   if total is None:total=d["total_bytes"];sha=d["result_sha256"]
   need(d["total_bytes"]==total and d["result_sha256"]==sha and 0<total<=1048576 and d["eof"]==(d["next_offset"]==total),"same complete original SDK payload and exact EOF")
   assembled.extend(b);details.append({"offset":at,"next_offset":d["next_offset"],"page":pin(b),"original_response":j["result-"+str(at).zfill(6)]})
  raw=bytes(assembled);need(len(raw)==total and hashlib.sha256(raw).hexdigest()==sha and pin(raw)==chain["complete_original_sdk_payload"],"all original SDK bytes and independent whole SHA256")
  need(raw==parsed["original-sdk-payload"],"entire immutable SDK payload reread exact")
  native=parse(raw);captured=read(row)
  need(encoded(native)==captured,"complete original SDK object captured without field omission or integer rounding")
  error=native.get("isError",False)
  need(terminals[-1]==("failed" if error else "completed"),"terminal status and whole original native error semantics agree")
  if error:
   need(row["status"]=="PRESERVED_FAILED_READ" and "chunk" not in row,"complete original read error never becomes data");failed+=1
  else:
   d=body(native);chunk=base64.b64decode(d["data_base64"],validate=True);at=row["part"]*65536
   expected={"offset":at,"next_offset":at+65536,"bytes":65536,"sha256":hashlib.sha256(chunk).hexdigest(),"eof":False,"version":index["scope"]["fixed_version"]}
   need(len(chunk)==65536 and row["chunk"]==expected and d["chunk_sha256"]==expected["sha256"] and d["path"]==index["scope"]["files"]["tar"]["path"] and d["size"]==22916056 and d["offset"]==at and d["next_offset"]==at+65536 and d["eof"] is False and d["version"]==expected["version"],"all original fixed-version binary_read chunk predicates")
   need(row["status"]=="COMPLETE_VERIFIED_CHUNK","only observed complete data counted");success+=1
  page_count+=len(pages);results.append({"part":row["part"],"attempt":row["attempt"],"operation_id":operation,"terminal":terminals[-1],"whole_sdk_payload":pin(raw),"captured_response":{k:row[k] for k in ("path","blob","bytes","sha256")},"pages":details,"status":row["status"]})
 for name,raw in before.items():need((root/name).read_bytes()==raw,"all full original sources and artifacts reread")
 need(cp.read_bytes()==cb,"whole config reread")
 report={"status":"PASS_COMPLETE_ORIGINAL_ASYNC_BINARY_READ_SDK_CUSTODY","operations":len(results),"complete_data_reads":success,"preserved_failed_reads":failed,"original_result_pages":page_count,"whole_adapter_inverses":modules,"carriers":carriers,"results":results,"inputs":{n:pin(b) for n,b in before.items()},"audit":audit,"all_inputs_reread_unchanged":True,"original_native_Torch_reference_observer_or_copy_process_executed":False,"whole_middle_verifier_still_separate":True,"whole_runtime_archive_or_numeric_qualification_claimed":False}
 b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(b);need((out/"report.json").read_bytes()==b,"whole actual readback report")
 print(json.dumps({"status":report["status"],"operations":len(results),"data":success,"failed":failed,"pages":page_count,"report":pin(b),"audit":audit},sort_keys=True))
if __name__=="__main__":main()
