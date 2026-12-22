function buildPermuteSourceWorkflow(I,B,H){
"use strict";const F={"source_checker":{"path":"tests/public_tensor_permute_native_v1/check_execution_source.py","blob_sha":"2e8a7f418d42383eb91b536f805729ed30ba516b","bytes":9743,"sha256":"7a896cd010d9bf792c24cd861e85a7ac2ec8a15ef06f117ae0f4637272a548a7"},"counts":{"reference_cases":27,"native_per_cold":27,"comparisons":54,"processes":3,"permute_calls_per_cold":30,"as_strided_calls_per_cold":4,"clone_calls_per_cold":1,"backward_calls_per_cold":19,"retain_calls_per_cold":24,"mutations_per_cold":1,"expected_refusals_per_cold":5}},CHECKER="import hashlib, json, os, stat\nfrom pathlib import Path\nPINS = json.loads(@PINS@)\ndef unique(pairs):\n    result={}\n    for key,value in pairs:\n        if key in result:\n            raise ValueError(\"duplicate whole SOURCE key: \"+key)\n        result[key]=value\n    return result\ndef invalid(value):\n    raise ValueError(\"nonfinite whole SOURCE constant: \"+value)\ndef whole(path,pin=None):\n    path=Path(path)\n    before=path.lstat()\n    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1\n    with path.open(\"rb\") as f:\n        opened=os.fstat(f.fileno())\n        raw=f.read()\n        closed=os.fstat(f.fileno())\n    after=path.lstat()\n    fields=(\"st_dev\",\"st_ino\",\"st_mode\",\"st_nlink\",\"st_size\",\"st_mtime_ns\",\"st_ctime_ns\")\n    assert all(tuple(getattr(x,k) for k in fields)==tuple(getattr(before,k) for k in fields)\n               for x in (opened,closed,after))\n    assert len(raw)==before.st_size\n    identity=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),\n        blob_sha=hashlib.sha1(b\"blob \"+str(len(raw)).encode(\"ascii\")+b\"\\0\"+raw).hexdigest())\n    if pin is not None:\n        assert identity=={k:pin[k] for k in (\"bytes\",\"sha256\",\"blob_sha\")}\n    return json.loads(raw.decode(\"utf-8\",\"strict\"),object_pairs_hook=unique,parse_constant=invalid),identity\nP,_=whole(PINS[\"public\"][\"path\"],PINS[\"public\"])\nE,_=whole(PINS[\"scalar\"][\"path\"],PINS[\"scalar\"])\nD,_=whole(PINS[\"diagnostic\"][\"path\"],PINS[\"diagnostic\"])\nreport,fact=whole(\"build/permute27-execution-source/report.json\")\nassert report[\"schema\"]==\"heptatorch.permute.fixed27.actual-source-preflight.v1\"\nassert report[\"status\"]==\"PASS_ACTUAL_CPYTHON_PERMUTE27_SOURCE_LOADERS_ONLY\"\nassert report[\"actual_CPython\"] is True and report[\"actual_native\"] is False\nassert report[\"actual_Torch\"] is False and report[\"Owner_constructed\"] is False\nassert report[\"numeric_qualification\"] is False and report[\"included_in_core61\"] is False\nassert report[\"complete_failures\"]==report[\"secondary\"]==report[\"rejected_execution_events\"]==[]\nassert report[\"complete_public_installation_contract\"]==P\nassert report[\"complete_parent_scalar_execution\"]==E\nassert report[\"complete_diagnostic_declaration\"]==D\nassert D[\"public_installation_contract\"]==PINS[\"public\"]\nassert D[\"parent_scalar_execution\"]==PINS[\"scalar\"]\nassert D[\"counts\"]==json.loads(@COUNTS@)\nassert D[\"numeric_qualified\"] is False and D[\"full_PyTorch_qualified\"] is False\nassert D[\"old_image_qualification_transferred\"] is False and D[\"process_seconds\"]==600\nrows=report[\"complete_contexts\"]\nassert report[\"complete_context_count\"]==len(rows)==2\nassert [r[\"branch\"] for r in rows]==[\"native_source\",\"reference_source\"]\nassert [r[\"reference_source_branch\"] for r in rows]==[False,True]\nassert all(r[\"phase\"]==\"COMPLETE_REAL_SOURCE_LOADERS_ONLY\"\n    and r[\"complete_public_return\"]==P and r[\"complete_execution_return\"]==E\n    and r[\"complete_diagnostic_return\"]==D and r[\"worker\"]==D[\"production_files\"][\"worker\"]\n    and r[\"actual_native\"] is False and r[\"actual_Torch\"] is False\n    and r[\"numeric_qualification\"] is False and r[\"complete_input_recheck\"]\n    for r in rows)\nassert report[\"complete_outer_input_recheck\"]\nprint(\"COMPLETE_FIXED27_SOURCE_OBSERVATION \"+json.dumps(dict(\n    status=\"PASS_ACTUAL_CPYTHON_FIXED27_COMPLETE_SOURCE_BINDING\",\n    report=fact,contexts=2,source_publication=D[\"source_publication_commit\"],\n    candidate_source=D[\"candidate_source\"],counts=D[\"counts\"],\n    actual_native=False,actual_Torch=False,numeric_qualification=False),\n    sort_keys=True,allow_nan=False),flush=True)\n",checks=[];
function need(v,name){if(!v)throw Error(name);checks.push({name,passed:true});}
function eq(a,b){const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;return JSON.stringify(norm(a))===JSON.stringify(norm(b));}
const expected={public:"tools/public_tensor_training_f64_mse_reductions_v1/contract.json",scalar:"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json",diagnostic:"tools/public_tensor_permute_native_v1/execution.json",source_checker:F.source_checker.path};
need(I.schema==="heptatorch.permute.fixed27.source-workflow-input.v1","exact workflow input");
need(eq(Object.keys(I.inputs).sort(),Object.keys(expected).sort())&&eq(Object.keys(B).sort(),Object.keys(expected).sort()),"four complete actual physical SOURCE gate inputs");
for(const [role,path]of Object.entries(expected)){
 const p=I.inputs[role],got=H.identity(B[role]);
 need(p.path===path&&got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,"complete actual bound gate input "+role);
}
need(eq(I.inputs.source_checker,F.source_checker),"complete published actual two-context checker");
const D=JSON.parse(B.diagnostic),E=JSON.parse(B.scalar),P=JSON.parse(B.public);
need(D.schema==="heptatorch.permute.fixed27.execution-source.v1"&&D.status==="SOURCE_ONLY_INDEPENDENT_DIAGNOSTIC_PENDING","complete final actual diagnostic declaration");
need(eq(D.public_installation_contract,I.inputs.public)&&eq(D.parent_scalar_execution,I.inputs.scalar)&&eq(E.public_installation_contract,I.inputs.public),"all same-image whole parent pins");
need(eq(D.candidate_source,E.candidate_source)&&eq(D.candidate_source,P.candidate_source)&&eq(D.counts,F.counts),"all same-image source pairs and exact finite counts");
need(D.numeric_qualified===false&&D.full_PyTorch_qualified===false&&D.old_image_qualification_transferred===false,"no qualification transfer");
const reportScript=CHECKER.replace("@PINS@",JSON.stringify(JSON.stringify(I.inputs))).replace("@COUNTS@",JSON.stringify(JSON.stringify(F.counts)));
const pinLines=Object.values(I.inputs).map(p=>"          "+p.sha256+"  "+p.path).join("\n");
const lines=[
"name: Permute fixed27 complete actual SOURCE loaders",
"on:","  push:","    branches:","      - main","      - hia/continuation-20261215","    paths:",
"      - tests/public_tensor_permute_native_v1/**","      - tools/public_tensor_permute_native_v1/**",
"      - tools/public_tensor_training_f64_mse_reductions_v1/**","      - tests/public_tensor_training_f64_mse_reductions_v1/**",
"      - tools/public_tensor_mse_scalar_broadcast_cases_v1/**","      - tests/public_tensor_mse_scalar_broadcast_cases_v1/**",
"      - tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/**",
"      - tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/**",
"      - .github/workflows/hia-public-permute-source.yml",
"permissions:","  contents: read","jobs:","  source:","    runs-on: ubuntu-24.04","    timeout-minutes: 15",
"    env:","      PYTHONDONTWRITEBYTECODE: '1'","    steps:",
"      - name: Check out exact SOURCE and complete immutable ancestry",
"        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:",
"          ref: "+"$"+"{{ github.sha }}","          fetch-depth: 0",
"      - name: Execute both complete fixed27 SOURCE loader contexts","        shell: bash","        run: |",
"          set -euo pipefail","          sha256sum --check <<'PINS'",pinLines,"          PINS",
"          python3.12 -I -S -B "+I.inputs.source_checker.path+" \\",
"            --contract-sha256 "+I.inputs.public.sha256+" \\",
"            --execution-sha256 "+I.inputs.scalar.sha256+" \\",
"            --diagnostic-sha256 "+I.inputs.diagnostic.sha256+" \\",
"            --output build/permute27-execution-source",
"      - name: Bind the entire real SOURCE report and both whole returned contexts","        shell: bash","        run: |",
"          set -euo pipefail","          python3.12 -I -S -B - <<'PY'",
...reportScript.trimEnd().split("\n").map(line=>"          "+line),"          PY",
"      - name: Preserve every complete SOURCE return and failure report","        if: always()",
"        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","        with:",
"          name: permute27-execution-source-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}",
"          path: build/permute27-execution-source/","          if-no-files-found: error",""];
const content=lines.join("\n");
need((content.match(/^      - name:/gm)||[]).length===4&&content.includes("fetch-depth: 0"),"four standalone SOURCE steps preserve complete history");
return {schema:"heptatorch.permute.fixed27.source-workflow-return.v1",status:"READY_ACTUAL_FULL_SOURCE_CONTEXT_GATE_NOT_EXECUTED",inputs:I,output:{path:".github/workflows/hia-public-permute-source.yml",...H.identity(content),content},complete_report_checker:{...H.identity(reportScript),content:reportScript},checks,check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,numeric_qualification:false,refs_written:false};
}