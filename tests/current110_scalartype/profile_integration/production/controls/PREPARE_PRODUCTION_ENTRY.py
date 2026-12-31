#!/usr/bin/env python3
"""Prepare the explicit current110 production chain without changing the R53 chain."""
import argparse,hashlib,json
from pathlib import Path
HERE=Path('/workspace/heptatorch-current110-scalartype-profile-v1')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    need(not path.exists(),'fresh production source');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);need(path.read_bytes()==raw,'whole production source readback')
def derive(raw,changes):
    text=raw.decode();rows=[]
    for before,after,count in changes:
        need(text.count(before)==count,'unique full original production anchor: '+before[:90])
        text=text.replace(before,after);rows.append({'before':before,'after':after,'occurrences':count})
    restored=text
    for row in reversed(rows):
        need(restored.count(row['after'])==row['occurrences'],'unique whole production reverse anchor')
        restored=restored.replace(row['after'],row['before'])
    need(restored.encode()==raw,'entire original production source forward/reverse inverse')
    return text.encode(),rows

MATERIALIZER=r'''#!/usr/bin/env python3
"""Materialize the exact observed current110 profile from three complete CI artifacts."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path,PurePosixPath
REPOSITORY=Path(__file__).resolve().parents[3]
FILES={"native_image":"native.heptatorch","build":"build.zip","build_second":"build-second.zip","execution":"execution.json","reference":"reference.zip","readback":"readback.zip"}
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def mod(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def put(path,raw):
    need(not path.exists() and not path.is_symlink(),"create-only complete current110 profile")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"whole profile member write");stream.flush();os.fsync(stream.fileno())
    path.chmod(0o644);need(path.read_bytes()==raw,"whole profile member readback")
    return {"path":str(path),**pin(raw)}
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--build-first",type=Path,required=True)
    parser.add_argument("--build-second",type=Path,required=True)
    parser.add_argument("--observation",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use Python -I -S -B")
    out=args.output.resolve();need(not out.exists() and not out.is_symlink(),"fresh isolated profile root")
    C=mod(REPOSITORY/"tools/acceptance_contracts.py","_current110_materialize_unchanged_engine")
    V=mod(REPOSITORY/"tools/acceptance_verifiers/puretype48_current110_v1.py","_current110_materialize_source_owned_verifier")
    identities={};inputs={};paths={}
    for role,path,wanted in (("build",args.build_first,V.ident(V.ARCHIVES[0])),("build_second",args.build_second,V.ident(V.ARCHIVES[1])),("readback",args.observation,V.CURRENT110_ACTUAL["archive"])):
        source=path.resolve(strict=True);raw=C.read_regular(source.parent,source.name,128*1024*1024,identities)
        need(pin(raw)==wanted,"entire original CI artifact identity: "+role);inputs[role]=raw;paths[role]=source
    first=V.CapturedCI(inputs["build"],V.ARCHIVES[0],V.strict_json)
    second=V.CapturedCI(inputs["build_second"],V.ARCHIVES[1],V.strict_json)
    captured,capture_proof=V.current110_capture(inputs["readback"]);root=V.CURRENT110_ACTUAL["output_root"]
    inputs["native_image"]=captured.read(root+"/prepared/paired/native-first/heptatorch",V.NATIVE)
    inputs["execution"]=captured.read(root+"/prepared/native-observation/actual/report.json",V.CURRENT110_ACTUAL["execution"])
    inputs["reference"]=captured.read(root+"/prepared/reference.zip",V.LOCKS["reference"])
    prefix="restored/source82/tools/current_runtime/source/"
    original=first.read(prefix+"manifest.json");manifest=V.strict_json(original)
    need(V.json_bytes(manifest)==original and "expected_native_sha256" not in manifest and len(manifest["units"])==64,"entire physical canonical64 manifest")
    build=first.document("native/result/cold/build.json")
    need(build["native_sha256"]==V.NATIVE["sha256"] and first.read("native/result/cold/heptatorch")==inputs["native_image"] and second.read("native/result/cold/heptatorch")==inputs["native_image"],"both complete original cold images equal actual observation")
    products={entry["name"]:entry for entry in build["units"]}
    need(len(products)==64,"all64 actual original object product records")
    manifest["expected_native_sha256"]=V.NATIVE["sha256"]
    for entry in manifest["units"]:
        need("expected_object_sha256" not in entry,"no inherited product metadata")
        obj=first.read("native/result/cold/"+entry["name"]+".o")
        need(pin(obj)["sha256"]==products[entry["name"]]["object_sha256"] and second.read("native/result/cold/"+entry["name"]+".o")==obj,"both complete original object bytes")
        entry["expected_object_sha256"]=pin(obj)["sha256"]
    current=V.json_bytes(manifest);need(pin(current)==V.CURRENT110_ACTUAL["qualification_manifest"],"exact source-owned current110 qualification manifest")
    restored=V.strict_json(current);del restored["expected_native_sha256"]
    for entry in restored["units"]:del entry["expected_object_sha256"]
    need(V.json_bytes(restored)==original,"whole manifest product-metadata inverse")
    sources={}
    for entry in [manifest["runtime"]]+manifest["units"]:
        relative=PurePosixPath(entry["path"]);need(not relative.is_absolute() and str(relative)==entry["path"] and ".." not in relative.parts,"contained exact canonical source")
        raw=first.read(prefix+entry["path"])
        need(pin(raw)["sha256"]==entry["sha256"] and second.read(prefix+entry["path"])==raw,"every complete source member equal in both original cold builds")
        sources["tools/current_runtime/source/"+entry["path"]]=raw
    sources[V.MANIFEST]=current
    need(len(sources)==66 and sum(map(len,sources.values()))+sum(map(len,inputs.values()))<256*1024*1024,"original immutable admission size ceiling")
    out.mkdir();written=[]
    for role,name in FILES.items():written.append(put(out/"evidence"/name,inputs[role]))
    for name,raw in sources.items():written.append(put(out/name,raw))
    inverse=put(out/"MANIFEST_METADATA_INVERSE.json",enc({"schema":"heptatorch.current110.scalartype.profile-manifest-inverse.v1","before":{**pin(original),"utf8":original.decode()},"after":{**pin(current),"utf8":current.decode()},"HIA_source_bytes_changed":False,"only_actual_native_and64_actual_object_metadata_added":True}))
    for role,path in paths.items():need(C.read_regular(path.parent,path.name,128*1024*1024,identities)==inputs[role],"complete final original artifact reread")
    for row in written:need(pin(Path(row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")},"entire final physical profile readback")
    report={"schema":"heptatorch.current110.scalartype.materialized-profile.v1","status":"PASS_EXACT_CURRENT110_PROFILE_MATERIALIZED_ONLY","source":V.LOCKS["source"],"native":V.NATIVE,"manifest":V.CURRENT110_ACTUAL["qualification_manifest"],"source_owned_verifier":pin(Path(V.__file__).read_bytes()),"original_independent_cold_artifacts":list(V.ARCHIVES),"actual_CI":V.CURRENT110_ACTUAL,"written":written,"manifest_inverse":inverse,"registered_profile":"current110-scalartype","qualification_requires_real_check_root":True,"qualified_contracts":0,"new_native_execution":False,"new_reference_execution":False,"default_repository_canonical_changed":False,"full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
    put(out/"MATERIALIZATION_REPORT.json",enc(report));first.z.close();second.z.close()
    print(json.dumps({"status":report["status"],"files":len(written),"manifest":report["manifest"]},sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
'''
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--observed-root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    observed=args.observed_root.resolve(strict=True);out=args.output.resolve();need(not out.exists(),'fresh whole production entry preparation')
    source=HERE/'original-r53';out.mkdir();relations=[]
    for name in ['acceptance_contracts.py','check_acceptance.py','acceptance_verifiers/puretype48_r53_v1.py','acceptance_verifiers/puretype48_current110_v1.py']:
        put(out/'tools'/name,(observed/'tools'/name).read_bytes())
    for name,original in [('run.py','run.py'),('materialize.py','materialize.py'),('activate_profile.py','activate.py'),('SCOPE_INPUTS.json','SCOPE_INPUTS.json')]:
        put(out/'tools/current_runtime/puretype_contract_r53_v1'/name,(source/original).read_bytes())
    old=(source/'run.py').read_bytes()
    new,steps=derive(old,[
        ('exact current R53 image','exact current110 image',1),
        ('"build":"build.zip","execution":"execution.json"','"build":"build.zip","build_second":"build-second.zip","execution":"execution.json"',1),
        ('api.VERIFIERS','profile_registry',4),
        ('spec=importlib.util.spec_from_file_location("_r53_production_contract_engine",engine)','spec=importlib.util.spec_from_file_location("_current110_production_checker",REPOSITORY/"tools/check_acceptance.py")',1),
        ('api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)','A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);api=A.contracts;profile_registry=A.select_registry("current110-scalartype")\n need(A.select_registry() is api.VERIFIERS,"unchanged original R53 default registry object")',1),
        ('exact source-owned R53 production registry required','exact source-owned explicit current110 production registry required',1),
        ('heptatorch.r53.puretype.production-entry.actual.v1','heptatorch.current110.puretype.production-entry.actual.v1',1),
        ('PASS_TWO_CURRENT_R53_COMPLETE_NATIVE_CONTRACTS','PASS_TWO_CURRENT110_COMPLETE_NATIVE_CONTRACTS',1),
    ])
    put(out/'tools/current_runtime/puretype_contract_current110_v1/run.py',new);relations.append({'name':'run.py','original':{**pin(old),'utf8':old.decode()},'current':{**pin(new),'utf8':new.decode()},'whole_source_inverse':steps})
    old=(source/'activate.py').read_bytes()
    new,steps=derive(old,[
        ('exact R53 pair','exact current110 pair',1),
        ('MANIFEST_PIN={"bytes":18743,"sha256":"0e1e6fd9ea2f191469b7011e2d414b55a228ce949aee933af58520f9351158d8"}','MANIFEST_PIN={"bytes":18762,"sha256":"403a5891535c1ba9eec8bce913876e5f1d6afb08f2c8c2b0eff6a621786c27ca"}',1),
        ('default="qualification-r53"','default="qualification-current110"',1),
        ('A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);C=A.contracts','A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);C=A.contracts;registry=A.select_registry("current110-scalartype")\n need(A.select_registry() is C.VERIFIERS,"unchanged original R53 default registry object")',1),
        ('set(C.VERIFIERS)','set(registry)',1),
        ('exact current R53 canonical source root','exact current110 canonical source root',1),
        ('HERE/"SCOPE_INPUTS.json"','HERE.parent/"puretype_contract_r53_v1"/"SCOPE_INPUTS.json"',2),
        ('PASS_TWO_CURRENT_R53_COMPLETE_NATIVE_CONTRACTS','PASS_TWO_CURRENT110_COMPLETE_NATIVE_CONTRACTS',1),
        ('heptatorch.r53.puretype.complete-profile-metadata-inverse.v1','heptatorch.current110.puretype.complete-profile-metadata-inverse.v1',1),
        ('actual=A.check(root)','actual=A.check(root,profile="current110-scalartype")',1),
        ('heptatorch.r53.puretype.production-profile.actual.v1','heptatorch.current110.puretype.production-profile.actual.v1',1),
        ('PASS_EXACT_R53_PRODUCTION_PROFILE_TWO_COMPLETE_CONTRACTS','PASS_EXACT_CURRENT110_PRODUCTION_PROFILE_TWO_COMPLETE_CONTRACTS',1),
    ])
    put(out/'tools/current_runtime/puretype_contract_current110_v1/activate_profile.py',new);relations.append({'name':'activate_profile.py','original':{**pin(old),'utf8':old.decode()},'current':{**pin(new),'utf8':new.decode()},'whole_source_inverse':steps})
    put(out/'tools/current_runtime/puretype_contract_current110_v1/materialize.py',MATERIALIZER.encode())
    put(out/'PRODUCTION_ENTRY_WHOLE_INVERSES.json',enc({'schema':'heptatorch.scalartype.explicit-production-entry-whole-inverses.v1','relations':relations,'existing_R53_production_chain_modified':False,'same_admission_engine_and_immutable_Snapshot':True,'same_real_check_root_accounting':True,'shared_original_scope_whole_bytes_unchanged':True,'new_materializer':pin(MATERIALIZER.encode())}))
    rows=[]
    for path in sorted(out.rglob('*')):
        if path.is_file():rows.append({'path':str(path.relative_to(out)),**pin(path.read_bytes())})
    put(out/'PRODUCTION_ENTRY_SOURCE_CENSUS.json',enc({'schema':'heptatorch.scalartype.explicit-production-entry-source-census.v1','files':rows}))
    print(json.dumps({'status':'PASS_COMPLETE_PRODUCTION_SOURCES_PREPARED_NOT_EXECUTED','output':str(out),'files':len(rows)},sort_keys=True))
if __name__=='__main__':main()
