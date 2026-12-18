#!/usr/bin/env python3
"""Independently read the complete original Int64 reports with exact integers and unchanged reference/numeric predicates."""
import argparse,ast,base64,decimal,hashlib,json,stat,sys,textwrap,types,zlib
from pathlib import Path
BOUND={}
EMPTY=hashlib.sha256(b"").hexdigest()
AUDIT=dict(process_attempts=0,torch_import_attempts=0,network_attempts=0)
JOB="1a288340cbd-774e-4acb"
SOURCE=dict(bytes=11127081,sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")
IMAGE=dict(bytes=12533760,sha256="37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3")
def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stable(path):
    path = Path(path)
    a = path.lstat()
    need(path.is_absolute() and path.resolve() == path and not path.is_symlink()
         and stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "ordinary complete input " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole read " + str(path))
    return raw

def bind(path, wanted=None):
    path = Path(path).absolute()
    raw = stable(path)
    got = pin(raw)
    need(wanted is None or got == wanted, "complete fixed bytes " + str(path))
    need(str(path) not in BOUND or BOUND[str(path)] == got, "input identity changed " + str(path))
    BOUND[str(path)] = got
    return raw

def reject_constant(value):
    raise ValueError("non-finite JSON token " + value)

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object member " + key)
        result[key] = value
    return result

def parse(raw, exact_numbers=False):
    return json.loads(raw, parse_int=int,
                      parse_float=decimal.Decimal if exact_numbers else float,
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)
    need(stable(path) == raw, "complete output readback " + str(path))

def save_json(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def process_ok(receipt, label):
    need(receipt.get("started") is True and receipt.get("exit_code") == 0
         and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
         and receipt.get("stderr_bytes") == 0 and receipt.get("stderr_sha256") == EMPTY,
         "complete original successful process " + label)
    need(not any(receipt.get(k) for k in ("timed_out", "forced_cleanup", "execution_error",
         "resource_violation", "cleanup_errors", "terminated_process_groups",
         "running_descendants_after_cleanup")), "original process limits and cleanup " + label)

def stream_ok(raw, receipt, stream, label):
    need(pin(raw) == dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]),
         "entire original process " + stream + " " + label)

def unwrap_response(raw):
    response = parse(raw)
    need(not response.get("isError"), "successful original tool response")
    if isinstance(response.get("structuredContent"), dict):
        return response["structuredContent"]
    values = [x["text"] for x in response["content"] if x["type"] == "text"]
    need(len(values) == 1, "one complete original response payload")
    return parse(values[0])

def function(raw, name):
    source = raw.decode()
    nodes = [node for node in ast.parse(source).body
             if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete original function " + name)
    return ast.get_source_segment(source, nodes[0]).encode()

def big_integer_count(value):
    count = 0
    pending = [value]
    while pending:
        current = pending.pop()
        if type(current) is int:
            count += abs(current) > (1 << 53)
        elif isinstance(current, dict):
            pending.extend(current.values())
        elif isinstance(current, list):
            pending.extend(current)
    return count


def simple(value):
 return {k:value[k] for k in ("bytes","sha256")}

def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("data-only original94 join forbids processes")
 if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
  AUDIT["torch_import_attempts"]+=1;raise RuntimeError("data-only original94 join forbids Torch")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("data-only original94 join forbids network")

def nested_function(raw, name):
 source=raw.decode();nodes=[node for node in ast.walk(ast.parse(source)) if isinstance(node,ast.FunctionDef) and node.name==name]
 need(len(nodes)==1,"one complete original function at its actual lexical depth "+name)
 return ast.get_source_segment(source,nodes[0]).encode()

def apply_whole_inverse(original,derived,proof,label):
 need(pin(original)==simple(proof.get("original",proof.get("basis"))) and pin(derived)==simple(proof.get("derived",proof.get("effective"))),"complete inverse endpoints "+label)
 current=original.decode()
 for edit in proof["edits"]:
  before,after,count=edit["before"],edit["after"],edit["count"]
  need(before!=after and current.count(before)==count,"exact original edit count "+label)
  current=current.replace(before,after)
 need(current.encode()==derived,"all effective source bytes "+label)
 for edit in reversed(proof["edits"]):
  need(current.count(edit["after"])==edit["count"],"exact complete inverse count "+label)
  current=current.replace(edit["after"],edit["before"])
 need(current.encode()==original,"every complete original source byte restored "+label)
 return dict(label=label,original=pin(original),derived=pin(derived),edits=len(proof["edits"]),complete_inverse=True)

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized standard-library-only reader")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=bind(a.config);need(pin(raw)["sha256"]==a.config_sha256,"whole frozen execution configuration");C=parse(raw)
 bind(Path(__file__).resolve(),C["reader"]);sys.addaudithook(audit)
 root=Path(C["restoration_root"]);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 restoration_raw=bind(root/"restoration-report.json",C["restoration_report"]);restoration=parse(restoration_raw)
 need(restoration["status"]=="PASS_ALL33_ORIGINAL_CHUNKS_FOUR_COMPLETE_REPORTS_AND_WHOLE_CUSTODY","entire original transport restoration")
 inputs={name:bind(root/"inputs"/name,row["raw"]) for name,row in C["input_files"].items()}
 for name in ("need","pin","stable","bind","reject_constant","unique_pairs","parse","save","save_json","save_json","process_ok","stream_ok","unwrap_response","function","big_integer_count"):
  need(function(bind(Path(__file__).resolve()),name)==function(inputs["basis-binary96-reader.py"],name),"whole original lossless helper "+name)
 restored={}
 definitions=parse(inputs["complete-transport-index.json"])["definitions"]
 for d in definitions:restored[d["name"]]=bind(root/"restored"/d["name"],d["raw"])
 bundle=parse(restored["complete-source-case-reports-and-streams.json"]);need(isinstance(bundle,list) and len(bundle)==681,"all681 original complete members")
 members={};physical={};member_rows=[]
 for row in bundle:
  need(set(row)=={"name","path","pin","text"} and isinstance(row["text"],str),"whole original text member")
  name=row["name"];need(name not in members and not Path(name).is_absolute() and ".." not in Path(name).parts,"unique bounded member")
  value=row["text"].encode();need(pin(value)==row["pin"],"every complete original member")
  need(row["path"] not in physical or physical[row["path"]]==value,"one complete original physical member")
  members[name]=value;physical[row["path"]]=value;member_rows.append(dict(name=name,path=row["path"],pin=pin(value)))
 outer_raw=inputs["actual/outer-report.json"];outer=parse(outer_raw,True)
 need(outer["status"]=="PASS_ORIGINAL94_A38_NATIVE_PURE_AND_FIXED92_STRICT" and outer["source"]==SOURCE and outer["native"]==IMAGE,"original a38 image scope")
 need((outer["cases"],outer["reference_cases"],outer["numeric_forwards"],outer["values"],outer["matmul_refusals"],outer["resource_controls"],outer["UInt64_factory_only_controls"],outer["native_Torch_fields"],outer["frames"],outer["Owner_endpoints"])==(94,92,80,351,11,2,1,3668,1725,3450),"all original94 population counts")
 need(outer["all_complete_inputs_unchanged"] and outer["original_raw_replay_complete"] and not outer["actual_reference_rerun"] and not outer["old_unknown_jobs_replayed"] and not outer["previous_numerical_qualification_transferred"] and not outer["default_runtime_promoted"],"all original execution boundaries")
 def unwrap(raw):
  value=parse(raw,True)
  return value if "content" not in value else unwrap_response(raw)
 terminal=unwrap(inputs["actual/authoritative-terminal.json"])
 need(terminal["job_id"]==JOB and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"] and not terminal["cancelled"] and not terminal["timed_out"] and not terminal["automatic_retry"],"same authoritative original native94 durable terminal")
 pages=[unwrap(inputs["actual/streams-page0.json"]),unwrap(inputs["actual/streams-page1.json"])]
 cursor=0;stdout=b""
 for page in pages:
  need(page["job_id"]==JOB and page["stdout"]["offset"]==cursor and page["stderr"]["offset"]==0 and page["stderr"]["next_offset"]==0 and page["stderr"]["eof"],"all exact durable stream byte offsets")
  data=bytes.fromhex(page["stdout"]["bytes_hex"]);need(data==page["stdout"]["text"].encode() and cursor+len(data)==page["stdout"]["next_offset"],"every durable stdout byte")
  stdout+=data;cursor=page["stdout"]["next_offset"]
 need(cursor==24662 and pages[-1]["stdout"]["eof"] and stdout==inputs["actual/stdout"] and inputs["actual/stderr"]==b"" and terminal["log_bytes"]==dict(stdout=dict(seen=24662,stored=24662),stderr=dict(seen=0,stored=0)),"whole final durable EOF and exact two original streams")
 runtime_raw=members["gate/runtime/report.json"];need(pin(runtime_raw)==outer["complete_runtime"],"whole original runtime coordinator")
 runtime=parse(runtime_raw,True);need(runtime["status"]=="PASS_NEW3397_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT" and runtime["all_inputs_unchanged"] and runtime["original_raw_replay_complete"] and not runtime["actual_reference_rerun"],"whole original runtime success")
 process_rows=[]
 def process(label,prefix,receipt):
  intent=parse(members[prefix+"/request.json"],True);original=parse(members[prefix+"/receipt.json"],True);runner=parse(members[prefix+"/runner.json"],True)
  need(original==runner==receipt and intent["argv"]==receipt["argv"],"whole original request receipt and terminal "+label)
  if "timeout_seconds" in intent:need(intent["timeout_seconds"]==receipt["timeout_seconds"],"whole original deadline "+label)
  process_ok(receipt,label)
  for stream in ("stdout","stderr"):stream_ok(members[prefix+"/runner."+stream],receipt,stream,label)
  need(receipt["argv"][1:4]==["-I","-S","-B"] and receipt["pid"]>0,"original isolated actual child "+label)
  process_rows.append(dict(label=label,pid=receipt["pid"],argv=receipt["argv"],timeout_seconds=receipt["timeout_seconds"],receipt=pin(members[prefix+"/receipt.json"]),stdout=pin(members[prefix+"/runner.stdout"]),stderr=pin(members[prefix+"/runner.stderr"])))
 for row in outer["processes"]:process(row["label"],"gate/controls/"+row["label"],row["process"])
 for label,receipt in runtime["processes"].items():process(label,"gate/runtime/processes/"+label,receipt)
 need(len(process_rows)==9,"both outer plus all seven original runtime processes")
 tree_raw=members["launcher/complete-output-tree.json"];need(pin(tree_raw)==outer["complete_output_tree"]["identity"],"whole original2160 file census")
 tree=parse(tree_raw);need(len(tree)==2160,"all original2160 physical entries")
 for name,value in members.items():
  if name.startswith("gate/"):need(name[5:] in tree and pin(value)==simple(tree[name[5:]]),"complete member agrees with original physical census")
 n_raw=restored["native94/report.json"];p_raw=restored["pure94/report.json"];strict_raw=restored["strict92/report.json"]
 n=parse(n_raw,True);pure=parse(p_raw,True);strict=parse(strict_raw,True)
 need(n["status"]=="PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER" and n["cases"]==len(n["rows"])==94 and n["failed_cases"]==[] and n["frames"]==1725 and n["complete_Owner_endpoints"]==3450 and n["source"]==SOURCE and n["native"]==IMAGE and n["native_executed"] and not n["Torch_executed"],"whole original actual native94 report")
 need(pure["status"]=="PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==94 and pure["frames"]==1725 and pure["Owner_endpoints"]==3450 and pure["physical_files"]==1113 and pure["logical_Owner_bytes"]==2345924544 and pure["source"]==SOURCE and pure["native"]==IMAGE and pure["original_report"]==pin(n_raw) and pure["all_inputs_unchanged"] and pure["complete_original_case_reports_equal"] and not pure["native_executed"] and not pure["Torch_executed"] and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),"whole original independent physical replay")
 case_rows=[]
 for i,nr in enumerate(n["rows"]):
  native_name="gate/runtime/native94/%02d/report.json"%i;pure_name="gate/runtime/pure94/%02d/report.json"%i
  nb=members[native_name];pb=members[pure_name]
  need(parse(nb,True)==parse(pb,True)==nr,"every entire independent original case report equals native aggregate")
  pr=pure["rows"][i];need(pr["index"]==i and pr["name"]==nr["name"] and pr["original_case_report"]==pin(nb) and pr["original_actual_native_pid"]==nr["actual_pid"] and pr["frames"]==nr["frames"] and not pr["new_native_executed"],"each original pure row binds complete native result")
  case_rows.append(dict(index=i,name=nr["name"],native=pin(nb),pure=pin(pb),frames=nr["frames"],native_pid=nr["actual_pid"]))
 need(sum(x["frames"] for x in case_rows)==1725,"whole original case frame population")
 capsule_raw=inputs["source-capsule.json"];need(pin(capsule_raw)==outer["source_capsule"],"whole original55-file source capsule")
 capsule=parse(capsule_raw);need(len(capsule["files"])==55 and pin(capsule["config"]["text"].encode())==capsule["config"]["pin"]==outer["config"],"whole original source configuration")
 source_bytes={}
 for name,row in capsule["files"].items():
  value=row["text"].encode();need(pin(value)==row["pin"],"each whole original capsule source")
  source_bytes[name]=value
 config=parse(capsule["config"]["text"]);need(config["source"]==SOURCE and config["image"]==IMAGE and config["products_per_build"]==94 and config["units_planned"]==29,"whole frozen original image admission config")
 cold=runtime["complete_current_cold_admission"]
 need(cold["status"]=="PASS_SHARED_A38_ORIGINAL_COLD_READER_AND_BOTH94_PRODUCTS" and cold["source"]==SOURCE and cold["native"]==IMAGE and cold["all_inputs_unchanged"] and cold["complete_products_and_modes_identical"] and cold["original_shared_object_link_stack_process_predicates_executed"] and not cold["numerical_qualification_transferred"] and not cold["native_application_executed"] and not cold["Torch_executed"],"entire original paired cold scope and predicates")
 allbytes=[*members.values(),*source_bytes.values(),*inputs.values()]
 pin_lookup={}
 for value in allbytes:pin_lookup.setdefault((len(value),hashlib.sha256(value).hexdigest()),value)
 inverse_rows=[]
 def prove(proof,label):
  before=simple(proof.get("original",proof.get("basis")));after=simple(proof.get("derived",proof.get("effective")))
  bk=(before["bytes"],before["sha256"]);ak=(after["bytes"],after["sha256"])
  need(bk in pin_lookup and ak in pin_lookup,"whole inverse sources actually retained "+label)
  inverse_rows.append(apply_whole_inverse(pin_lookup[bk],pin_lookup[ak],proof,label))
 adapters=parse(source_bytes["tests/int64_matmul3397_r151_v1/adapter-inverses.json"])
 for name,row in adapters["files"].items():prove(row,"suite/"+name)
 for label in adapters["unchanged_whole_resource_functions"]:
  name,fn=label.split(":");before=source_bytes["tests/int64_matmul3033_v1/"+name];after=source_bytes["tests/int64_matmul3397_r151_v1/"+name]
  need(nested_function(before,fn)==nested_function(after,fn),"entire original process/resource function retained "+label)
 for name in ("gate/runtime/native-source/observer-inverse.json","gate/runtime/prepared/pure-producer/pure-inverse.json","gate/runtime/strict-source/source-inverse.json","gate/runtime/prepared/native-producer/image-adaptation-inverse.json","gate/runtime/prepared/strict-producer/image-adaptation-inverse.json"):prove(parse(members[name]),name)
 admission=parse(members["gate/runtime/prepared/source-admission.json"])
 need(admission["status"]=="PASS_NEW3397_COMPLETE_SOURCE_ADAPTATION_ONLY" and admission["complete_current_cold_admission"]==cold and not admission["numerical_executed"] and not admission["Torch_executed"],"whole original source-only admission")
 source_check_raw=members["gate/source-check/report.json"];need(pin(source_check_raw)==outer["source_check"],"whole original all10 source contracts")
 source_check=parse(source_check_raw);need(source_check["status"]=="PASS_COMPLETE3397_SUITE_SOURCE_FORMAT_ONLY" and len(source_check["complete_original_view_contracts"])==10 and source_check["case_plan"]==pin(members["gate/runtime/native-source/cases.json"]),"all original complete source contracts retained")
 plan=parse(members["gate/runtime/native-source/cases.json"],True)
 source_index=parse(members["gate/runtime/native-source/source-index.json"])
 need(set(name[len("gate/runtime/native-source/"):] for name in members if name.startswith("gate/runtime/native-source/"))==set(source_index["files"])|{"source-index.json"},"whole original native observer source census")
 for name,want in source_index["files"].items():need(pin(members["gate/runtime/native-source/"+name])==simple(want),"every complete original native source")
 oldroot=str(Path(outer["complete_output_tree"]["path"]).parent)
 known_pins={path:pin(value) for path,value in physical.items()}
 for name,row in tree.items():known_pins[oldroot+"/gate/"+name]=simple(row)
 for name,row in capsule["files"].items():known_pins[oldroot+"/repository/"+name]=row["pin"]
 known_pins[oldroot+"/config.json"]=capsule["config"]["pin"];known_pins[oldroot+"/source-capsule.json"]=pin(capsule_raw)
 for path,want in n["inputs"].items():
  if path==config["build_directory"]+"/build.json":need(simple(want)==config["build_report"],"whole original cold build identity")
  elif path==config["build_directory"]+"/runtime.hepta":need(simple(want)==SOURCE,"whole original HIA source identity")
  elif path==config["build_directory"]+"/heptatorch":need(simple(want)==IMAGE,"whole original ELF identity")
  else:need(path in known_pins and known_pins[path]==simple(want),"native source input whole bytes retained")
  known_pins[path]=simple(want)
 for path,want in pure["inputs"].items():need(path in known_pins and known_pins[path]==simple(want),"every original1134 pure source/data input matches complete census")
 custody_raw=bind(root/"restored/complete-private-custody.json",dict(bytes=12636109,sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"))
 custody=parse(custody_raw,True);need(custody["files"]==len(custody["whole_private_installation"])==17467 and custody["official_members"]==len(custody["whole_official_member_comparisons"])==12567 and custody["logical_bytes"]==1143467578 and custody["original_file_modes_and_all_single_links_checked"] and custody["all_complete_inputs_unchanged"],"whole original private and official custody census")
 reference_map=parse(inputs["reference-map.json"]);reference={path:inputs[name] for path,name in reference_map.items()}
 refroot="/data/heptatorch-int64-matmul92-fixed-reference-v1/actual92"
 reference[refroot+"/actual-provenance/matmul-report.json"]=inputs["fixed92-reference.json"]
 reference["/data/heptatorch-int64-matmul92-fixed-reference-v1/source/cases.json"]=inputs["fixed92-cases.json"]
 suite=parse(reference[refroot+"/report.json"],True)
 relocations=parse(members["gate/runtime/strict-source/reference-relocations.json"])
 for side in ("before","after"):
  need(simple(suite[side])==pin(custody_raw),"both original full custody endpoints")
  reference[suite[side]["path"]]=custody_raw
  reference[relocations.get(suite[side]["path"],suite[side]["path"])]=custody_raw
 report=dict(failures=[],inputs={},relocation_uses={})
 def bind_reference(path,expected=None):
  original=str(path);selected=relocations.get(original,original)
  need(selected in reference or original in reference,"every complete original reference source retained "+original)
  value=reference[selected] if selected in reference else reference[original]
  if expected is not None:need(pin(value)==simple(expected),"whole original reference pin "+original)
  report["inputs"][original]=pin(value)
  if selected!=original:report["relocation_uses"][original]=selected
  return value
 strict_code=members["gate/runtime/strict-source/compare.py"].decode()
 need(strict_code==inputs["strict-compare.py"].decode(),"whole original complete strict comparator unchanged")
 def block(start,end):
  need(strict_code.count(start)==strict_code.count(end)==1,"one exact original comparison block")
  raw=strict_code[strict_code.index(start):strict_code.index(end)]
  return raw,textwrap.dedent(raw)
 ref_raw,ref_block=block('        suite_raw=bind(a.reference/"report.json"', '        fields=(')
 compare_raw,compare_block=block('        fields=(', '        report.update(rows=rows')
 need(pin(ref_raw.encode())==C["reference_block"] and pin(compare_raw.encode())==C["numeric_block"],"complete original reference and all14-field numeric blocks")
 ns=dict(need=need,pin=pin,simple=simple,bind=bind_reference,json=types.SimpleNamespace(loads=lambda b:parse(b,True)),a=types.SimpleNamespace(reference=Path(refroot)),relocations=relocations,plan=plan,n=n,report=report)
 exec(compile(ref_block,"<entire-original-fixed92-provenance-and-custody-block>","exec",dont_inherit=True,optimize=0),ns)
 exec(compile(compare_block,"<entire-original94-14-field-compare-block>","exec",dont_inherit=True,optimize=0),ns)
 need(not report["failures"] and ns["rows"]==strict["rows"] and ns["field_count"]==3668 and (ns["successes"],ns["exceptions"],ns["grad"],ns["values"],ns["resources"],ns["ref_index"],ns["factories"])==(80,11,0,351,2,92,1),"entire original integer-lossless strict results unchanged")
 need(strict["status"]=="PASS_ALL80_INT64_FORWARD351_VALUES_AND_ALL94_EXPLICIT_SCOPES_WITH_FIXED_TORCH92" and strict["failures"]==[] and strict["all11_original_predicates"] and strict["entire_before_after_custody_equal"] and strict["original_native"]==pin(n_raw) and strict["independent_pure_report"]==pin(p_raw) and strict["actual_reference"]==pin(inputs["fixed92-reference.json"]) and strict["original_provenance"]==pin(ns["prov_raw"]),"whole previously executed original strict report bindings")
 big=big_integer_count(n)+big_integer_count(ns["t"]);need(big>0,"actual wide integer tokens processed losslessly")
 for path,want in BOUND.items():need(pin(stable(path))==want,"every complete reader input reread")
 need(AUDIT==dict(process_attempts=0,torch_import_attempts=0,network_attempts=0),"data-only source/numeric readback")
 result=dict(schema="heptatorch.original-int6494.full-lossless-readback.r153.v1",status="PASS_ORIGINAL94_ALL_COMPLETE_REPORTS_SOURCE_INVERSES_PROCESS_EOF_AND_UNCHANGED14_FIELD_COMPARISON",
  original_job=JOB,source=SOURCE,native=IMAGE,cases=94,numeric_forward_cases=80,forward_values=351,matmul_refusals=11,resource_controls=2,UInt64_factory_only_controls=1,reference_cases=92,
  snapshots=262,fields=3668,differences=[],frames=1725,Owner_endpoints=3450,physical_replay_files=1113,logical_Owner_bytes=2345924544,
  source_capsule_files=55,complete_text_artifact_members=681,whole_physical_census_files=2160,all188_individual_case_reports_exact=True,individual_cases=case_rows,
  exact_original_processes=process_rows,all9_complete_original_stdout_stderr_and_request_receipts=True,whole_source_inverse_checks=inverse_rows,
  whole_original_reference_block=pin(ref_raw.encode()),whole_original_numeric_block=pin(compare_raw.encode()),whole_strict_comparator=pin(strict_code.encode()),
  original_native=pin(n_raw),original_pure=pin(p_raw),original_strict=pin(strict_raw),original_fixed_reference=pin(inputs["fixed92-reference.json"]),original_provenance=pin(ns["prov_raw"]),
  complete_private_custody=pin(custody_raw),private_files=17467,official_members=12567,private_logical_bytes=1143467578,
  exact_integer_tokens_above53_bits=big,integer_and_decimal_lossless=True,all_original_input_bytes_reread=True,complete_reference_inputs=report["inputs"],
  restored_input_manifest=pin(restoration_raw),complete_member_index=member_rows,inputs=BOUND,audit=AUDIT,
  native_executed=False,Torch_executed=False,new_private_environment_scan=False,original_physical_replay_not_rerun=True,full_pytorch_rewrite_complete=False,
  source_domain_metadata_not_relabelled_as_new_numerical_tests=True,scope="same completed a38/37a original94 and fixed92; no qualification transferred to sub3398")
 save_json(out/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","cases","numeric_forward_cases","forward_values","fields","frames","Owner_endpoints","exact_integer_tokens_above53_bits","audit")}),flush=True)
if __name__=="__main__":main()
