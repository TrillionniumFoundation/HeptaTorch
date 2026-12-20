function deriveExpNativeWorkflow(I,U,G){
"use strict";
const checks=[],edits=[],id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(v,s){if(!v)throw Error("Exp workflow SOURCE: "+s);checks.push({label:s,ok:true});}
const n=JSON.parse(I.native_contract_raw),a=JSON.parse(I.application_contract_raw),t=JSON.parse(I.window_contract_raw);
need(n.namespace==="tools/current_runtime/main3908_exp_native_v1"&&n.native_execution_enabled===false,"new native namespace disabled");
need(a.namespace==="tests/main3908_exp_public48_v1"&&a.execution_enabled===false,"new96-case application disabled");
need(t.namespace==="tools/current_runtime/main3908_exp_application_gate_v1"&&t.native_execution_enabled===false,"new window profile disabled");
let pins={};
for(const rows of [Object.entries(n.repository_inputs),Object.entries(t.complete_repository_inputs),I.window_roster.map(r=>[r.path,r])])for(const [path,p]of rows){
 const v={bytes:p.bytes,sha256:p.sha256};if(pins[path])need(same(pins[path],v),"equal collision "+path);pins[path]=v;
}
pins=Object.fromEntries(Object.entries(pins).sort(([x],[y])=>x.localeCompare(y)));
need(Object.keys(pins).length===602,"complete602 new current pin rows");
for(const r of [...I.native_roster,...I.application_roster,...I.window_roster])need(same(pins[r.path],{bytes:r.bytes,sha256:r.sha256}),"fixed production "+r.path);
need(same(n.candidate,a.source)&&same(n.candidate,t.source),"new source identity across three namespaces");
need(same(t.native_contract,id(I.native_contract_raw))&&same(a.native_producer.contract,id(I.native_contract_raw)),"two whole native contract edges");
need(same(t.application_contract.identity,id(I.application_contract_raw)),"whole application contract edge");
need(Object.keys(a.historical_inputs).length===135&&same(a.historical_inputs,I.parent_pin_maps[1].rows),"exact original135 historical rows");
const cones=[...new Set(Object.keys(pins).map(p=>p.startsWith("tools/current_runtime/")?p.split("/").slice(0,3).join("/"):p.startsWith(".github/workflows/")?".github/workflows":p.split("/").slice(0,2).join("/")))].sort();
let raw=I.parent_workflow_raw;
function edit(before,after,reason){
 need(before&&after&&raw.split(before).length===2,"unique workflow edit "+reason);
 const at=raw.indexOf(before),next=raw.slice(0,at)+after+raw.slice(at+before.length);
 edits.push({at,before,after,reason,before_source:id(raw),after_source:id(next)});raw=next;
}
function pinLiteral(p){return JSON.stringify(p,null,2).split("\n").map((line,i)=>i?"          "+line:line).join("\n");}
const wp=Object.fromEntries(I.window_roster.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]));
for(const [i,map]of [[0,pins],[2,wp]]){const p=I.parent_pin_maps[i];edit(I.parent_workflow_raw.slice(p.at,p.end),pinLiteral(map),"complete dictionary "+i);}
edit('name: "HIA dptr-inline3908 double-cold original48 behavior and bounded report windows"','name: "HIA Exp3908 SOURCE controls and disabled double-cold original48 qualification"',"new workflow title");
edit('      - "tools/current_runtime/main3908_dptr_inline_native_v1/**"\n      - "tools/current_runtime/main3908_dptr_inline_source_v1/**"\n      - "tests/main3908_dptr_inline_public48_v1/**"\n      - "tools/current_runtime/main3908_dptr_inline_application_gate_v1/**"\n      - ".github/workflows/hia-main3908-dptr-inline-native.yml"',
'      - "tools/current_runtime/main3908_exp_native_v1/**"\n      - "tools/current_runtime/main3908_exp_source_v1/**"\n      - "tools/current_runtime/main3908_exp_preflight_v1/**"\n      - "tests/main3908_exp_public48_v1/**"\n      - "tools/current_runtime/main3908_exp_application_gate_v1/**"\n      - ".github/workflows/hia-main3908-exp-native.yml"',"independent push paths");
edit('  native:\n    if: "true"\n','  native:\n    needs: "source_controls"\n    if: "false"\n',"independent disabled native job after SOURCE-only job");
edit('name: "Check out dptr-inline3908 source, complete new source qualification and independent native controller"','name: "Check out Exp3908 source and independently qualified new native controller"',"new producer checkout title");
const cs=raw.indexOf("          sparse-checkout: |\n"),ce=raw.indexOf("      -\n",cs);
need(cs>0&&ce>cs,"whole producer sparse checkout span");
edit(raw.slice(cs,ce),"          sparse-checkout: |\n"+cones.map(x=>"            "+x).join("\n")+"\n","all19 exact current input cones");
edit('name: "Admit all3908 inline bodies, complete new actual source reports,64 units and unchanged21-import Owner"','name: "Admit repaired Exp3908 bodies, complete actual SOURCE reports,64 units and unchanged Owner"',"new source phase description");
edit('contract=json.loads(Path("tools/current_runtime/main3908_dptr_inline_native_v1/contract.json").read_bytes())','contract=json.loads(Path("tools/current_runtime/main3908_exp_native_v1/contract.json").read_bytes())',"whole new native activation contract");
edit('assert contract[\'candidate\']=={"bytes":13712857,"sha256":"75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38"}','assert contract[\'candidate\']=='+JSON.stringify(n.candidate),"whole new source identity");
edit("assert contract['source_preflight_actual_receipt']['status']=='PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY'","assert contract['source_preflight_actual_receipt']['status']=='PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY'","new actual SOURCE-only qualification status");
edit("assert contract['original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':31671,'accepted':True}","assert contract['original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':32729,'accepted':True}","new strict external call population");
edit("assert len(pins)==397","assert len(pins)==602","602 complete current identities");
edit("'status':'PASS_COMPLETE_MAIN3908_DPTR_INLINE_NATIVE_PRODUCTION_PINS'","'status':'PASS_COMPLETE_MAIN3908_EXP_NATIVE_PRODUCTION_PINS'","new native pin status");
for(const phase of ["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"]){
 const line='          python3.12 -I -S -B tools/current_runtime/main3908_dptr_inline_native_v1/run.py --phase '+phase+' --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3908-dptr-inline"';
 edit(line,line.replace("tools/current_runtime/main3908_dptr_inline_native_v1",n.namespace).replace("hia-main3908-dptr-inline","hia-main3908-exp"),"same native "+phase+" CLI");
}
const oldT="tools/current_runtime/main3908_dptr_inline_application_gate_v1",oldTS="c8222a023f7b6d838bcfe851c345d20636cc343589fd5f7d03946871691df29c",newTS=id(I.window_contract_raw).sha256;
const control='          python3.12 -I -S -B '+oldT+'/source_check.py --output "$RUNNER_TEMP/hia-main3908-dptr-inline/application-workflow-source" --contract-sha256 '+oldTS;
edit(control,control.replace(oldT,t.namespace).replace("hia-main3908-dptr-inline","hia-main3908-exp").replace(oldTS,newTS),"same32 window SOURCE controls");
const app='          python3.12 -I -S -B tests/main3908_dptr_inline_public48_v1/controller.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$RUNNER_TEMP/hia-main3908-dptr-inline" --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --historical-root "$GITHUB_WORKSPACE/.toolchain/step3884-historical-reference" --output "$RUNNER_TEMP/hia-main3908-dptr-inline/applications/step16x2" --contract-sha256 fa9b12d0f845a448e98c3c6db2787fbcacecdf360eea91ae6ac8c075bb9b164c';
edit(app,app.replace("tests/main3908_dptr_inline_public48_v1",a.namespace).split("hia-main3908-dptr-inline").join("hia-main3908-exp").replace("fa9b12d0f845a448e98c3c6db2787fbcacecdf360eea91ae6ac8c075bb9b164c",id(I.application_contract_raw).sha256),"same96-case controller full CLI");
const archive='          python3.12 -I -S -B '+oldT+'/archive_windows.py --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --root "$RUNNER_TEMP/hia-main3908-dptr-inline" --output "$RUNNER_TEMP/hia-main3908-dptr-inline-artifact" --contract-sha256 400c4a5612528b71ddd8dfbaa44381340240a331a0c7861b173d578b7462026c --transport-contract-sha256 '+oldTS;
edit(archive,archive.replace(oldT,t.namespace).split("hia-main3908-dptr-inline").join("hia-main3908-exp").replace("400c4a5612528b71ddd8dfbaa44381340240a331a0c7861b173d578b7462026c",id(I.native_contract_raw).sha256).replace(oldTS,newTS),"same full attempted TAR and all bounded windows");
for(const which of ["upload","retry"]){
 const before='id: "'+which+'"\n        continue-on-error: true\n        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"\n        with:\n          name: "hia-main3908-dptr-inline-\${{ github.run_id }}-\${{ github.run_attempt }}"\n          path: "\${{ runner.temp }}/hia-main3908-dptr-inline-artifact/"';
 edit(before,before.split("hia-main3908-dptr-inline").join("hia-main3908-exp"),"original artifact "+which+" behavior");
}
const nativeCandidate=raw;

const sourceJob=[
"  source_controls:",'    runs-on: "ubuntu-24.04"',"    timeout-minutes: 60","    steps:",
'      - name: "Check out complete fixed Exp native and window SOURCE closure"',
'        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"',"        with:",
'          ref: "\${{ github.sha }}"',"          persist-credentials: false","          fetch-depth: 1",
'          filter: "blob:none"',"          sparse-checkout: |",...cones.map(p=>"            "+p),
'      - name: "Bind all602 complete SOURCE inputs and new native source controls"','        id: "native_source"',"        run: |","          set -euo pipefail",
'          mkdir -p "$RUNNER_TEMP/hia-main3908-exp-source-controls"',
'          export EXP_SOURCE_CONTROL_ROOT="$RUNNER_TEMP/hia-main3908-exp-source-controls"',
"          python3.12 -I -S -B - <<'PY' 2>&1 | tee \"$EXP_SOURCE_CONTROL_ROOT/pins.stdout-stderr.txt\"",
"          import ast, hashlib, json, os, stat, sys, traceback","          from pathlib import Path",
"          assert sys.version_info[:2] == (3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize",
"          output=Path(os.environ['EXP_SOURCE_CONTROL_ROOT'])",
"          report={'schema':'heptatorch.main3908.exp.native-source-workflow-pin-check.v1','status':'FAIL_SOURCE_PINS','source_only':True,'native_executed':False,'Torch_executed':False,'archive_decoded':False,'complete_inputs':[],'current_runtime_image':None,'qualification':'HOLD'}",
"          pins = "+pinLiteral(pins),
"          fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')",
"          state=lambda value:{k:getattr(value,k) for k in fields}","          code=1","          try:",
"              for name,wanted in pins.items():",
"                  path=Path(name).absolute();before=path.lstat()",
"                  assert stat.S_ISREG(before.st_mode) and path.resolve(strict=True)==path,name",
"                  with path.open('rb') as stream:",
"                      assert state(os.fstat(stream.fileno()))==state(before),name",
"                      raw=stream.read();after=os.fstat(stream.fileno())",
"                  assert state(before)==state(after)==state(path.lstat()),name",
"                  actual={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}",
"                  assert actual==wanted and len(raw)==before.st_size,name",
"                  if name.endswith('.py'):","                      ast.parse(raw,filename=name)",
"                      compile(raw,name,'exec',dont_inherit=True,optimize=0)",
"                  report['complete_inputs'].append({'path':name,'identity':actual,'physical':state(before)})",
"              assert len(report['complete_inputs'])==602",
"              report.update(status='PASS_COMPLETE602_EXP_NATIVE_SOURCE_PINS_ONLY',complete_inputs_bound=True)",
"              code=0","          except BaseException:","              report['complete_failure']=traceback.format_exc()",
"          finally:",
"              with (output/'complete-pin-report.json').open('x') as stream:json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False);stream.write('\\n')",
"              print(json.dumps({k:report.get(k) for k in ('status','source_only','native_executed','Torch_executed','archive_decoded','qualification','complete_failure')},sort_keys=True,allow_nan=False),flush=True)",
"          raise SystemExit(code)","          PY",
'          python3.12 -I -S -B '+n.namespace+'/check_source.py --output "$EXP_SOURCE_CONTROL_ROOT/native" 2>&1 | tee "$EXP_SOURCE_CONTROL_ROOT/native.stdout-stderr.txt"',
'      - name: "Run all32 unchanged real bounded window SOURCE controls"','        id: "window_source"',"        run: |","          set -euo pipefail",
'          python3.12 -I -S -B '+t.namespace+'/source_check.py --output "$RUNNER_TEMP/hia-main3908-exp-source-controls/windows" --contract-sha256 '+newTS+' 2>&1 | tee "$RUNNER_TEMP/hia-main3908-exp-source-controls/windows.stdout-stderr.txt"',
'      - name: "Save complete SOURCE reports and failures"','        if: "always()"',
'        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"',"        with:",
'          name: "hia-main3908-exp-source-controls-\${{ github.run_id }}-\${{ github.run_attempt }}"',
'          path: "\${{ runner.temp }}/hia-main3908-exp-source-controls/"',"          include-hidden-files: true",
'          if-no-files-found: "error"',"          retention-days: 14","          compression-level: 6",""].join("\n");
edit("jobs:\n  native:\n","jobs:\n"+sourceJob+"  native:\n","independent four-step SOURCE-only CPython job");
let inverse=raw;
for(const r of edits.slice().reverse()){
 need(inverse.slice(r.at,r.at+r.after.length)===r.after,"complete inverse coordinate "+r.reason);
 inverse=inverse.slice(0,r.at)+r.before+inverse.slice(r.at+r.after.length);
}
need(inverse===I.parent_workflow_raw,"whole146975-byte original workflow inverse");
need(raw.includes('  native:\n    needs: "source_controls"\n    if: "false"\n')&&n.native_execution_enabled===false,"native job and contract both disabled");
need((nativeCandidate.match(/^      -\s*$/gm)||[]).length===18,"original18 native steps preserved");
need((sourceJob.match(/^      - name:/gm)||[]).length===4,"exact4 SOURCE-only steps");
need(raw.includes('    timeout-minutes: 360\n')&&raw.includes('    timeout-minutes: 60\n'),"original native and independent SOURCE time bounds");
for(const fixed of ["6c31c2b753f923276a2e9138709f6cb3974bcfda","f33d8da316de8fdf27b504371f1a5310997ff548","b9fce978e015a616e846d98bddafaba52b2df14b"])need(raw.includes('ref: "'+fixed+'"'),"unchanged exact checkout "+fixed);
need(raw.includes(I.parent_workflow_raw.slice(I.parent_pin_maps[1].at,I.parent_pin_maps[1].end)),"whole historical135 dictionary unchanged");
need(raw.includes("always() && steps.cold.outcome == 'success' && steps.historical.outcome == 'success'"),"same cold+historical gate before96 original cases");
need(raw.includes("always() && steps.upload.outcome == 'failure'")&&raw.includes("overwrite: true"),"one original failed-upload retry");
need(raw.includes("assert contract['source_preflight_actual_receipt']['actual_CPython_source_report_qualification'] is True")&&raw.includes("assert contract['source_preflight_actual_receipt']['complete_reports_independently_received'] is True"),"actual native requires complete new actual SOURCE receipts");
return {schema:"heptatorch.main3908.exp.native-workflow-source-derivation-result.v1",
 status:"SOURCE_WORKFLOW_READY_NATIVE_JOB_DISABLED_CALLSITE_REGRESSION_PENDING",
 checks,check_count:checks.length,workflow:raw,workflow_identity:id(raw),workflow_git_blob_sha:G(raw,U),
 complete_before:I.parent_workflow_raw,complete_after:raw,edits,complete_coordinate_inverse:inverse,
 complete_source_pin_map:pins,complete_historical_pin_map:a.historical_inputs,complete_window_pin_map:wp,
 exact_input_cones:cones,original_native_steps:18,source_control_steps:4,
 current_native_contract:id(I.native_contract_raw),current_application_contract:id(I.application_contract_raw),current_window_contract:id(I.window_contract_raw),
 original_native_limits_unchanged:true,actual_native_job_enabled:false,
 actual_SOURCE_controls_executed:false,actual_native_executed:false,actual_Torch_executed:false,current_runtime_image:null,
 all17_callsite_regression_gate_installed:false,qualification:"HOLD_NEW_ACTUAL_SOURCE_NATIVE_ELF_STACK_96CASES_AND17CALLSITE_REGRESSIONS"};
}