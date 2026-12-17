function auditGroupedPackage(data,H,whole,definitions) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const canonical=v=>JSON.stringify(v,(_,x)=>x&&typeof x==="object"&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x);
  const same=(a,b,m)=>need(canonical(a)===canonical(b),m);
  const body=path=>{need(typeof data.texts[path]==="string","whole missing "+path);return data.texts[path];};
  const led=JSON.parse(body(data.ns+"/source-edits.json")),wfl=JSON.parse(body(data.wflPath));
  const wf=JSON.parse(body(data.wfPath)),oldwf=JSON.parse(body(wfl.record.parent_path));
  const contract=JSON.parse(body(data.ns+"/source-contract.json"));
  const originalContract=JSON.parse(body(contract.parent_contract.path));
  const inverse=[];
  for(const record of [...led.records,wfl.record]) {
    need(record.original_source===body(record.parent_path),"exact physical parent before-image "+record.path);
    inverse.push({path:record.path,parent_path:record.parent_path,...whole(record,body(record.path),record.path)});
  }
  const completeDefinitions=[];
  for(const r of led.records.filter(x=>x.path.endsWith(".py"))) {
    const old=definitions(body(r.parent_path)),cur=definitions(body(r.path));
    need(!/^\s*@/m.test(body(r.parent_path))&&!/^\s*@/m.test(body(r.path)),"lexical caller has no decorators; Python guard includes decorators");
    const identityMap=defs=>Object.fromEntries(Object.entries(defs).map(([k,v])=>[k,H(v.body)]));
    same(identityMap(old),r.complete_original_definitions,"all complete original lexical definitions");
    same(identityMap(cur),r.complete_current_definitions,"all complete current lexical definitions");
    for(const [name,fact]of Object.entries(r.preserved_complete_definitions)){
      need(old[name].body===cur[name].body,"unchanged complete qualified body "+name);
      same(H(old[name].body),fact,"preserved body fact "+name);
    }
    completeDefinitions.push({path:r.path,original:identityMap(old),current:identityMap(cur),
       unchanged:r.preserved_complete_definitions,
       original_count:Object.keys(old).length,current_count:Object.keys(cur).length,
       unchanged_count:Object.keys(r.preserved_complete_definitions).length});
  }
  for(const r of led.new_python_sources) {
    same(H(body(r.path)),r.identity,"new source identity");
    need(!/^\s*@/m.test(body(r.path)),"no new-source decorators");
    const defs=Object.fromEntries(Object.entries(definitions(body(r.path))).map(([k,v])=>[k,H(v.body)]));
    same(defs,r.complete_definitions,"all new source definitions");
    completeDefinitions.push({path:r.path,current:defs,current_count:Object.keys(defs).length});
  }
  const literalMaps=[],allPins={};
  function parsePins(run,job,step) {
    const reg=/\bpins\s*=\s*\{/g;let match;
    while((match=reg.exec(run))){
      const start=run.indexOf("{",match.index),stack=[];let q="",escape=false,end=-1;
      for(let i=start;i<run.length;i++){
        const c=run[i];
        if(q){if(escape)escape=false;else if(c==="\\")escape=true;else if(c===q)q="";continue;}
        if(c==='"'||c==="'"){q=c;continue;}
        if("{[".includes(c))stack.push(c);
        if("}]".includes(c)){const prev=stack.pop();need(prev===(c==="}"?"{":"["),"pin literal balanced delimiters");if(!stack.length){end=i+1;break;}}
      }
      need(end>start&&!q,"complete pin map literal");
      const raw=run.slice(start,end),pins=JSON.parse(raw);
      need(Object.keys(pins).length>0,"nonempty whole pin literal");
      const keyOccurrences=[...raw.matchAll(/"([^"\n]+)"\s*:\s*\{/g)].map(x=>x[1]);
      same(keyOccurrences,Object.keys(pins),"literal pin duplicate keys");
      for(const [path,fact]of Object.entries(pins)){
        same(Object.keys(fact).sort(),["bytes","sha256"],"whole literal byte identity keys");
        same(H(body(path)),fact,"entire source literal pin "+path);
        if(allPins[path])same(allPins[path],fact,"all repeated map occurrences agree");
        allPins[path]=fact;
      }
      literalMaps.push({job,step,offset:start,identity:H(raw),count:Object.keys(pins).length,pins});
      reg.lastIndex=end;
    }
  }
  const includes=wf.jobs.prepare.steps[0].with["sparse-checkout"].trimEnd().split("\n");
  need(includes.length===new Set(includes).size,"unique checkout selections");
  for(const a of includes)for(const b of includes)if(a!==b)
    need(!(a.endsWith("/")&&b.startsWith(a)),"no overlapping checkout roots");
  const jobs=Object.entries(wf.jobs);
  same(jobs.map(([name])=>name),["prepare",...Array.from({length:6},(_,i)=>"group_"+i+"_parts")],"exact seven ordered jobs");
  let guards=0,finalizers=0,stepCount=0;const jobChecks=[];
  for(const [job,j]of jobs){
    need(j["runs-on"]===oldwf.jobs.prepare["runs-on"]&&j["timeout-minutes"]===30,"original runner and timeout");
    same(j.steps[0].with["sparse-checkout"],wf.jobs.prepare.steps[0].with["sparse-checkout"],"whole checkout selections in every job");
    same(j.steps[1],oldwf.jobs.prepare.steps[1],"whole original source guard step");
    same(j.steps[2].run,wf.jobs.prepare.steps[2].run,"complete current source gate every job");
    guards++;
    for(let i=0;i<j.steps.length;i++){
      const s=j.steps[i];stepCount++;
      if(s.run)parsePins(s.run,job,i);
      if(s.run===wfl.complete_original_finalize_run){finalizers++;need(s.if==="always()","whole finalizer unconditional");}
      if(s.uses?.startsWith("actions/upload-artifact@")){
        need(s.uses===oldwf.jobs.prepare.steps[3].uses,"whole pinned uploader");
        need(s["continue-on-error"]===true&&s.with["include-hidden-files"]===true&&s.with["if-no-files-found"]==="error"
             &&s.with["compression-level"]===6&&s.with["retention-days"]===30,"unchanged full artifact upload settings");
        need(s.if==="always()"||/^always\(\) && steps\.\w+\.outcome == 'failure'$/.test(s.if),"full evidence uploaded even after failure");
      }
    }
    jobChecks.push({job,timeout_minutes:j["timeout-minutes"],step_count:j.steps.length,run_body_identities:j.steps.map((s,i)=>s.run?{step:i,identity:H(s.run)}:null).filter(Boolean)});
  }
  need(guards===7&&finalizers===13&&stepCount===67,"whole guards/finalizers/steps");
  need(wf.jobs.prepare.steps.length===25,"full preparation steps");
  same(wfl.complete_original_source_guard,oldwf.jobs.prepare.steps[1],"recorded whole original guard");
  need(wfl.complete_original_finalize_run===oldwf.jobs.prepare.steps[5].run,"whole finalizer before-image");
  need(wf.jobs.prepare.name===contract.prepared_job,"preparation API job name");
  const pathSet=new Set([...Object.keys(allPins),data.wfPath,data.wflPath]);
  const coverage=[];
  for(const path of [...pathSet].sort()){
    const matches=includes.filter(x=>x.endsWith("/")?path.startsWith(x):path===x);
    need(matches.length===1,"exact one checkout selection "+path);
    coverage.push({path,selection:matches[0],identity:H(body(path))});
  }
  for(const [key,f]of Object.entries(contract.fixed_inputs))same(H(body(f.path)),{bytes:f.bytes,sha256:f.sha256},"contract fixed complete source "+key);
  for(const row of data.production) same(H(body(row.path)),{bytes:row.bytes,sha256:row.sha256},"frozen production identity");
  need(Object.keys(allPins).length===23&&literalMaps.length===14&&literalMaps.reduce((n,r)=>n+r.count,0)===252,"all pin maps census");
  need(includes.length===15&&pathSet.size===25,"complete checked source and checkout closure");
  const cli=[];
  const prep=wf.jobs.prepare,prepBase='"$RUNNER_TEMP/typed2877-auxiliary-grouped-prepare';
  need(prep.steps[3].run.includes("--phase prepare")&&prep.steps[3].run.includes('--output '+prepBase+'/evidence"')
    &&prep.steps[3].run.includes('--group-root '+prepBase+'/groups"')&&prep.steps[3].run.includes('--zip '+prepBase+'/download.zip"'),"exact prepare CLI siblings");
  const checkArtifact=(steps,index,stem,idPrefix,path)=>{
    const first=steps[index],retry=steps[index+1],final=steps[index+2];
    need(first.id===idPrefix+"_evidence"&&retry.id===idPrefix+"_retry","exact artifact action IDs");
    need(first.with.path===path&&retry.with.path===path&&retry.with.name===first.with.name+"-retry","whole artifact paths/retry");
    need(first.with.name===stem,"fixed exact artifact name");
    need(final.env.FIRST_ID==="${{ steps."+first.id+".outputs.artifact-id }}"&&final.env.RETRY_ID==="${{ steps."+retry.id+".outputs.artifact-id }}","final artifact ID bindings");
    need(final.env.FIRST_DIGEST==="${{ steps."+first.id+".outputs.artifact-digest }}"&&final.env.RETRY_DIGEST==="${{ steps."+retry.id+".outputs.artifact-digest }}","final artifact SHA bindings");
    need(final.run===wfl.complete_original_finalize_run,"whole finalize body");
    return {first:first.id,retry:retry.id,final:final.id,path,name:stem};
  };
  cli.push(checkArtifact(prep.steps,4,contract.prepared_master_artifact_prefix+"-${{ github.run_id }}-${{ github.run_attempt }}",
     "master","${{ runner.temp }}/typed2877-auxiliary-grouped-prepare/evidence"));
  const outputs={manifest_sha256:"${{ steps.reader.outputs.manifest_sha256 }}",
     master_artifact_id:"${{ steps.finalize_master.outputs.artifact_id }}",
     master_artifact_sha256:"${{ steps.finalize_master.outputs.artifact_sha256 }}"};
  for(let i=0;i<6;i++){
    const j=wf.jobs["group_"+i+"_parts"],count=contract.group_partition[i].part_count;
    same(j.needs,["prepare"],"whole successful prepare dependency");
    same(j.strategy,{"fail-fast":false,"max-parallel":8,matrix:"${{ fromJSON(needs.prepare.outputs.group_"+i+"_matrix) }}"},"one independent bounded matrix");
    need(count<=64&&j.steps.length===7&&j.name==="complete-auxiliary-group-"+i+"-part-${{ matrix.part }}","exact part job name and complete population");
    need(j.steps[3].run.includes("--phase part --group "+i+" --index ${{ matrix.part }}")
      &&j.steps[3].run.includes("--prepared-artifact ${{ needs.prepare.outputs.group_"+i+"_artifact_id }}")
      &&j.steps[3].run.includes('--prepared-sha256 "${{ needs.prepare.outputs.group_'+i+'_artifact_sha256 }}"')
      &&j.steps[3].run.includes("--master-artifact ${{ needs.prepare.outputs.master_artifact_id }}")
      &&j.steps[3].run.includes('--master-sha256 "${{ needs.prepare.outputs.master_artifact_sha256 }}"')
      &&j.steps[3].run.includes('--manifest-sha256 "${{ needs.prepare.outputs.manifest_sha256 }}"'),"complete group/part/master manifest CLI");
    const root="typed2877-auxiliary-group-"+i+"-part-${{ matrix.part }}";
    need(j.steps[3].run.includes('--output "$RUNNER_TEMP/'+root+'/evidence"')
      &&j.steps[3].run.includes('--zip "$RUNNER_TEMP/'+root+'/download.zip"'),"part ZIP outside artifact evidence");
    cli.push(checkArtifact(prep.steps,7+3*i,contract.prepared_artifact_prefix+"-"+i+"-${{ github.run_id }}-${{ github.run_attempt }}",
      "group_"+i,"${{ runner.temp }}/typed2877-auxiliary-grouped-prepare/groups/group-"+String(i).padStart(3,"0")));
    cli.push(checkArtifact(j.steps,4,"typed-main2877-auxiliary-group-"+i+"-part-${{ matrix.part }}-${{ github.run_id }}-${{ github.run_attempt }}",
      "part","${{ runner.temp }}/"+root+"/evidence"));
    outputs["group_"+i+"_matrix"]="${{ steps.reader.outputs.group_"+i+"_matrix }}";
    outputs["group_"+i+"_artifact_id"]="${{ steps.finalize_group_"+i+".outputs.artifact_id }}";
    outputs["group_"+i+"_artifact_sha256"]="${{ steps.finalize_group_"+i+".outputs.artifact_sha256 }}";
  }
  same(outputs,prep.outputs,"all21 preparation output fields");
  const preservedContract=["repository","source_run","source_job","source_attempt","source_head","source_workflow",
    "artifact_id","artifact_name","zip","original_zip_members","source_roots","source_root_basenames",
    "requested_inputs","max_tar_bytes","part_bytes","max_report_bytes","max_member_bytes","max_total_uncompressed_bytes",
    "maximum_selected_files","prepared_max_members","helper","archived_source_pins","whole_source_paths","report_paths",
    "original_cold_report_paths","outer_process_directories","native_members","expected_source_steps","expected_source_job_name",
    "scope","candidate_source_member","candidate_source_identity"];
  for(const k of preservedContract)same(contract[k],originalContract[k],"entire original contract field "+k);
  need(Object.keys(contract.archived_source_pins).length===639&&contract.requested_inputs.length===657,"original all source pins/selections");
  need(contract.max_report_bytes===67108864&&contract.max_total_uncompressed_bytes===536870912&&contract.max_member_bytes===268435456
       &&contract.maximum_selected_files===2048&&contract.prepared_max_members===2304,"all unchanged bounds");
  const changedContract=Object.keys({...originalContract,...contract}).filter(k=>canonical(originalContract[k])!==canonical(contract[k]));
  return {schema:"heptatorch.typed-main2877.auxiliary-grouped-parts.author-complete-source-audit.v1",
    status:"PASS_SOURCE_ONLY_COMPLETE_INVERSES_SOURCE_IDENTITIES_AND_WORKFLOW_INTERFACE",
    production:data.production,fixed_physical_readbacks:data.fixedReadbacks,
    source_inverse_records:inverse.slice(0,3),workflow_inverse:inverse[3],
    complete_definitions:completeDefinitions,pin_maps:literalMaps,all_unique_literal_pins:allPins,
    literal_map_count:literalMaps.length,literal_occurrences:literalMaps.reduce((n,r)=>n+r.count,0),
    literal_unique_paths:Object.keys(allPins).length,complete_required_paths:coverage,checkout_selections:includes,
    complete_job_contracts:jobChecks,original_guard_instances:guards,original_finalizer_instances:finalizers,
    step_definitions:stepCount,artifact_and_part_cli_contracts:cli,prepare_output_fields:outputs,
    preserved_original_contract_fields:preservedContract,changed_contract_fields:changedContract,
    Python_AST_or_execution:false,local_native_or_Torch:false,full_original_ZIP_or_TAR_downloaded_by_author:false,
    original_native_failure_unchanged:true,expected_status:7};
}
