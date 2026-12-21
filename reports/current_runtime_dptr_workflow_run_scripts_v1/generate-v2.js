function createCurrentDptrWorkflowRunRepair(U,G,X) {
 "use strict";
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(ok,reason)=>{if(!ok)throw new Error(reason);};
 const verify=(raw,pin)=>{const got=identity(raw);for(const key of ["blob_sha","bytes","sha256"])need(got[key]===pin[key],"complete fixed source "+key+" "+pin.blob_sha);return got;};
 const specifications=[
  {key:"current_runtime",path:".github/scripts/current-runtime/publish-qualification.sh",job:"current-runtime",name:"Publish the actual current-runtime qualification result",id:null,characters:32865,bytes:32869},
  {key:"dptr",path:".github/scripts/main3908-dptr-inline/native-source.sh",job:"native",name:"Admit all3908 inline bodies, complete new actual source reports,64 units and unchanged21-import Owner",id:"source",characters:82306,bytes:82306},
  {key:"dptr",path:".github/scripts/main3908-dptr-inline/historical-source.sh",job:"native",name:"Verify all135 complete historical source and encoded reference inputs",id:"historical",characters:30689,bytes:30689}
 ];
 const wrapper=(path,digest)=>"printf '%s\\n' '"+digest+"  ./"+path+"' | sha256sum --check --strict\n. \"./"+path+"\"\n";
 const pythonEnvelope="export CURRENT_OUTPUT=\"${CURRENT_OUTPUT:-$RUNNER_TEMP/heptatorch-current}\"\npython3 -I -S -B - <<'SUMMARY'\n";
 function shellContext(raw) {
  let tag=null;const shell=[];
  for(const line of raw.split("\n")){
   if(tag!==null){if(line===tag)tag=null;continue;}
   shell.push(line);
   const m=line.match(/<<'([A-Z][A-Z0-9_]*)'/g)||[];
   need(m.length<=1,"one explicit heredoc per original shell line");
   if(m.length){tag=m[0].slice(3,-1);}
  }
  need(tag===null,"all exact original heredocs close");
  const text=shell.join("\n");
  need(!/\$0|\$\{0\}|BASH_SOURCE|BASH_LINENO|BASH_ARGC|BASH_ARGV|FUNCNAME|\btrap\b|^\s*return(?:\s|$)/m.test(text),"no original same-shell context-sensitive statement");
  return {complete_shell_lines:shell,heredocs_closed:true,source_context_dependency:false};
 }
 function oneEdit(raw,before,after,kind){
  need(raw.split(before).length===2,"one complete edit anchor "+kind);
  return {kind,before_offset:raw.indexOf(before),before,after};
 }
 async function generate(input,readRaw) {
  need(input.schema==="heptatorch.current-runtime-dptr.workflow-run-scripts.fixed-input.v1","fixed input schema");
  need(input.limit_characters===21000,"unchanged Actions run scalar limit");
  const checks=[];const check=(ok,reason)=>{need(ok,reason);checks.push(reason);};
  const originals={},parsed={},edits={current_runtime:[],dptr:[]},scripts=[],production=[],derivations=[];
  for(const role of ["current_runtime","dptr","checker","controls"]){
   const raw=await readRaw(input.before[role]);verify(raw,input.before[role]);originals[role]=raw;
   check(raw.endsWith("\n")&&!raw.includes("\r"),"whole LF original "+role);
  }
  for(const key of ["current_runtime","dptr"])parsed[key]=X.scan(originals[key]);
  for(const spec of specifications){
   const rows=parsed[spec.key].runs.filter(x=>x.job===spec.job&&x.name===spec.name&&x.id===spec.id);
   check(rows.length===1,"one exact original run "+spec.path);const row=rows[0];
   check(row.kind==="literal"&&row.header==="|"&&row.indent===10&&row.working_directory===null,"exact literal header and cwd "+spec.path);
   check(row.characters===spec.characters&&row.bytes===spec.bytes,"whole original script character/byte count "+spec.path);
   check(row.characters>21000&&!row.value.includes("$"+"{{"),"oversized original has no GitHub-expression expansion "+spec.path);
   const context=shellContext(row.value),pin=identity(row.value),call=wrapper(spec.path,pin.sha256);
   check(!call.includes("bash ")&&!call.includes("set -")&&call.includes("\n. \"./"),"same inherited shell/options source "+spec.path);
   const after=call.split("\n").filter((_,i,a)=>i<a.length-1).map(x=>" ".repeat(row.indent)+x+"\n").join("");
   edits[spec.key].push({kind:"exact_literal_script_to_same_shell_file:"+spec.path,before_offset:row.body_start,before:originals[spec.key].slice(row.body_start,row.body_end),after});
   scripts.push({path:spec.path,source_workflow:input.before[spec.key],job:spec.job,name:spec.name,id:spec.id,original_run:{header_offset:row.header_offset,body_start:row.body_start,body_end:row.body_end,characters:row.characters,bytes:row.bytes,identity:row.identity},pin,complete_shell_context:context});
   production.push({path:spec.path,kind:"new_exact_decoded_original_script",before:null,after:pin,complete_after:row.value});
  }
  const filter='      - ".github/workflows/hia-main3908-dptr-inline-native.yml"\n';
  const filters=filter+'      - ".github/scripts/main3908-dptr-inline/native-source.sh"\n      - ".github/scripts/main3908-dptr-inline/historical-source.sh"\n';
  edits.dptr.push(oneEdit(originals.dptr,filter,filters,"explicit_two_new_script_push_filters"));
  const checkout='          ref: "${{ github.sha }}"\n          persist-credentials: false\n          fetch-depth: 1\n          filter: "blob:none"\n          sparse-checkout: |\n            .github/workflows\n';
  edits.dptr.push(oneEdit(originals.dptr,checkout,checkout+'            .github/scripts/main3908-dptr-inline\n',"current_checkout_contains_exact_script_directory"));
  const workflowAfter={};
  for(const key of ["current_runtime","dptr"]){
   const value=X.apply(originals[key],edits[key]);workflowAfter[key]=value.after;
   const after=X.scan(value.after),before=parsed[key];
   check(eq(after.jobs.map(j=>j.name),before.jobs.map(j=>j.name)),"unchanged job order "+key);
   check(after.steps.length===before.steps.length&&after.runs.length===before.runs.length,"unchanged step/run population "+key);
   check(eq(after.steps.map(s=>[s.job,s.name,s.id??null]),before.steps.map(s=>[s.job,s.name,s.id??null])),"unchanged ordered step identity "+key);
   for(let i=0;i<before.runs.length;i++){
    const a=after.runs[i],b=before.runs[i],spec=specifications.find(s=>s.key===key&&s.job===b.job&&s.name===b.name&&s.id===b.id);
    check(a.job===b.job&&a.name===b.name&&a.id===b.id&&a.kind===b.kind&&a.header===b.header&&a.working_directory===b.working_directory,"complete run metadata preserved "+key+":"+i);
    if(spec){
     const script=production.find(p=>p.path===spec.path);
     check(a.value===wrapper(spec.path,script.after.sha256),"exact complete SHA-bound source wrapper "+spec.path);
    }else check(a.value===b.value,"whole unaffected run scalar "+key+":"+i);
   }
   check(after.runs.every(r=>r.kind!=="literal"||r.characters<=21000),"all literal run scalars within original Actions bound "+key);
   check(eq(value.after.match(/\$\{\{[\s\S]*?\}\}/g)||[],originals[key].match(/\$\{\{[\s\S]*?\}\}/g)||[]),"all GitHub expressions unchanged and same order "+key);
   production.push({path:input.before[key].path,kind:"modified_workflow",before:input.before[key],after:identity(value.after),complete_after:value.after});
   derivations.push({path:input.before[key].path,complete_before:originals[key],before:input.before[key],after:identity(value.after),edits:value.edits,whole_inverse_exact:true});
  }
  const oldChecker=String.raw`    workflow = inputs.bind(repository / '.github/workflows/current-runtime.yml').decode()
    match = re.search(r"^ +python3 -I -S -B - <<'SUMMARY'\n(.*?)^ +SUMMARY$", workflow, re.M | re.S)
    require(match is not None, 'complete current workflow summary Python is required')
    summary = ast.parse(textwrap.dedent(match[1]))
`;
  const newChecker=String.raw`    workflow = inputs.bind(repository / '.github/workflows/current-runtime.yml').decode()
    script_path = '.github/scripts/current-runtime/publish-qualification.sh'
    script_raw = inputs.bind(repository / script_path)
    script = script_raw.decode('utf-8')
    marker = '      - name: Publish the actual current-runtime qualification result\n'
    require(workflow.count(marker) == 1, 'one complete current summary step is required')
    step = workflow.split(marker, 1)[1].split('\n      - ', 1)[0]
    header = '        run: |\n'
    require(step.count(header) == 1, 'one exact summary run scalar is required')
    shell_lines = step.split(header, 1)[1].splitlines()
    require(shell_lines and all(not line or line.startswith('          ') for line in shell_lines),
            'complete summary scalar indentation is required')
    shell = '\n'.join(line[10:] if line else '' for line in shell_lines).rstrip('\n') + '\n'
    expected_shell = ("printf '%s\\n' '" + sha(script_raw) + '  ./' + script_path +
                      "' | sha256sum --check --strict\n. \"./" + script_path + "\"\n")
    require(shell == expected_shell, 'summary must hash and source exactly its bound complete script')
    prefix = ('export CURRENT_OUTPUT="@DOLLAR_OPEN@CURRENT_OUTPUT:-$RUNNER_TEMP/heptatorch-current}"\n'
              "python3 -I -S -B - <<'SUMMARY'\n")
    require(script.startswith(prefix) and script.endswith('\nSUMMARY\n'),
            'complete original summary shell envelope and Python heredoc are required')
    summary = ast.parse(textwrap.dedent(script[len(prefix):-len('SUMMARY\n')]))
`.replaceAll("@DOLLAR_OPEN@","${");
  const checkerEdit=oneEdit(originals.checker,oldChecker,newChecker,"bind_complete_external_summary_and_exact_same_shell_call");
  const checker=X.apply(originals.checker,[checkerEdit]);
  check(checker.after.includes("summary = ast.parse(textwrap.dedent(script[len(prefix):-len('SUMMARY\\n')]))"),"reader parses complete bound original Python");
  const oldControls=String.raw`        workflow_path.write_text("          python3 -I -S -B - <<'SUMMARY'\n" +
            ''.join('          ' + line + '\n' for line in body.splitlines()) + '          SUMMARY\n')
`;
  const newControls=String.raw`        script_path = '.github/scripts/current-runtime/publish-qualification.sh'
        script_file = inventory / script_path
        script_file.parent.mkdir(parents=True, exist_ok=True)
        script_raw = ('export CURRENT_OUTPUT="@DOLLAR_OPEN@CURRENT_OUTPUT:-$RUNNER_TEMP/heptatorch-current}"\n'
                      "python3 -I -S -B - <<'SUMMARY'\n" + body + 'SUMMARY\n').encode()
        script_file.write_bytes(script_raw)
        shell = ("printf '%s\\n' '" + sha(script_raw) + '  ./' + script_path +
                 "' | sha256sum --check --strict\n. \"./" + script_path + "\"\n")
        workflow_path.write_text('      - name: Publish the actual current-runtime qualification result\n'
            '        run: |\n' + ''.join('          ' + line + '\n' for line in shell.splitlines()))
`.replaceAll("@DOLLAR_OPEN@","${");
  const controlsEdit=oneEdit(originals.controls,oldControls,newControls,"actual_fourteen_controls_use_hash_matched_complete_external_fixture");
  const controls=X.apply(originals.controls,[controlsEdit]);
  for(const [role,value] of [["checker",checker],["controls",controls]]){
   production.push({path:input.before[role].path,kind:"explicit_current_consumer_adapter",before:input.before[role],after:identity(value.after),complete_after:value.after});
   derivations.push({path:input.before[role].path,complete_before:originals[role],before:input.before[role],after:identity(value.after),edits:value.edits,whole_inverse_exact:true});
   check(value.edits.length===1,"one narrow complete consumer edit "+role);
  }
  const guardStart="    expected = {'required_cases_total': total";
  check(checker.after.slice(checker.after.indexOf(guardStart))===originals.checker.slice(originals.checker.indexOf(guardStart)),"all original AST exact-identity/count/failure guards and remaining main remain byte-for-byte");
  check(controls.after.slice(controls.after.indexOf("        coordinator = checker['load']"))===originals.controls.slice(originals.controls.indexOf("        coordinator = checker['load']")),"all original fourteen control bodies, names, required counts and physical two-source reporting remain byte-for-byte");
  const script=production.find(p=>p.path===specifications[0].path).complete_after;
  check(script.startsWith(pythonEnvelope)&&script.endsWith("\nSUMMARY\n"),"whole current summary envelope exactly connected to new reader");
  const inline=originals.current_runtime.match(/^ +python3 -I -S -B - <<'SUMMARY'\n([\s\S]*?)^ +SUMMARY$/m);
  need(inline,"one original Python heredoc");const lines=inline[1].split("\n");
  const dedented=lines.map(x=>x.startsWith("          ")?x.slice(10):x).join("\n");
  check(dedented===script.slice(pythonEnvelope.length,-"SUMMARY\n".length),"complete parsed summary Python is byte-for-byte original");
  check(production.length===7&&new Set(production.map(p=>p.path)).size===7,"exact seven production paths");
  check(derivations.reduce((n,d)=>n+d.edits.length,0)===7,"one plus four workflow and two consumer edits");
  return {
   schema:"heptatorch.current-runtime-dptr.workflow-run-scripts.generation.v1",
   status:"PASS_COMPLETE_SOURCE_TRANSFORMATION_ONLY",checks,check_count:checks.length,
   production,derivations,scripts,
   script_bytes_unchanged:true,original_fourteen_CPython_control_cases_retained:true,
   all_original_numeric_resource_Owner_qualification_predicates_unchanged:true,
   expected_future_validation:{current_runtime:"original fourteen real CPython source-admission controls, original full numerical/F64/Owner gate",dptr:"original397-input SOURCE, original135 historical inputs, original32 archive controls and all native/application/custody steps"},
   Python_executed:false,shell_executed:false,native_executed:false,Torch_executed:false,
   Actions_validation_executed:false,qualification_transferred:false,
   workflows:Object.fromEntries(["current_runtime","dptr"].map(k=>{const a=X.scan(workflowAfter[k]);return[k,{before:input.before[k],after:identity(workflowAfter[k]),jobs:a.jobs,steps:a.steps.length,runs:a.runs.length,max_literal_characters:Math.max(...a.runs.filter(r=>r.kind==="literal").map(r=>r.characters)),all_literal_run_scalars_within_21000:true}];}))
  };
 }
 return Object.freeze({generate,wrapper,identity,verify});
}
