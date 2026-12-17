#!/usr/bin/env python3
"""Reconstruct the exact frozen combined2806 source from complete parent and delta.
This is a new physical build producer. The complete parent and every old body are
reversible; runtime qualification is not inherited from any prior image.
"""
import argparse,hashlib,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":9195082,"sha256":"2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"}
SOURCE={"bytes":9324076,"sha256":"5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"}
DELTA={"bytes":207792,"sha256":"8efc5f2febb32911cb19d421f3cf42bde00b3eb0a14e5e43d484807787e824a5"}
ADMISSION={"bytes":16336,"sha256":"13b82a870a5562aadfa706bb58f79d658bb32a1cefa6d165707eef1f02808322"}
CHANGED=("cloneview2748_chain_backward","command_argument","leaf_requires_grad","matmul","scalar_previous_typed_from_wire","softmin_protocol_previous_command","typed_descriptor","u1542_rankn_adview_admit")
EXTERNAL={"cg_putw":3,"rng_next":1,"rng_next64":1,"rng_restore":3,"rng_seed":2,"rng_unit32":1,"rng_unit64":1,"round_bf16":1,"round_f16":1}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"ordinary single-link input")
 raw=path.read_bytes();b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==a.st_size,"complete stable bytes")
 if expected is not None:need(pin(raw)==expected,"complete frozen input "+str(path))
 return raw
def parse(raw,count,allow_header):
 text=raw.decode("utf-8");matches=list(re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n',text,re.M))
 need(len(matches)==count,"whole function census")
 names=[m[1] for m in matches];need(len(set(names))==count,"unique complete functions")
 header=text[:matches[0].start()] if allow_header else ""
 need(text==header+"".join(m[0] for m in matches),"entire source envelope, no unparsed bytes")
 return header,names,{m[1]:m[0] for m in matches},{m[1]:0 if not m[2] else len(m[2].split(",")) for m in matches}
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 parent=read(a.parent,PARENT);delta=read(HERE/"complete-delta.hepta",DELTA);basis=read(HERE/"basis-root-source-admission.json",ADMISSION)
 proof=json.loads(basis);need(proof["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and proof["complete_parent_inverse"] and proof["functions"]==2806 and proof["added_functions"]==32 and proof["source"]==SOURCE and {k:proof["parent"][k] for k in PARENT}==PARENT,"complete original root admission")
 header,names,old,oldarity=parse(parent,2774,True);_,dnames,new,_=parse(delta,40,False)
 changed=tuple(sorted(set(dnames)&set(names)));added=[n for n in dnames if n not in old]
 need(changed==CHANGED and len(added)==32 and sorted(proof["changed_originals"])==list(CHANGED),"exact eight changed and32 added functions")
 current=(header+"".join(new.get(n,old[n]) for n in names)+"".join(new[n] for n in added)).encode()
 need(pin(current)==SOURCE,"every reconstructed byte equals exact frozen root2806 source")
 cheader,cnames,functions,arities=parse(current,2806,True)
 need(cheader==header and cnames[:2774]==names and cnames[2774:]==added,"complete original order plus exact added suffix")
 recovered=(header+"".join(old[n] if n in CHANGED else functions[n] for n in cnames[:2774])).encode()
 need(recovered==parent,"entire old2774 source byte-for-byte inverse")
 need(all(functions[n]==old[n] for n in names if n not in CHANGED),"all2766 unchanged functions")
 def external(source,known):
  return {(callee,0 if not values else len(values.split(","))) for values,callee in re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',source) if callee not in known}
 need(external(parent.decode(),old)==external(current.decode(),functions)==set(EXTERNAL.items()),"exact original nine external signatures")
 arities.update(EXTERNAL);edges={}
 for name,body in functions.items():
  edges[name]=set()
  for values,callee in re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',body):
   need(callee in arities and (0 if not values else len(values.split(",")))==arities[callee],"complete call arity "+name+" -> "+callee)
   if callee in functions:edges[name].add(callee)
 active=set();done=set()
 def visit(name):
  need(name not in active,"complete call graph acyclic "+name)
  if name in done:return
  active.add(name)
  for child in sorted(edges[name]):visit(child)
  active.remove(name);done.add(name)
 for name in functions:visit(name)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(current)
 report=dict(schema="heptatorch.combined2806.exact-delta-whole-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=SOURCE,functions=2806,parent_functions=2774,complete_parent_inverse=True,changed_originals=list(CHANGED),added_functions=32,unchanged_original_functions=2766,whole_changed_bodies={n:dict(before=pin(old[n].encode()),after=pin(functions[n].encode())) for n in CHANGED},complete_added_bodies={n:pin(functions[n].encode()) for n in added},complete_call_graph_acyclic=True,all_native_call_arities_valid=True,exact_original_external_call_signatures=EXTERNAL,inputs={str(a.parent):PARENT,str(HERE/"complete-delta.hepta"):DELTA,str(HERE/"basis-root-source-admission.json"):ADMISSION},root_admission=ADMISSION,native_built=False,native_executed=False,prior_runtime_qualification_transferred=False)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","parent","source","functions","complete_parent_inverse")},sort_keys=True))
if __name__=="__main__":main()
