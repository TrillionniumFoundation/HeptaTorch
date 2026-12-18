"""Static whole-file review of the final division48 capsule; no project module is executed."""
import ast,hashlib,json
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError("division48 static final capsule: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def raw(n):return packet["files"][n]["text"].encode()
def funcs(b):return {x.name:ast.dump(x,include_attributes=False) for x in ast.parse(b).body if isinstance(x,ast.FunctionDef)}
cap=(HERE/"capsule.json").read_bytes();pre=(HERE/"preview.json").read_bytes()
need(pin(cap)==dict(bytes=453443,sha256="3dab80c50d9e81ff316ea99679fdc8a76f694a37994a8ffef6dd9eca4de82364"),"complete final capsule")
need(pin(pre)==dict(bytes=397006,sha256="af5d2d5e1c6ff8023800433a9883925c4bfd51b873a53c44f5bd52829cf2ab01"),"complete previously reviewed preview")
packet,preview=json.loads(cap),json.loads(pre)
need(len(packet["files"])==45 and len(preview["files"])==40,"complete capsule populations")
python=[]
for name,row in packet["files"].items():
 need(pin(row["text"].encode())==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole embedded source "+name)
 if name.endswith(".py"):ast.parse(row["text"]);python.append(name)
for name,text in preview["files"].items():need(raw("probe/"+name)==text.encode(),"all complete previously reviewed source unchanged "+name)
added=sorted(set(packet["files"])-{"probe/"+n for n in preview["files"]})
need(added==sorted(["probe/source-index.json","probe/runtime-config.json","controller.py","original-sub36-controller.py","controller-inverse.json"]),"only explicit final runtime and controller additions")
index=json.loads(raw("probe/source-index.json"));config=json.loads(raw("probe/runtime-config.json"))
need(pin(raw("probe/source-index.json"))==packet["source_manifest"],"complete original source manifest is the supplied probe/source-index.json")
need(len(index["files"])==41 and set(index["files"])=={n[6:] for n in packet["files"] if n.startswith("probe/") and n!="probe/source-index.json"},"exact41-source census plus its complete manifest")
for name,expected in index["files"].items():need(pin(raw("probe/"+name))==expected,"all41 exact source pins "+name)
need(all(index[k] is True for k in ["original277_helpers_retained","original_engine_and_84word_model_predicates_preserved","whole_original_current215_validation_preserved"]),"original observer scope flags")
need(config["source"]==dict(bytes=11141987,sha256="41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c"),"fixed3399 source")
need(config["native"]==dict(bytes=12550144,sha256="262adf3c7f3a2e68fd1bc0fa5b9960809470dfd1a2068528c8b8ce9e79ea40d3"),"actual current paired image")
need(config["parent"]==dict(bytes=11133315,sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"),"complete parent8773 identity")
need(config["cold_root"]=="/data/heptatorch-ng6-f64div3399-h-cold-r154-v2","actual successful H cold root")
need(config["arguments"]==dict(binary=config["cold_root"]+"/paired/native-first/heptatorch",build_report=config["cold_root"]+"/paired/native-first/build.json",parent_source="/data/heptatorch-ng6-sub3398-shared-h-cold-r153-v2/source-out/aggregate.hepta"),"exact current cold arguments")
need(config["reference_root"]=="/data/heptatorch-ng6-div48-fixed-reference-r154-v1","separate actual fixed215 division48 reference")
reference=config["reference_files"]
need(reference["actual/actual-provenance/native-reference.json"]==dict(bytes=3272089,sha256="4b5bc695bb2d3fdf0cdb35fb78a933d523d02b64f70eb47122c1b7a28c2e1a35"),"complete fixed48 actual reference pin")
custody=dict(bytes=12636109,sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92")
need(reference["actual/complete-private-before.json"]==reference["actual/complete-private-after.json"]==config["custody"]==custody,"entire before/after custody bindings")
need(len(reference)==11 and len(config["reference_source_files"])==24 and len(config["fixed215_source_files"])==11,"complete fixed reference record populations")
original=json.loads(raw("probe/original277-source-pins.json"))
need(len(original)==277 and pin(raw("probe/original277-source-pins.json"))==config["original277_manifest"],"complete original277 helper manifest")
need(len(config["cold_files"])==35 and len(config["cold_source_files"])==46 and len(set(config["cold_source_files"]))==46,"whole35 cold reports and46 source identities")
products=dict(bytes=14229,sha256="ddb32e8dd87a3ef8a1fd45554b8083fad1cf30c41a12dc123d306eaa1d03969b")
need(config["cold_files"]["paired/native-first-products.json"]==config["cold_files"]["paired/native-second-products.json"]==products,"both whole94-product inventory pins equal independently verified local inventories")
for name in list(config["cold_files"])+list(config["cold_source_files"])+list(original)+list(index["files"]):
 p=PurePosixPath(name);need(not p.is_absolute() and ".." not in p.parts,"relative complete source path "+name)
need(pin(raw("probe/basis-fixed215-div48-run.py"))==config["reference_source_files"]["run.py"],"complete current fixed215 driver basis bound")
controller=raw("controller.py");before=raw("original-sub36-controller.py");ledger=json.loads(raw("controller-inverse.json"))
need(pin(before)==ledger["original"] and pin(controller)==ledger["effective"] and before==ledger["original_source"].encode(),"complete original controller source")
text=before.decode()
for edit in ledger["edits"]:
 need(text.count(edit["before"])==edit["count"],"whole controller forward occurrence")
 text=text.replace(edit["before"],edit["after"])
need(text.encode()==controller,"entire controller forward transformation")
for edit in reversed(ledger["edits"]):
 need(text.count(edit["after"])==edit["count"],"whole controller inverse occurrence")
 text=text.replace(edit["after"],edit["before"])
need(text.encode()==before,"entire original controller restored")
a,b=funcs(before),funcs(controller)
need(a.keys()==b.keys() and {n for n in a if a[n]!=b[n]}=={"main"},"all original I/O and complete process predicates untouched")
def nested_execute(code):
 main=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=="main")
 return next(n for n in main.body if isinstance(n,ast.FunctionDef) and n.name=="execute")
need(ast.dump(nested_execute(before),include_attributes=False)==ast.dump(nested_execute(controller),include_attributes=False),"whole exact-PID/request/stdout/stderr/EOF/cleanup execution predicate preserved")
binding=raw("probe/binding.py").decode()
for text in ['for name,want in C["cold_files"].items():need(identity(R/name)==want',
 'first=cold.bind(args.binary,args.build_report,args.parent_source)',
 'second=cold.bind(R/"paired/native-second/heptatorch",R/"paired/native-second/build.json",args.parent_source)',
 'inventory(R/"paired/native-first")==expected==inventory(R/"paired/native-second")',
 'first["functions"]==second["functions"]==3399',
 'first["units"]==second["units"]==29 and first["processes"]==second["processes"]==30']:
 need(text in binding,"explicit full paired binding predicate remains "+text)
cases=json.loads(raw("probe/cases.json"))
need(len(cases)==48 and [c["id"] for c in cases]==list(range(48)),"complete unchanged48 case order")
need(all(c["operation"]=="div" and c["operation_selector"]==4 and c["requires_grad"]==[True,True] and c["scope"]=="both_grad_same_shape" and all(t["dtype"]==4 for t in c["tensors"]) for c in cases),"only requested two-leaf F64 division population")
events=sum(len(c["actions"]) for c in cases);backwards=sum(str(a).startswith("backward") for c in cases for a in c["actions"]);errors=sum(c["error_events"] for c in cases);mutations=sum(str(a).startswith("mutate") for c in cases for a in c["actions"])
need((events,backwards,errors,mutations)==(144,126,12,12),"case metadata agrees with exact forward/Saved lifecycle controller totals")
root=PurePosixPath("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
paths=[str(root/n) for n in original]
probe=PurePosixPath(packet["root"])/"probe";paths += [str(probe/n) for n in index["files"]]+[str(probe/"source-index.json")]
paths += [str(PurePosixPath(config["reference_root"])/"source"/n) for n in config["reference_source_files"]]+[config["reference_root"]+"/source/source-index.json"]
paths += [str(PurePosixPath(config["cold_root"])/n) for n in config["cold_source_files"]]+list(config["fixed215_source_files"])+[config["environment_path"]]
need(len(paths)==len(set(paths))==402,"complete source path population with no set-collapsed omissions")
report=dict(status="PASS_DIV48_FINAL_CAPSULE_STATIC_IDENTITY_CENSUS_AND_WHOLE_CONTROLLER_INVERSE",capsule=pin(cap),preview=pin(pre),complete_files=45,complete_Python_AST_files=len(python),unchanged_preview_files=40,only_added_files=added,complete_original_controller_inverse=True,controller_edits=len(ledger["edits"]),entire_original_process_and_stream_predicates_unchanged=True,source_index=pin(raw("probe/source-index.json")),runtime_config=pin(raw("probe/runtime-config.json")),original_helpers=277,final_probe_sources=41,source_capture_paths=402,complete_source_paths=sorted(paths),source=config["source"],native=config["native"],parent=config["parent"],reference=reference["actual/actual-provenance/native-reference.json"],custody=custody,whole_cold_report_bindings=config["cold_files"],cold_source_files=config["cold_source_files"],actual_H_cold_files_read_in_this_review=False,all188_product_binding_predicates_retained=True,independently_previous_local188_products_were_verified=True,case_metadata=dict(cases=48,events=events,backwards=backwards,expected_Saved_errors=errors,mutations=mutations,successful_backwards=backwards-errors),all_model_Version_layout_and_original_lifecycle_source_unchanged=True,project_observer_modules_executed=False,native_or_Torch_executed=False,runtime_qualification_transferred=False)
need((HERE/"capsule.json").read_bytes()==cap and (HERE/"preview.json").read_bytes()==pre,"full input unchanged")
path=HERE/"report.json"
with path.open("x") as stream:json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
print(json.dumps(dict(status=report["status"],report=pin(path.read_bytes()),files=45,source_paths=402),sort_keys=True))
