#!/usr/bin/env python3
"""Compose the complete shared3236, detach3232 and native3268 HIA components."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE_KEYS=("base3227","detach3232","formal3216","native3268","shared3236")
BRIDGES=("partial_command","u1524_rankn_fill_admit","u1524_rankn_fill_lookup")
ROUTERS=("command_argument","int64mm2962_publish")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete source")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable source")
 return raw
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def rename(body,old,new):
 a=("fn "+old+"(").encode();b=("fn "+new+"(").encode()
 need(body.count(a)==1 and b not in body,"only complete function name changes")
 out=body.replace(a,b,1);need(out.replace(b,a,1)==body,"entire renamed function inverse");return out
def replace(source,before,after):
 need(source.count(before)==1,"unique complete source replacement")
 out=source.replace(before,after,1);need(out.replace(after,before,1)==source,"complete replacement inverse");return out
def calls(body):return set(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body))
def differences(a,b):
 return [n for n in b if n not in a],[n for n in a if n in b and a[n]!=b[n]],[n for n in a if n not in b]
def whole_header(raw,bodies):
 at=raw.find(b"fn ");need(at>=0,"complete source header")
 header=raw[:at];need(header+b"".join(bodies.values())==raw,"entire source parsed without hidden bytes")
 return header
def inverse_component(raw_parent,parent,raw_candidate,candidate):
 added,changed,removed=differences(parent,candidate);need(not removed,"component removes no original function")
 need(whole_header(raw_parent,parent)==whole_header(raw_candidate,candidate),"all original component header bytes")
 recovered=raw_candidate;placements=[]
 for n in reversed(added):
  body=candidate[n];need(recovered.count(body)==1,"one whole new function at its recorded position")
  at=recovered.index(body);reduced=recovered[:at]+recovered[at+len(body):]
  need(reduced[:at]+body+reduced[at:]==recovered,"entire function insertion inverse")
  placements.append((at,body));recovered=reduced
 for n in reversed(changed):recovered=replace(recovered,candidate[n],parent[n])
 need(recovered==raw_parent,"all original component bytes and relative function order recovered")
 forward=raw_parent
 for n in changed:forward=replace(forward,parent[n],candidate[n])
 for at,body in reversed(placements):forward=forward[:at]+body+forward[at:]
 need(forward==raw_candidate,"entire candidate reconstructed with exact inserted-function positions")
 return added,changed
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source composer")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("parent","common","native-base","native-candidate","detach-candidate","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(set(p.name for p in HERE.iterdir())==set(index["files"])|{"source-index.json"},"whole producer package census")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"whole producer "+n)
 S=module(HERE/"basis-source-checker.py","integrated3293_complete_ssa")
 C=module(HERE/"basis-call-checker.py","integrated3293_complete_calls")
 audit=json.loads(read(HERE/"component-audit.json"));mapping=json.loads(read(HERE/"native-map.json"))
 paths=dict(base3227=a.common,detach3232=a.detach_candidate,formal3216=a.native_base,native3268=a.native_candidate,shared3236=a.parent)
 raw={k:read(paths[k]) for k in SOURCE_KEYS};f={k:S.functions(raw[k]) for k in SOURCE_KEYS}
 for key in SOURCE_KEYS:
  want=audit["sources"][key];need(pin(raw[key])=={k:want[k] for k in ("bytes","sha256")} and len(f[key])==want["functions"],"complete pinned "+key)
 expected_pairs=(("3227_vs3216","formal3216","base3227"),("3232_vs3227","base3227","detach3232"),("3236_vs3227","base3227","shared3236"),("3268_vs3216","formal3216","native3268"))
 for label,parent,child in expected_pairs:
  added,changed=inverse_component(raw[parent],f[parent],raw[child],f[child]);w=audit["comparisons"][label]
  need(added==w["added"] and set(changed)==set(w["changed"]) and w["removed"]==[],"whole audited component difference "+label)
 native_raw=read(HERE/"native-current-delta.hepta");native=S.functions(native_raw)
 original_raw=read(HERE/"native-originals.hepta");originals=S.functions(original_raw)
 detach_raw=read(HERE/"detach-delta.hepta");detach=S.functions(detach_raw)
 need(b"".join(native.values())==native_raw and b"".join(originals.values())==original_raw and b"".join(detach.values())==detach_raw,"no hidden partial function bytes")
 need(pin(native_raw)=={k:mapping["current_delta"][k] for k in ("bytes","sha256")} and pin(original_raw)=={k:mapping["changed_originals"][k] for k in ("bytes","sha256")},"entire formal native delta and originals")
 nadded=[x["name"] for x in mapping["functions"] if x["kind"]=="added"]
 nchanged=[x["name"] for x in mapping["functions"] if x["kind"]=="changed"]
 need(len(nadded)==52 and len(nchanged)==13 and set(native)==set(nadded)|set(nchanged) and set(originals)==set(nchanged),"formal native 52 plus 13 census")
 for row in mapping["functions"]:
  n=row["name"];need(native[n]==f["native3268"][n] and pin(native[n])=={k:row["current"][k] for k in ("bytes","sha256")},"entire native candidate body "+n)
  if row["kind"]=="changed":need(originals[n]==f["formal3216"][n] and pin(originals[n])=={k:row["original"][k] for k in ("bytes","sha256")},"entire native original body "+n)
 rebuild=raw["formal3216"]
 for n in nchanged:rebuild=replace(rebuild,originals[n],native[n])
 rebuild+=b"".join(native[n] for n in mapping["append_order"])
 need(rebuild==raw["native3268"],"complete formal native3268 reconstruction")
 dadded=audit["comparisons"]["3232_vs3227"]["added"];dchanged=audit["comparisons"]["3232_vs3227"]["changed"]
 need(len(dadded)==5 and len(dchanged)==3 and set(detach)==set(dadded)|set(dchanged),"entire detach five plus three census")
 for n,body in detach.items():need(body==f["detach3232"][n],"entire detach candidate body "+n)
 parent=f["shared3236"];common=f["base3227"]
 need(set(nadded).isdisjoint(parent) and set(dadded).isdisjoint(parent) and set(nadded).isdisjoint(dadded),"no added-function collision")
 for n in nchanged:
  if n in BRIDGES:need(parent[n]==common[n],"whole qualified 3227 bridge preserved before combination")
  else:need(parent[n]==originals[n],"whole original native admission outside explicit bridge")
 for n in dchanged:need(parent[n]==common[n],"complete detach original on shared parent")
 for n in ROUTERS:
  need(rename(native["ranknf64legacy3_previous_"+n],"ranknf64legacy3_previous_"+n,n)==common[n],"native entire router fallback matches common")
  need(rename(detach["rankndetach3227_previous_"+n],"rankndetach3227_previous_"+n,n)==common[n],"detach entire router fallback matches common")
 need(rename(detach["rankndetach3227_previous_detach"],"rankndetach3227_previous_detach","detach")==common["detach"],"complete old detach fallback")
 new={n:native[n] for n in mapping["append_order"]}
 rebindings=[]
 for n in BRIDGES:
  alias="ranknf64prefix_previous_"+n
  rebased=rename(parent[n],n,alias)
  rebindings.append(dict(name=alias,reason="outer nonleaf guard retains complete 3227 partial/fill fallback",original=native[alias].decode(),replacement=rebased.decode(),complete_supplier_inverse=True,supplier=n,supplier_source="shared3236"))
  new[alias]=rebased
 for n in ROUTERS:
  alias="ranknf64legacy3_previous_"+n
  rebased=rename(detach[n],n,alias)
  rebindings.append(dict(name=alias,reason="whole opcode3 then opcode19 then original opcode32 router chain",original=native[alias].decode(),replacement=rebased.decode(),complete_supplier_inverse=True,supplier=n,supplier_source="detach3232"))
  new[alias]=rebased
 for n in dadded:new[n]=detach[n]
 changed={n:native[n] for n in nchanged};changed["detach"]=detach["detach"]
 need(len(changed)==14 and len(new)==57,"exact current-parent changes and additions")
 source=raw["shared3236"]
 for n,body in changed.items():source=replace(source,parent[n],body)
 suffix=b"".join(new.values());source+=suffix;after=S.functions(source)
 need(len(after)==3293 and set(after)==set(parent)|set(new),"complete integrated3293 inventory")
 need({n for n in parent if parent[n]!=after[n]}==set(changed),"only fourteen inherited functions replaced")
 for n in (*changed,*new):S.check_function(n,after[n])
 need(S.external(parent)==S.external(after),"no new external implementation dependency")
 C.check_calls({n:b.decode() for n,b in parent.items()},{n:b.decode() for n,b in after.items()})
 restored=source[:-len(suffix)]
 for n,body in reversed(list(changed.items())):restored=replace(restored,body,parent[n])
 need(restored==raw["shared3236"],"complete current shared3236 byte inverse")
 added3227,changed3227=inverse_component(raw["base3227"],common,source,after)
 need(len(added3227)==66 and len(changed3227)==19,"complete common3227 addition/change census")
 need(set(changed3227)==set(audit["comparisons"]["3236_vs3227"]["changed"])|set(nchanged)|set(dchanged),"exact shared/detach/nonleaf original-change union")
 for n in audit["readonly_closure"]:
  need(after[n]==parent[n],"entire frozen fill/detach readonly callee preserved "+n)
 pure=set()
 def readonly(n):
  if n in pure:return
  need(n in after,"entire readonly call closure");pure.add(n);body=after[n]
  need(not re.search(rb"\b(?:buffer\.store|buffer\.copy|buffer\.fill|syscall|memory\.grow)\s*\(",body),"no mutation in frozen validator "+n)
  for target in calls(body):readonly(target)
 readonly("rankndetach3227_candidate");readonly("f64ranknfill3219_candidate")
 need(pure==set(audit["readonly_closure"])|{"rankndetach3227_candidate"},"entire fixed validator call graph, with no nonleaf acceptance expansion")
 for n in (*audit["comparisons"]["3236_vs3227"]["added"],*audit["comparisons"]["3236_vs3227"]["changed"]):need(after[n]==parent[n],"all complete shared-gradient functions unchanged "+n)
 for n in BRIDGES:need(after[n]==native[n] and calls(after[n])==calls(native[n]),"all complete outer nonleaf guards unchanged "+n)
 for key in SOURCE_KEYS:need(read(paths[key])==raw[key],"whole final original component "+key)
 need(read(HERE/"source-index.json")==index_raw,"whole producer index unchanged")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"whole final producer "+n)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.integrated-shared-detach-nonleaf.source.r129.v2",status="PASS_COMPLETE_SOURCE_ONLY",functions=3293,source=pin(source),
  parent=pin(raw["shared3236"]),sources={k:dict(path=str(paths[k]),**pin(raw[k])) for k in SOURCE_KEYS},
  added=list(new),changed=list(changed),common3227_added=added3227,common3227_changed=changed3227,
  all_other_3222_current_parent_functions_unchanged=True,common3227_3208_original_functions_unchanged=True,
  whole_parent_inverse=True,whole_formal_native3268_reconstruction=True,whole_component_inverses=True,all_original_relative_function_order_preserved=True,complete_inserted_function_positions_verified=True,
  complete_rebindings=rebindings,original_changed_parent_bodies={n:parent[n].decode() for n in changed},
  frozen_readonly_closure={n:pin(after[n]) for n in sorted(pure)},all_shared_gradient_bodies_unchanged=True,
  all_nonleaf_outer_fill_partial_guards_unchanged=True,source_index=pin(index_raw),producer_inputs=index["files"],
  native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,
  known_component_boundary_failures=dict(detach3232_freed_output_release_cases=4,qualification_transferred=False))
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
