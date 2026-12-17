#!/usr/bin/env python3
"""Compose shared rank-N gradient bindings with a complete stable binding census."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10646589,sha256="e029d44c9d47b3ffdf9e6471c8c37b2da8b1483c16fba146d0e60aaf7b05c7bd")
NEW=("ranknshared3230_binding_count","ranknshared3230_census","ranknshared3230_audit_load","ranknshared3230_audit_store","ranknshared3230_assign_finish","ranknshared3230_previous_gradient_assign")
CHANGED=("ranknmmad3128_basic","ranknmmad3128_binding","rankngrad3227_assign_plain","gradient_assign","ua2019_dtype_original_gradient_audit","gradient_object_command")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole source")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def replace(body,before,after):
 need(body.count(before)==1,"unique whole-body change")
 result=body.replace(before,after,1);need(result.replace(after,before,1)==body,"complete body inverse");return result
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated composer")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"complete producer file census")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"complete producer "+n)
 S=module(HERE/"basis-source-checker.py","shared_complete_ssa");C=module(HERE/"basis-call-checker.py","shared_complete_calls")
 raw=read(a.parent);need(pin(raw)==PARENT,"exact selected 3230 native source")
 before=S.functions(raw);need(len(before)==3230 and not set(NEW)&set(before),"complete original function inventory")
 contracts=json.loads(read(HERE/"basis-binding-contracts.json"))
 for name,body in contracts.items():need(before[name]==body.encode(),"complete pinned prior contract "+name)
 kernel_raw=read(HERE/"kernels.hepta");authored=S.functions(kernel_raw)
 need(tuple(authored)==(*NEW[:5],"gradient_assign") and b"".join(authored.values())==kernel_raw,"only full authored native functions")
 changed={}
 changed["ranknmmad3128_basic"]=replace(before["ranknmmad3128_basic"],
  b'  v248:u64 = const() {"value":1}\n  v249:bool = compare.le(v247,v248)',
  b'  shared_four:u64 = const() {"value":4}\n  shared_high:bool = compare.gt(v5,shared_four)\n  shared_limit:u64 = const() {"value":4294967295}\n  shared_one:u64 = const() {"value":1}\n  v248:u64 = select(shared_high,shared_limit,shared_one)\n  v249:bool = compare.le(v247,v248)')
 changed["ranknmmad3128_binding"]=replace(before["ranknmmad3128_binding"],
  b'  a36:bool = compare.eq(a34,a35)',b'  a36:bool = compare.ge(a34,a35)')
 plain=replace(before["rankngrad3227_assign_plain"],
  b'  no_bindings:u64 = const() {"value":0}\n  unbound:bool = compare.eq(count,no_bindings)\n  branch unbound retain(us,ul,ug,up,ugp) unsupported(us)',
  b'  shared_maximum:u64 = const() {"value":4294967295}\n  shared_available:bool = compare.lt(count,shared_maximum)\n  branch shared_available retain(us,ul,ug,up,ugp) capacity_error(us)')
 plain=replace(plain,b'block corrupt(ks:mutbuf)',
  b'block capacity_error(os:mutbuf)\n  overflow_code:u64 = const() {"value":8}\n  overflow:u64 = call(os,overflow_code) {"function":"terror"}\n  ret(overflow)\nblock corrupt(ks:mutbuf)')
 changed["rankngrad3227_assign_plain"]=plain
 changed["gradient_assign"]=authored["gradient_assign"]
 audit=replace(before["ua2019_dtype_original_gradient_audit"],
  b'v342:u64 = call(v330,v338,v341) {"function":"putw"}',
  b'v342:u64 = call(v330,v338,v341) {"function":"ranknshared3230_audit_store"}')
 audit=replace(audit,b'v392:u64 = call(v379,v391) {"function":"getw"}',
  b'v392:u64 = call(v379,v391) {"function":"ranknshared3230_audit_load"}')
 changed["ua2019_dtype_original_gradient_audit"]=audit
 changed["gradient_object_command"]=replace(before["gradient_object_command"],
  b"block b18(v242:readbuf,v243:mutbuf,v244:mutbuf,v246:u64,v247:u64,v250:u64,v253:u64,v254:u64)\n  v268:u64 = call(v244,v253,v254) {\"function\":\"gradient_assign\"}\n  jump b29(v242,v243,v244,v246,v247,v250,v268)\n",
  b"block b18(v242:readbuf,v243:mutbuf,v244:mutbuf,v246:u64,v247:u64,v250:u64,v253:u64,v254:u64)\n  shared_pointer:u64 = call(v244,v253) {\"function\":\"dptr\"}\n  shared_rank:u64 = call(v244,shared_pointer) {\"function\":\"getw\"}\n  shared_four:u64 = const() {\"value\":4}\n  shared_high:bool = compare.gt(shared_rank,shared_four)\n  branch shared_high shared_leaf(v242,v243,v244,v246,v247,v250,v253,v254) shared_previous(v242,v243,v244,v246,v247,v250,v253,v254)\nblock shared_leaf(sr:readbuf,so:mutbuf,ss:mutbuf,at:u64,opcode:u64,boundary:u64,node:u64,gradient:u64)\n  leaf_valid:u64 = call(ss,node) {\"function\":\"ranknmmad3128_leaf\"}\n  leaf_one:u64 = const() {\"value\":1}\n  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)\n  branch leaf_ok shared_finish(sr,so,ss,at,opcode,boundary,node,gradient) shared_previous(sr,so,ss,at,opcode,boundary,node,gradient)\nblock shared_finish(fr:readbuf,fo:mutbuf,fs:mutbuf,fat:u64,fopcode:u64,fboundary:u64,fnode:u64,fgradient:u64)\n  shared_result:u64 = call(fs,fnode,fgradient,fboundary) {\"function\":\"ranknshared3230_assign_finish\"}\n  jump b32(fr,fo,fs,fat,fopcode,shared_result)\nblock shared_previous(pr:readbuf,po:mutbuf,ps:mutbuf,pat:u64,popcode:u64,pboundary:u64,pnode:u64,pgradient:u64)\n  v268:u64 = call(ps,pnode,pgradient) {\"function\":\"gradient_assign\"}\n  jump b29(pr,po,ps,pat,popcode,pboundary,v268)\n")
 previous=replace(before["gradient_assign"],b"fn gradient_assign(",b"fn ranknshared3230_previous_gradient_assign(")
 suffix=b"".join(authored[n] for n in NEW[:5])+previous
 source=raw
 for name,body in changed.items():source=replace(source,before[name],body)
 source+=suffix;after=S.functions(source)
 need(len(after)==3236 and set(after)==set(before)|set(NEW),"only six new native functions")
 need({n for n in before if before[n]!=after[n]}==set(CHANGED),"exact six changed original functions")
 for name in (*NEW,*CHANGED):S.check_function(name,after[name])
 need(S.external(before)==S.external(after),"no new external implementation")
 C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 restored=source[:-len(suffix)]
 for name,body in reversed(list(changed.items())):restored=replace(restored,body,before[name])
 need(restored==raw,"entire original 3230 source inverse")
 closure=set()
 def readonly(name):
  if name in closure:return
  need(name in after,"complete pure-read call closure");closure.add(name);body=after[name]
  need(not re.search(rb'\b(?:buffer\.store|buffer\.copy|buffer\.fill|syscall|memory\.grow)\s*\(',body),"no mutation in stable census closure "+name)
  for callee in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body):readonly(callee.decode())
 readonly("ranknshared3230_binding_count");readonly("ranknshared3230_census")
 need(read(a.parent)==raw and read(HERE/"source-index.json")==index_raw,"whole parent and index unchanged")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"whole producer final "+n)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.rankn-shared-gradient.source.r128.v2",status="PASS_COMPLETE_SOURCE_ONLY",
  parent=PARENT,source=pin(source),functions=3236,added=list(NEW),changed=list(CHANGED),whole_parent_inverse=True,
  all_other_3224_original_functions_unchanged=True,post_assignment_census_after_original_finish_command=True,lowrank_basic_limit_unchanged=True,
  original_private_gradient_retain_unbind_release_bodies_unchanged=True,original_scratch_zero_requirement_unchanged=True,
  stable_census_readonly_closure={n:pin(after[n]) for n in sorted(closure)},original_contracts=contracts,
  source_index=pin(index_raw),inputs=index["files"],native_executed=False,full_pytorch_rewrite_complete=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","parent","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
