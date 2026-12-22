import collections,hashlib,json,os,re,sys,types
from pathlib import Path
os.umask(0o077);C=json.load(sys.stdin);R=Path(C["root"]);O=R/"native-audit-metadata-union-v1";O.mkdir(mode=0o700)
def initial_module(path,pin,name):
    raw=path.read_bytes();assert len(raw)==pin["bytes"]and hashlib.sha256(raw).hexdigest()==pin["sha256"]
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
G=initial_module(R/"check_helper.py",{"bytes":24865,"sha256":"0b8b9ec9b690da0d5ce44e5a8f547d9fd349acc2e080ad137ad1739955ead017"},"fixed_reader")
S=initial_module(R/"process_supervisor.py",{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"},"fixed_supervisor")
G.save(O/"request.json",C)
with(O/"controller.py").open("xb")as f:f.write(C["code"].encode())
watch={};trees={}
def bind(path,pin=None):
    raw,state=G.read(Path(path),pin if isinstance(pin,dict)else None)
    if isinstance(pin,str):G.require(state["sha256"]==pin,"exact full-byte SHA256 input")
    key=str(path)
    if key in watch:G.require(watch[key]==state,"complete accepted identity changed")
    watch[key]=state;return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
def accept(root):
    names=[]
    for path in sorted(root.rglob("*")):
        G.no_links(path)
        if path.is_dir():continue
        bind(path);names.append(path.relative_to(root).as_posix())
    trees[str(root)]=names
def phase(name,argv,out,timeout=180):
    terminal=G.run_phase(O,name,argv,timeout,S.supervise)
    for suffix in("-request.json","-terminal.json",".stdout",".stderr"):bind(O/(name+suffix))
    assert G.parse(bind(O/(name+"-request.json")))=={"argv":list(map(str,argv)),"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False}
    accept(out);return terminal
source=Path(C["source"]);basis=source.parents[2]
builder_raw=bind(basis/"tools/current_runtime/build.py",C["builder"])
B=G.load_module(basis/"tools/current_runtime/build.py",builder_raw,"fixed_build")
manifest_raw=bind(source/"manifest.json",C["manifest"]);manifest=G.parse(manifest_raw)
runtime,units,summary=B.check_sources(manifest,source,bind)
assert G.pin(watch[str(source/"runtime.hepta")])==C["runtime"]
defs=B.parse_source(runtime)["definitions"]
metadata_inverse=runtime
for row in reversed(C["metadata_bodies"]):
    a,b=row["old"].encode(),row["new"].encode()
    assert defs[row["name"]]==b and metadata_inverse.count(b)==1
    metadata_inverse=metadata_inverse.replace(b,a)
original_parent=bind(Path(C["original_parent"]["path"]),C["original_parent"])
assert metadata_inverse==original_parent
independent_audit=bind(Path(C["independent_audit"]["path"]),C["independent_audit"])
assert independent_audit.count(C["new"].encode())==1
assert independent_audit.replace(C["new"].encode(),C["old"].encode())==original_parent
old=C["old"].encode();new=C["new"].encode();name="f64_dtype_audit"
assert defs[name]==old and old.count(C["literal"]["old"].encode())==1
assert old.replace(C["literal"]["old"].encode(),C["literal"]["new"].encode())==new
assert new.replace(C["literal"]["new"].encode(),C["literal"]["old"].encode())==old
assert len(B.CALL.findall(old))==len(B.CALL.findall(new))
assert old.count(b" = ")==new.count(b" = ")and old.count(b"\nblock ")==new.count(b"\nblock ")
assert runtime.count(old)==1;transformed=runtime.replace(old,new)
assert transformed.replace(new,old)==runtime
commuted=transformed
for row in reversed(C["metadata_bodies"]):
    a,b=row["old"].encode(),row["new"].encode()
    assert commuted.count(b)==1
    commuted=commuted.replace(b,a)
assert commuted==independent_audit
transformed_defs=B.parse_source(transformed)["definitions"]
original_defs=B.parse_source(original_parent)["definitions"]
assert transformed_defs.keys()==original_defs.keys()
actual_changed={n for n in original_defs if transformed_defs[n]!=original_defs[n]}
assert actual_changed=={"f64_dtype_audit","publicinspect_typed_body_v1","view_previous_typed_command"}
candidate=O/"candidate";dest=candidate/"tools/current_runtime/source";dest.mkdir(parents=True)
updated=[];unit_deltas=[]
for entry,raw,parsed in units:
    target=raw;added_imports=[]
    if name in parsed["definitions"]and entry["name"]not in B.SUPPORT:
        assert target.count(old)==1;target=target.replace(old,new)
        known=set(parsed["signatures"]);needed={t.decode()for t in B.CALL.findall(new)}-known
        headers=[]
        for imported in sorted(needed):
            signature=B.HEADER.match(defs[imported]);assert signature is not None
            declaration=signature.group(0).replace(signature[5],b"external()")
            headers.append(declaration);added_imports.append(imported)
        if headers:
            at=target.index(b"\n",target.index(b"\n")+1)+1
            assert target[:at].splitlines()[1].startswith(b"exports(")
            target=target[:at]+b"".join(headers)+target[at:]
    if entry["name"]in B.SUPPORT:assert target==raw
    record=dict(entry)
    if target!=raw:record.pop("expected_object_sha256",None)
    record["sha256"]=hashlib.sha256(target).hexdigest();updated.append(record)
    write(dest/record["path"],target);write(O/"inverse"/entry["path"],raw)
    if target!=raw:
        unit_deltas.append({"name":entry["name"],"path":entry["path"],"added_imports":added_imports,
           "before":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},
           "after":{"bytes":len(target),"sha256":hashlib.sha256(target).hexdigest()}})
manifest["units"]=updated;manifest.pop("expected_native_sha256",None)
manifest["runtime"]["sha256"]=hashlib.sha256(transformed).hexdigest()
manifest["name"]+="-f64-untracked-view-audit-r40-v1"
write(dest/"runtime.hepta",transformed);G.save(dest/"manifest.json",manifest)
write(O/"inverse/runtime.hepta",runtime);write(O/"inverse/manifest.json",manifest_raw)
for rel,pin in(("tools/current_runtime/build.py",C["builder"]),("tools/stack_budget/inspect_stack.py",C["inspector"])):
    write(candidate/rel,bind(basis/rel,pin))
nr,nu,ns=B.check_sources(manifest,dest,bind);assert nr==transformed
calls=sum(t.decode()in parsed["imports"]for entry,raw,parsed in nu for body in parsed["definitions"].values()for t in B.CALL.findall(body))
oldcalls=sum(t.decode()in parsed["imports"]for entry,raw,parsed in units for body in parsed["definitions"].values()for t in B.CALL.findall(body))
assert calls<=32768 and oldcalls==32767
assert {k:v for k,v in ns.items()if k!="source_sha256"}=={k:v for k,v in summary.items()if k!="source_sha256"}
write(O/"changes/old/f64_dtype_audit.hepta",old);write(O/"changes/new/f64_dtype_audit.hepta",new)
import difflib
write(O/"source.patch","".join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile="before/f64_dtype_audit.hepta",tofile="after/f64_dtype_audit.hepta")).encode())
G.save(O/"source-report.json",{"status":"PASS_COMPLETE_SOURCE_SINGLE_CALL_TARGET_AND_INVERSE","basis":C["runtime"],
 "target":{"bytes":len(transformed),"sha256":hashlib.sha256(transformed).hexdigest()},
 "literal_edit":C["literal"],"changed_functions":1,"unchanged_functions":len(defs)-1,
 "new_function_pin":{"bytes":len(new),"sha256":hashlib.sha256(new).hexdigest()},
 "full_runtime_inverse":True,"all_original_units_and_manifest_saved_for_exact_inverse":True,
 "source_check":ns,"external_calls_before":oldcalls,"external_calls_after":calls,"unit_deltas":unit_deltas,
 "same_complete_view_validation_and_numel_bound":True,"no_state_or_reference_write_added":True,
 "production_audit_error_codes_unchanged":True,"native_build_executed":False,"numerical_qualification":False,
 "exact_two_parent_runtime_commutation":True,"changes_relative_original_parent":sorted(actual_changed),
 "other3902_original_bodies_unchanged":True,"original_parent":C["original_parent"],"independent_audit":C["independent_audit"]})
accept(candidate);accept(O/"inverse");accept(O/"changes");bind(O/"source.patch");bind(O/"source-report.json")
compiler=Path(C["compiler"]["path"]);linker=Path(C["linker"]["path"]);bind(compiler,C["compiler"]);bind(linker,C["linker"])
cold=O/"cold";phases=[]
phases.append(phase("cold",[sys.executable,"-I","-S","-B",candidate/"tools/current_runtime/build.py",
 "--manifest",dest/"manifest.json","--source-root",dest,"--compiler",compiler,"--linker",linker,"--output",cold],cold))
build=G.parse(bind(cold/"build.json"))
assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["all_inputs_unchanged"]is True
assert build["limits"]==B.LIMITS and len(build["units"])==36 and len(build["processes"])==37
assert build["complete_core_bodies_matched"]==3905
assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]for p in build["processes"])
for p,pin in build["inputs"].items():bind(p,pin)
products={role:{"path":str(cold/filename),**G.pin(watch[str(cold/filename)])}for role,filename in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json"),("build","build.json"))}
inspector=Path(C["elf"]["path"]);bind(inspector,C["elf"])
ec={"root":str(O/"elf-census"),"builds":{"candidate":str(cold)}};G.save(O/"elf-request-input.json",ec);bind(O/"elf-request-input.json")
boot="import hashlib,io,sys;from pathlib import Path;p=Path(sys.argv[1]);r=p.read_bytes();assert hashlib.sha256(r).hexdigest()==sys.argv[3];sys.stdin=io.StringIO(Path(sys.argv[2]).read_text());exec(compile(r,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})"
phases.append(phase("elf",[sys.executable,"-I","-S","-B","-c",boot,inspector,O/"elf-request-input.json",C["elf"]["sha256"]],O/"elf-census",60))
assert G.parse(bind(O/"elf-request-input.json"))==ec
elf=G.parse(bind(O/"elf-census/report.json"))
assert elf["status"]=="PASS_EXACT_BUILD_OBJECTS"and elf["builds"]["candidate"]["undefined_symbol_relocations"]==calls
profile=G.parse(bind(R/"native-metadata-leaf-v4/profile.json",C["profile"]))
profile["products"]=products;G.save(O/"profile.json",profile);profile_path=O/"profile.json";bind(profile_path)
profile_pin=G.pin(watch[str(profile_path)])
for name,pin in profile["modules"].items():bind(Path(profile["bindings"])/name,pin)
originals=G.parse(bind(R/"stage-inputs-and-products.json"));G.unchanged(originals)
F=R/"frozen-v1";index=G.parse(bind(F/"FIXTURE_INPUTS.json",C["fixture"]))
for item in index["files"]:bind(F/item["path"],item)
reference_root=R/"reference-pair-v1";ref=reference_root/"capture-1/case-results.jsonl";ref2=reference_root/"capture-2/case-results.jsonl"
reference_report=G.parse(bind(reference_root/"report.json",C["reference_report"]))
assert reference_report["status"]=="PASS_TWO_INDEPENDENT_ACTUAL_TORCH_CAPTURES"and reference_report["case_results_identical_whole_bytes"]is True
assert bind(ref,C["reference_results"])==bind(ref2,C["reference_results"])
def run(name,script,args,out):
    phases.append(phase(name,[sys.executable,"-I","-S","-B",script,*map(str,args)],out,600))
    return G.parse(bind(out/"report.json"))
native=run("native48",F/"source/native_runner.py",
 ["--mode","native","--profile",profile_path,"--profile-sha256",profile_pin["sha256"],
 "--inputs-sha256",C["fixture"]["sha256"],"--output",O/"native"],O/"native")
assert native["cases"]==48 and native["sessions"]==48 and native["native_processes_executed"]==48 and native["Torch_executed"]is False
assert native["source_whole_bytes_and_nine_fields_unchanged"]is True and native["all_completed_processes_exit_zero_dual_eof"]is True
actual=bind(O/"native/case-results.jsonl",native["case_results"])
comparison=run("strict48",F/"source/compare.py",
 ["--reference",ref,"--candidate",O/"native/case-results.jsonl","--inputs-sha256",C["fixture"]["sha256"],"--output",O/"comparison"],O/"comparison")
assert comparison["cases"]==48 and comparison["passed"]+comparison["failed"]==48
assert comparison["expected_semantic_fields_dropped"]is False and comparison["float_tolerance"]is None
replay=run("replay48",F/"source/native_runner.py",
 ["--mode","replay","--profile",profile_path,"--profile-sha256",profile_pin["sha256"],
 "--inputs-sha256",C["fixture"]["sha256"],"--replay",O/"native","--output",O/"replay"],O/"replay")
assert replay["status"]=="PASS_COMPLETE_SAVED_FRAME_REPLAY"and replay["same_complete_replay_observations"]is True and replay["native_processes_executed"]==0
assert bind(O/"replay/case-results.jsonl",replay["case_results"])==actual
baseline=[G.parse(line)for line in bind(R/"native-metadata-leaf-v4/native/case-results.jsonl",C["baseline"]).splitlines()]
rows=[G.parse(line)for line in actual.splitlines()]
assert len(rows)==len(baseline)==48
assert all(a["semantic"]==b["semantic"]for a,b in zip(rows,baseline)),"audit-only fix must preserve every prior semantic field"
assert comparison["native_lifetime_pass"]==48,"all original 48 lifetime checks"
assert comparison["passed"]==31 and comparison["failed"]==17,"only the four original audit failures change relative to the complete metadata candidate"
differences=G.parse(bind(O/"comparison/differences.json"))
G.save(O/"remaining-differences.json",differences);bind(O/"remaining-differences.json")
G.unchanged(originals);G.unchanged(watch)
for path,names in trees.items():assert sorted(p.relative_to(Path(path)).as_posix()for p in Path(path).rglob("*")if p.is_file())==names
G.save(O/"watched-inputs-and-results.json",watch);G.save(O/"output-trees.json",trees)
report={"status":"PASS_AUDIT_AND_METADATA_UNION_48_LIFETIME_17_SEMANTIC_GAPS_REMAIN",
 "cases":48,"passed":comparison["passed"],"failed":comparison["failed"],"native_lifetime_pass":48,
 "all48_metadata_candidate_semantic_fields_exactly_unchanged":True,"complete_saved_replay_equal":True,
 "exact_three_body_combination_relative_original_parent":True,"original_metadata_eight_repairs_preserved":True,
 "actual_native_sessions":48,"saved_replay_sessions":48,"actual_Torch_processes":0,
 "fresh_compiler_linker_processes":37,"source_external_calls":calls,"actual_ELF_external_calls":calls,
 "fixed_limits":B.LIMITS,"products":products,"modules":profile["modules"],"comparison":comparison,
 "native":native,"replay":replay,"phases":phases,"source_report":G.pin(watch[str(O/"source-report.json")]),
 "all_accepted_bytes_nine_fields_tree_membership_unchanged":True,"production_oracle_qualified":False,
 "all17global_gates":"HOLD","full_pytorch_parity_claimed":False}
G.save(O/"report.json",report)
print(json.dumps({"status":report["status"],"cases":48,"passed":31,"failed":17,"lifetime_pass":48,
 "report":G.pin(G.read(O/"report.json")[1]),"source":G.pin(watch[str(dest/"runtime.hepta")]),"image":products["image"],
 "source_report":report["source_report"],"frames":native["frames"],"commands":native["commands"]},sort_keys=True),flush=True)
