"""Offline complete record verification only; no SOURCE, HIA, compiler, or native execution."""
import argparse,base64,hashlib,json,resource,signal,stat,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pair(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pair)
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary package path")
 a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
 b=p.read_bytes();z=p.stat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file")
 return b
def inverse(raw):
 x=parse(raw);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
 need(pin(a)=={k:x["before"][k]for k in("bytes","sha256")}and pin(b)=={k:x["after"][k]for k in("bytes","sha256")},"whole inverse pins")
 now=a
 for e in x.get("edits",[]):
  before=e["before_utf8"].encode();after=e["after_utf8"].encode();i=e["offset"]
  need(pin(now)==e["whole_before"]and now[i:i+len(before)]==before,"forward exact offset")
  now=now[:i]+after+now[i+len(before):];need(pin(now)==e["whole_after"],"whole forward intermediate")
 if "edits"in x:
  need(now==b,"whole forward")
  for e in reversed(x["edits"]):
   before=e["before_utf8"].encode();after=e["after_utf8"].encode();i=e["offset"]
   need(now[i:i+len(after)]==after,"reverse exact offset");now=now[:i]+before+now[i+len(after):]
  need(now==a,"whole inverse")
 return dict(before=pin(a),after=pin(b),edits=len(x.get("edits",[])))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,default=Path(__file__).absolute().parent);q=ap.parse_args();root=q.package.absolute()
 M=parse(read(root/"PACKAGE_MANIFEST.json"));files={}
 for n,e in M["files"].items():
  rel=Path(n);need(not rel.is_absolute()and all(x not in(".","..","")for x in rel.parts),"relative member")
  b=read(root/rel);need(pin(b)==e,"whole member "+n);files[n]=b
 need(set(p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file())==set(files)|{"PACKAGE_MANIFEST.json"},"exact package members")
 inverses={n:inverse(b)for n,b in files.items()if n.startswith("controls/")and n.endswith("WHOLE_INVERSE.json")}
 need(len(inverses)==4,"all four complete control/request inverse records")
 R=parse(files["actual-v3/REPORT.json"]);A=parse(files["actual-v3/ACTUAL.json"]);H=parse(files["actual-v3/HANDOFF.json"]);W=parse(files["actual-v3/WATCHED_INPUTS.json"])
 def unwrap(v):
  if "content"in v:
   text=[x["text"]for x in v["content"]if x["type"]=="text"];need(len(text)==1,"one complete original tool result");return parse(text[0])
  return v
 t1=parse(files["terminal-v1/TERMINAL.json"]);chain=parse(files["terminal-v2/TERMINAL_CHAIN.json"]);t2=unwrap(chain["original_reads"][-1]);t3=unwrap(parse(files["terminal-v3/READ3.raw.json"]))
 for t,code in((t1,-14),(t2,-14),(t3,0)):need(t["output_complete"]is True and t["status"]["state"]=="exited"and t["status"]["exit_code"]==code,"three exact original terminal outcomes")
 need(t3["status"]["pid"]==A["pid"],"actual successful preparation process")
 need({k:H["report"][k]for k in("bytes","sha256")}==pin(files["actual-v3/REPORT.json"])and H["report"]==A["report"]and {k:H["actual"][k]for k in("bytes","sha256")}==pin(files["actual-v3/ACTUAL.json"]),"all complete actual record links")
 for records,terminal in(([t1],t1),([unwrap(x)for x in chain["original_reads"]],t2),([unwrap(parse(files["terminal-v3/READ"+str(i)+".raw.json"]))for i in(1,2,3)],t3)):
  data=bytearray(terminal["available_end"]);seen=bytearray(len(data))
  for r in records:
   if "bytes_hex"not in r:continue
   b=bytes.fromhex(r["bytes_hex"]);need(hashlib.sha256(b).hexdigest()==r["chunk_sha256"]and len(b)==r["next_offset"]-r["offset"]and not r["truncated_before_offset"],"whole original terminal chunk")
   for i,value in enumerate(b,r["offset"]):
    need(i<len(data)and(not seen[i]or data[i]==value),"all overlap bytes exact");data[i]=value;seen[i]=1
  need(all(seen),"complete original terminal byte coverage")
 need(R["status"]==A["status"]==H["status"]=="PASS_COMPLETE_E09_CONTROLS_AND_FACTORY_ONLY"and A["exit_code"]==0,"original preparation actual PASS")
 need(R["resource"]==A["resource"]==dict(alarm_seconds=90,cpu_seconds=60,memory_max_bytes=2147483648),"unchanged original preparation budget")
 need(R["controls"]==408 and R["AST"]==124 and len(R["input_negatives"])==6 and all(x["rejected"]for x in R["input_negatives"]),"all original preparation controls")
 need(R["all64_imported_calls"]==25246 and R["all64_local_calls"]==26701 and R["owner_factory_rows"]==19 and R["owner_factory_helpers"]==4,"complete64 and Owner19/four")
 need(R["SOURCE_executed"]is False and R["HIA_model_executed"]is False and R["compiler_executed"]is False and R["native_executed"]is False,"preparation-only scope")
 F=R["complete_final_readback"];rows=F["results_in_original_order"]
 need(F["workers"]==4 and F["logical_items"]==len(rows)==1802 and F["unique_paths"]==len(W)==1023,"all original logical final reads")
 mat=parse(files["actual-v3/MATERIALIZED_CONTROLS.json"]);need(rows[:408]==mat,"all408 whole control final reads in original order")
 need(len(rows[408:779])==371 and len({x["path"]for x in rows[408:779]})==371,"all371 original role reads retained")
 tail=rows[779:];need(len(tail)==len(W)and {x["path"]:{k:x[k]for k in("bytes","sha256")}for x in tail}==W,"all1023 entire original WATCH reads")
 for x in rows:need(W[x["path"]]=={k:x[k]for k in("bytes","sha256")},"every logical item has its complete unchanged bytes")
 reports=[]
 for e in parse(files["COMPLETE_BINARY_READBACK.json"]):
  v=e["version"];name="actual-v"+str(v)+"/"+e["name"]+".b64";text=files[name];need(pin(text)==e["base64_text"],"whole base64 transport")
  packed=base64.b64decode(text.strip(),validate=True);need(pin(packed)==e["original"],"whole original compressed proof")
  z=zlib.decompressobj();body=z.decompress(packed,8388609)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and len(body)<=8388608,"bounded complete proof")
  P=parse(body);units=P["all64_unit_rows"];need(len(units)==64 and sum(x["imported_calls"]for x in units)==25246 and sum(x["local_calls"]for x in units)==26701,"every complete actual64 row")
  factory=files["actual-v"+str(v)+"/OWNER19_FACTORY_SPEC.json"];need(pin(factory)=={k:P["complete_owner_factory_spec"][k]for k in("bytes","sha256")},"entire factory record")
  spec=parse(factory);need(len(spec["functions"])==19 and len(spec["new_helpers"])==4,"all original factory rows")
  if v==3:need(pin(body)==R["complete_proof"]["decoded"]and pin(packed)=={k:R["complete_proof"]["compressed"][k]for k in("bytes","sha256")},"actual PASS complete proof")
  reports.append(dict(version=v,compressed=pin(packed),decoded=pin(body)))
 need(len(reports)==3,"all three original proof files")
 for v in(1,2):need("actual-v"+str(v)+"/REPORT.json"not in files,"no final report fabricated for alarm failure")
 print(json.dumps(dict(status="PASS_COMPLETE_PREPARATION_RECORD_PACKAGE_ONLY",files=len(files),proofs=reports,preparation_v1="ORIGINAL90S_ALARM_FAIL",preparation_v2="ORIGINAL90S_ALARM_FAIL",preparation_v3=A["status"],source_actual=None,HIA_model_executed=False,compiler_executed=False,native_executed=False),sort_keys=True))
if __name__=="__main__":main()
