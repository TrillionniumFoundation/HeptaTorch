function deriveBool25CompileOnlyWorkflow(subject,U){
 const checks=[];function need(ok,label){if(!ok)throw Error("Bool compile WF: "+label);checks.push({label,passed:true});}
 const ns="tools/host_receivers/bool25_original_code_associations_v1";
 const wfPath=".github/workflows/hia-bool25-original-code-associations.yml";
 const roster=JSON.parse(subject.complete_parent_roster);
 const rows=roster.files.filter(x=>x.path.startsWith(ns+"/"));
 need(rows.length===12&&new Set(rows.map(x=>x.path)).size===12,"exact twelve unchanged production files");
 const contract=JSON.parse(subject.complete_contract);
 need(JSON.stringify(U.identity(subject.complete_program))===JSON.stringify(contract.program),"whole compile-only program pinned by original contract");
 need(contract.required_input_files.length===9,"all nine original source/report inputs");
 for(const row of contract.required_input_files){
   const found=rows.find(x=>x.path===ns+"/"+row.path);
   need(!!found&&found.sha===row.blob_sha&&found.bytes===row.bytes&&found.sha256===row.sha256,"entire original input "+row.path);
 }
 for(const [name,raw] of [["compile_associations.py",subject.complete_program],["contract.json",subject.complete_contract]]){
   const found=rows.find(x=>x.path===ns+"/"+name),got=U.identity(raw);
   need(found&&found.bytes===got.bytes&&found.sha256===got.sha256,"unchanged "+name);
 }
 need(contract.optional_original_outer_report.identity.bytes===68518546&&contract.optional_original_outer_report.identity.sha256==="b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb","fourth association requires whole fixed outer report");
 const basis=JSON.parse(subject.complete_workflow_basis);
 const checkout=basis.jobs.controls.steps.find(x=>x.uses&&x.uses.startsWith("actions/checkout@")).uses;
 const upload=basis.jobs.controls.steps.find(x=>x.uses&&x.uses.startsWith("actions/upload-artifact@")).uses;
 need(checkout==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&upload==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","same immutable actions as completed original CPython controls");
 const pins=Object.fromEntries(rows.map(x=>[x.path,{bytes:x.bytes,sha256:x.sha256}]));
 const admission=String.raw`set -euo pipefail
python3.12 -I -S -B - <<'PY'
import hashlib,json,os,stat,sys,traceback
from pathlib import Path
PINS=__PINS__
root=Path.cwd().resolve(strict=True)
output=Path(os.environ["RUNNER_TEMP"])/"bool25-original-code-associations"
output.mkdir(parents=True,exist_ok=False)
fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
result={"schema":"heptatorch.bool25.compile-only.workflow-source-admission.v1","status":"STARTED","complete_source_reads":[],"actual_CPython_compilation_executed":False,"archived_code_executed":False,"native_executed":False,"Torch_executed":False,"full_original_qualification":False}
def ident(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def stable(path):
    before=path.lstat()
    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        raw=stream.read()
        after=os.fstat(stream.fileno())
    final=path.lstat()
    assert all(getattr(before,k)==getattr(opened,k)==getattr(after,k)==getattr(final,k) for k in fields)
    return raw,{k:getattr(final,k) for k in fields}
try:
    assert __debug__ and sys.implementation.name=="cpython" and tuple(sys.version_info[:3])==(3,12,3)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    result["actual_interpreter"]={"implementation":sys.implementation.name,"version":list(sys.version_info[:3]),"full_version":sys.version,"executable":str(Path(sys.executable).resolve(strict=True)),"isolated":sys.flags.isolated,"no_site":sys.flags.no_site,"dont_write_bytecode":sys.flags.dont_write_bytecode,"optimize":sys.flags.optimize}
    result["workflow_context"]={k:os.environ[k] for k in ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKFLOW_REF")}
    for name,wanted in PINS.items():
        raw,physical=stable(root/name)
        assert ident(raw)==wanted,name
        result["complete_source_reads"].append({"path":name,"identity":wanted,"current_physical":physical})
    raw,physical=stable(root/"__WF__")
    result["current_workflow"]={"path":"__WF__","identity":ident(raw),"current_physical":physical}
    (output/"workflow.json").write_bytes(raw)
    result["status"]="PASS_TWELVE_COMPLETE_FIXED_INPUTS_ONLY"
except BaseException as error:
    result["status"]="FAIL_COMPILE_ONLY_WORKFLOW_SOURCE_ADMISSION"
    result["error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
    raise
finally:
    raw=(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
    assert len(raw)<=1048576
    with (output/"source-admission.json").open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"status":result["status"],"complete_source_admission":ident(raw)},sort_keys=True))
PY
`.replace("__PINS__",JSON.stringify(pins)).replaceAll("__WF__",wfPath);
 const execute='set -euo pipefail\npython3.12 -I -S -B '+ns+'/compile_associations.py --inputs '+ns+' --output "$RUNNER_TEMP/bool25-original-code-associations/associations"\n';
 const emit=String.raw`set -euo pipefail
python3.12 -I -S -B - <<'PY'
import hashlib,json,os,stat
from pathlib import Path
root=Path(os.environ["RUNNER_TEMP"])/"bool25-original-code-associations"
spec=[("source-admission.json",1048576),("associations/result.json",8388608)]
rows=[]
missing=[]
total=0
fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
for name,limit in spec:
    path=root/name
    if not path.exists():
        missing.append(name)
        continue
    before=path.lstat()
    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        raw=stream.read(limit+1)
        assert stream.read(1)==b""
        after=os.fstat(stream.fileno())
    final=path.lstat()
    assert all(getattr(before,k)==getattr(opened,k)==getattr(after,k)==getattr(final,k) for k in fields)
    assert len(raw)<=limit
    text=raw.decode("ascii")
    assert text.encode("ascii")==raw
    identity={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    count=max(1,(len(text)+8191)//8192)
    total+=len(raw)
    assert total<=9437184
    for index in range(count):
        offset=index*8192
        print(json.dumps({"status":"COMPLETE_BOOL25_CODE_ASSOCIATION_REPORT_TEXT","file":name,"identity":identity,"part_index":index,"part_count":count,"text_offset":offset,"text":text[offset:offset+8192]},sort_keys=True,ensure_ascii=True,allow_nan=False))
    assert path.read_bytes()==raw
    check=path.lstat()
    assert all(getattr(final,k)==getattr(check,k) for k in fields)
    rows.append({"file":name,"identity":identity,"parts":count,"current_physical":{k:getattr(final,k) for k in fields}})
index={"schema":"heptatorch.bool25.compile-only.complete-report-export.v1","status":"COMPLETE_AVAILABLE_ORIGINAL_REPORT_BYTES_ONLY","complete_files":rows,"missing_files":missing,"total_raw_bytes":total,"archive_or_native_executed":False,"full_original_qualification":False}
if root.exists():
    with (root/"export-index.json").open("x",encoding="ascii") as stream:
        json.dump(index,stream,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)
        stream.write("\n")
print(json.dumps(index,sort_keys=True,ensure_ascii=True,allow_nan=False))
PY
`;
 const gh=s=>"$"+"{{ "+s+" }}";
 const workflow={
   name:"Bool25 original source CodeType associations only",
   on:{push:{branches:["main","hia/continuation-20261215"],paths:[wfPath,ns+"/**"]}},
   permissions:{contents:"read"},
   jobs:{compile:{ "runs-on":"ubuntu-24.04","timeout-minutes":10,steps:[
     {name:"Checkout the twelve complete immutable compilation inputs",uses:checkout,with:{ref:gh("github.sha"),"persist-credentials":false,"sparse-checkout":ns+"\n"+wfPath,"sparse-checkout-cone-mode":false}},
     {name:"Verify exact CPython 3.12.3 and every complete original input",run:admission},
     {name:"Compile all four sources and compare the three stored original CodeType maps",run:execute},
     {name:"Export every complete success or failure report in bounded original text parts",if:"always()",run:emit},
     {name:"Preserve complete original reports and the actual workflow",if:"always()",uses:upload,with:{name:"bool25-original-code-associations-"+gh("github.run_id")+"-"+gh("github.run_attempt"),path:gh("runner.temp")+"/bool25-original-code-associations","if-no-files-found":"error","retention-days":30}}
   ]}}
 };
 const raw=JSON.stringify(workflow,null,2)+"\n";
 need(workflow.jobs.compile.steps.length===5,"five exact workflow steps");
 need(!("env" in workflow.jobs.compile),"no job-level runner context");
 need(workflow.jobs.compile.steps[0].with.ref===gh("github.sha"),"same committed source checkout");
 need(!execute.includes("--outer-report"),"default path cannot claim fourth historical association");
 need(!raw.includes("workflow_dispatch")&&!raw.includes("contents\":\"write"),"push-only read-only source workflow");
 need(workflow.jobs.compile.steps.slice(3).every(x=>x.if==="always()"),"both evidence export and artifact preserve failure");
 need(subject.complete_program.includes('tuple(sys.version_info[:3]) == (3, 12, 3)')&&admission.includes("tuple(sys.version_info[:3])==(3,12,3)"),"actual program and workflow enforce same exact CPython patch");
 need(subject.complete_program.includes('"PASS_THREE_STORED_CODE_ASSOCIATIONS_FOUR_COMPILE_ORACLES_ONLY"')&&subject.complete_program.includes('"full_original_qualification": False'),"program preserves partial association/full-qualification boundary");
 need(subject.complete_program.includes('finally:\n        raw = (json.dumps(result')&&subject.complete_program.includes('with (output / "result.json").open("xb")'),"actual original whole failure report retained");
 need(emit.includes('("associations/result.json",8388608)')&&emit.includes('count=max(1,(len(text)+8191)//8192)')&&emit.includes('assert path.read_bytes()==raw'),"whole bounded report/empty part/full byte readback");
 const result={schema:"heptatorch.bool25.compile-only.workflow-derivation.v1",status:"SOURCE_ONLY_EXECUTABLE_WORKFLOW_PREPARED_NOT_EXECUTED",complete_original_production_roster:rows,complete_workflow:raw,workflow_identity:U.identity(raw),workflow_path:wfPath,complete_checks:checks,checks:checks.length,default_associations:3,complete_original_sources_compiled_when_executed:4,optional_outer_report:contract.optional_original_outer_report,original_twelve_production_bytes_modified:false,source_CPython_executed:false,archive_decoded:false,original_semantics_replayed:false};
 return result;
}