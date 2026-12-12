#!/usr/bin/env python3
"""New metadata-only arena provenance layer; preserve every Python module."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
P=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_qualification_v1"
Q=P.with_name("rankn_i64_prod_qualification_v2")
O=B/"rankn-i64-prod1425-qualification-preparation-v2"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated mode")
 need(sha(Path(__file__).read_bytes())==a.expected_self_sha256,"whole new preparer")
 prep=C/"prepare-rankn-i64-prod1425-qualification-v1.py"
 need(sha(prep.read_bytes())=="ac3e6d0ad9408d048f63ea3bb45ec4ceed13dee252ba621b23157c75ee976e6f","whole old preparer")
 spec=importlib.util.spec_from_file_location("original_prepare",prep);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(not Q.exists() and not O.exists(),"new qualifier and output only")
 oldraw=m.read(P/"source-contract.json","b861d602ef93f2dd6d4636d1f9d528444ddc169ec951b6eb9d0b7f7bdb003c9f");old=json.loads(oldraw)
 files={n:m.read(P/n,r["sha256"])for n,r in old["local_inputs"].items()}
 modes={n:stat.S_IMODE((P/n).lstat().st_mode)for n in files}
 need(len(files)==113 and {p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(files)|{"source-contract.json"},"whole frozen114")
 failure_path=B/"rankn-i64-prod1425-qualification-source-v1/actual-authority-raw-v1.json"
 failure=m.read(failure_path,"8f704f98cb35b7fce3e421b7b21a5a10da6dadf7bd39e437c6aad79dfa8cdb30")
 f=json.loads(failure);terminal=json.loads(f["terminal_raw"])
 need(terminal["job_id"]=="1a269b85c8c-10ced-e09b" and terminal["state"]=="failed" and terminal["exit_code"]==1 and terminal["output_complete"] and terminal["output_durable"],"real original provenance failure")
 prod=json.loads(files["prod-successor-derivation.json"]);arena=json.loads(files["arena-framework-derivation.json"])
 prior_arena=files["arena-framework-derivation.json"];need(set(arena["files"])=={"README.md","gate.py"},"whole original arena derived files")
 for name,row in arena["files"].items():
  successor=prod["files"][name]
  need(row["derived_sha256"]==successor["original_sha256"],"adjoining entire source identities")
  m.inverse(files[successor["origin"]].decode(),row["edits"],files[row["before_file"]].decode())
  m.inverse(files[name].decode(),successor["edits"],files[successor["origin"]].decode())
  row["edits"]+=successor["edits"];row["derived_sha256"]=sha(files[name])
  m.inverse(files[name].decode(),row["edits"],files[row["before_file"]].decode())
 new_arena=js(arena);files["arena-framework-derivation.json"]=new_arena
 original153=P.with_name("rankn_i64_argextrema_qualification_v1")
 need(prior_arena==m.read(original153/"arena-framework-derivation.json",sha(prior_arena)),"entire real153 arena provenance")
 origin="before-154/arena-framework-derivation.json";files[origin]=prior_arena;modes[origin]=modes["arena-framework-derivation.json"]
 prod["files"]["arena-framework-derivation.json"]=dict(origin=origin,original_sha256=sha(prior_arena),derived_sha256=sha(new_arena),edits=[dict(before=prior_arena.decode(),after=new_arena.decode(),count=1)])
 files["prod-successor-derivation.json"]=js(prod)
 scope=json.loads(files["prod-source-scope-analysis.json"]);scope["changed_observer_files"]=sorted(prod["files"])
 scope["arena_provenance_only_correction"]=True;scope["all_original_arena_inspect_source_bytes_unchanged"]=True
 files["prod-source-scope-analysis.json"]=js(scope)
 unchanged=[n for n in files if n.endswith(".py")]
 need(all(files[n]==m.read(P/n,old["local_inputs"][n]["sha256"])for n in unchanged),"every entire Python runtime/comparison module unchanged")
 q=copy.deepcopy(old);q["source_scope_analysis_sha256"]=sha(files["prod-source-scope-analysis.json"])
 q["descriptor_page_growth"]["reference_census"]["path"]=str(Q/"descriptor-highwater-census.json")
 q["arena_provenance_successor_correction"]=dict(previous_qualification_contract_sha256=sha(oldraw),
  previous_source_failure_job_id=terminal["job_id"],failure_authority_path=str(failure_path),failure_authority_sha256=sha(failure),
  changed_metadata_files=["arena-framework-derivation.json","prod-successor-derivation.json","prod-source-scope-analysis.json"],
  all_complete_Python_modules_unchanged=True,numerical_predicates_changed=False,owner_audit_changed=False)
 changed={n for n in old["local_inputs"]if files[n]!=m.read(P/n,old["local_inputs"][n]["sha256"])}
 need(changed=={"arena-framework-derivation.json","prod-successor-derivation.json","prod-source-scope-analysis.json"},"only exact three metadata files changed")
 layer=dict(schema="heptatorch.prod154.arena-provenance-complete-inverse.v2",previous_root=str(P),previous_contract_sha256=sha(oldraw),
  previous_local_inputs=old["local_inputs"],previous_modes={n:stat.S_IMODE((P/n).lstat().st_mode)for n in old["local_inputs"]},files={},all_entire_Python_modules_unchanged=True)
 for name in sorted(changed):
  previous=m.read(P/name,old["local_inputs"][name]["sha256"]);before="before-provenance-v2/"+name
  files[before]=previous;modes[before]=modes[name]
  layer["files"][name]=dict(origin=before,original_sha256=sha(previous),derived_sha256=sha(files[name]),edits=[dict(before=previous.decode(),after=files[name].decode(),count=1)])
  m.inverse(files[name].decode(),layer["files"][name]["edits"],previous.decode())
 files["before-provenance-v2/source-contract.json"]=oldraw;modes["before-provenance-v2/source-contract.json"]=stat.S_IMODE((P/"source-contract.json").lstat().st_mode)
 files["arena-provenance-correction-derivation.json"]=js(layer);modes["arena-provenance-correction-derivation.json"]=0o644
 q["local_inputs"]={n:dict(bytes=len(raw),sha256=sha(raw))for n,raw in sorted(files.items())}
 Q.mkdir();O.mkdir()
 for n,raw in sorted(files.items()):m.write(Q/n,raw,modes[n])
 m.write(Q/"source-contract.json",js(q))
 spec=importlib.util.spec_from_file_location("prod154_v2_local",Q/"admit.py");adm=importlib.util.module_from_spec(spec);sys.modules[spec.name]=adm;spec.loader.exec_module(adm)
 verified,ledger=adm.verify_local(sha(js(q)))
 ar=adm.module(Q/"arena.py","prod154_unchanged_arena",q["local_inputs"]["arena.py"]["sha256"],ledger)
 arena_proof=ar.verify_source(Q);adm.finish_inputs(ledger)
 for n,r in old["local_inputs"].items():
  need(m.read(P/n,r["sha256"])==(files[layer["files"][n]["origin"]]if n in changed else files[n]),"entire original114 unchanged")
 need(m.read(P/"source-contract.json",sha(oldraw))==oldraw,"old contract preserved")
 wp=C/"run-rankn-i64-prod1425-qualification-source-v1.py";wr=m.read(wp,"1ab32eb9f373c36d87400892e06450bf690157c5e10e481ac763d7845fdea26b")
 text=wr.decode();edits=[]
 for before,after in(("rankn_i64_prod_qualification_v1","rankn_i64_prod_qualification_v2"),("rankn-i64-prod1425-qualification-source-v1","rankn-i64-prod1425-qualification-source-v2"),(sha(oldraw),sha(js(q)))):
  count=text.count(before);need(count>0,"actual wrapper identity occurrence");edits.append(dict(before=before,after=after,count=count));text=text.replace(before,after)
 m.inverse(text,edits,wr.decode());compile(text,"new_source_wrapper","exec",dont_inherit=True,optimize=0)
 path=C/"run-rankn-i64-prod1425-qualification-source-v2.py"
 wd=dict(schema="heptatorch.prod154.source-wrapper-complete-inverse.v2",original_path=str(wp),original_sha256=sha(wr),derived_path=str(path),derived_sha256=sha(text.encode()),edits=edits,original_stage_timeout_seconds=600,original_outer_timeout_seconds=600)
 m.write(path,text.encode());m.write(path.with_name(path.stem+"-derivation.json"),js(wd))
 report=dict(schema="heptatorch.prod154.metadata-provenance-preparation.v2",status="PASS_COMPLETE_METADATA_INVERSES_AND_UNCHANGED_ARENA_SOURCE_ONLY",
  qualifier=str(Q),source_contract_sha256=sha(js(q)),production_files=len(files)+1,previous_complete_files=114,previous153_complete_files=101,
  all_Python_modules_unchanged=len(unchanged),changed_metadata_files=sorted(changed),arena_source=arena_proof,
  source_wrapper=dict(path=str(path),bytes=len(text.encode()),sha256=sha(text.encode())),source_wrapper_derivation_sha256=sha(js(wd)),
  entire_old_failure_preserved=True,native_executed=False,Torch_executed=False)
 m.write(O/"report.json",js(report));m.write(O/"input-census.json",js(ledger));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);main(p.parse_args())
