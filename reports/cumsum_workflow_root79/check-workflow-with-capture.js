async function reviewWorkflowRunScriptSuccessorRoot79(input,readRaw,U,G,captureOriginal){
 const checks=[],reads=[],cache=new Map(),id=s=>({blob_sha:G(s,U),...U.identity(s)});
 const need=(v,label)=>{if(!v)throw Error(label);checks.push({label,status:"PASS"});};
 const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 async function read(p){if(cache.has(p.blob_sha)){const s=cache.get(p.blob_sha);need(same(id(s),p),"cached whole "+p.blob_sha);return s;}
  const s=await readRaw(p);need(typeof s==="string"&&same(id(s),p),"whole SOURCE "+p.blob_sha);cache.set(p.blob_sha,s);reads.push({pin:p,whole_identity:id(s)});return s;}
 need(input.schema==="heptatorch.workflow-run-script-extraction.replay-input.v1","fixed replay schema");
 const source=await read(input.generator),fixed=JSON.parse(await read(input.generator_input));
 const A=new Function(source+";return createWorkflowRunScriptExtraction;")()(U,G);
 const storage=JSON.parse(await read(input.complete_expected_generation));
 need(storage.whole_blob_created===false&&storage.ascii===true,"logical output not requested as aggregate");
 let expected="",at=0;for(let i=0;i<storage.parts.length;i++){const p=storage.parts[i],s=await read(p);
  need(p.index===i&&p.byte_offset===at&&p.character_offset===at&&s.length===U.utf8(s).length&&s.length<=675000,"complete contiguous result part "+i);expected+=s;at+=s.length;}
 need(same(id(expected),storage.whole_logical_identity),"whole original result EOF/identities");
 const generated=await A.build(fixed,read),actual=JSON.stringify(generated,null,2)+"\n";
 await captureOriginal("complete-original-generation",actual);
 need(actual===expected,"complete generated result byte-exact");
 need(generated.status==="PASS_SOURCE_ONLY"&&generated.checks===183,"author183 SOURCE checks");
 need(input.production.length===5&&generated.production.length===5,"exact five production paths");
 for(const p of input.production){const f=generated.production.find(x=>x.pin.path===p.path);need(!!f&&same(f.pin,p),"one output "+p.path);need(await read(p)===f.complete_raw,"complete frozen after "+p.path);}
 for(let i=0;i<2;i++){const d=generated.complete_derivations[i];need(await read(input.whole_inverses[i])===JSON.stringify(d,null,2)+"\n","full inverse document "+i);
  const before=await read(d.complete_before),after=await read(d.complete_after);let f=before,b=after;
  for(const e of d.edits.slice().sort((a,b)=>b.before_offset-a.before_offset)){need(f.slice(e.before_offset,e.before_offset+e.before.length)===e.before,"forward segment "+i+" "+e.before_offset);f=f.slice(0,e.before_offset)+e.after+f.slice(e.before_offset+e.before.length);}
  for(const e of d.edits.slice().sort((a,b)=>b.after_offset-a.after_offset)){need(b.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"inverse segment "+i+" "+e.after_offset);b=b.slice(0,e.after_offset)+e.before+b.slice(e.after_offset+e.after.length);}
  need(f===after&&b===before,"whole forward and reverse "+i);}
 need(generated.complete_derivations[0].edits.length===6&&generated.complete_derivations[1].edits.length===4,"exact6+4 edits");
 const exp=A.scan(generated.production[0].complete_raw),own=A.scan(generated.production[1].complete_raw);
 need(exp.steps.length===36&&exp.runs.length===24&&exp.steps.filter(s=>s.job==="source_controls").length===9,"unchanged Exp9+27 steps/24 runs");
 need(own.steps.length===57&&own.runs.length===44&&own.steps.filter(s=>s.job==="source_controls").length===4,"unchanged Cumsum4+53 steps/44 runs");
 need(Math.max(...exp.runs.map(x=>x.characters))===768&&Math.max(...own.runs.map(x=>x.characters))===20886,"complete workflow maxima768/20886");
 for(const [tag,parsed] of [["Exp",exp],["Cumsum",own]])for(let n=0;n<parsed.runs.length;n++)need(parsed.runs[n].characters<=21000,tag+" unchanged21000 cap run "+n);
 const dtype=A.scan(await read(input.original_dtype_workflow)).steps.filter(s=>s.job==="native"),current=own.steps.filter(s=>s.job==="native");
 need(dtype.length===42,"original3924 native42");const inherited=dtype.slice(0,28).concat(dtype.slice(36,40));need(inherited.length===32,"complete32 dtype population");
 for(let n=0;n<32;n++)need(current.filter(s=>s.raw===inherited[n].raw).length===1,"original dtype step raw equal "+n+" "+inherited[n].name);
 const old=JSON.parse(await read(input.original_cumsum_production)),combined=JSON.parse(await read(input.combined_production)),map=new Map(combined.complete_production.map(p=>[p.path,p]));
 need(old.rows.length===79&&map.size===83&&combined.complete_production.length===83,"prior79 plus exact new83 production union");
 for(const p of old.rows)if(p.path!==fixed.workflows.cumsum.path)need(map.has(p.path)&&same(map.get(p.path),p),"unchanged original body "+p.path);
 for(const p of input.production)need(map.has(p.path)&&same(map.get(p.path),p),"new union body "+p.path);
 const directory=JSON.parse(await read(input.directory)),oldExp=directory.filter(p=>p.path===fixed.workflows.exp.path);
 need(oldExp.length===1&&oldExp[0].sha===fixed.workflows.exp.blob_sha&&oldExp[0].size===fixed.workflows.exp.bytes,"complete published Exp beforeimage");
 need(!directory.some(p=>p.path===fixed.workflows.cumsum.path),"Cumsum path absent at fixed baseline");
 const absence=JSON.parse(await read(input.new_path_beforecheck)),error=absence.complete_readonly_response;
 need(error.isError===true&&error.structuredContent.error_code==="NOT_FOUND"&&error.structuredContent.error_data.status==="404","exact original readonly new-directory404");
 const assessment=JSON.parse(await read(input.directory_assessment));
 need(assessment.workflow_files===460&&assessment.whole_SOURCE_files===212&&assessment.files_bounded_by_complete_file_byte_size.length===248,"complete460 workflow SOURCE assessment");
 need(assessment.oversized_workflows===98&&assessment.oversized_run_scalars===152,"actual98/152 findings retained");
 need(assessment.scope.workflow_or_native_executed===false&&assessment.scope.other_workflows_modified===false&&assessment.scope.full_YAML_or_Actions_validation_claimed===false,"no actual or global validation claim");
 return{schema:"heptatorch.workflow-run-script-extraction.fresh-replay.v1",status:"PASS_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_source_reads:reads,whole_source_reads:reads.length,whole_source_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),complete_generation_identity:id(actual),production:input.production,combined_production:input.combined_production,whole_inverse_edits:10,inherited_dtype_steps_whole_equal:32,unchanged_original_cumsum_bodies:78,Exp:{steps:36,runs:24,max_run_characters:768},Cumsum:{steps:57,runs:44,max_run_characters:20886},original_frozen_cumsum_ready:fixed.historical_cumsum_ready,source_only:true,CPython_executed:false,native_executed:false,workflow_dispatched:false,refs_written:false};
}
