#!/usr/bin/env python3
"""Prepare the legal proxy observer with full180-file failed-observer inverse; execute no Tensor."""
from pathlib import Path
import ast,base64,hashlib,importlib.util,itertools,json,math,os,stat,sys,types,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
P=T/"tensor_masked_scatter_qualification_v1";Q=T/"tensor_masked_scatter_qualification_v2"
REF=B/"masked-scatter161-fixed-reference-v1";REFQ=T/"tensor_masked_scatter_reference_v1"
O=B/"masked-scatter1475-legal-proxy-qualification-preparation-v1"
PAYLOAD=C/"runtime-masked-scatter161-legal-proxy-qualification-inputs-zlib-v1.json"
PAYLOAD_SHA="e89a4030be3f0bad5bc282fc76115f72b3ca8f4e30024d04ef07f3728e07d590"
PARENT="d85b30481ba9f3d47e34b69092b653d8d9886685f5764019e113595ec5c79d39"
CONTRACT="fba90c7791e18291d984d1cd73346eb36428ad64f5e1f83428726d48433de796"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file "+str(p))
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"whole stable pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"one immutable input");WATCH[str(p)]=row
 return raw
def write(p,raw,mode=0o644):
 p.parent.mkdir(exist_ok=True,parents=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode);need(p.read_bytes()==raw,"entire source write")
def module(p,name,pin=None):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated unoptimized observer")
 need(not Q.exists()and not O.exists(),"create-only independent proxy preparation")
 packed=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(set(packed)=={"schema","codec","bytes","sha256","compressed_bytes","compressed_sha256","data_base64"}
      and packed["schema"]=="heptatorch.masked161.complete-proxy-preparation-transport.v1"
      and packed["codec"]=="zlib-base64"and packed["bytes"]==5233424
      and packed["sha256"]=="753ddc8294aa65122163a89de7e4c3bdeaf576b8f0a0dddbf4b0e9e06b3effe9","entire fixed decoded preparation input identity")
 compressed=base64.b64decode(packed["data_base64"],validate=True)
 need(len(compressed)==packed["compressed_bytes"]==467430
      and sha(compressed)==packed["compressed_sha256"]=="ea613c2e5bcaa1e13ba287c925df22ff56a182758dff9e4949dc4ddb6c5cfc27","whole compressed input")
 decoder=zlib.decompressobj();data_raw=decoder.decompress(compressed,5233425)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and len(data_raw)==packed["bytes"]and sha(data_raw)==packed["sha256"],
      "one complete bounded zlib stream, exact decoded bytes and full SHA")
 data=json.loads(data_raw);oldraw=read(P/"source-contract.json",PARENT);old=json.loads(oldraw)
 need(data["schema"]=="heptatorch.masked161.legal-proxy-source-preparation-input.v1"
      and data["parent_root"]==str(P)and data["root"]==str(Q)
      and data["parent_contract_sha256"]==PARENT
      and data["previous_complete_files"]==180,"exact complete failed-observer predecessor")
 need({p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(old["local_inputs"])|{"source-contract.json"},
      "complete preceding source census without extra or omitted source")
 originals={};modes={}
 for name,row in old["local_inputs"].items():
  raw=read(P/name,row["sha256"]);mode=stat.S_IMODE((P/name).stat().st_mode)
  need(len(raw)==row["bytes"]and mode==row["mode"],"whole original source size and physical mode")
  originals[name]=raw;modes[name]=mode
 need(len(originals)+1==180 and stat.S_IMODE((P/"source-contract.json").stat().st_mode)==420,
      "complete preceding180 files and exact contract mode")
 files=dict(originals);changes=data["changes"]
 need(set(changes)==set(data["replacements"])and len(changes)==10
      and set(changes)<=set(originals),"only ten declared whole-file changes")
 for name,row in changes.items():
  source=data["replacements"][name];after=source["text"].encode();before=originals[name]
  need(len(after)==source["bytes"]==row["derived_bytes"]
       and sha(after)==source["sha256"]==row["derived_sha256"]
       and len(before)==row["original_bytes"]and sha(before)==row["original_sha256"]
       and source["mode"]==modes[name],"complete before/after bytes and mode: "+name)
  need(row["origin"]=="before-proxy-v1/"+name and row["origin"]not in files,
       "separate complete unchanged predecessor body")
  forward=before.decode()
  for edit in row["edits"]:
   need(forward.count(edit["before"])==edit["count"],"complete forward occurrence: "+name)
   forward=forward.replace(edit["before"],edit["after"],edit["count"])
  need(forward.encode()==after,"whole new file reproduced: "+name)
  restored=after.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence: "+name)
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  need(restored.encode()==before,"whole failed-observer file restored: "+name)
  files[name]=after;files[row["origin"]]=before;modes[row["origin"]]=modes[name]
 need(sorted(set(originals)-set(changes))==data["unchanged_original_names"],
      "all169 unchanged preceding local files explicitly preserved")
 files["before-proxy-v1/source-contract.json"]=oldraw;modes["before-proxy-v1/source-contract.json"]=420
 need(set(data["additional"])=={"mutation_proxy_controls.py","mutation-proxy-successor-derivation.json",
      "history/native12bda-authority.json","history/native12bda-failure.json"},"exact four added source/history originals")
 for name,row in data["additional"].items():
  raw=row["text"].encode()
  need(name not in files and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and row["mode"]==384,
       "complete new fixed source/history bytes")
  files[name]=raw;modes[name]=row["mode"]
 lineage=json.loads(files["mutation-proxy-successor-derivation.json"])
 need(lineage["files"]==changes and lineage["previous_contract_sha256"]==PARENT
      and lineage["previous_complete_files"]==180 and lineage["previous_root"]==str(P),
      "whole predecessor inverse object")
 arena=json.loads(files["arena-framework-derivation.json"])
 oldarena=json.loads(originals["arena-framework-derivation.json"])
 need(set(arena["files"])==set(oldarena["files"])=={"gate.py","README.md"},"complete arena independent inverse domain")
 for name,row in arena["files"].items():
  need(row["before_file"]==oldarena["files"][name]["before_file"]
       and row["original_sha256"]==oldarena["files"][name]["original_sha256"]
       and row["edits"]==oldarena["files"][name]["edits"]+changes[name]["edits"]
       and row["derived_sha256"]==sha(files[name]),"entire arena historical chain extended exactly")
  restored=files[name].decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"all historical arena inverse occurrences")
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  need(restored.encode()==files[row["before_file"]]and sha(restored.encode())==row["original_sha256"],
       "complete original arena framework restored")
 refreport=json.loads(read(REF/"report.json","2a70ae13aeecef52e86ce78b421d400de98656a15aeddc672095a4f795c7e731"))
 need(refreport["cases"]==38472 and refreport["counts"]["success"]==30464
      and refreport["counts"]["rejected"]==8008 and refreport["counts"]["constructor_refusals"]==0,
      "actual original full masked_scatter reference result and constructor/operator distinction")
 recipes=module(REFQ/"cases.py","masked161_prepare_original_recipes","cd1ac22597f5b6835de00df518f86eedaf1e82a4f2169ed2790eb6385514f1bd")
 fixed=recipes.rows()
 need(len(fixed)==38472 and recipes.digest(fixed)=="27d2a9416ca75078719d6ef28aa54f067c96dc0a9ce19031cfb96a8720fd660b"
      and recipes.census(fixed)==refreport["matrix"],"entire immutable premeasurement case order")
 # Execute only unchanged stdlib observation helpers from the actual census,
 # plus the three complete validators. No HIA/product/Torch/session is loaded.
 validator_text=files["admit.py"].decode();validator_tree=ast.parse(validator_text)
 original_text=files["origins/full38472-census.py"].decode();original_tree=ast.parse(original_text)
 constants={"ROLES","FIELDS","WIDTHS","ROW_BASE","ROW_SUCCESS","ROW_REFUSAL"}
 helpers={"need","sha","snapshot_fingerprint","validate_snapshot","fixture_relationship","relation",
          "validate_fixture","same_without_version","validate_row"}
 nodes=[n for n in original_tree.body if isinstance(n,ast.FunctionDef)and n.name in helpers
        or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in constants for t in n.targets)]
 need({n.name for n in nodes if isinstance(n,ast.FunctionDef)}==helpers,"every complete original row helper")
 original_ns=dict(hashlib=hashlib,json=json,math=math,itertools=itertools)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"<whole-original-census-row-helpers>","exec",dont_inherit=True,optimize=0),original_ns)
 catalog=json.loads(files["fixed-reference-messages.json"])
 need(set(catalog)=={"category_counts","messages"}and len(catalog["messages"])==112
      and sum(row["cases"]for row in catalog["messages"])==8008,"whole112 actual original message classes")
 error_messages={row["message"]:row["category"]for row in catalog["messages"]}
 need(len(error_messages)==112,"no message normalization or merging")
 validator_ns=dict(need=need,ROLES=("self","mask","source"),ERROR_MESSAGES=error_messages,
                   REFERENCE_VALIDATOR=types.SimpleNamespace(**original_ns))
 for name in("reference_exception","reference_snapshots","reference_row"):
  nodes=[node for node in validator_tree.body if isinstance(node,ast.FunctionDef)and node.name==name]
  need(len(nodes)==1,"one whole pure observation validator "+name)
  exec(compile(ast.get_source_segment(validator_text,nodes[0]),"<frozen-masked161-reference-validator>","exec",dont_inherit=True,optimize=0),validator_ns)
 binding_nodes=[n for n in validator_tree.body if isinstance(n,ast.Assign)
                and any(isinstance(t,ast.Name)and t.id=="REFERENCE_BINDINGS"for t in n.targets)]
 need(len(binding_nodes)==1,"complete frozen input-binding population")
 expected_bindings=ast.literal_eval(binding_nodes[0].value)
 h=hashlib.sha256();bytes_seen=0;rows={};seen=0;output_elements=0;empty_outputs=0
 errors={"RuntimeError":0};statuses={2:0,7:0};snapshots=0;raw_bool_cases=0;outer_gap_cases=0
 messages={};error_categories={};bindings={};live_success=0;planned_snapshots=0;successful_batches=0
 release_orders={"alias_then_output":0,"output_then_alias":0};input_public_references=0
 observation_path=REF/"observations.jsonl";stream_before=observation_path.lstat()
 with observation_path.open("rb")as f:
  for raw in f:
   h.update(raw);bytes_seen+=len(raw);need(raw.endswith(b"\n"),"complete original observation terminator")
   row=json.loads(raw);spec=row["spec"]
   need(seen<len(fixed)and spec==fixed[seen],"all original observation specifications in exact order")
   count=validator_ns["reference_row"](row);success=row["status"]=="SUCCESS"
   group=seen//24
   item=rows.setdefault(group,dict(index=group,case_start=group*24,case_stop=group*24+24,
      cases=0,success=0,rejected=0,input_public_references=0,successful_batches=0,
      planned_native_snapshot_comparisons=0))
   seen+=1;item["cases"]+=1;item["success"if success else"rejected"]+=1
   inputs=sum(binding["kind"]!="same"for binding in spec["bindings"].values())
   item["input_public_references"]+=inputs;input_public_references+=inputs
   snapshots+=count;need(count==sum(1 for _ in validator_ns["reference_snapshots"](row)),"every original snapshot counted once")
   binding_key=json.dumps(spec["bindings"],sort_keys=True,separators=(",",":"))
   bindings[binding_key]=bindings.get(binding_key,0)+1
   native_captures=43 if success else 9
   item["planned_native_snapshot_comparisons"]+=native_captures;planned_snapshots+=native_captures
   if success:
    need(type(row["output"]["numel"])is int and 0<=row["output"]["numel"]<=258,
         "every successful fixed output fits the independent rank1 proxy dimension bound")
    output_elements+=row["output"]["numel"];empty_outputs+=int(row["output"]["numel"]==0)
    release_orders[row["release_order"]]+=1;live_success+=1
    if live_success==24:item["successful_batches"]+=1;live_success=0
   else:
    need(row["status"]=="REJECTED"and row["error_type"]in errors,"only original RuntimeError observations")
    errors[row["error_type"]]+=1;statuses[validator_ns["reference_exception"](row)]+=1
    message=row["message"];messages[message]=messages.get(message,0)+1
    category=error_messages[message];error_categories[category]=error_categories.get(category,0)+1
    if live_success:item["successful_batches"]+=1;live_success=0
   if spec["category"]=="rawBool_layout_tail_cross":
    need(success and row["output"]["dtype"]=="torch.bool"
         and all(byte in(0,1)for byte in bytes.fromhex(row["output"]["physical_hex"])),
         "all actual raw-Bool outputs retain their exact canonical physical bytes")
    raw_bool_cases+=1
    outer_gap_cases+=int(spec["details"]["inner_length"]==65
                         and spec["details"]["self_layout"]in("outer_gap","outer_gap_offset"))
   if seen%24==0:
    if live_success:item["successful_batches"]+=1;live_success=0
    successful_batches+=item["successful_batches"]
 fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
 need(fields(stream_before)==fields(observation_path.lstat())and seen==38472 and len(rows)==1603
      and bytes_seen==747375996 and h.hexdigest()=="8cedd2ba320d2a11ce609ee0b27332557b56f248c9add2b0e61dc576a69fe27a",
      "entire stable original reference stream")
 need(errors=={"RuntimeError":8008}and statuses=={2:7888,7:120}
      and empty_outputs==4376 and input_public_references==112022 and snapshots==1114288
      and raw_bool_cases==3136 and outer_gap_cases==56 and bindings==expected_bindings,
      "all original exceptions, empty outputs, three-input references and snapshots")
 need(messages=={row["message"]:row["cases"]for row in catalog["messages"]}
      and error_categories==catalog["category_counts"],"all112 original messages and8008 unmodified instances")
 need(planned_snapshots==1382024 and successful_batches==1507 and live_success==0
      and release_orders=={"alias_then_output":15232,"output_then_alias":15232},
      "exact planned repeated observations/batches and actual alternating release order")
 census_rows=[rows[i]for i in range(1603)];group_observation_plan=[]
 for row in census_rows:
  need(row["cases"]==24 and row["success"]+row["rejected"]==24,"complete original24-case groups")
  group_observation_plan.append(dict(index=row["index"],successful_batches=row.pop("successful_batches"),
       planned_native_snapshot_comparisons=row.pop("planned_native_snapshot_comparisons")))
  row["committed_descriptor_requests"]=row["input_public_references"]+6*row["success"]
 census=dict(schema="heptatorch.masked161.fixed-reference-request-highwater.v1",
   cases=38472,groups=1603,reference_sha256=h.hexdigest(),reference_bytes=bytes_seen,
   maximum_success=max(x["success"]for x in census_rows),
   maximum_committed_descriptor_requests=max(x["committed_descriptor_requests"]for x in census_rows),
   groups_requiring_second_page=sum(x["committed_descriptor_requests"]>=256 for x in census_rows),
   conditional_max_pages=max(x["committed_descriptor_requests"]//256+1 for x in census_rows),
   descriptor_slots_per_success=6,empty_output_cases=empty_outputs,input_public_references=input_public_references,
   reference_snapshot_count=snapshots,planned_native_snapshot_comparisons=planned_snapshots,
   planned_successful_batches=successful_batches,planned_group_observations=group_observation_plan,
   request_bound_is_not_native_allocator_observation=True,rows=census_rows)
 need(census["maximum_committed_descriptor_requests"]<=216 and census["conditional_max_pages"]==1
      and census["groups_requiring_second_page"]==0
      and sum(row["success"]for row in census_rows)==30464
      and sum(row["committed_descriptor_requests"]for row in census_rows)==294806,
      "actual fixed request census within the separate216 descriptor bound")
 need(js(census)==files["descriptor-highwater-census.json"],"entire new highwater file equals independently recomputed frozen reference census")
 source=data["contract"];contract_raw=source["text"].encode()
 need(len(contract_raw)==source["bytes"]and sha(contract_raw)==source["sha256"]==CONTRACT
      and source["mode"]==420,"whole presealed new195-file contract")
 contract=json.loads(contract_raw)
 need(len(files)==data["local_inputs"]==194 and len(files)+1==data["complete_source_files"]==195
      and contract["local_inputs"]=={name:dict(bytes=len(raw),sha256=sha(raw),mode=modes[name])for name,raw in sorted(files.items())},
      "all194 complete source byte/mode bindings and one contract")
 need(contract["candidate"]==old["candidate"]and contract["reference_files"]==old["reference_files"]
      and contract["reference_observations_sha256"]==old["reference_observations_sha256"]
      and contract["actual_source_request"]==old["actual_source_request"]
      and contract["actual_cold_request"]==old["actual_cold_request"]
      and contract["actual_reference_request"]==old["actual_reference_request"],
      "product/source/cold and fixed reference identities are unchanged")
 need(files["native.py"]==originals["native.py"]and files["cases.py"]==originals["cases.py"]
      and files["arena.py"]==originals["arena.py"]and files["arena_controls.py"]==originals["arena_controls.py"],
      "whole original native transport, cases and all arena predicates unchanged")
 review=contract["own_source_and_cold_review"]
 need(set(review)=={"path","bytes","sha256","git_blob_sha1"}
      and review["path"]==str(C/"runtime-copy-root-verified-masked-scatter1475-own-cold-v1.json"),
      "actual independent source and completed own cold root review, never old runtime credit")
 need(len(read(review["path"],review["sha256"]))==review["bytes"],"complete actual root verification text")
 for key,path,pin in(
  ("actual_source_request",B/"tensor-masked-scatter1475-draft-v1/source-v4/actual-authority-raw-v1.json",
   "49c2d8d76665eefc480ca47df2b9135a5c4f1f35ff45368b61a2d514f8d7d4e6"),
  ("actual_cold_request",B/"tensor-masked-scatter1475-draft-v1/native-build-v4/actual-authority-raw-v1.json",
   "7f9e4976bf540a76991a832863e8a3a6454b2399d36e16dc6cccf57d81d6ac3d"),
  ("actual_reference_request",C/"runtime-masked-scatter161-fixed38472-reference-v1-actual-authority.json",
   "eaf74dd1b304ffa0dcd66f6a17ce6cc27309624b96e3df2e1e18719a0a43b29b")):
  original=json.loads(read(path,pin))
  need(original["schema"]=="heptatorch.original-H-authority.v1"and original["request"]==contract[key],
       "whole exact original actual request frozen before new SOURCE admission")
 reference_files={}
 for p in sorted(REF.rglob("*")):
  if p.is_file():
   raw=read(p);reference_files[p.relative_to(REF).as_posix()]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
 need(reference_files==contract["reference_files"],"entire original reference directory byte/mode census, no added or omitted record")
 Q.mkdir();O.mkdir()
 for name,raw in files.items():write(Q/name,raw,modes[name])
 write(Q/"source-contract.json",contract_raw,420)
 for name,raw in files.items():
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 admit=module(Q/"admit.py","masked161_proxy_prepare_local",sha(files["admit.py"]))
 actual,ledger=admit.verify_local(CONTRACT);need(actual==contract,"complete new195 local source verifier")
 gate=admit.module(Q/"gate.py","masked161_proxy_prepare_gate",sha(files["gate.py"]),ledger)
 need(gate.ACTIONS=={"masked_scatter":1}and len(gate.SNAPSHOT_FIELDS)==17,
      "same operation and every complete observation field")
 current_arena_proof=gate.arena.verify_source(Q)
 need(current_arena_proof["original_gate_full_inverse"]is True
      and current_arena_proof["numerical_or_native_sources_changed"]is False,
      "unchanged arena observer independently verifies the new active full-file chain")
 admit.finish_inputs(ledger)
 for p,(raw,mode)in WATCH.items():need(read(p,sha(raw))==raw and stat.S_IMODE(Path(p).stat().st_mode)==mode,"all original bytes/modes unchanged")
 report=dict(status="PASS_COMPLETE_MASKED_SCATTER161_LEGAL_PROXY_PREPARATION_ONLY",
  source_contract_sha256=CONTRACT,files=len(files)+1,previous_complete_files=180,
  whole_file_changes=sorted(changes),whole_inverse=True,all_python_compile=True,
  original_native_capture_unchanged=True,unchanged_native_capture_sha256=sha(files["native.py"]),
  original_arena_unchanged=sha(files["arena.py"])=="9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
  current_arena_complete_historical_inverse=current_arena_proof,
  reference_cases=38472,groups=1603,reference_successes=30464,reference_rejections=8008,
  output_elements=output_elements,empty_output_cases=empty_outputs,
  reference_error_types=errors,reference_refusal_status_counts=statuses,reference_snapshots=snapshots,
  raw_Bool_characterization_cases=raw_bool_cases,outer_gap65_cases=outer_gap_cases,
  input_public_references=input_public_references,reference_bindings=bindings,release_orders=release_orders,
  protocol_refusals=85,late_transactions_included=8,planned_native_snapshot_comparisons=planned_snapshots,
  preserved_original_snapshot_comparisons=1260168,additional_proxy_snapshot_comparisons=121856,
  planned_successful_batches=successful_batches,proxy_dimension_upper_bound=258,
  planned_proxy_aliases=30464,planned_proxy_frames=4521,planned_proxy_owner_observations=16577,
  native_planned_counts_are_actual_results=False,source_control_refusals_required=700,
  original_source_control_refusals_required=585,additional_proxy_source_refusals_required=115,
  first_native_failed=True,first_failed_frame_after_Owner_available=False,
  source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,HIA_interpreted=False)
 write(O/"report.json",js(report));write(O/"source-manifest.json",js(contract["local_inputs"]))
 write(O/"input-inventory.json",js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}))
 write(O/"prepare.py",read(Path(__file__)))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
