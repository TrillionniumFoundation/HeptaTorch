"""Verify a lossless archive of original canonical196 records. Does not execute native code."""
import ast,base64,hashlib,json,struct,sys,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
INDEX_PIN={'bytes': 35456, 'sha256': 'a95b77b63baf9396e064d649c7159fc0c335f92f93be8da57b378cbce812a398'}
QUALIFICATION_PIN={'bytes': 4227, 'sha256': '54a6bd86d3cb04ac3492989db5ada42e4d455413e0992231e0c9a2afa4e053c7'}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def readfile(name,p):
 q=Path(name);assert not q.is_absolute()and ".."not in q.parts
 b=(ROOT/q).read_bytes();assert pin(b)==p,name;return b
def prohibit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record verification only")
sys.addaudithook(prohibit)
idx=json.loads(readfile("RECORDS_INDEX.json",INDEX_PIN));qual=json.loads(readfile("QUALIFICATION.json",QUALIFICATION_PIN))
parts=[]
for e in idx["parts"]:
 text=readfile(e["file"],e["file_pin"]);assert text.endswith(b"\n")
 part=base64.b64decode(text[:-1],validate=True);assert pin(part)==e["decoded_pin"];parts.append(part)
packed=b"".join(parts);assert pin(packed)==idx["compressed"]
dz=zlib.decompressobj();raw=dz.decompress(packed)+dz.flush();assert dz.eof and not dz.unused_data and not dz.unconsumed_tail and pin(raw)==idx["decoded"]
assert raw[:8]==b"R47REC02";at=8;payloads={}
for e in idx["payloads"]:
 size=struct.unpack_from("<Q",raw,at)[0];at+=8;value=raw[at:at+size];at+=size
 assert size==e["bytes"]and pin(value)==e and e["sha256"]not in payloads
 payloads[e["sha256"]]=value
assert at==len(raw)and set(payloads)=={e["sha256"]for e in idx["members"].values()}
def member(name):
 e=idx["members"][name];b=payloads[e["sha256"]];assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
for name,e in idx["members"].items():member(name)
assert len(idx["members"])==idx["member_count"]
r=json.loads(member(qual["native_report"]["path"]));obs=json.loads(member(r["observations"]["path"]));diffraw=member(r["differences"]["path"])
reference=json.loads(member(qual["selected_reference"]["path"]));population=json.loads(member(qual["population"]["path"]))
custody=json.loads(member(qual["custody"]["path"]));source=custody["whole_original_diff"];tree=ast.parse(source);assert len(tree.body)==1 and isinstance(tree.body[0],ast.FunctionDef)and tree.body[0].name=="diff"
ns={};exec(compile(source,"original_strict_diff","exec"),ns)
ids=population["original_case_ids"];assert len(ids)==196 and [x["case_id"]for x in obs]==[x["case_id"]for x in reference]==ids
cases=json.loads(member(qual["selected_cases"]["path"]));assert [x["id"]for x in cases]==ids
differences=[]
for case,want,got in zip(cases,reference,obs):
 fields=ns["diff"](want,got)
 if fields:differences.append(dict(case=case,fields=fields,expected=want,actual=got))
assert enc(differences)==diffraw and not differences and r["counts"]==qual["counts"]
assert r["counts"]["observed"]==r["counts"]["matched"]==196 and r["status"]==qual["behavioral_status"]
assert len(r["actual_children"])==4 and len(r["batches"])==2 and all(x["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for x in r["batches"])
receipt=json.loads(member(qual["native_receipt"]["path"]));assert receipt["exit_code"]==0 and receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None
readback=json.loads(member(qual["complete_readback"]["path"]));assert readback["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and readback["native_executed"]is False
actual=json.loads(member(qual["readback_actual"]["path"]));assert actual["exit_code"]==0 and actual["output_complete"]and not actual["timed_out"]and actual["error"]is None
assert not qual["raw_owner_wire_uploaded"]and qual["raw_owner_wire_retained_at_original_paths"]
print(json.dumps(dict(status="PASS_LOSSLESS_ORIGINAL_CANONICAL196_RECORDS_ONLY",original_count=196,original_matched=196,members=idx["member_count"],unique_payloads=len(payloads),original_native_report=qual["native_report"],source=qual["source_index"],native=qual["native"],archived_original_bytes=sum(e["bytes"]for e in idx["members"].values()),whole_archive=idx["decoded"],native_executed=False,Torch_executed=False,raw_owner_wire_uploaded=False),sort_keys=True),flush=True)
