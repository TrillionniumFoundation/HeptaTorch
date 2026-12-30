"""Narrow actual-reader closure retry, run after the entire original installer derivation."""
import base64,zlib

def retry_original_packet(packet):
 need(type(packet)is dict and set(packet)=={"request"},"one complete reader-closure retry packet")
 q=packet["request"]
 need(q["schema"]=="r54.unified.source27.exact-one-row-retry-request.v2"and q["ready"]is True,"bound exact retry authority")
 packed=base64.b64decode(q["original_packet_zlib_base64"],validate=True)
 need(pin(packed)==q["original_packet_compressed"],"complete frozen original request transport")
 d=zlib.decompressobj();raw=d.decompress(packed,864917)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)=={"bytes":864916,"sha256":"4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425"},"entire original actual installation packet")
 prior=parse(raw);old=prior["request"]
 need(pin(encoded(old))==INSTALL_SPEC_PIN,"entire original1833 request remains unchanged")
 need(q["resource"]==old["resource"]and q["SOURCE_resource"]==old["SOURCE_resource"]and q["outer_resource"]==old["outer_resource"],"unchanged15/30/35/256MiB and180/420/2GiB limits")
 need(q["current_endpoint"]==old["current_endpoint"]and q["stage_name"]==old["stage_name"]and q["unit"]==old["unit"],"same historical1cf8/199374 endpoint and not-yet-called inner identity")
 return prior

def retry_component_contract(before,old,new):
 value=before
 for k in("stage","actual_output","proposal_output"):
  a,b=old[k].encode(),new[k].encode()
  need(a in value and a!=b,"exact component root propagation")
  value=value.replace(a,b)
 a,b=parse(before),parse(value)
 need(set(a)==set(b),"all original component contract fields")
 need(b["stage"]==new["stage"]and b["source_actual"]==new["actual_output"]and b["source_proposal"]==new["proposal_output"],"exact three current component roots")
 for k in a:
  if k not in("stage","source_actual","source_proposal","exact_stage_rows"):need(a[k]==b[k],"unchanged component computation and population "+k)
 need(len(a["exact_stage_rows"])==len(b["exact_stage_rows"])==4,"all four component whole bodies")
 for x,y in zip(a["exact_stage_rows"],b["exact_stage_rows"]):
  need(y==dict(x,path=x["path"].replace(old["stage"],new["stage"])),"only component exact locator changes")
 relation=metadata_inverse(before,value)
 need(len(relation["edits"])==4,"three root fields plus one complete four-row component locator list inverse")
 return value,relation

def retry_prior_actual(old,old_files,old_proof,old_records,additional):
 report_raw=additional["prior_install_report"];report=parse(report_raw)
 need(all(report.get(k)==v for k,v in old_proof.items()),"entire freshly recomputed original deterministic install proof equals real prior report")
 extra={"runtime_input_readback","all_outputs_whole_readback","all_inverse_checks_before_creation","output_rows","stage_atomic_publish_completed","audit_output"}
 need(set(report)==set(old_proof)|extra,"complete original actual report schema")
 need(all(report[k]is True for k in("all_outputs_whole_readback","all_inverse_checks_before_creation","stage_atomic_publish_completed"))and report["audit_output"]==old["audit"],"real original complete atomic installation")
 output_rows={n:dict(path=old["stage"]+"/"+n,**pin(b))for n,b in sorted(old_files.items())}
 need(report["output_rows"]==output_rows,"all27 original actual output rows")
 ordered=old["bundle_parts"]+old["fixed_inputs"]+old["fixed_inputs"];records=report["runtime_input_readback"]
 need(len(records)==3671 and [v["input"]for v in records]==ordered,"all3671 real original ordered complete reads")
 versions={};keys={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
 for v in records:
  r=v["input"];version=v["version"]
  need(v["result"]==ident(r)and set(version)==keys and all(type(t)is int and t>=0 for t in version.values())and version["st_size"]==r["bytes"],"complete original input readback and lossless version integers")
  need(r["path"]not in versions or versions[r["path"]]==version,"every original before/after version unchanged")
  versions[r["path"]]=version
 need(len(versions)==1833 and len(old_records)==1838 and [v["input"]for v in old_records]==old["bundle_parts"]+old["fixed_inputs"],"fresh original all1833 plus five predecode reads")
 for v in old_records:
  need(v["result"]==ident(v["input"])and v["version"]==versions[v["input"]["path"]],"entire actual original1833 versions retained in fresh reads")
 handoff=parse(additional["prior_install_handoff"]);outer=additional["prior_source_launch"]
 need(outer==encoded(old["outer_args"])and pin(outer)==ident(old["outer_launch"]),"original actual SOURCE launch bytes")
 expected=dict(schema="r54.matching-inspection.source-stage-install-handoff.v2",status=old_proof["status"],report=dict(path=old["audit"]+"/REPORT.json",**pin(report_raw)),stage=old["stage"],manifest=output_rows["CONTROL_MANIFEST.json"],outer_launch=old["outer_launch"],current_endpoint=old["current_endpoint"],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
 need(handoff==expected,"whole actual original installation handoff")
 failure=parse(additional["source_failure_report"]);failed_handoff=parse(additional["source_failure_handoff"])
 need(failed_handoff["report"]==dict(path=old["actual_output"]+"/FINAL_REPORT.json",**pin(additional["source_failure_report"]))and failed_handoff["status"]==failure["status"]=="FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS","exact full prior failure and handoff relation")
 for k in("actual_cold","actual_native","actual_receipt","actual_model","actual_source","full_SOURCE_admission"):need(failed_handoff[k]is None,"failed execution cannot authorize "+k)
 return dict(original_actual_report=pin(report_raw),original_actual_handoff=pin(additional["prior_install_handoff"]),original_actual_source_launch=pin(outer),prior_source_failure=pin(additional["source_failure_report"]),prior_source_failure_handoff=pin(additional["source_failure_handoff"]),original_deterministic_proof=pin(encoded(old_proof)),all3671_prior_actual_records_verified=True,all1833_prior_versions_equal_fresh_original_reads=True,original27_outputs_exact=True)

def retry_after_original(packet,old_files,old_proof,old_records,cached,additional):
 q=packet["request"];prior=retry_original_packet(packet);old=prior["request"]
 need(set(additional)==set(q["actual_evidence"]),"complete five actual evidence roles")
 for k,b in additional.items():need(type(b)is bytes and pin(b)==ident(q["actual_evidence"][k]),"whole pinned actual evidence "+k)
 actual=retry_prior_actual(old,old_files,old_proof,old_records,additional)
 for n,b in old_files.items():need(cached[old["stage"]+"/"+n]==b,"all27 original installed sources equal freshly derived bytes")
 _,same_files,bundle=install_expand(prior,lambda r:cached[r["path"]])
 need(same_files==old_files,"same entire original bundle reused after all real reads")
 files,inverses,derivation_raw,outer_raw=_retry_factory["derive_files"](old_files,old,additional["source_failure_report"])
 derivation=parse(derivation_raw)
 need(derivation["stage"]==q["stage"]and derivation["actual_output"]==q["actual_output"]and derivation["proposal_output"]==q["proposal_output"]and derivation["audit"]==q["audit"]and q["staging"]==q["stage"]+".staging"and q["parent"]==old["parent"],"all five fresh output locators")
 need(pin(derivation_raw)==q["expected_derivation"]and {n:pin(b)for n,b in sorted(files.items())}==q["output_pins"]and {n:pin(b)for n,b in sorted(inverses.items())}==q["whole_inverse_pins"],"complete27 derived outputs and all7 whole-source inverse identities")
 need(outer_raw==encoded(q["outer_args"])and pin(outer_raw)==ident(q["outer_launch"])and q["outer_launch"]["path"]==q["audit"]+"/SOURCE_EXECUTION_ARGS.json","exact new original-budget SOURCE639 projection")
 need(set(q["closed_directories"])==set(old["closed_directories"])|{old["stage"]}and all(q["closed_directories"][p]==v for p,v in old["closed_directories"].items())and q["closed_directories"][old["stage"]]==sorted(old_files),"all26 original closed directories plus exact27 old stage")
 need(len(q["actual_evidence"])==5 and len(q["additional_inputs"])==32,"all27 prior outputs plus five actual records")
 expected_additional=sorted([dict(path=old["stage"]+"/"+n,**pin(b))for n,b in old_files.items()]+list(q["actual_evidence"].values()),key=lambda r:r["path"])
 need(q["additional_inputs"]==expected_additional and len({r["path"]for r in expected_additional})==32,"one exact whole authority per added read")
 all_rows=sorted(old["fixed_inputs"]+expected_additional,key=lambda r:r["path"])
 need(len(all_rows)==len({r["path"]for r in all_rows})==q["fixed_input_count"]==1865 and sum(r["bytes"]for r in all_rows)==q["fixed_input_bytes"],"original1833 unchanged plus complete32 actual linkage inputs")
 after_q=copy.deepcopy(old)
 for k in("stage","staging","actual_output","proposal_output","audit","outer_args","outer_launch"):after_q[k]=copy.deepcopy(q[k])
 component_raw,component_inverse=retry_component_contract(bundle["component_contract"].encode(),old,after_q)
 after_bundle=dict(bundle,component_contract=component_raw.decode())
 consumers=retry_validate_after(after_q,files,after_bundle,cached)
 missing=parse(files["CURRENT_INPUTS.json"])["query_inputs"];before_io=parse(old_files["IO_BINDINGS.json"]);after_io=parse(files["IO_BINDINGS.json"])
 need([r for r in after_io["current_inputs"]if r["path"]==missing["path"]]==[missing]and missing in old["fixed_inputs"]and cached[missing["path"]]==files["PAGE_CURSOR_QUERY_INPUTS.json"],"actual existing packet declared exactly once and whole stage copy equal")
 need([r for r in after_io["current_inputs"]if r["path"]!=missing["path"]]==before_io["current_inputs"],"all1191 original reader declarations intact")
 need(files["AI_SOURCE_IO.py"]==old_files["AI_SOURCE_IO.py"],"entire original path/refusal/directory implementation unchanged")
 inert=[parse(old_files["CONTROL_MANIFEST.json"])["prior_ai_stage_manifest"]["path"],old["parent"]+"/r54-c8fd-supervised65-actual-v2/cold/heptatorch"]
 need(all(p not in {r["path"]for r in after_io["current_inputs"]}for p in inert),"both inert provenance/native paths still excluded")
 syntax=[]
 for n,b in sorted(files.items()):
  if n.endswith(".py"):ast.parse(b);compile(b,n,"exec");syntax.append(n)
 need(syntax==old_proof["AST"]and len(syntax)==16,"all16 complete current Python bodies compile")
 proof=copy.deepcopy(old_proof)
 proof.update(schema="r54.unified.complete-source27.exact-one-row-retry-proof.v2",
  whole_input_rows=all_rows,predecode_bundle_input_rows=old["bundle_parts"],
  ordered_whole_input_reads=old["bundle_parts"]+old["fixed_inputs"]+expected_additional,whole_reads=1870,
  current_SOURCE_input_count=1192,current_SOURCE_input_bytes=365524717,original_complete_installer_input_count=1833,
  total_linked_fixed_input_count=1865,original_closed_directory_count=26,current_closed_directory_count=27,
  actual_original_install_and_failure=actual,reader_closure_derivation=derivation,
  exact_reader_closure_whole_inverses={n:pin(b)for n,b in sorted(inverses.items())},
  complete_component_contract_inverse=component_inverse,all_current_consumer_checks=consumers,
  all1191_original_rows_retained=True,exact_added_query_packet=missing,unknown_path_implementation_unchanged=True,
  original_computational_functions_unchanged=True,stage=q["stage"],actual_output=q["actual_output"],proposal_output=q["proposal_output"],
  original_inverse_checks_scope="original full1833 derivation is reexecuted unchanged; seven subsequent full source inverses and seven component locator edits bind the fresh stage",
  qualification_scope="historical runtime1cf8 and matching199374 only; all SOURCE/cold/native/original32/original3043 qualifications remain null")
 return files,proof,inverses,component_raw

def derive_install(read_row,packet):
 prior=retry_original_packet(packet);old=prior["request"];q=packet["request"];cached={};keep=set(old["cache_paths"])
 owner=getattr(read_row,"__self__",None)
 need(type(owner)is Reader and owner.records==[],"original untouched Reader owns all fresh physical reads")
 def take(r):
  b=read_row(r)
  if r["path"]in keep:cached[r["path"]]=b
  return b
 old_files,old_proof=_retry_original_derive(take,prior);records=list(owner.records)
 additional={}
 evidence_by_path={r["path"]:k for k,r in q["actual_evidence"].items()}
 for r in q["additional_inputs"]:
  row(r);b=read_row(r);need(type(b)is bytes and pin(b)==ident(r),"whole exact added actual/source input")
  cached[r["path"]]=b
  if r["path"]in evidence_by_path:additional[evidence_by_path[r["path"]]]=b
 files,proof,_,_=retry_after_original(packet,old_files,old_proof,records,cached,additional)
 need(len(owner.records)==1870 and [v["input"]for v in owner.records]==proof["ordered_whole_input_reads"],"all1870 real before-creation reads in exact order")
 need(pin(encoded(proof))==q["expected_proof"],"entire newly derived retry proof equals frozen expected bytes")
 return files,proof
