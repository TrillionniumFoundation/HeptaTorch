#!/usr/bin/env python3
from pathlib import Path
import ast,base64,hashlib,json,re,stat,struct,sys,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs"
BUNDLE=C/"broadcast-shape-native-qualification-source-bundle-v1.json"
BUNDLE_SHA="6a53e175725e7866654f8eda08a13f235768a8c391baccec4201cd14f480effb"
N=B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_shape_native_v1"
O=B/"broadcast-shape-native-v1/source-cases-preparation-v2"
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,digest=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")),"stable complete input")
 need(len(raw)==a.st_size and(digest is None or sha(raw)==digest),"whole source digest")
 val=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==val,"unchanged original")
 WATCH[str(p)]=val;return raw
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(0o600);need(p.read_bytes()==raw,"whole written bytes")
def inverse(current,document,original):
 need(document["whole_original_inverse"]and sha(current)==document["current_sha256"]and sha(original)==document["original_sha256"],"whole inverse identities")
 text=current.decode()
 for op in reversed(document["operations"]):
  need(len(op["next_positions"])==op["count"],"complete inverse locations")
  for pos in reversed(op["next_positions"]):
   need(text[pos:pos+len(op["after"])]==op["after"],"exact inverse current bytes")
   text=text[:pos]+op["before"]+text[pos+len(op["after"]):]
 need(text.encode()==original,"entire original controller recovered")
def independent_packet(row):
 left,right,arank,brank=row;capacity=min(max(arank,brank),64)
 body=bytearray(96)
 def word(value):body.extend(struct.pack("<Q",value))
 word(0xA011A011A011A011);left_at=len(body)
 for value in left:word(value)
 word(0xA022A022A022A022);word(0xB011B011B011B011);right_at=len(body)
 for value in right:word(value)
 word(0xB022B022B022B022);word(0xC011C011C011C011);output_at=len(body)
 for index in range(capacity):word(0xF00D000000000000+index)
 word(0xC022C022C022C022)
 struct.pack_into("<8s11Q",body,0,b"HNBRSHP1",1,1,arank,brank,capacity,0,left_at,right_at,output_at,len(body),0)
 return bytes(body)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated runtime")
 read(Path(__file__));need(N.is_dir()and not O.exists(),"existing frozen build source and fresh case admission")
 fence=json.loads(read(C/"broadcast-shape-cases-c66a-unobserved-fence-v1.json","1c64f2692d0bce4425cfd419b55eec44b2edbaf9c250667f122402e0c95f557f"))
 need(fence["job_id"]=="1a268a83e5e-10ced-c66a"and fence["same_job_replay_forbidden"]and not Path(fence["old_output_directory"]).exists(),"distinct source-only recovery while old output remains absent")
 read(C/"prepare-broadcast-shape-native-cases-v1.py","a0e1865dd8092dbc3c36979d91f126d40de1ef8efe003ad094bf1a7b4fef431b")
 material=json.loads(read(BUNDLE,BUNDLE_SHA));need(material["directory"]==str(N),"exact source root")
 files={}
 for row in material["files"]:
  name=row["name"];rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and name not in files and not(N/name).exists(),"fresh unique relative qualification source")
  raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole bundle file")
  if name.endswith(".py"):ast.parse(raw.decode(),filename=str(N/name))
  files[name]=raw
 need(set(files)=={"qualify.py","protocol.py","model.py","qualification-derivation.json","original/qualify.py","original/protocol.py"},"complete six qualification source files")
 old=json.loads(read(C/"broadcast-shape-native-build-source-bundle-v1.json","9a57a089ba241afbe9097d5bce06d2f6215c98fa02caf403d3006bffb1ea12e8"))
 existing=sorted(str(p.relative_to(N))for p in N.rglob("*")if p.is_file())
 need(existing==sorted(r["name"]for r in old["files"]),"all six previous source files and no extra")
 for row in old["files"]:need(read(N/row["name"],row["sha256"])==row["text"].encode(),"complete build sources unchanged")
 document=json.loads(files["qualification-derivation.json"])
 need(len(document["files"])==2 and document["original_shape_cases"]==119182,"complete qualification controller derivations")
 for row in document["files"]:inverse(files[row["name"]],row,files[row["original_name"]])
 need(files["model.py"]==read(C/"model-rankn-checked-broadcast-shape-v1.py","1d7060e19e6a76e36866a0d8bb6fe0f15c50a85bcb77928b1e3fee50c2f18cd9"),"unchanged original whole case model")
 def module(name,filename):
  value=types.ModuleType(name);value.__file__=str(N/filename);sys.modules[name]=value
  exec(compile(files[filename],value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__);return value
 producer=module("shape_frozen_producer","qualify.py");protocol=module("shape_independent_protocol","protocol.py");model=module("shape_original_cases","model.py")
 cases=model.build_cases();sequence=sha(json.dumps(cases,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
 need(len(cases)==119182 and sequence=="807122cb9dce75ee409b1b75e9d83c5178866f02461d0541b1348ae7a37e5af5","complete fixed original119182 cases in original order")
 packets=hashlib.sha256();responses=hashlib.sha256();success=refused=0
 for row in cases:
  body=producer.packet(row);need(body==independent_packet(row),"every original request byte independently encoded")
  expected_shape=model.reference(*row);status,observed_shape,image=protocol.expected(body)
  need(status==0 and observed_shape==expected_shape,"independent protocol arithmetic equals original model")
  response=protocol.response(body);need(response==producer.expected_frame(body,0,expected_shape),"complete independent response including unchanged non-output bytes")
  packets.update(struct.pack("<Q",len(body))+body);responses.update(struct.pack("<Q",len(response))+response)
  success+=expected_shape is not None;refused+=expected_shape is None
 need((success,refused)==(27757,91425),"unchanged original shape outcomes")
 controls=[];counts={}
 for label,body,wanted_status,wanted_shape in producer.controls():
  status,shape,image=protocol.expected(body);need((status,shape)==(wanted_status,wanted_shape),"independent protocol control "+label)
  response=protocol.response(body);need(response==producer.expected_frame(body,wanted_status,wanted_shape),"complete control response "+label)
  packets.update(struct.pack("<Q",len(body))+body);responses.update(struct.pack("<Q",len(response))+response)
  controls.append(dict(name=label,status=status,shape=shape,request_bytes=len(body),request_sha256=sha(body),request_base64=base64.b64encode(body).decode(),response_bytes=len(response),response_sha256=sha(response),response_base64=base64.b64encode(response).decode()))
  counts[status]=counts.get(status,0)+1
 need(len(controls)==61 and counts=={0:11,1:18,2:28,3:4},"all61 exact protocol controls and refusal classes")
 O.mkdir(parents=True)
 for name,raw in files.items():write(N/name,raw)
 write(O/"protocol-controls.json",js(controls))
 for name,raw in files.items():need(read(N/name)==raw,"final complete qualification sources")
 for p,(raw,mode)in list(WATCH.items()):need(read(p)==raw and WATCH[p][1]==mode,"all inputs bytes and modes unchanged")
 write(O/"input-inventory.json",js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}))
 report=dict(recovered_from_unobserved_source_job="1a268a83e5e-10ced-c66a",old_output_absent_at_start=True,status="PASS_ALL119182_NATIVE_SHAPE_CASE_ENCODINGS_AND61_PROTOCOL_CONTROLS",original_cases=len(cases),successful_shapes=success,shape_refusals=refused,original_tuple_cases_sha256=sequence,protocol_controls=len(controls),protocol_control_status_counts=counts,complete_frame_count=len(cases)+len(controls),complete_request_sequence_sha256=packets.hexdigest(),complete_expected_response_sequence_sha256=responses.hexdigest(),qualifier_sha256=sha(files["qualify.py"]),protocol_sha256=sha(files["protocol.py"]),model_sha256=sha(files["model.py"]),source_bundle_sha256=BUNDLE_SHA,complete_controller_inverses=2,all_input_bytes_and_modes_unchanged=True,native_executed=False,Torch_executed=False,Tensor_ABI_qualification=False,full_pytorch_rewrite_complete=False)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
