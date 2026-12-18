#!/usr/bin/env python3
"""Join private gradient versions with the exact ScalarType diagnostic Owner source."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10890086,sha256="bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548")
COMMON=dict(bytes=10883846,sha256="8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c")
COMPONENT=dict(bytes=10924560,sha256="b410c9d5de9bdde432c2d9eb7d8b3fa06ffea951349f2758c8782635814ca249")
HELPER="scalartypereply3323_valid_size"
HELPER_PIN=dict(bytes=6240,sha256="d71ce674b700c8ffa60c04692d6e96f5139fee2b414c8c66b6048990f3487941")
CHANGED={"ranknf64partial_apply","ranknf64partial_execute","ranknf64partial_matmul","ranknf64partial_unary"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"whole ordinary input")
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable input");return raw
def save(p,q):
 with p.open("x") as f:f.write(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(name):
 p=HERE/name;s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def replace(raw,old,new):
 need(raw.count(old)==1,"one entire replacement context");out=raw.replace(old,new,1)
 need(out.count(new)==1 and out.replace(new,old,1)==raw,"complete replacement byte inverse");return out
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete join")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 ir=read(HERE/"source-index.json");idx=json.loads(ir)
 need(set(x.name for x in HERE.iterdir())==set(idx["files"])|{"source-index.json"},"complete source package census")
 for n,w in idx["files"].items():
  raw=read(HERE/n);need(pin(raw)==w,"entire source dependency: "+n)
  if n.endswith(".py"):ast.parse(raw)
 S=module("basis-source-checker.py");C=module("basis-call-checker.py")
 parent=read(a.parent);need(pin(parent)==PARENT,"whole current3324 parent")
 current=S.functions(parent);need(len(current)==3324 and HELPER in current,"current complete function population")
 helper=current[HELPER];need(pin(helper)==HELPER_PIN and parent.endswith(helper),"exact appended read-only diagnostic helper")
 common=parent[:-len(helper)];need(pin(common)==COMMON and common+helper==parent,"whole exact common3323 reconstruction")
 old=S.functions(common);need(len(old)==3323 and HELPER not in old,"exact independent common functions")
 delta_raw=read(HERE/"component-delta.hepta");delta=S.functions(delta_raw);need(b"".join(delta.values())==delta_raw,"every delta byte belongs to a complete function")
 inv_raw=read(HERE/"component-inverse.json");inv=json.loads(inv_raw)
 report_raw=read(HERE/"component-admission.json");report=json.loads(report_raw)
 need(inv["parent"]==COMMON and inv["source"]==COMPONENT and inv["restored_parent"]==COMMON and inv["complete_parent_inverse"],"exact complete component inverse identities")
 need(report["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and report["parent"]==COMMON and report["source"]==COMPONENT
      and report["functions"]==3334 and report["whole_delta"]==pin(delta_raw) and report["whole_parent_inverse"]==pin(inv_raw),"exact independent source admission")
 need(report["original_public_suffix_allocator_and_admission_unchanged"] and report["private_allocator_checks_complete_unbound_gradients"] and report["Saved_and_Owner_primitives_unchanged"],"private allocator source policy")
 need(set(inv["replacements"])==set(report["changed"])==CHANGED,"only four private changes")
 added=inv["append_order"];need(len(added)==11 and added==report["added"] and len(set(added))==11 and not set(added)&set(current),"exact eleven new private helpers")
 need(set(delta)==CHANGED|set(added),"complete delta population")
 component=common
 for name in sorted(CHANGED):
  r=inv["replacements"][name];before=r["original"].encode();after=r["replacement"].encode()
  need(old[name]==current[name]==before and delta[name]==after,"whole component/current replacement body match: "+name)
  need(pin(before)==r["original_identity"] and pin(after)==r["replacement_identity"],"whole function identities")
  at=r["original_offset"];need(common[at:at+len(before)]==before,"original whole-body position")
  component=replace(component,before,after)
 suffix=b"".join(delta[n] for n in added);need(pin(suffix)==inv["appended"],"whole appended component")
 component+=suffix;need(pin(component)==COMPONENT,"every independent3334 component source byte reproduced")
 restored=component[:-len(suffix)]
 for name in reversed(sorted(CHANGED)):
  r=inv["replacements"][name];restored=replace(restored,r["replacement"].encode(),r["original"].encode())
 need(restored==common,"entire independent3323 predecessor inverse")
 source=component+helper;after=S.functions(source)
 need(len(after)==3335 and set(after)==set(current)|set(added),"complete joined function inventory")
 need(all(after[n]==body for n,body in current.items() if n not in CHANGED),"all 3320 unrelated current functions unchanged")
 need(source[:-len(helper)]==component and restored+helper==parent,"both complete parent inverses")
 for name,want in report["protected_function_pins"].items():need(pin(after[name])==want and after[name]==current[name],"protected original behavior: "+name)
 need(after[HELPER]==helper,"exact diagnostic helper preserved")
 for name,body in after.items():S.check_function(name,body)
 external=C.check_calls({n:b.decode() for n,b in current.items()},{n:b.decode() for n,b in after.items()})
 need(S.external(current)==S.external(after),"unchanged complete external dependencies")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"component3334.hepta").write_bytes(component)
 need(read(a.parent)==parent and read(HERE/"source-index.json")==ir,"whole parent/index unchanged")
 for n,w in idx["files"].items():need(pin(read(HERE/n))==w,"whole final dependency: "+n)
 result=dict(schema="heptatorch.joint3335.private-version-and-type-reply.source.r136.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent=PARENT,common=COMMON,component=COMPONENT,source=pin(source),functions=3335,changed=sorted(CHANGED),added=added,
  whole_parent_inverse=True,whole_component_parent_inverse=True,whole_component_reproduced=True,
  all3320_unrelated_current_functions_unchanged=True,all3335_function_SSA_checked=True,complete_call_arities_and_DAG_checked=True,
  protected_function_pins=report["protected_function_pins"],diagnostic_helper=HELPER_PIN,
  diagnostic_reply_source_unchanged=True,original_public_dispatch_and_ordinary57_unchanged=True,
  original_saved_checks_and_math_kernels_unchanged=True,source_index=pin(ir),source_inputs=idx,
  component_source_admission=pin(report_raw),component_inverse=pin(inv_raw),external_calls=external,
  all_inputs_unchanged=True,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(a.output/"report.json",result);print(json.dumps({k:result[k] for k in ("status","source","functions","changed","added")}),flush=True)
if __name__=="__main__":main()
