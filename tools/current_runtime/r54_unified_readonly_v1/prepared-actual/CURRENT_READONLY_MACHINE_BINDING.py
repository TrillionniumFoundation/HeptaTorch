"""Read-only reuse of the complete fixed original65 machine verifier.

Every computational span is taken verbatim from the pinned executed controller.
This callable does not run the controller's process/resource/output wrapper.
It re-reads every source, object and link byte and recomputes the original
complete stack proof. Its result alone is not full SOURCE or numerical admission.
"""
import hashlib,json,types,zlib
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {key:row[key]for key in("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"unique JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
FROZEN=parse('{"actual_proof":{"compressed":{"bytes":419653,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-machine-readback-actual-v1/COMPLETE64_MACHINE_STACK_PROOF.json.zlib","sha256":"44d8f498ec8ecbd5e72f0a338839486a7c40cc1cd1aa760150bba7bea05c7401"},"decoded":{"bytes":4112297,"sha256":"9835f98bd807c3e6db5a0a890080532ab4f0e96438f6dc196618b9861c34ecc1"}},"actual_report":{"bytes":638445,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-machine-readback-actual-v1/REPORT.json","sha256":"81256ba972f4bdd4c8d59a0ebb4f891a0a00293e02c2499558bbd1377bd563f4"},"controller":{"bytes":57701,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-machine-readback-controls-v1/CURRENT_MACHINE_READBACK.py","sha256":"0657420361a5cb3efca52c86d73458dea899f7c10ae191c70070206c4d1d1755"},"full_SOURCE_admission":null,"machine_request":{"bytes":6032,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-machine-readback-controls-v1/REQUEST.ready.json","sha256":"8682f39a46c90714284e1b3a3533b7e0773c0053b30a556df48db1980d307b54"},"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-actual-v1/cold/heptatorch","sha256":"da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d"},"schema":"r54.unified-page-stack.readonly-original65-machine-binding.v1","source_index":{"bytes":43277,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/SOURCE_INDEX.prepared.json","sha256":"378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761"}}')
PREFIX=parse('{"bytes":41714,"sha256":"da4ee47def5371faf3e820eea24e40d3227a5dbfb2d0ae7a449984c01abf03eb"}')
SPANS=parse('[{"bytes":2331,"end":45847,"name":"whole physical110 and original verification modules","sha256":"1218bf944f13b7288743e1f97fb599567f16d5a6ca5a34475e85d6bbdf68346c","start":43516},{"bytes":596,"end":47296,"name":"whole original fresh65 state and actual H authority","sha256":"cef7cbbaa5e441fbddeba7905f2ebe56fd5c1a94686445e1965762fd9c966fe7","start":46700},{"bytes":7676,"end":55035,"name":"whole source ABI, all64 machine and full stack/link/image proof","sha256":"ff1d5400ad7719bdcff153194af4c64b42c857aa5d9bd7434be5aec396d64ab1","start":47359}]')
def verify_machine_only(read,request):
 need(request==FROZEN,"entire frozen current machine endpoint")
 need(all(request[key]is not None for key in("machine_request","actual_report","actual_proof")),"genuine current machine execution must first bind this template")
 watched={}
 def complete(row):
  raw=read(row)
  need(type(raw)is bytes and pin(raw)==ident(row),"whole current read "+row["path"])
  previous=watched.get(row["path"])
  need(previous is None or ident(previous)==ident(row),"one identity per input path")
  watched[row["path"]]=dict(row)
  return raw
 controller=complete(request["controller"]);q=parse(complete(request["machine_request"]))
 need(q["readback_controller"]==request["controller"]and q["source_index"]==request["source_index"]and q["native"]==request["native"],"same actual request endpoint")
 prefix=controller[:PREFIX["bytes"]]
 need(pin(prefix)==PREFIX and controller[PREFIX["bytes"]:].startswith(b"need(sys.flags.isolated and sys.flags.no_site"),"entire original definition prefix")
 # Original standalone checks bind sys.orig_argv to the -c source. The reusable
 # callable binds the complete source bytes instead; it never changes sys.argv.
 adaptation=parse(complete(q["controller_adaptation"]));original=complete(q["original_readback_controller"])
 need(adaptation["before"]==pin(original)and adaptation["after"]==pin(controller),"whole original derivation endpoints")
 forward=original
 for edit in adaptation["replacements"]:
  before,after=edit["before_utf8"].encode(),edit["after_utf8"].encode()
  need(before and after and forward.count(before)==1,"one complete derivation forward");forward=forward.replace(before,after,1)
 need(forward==controller,"whole controller forward")
 reverse=controller
 for edit in reversed(adaptation["replacements"]):
  before,after=edit["before_utf8"].encode(),edit["after_utf8"].encode()
  need(reverse.count(after)==1,"one complete derivation inverse");reverse=reverse.replace(after,before,1)
 need(reverse==original,"whole original controller inverse")
 for row in adaptation["preserved_blocks"]:
  start,end=row["start_utf8"].encode(),row["end_utf8"].encode()
  need(original.count(start)==original.count(end)==controller.count(start)==controller.count(end)==1,"unique original computational block")
  left=original[original.index(start):original.index(end)]
  right=controller[controller.index(start):controller.index(end)]
  need(left==right and pin(left)==row["identity"],"entire original machine computation unchanged")
 need(len(adaptation["preserved_blocks"])==4 and len(adaptation["replacements"])==102,"complete current derivation population")
 namespace={"__name__":"_r47_readonly_original_machine","__file__":request["controller"]["path"]}
 exec(compile(prefix,request["controller"]["path"],"exec"),namespace)
 namespace["read"]=complete;namespace["Q"]=q;namespace["R"]={"units_decoded":0}
 blocks=[]
 for span in SPANS:
  block=controller[span["start"]:span["end"]]
  need(pin(block)==ident(span),"verbatim complete computational span")
  blocks.append(block)
 # Each original span is already indented by four spaces. It becomes the exact
 # body of this callable without changing any original computational statement.
 body=b"def replay_complete_machine():\n"+b"".join(blocks)+b"    return I, M, groups, proof, actual, source_summary, stack\n"
 exec(compile(body,request["controller"]["path"]+"#readonly-complete-spans","exec"),namespace)
 index,builder,groups,proof,authority,summary,stack=namespace["replay_complete_machine"]()
 need(namespace["R"]["units_decoded"]==64,"every complete machine unit decoded")
 raw=namespace["encode"](proof);expected=request["actual_proof"]
 packed=complete(expected["compressed"]);stream=zlib.decompressobj()
 archived=stream.decompress(packed,expected["decoded"]["bytes"]+1)
 need(stream.eof and not stream.unused_data and not stream.unconsumed_tail,"one bounded full original machine proof stream")
 archived+=stream.flush()
 need(pin(archived)==expected["decoded"]and raw==archived,"entire freshly recomputed machine proof equals original actual proof")
 report=parse(complete(request["actual_report"]))
 need(report["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and report["source_index"]==request["source_index"]and report["native"]==request["native"],"exact actual machine report endpoint")
 need(report["complete_machine_proof"]==expected and report["original65"]==q["build"]and report["original_cold_authority"]==authority,"entire proof and original cold authority")
 need(proof["page_stack_authority"]==authority["page_stack_authority"]and report["unified_fresh65_byte_relation"]==proof["unified_fresh65_byte_relation"],"whole freshly recomputed linker authority and unified original65 byte relation")
 need(report["expected_source_counts"]==q["expected_source_counts"]and report["source_summary"]==summary and report["stack"]==stack and report["original_limits"]==builder.LIMITS,"complete original machine report counts and limits")
 for key in("all110_files_fully_read","all65_products_fully_read","all64_call_matrices_recomputed","all64_machine_frames_decoded","whole_stack_longest_path_recomputed","all14_limits_unchanged","original65_process_records_fully_verified","all_inputs_unchanged"):
  need(report[key]is True,"complete actual machine predicate "+key)
 need(report["full_SOURCE_admission"]is None and report["numerical_qualification"]is None and report["native_executed"]is False,"preserve diagnostic scope")
 for row in report["watched_inputs"].values():complete(row)
 for row in list(watched.values()):complete(row)
 fact=dict(schema="r54.unified-page-stack.readonly-original65-machine-fact.v1",
  status="PASS_CURRENT_READONLY_ORIGINAL65_MACHINE_REBIND_ONLY",
  source_index=request["source_index"],native=request["native"],cold_report=q["cold_report"],
  original_build=q["build"],controller=request["controller"],verbatim_computational_spans=SPANS,
  original_definition_prefix=PREFIX,all110_whole_files_checked=True,all65_record_bytes_checked=True,
  all64_machine_frames_redecoded=True,all_stack_paths_recomputed=True,
  exact_recomputed_proof=pin(raw),original_actual_proof=expected,stack=stack,
  complete_original_cold_authority=authority,source_summary=summary,
  complete_unified_fresh65_byte_relation=proof["unified_fresh65_byte_relation"],
  complete_page_stack_authority=proof["page_stack_authority"],
  input_count=len(watched),watched_inputs=watched,full_SOURCE_admission=None,
  numerical_qualification=None,native_executed=False,compiler_executed=False,
  linker_executed=False,resource_wrapper_reexecuted=False,
  original_resource_profile_record_preserved=True,cgroup_qualification=None)
 return index,fact
