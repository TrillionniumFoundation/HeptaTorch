"""Default offline verification of the exact diagnostic metadata archive."""
import ast,base64,hashlib,json,sys,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def exact(raw,p):assert pin(raw)=={k:p[k]for k in("bytes","sha256")}
def defs(raw):
 lines=raw.decode().splitlines(keepends=True)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def apply(raw,edits,reverse=False):
 for e in(reversed(edits)if reverse else edits):
  a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"])
  assert raw.count(a)==e["count"];raw=raw.replace(a,b,e["count"])
 return raw
def verify(root):
 start=time.monotonic();index_raw=(root/"INDEX.json").read_bytes();index=json.loads(index_raw);lock=json.loads((root/"INDEX_LOCK.json").read_bytes());exact(index_raw,lock["index"])
 chunks=[]
 for e in index["parts"]:
  p=Path(e["file"]);assert not p.is_absolute()and".."not in p.parts
  b=(root/p).read_bytes();exact(b,e);assert b.endswith(b"\n")and b.count(b"\n")==1;chunks.append(b[:-1])
 b64=b"".join(chunks);packed=base64.b64decode(b64,validate=True);assert base64.b64encode(packed)==b64;exact(packed,index["compressed"])
 d=zlib.decompressobj();raw=d.decompress(packed,index["decoded"]["bytes"]+1);assert d.eof and not d.unused_data and not d.unconsumed_tail;exact(raw,index["decoded"])
 payload=json.loads(raw);assert payload["schema"]=="r47.original128.complete-metadata-archive.v1"and payload["raw_events_owner_wire_embedded"]is False
 assert set(payload["files"])==set(index["files"]);files={}
 for name,e in payload["files"].items():
  p=Path(name);assert not p.is_absolute()and".."not in p.parts
  b=e["whole_utf8"].encode();exact(b,e);assert index["files"][name]=={k:e[k]for k in("path","bytes","sha256")};files[name]=b
 def obj(n):return json.loads(files[n])
 cr=files["controls/NATIVE_DIAGNOSTIC128.py"];parent=files["controls/parent/NATIVE_ORIGINAL3043.py"];assert len(defs(parent))==13 and defs(parent)==defs(cr)
 direct=obj("controls/COMPLETE_PARENT_TO_DIAGNOSTIC_CONTROLLER_INVERSE.json");assert direct["whole_before_utf8"].encode()==parent and direct["whole_after_utf8"].encode()==cr
 assert apply(parent.decode(),direct["edits"]).encode()==cr and apply(cr.decode(),direct["edits"],True).encode()==parent
 total=obj("controls/COMPLETE_CONTROLLER_FORWARD_INVERSE.json");assert apply(total["whole_before_utf8"],total["edits"]).encode()==cr and apply(cr.decode(),total["edits"],True)==total["whole_before_utf8"]
 assert apply(files["controls/parent/ACTUAL544_CONTROLLER.py"].decode(),total["actual_544_to_current_edits"]).encode()==cr
 assert apply(cr.decode(),total["actual_544_to_current_edits"],True).encode()==files["controls/parent/ACTUAL544_CONTROLLER.py"]
 for name,e in obj("controls/COMPLETE_OPERATOR_AND_PREFIX_INVERSES.json")["revisions"].items():
  assert e["whole_after_utf8"].encode()==files["controls/"+name];exact(e["whole_before_utf8"].encode(),e["before"]);exact(e["whole_after_utf8"].encode(),e["after"])
  assert apply(e["whole_before_utf8"],e["edits"])==e["whole_after_utf8"]and apply(e["whole_after_utf8"],e["edits"],True)==e["whole_before_utf8"]
 q=obj("controls/REQUEST.json");launch=obj("controls/LAUNCH.json")
 assert files["operator/stdin.bin"]==files["controls/REQUEST.json"]and files["operator/ORIGINAL_CONTROLLER.py"]==cr
 assert files["operator/ORIGINAL_LAUNCH.json"]==files["controls/LAUNCH.json"]and launch["stdin"].encode()==files["controls/REQUEST.json"]
 assert launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296 and q["new_execution_contract"]["selected_case_ids"]==list(range(512,640))
 r=obj("native/REPORT.json");a=obj("analysis/REPORT.json");m=obj("native/DIAGNOSTIC_CPU_REPORT.json");receipt=obj("operator/RECEIPT.json");observed=obj("operator/OBSERVED_CGROUP.json")
 exact(files["native/REPORT.json"],a["original_report"]);exact(files["operator/RECEIPT.json"],a["original_receipt"]);exact(files["native/DIAGNOSTIC_CPU_REPORT.json"],r["diagnostic_measurement"])
 assert r["status"]=="PASS_ORIGINAL128_DIAGNOSTIC_CASES_OWNER_AND_REPLAY"and r["selected_original_case_ids"]==list(range(512,640))
 assert r["counts"]["matched"]==r["counts"]["observed"]==r["counts"]["cases"]==128 and r["counts"]["mismatched"]==r["counts"]["fields"]==0
 assert obj("native/DIFFERENCES.json")==[]and [x["case_id"]for x in obj("native/OBSERVATIONS.json")]==list(range(512,640))
 assert receipt["task_kind"]=="diagnostic128"and receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["exit_code"]==0
 assert not receipt["supervisor_timeout"]and receipt["output_complete"]and receipt["observation_check"]and receipt["error"]is None
 assert observed["pid"]==1232549 and observed["memory_max"]=="4294967296"and observed["runtime_max_seconds"]==1200
 assert r["source_index"]["sha256"]=="7ce1dd7140cc4969613f1d9352b1d09b7146aeaef5beafffdb6c6f29847c2973"
 assert r["native"]["sha256"]=="b28899bee1798ac63dcb1f9c982e617afc31599aba179d9b9274dbbffd09b28e"
 assert m["status"]=="PASS_DIAGNOSTIC_MEASUREMENT_COLLECTION_ONLY"and not m["errors"]and m["clock_ticks"]==100
 assert m["complete_original_fifth_batch_wire_equal"]and m["original_methods_restored"]and m["native_commands_added"]==0
 assert a["status"]=="PASS_COMPLETE_RAW_TIMING_AND_FRAME_ATTRIBUTION_ONLY"and a["no_nested_or_multi_frame_cpu_spans"]and a["all183384_frame_packet_identities_and_classes_checked"]
 exact(files["analysis/OWNER_HIGH_WATER.json"],a["owner_high_water"]);exact(files["analysis/PER_CASE_CPU.json"],a["per_case"]);exact(files["analysis/PER_PHASE_CPU.json"],a["per_phase"]);exact(files["analysis/ALL_CHECKED_FILES.json"],a["checked_files"])
 assert len(obj("analysis/OWNER_HIGH_WATER.json"))==a["owner_captures"]==1282
 assert a["raw_events"]==m["events"]and m["events"]==payload["retained_raw"]["events"]
 assert a["wire"]["native"]==a["wire"]["replay"]and a["wire"]["native"]["frames"]==91692
 for side in("native","replay"):
  g=a["aggregate"][side];assert g["frame_count"]==91692 and g["between_frame_unattributed_ticks"]==0
  for group in("96/7/2","other"):assert g["groups"][group]==m["frames"][side+":"+str(g["pid"])+"/"+group]
  ticks=sum(x["user_ticks"]+x["system_ticks"]for x in g["groups"].values());query=g["groups"]["96/7/2"]["user_ticks"]+g["groups"]["96/7/2"]["system_ticks"]
  assert g["total_measured_child_cpu_seconds"]==ticks/100 and g["query_child_cpu_seconds"]==query/100 and g["query_fraction_of_measured_child_cpu"]==query/ticks
 assert r["full3043_qualification"]is False and a["original_full3043_result_still"]=="TIMEOUT"and not a["matching_full3043_started"]
 for e in("analysis-process/ACTUAL.json","prefix-process/ACTUAL.json"):
  v=obj(e);assert v["exit_code"]==0 and v["error"]is None and not v["timed_out"]and v["output_complete"]
 prep=obj("preparation/ACTUAL.json");assert prep["schema"]=="r47.query96.unroll.original128.preparation-actual.v1"and prep["exit_code"]==0 and prep["native_executed"]is False and not prep["timed_out"]and prep["error"]is None and prep["output_complete"]
 preparation=obj("preparation/REPORT.json");assert preparation["status"]=="PASS_EXACT_PAIRED128_CONTROLS_AST_COMPLETE_INVERSES_ONLY"and preparation["all_old_and_new_inputs_reread"]and not preparation["native_executed"]
 assert obj("prefix-proof/REPORT.json")["original3043_ids"]==list(range(3043))
 prefix=obj("prefix-proof/REPORT.json");assert prefix["selected128_ids"]==list(range(512,640))and prefix["source_cold_fact"]["all65_record_bytes_checked"]and prefix["source_cold_fact"]["all_stack_paths_recomputed"]
 paired=obj("controls/COMPLETE_BASELINE128_TO_PAIRED_CONTROLLER_INVERSE.json");assert paired["whole_before_utf8"].encode()==files["controls/baseline/NATIVE_DIAGNOSTIC128.original.py"]and paired["whole_after_utf8"].encode()==cr
 assert apply(paired["whole_before_utf8"],paired["edits"]).encode()==cr and apply(cr.decode(),paired["edits"],True)==paired["whole_before_utf8"]and defs(paired["whole_before_utf8"].encode())==defs(cr)
 binder=obj("controls/COMPLETE_BINDING_FORWARD_INVERSE.json");assert binder["whole_after_utf8"].encode()==files["controls/SOURCE_COLD_CLIENT_BINDING.py"]and apply(binder["whole_before_utf8"],binder["edits"])==binder["whole_after_utf8"]and apply(binder["whole_after_utf8"],binder["edits"],True)==binder["whole_before_utf8"]
 for name,relation in obj("controls/COMPLETE_PAIRED_METADATA_FORWARD_INVERSES.json")["revisions"].items():
  exact(relation["whole_before_utf8"].encode(),relation["before"]);exact(relation["whole_after_utf8"].encode(),relation["after"]);assert relation["whole_after_utf8"].encode()==files["controls/"+name]
 for name,relation in obj("analysis-controls/COMPLETE_ANALYSIS_METADATA_INVERSE.json")["files"].items():
  exact(relation["whole_before_utf8"].encode(),relation["before"]);exact(relation["whole_after_utf8"].encode(),relation["after"]);assert relation["whole_after_utf8"].encode()==files["analysis-controls/"+name]
 assert files["analysis-controls/READ_CPU_ATTRIBUTION.py"]==files["baseline/READ_CPU_ATTRIBUTION.py"]and files["controls/CPU_OBSERVER.py"]==files["baseline/CPU_OBSERVER.py"]
 return dict(schema="r47.original128.offline-metadata-readback.v1",status="PASS_ALL_EMBEDDED_ORIGINAL_BYTES_AND_CROSS_RECORD_BINDINGS",files=len(files),original_utf8_bytes=sum(map(len,files.values())),archive_index=pin(index_raw),decoded=pin(raw),compressed=pin(packed),original13_definitions_unchanged=True,all_controller_and_operator_inverses=True,diagnostic128_matched=128,aggregate=a["aggregate"],raw_events_owner_wire_embedded=False,raw_events_owner_wire_rehashed_by_this_offline_reader=False,original_full3043_qualification="TIMEOUT",elapsed_seconds=time.monotonic()-start)
def main():
 if len(sys.argv)==1:print(json.dumps(verify(Path(__file__).resolve().parent),sort_keys=True),flush=True);return
 assert len(sys.argv)==4
 b=Path(sys.argv[1]).read_bytes();assert pin(b)["sha256"]==sys.argv[2];q=json.loads(b);r=verify(Path(q["archive_root"]));out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False)
 rb=enc(r)
 with(out/"REPORT.json").open("xb")as f:f.write(rb);f.flush()
 assert(out/"REPORT.json").read_bytes()==rb
 print(json.dumps(dict(status=r["status"],report=dict(path=str(out/"REPORT.json"),**pin(rb)),files=r["files"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
