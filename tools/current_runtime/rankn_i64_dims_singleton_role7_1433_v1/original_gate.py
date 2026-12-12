#!/usr/bin/env python3
"""Bounded first-entry native diagnostics using unchanged independent rankN observations."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime";S=B/"tensor-rankn-geometry-draft-v1/source-v2";D=B/"tensor-rankn-geometry-draft-v1/native-build-v2"
SOURCE="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
PROJECT="d80b5a23317b74058e9dd5d72228af9d8efa51eb03d7cb6b6b0802e5821afcbd"
CONTRACT="6e52f621edd06af62893e73c03b4356310fd977492b64c58900fa7e21ec3e0e9"
IMAGE="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"
BUILD="3fc2972dfeab616675634434fe9d171e6894509b247e734533357774e24c1d73"
AUTHORITY="d11286e3d57479e29e643c4c89c7cfc36caee8644775f7d89947d6f75c61f4e3"
REFERENCE=B/"rankn-geometry-fixed-reference-v1"
OBS="c4d5f5c02578f772f2a1df4d13b92017e782761482b38f5e94ca843becef3fa8"
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
DTYPE={0:"torch.float32",1:"torch.bool",2:"torch.int64",4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def dump(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(p,name,pin):
 raw=p.read_bytes();need(sha(raw)==pin,("complete imported module",str(p),sha(raw),pin))
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def exact(a,e,label):
 need(set(a)==set(e),(label,"whole field set",sorted(a),sorted(e)))
 for k in e:need(a[k]==e[k],(label,k,a[k],e[k]))
def contiguous(shape,strides):
 if 0 in shape:return True
 size=1
 for n,s in zip(reversed(shape),reversed(strides)):
  if n!=1:
   if s!=size:return False
   size*=n
 return True
def create(w,native,spec):
 raw=bytes.fromhex(spec["physical_hex"]);words=[spec["dtype"],len(spec["shape"]),spec["offset"],len(raw)//WIDTH[spec["dtype"]],*spec["shape"],*spec["strides"]]
 geo=struct.pack("<%dQ"%len(words),*words)
 return native.run([(147,1,1,w.Payload(geo),len(geo),w.Payload(raw),len(raw),0)])[0]["value"]
def audit(native):
 r=native.run([(53,)])[0];need(r["value"]==1 and r["payload"]==b"","whole original Owner audit53")
def readonly_owner_equal(after,before):
 need(set(after)==set(before)=={"pointer","length","bytes","live"},"complete frozen Owner transport schema")
 return all(after[k]==before[k]for k in("length","bytes","live"))
def query(state,native,handle):
 before=native.owner();row=native.run([(147,1,2,handle)])[0]
 need(readonly_owner_equal(native.owner(),before),"query preserves entire physical Owner")
 need(row["value"]==handle and len(row["payload"])>=112 and len(row["payload"])%8==0,"query public handle and payload")
 qs=struct.unpack("<%dQ"%(len(row["payload"])//8),row["payload"]);rank=qs[2]
 need(qs[0]==1 and 0<=rank<=64 and len(qs)==14+2*rank,"complete versioned query extent")
 shape=list(qs[14:14+rank]);strides=list(qs[14+rank:])
 mem=state["ctx"]["Memory"](before["bytes"]);node=mem.node(handle)
 need((node[0],node[1],node[27],node[28],node[4],node[51],node[83],node[72])==
      (rank,qs[3],qs[6],qs[7],qs[9],qs[10],qs[11],qs[1]),"all query identity fields equal actual 672B descriptor")
 storage=mem.row(2,node[27]);version=mem.row(3,node[28]);width=WIDTH[qs[1]]
 need((node[29],storage[3],version[2])==(qs[4]*width,qs[5]*width,qs[8]),"actual Storage extent/offset/Version value")
 need(storage[5]>0 and storage[7]==0,"actual Storage strong references and ordinary byte offset domain")
 start=mem.start+storage[2];end=start+storage[3]
 need(mem.start<=start<=end<=len(mem.raw),"whole actual physical Storage bounds")
 physical=mem.raw[start:end]
 if rank<=4:
  need(shape==list(node[12:12+rank]) and strides==list(node[16:16+rank]) and qs[12:14]==(0,0),"legacy inline geometry preserved")
 else:
  grow=mem.row(6,qs[12]);gs=mem.row(2,grow[2]);idx=mem.row(1,handle)[6];inc=node[40]
  need(tuple(node[12:20])==(5931051888428469041,qs[12],qs[13],idx,inc,rank,0,0),"complete tagged descriptor geometry")
  need(grow[3:8]==(1,4,idx,inc,64+16*rank) and qs[13]==64+16*rank,"geometry internal hold variant reverse association")
  need(gs[3]==qs[13] and gs[5]==1 and gs[6]==1 and gs[7]==0 and grow[2]!=node[27],"unique independent geometry Storage")
  gs_start=mem.start+gs[2];gs_end=gs_start+gs[3];need(mem.start<=gs_start<=gs_end<=len(mem.raw),"actual full geometry Storage extent")
  gv=struct.unpack("<%dQ"%(gs[3]//8),mem.raw[gs_start:gs_end])
  need(gv[:8]==(5931051888428470065,1,rank,idx,inc,node[1],gs[3],0) and tuple(shape+strides)==gv[8:],"complete geometry header and every owned shape/stride")
 return dict(query=qs,shape=shape,strides=strides,node=node,physical=physical,storage=storage,version=version)
def observe(state,native,handle,expected,label):
 data=query(state,native,handle);qs=data["query"];node=data["node"];physical=data["physical"];width=WIDTH[qs[1]]
 before=native.owner();r=native.run([(147,1,3,handle)])[0];need(readonly_owner_equal(native.owner(),before),"logical read preserves entire Owner")
 need(r["value"]==handle and len(r["payload"])==qs[3]*width,"all native logical bytes")
 pieces=[]
 for ix in itertools.product(*(range(n)for n in data["shape"])):
  off=(qs[4]+sum(i*s for i,s in zip(ix,data["strides"])))*width
  need(0<=off<=len(physical)-width,"independent actual physical logical address")
  pieces.append(physical[off:off+width])
 logical=b"".join(pieces);need(logical==r["payload"],"whole physical-versus-native logical raw bytes")
 actual=dict(shape=data["shape"],strides=data["strides"],numel=qs[3],storage_offset=qs[4],storage_byte_offset=qs[4]*width,
  storage_bytes=len(physical),version=qs[8],dtype=DTYPE[qs[1]],requires_grad=int(node[4]),is_leaf=node[5]==0,
  is_view=bool(node[51]),base_is_none=node[83]==0,physical_hex=physical.hex(),logical_hex=logical.hex(),
  gradient_is_none=node[48]==0 and node[49]==0)
 exact(actual,expected,label)
 return dict(snapshot=actual,public_handle=handle,storage_handle=qs[6],version_handle=qs[7],geometry_hold=qs[12],geometry_bytes=qs[13])

def execute(state,native,row):
 ctx=state["ctx"];i=row["spec"]["index"];baseline=ctx["life"].counts(native.owner(),ctx["Memory"]);first=native.frames+1
 native.phase="case-%04d-create"%i;x=create(ctx["wire"],native,row["spec"]);need(x>0,"actual public Tensor")
 audit(native);base=observe(state,native,x,row["before"],"input");answers=[];copies=[]
 for e in row["observations"]:
  native.phase="case-%04d-query-%d"%(i,e["repetition"]);before=native.owner();d=query(state,native,x);q=d["query"];n=d["node"]
  actual=dict(rank=q[2],sizes=d["shape"],strides=d["strides"],numel=q[3],storage_offset=q[4],dtype=DTYPE[q[1]],requires_grad=bool(q[9]),is_leaf=n[5]==0,is_view=bool(q[10]),base_is_none=q[11]==0,contiguous=contiguous(d["shape"],d["strides"]))
  exact(actual,e["query"],"frozen query");after=observe(state,native,x,e["after"],"query input")
  need(readonly_owner_equal(native.owner(),before) and after==base,"whole Owner and identities unchanged by queries")
  answers.append(dict(repetition=e["repetition"],query=actual,after=after))
 for e in row["copies"]:
  native.phase="case-%04d-copy-%d"%(i,e["repetition"]);y=native.run([(147,1,4,x)])[0]["value"];audit(native)
  out=observe(state,native,y,e["output"],"fresh C copy")
  relations=dict(same_tensor=y==x,same_storage=out["storage_handle"]==base["storage_handle"],is_set_to=out["storage_handle"]==base["storage_handle"] and all(out["snapshot"][k]==base["snapshot"][k]for k in("storage_offset","shape","strides")))
  exact(relations,e["relations"],"copy identities")
  need(y!=x and out["version_handle"]!=base["version_handle"],"independent Tensor/Version")
  if row["spec"]["rank"]>4:need(out["geometry_hold"]!=base["geometry_hold"],"independent geometry")
  input_after=observe(state,native,x,e["input_after_copy"],"input after copy");need(input_after==base,"input identities")
  native.phase="case-%04d-release-copy-%d"%(i,e["repetition"]);native.run([(147,1,5,y)]);audit(native);native.error([(147,1,2,y)],1)
  input_release=observe(state,native,x,e["input_after_release"],"input after release")
  need(input_release==base and e["released_python_tensor"] is True,"release preserves original")
  copies.append(dict(repetition=e["repetition"],output=out,relations=relations,input_after_copy=input_after,input_after_release=input_release))
 native.phase="case-%04d-release-input"%i;native.run([(147,1,5,x)]);audit(native);native.error([(147,1,2,x)],1)
 terminal=ctx["life"].counts(native.owner(),ctx["Memory"]);ctx["life"].assert_results(baseline,terminal,0)
 return dict(index=i,family=row["spec"]["family"],dtype=row["spec"]["dtype"],rank=row["spec"]["rank"],first_frame=first,last_frame=native.frames,before=base,observations=answers,copies=copies,terminal_counts=terminal)

def main(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated pure transport interpreter")
 need(sha(Path(__file__).read_bytes())==a.expected_self_sha256,"whole pinned diagnostic")
 baseline_owner=dict(pointer=1,length=1,bytes=b"a",live=1)
 need(readonly_owner_equal(dict(baseline_owner,pointer=2),baseline_owner),"successful transaction may relocate the whole unchanged Owner")
 for key,value in(("bytes",b"b"),("length",2),("live",0)):
  need(not readonly_owner_equal(dict(baseline_owner,**{key:value}),baseline_owner),"every physical Owner byte/extent/liveness mutation remains rejected")
 a.output.mkdir(parents=True,exist_ok=False);native=None;owners=None;results=[];stage="admission";started=time.monotonic()
 support=load(T/"tensor_memory_format_clone_qualification_1317_v1/support.py","rankn_original_transport_support","592a0d06c87848aee2da4f5b78a9f7cd8dd2e59c03a7de5538779c0712e9fcc2")
 try:
  read=support.read;read(S/"source-contract.json",CONTRACT);p=support.load(S/"project.py","rankn_actual_project",PROJECT)
  proof=p.verify_source(read(S/"aggregate.hepta",SOURCE));dump(a.output/"source-proof.json",proof)
  read(D/"cold/heptatorch",IMAGE);build=json.loads(read(D/"cold/build.json",BUILD))
  ar=read(D/"actual-authority-raw-v1.json",AUTHORITY);authority=json.loads(ar)
  with(a.output/"actual-cold-authority-copy.json").open("xb")as f:f.write(ar)
  terminal=support.unpack_tool(authority["status"])
  need(terminal["job_id"]=="1a268369b3f-10ced-b8f1"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"] is terminal["output_durable"] is terminal["terminal_publication_confirmed"] is True and terminal["timed_out"] is terminal["cancelled"] is False,"actual own cold success")
  read(REFERENCE/"report.json","649dbafbd3b3331fb5097c7b7c10db8b3e43712861c171908d76f24e825bc46a")
  allrows=[json.loads(x)for x in read(REFERENCE/"observations.jsonl",OBS).splitlines()];need(len(allrows)==1998,"complete frozen reference")
  selected=[]
  for dtype in WIDTH:
   for rank in(0,4,5,64):
    matches=[r for r in allrows if r["spec"]["dtype"]==dtype and r["spec"]["rank"]==rank]
    need(matches,"frozen diagnostic sample exists");selected.append(matches[0])
  need(len({r["spec"]["index"]for r in selected})==24,"exact24 original cases")
  dump(a.output/"selection.json",[r["spec"]for r in selected])
  state=support.helpers();q,ctx=state["q"],state["ctx"];owners=q.Owners(a.output);Capture=q.capture_session_class(ctx["wire"])
  native=Capture(D/"cold/heptatorch",a.output/"native",owners)
  ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
  with(a.output/"actual.jsonl").open("x")as stream:
   for row in selected:
    stage="case-%d"%row["spec"]["index"];(a.output/"current-case.json").write_text(json.dumps(row,sort_keys=True,indent=2)+"\n")
    result=execute(state,native,row);results.append(result);stream.write(json.dumps(result,sort_keys=True)+"\n");stream.flush()
    print(json.dumps(dict(stage=stage,completed=len(results),total=24)),flush=True)

  native.phase="final-audit";audit(native);native.finish()
  dump(a.output/"owner-manifest.json",dict(files=owners.records,raw_bytes=sum(x["bytes"]for x in owners.records.values()),compressed_bytes=sum(x["compressed_bytes"]for x in owners.records.values())))
  read(S/"aggregate.hepta",SOURCE);read(D/"cold/heptatorch",IMAGE);read(REFERENCE/"observations.jsonl",OBS)
  report=dict(status="PASS_ORIGINAL24_FIRST_ENTRY_DIAGNOSTICS_ONLY",source_sha256=SOURCE,native_sha256=IMAGE,build_sha256=BUILD,reference_sha256=OBS,cases=len(results),frames=native.frames,source_proof=proof,seconds=time.monotonic()-started,native_executed=True,Torch_executed=False,reference_regenerated=False,all1998_qualified=False,all2268_aliases_qualified=False,full_rankn_qualified=False)
  dump(a.output/"report.json",report);print(json.dumps(dict(status=report["status"],cases=len(results),frames=native.frames,report_sha256=sha((a.output/"report.json").read_bytes()))),flush=True)
 except BaseException:
  error=traceback.format_exc();cleanup=[]
  if native is not None:
   try:native.finish()
   except BaseException:cleanup.append(traceback.format_exc())
  dump(a.output/"failure.json",dict(status="FAIL",stage=stage,completed_cases=len(results),traceback=error,cleanup_errors=cleanup,Owner_files={}if owners is None else owners.records,native_executed=native is not None));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);p.add_argument("--expected-self-sha256",required=True);main(p.parse_args())
