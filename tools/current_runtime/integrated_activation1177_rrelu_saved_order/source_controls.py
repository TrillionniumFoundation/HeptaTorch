#!/usr/bin/env python3
"""Semantic controls execute real HIA allocation, getters and unchanged Saved audits."""
import importlib.util,json,lzma,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def refused(fn):
 try:fn()
 except (ValueError,AssertionError,KeyError,IndexError,TypeError) as e:return dict(type=type(e).__name__,message=str(e))
 return None
def semantic(p,m,candidate,output):
 output.mkdir();frames=m.transcript();before=m.owner(frames[17][0],"before")
 e=m.make_engine(candidate,before,frames[17][1],output);rep=m.run_entry(e,frames[17][1]);p.need(m.status(rep)==0,"forward status")
 output_handle=m.value(rep);node=e["run"]("public_node",[1,output_handle],None);p.need(node!=0,"live output")
 def word(n,offset):
  address=e["run"]("dptr",[1,n],None);return e["run"]("getw",[1,address+offset],None)
 p.need(word(node,0)==0 and word(node,8)==1 and word(node,32)==1 and word(node,40)==81 and word(node,576)==0,"exact original scalar output metadata")
 original_input=struct.unpack_from("<Q",frames[17][1],48)[0];input_node=e["run"]("public_node",[1,original_input],None)
 numerical=bytearray(frames[19][1]);struct.pack_into("<Q",numerical,40,output_handle)
 p.need(m.run_entry(e,bytes(numerical))==frames[19][2],"entire original output bit pattern and response")
 p.need(m.run_entry(e,frames[20][1])==frames[20][2],"entire original inference RNG state")
 audit=m.command_like(frames[14][1],53)
 p.need(m.status(m.run_entry(e,audit))==0,"whole actual audit after forward")
 result=[]
 for mode in (0,1):
  req=m.command_like(frames[22][1],107,output_handle,mode);saved=m.run_entry(e,req);p.need(m.status(saved)==0,"real Saved getter")
  handle=m.value(saved);n=e["run"]("public_node",[1,handle],None);p.need(n!=0,"live actual Saved Tensor")
  p.need(word(n,0)==0 and word(n,8)==1 and word(n,576)==0 and word(n,32)==(1 if mode==0 else 0),"original Saved shape/dtype/gradient metadata")
  p.need(0<word(n,320)<word(node,320),"unchanged strict predecessor generation invariant")
  if mode==0:p.need(n==input_node and word(n,216)==word(input_node,216) and word(n,224)==word(input_node,224),"same original Saved input Storage/Version")
  else:p.need(n!=node and n!=input_node,"independent private noise Tensor")
  p.need(m.status(m.run_entry(e,audit))==0,"whole actual audit after each getter")
  result.append(dict(mode=mode,private_node=n,generation=word(n,320)))
 return dict(status="PASS_ACTUAL_HIA_SEMANTIC_MODEL",output_node=node,output_generation=word(node,320),saved=result,engine=m.engine_record(e),native_executed=False)
def check(p,parent,candidate,output):
 output.mkdir(parents=True,exist_ok=False);m=load(HERE/"model.py","rrelu_order_control_model")
 positive=semantic(p,m,candidate,output/"positive");old,new=p.patch()
 sites=[
 ("old-output-before-noise",None,None),
 ("noise-requires-gradient",b'call(as_,rank,shape,allocate_zero) {"function":"tnew"}',b'call(as_,rank,shape,requires) {"function":"tnew"}'),
 ("output-stops-gradient",b'call(ns,nrank,nshape,nrequires) {"function":"tnew"}',b'call(ns,nrank,nshape,output_zero) {"function":"tnew"}'),
 ("swapped-saved-input-and-noise",b'call(ss,sy,graph_operation,sx,sb) {"function":"record"}',b'call(ss,sy,graph_operation,sb,sx) {"function":"record"}'),
 ("input-replaces-noise",b'call(ss,sy,graph_operation,sx,sb) {"function":"record"}',b'call(ss,sy,graph_operation,sx,sx) {"function":"record"}'),
 ("first-creation-success-rejected",b'compare.eq(saved_noise,allocate_zero)',b'compare.ne(saved_noise,allocate_zero)'),
 ("second-creation-success-rejected",b'compare.eq(output,output_zero)',b'compare.ne(output,output_zero)'),
 ("output-and-noise-exchanged",b'prepare(ns,nx,np,nm,ng,nrequires,ncount,output,nnoise)',b'prepare(ns,nx,np,nm,ng,nrequires,ncount,nnoise,output)')]
 rows=[];seen=set()
 for index,(label,a,b) in enumerate(sites):
  if a is None:raw=parent
  else:
   p.need(new.count(a)==1 and a!=b,"one complete semantic source site");raw=candidate.replace(new,new.replace(a,b,1),1)
  p.need(raw!=candidate and p.sha(raw) not in seen,"unique complete changed source");seen.add(p.sha(raw))
  inverse=refused(lambda:p.recover_parent(raw));projection=refused(lambda:p.verify_parent(parent,raw))
  semantic_refusal=refused(lambda:semantic(p,m,raw,output/("%02d-semantic"%index)))
  p.need(inverse is not None and projection is not None and semantic_refusal is not None,"all source and real-HIA semantic gates reject "+label)
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0);p.need(lzma.decompress(packed)==raw,"complete changed source roundtrip")
  path=output/("%02d-source.xz"%index);path.write_bytes(packed)
  rows.append(dict(label=label,source_sha256=p.sha(raw),bytes=len(raw),archive_sha256=p.sha(packed),inverse_refusal=inverse,projection_refusal=projection,semantic_refusal=semantic_refusal))
 p.need(len(rows)==8,"all original eight declared semantic controls")
 result=dict(status="PASS_RRELU_ORDER_SOURCE_AND_SEMANTIC_CONTROLS_ONLY",candidate_source_sha256=p.SOURCE,controls=8,production_refusals=16,semantic_refusals=8,positive=positive,rows=rows,native_executed=False,compiler_executed=False)
 save(output/"report.json",result);return result
