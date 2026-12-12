#!/usr/bin/env python3
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/tensor_memory_format_contiguous_qualification1317_v1";O=B/"contiguous145-is-set-to1317-qualification-v1/framework-source-controls-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,h=None):
 b=Path(p).read_bytes();need(h is None or sha(b)==h,"whole source "+str(p));return b
pins={"qualify.py":"3fd60cb16ac172214ccce081266c48a82927c5ec89b9c87b2c53cab8f6598d96","admit.py":"88131dbaea756976d59c2f66c0a43ec5bb67b3b87e2eb7fc8174d36c69220c57","gate.py":"e61192a521ecf1bc89d38cdb8dbcf6c1202e513026f35429b1d29cf83212a2db","owner_decoder.py":"62f5d6d977af06d724aa61b4857720382aa6850b99993672e0d308db4bce2907"}
for name,h in pins.items():compile(read(Q/name,h),str(Q/name),"exec",dont_inherit=True,optimize=0)
sp=importlib.util.spec_from_file_location("contiguous_admission_source_controls",Q/"admit.py");m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;exec(compile(read(Q/"admit.py",pins["admit.py"]),str(Q/"admit.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
p=B/"tensor-contiguous-memory-format-draft-v1/native-build-v1/actual-authority-raw-v1.json";raw=read(p,"0b4087e735c6578d849a2eec5863bf54b0ee41c275853a8108b6ca539d843656");actual=json.loads(raw)
source="3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625";native="21e803b006c3c3d3472e0cf875c3081015470973e6c005c383c1420058b9fa64"
def check(a):
 data=(json.dumps(a,sort_keys=True,indent=2)+"\n").encode();spec=dict(raw_authority_path=str(p),raw_authority_sha256=sha(data),terminal_key="status",output_key="output",job_id="1a2678f23b6-10ced-b1c1",emitted_fields=dict(source_sha256=source,native_sha256=native))
 def capture(path,h):
  need(Path(path)==p and h==sha(data),"exact complete control input");return data
 return m.receipt(capture,spec,source,native)
need(check(actual)=="1a2678f23b6-10ced-b1c1","complete actual existing cold receipt positive")
variants=[]
def add(label,key,field,value):
 a=copy.deepcopy(actual);o=json.loads(a[key]["content"][0]["text"]);o[field]=value;a[key]["content"][0]["text"]=json.dumps(o);variants.append((label,a))
for key,value in(("state","unknown"),("exit_code",1),("terminal_publication_confirmed",False),("output_complete",False),("output_durable",False),("timed_out",True),("cancelled",True),("job_id","other")):add("status-"+key,"status",key,value)
add("output-wrong-job","output","job_id","other")
for stream in("stdout","stderr"):
 for field,value in(("offset",1),("eof",False),("next_offset",99999),("size",99999),("bytes_hex","00"),("text","changed")):
  a=copy.deepcopy(actual);o=json.loads(a["output"]["content"][0]["text"]);o[stream][field]=value;a["output"]["content"][0]["text"]=json.dumps(o);variants.append((stream+"-"+field,a))
 for field,value in(("log_synced",False),("log_truncated",True),("log_errors","changed")):
  a=copy.deepcopy(actual);o=json.loads(a["status"]["content"][0]["text"]);o[field][stream]=value;a["status"]["content"][0]["text"]=json.dumps(o);variants.append((stream+"-"+field,a))
 for field in("seen","stored"):
  a=copy.deepcopy(actual);o=json.loads(a["status"]["content"][0]["text"]);o["log_bytes"][stream][field]+=1;a["status"]["content"][0]["text"]=json.dumps(o);variants.append((stream+"-log-"+field,a))
for key in("status","output"):
 a=copy.deepcopy(actual);a[key]["isError"]=True;variants.append((key+"-tool-error",a))
 a=copy.deepcopy(actual);a[key]["content"].append(dict(type="text",text="{}"));variants.append((key+"-second-ambiguous-text",a))
rejected=[]
for label,a in variants:
 try:check(a)
 except Exception:rejected.append(label)
 else:raise AssertionError("bad authority admitted "+label)
text=read(Q/"qualify.py",pins["qualify.py"]).decode();tree=ast.parse(text)
need({n.name for n in tree.body if isinstance(n,ast.ClassDef)}=={"API"},"one shared actual/pure protocol wrapper")
for term in('half.Live(binary','half.Replay(binary','before==after','raw==read(path/"result.json")','counts==parent["counts"]and results==parent["children"]','gate.execute(ctx,s,row)'):
 need(term in text,"full original physical reader/rollback predicates retained")
O.mkdir(exist_ok=False)
report=dict(status="PASS_CONTIGUOUS145_FRAMEWORK_COMPILE_AND_ACTUAL_AUTHORITY_CONTROLS_ONLY",files=pins,actual_existing_cold_receipt_positive=True,actual_receipt_sha256=sha(raw),actual_authority_refusals=len(rejected),refusal_labels=rejected,same_gate_and_full_physical_reader=True,new_native_or_model_or_Torch_executed=False,execution_contract_not_yet_bound=False)
with(O/"report.json").open("x")as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(report,sort_keys=True),flush=True)
