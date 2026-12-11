#!/usr/bin/env python3
import argparse,ast,copy,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"negative-softmax1251-composition-v1/aggregate.hepta";CSHA="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
SPECS={"main1576":("model-softmin-normalization-fixed1576-forward-v2.py","a3cd22d66b11717327872e00fea8b9bf0189f25e20f337ac276ea173cfb7f40e"),"lifecycle150":("model-softmin-autograd-protocol-complete150-v2.py","022e8ccebda2f67ce4408d1f0e1675b2d6591d786d1fbeabbfd34e459cbc3825"),"geometry205":("model-softmin-autograd-protocol-v2.py","9192012ae6be08c9570e32b26dccb6335f8a37e9640afaf8a73118070d2d8bab")}
def sha(v):return hashlib.sha256(v).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 a=p.stat();raw=p.read_bytes();z=p.stat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z)and(pin is None or sha(raw)==pin),"stable whole fixed input "+str(p));return raw
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def correct_observer(D,raw,pin):
 old=read(B/"continuation-inputs/model-softmin-normalization-fixed1576-forward-v1.py","0652ff84a02d1b1ce43a36ede3584b0555b18033d6550bd24e50e3363830232e")
 edits=[dict(before='O=B/"softmin-normalization-fixed1576-forward-model-v1"',after='O=B/"softmin-normalization-fixed1576-forward-model-v2"',count=1),dict(before='need(m.status(response)==1,"exact dimension refusal status1")',after='need(m.status(response)==2,"exact dimension refusal status2")',count=1)]
 forward=old.decode()
 for e in edits:need(forward.count(e["before"])==1,"observer exact edit");forward=forward.replace(e["before"],e["after"])
 need(forward.encode()==raw,"entire new observer")
 for e in reversed(edits):need(forward.count(e["after"])==1,"observer inverse");forward=forward.replace(e["after"],e["before"])
 need(forward.encode()==old,"whole failed observer restored")
 (D/"original-failed-observer.py").write_bytes(old);rp="b77e843c28c828db61041d52ea7a3b3fa66f81d217fef6fab8c575d3f77664f2"
 read(B/"softmin-normalization-fixed1576-forward-model-v1/report.json",rp)
 save(D/"dimension-observer-derivation.json",dict(original_sha256=sha(old),derived_sha256=pin,edits=edits,whole_byte_inverse=True,original136_refusals_preserved=True,old_full1576_failure_report_sha256=rp,actual_frozen_HIA_status2=True))
def exact_softmax_previous_same_math_parent(D):
 parent=read(B/"common1217-composition-draft-v1/aggregate.hepta","00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084");old=parent
 pack=json.loads(read(B/"continuation-inputs/softmax-exact-HIA-package-v2.json","502f88922cb4681d423931d9b549619275dfe227e6981fe9d852cbbe439a4a81"))
 for row in pack["normalization_changes"].values():
  need(parent.count(row["before"].encode())==1,"normalization whole body");parent=parent.replace(row["before"].encode(),row["after"].encode(),1)
 changed=[]
 for name,row in pack["changed"].items():
  if name=="native_softmin_protocol_nograd_softmax":continue
  need(parent.count(row["before"].encode())==1,"exact shared math whole body");parent=parent.replace(row["before"].encode(),row["after"].encode(),1);changed.append(name)
 suffix=b"".join(pack["files"][n].encode()for n in("words.hepta","reduction.hepta","group.hepta","scalar.hepta"));parent+=suffix;inverse=parent[:-len(suffix)]
 for name in reversed(changed):
  row=pack["changed"][name];inverse=inverse.replace(row["after"].encode(),row["before"].encode(),1)
 for row in pack["normalization_changes"].values():inverse=inverse.replace(row["after"].encode(),row["before"].encode(),1)
 need(inverse==old,"entire common parent restored")
 path=D/"same-mathematics-common-parent.hepta";path.write_bytes(parent)
 save(D/"same-mathematics-parent-derivation.json",dict(original_source_sha256=sha(old),derived_source_sha256=sha(parent),functions=1231,changed_functions=changed,added_functions=pack["added"],whole_original_parent_inverse=True,same_complete_shared_math_bodies_as_candidate=True))
 return path,sha(parent)

def _composition():
 path=B/"negative-softmax1251-model-adapters-v3/admission.py";raw=read(path,"b558eec4e1f17e5da5d1dcfbefe1a9d7d3cf2239b983f069a3665ae4a1b9dd78")
 spec=importlib.util.spec_from_file_location("negative_softmax_adapter_source",path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m

def same_math_parent(D):
 old_path,old_sha=exact_softmax_previous_same_math_parent(D)
 original=read(old_path,old_sha);actual=_composition().geometry_parent(original,old_sha)
 path=D/"same-mathematics-and-negative-common-parent.hepta";path.write_bytes(actual)
 save(D/"same-mathematics-and-negative-parent-inverse.json",dict(original_source_sha256=old_sha,derived_source_sha256=sha(actual),functions=1235,complete_parent_inverse=True,original_math14_and_all_other_bodies_unchanged=True))
 return path,sha(actual)

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--suite",choices=tuple(SPECS),required=True);a=ap.parse_args()
 name,pin=SPECS[a.suite];P=B/"continuation-inputs"/name;raw=read(P,pin);candidate=read(C,CSHA);_composition().admit(candidate)
 O=B/("negative-softmax1251-"+a.suite+"-model-v1");D=B/("negative-softmax1251-"+a.suite+"-adapter-v1");need(not O.exists()and not D.exists(),"new distinct outputs");D.mkdir()
 (D/"original-model.py").write_bytes(raw);tree=ast.parse(raw);original=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main");derived=copy.deepcopy(original)
 mapping={1233:1251}
 if a.suite=="geometry205":mapping[1217]=1235
 sites=[]
 for n in ast.walk(derived):
  if isinstance(n,ast.Constant)and type(n.value)is int and n.value in mapping:
   sites.append(dict(line=n.lineno,column=n.col_offset,before=n.value,after=mapping[n.value]));n.value=mapping[n.value]
 need(sum(x["before"]==1233 for x in sites)==3,"exact three candidate count sites")
 need(sum(x["before"]==1217 for x in sites)==(2 if a.suite=="geometry205"else 0),"exact parent count sites")
 inverse=copy.deepcopy(derived);back={v:k for k,v in mapping.items()}
 for n in ast.walk(inverse):
  if isinstance(n,ast.Constant)and type(n.value)is int and n.value in back:n.value=back[n.value]
 need(ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False),"whole main AST inverse except exact source counts")
 original_segment="".join(raw.decode().splitlines(keepends=True)[original.lineno-1:original.end_lineno]);derived_segment=ast.unparse(ast.fix_missing_locations(derived))+"\n"
 need(raw.decode().count(original_segment)==1,"one entire main segment")
 derived_module=raw.decode().replace(original_segment,derived_segment,1);need(derived_module.count(derived_segment)==1 and derived_module.replace(derived_segment,original_segment,1).encode()==raw,"entire original file byte inverse")
 (D/"derived-executed-model.py").write_text(derived_module)
 save(D/"count-derivation.json",dict(original_sha256=pin,derived_sha256=sha(derived_module.encode()),old_complete_main=original_segment,new_complete_main=derived_segment,sites=sites,whole_file_inverse=True,whole_main_AST_inverse_except_explicit_counts=True,all_gate_predicates_unchanged=True))
 spec=importlib.util.spec_from_file_location("frozen_exact_words_"+a.suite,P);m=importlib.util.module_from_spec(spec);exec(compile(raw,str(P),"exec",dont_inherit=True,optimize=0),m.__dict__)
 # Original __file__ remains for its independent earlier-observer inverse.
 # Executed main is captured above with a complete original AST inverse.
 exec(compile(ast.fix_missing_locations(ast.Module(body=[derived],type_ignores=[])),str(D/"derived-executed-model.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
 old={k:str(getattr(m,k))for k in("O","P","PSHA","C","CSHA")};m.O=O;m.C=C;m.CSHA=CSHA
 if a.suite=="main1576":correct_observer(D,raw,pin)
 if a.suite=="geometry205":m.P,m.PSHA=same_math_parent(D)
 save(D/"identity-derivation.json",dict(schema="heptatorch.softmax-exact.complete-original-model-identity-adapter.v1",suite=a.suite,source_sha256=CSHA,functions=1251,original_model_path=str(P),original_model_sha256=pin,old=old,new={k:str(getattr(m,k))for k in old},count_sites=sites,whole_original_main_AST_inverse=True,complete_original_case_order_and_all_assertions_preserved=True,original_self_file_read_kept_for_original_observer_inverse=True,executed_main_full_derivation="derived-executed-model.py",native_executed=False))
 try:
  m.main();need(read(P,pin)==raw and read(C,CSHA)==candidate,"complete inputs after")
  save(D/"report.json",dict(status="PASS_EXACT_MATH_COMPLETE_ORIGINAL_MODEL_ONLY",suite=a.suite,source_sha256=CSHA,functions=1251,model_report_sha256=sha(read(O/"report.json")),original_model_sha256=pin,native_executed=False))
 except BaseException:
  save(D/"failure.json",dict(status="FAIL_EXACT_MATH_COMPLETE_ORIGINAL_MODEL",suite=a.suite,source_sha256=CSHA,traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
