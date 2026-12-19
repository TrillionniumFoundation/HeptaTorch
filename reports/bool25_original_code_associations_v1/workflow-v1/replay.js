async function replayBool25CompileWorkflow(io,input){
 const uRaw=await io.read_text(input.identity);const U=new Function(uRaw)();const audit=[];
 async function read(loc,label){const raw=await io.read_text(loc);const got=U.identity(raw);if(got.bytes!==loc.bytes||got.sha256!==loc.sha256)throw Error("complete workflow input "+label);audit.push({label,blob_sha:loc.blob_sha,identity:got});return raw;}
 const source=await read(input.program,"whole generator"),subject=JSON.parse(await read(input.subject,"whole source input"));
 const expected=await read(input.expected,"whole derivation output");
 const result=new Function("return ("+source+");")()(subject,U);
 if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete derivation result not equal");
 const workflow=await read(input.workflow,"complete production workflow");if(workflow!==result.complete_workflow)throw Error("complete workflow differs");
 const rows=result.complete_original_production_roster;
 for(const row of rows){await read({blob_sha:row.sha,bytes:row.bytes,sha256:row.sha256},row.path);}
 const wf=JSON.parse(workflow),steps=wf.jobs.compile.steps;const checks=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true});}
 need(wf.permissions.contents==="read"&&Object.keys(wf.permissions).length===1,"only read repository permission");
 need(Object.keys(wf.jobs).length===1&&steps.length===5,"one job and five complete steps");
 need(wf.jobs.compile["timeout-minutes"]===10&&wf.jobs.compile["runs-on"]==="ubuntu-24.04","fixed platform and bounded ten minutes");
 need(wf.on.push.paths.length===2&&wf.on.push.branches.join(",")==="main,hia/continuation-20261215","exact push roots");
 need(!("env" in wf.jobs.compile)&&steps[0].with.ref==="$"+"{{ github.sha }}","valid step-only runner context and exact source commit");
 need(steps[1].run.includes("PINS=")&&steps[1].run.includes('tuple(sys.version_info[:3])==(3,12,3)'),"full byte bindings and exact compiler before execution");
 need(steps[2].run===('set -euo pipefail\npython3.12 -I -S -B tools/host_receivers/bool25_original_code_associations_v1/compile_associations.py --inputs tools/host_receivers/bool25_original_code_associations_v1 --output "$RUNNER_TEMP/bool25-original-code-associations/associations"\n'),"unchanged program CLI with default three stored maps");
 need(steps[3].if==="always()"&&steps[4].if==="always()","complete reports exported on actual failure too");
 need(steps[3].run.includes('"part_index":index,"part_count":count,"text_offset":offset,"text":text[offset:offset+8192]'),"full contiguous seven-field text chunks");
 need(steps[3].run.includes('assert path.read_bytes()==raw')&&steps[3].run.includes("assert total<=9437184"),"entire report reread and full output cap");
 need(steps[4].with["if-no-files-found"]==="error"&&steps[4].with["retention-days"]===30,"no missing artifact silently accepted");
 return {schema:"heptatorch.bool25.compile-workflow.complete-source-replay.v1",status:"PASS_COMPLETE_WORKFLOW_AND_TWELVE_ORIGINAL_FILES_SOURCE_ONLY",complete_reads:audit,checks:checks.length+result.checks,complete_interface_checks:checks,complete_generation:result,actual_CPython_executed:false,original_native_or_Torch_executed:false,original116_replayed:false,archive_decoded:false,fourth_original_association_pending:true,full_original_qualification:false};
}