#!/usr/bin/env python3
"""Decode only the frozen acaf case428 failure; no native, Torch, or HIA interpretation."""
import ast,hashlib,importlib.util,json,lzma,math,re,stat,struct,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
N=B/"softmax-serial-avx21299-draft-v1/main-native-v1";D=N/"native-026";Q=T/"softmin_f32_qualification_exact1247_v1"
O=B/"softmin-serial1299-case428-first-gradient-readonly-v1";WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,why):
 if not ok:raise AssertionError(why)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"whole stable regular input")
 need(pin is None or sha(raw)==pin,"complete input SHA "+str(p));need(p not in WATCH or WATCH[p]==raw,"unchanged input");WATCH[p]=raw;return raw
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def save(p,v):return write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(p,pin,name):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def frames(raw,magic):
 at=0;out=[]
 while at<len(raw):
  need(at+16<=len(raw),"whole frame header");seen,size=struct.unpack_from("<8sQ",raw,at)
  need(seen==magic and 32<=size<=1<<20 and at+16+size<=len(raw),"whole physical frame")
  out.append(raw[at+16:at+16+size]);at+=16+size
 need(at==len(raw),"complete stream EOF");return out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch"not in sys.modules,"pure read-only Python")
 O.mkdir(exist_ok=False)
 expected=json.loads(read(N/"expected/case-0428.json","8c39cd752b58d2f1acc19bd809798f5752c1ff8a16f71a6b75988d73dfd1d437"))
 failure=json.loads(read(N/"failure.json","278649924cef869a6f126c50fc9238217621eee9217565efab50e6e1b85601a1"))
 need(failure["completed_original_cases"]==list(range(428))and failure["phase"]=="main-0428/logical-25","actual original failure boundary")
 ns=module(Q/"native_session.py","c4f36a7f8cddeb3a80be7d3fb52b7b4c7fbab34d93abd8bbf888e02e7d190f6a","failure_original_Physical")
 wire=module(R/"tests/integer_tensor_review/wire/protocol.py","7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9","failure_original_wire")
 read(R/"tests/integer_tensor_review/wire/owner_client.py","dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
 mraw=read(R/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
 cls=[x for x in ast.parse(mraw).body if isinstance(x,ast.ClassDef)and x.name=="Memory"];need(len(cls)==1,"one full original Memory class")
 scope=dict(BASE=139264,MASK=(1<<64)-1,struct=struct,require=need)
 exec(compile(ast.fix_missing_locations(ast.Module(body=cls,type_ignores=[])),"complete-original-Memory-class","exec"),scope);Memory=scope["Memory"]
 save(O/"memory-decoder-derivation.json",dict(whole_source_sha256=sha(mraw),whole_class_AST_unchanged=True,selected_complete_class="Memory",Torch_imported=False))
 requests=frames(read(D/"requests.frames.bin"),b"HTOWNR01");responses=frames(read(D/"responses.frames.bin"),b"HTOWNS01")
 events=[json.loads(x)for x in read(D/"owner-events.jsonl","6b1c0b2b912ca66cd57e61a36b468e5a7d5eaf91d0ba2b9f7bf9f33a726e55dd").splitlines()]
 transport=json.loads(read(D/"transport.json"));terminal=json.loads(read(D/"native-terminal.json"))
 need(len(requests)==len(responses)==len(events)==transport["frames"]==terminal["frames"]==459 and terminal["exit_code"]==transport["exit_code"]==0 and terminal["executable_sha256"]=="ca4249a3c8333f6441bfd52fb28fd0c2d22bfc7d98d3e3831a29cf00e06d3e9e","complete original459 frames and native exit")
 owner_index={}
 def owner(meta):
  pin=meta["sha256"];packed=read(N/meta["path"],meta["compressed_sha256"]);need(len(packed)==meta["compressed_bytes"],"entire compressed Owner")
  decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed,max_length=(64<<20)+1)
  need(decoder.eof and not decoder.unused_data and len(raw)==meta["length"]==meta["bytes"]<=64<<20 and sha(raw)==pin and meta["live"]==1,"complete physical Owner bytes")
  if pin not in owner_index:owner_index[pin]=write(O/"owners"/(pin+".owner.xz"),packed)
  return dict(pointer=meta["pointer"],length=meta["length"],live=meta["live"],bytes=raw)
 rows=[];handles={};lastphysical=None
 for i,(req,res,event)in enumerate(zip(requests,responses,events)):
  need(event["frame"]==i+1 and event["pid"]==terminal["pid"]and event["request_bytes"]==len(req)and event["response_bytes"]==len(res)and event["request_sha256"]==sha(req)and event["response_sha256"]==sha(res),"all original frame byte bindings")
  need(transport["rows"][i]["frame"]==i+1 and transport["rows"][i]["response_bytes"]==len(res),"all original transport rows")
  if not event["phase"].startswith("main-0428/"):continue
  need(req[:8]==b"HTORCH03"and struct.unpack_from("<Q",req,8)[0]==1,"one original command")
  words=struct.unpack_from("<8Q",req,32);status,records=wire.parse(res);need(status==0 and len(records)==1,"actual successful original request")
  before=owner(event["before"]);after=owner(event["after"]);physical=ns.Physical(after,Memory);lastphysical=physical
  label=event["phase"].split("/",1)[1];value=records[0]["value"]
  if label in("input-detach","seed-detach","softmin","saved-result","read-grad-first"):handles[label]=value
  row=dict(frame=i+1,phase=event["phase"],command=list(words),status=status,response_value=value,response_payload_hex=records[0]["payload"].hex(),before_owner_sha256=sha(before["bytes"]),after_owner_sha256=sha(after["bytes"]),owner_bytes=len(after["bytes"]),request=write(O/"frames"/("%04d.request.bin"%(i+1)),req),response=write(O/"frames"/("%04d.response.bin"%(i+1)),res))
  if words[0]==98:
   observed,descriptor=physical.capture(words[1]);need(records[0]["value"]==len(observed["words"])and records[0]["payload"]==struct.pack("<"+"I"*len(observed["words"]),*observed["words"]),"full physical value equals original public wire98")
   row["captured"]=observed;row["physical"]=descriptor
  rows.append(row)
 need(rows[-1]["phase"]=="main-0428/logical-25"and set(handles)=={"input-detach","seed-detach","softmin","saved-result","read-grad-first"},"full original failure roles")
 observed,gradphysical=lastphysical.capture(handles["read-grad-first"]);wanted=expected["leaf_first"];differences=[]
 def diff(a,b,path=""):
  if isinstance(a,dict)and isinstance(b,dict):
   for k in sorted(set(a)|set(b)):
    if k not in a or k not in b:differences.append(dict(path=path+"/"+k,actual=a.get(k),expected=b.get(k)))
    else:diff(a[k],b[k],path+"/"+k)
  elif a!=b:differences.append(dict(path=path,actual=a,expected=b))
 diff(observed,wanted);need(differences,"preserve actual first difference")
 captured={label:lastphysical.capture(h)[0]for label,h in handles.items()}
 graph=[];index=lastphysical.public(handles["softmin"])[0];seen=set()
 while index:
  need(index not in seen,"actual acyclic graph");seen.add(index);node=lastphysical.descriptor(index)
  graph.append(dict(index=index,operation=node[5],requires_grad=node[4],parent0=node[6],parent1=node[7],edge0=node[9],edge1=node[10],descriptor=list(node)));index=node[6]if node[9]else 0
 source=read(B/"softmax-serial-avx21299-draft-v1/cold-v1/runtime.hepta","bc06ba3f54873be59d2158de0b899fa2854197db5597a798a9b7ef02d0cd3c1c")
 defs={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",source,re.M|re.S)};need(len(defs)==1299,"complete actual native source")
 roots=[n for n in defs if n in("back_softmax","back_softmax_group","back_unary","gradient_direct","gradient_accumulate","partial_apply_node","native_f32_softmin","softmax","softmax_forward_group","softmax_group","to_original_incoming_describe","unary","native_softmin_saved_get","native_softmin_saved_route")]
 selected=set(roots)
 for name in roots:selected.update(n.decode()for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',defs[name])if n.decode()in defs)
 selected.update(n for n in defs if "softmax"in n and ("back"in n or "incoming"in n))
 bodies=[]
 for name in sorted(selected):
  body=defs[name];bodies.append(dict(name=name,**write(O/"bodies"/(name+".hepta"),body),callees=sorted({n.decode()for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',body)})))
 for p,raw in list(WATCH.items()):need(read(p,sha(raw))==raw,"all frozen original bytes unchanged")
 save(O/"complete-failure-frames.json",rows);save(O/"complete-owner-index.json",owner_index);save(O/"complete-source-functions.json",bodies);save(O/"expected-original-case.json",expected)
 report=dict(status="PASS_READONLY_ORIGINAL_SOFTMIN_CASE428_FAILURE_DECODE_ONLY",original_job="1a2670e9f57-10ced-acaf",source_sha256=sha(source),native_sha256=terminal["executable_sha256"],original_child_pid=terminal["pid"],original_total_frames=459,case428_frames=len(rows),case428_frame_start=rows[0]["frame"],case428_frame_end=rows[-1]["frame"],original_case=expected["specification"],roles=handles,captured_roles=captured,actual_first_leaf=observed,expected_first_leaf=wanted,differences=differences,actual_first_leaf_words_hex=["0x%08x"%w for w in observed["words"]],expected_first_leaf_words_hex=["0x%08x"%w for w in wanted["words"]],first_leaf_physical=gradphysical,actual_complete_graph_chain=graph,full_owner_files=len(owner_index),source_functions=bodies,all_original_inputs_unchanged=True,native_rerun=False,reference_rerun=False,HIA_model_executed=False,first428_completed_cases_not_promoted_to_full_qualification=True,input_manifest={str(p):dict(bytes=len(raw),sha256=sha(raw))for p,raw in WATCH.items()})
 save(O/"case428-complete-comparison.json",{k:report[k]for k in("status","original_job","source_sha256","native_sha256","original_case","captured_roles","actual_first_leaf","expected_first_leaf","differences","actual_first_leaf_words_hex","expected_first_leaf_words_hex","roles","case428_frames","case428_frame_start","case428_frame_end","actual_complete_graph_chain","native_rerun","reference_rerun","HIA_model_executed")})
 save(O/"report.json",report);print(json.dumps(dict(status=report["status"],actual=observed,expected=wanted,differences=differences,frames=len(rows),report_sha256=sha((O/"report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":main()
