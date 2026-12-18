#!/usr/bin/env python3
"""Offline complete-source lineage and physical bind-census review.

This module never imports project code or executes a native/Torch/observer job.
"""
import argparse, ast, base64, hashlib, json, sys
from pathlib import Path, PurePosixPath
PACKAGE = (19628991, "b12cfa39d31b8f7d15c6ae023b975f93a3217b6c33a0f14f5558912b6a13fd6a")
REGISTRY = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
IMAGE = "feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"
COMMON = "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a"
P = "tools/current_runtime/successor_admission/"

def need(ok, message):
    if not ok: raise ValueError(message)
def pin(raw):
    if isinstance(raw, str): raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()
def constants(raw):
    result = {}
    for row in ast.parse(raw).body:
        if isinstance(row, ast.Assign) and len(row.targets)==1 and isinstance(row.targets[0],ast.Name):
            try: result[row.targets[0].id] = ast.literal_eval(row.value)
            except (ValueError, TypeError, SyntaxError): pass
    return result
def fn(raw, name):
    text=raw.decode() if isinstance(raw,bytes) else raw
    found=[r for r in ast.walk(ast.parse(text)) if isinstance(r,ast.FunctionDef) and r.name==name]
    need(len(found)==1,"one complete function "+name)
    row=found[0]
    return dict(line=row.lineno,end_line=row.end_lineno,source="\n".join(text.splitlines()[row.lineno-1:row.end_lineno])+"\n")
def path_constant(raw, name):
    rows=[r.value for r in ast.parse(raw).body if isinstance(r,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in r.targets)]
    need(len(rows)==1 and isinstance(rows[0],ast.Call) and isinstance(rows[0].func,ast.Name)
         and rows[0].func.id=="Path" and len(rows[0].args)==1,"one literal Path "+name)
    return ast.literal_eval(rows[0].args[0])
def lines(raw, needle):
    return [dict(line=i+1,text=t) for i,t in enumerate(raw.decode().splitlines()) if needle in t]
def restore(raw, row):
    need(pin(raw)["sha256"]==row["derived_sha256"],"whole ledger current file")
    current=raw; stages=[]
    for stage in reversed(row["stages"]):
        need(pin(current)["sha256"]==stage["derived_sha256"],"whole stage derived")
        for edit in reversed(stage["replacements"]):
            before,after=edit["before"].encode(),edit["after"].encode()
            need(edit["count"]==1 and current.count(after)==1,"one full inverse anchor")
            current=current.replace(after,before,1)
        need(pin(current)["sha256"]==stage["original_sha256"],"whole stage inverse")
        stages.append(dict(original_sha256=stage["original_sha256"],derived_sha256=stage["derived_sha256"],replacements=len(stage["replacements"])))
    original=current
    need(pin(original)["sha256"]==row["original_sha256"],"whole original")
    for stage in row["stages"]:
        need(pin(current)["sha256"]==stage["original_sha256"],"whole forward parent")
        for edit in stage["replacements"]:
            before,after=edit["before"].encode(),edit["after"].encode()
            need(current.count(before)==edit["count"]==1,"one full forward anchor")
            current=current.replace(before,after,1)
        need(pin(current)["sha256"]==stage["derived_sha256"],"whole forward stage")
    need(current==raw,"entire forward roundtrip")
    return original,stages

def review(args):
    raw=Path(args.package).read_bytes()
    need((len(raw),pin(raw)["sha256"])==PACKAGE,"whole unchanged final188 package")
    packet=json.loads(raw)
    files={n:base64.b64decode(v,validate=True) for n,v in packet["files"].items()}
    need(len(files)==len(packet["pins"])==188 and all(pin(v)==packet["pins"][n] for n,v in files.items()),"all188 whole payloads")
    config=json.loads(files[P+"run-config.json"]);ledger_raw=files[P+"derivations.json"]
    need(pin(ledger_raw)["sha256"]==config["derivations_sha256"],"entire ledger binding")
    ledger=json.loads(ledger_raw)
    registry_raw=Path(args.inventory).read_bytes();need(pin(registry_raw)["sha256"]==REGISTRY,"whole fixed registry")
    inventory=json.loads(registry_raw);rc=constants(files[P+"runtime.py"])
    need(rc["ORIGINAL_INPUTS_SHA256"]==REGISTRY,"actual registry constant")
    extra=rc["ADDITIONAL_ORIGINAL_INPUTS"]
    need(len(inventory["original_files"])==205 and len(extra)==1 and not set(extra).intersection(inventory["original_files"]),"original206 domain")
    registered={**inventory["original_files"],**extra}
    need(config["additional_original_inputs"]==extra and len(ledger["files"])==52,"all52 source rows")
    lineage={};restored={}
    for n,row in ledger["files"].items():
        need(n in registered and n in files,"complete current/original entry")
        original,stages=restore(files[n],row)
        need(pin(original)["sha256"]==registered[n],"restored bytes match original206 SHA")
        lineage[n]=dict(current=pin(files[n]),original=pin(original),stages=stages,whole_inverse=True,whole_roundtrip=True)
        restored[n]=original.decode()
    qualification=files["tools/current_runtime/qualification.py"];builder=files["tools/current_runtime/build.py"];helper=files[P+"cold_binding.py"]
    profile=json.loads(files[P+"actual-profile.json"])
    partition_proof=json.loads(files[P+"actual-source-partition3398.json"])
    manifest_raw=Path(args.manifest).read_bytes();manifest=json.loads(manifest_raw)
    need((len(manifest_raw),pin(manifest_raw)["sha256"])==(5433,"683c91fbe89df0f50d072065e098f240ccf95031ebbfbeed34c49e927aaca6a0"),"whole original actual manifest")
    need(partition_proof["manifest_sha256"]==pin(manifest_raw)["sha256"] and partition_proof["source_sha256"]==SOURCE and partition_proof["functions"]==3398 and partition_proof["units_planned"]==29,"complete source-partition proof binds this manifest")
    identity_raw=files[P+"cold-identity.json"];identity=json.loads(identity_raw)
    readback_raw=files[P+"cold3398-actual-readback.json"];readback=json.loads(readback_raw)
    need(readback["status"]=="PASS_COMPLETE_ORIGINAL_COLD_READER_ON_BOTH_EXISTING_BUILDS"
         and readback["source_sha256"]==SOURCE and readback["native_sha256"]==IMAGE
         and readback["functions"]==3398 and readback["units"]==29,"same complete actual cold report")
    need(manifest["runtime"]["sha256"]==identity["source_sha256"]==profile["source_sha256"]==SOURCE
         and identity["native_sha256"]==profile["native_sha256"]==IMAGE,"same source/native")
    need(pin(manifest_raw)["sha256"]==identity["manifest_sha256"] and len(manifest["units"])==29,"whole partition")
    for relative,journalname in [("tools/current_runtime/qualification.py","cold3398-qualification.py.json"),(P+"cold_binding.py","cold3398-successor_admission--cold_binding.py.json")]:
        journal=json.loads(files[P+journalname]);current=files[relative]
        need(pin(current)==journal["derived"],"whole current source-reader journal")
        previous=current
        for e in reversed(journal["edits"]):
            b,a=e["before"].encode(),e["after"].encode()
            need(e["count"]==1 and previous.count(a)==1,"exact reader inverse anchor")
            previous=previous.replace(a,b,1)
        need(pin(previous)==journal["original"],"whole original reader journal")
        forward=previous
        for e in journal["edits"]:
            b,a=e["before"].encode(),e["after"].encode()
            need(forward.count(b)==1,"exact reader forward anchor");forward=forward.replace(b,a,1)
        need(forward==current,"complete source reader roundtrip")
    identity_inverse=json.loads(files[P+"cold3398-identity-inverse.json"])
    basis_raw=files[P+"basis-cold-identity-a38-r153.json"]
    need(pin(basis_raw)==identity_inverse["original"] and pin(identity_raw)==identity_inverse["derived"],"whole old/new identity bytes")
    rebuilt=json.loads(basis_raw)
    for k,v in identity_inverse["changed_fields"].items():
        need(rebuilt[k]==v["before"],"original identity field");rebuilt[k]=v["after"]
    need(rebuilt==identity,"entire identity transformation")
    all_inputs=readback["all_bound_inputs"];need(len(all_inputs)==239,"all actual239 bindings")
    roots=[PurePosixPath(p).parents[2] for p in all_inputs if p.endswith("/repository/tools/current_runtime/qualification.py")]
    need(len(roots)==1,"one actual reader repository");repository=roots[0]
    source_manifest=PurePosixPath(path_constant(qualification,"PROFILE_PATH"))
    need(str(source_manifest)==profile["source_manifest"],"same actual manifest path")
    source_root=source_manifest.parent;producer_root=PurePosixPath(path_constant(helper,"ROOT"))
    producers=constants(helper)["PRODUCERS"];need(len(producers)==3,"three actual producers")
    categories={
      "reader_source_and_identity":[str(repository/n) for n in ["tools/current_runtime/qualification.py",P+"cold-identity.json","tools/current_runtime/build.py",P+"cold_binding.py"]],
      "actual_portable_producers":[str(producer_root/n) for n in producers],
      "source_manifest":[str(source_manifest)],
      "complete_runtime_and_units":[str(source_root/manifest["runtime"]["path"])]+[str(source_root/e["path"]) for e in manifest["units"]],
      "stack_inspector":[str(repository/"tools/stack_budget/inspect_stack.py")]}
    shared={p for g in categories.values() for p in g}
    need(sum(len(g) for g in categories.values())==len(shared)==39 and shared.issubset(all_inputs),"all39 unique shared bindings")
    for n in ["tools/current_runtime/qualification.py",P+"cold-identity.json","tools/current_runtime/build.py",P+"cold_binding.py"]:
        row=all_inputs[str(repository/n)]
        need({k:row[k] for k in ("bytes","sha256")}==pin(files[n]),"actual complete helper bytes")
    need(all_inputs[str(repository/"tools/stack_budget/inspect_stack.py")]["sha256"]==constants(builder)["INSPECTOR"],"fixed inspector")
    for n,(size,digest) in producers.items():
        row=all_inputs[str(producer_root/n)];need(row["bytes"]==size and row["sha256"]==digest,"complete producer pin")
    need(all_inputs[str(source_manifest)]["sha256"]==pin(manifest_raw)["sha256"],"complete physical manifest")
    for e in [manifest["runtime"]]+manifest["units"]:
        need(all_inputs[str(source_root/e["path"])]["sha256"]==e["sha256"],"complete source/unit pin")
    combined=set(shared);builds={}
    for side in ("native-first","native-second"):
        directory=source_root.parent/side;built=readback["complete_actual_builds"][side]
        need(built["status"]=="PASS_NATIVE_BUILD_ONLY" and built["functions"]==3398
             and built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE
             and len(built["units"])==29 and len(built["processes"])==30,"actual complete build/process set")
        names=[e["name"] for e in manifest["units"]]
        need([e["name"] for e in built["units"]]==names,"full unit order")
        relative=["build.json","runtime.hepta","manifest.json","toolchain/stack-module-compiler","toolchain/stack-linker-session","link.request.bin","heptatorch","link.stderr"]
        relative += [n+s for n in names for s in (".hepta",".o",".stderr")]
        own={str(directory/n) for n in relative};physical=own|shared
        need(len(relative)==len(own)==95 and not own.intersection(shared) and len(physical)==134,"exact134 unique reads")
        need(physical.issubset(all_inputs) and {p for p in all_inputs if p.startswith(str(directory)+"/")}==own,"every actual build-local file")
        builds[side]=dict(directory=str(directory),shared_count=39,build_local_count=95,unique_physical_inputs=134,files={p:all_inputs[p] for p in sorted(physical)})
        combined.update(own)
    expected_extra={str(repository.parent/n) for n in ["basis-a38/qualification.py","basis-a38/successor_admission/cold-identity.json","basis-a38/successor_admission/cold_binding.py","derivations/cold-identity.json","derivations/qualification.py.json","derivations/successor_admission--cold_binding.py.json","metadata/manifest.json","metadata/native-first-build.json","metadata/native-second-build.json","metadata/products.json"]}
    extra_inputs=set(all_inputs)-combined
    need(extra_inputs==expected_extra and len(extra_inputs)==10,"all ten outer-review-only inputs")
    common_raw=Path(args.common).read_bytes();need(pin(common_raw)["sha256"]==COMMON,"whole original common helper")
    common_fn=fn(common_raw,"bind_build")
    need("built = module.admit_build(directory, inputs.bind, expected)" in common_fn["source"]
         and 'source = inputs.bind(directory / "runtime.hepta", built["source_sha256"])' in common_fn["source"]
         and "inputs.bind(helper)" in common_fn["source"],"wrapper adds only already-bound source paths")
    packages_raw=Path(args.source_packages).read_bytes();packages=json.loads(packages_raw)
    need(packages["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_ARCHIVE_READBACK","full source archive readback")
    old_builder=lineage["tools/current_runtime/build.py"]["original"]["sha256"]
    for family,count in (("f64",110),("half",146)):
        r=packages["packages"][family]
        need(len(r["members"])==count and r["every_member_bytes_and_mode_verified"] is True
             and r["source_code_imported_or_executed"] is False and r["literal_constants"]["BUILDER"]==old_builder,"actual original bridge source pin")
    fixtures=files["tests/current_runtime_f64_fixtures.py"];run=files["tests/public_f64_logical/run736.py"]
    fc,pc=constants(fixtures),constants(run)
    need(fc["CURRENT_SHARED_ADMISSION"]!=pin(qualification)["sha256"] and fc["CURRENT_PARTITION"]!=pin(manifest_raw)["sha256"]
         and pc["BUILDER_SHA"]==old_builder!=pin(builder)["sha256"],"three stale direct SHA comparisons")
    need("inputs.bind(repository / 'tools/current_runtime/build.py', bridge.BUILDER)" in fn(fixtures,"candidate_admission")["source"],"reachable stale bridge builder bind")
    need("len(physical) == 129" in fn(fixtures,"cold_admission")["source"],"old count predicate still active")
    count_files=["tests/current_runtime_f64_fixtures.py","tests/public_f64_logical/run736.py","tests/public_f64_logical/qualify736.py","tests/current_runtime_public_f64_logical192.py"]
    count_rows={}
    for n in count_files:
        occurrences=[r for r in lines(files[n],"129") if any(v in r["text"] for v in ("== 129","all129","physical_inputs=129","129 physical"))]
        need(occurrences,"complete dependent count consumer");count_rows[n]=dict(pin=pin(files[n]),occurrences=occurrences)
    blockers=[
      dict(id="shared-reader-direct-pin",consumer=count_files[0],calls=lines(fixtures,"inputs.bind(path, CURRENT_SHARED_ADMISSION)"),old=fc["CURRENT_SHARED_ADMISSION"],actual=pin(qualification)),
      dict(id="current-partition-direct-pin",consumer=count_files[0],calls=lines(fixtures,"CURRENT_PARTITION"),old=fc["CURRENT_PARTITION"],actual=pin(manifest_raw)),
      dict(id="original-bridge-current-builder-direct-pin",consumer=count_files[0],calls=lines(fixtures,"bridge.BUILDER"),old=old_builder,actual=pin(builder),both_original_bridges_completely_checked=True),
      dict(id="public192-current-builder-direct-pin",consumer=count_files[1],calls=lines(run,"BUILDER_SHA"),old=pc["BUILDER_SHA"],actual=pin(builder)),
      dict(id="complete-physical-input-count",old=129,actual=134,consumers=count_rows)]
    names=["tools/current_runtime/build.py","tools/current_runtime/qualification.py",*count_files]
    context=dict(complete_current_sources={n:files[n].decode() for n in names+[P+"cold_binding.py"]},
      complete_original_sources={n:restored[n] for n in names},complete_lineage_rows={n:ledger["files"][n] for n in names},
      public_f64_common=common_raw.decode(),complete_actual_identity=identity,complete_actual_partition=manifest,
      complete_actual_identity_inverse=identity_inverse,actual_source_profile=profile)
    output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    (output/"complete-context.json").write_bytes(encode(context))
    (output/"all52-complete-inverses.json").write_bytes(encode(lineage))
    (output/"complete-physical-census.json").write_bytes(encode(dict(categories=categories,builds=builds,
      outer_review_only_inputs={p:all_inputs[p] for p in sorted(extra_inputs)},
      equality="239 = 39 shared + 95 native-first + 95 native-second + 10 outer review inputs")))
    result=dict(schema="heptatorch.future-original35-cold-binding-review.r155.v1",
      status="PASS_COMPLETE_SOURCE_REVIEW_BLOCKERS_IDENTIFIED",
      inputs=dict(final188_package=pin(raw),original206_registry=pin(registry_raw),original_source_packages_actual_readback=pin(packages_raw),original_common=pin(common_raw),complete_actual_manifest=pin(manifest_raw)),
      source_sha256=SOURCE,native_sha256=IMAGE,all188_files_checked=True,all52_full_inverses_and_roundtrips_checked=True,
      all52_restored_SHA256_equal_original206_registry=True,physical_inputs_per_build=134,original239_actual_readback_fully_accounted=True,
      complete_actual_cold_readback=pin(readback_raw),blockers=blockers,outputs={p.name:pin(p.read_bytes()) for p in sorted(output.iterdir())},
      next_step_constraints=[
        "Keep the actual H2 candidate and its31/2 outcome unchanged.",
        "Update all four count consumers only against this exact complete physical set; all134 reads remain required.",
        "Preserve immutable bridge bytes and original builder constants. Use the existing historical_bind/restore_observer full-source relation for the original builder premise.",
        "The actual cold reader still binds the current7cf builder and actual portable producer; a historical-source comparison cannot replace it.",
        "Append all future consumer edits as whole inverse stages and update full ledger/config bindings before using a new candidate.",
        "The fixture's builder_sha256 output presently denotes original bridge.BUILDER. Future output must distinguish original, current, and actual portable producer identities explicitly.",
        "The future candidate still must actually perform every physical read and original source/object/process/EOF/stack predicate.",
        "No source-only metadata repair closes the missing family_source or claims full35 qualification."],
      candidate_modified=False,project_module_imported=False,native_executed=False,Torch_executed=False,
      full35_qualified=False,full_pytorch_rewrite_complete=False)
    (output/"report.json").write_bytes(encode(result));return result

def main():
    p=argparse.ArgumentParser()
    for n in ("package","inventory","source-packages","common","manifest","output"):p.add_argument("--"+n,required=True)
    args=p.parse_args();attempts=[]
    def audit(event,unused):
        if event.startswith(("subprocess.","os.exec","os.posix_spawn","socket.")) or event=="os.system":
            attempts.append(event);raise RuntimeError("offline source-only review")
    sys.addaudithook(audit)
    result=review(args);need(not attempts,"zero forbidden attempts")
    print(json.dumps(dict(status=result["status"],per_build_inputs=134,all52_inverses=True,blockers=len(result["blockers"]),forbidden_attempts=attempts),sort_keys=True))
if __name__=="__main__":main()
