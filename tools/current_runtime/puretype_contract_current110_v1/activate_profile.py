#!/usr/bin/env python3
"""Verify and count the exact current110 pair in an isolated, complete scope profile."""
import argparse,copy,hashlib,importlib.util,json,os,sys
from pathlib import Path
REPOSITORY=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
SCOPE_PIN={"bytes":842873,"sha256":"05f4b2a6752922cb5405a10f6ae49c09d3373cf258e0851a834d45a815c9ac9b"}
MANIFEST_PIN={"bytes":18762,"sha256":"403a5891535c1ba9eec8bce913876e5f1d6afb08f2c8c2b0eff6a621786c27ca"}
NAMES=("can_cast(ScalarType from_, ScalarType to) -> bool","promote_types(ScalarType type1, ScalarType type2) -> ScalarType")
FILES={"compatibility/upstream-schemas.json","compatibility/upstream-derivatives.json","compatibility/upstream-lock.json","compatibility/capabilities.json","compatibility/full-acceptance.json","docs/continuation-plan.md"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n").encode()
def put(path,raw):
 need(not path.exists() and not path.is_symlink(),"create-only complete profile metadata");path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:need(f.write(raw)==len(raw),"whole metadata write");f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,"complete metadata inverse");return {"path":str(path),**pin(raw)}
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--root",type=Path,required=True)
 parser.add_argument("--qualification",default="qualification-current110")
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use Python -I -S -B")
 root=args.root.resolve(strict=True);out=args.output.resolve()
 need(out.is_relative_to(root) and not out.exists(),"fresh accounting output in current profile")
 spec=importlib.util.spec_from_file_location("_r53_original_accounting",REPOSITORY/"tools/check_acceptance.py")
 A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);C=A.contracts;registry=A.select_registry("current110-scalartype")
 need(A.select_registry() is C.VERIFIERS,"unchanged original R53 default registry object")
 need(set(registry)=={("native",n) for n in NAMES},"exact reviewed production registry")
 identities={}
 raw=C.read_regular(root,C.MANIFEST,1048576,identities);need(pin(raw)==MANIFEST_PIN,"exact current110 canonical source root")
 scope_raw=(HERE.parent/"puretype_contract_r53_v1"/"SCOPE_INPUTS.json").read_bytes();need(pin(scope_raw)==SCOPE_PIN,"complete source-owned original scope")
 scope=C.json_object(scope_raw);need(set(scope["files"])==FILES and scope["native_denominator"]==2590 and scope["derivative_denominator"]==688 and scope["subsystems"]==17,"all original populations")
 before={}
 for name,row in scope["files"].items():
  raw=row["utf8"].encode();need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole original scope member");before[name]=raw
 report_raw=C.read_regular(root,args.qualification+"/REPORT.json",1048576,identities)
 previous=C.json_object(report_raw)
 need(previous["status"]=="PASS_TWO_CURRENT110_COMPLETE_NATIVE_CONTRACTS" and previous["runtime_manifest"]==MANIFEST_PIN and previous["qualified_native_contract_count"]==2,"two proposed original admission claims")
 claims={}
 for row in previous["qualified_native_contracts"]:
  accepted=row["accepted"];name=accepted["name"];claim=row["qualification"]
  need(name in NAMES and name not in claims and accepted["kind"]=="native","exact distinct proposed declarations")
  raw=C.read_regular(root,claim["path"],1048576,identities)
  need(pin(raw)=={k:claim[k] for k in ("bytes","sha256")},"complete proposed claim bytes")
  claims[name]=claim
 need(set(claims)==set(NAMES),"both proposed claim descriptors")
 inventory=C.json_object(before["compatibility/upstream-schemas.json"])
 changed=copy.deepcopy(inventory);matched=[]
 for row in changed["schemas"]:
  if row["schema"] in claims:
   need(row["status"]=="unimplemented" and "qualification" not in row,"original unqualified declaration")
   row["status"]="qualified";row["qualification"]=claims[row["schema"]];matched.append(row["schema"])
 need(len(matched)==2 and set(matched)==set(NAMES) and len(changed["schemas"])==2590,"only complete two declaration rows changed")
 restored=copy.deepcopy(changed)
 for row in restored["schemas"]:
  if row["schema"] in claims:row["status"]="unimplemented";del row["qualification"]
 need(restored==inventory,"complete declaration metadata inverse")
 cap=C.json_object(before["compatibility/capabilities.json"]);updated=copy.deepcopy(cap)
 need(cap["full_upstream_schema_parity_count"]==0,"original scope parity count")
 updated["full_upstream_schema_parity_count"]=2;back=copy.deepcopy(updated);back["full_upstream_schema_parity_count"]=0
 need(back==cap,"only parity count changed")
 scope_encode=lambda v:(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
 need(scope_encode(inventory)==before["compatibility/upstream-schemas.json"],"exact original inventory encoding")
 old_count=b'"full_upstream_schema_parity_count": 0'
 new_count=b'"full_upstream_schema_parity_count": 2'
 need(before["compatibility/capabilities.json"].count(old_count)==1,"unique original count field")
 after=dict(before);after["compatibility/upstream-schemas.json"]=scope_encode(changed);after["compatibility/capabilities.json"]=before["compatibility/capabilities.json"].replace(old_count,new_count)
 need(C.json_object(after["compatibility/capabilities.json"])==updated and after["compatibility/capabilities.json"].replace(new_count,old_count)==before["compatibility/capabilities.json"],"whole minimal count metadata inverse")
 out.mkdir()
 inverse={"schema":"heptatorch.current110.puretype.complete-profile-metadata-inverse.v1","original_scope":SCOPE_PIN,"changed_declarations":list(NAMES),"files":[{"path":name,"before":{**pin(before[name]),"utf8":before[name].decode()},"after":{**pin(after[name]),"utf8":after[name].decode()}} for name in sorted(FILES)],"native_denominator":2590,"derivative_denominator":688,"subsystem_denominator":17,"HIA_source_bytes_changed":False}
 for name in sorted(FILES):put(root/name,after[name])
 inverse_row=put(out/"COMPLETE_SCOPE_METADATA_INVERSE.json",enc(inverse))
 actual=A.check(root,profile="current110-scalartype")
 need(actual["accounting_status"]=="PASS" and actual["whole_project_status"]=="HOLD" and actual["whole_pytorch_rewrite_complete"] is False and actual["full_upstream_schema_parity_count"]==2 and actual["native_schema_inventory_count"]==2590 and actual["derivative_declaration_inventory_count"]==688 and actual["full_derivative_declaration_parity_count"]==0 and actual["open_full_subsystem_gates"]==17 and actual["registered_full_contract_verifiers"]==2 and actual["qualification_errors"]==[] and all(actual["checks"].values()),"complete original accounting must actually re-admit exactly two contracts")
 need({r["name"] for r in actual["qualified_contracts"]["native"]}==set(NAMES),"actual verifier owns both counted declarations")
 for name in sorted(FILES):need((root/name).read_bytes()==after[name],"complete final scope metadata readback")
 need(C.read_regular(root,C.MANIFEST,1048576,identities) and pin((HERE.parent/"puretype_contract_r53_v1"/"SCOPE_INPUTS.json").read_bytes())==SCOPE_PIN,"final source/scope custody")
 row=put(out/"ACCEPTANCE.json",enc(actual))
 final={"schema":"heptatorch.current110.puretype.production-profile.actual.v1","status":"PASS_EXACT_CURRENT110_PRODUCTION_PROFILE_TWO_COMPLETE_CONTRACTS","manifest":MANIFEST_PIN,"acceptance":row,"metadata_inverse":inverse_row,"qualified_native_contracts":2,"native_denominator":2590,"qualified_derivatives":0,"derivative_denominator":688,"open_subsystems":17,"default_repository_canonical_changed":False,"full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
 put(out/"REPORT.json",enc(final));print(json.dumps(final,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
