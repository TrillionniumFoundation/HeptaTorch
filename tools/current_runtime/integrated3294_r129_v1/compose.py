#!/usr/bin/env python3
"""Apply the complete dead-descriptor scan fix to the exact integrated3293 source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10815061,sha256="e1bc4dc0bb93229d324dd370de67daa4ca50f428d53f6a2ec7e5a8b27215fef1")
OLD="ranknmmad3128_held_plain_input"
NEW="ranknheldplain3232_live_selected"
DELTA=dict(bytes=2744,sha256="b78708f2e2b98e2e932eade7b4041c3603aed111f48d0c60dd4890a9b70730ff")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete source")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"entire stable source");return b
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source producer")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 ir=read(HERE/"source-index.json");index=json.loads(ir)
 need(set(p.name for p in HERE.iterdir())==set(index["files"])|{"source-index.json"},"entire exact producer package")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"entire producer "+n)
 S=module(HERE/"basis-source-checker.py","integrated3294_complete_ssa");C=module(HERE/"basis-call-checker.py","integrated3294_complete_calls")
 raw=read(a.parent);need(pin(raw)==PARENT,"entire combined3293 parent")
 before=S.functions(raw);need(len(before)==3293 and NEW not in before,"exact original function census")
 delta_raw=read(HERE/"live-scan-delta.hepta");need(pin(delta_raw)==DELTA,"whole formally checked standalone guard delta")
 delta=S.functions(delta_raw);need(tuple(delta)==(OLD,NEW) and b"".join(delta.values())==delta_raw,"entire two-function delta")
 admission=json.loads(read(HERE/"standalone-source-admission.json"));old=admission["original_bodies"][OLD].encode()
 need(before[OLD]==old and admission["whole_parent_inverse"] and admission["guard_only_dead_304_zero"] and admission["all_nonzero_304_use_original_selected"],"same whole original scanner and strict guard")
 edit=admission["whole_function_inverses"][OLD];a0=edit["before"].encode();a1=edit["after"].encode()
 need(old.count(a0)==1 and delta[OLD]==old.replace(a0,a1,1) and delta[OLD].replace(a1,a0,1)==old,"entire one-callsite inverse")
 source=raw.replace(old,delta[OLD],1)+delta[NEW];after=S.functions(source)
 need(len(after)==3294 and set(after)==set(before)|{NEW} and {n for n in before if before[n]!=after[n]}=={OLD},"only one new helper and one changed original")
 for n in (OLD,NEW):S.check_function(n,after[n])
 need(S.external(before)==S.external(after),"unchanged whole external implementation set")
 C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 need(source[:-len(delta[NEW])].replace(delta[OLD],old,1)==raw,"every original integrated3293 byte restored")
 for n in ("ranknmmad3128_selected","rankn_previous_valid","gradient_assign","gradient_object_command","partial_command","u1524_rankn_fill_admit","u1524_rankn_fill_lookup","ranknmmad3128_basic","ranknmmad3128_binding"):need(after[n]==before[n],"whole original validation and entry "+n)
 primitive=set()
 def pure(n):
  if n in primitive:return
  need(n in after,"complete guard primitive closure");primitive.add(n);body=after[n]
  need(not re.search(rb"\b(?:buffer\.store|buffer\.copy|buffer\.fill|syscall|memory\.grow)\s*\(",body),"no mutation in live read "+n)
  for c in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body):pure(c.decode())
 pure("dptr");pure("getw")
 need(primitive==set(admission["readonly_guard_primitive_closure"]),"same complete readonly primitive closure")
 need(read(a.parent)==raw and read(HERE/"source-index.json")==ir,"whole parent and index unchanged")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"whole final producer "+n)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.integrated3294.live-scan-source.r129.v1",status="PASS_COMPLETE_SOURCE_ONLY",source=pin(source),parent=PARENT,functions=3294,
  added=[NEW],changed=[OLD],all_other_3292_original_functions_unchanged=True,whole_parent_inverse=True,whole_function_inverse=edit,
  complete_original_scanner=old.decode(),complete_new_guard=delta[NEW].decode(),standalone_guard_source=admission["source"],
  source_index=pin(ir),inputs=index["files"],readonly_guard_primitives={n:pin(after[n]) for n in sorted(primitive)},
  all_nonzero_304_use_complete_original_selected=True,original_error_word_not_cleared=True,
  original_counts_saved_ownership_gc_and_backward_bodies_unchanged=True,
  native_executed=False,numerical_qualification_transferred=False,held_direct_matmul_partial58_not_yet_qualified=True,full_pytorch_rewrite_complete=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
