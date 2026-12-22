function deriveTransportSourceWorkflow(I,B,H){
 const checks=[],edits=[];function need(v,s){if(!v)throw Error(s);checks.push(s);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","whole source available "+p.path);const q=H.identity(raw);need(q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256,"whole source identity "+p.path);return raw;}
 need(I.schema==="heptatorch.fixed-upstream.transport-source-ci-construction.v1","fixed source workflow constructor schema");
 need(Number.isSafeInteger(I.expected_controls)&&I.expected_controls>0,"actual authored finite SOURCE control population");
 const donor=read(I.donor),script=read(I.control_program);
 const files=I.files;
 need(files.length===11&&new Set(files.map(p=>p.path)).size===11,"eleven exact complete executable and agreement inputs");
 for(const p of files){read(p);need(!p.path.startsWith("/")&&!p.path.split("/").some(x=>!x||x==="."||x==="..")&&!/\s/.test(p.path),"safe exact repository path");}
 need(files.some(p=>same(p,I.control_program))&&files.some(p=>same(p,I.control_input)),"both actual SOURCE control files in input closure");
 need(files.some(p=>same(p,I.transport_program))&&files.some(p=>same(p,I.transport_input)),"both actual transport implementation files in input closure");
 const pyCount=files.filter(p=>p.path.endsWith(".py")).length;
 need(pyCount===6,"six complete Python modules compiled before controls");
 need(script.includes("--repository")&&script.includes("--input")&&script.includes("--output"),"whole actual control program exposes all three CLI arguments");
 const declaration={schema:"heptatorch.fixed-upstream.transport-source-inputs.v1",status:"PENDING_ACTUAL_CPYTHON_SOURCE_CONTROLS",files,
  expected_controls:I.expected_controls,original_upstream_modules_unchanged:true,explicit_controlled_HTTP_opener:true,
  actual_network_executed:false,actual_native_executed:false,actual_Torch_executed:false,actual_HIA_executed:false,
  source_only:true};
 const declarationRaw=JSON.stringify(declaration,null,2)+"\n";
 const declarationPin={path:I.manifest_path,...H.identity(declarationRaw)};
 const pins=[declarationPin,...files];
 let raw=donor;
 function replace(before,after,label){need(before!==after,"actual edit "+label);let count=0,at=0;while((at=raw.indexOf(before,at))>=0){
  edits.push({label,offset_in_current_before_bytes:H.utf8(raw.slice(0,at)).length,before,after});
  raw=raw.slice(0,at)+after+raw.slice(at+before.length);at+=after.length;count++;
 }need(count>0,"old literal exists "+label);}
 replace("name: Public argmin and argmax46 independent SOURCE controls\n","name: Bounded upstream HTTP transport independent SOURCE controls\n","display name");
 const triggerBefore=raw.slice(raw.indexOf("    paths:\n"),raw.indexOf("  workflow_dispatch:"));
 replace(triggerBefore,"    paths:\n"+[I.workflow_path,...pins.map(p=>p.path)].sort().map(p=>"      - "+p+"\n").join(""),"only exact runtime trigger paths");
 replace("hia-public-arg-reduce-source","hia-upstream-source-transport-source","independent concurrency");
 replace("Check out the four exact Arg46 SOURCE inputs","Check out all exact transport and original source control inputs","checkout title");
 const sparseAt=raw.indexOf("          sparse-checkout: |\n"),sparseEnd=raw.indexOf("      - name: Select CPython",sparseAt);
 replace(raw.slice(sparseAt,sparseEnd),"          sparse-checkout: |\n"+[I.workflow_path,...pins.map(p=>p.path)].sort().map(p=>"            /"+p+"\n").join(""),"complete source checkout");
 replace("Verify every complete fixed input and compile all three Python sources","Verify all twelve complete fixed inputs and compile all six Python sources","preflight title");
 replace("ARG_SOURCE_SCOPE","TRANSPORT_SOURCE_SCOPE","scope environment");
 replace("public-arg-reduce-source-","upstream-source-transport-source-","distinct complete artifact scope");
 const pinsLine=raw.match(/^          pins=json\.loads\(.+\)$/m);
 need(Boolean(pinsLine),"whole original literal pin table");
 replace(pinsLine[0],"          pins=json.loads("+JSON.stringify(JSON.stringify(pins))+")","whole three-identity input table");
 replace("heptatorch.public-arg-reduce.SOURCE-preflight.v1","heptatorch.fixed-upstream.transport-SOURCE-preflight.v1","preflight schema");
 replace('assert len(pins)==5 and len({pin["path"] for pin in pins})==5','assert len(pins)==12 and len({pin["path"] for pin in pins})==12',"actual input count");
 replace('assert declaration["schema"]=="heptatorch.public-arg-reduce.independent-source-inputs.v1"','assert declaration["schema"]=="heptatorch.fixed-upstream.transport-source-inputs.v1"',"manifest schema");
 replace('assert declaration["files"]==pins[1:] and len(report["compiled_python"])==3','assert declaration["files"]==pins[1:] and len(report["compiled_python"])==6',"actual full Python source count");
 const oldFields='              assert declaration["expected_arg_controls"]==46\n              assert declaration["original_checker_program_unchanged"] is True\n              assert declaration["explicit_nonnumeric_call_recorder"] is True and declaration["source_only"] is True\n';
 const newFields='              assert declaration["expected_controls"]=='+I.expected_controls+'\n              assert declaration["original_upstream_modules_unchanged"] is True\n              assert declaration["explicit_controlled_HTTP_opener"] is True and declaration["source_only"] is True\n              assert declaration["actual_network_executed"] is False\n';
 replace(oldFields,newFields,"actual manifest control boundary");
 const executeStart=raw.indexOf("      - name: Execute all46 unchanged actual Arg SOURCE controls\n");
 const executeEnd=raw.indexOf("      - name: Retain the complete original report",executeStart);
 need(executeStart>=0&&executeEnd>executeStart,"whole original isolated checker stage");
 const stage=[
 "      - name: Execute all fixed bounded HTTP transport SOURCE controls",
 "        id: transport_controls",
 "        if: always() && steps.inputs.outcome == 'success'",
 "        shell: bash","        run: |","          set -euo pipefail",
 "          control_exit=0",
 "          python3.12 -I -S -B "+I.control_program.path+" \\",
 '            --repository "$GITHUB_WORKSPACE" \\',
 '            --input "$GITHUB_WORKSPACE/'+I.control_input.path+'" \\',
 '            --output "$TRANSPORT_SOURCE_SCOPE/transport-controls" \\',
 '            > "$TRANSPORT_SOURCE_SCOPE/transport-controls.stdout" 2> "$TRANSPORT_SOURCE_SCOPE/transport-controls.stderr" || control_exit=$?',
 "          printf '%s\\n' \"$control_exit\" > \"$TRANSPORT_SOURCE_SCOPE/transport-controls.exit\"",
 '          exit "$control_exit"',""].join("\n");
 replace(raw.slice(executeStart,executeEnd),stage,"actual full SOURCE controls CLI and exit capture");
 replace("SOURCE_ARG_OUTCOME","SOURCE_TRANSPORT_OUTCOME","actual child outcome environment");
 replace("steps.arg_controls.outcome","steps.transport_controls.outcome","actual child step id");
 replace("HEPTATORCH_ARG_REDUCE_SOURCE_V1 ","HEPTATORCH_UPSTREAM_TRANSPORT_SOURCE_V1 ","complete original record marker");
 replace("heptatorch.public-arg-reduce.SOURCE46-actual-readback.v1","heptatorch.fixed-upstream.transport-SOURCE-actual-readback.v1","readback schema");
 replace("original_checker_program_unchanged=True","original_upstream_modules_unchanged=True","accurate unchanged-source statement");
 replace('"arg46.stdout","arg46.stderr","arg46.exit","arg46/source-report.json"','"transport-controls.stdout","transport-controls.stderr","transport-controls.exit","transport-controls/source-report.json"',"all actual source report paths");
 replace('assert len(preflight["inputs"])==5 and len(preflight["compiled_python"])==3','assert len(preflight["inputs"])==12 and len(preflight["compiled_python"])==6',"actual preflight readback count");
 replace('("arg46",46,"heptatorch.public.arg-reduce.source-controls.v1")','("transport-controls",'+I.expected_controls+',"'+I.control_report_schema+'")',"actual SOURCE report population and schema");
 replace('assert report["schema"]==schema and report["status"]=="PASS_SOURCE_CONTROLS"','assert report["schema"]==schema and report["status"]=="'+I.control_report_status+'"',"actual SOURCE report success token");
 const fs=raw.indexOf('                  assert report["CPython_source_compiled"] is True\n'),fe=raw.indexOf('                  assert retained[role+".stderr"]==b""\n',fs);
 need(fs>=0&&fe>fs,"whole original SOURCE-only report flags");
 const flags=Object.entries(I.control_report_flags).map(([key,value])=>'                  assert report['+JSON.stringify(key)+'] is '+(value?"True":"False")+"\n").join("");
 replace(raw.slice(fs,fe),flags,"exact authored control report execution boundaries");
 replace('status="PASS46_ACTUAL_CPYTHON_SOURCE_CONTROLS_ONLY",\n                  arg_controls=46,','status="PASS_BOUNDED_TRANSPORT_ACTUAL_CPYTHON_SOURCE_CONTROLS_ONLY",\n                  transport_source_controls='+I.expected_controls+',',"accurate final SOURCE-only scope");
 const upload=raw.indexOf("      - name: Preserve the original report, exact source inputs and complete process streams");
 const pathAt=raw.indexOf("          path: |\n",upload),pathEnd=raw.indexOf("          if-no-files-found:",pathAt);
 need(pathAt>=0&&pathEnd>pathAt,"whole original always-upload path list");
 const scopeLine=raw.slice(pathAt,pathEnd).split("\n")[1];
 replace(raw.slice(pathAt,pathEnd),"          path: |\n"+scopeLine+"\n"+[I.workflow_path,...pins.map(p=>p.path)].sort().map(p=>"            "+p+"\n").join(""),"all complete sources and original process files archived");
 const after=raw;
 let restored=after;
 for(const e of [...edits].reverse()){
  const at=e.offset_in_current_before_bytes;
  need(H.utf8(restored.slice(0,at)).length===at,"ASCII original sequential offset is a byte offset");
  need(restored.slice(at,at+e.after.length)===e.after,"complete new literal at exact reverse offset");
  restored=restored.slice(0,at)+e.before+restored.slice(at+e.after.length);
 }
 need(restored===donor,"entire original SOURCE workflow recovered byte for byte");
 need((after.match(/^      - name:/gm)||[]).length===6,"six original stage boundaries preserved");
 function wholeFunction(s,name,next){const b=s.indexOf("          "+next),a=s.lastIndexOf("          def "+name+"(",b);need(a>=0&&b>a,"complete original function span");return s.slice(a,b);}
 for(const [name,next]of [["identity","def whole("],["whole","def emit("],["emit","readback="]])need(wholeFunction(after,name,next)===wholeFunction(donor,name,next),"original complete "+name+" function unchanged");
 need(after.includes("size=12288")&&after.includes("if: always()")&&after.includes('exit "$control_exit"'),"complete original record emission and failure preservation");
 return {schema:"heptatorch.fixed-upstream.transport-source-ci-return.v1",manifest:{pin:declarationPin,complete_utf8:declarationRaw},workflow:{pin:{path:I.workflow_path,...H.identity(after)},complete_utf8:after},complete_forward_inverse:{before:I.donor,after:{path:I.workflow_path,...H.identity(after)},complete_before_utf8:donor,complete_after_utf8:after,edits,whole_inverse_identity:H.identity(restored),whole_inverse_equals_before:true},checks,check_count:checks.length,actual_CPython_executed:false,actual_network_executed:false,actual_native_executed:false,actual_Torch_executed:false};
}
