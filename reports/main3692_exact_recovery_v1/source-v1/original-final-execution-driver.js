async function runMain3692FinalFrozen(load,store,text,tools) {
 const p="main3692Compose:",repository_full_name="TrillionniumFoundation/HeptaTorch";
 const I=new Function(load("identityCode"))(),P=new Function(load(p+"files")["ours/original-source-parser.js"].content+"\nreturn makeRetainProductionReviewPrimitives;")()(I.identity);
 const makeUtility=new Function(load(p+"layerRecoveryUtilities")+"\nreturn makeMainExactLayerRecovery;")();
 const recover=new Function(load(p+"mainFinalRecoveryCode")+"\nreturn recoverMain3692Final;")();
 async function freeze(raw){const id=I.identity(raw),c=await tools.mcp__codex_apps__github_create_blob({repository_full_name,content:raw,encoding:"utf-8"});if(c.isError||!c.structuredContent?.sha)throw Error("blob write rejected");const blob=c.structuredContent.sha,r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name,blob_sha:blob});if(r.isError||r.structuredContent?.content!==raw)throw Error("whole remote blob readback differs: "+blob);return {blob,...id};}
 const old=load(p+"mainFinalActualAttempt");if(old)throw Error("actual final constructor already has an attempt: "+old.status);
 store(p+"mainFinalActualAttempt",{status:"RUNNING",fixed_commit:"34da88afacfc5680dc3274f8082edca87be4206a",preparation:load(p+"mainFinalPreparationCustody")});
 store(p+"mainFinalStageCustody",[]);
 let constructed=false;
 try{
  const result=await recover(load(p+"savedCurrentSource"),load(p+"core3675CurrentSource"),load(p+"core3675Models"),load(p+"mseCurrentSource"),load(p+"mseModels"),load(p+"mainFinalRecoveryInputs"),load(p+"files")["main/actual-source-admission.json"].content,I.identity,P,makeUtility,async x=>{
   store(p+"mainFinalLastCompletedStage",{phase:x.phase,source:x.source,functions:x.functions,report:x.report});
   const row={phase:x.phase,source:x.source,functions:x.functions,report:await freeze(JSON.stringify(x.report,null,2)+"\n")};
   const rows=load(p+"mainFinalStageCustody");rows.push(row);store(p+"mainFinalStageCustody",rows);store(p+"mainFinalLastCompletedStage",null);
   text({completed_stage:row});
  });
  constructed=true;
  store(p+"main3692Source",result.source);store(p+"main3692Models",result.models);store(p+"main3692Report",result.report);
  store(p+"mainFinalActualAttempt",{status:"PASS_SOURCE_AWAITING_REMOTE_CUSTODY",source:I.identity(result.source),functions:3692});
  const parts=[];for(let offset=0;offset<result.source.length;offset+=3000000){const row={ordinal:parts.length,offset,...await freeze(result.source.slice(offset,offset+3000000))};parts.push(row);store(p+"main3692SourceParts",parts);}
  const reportRaw=JSON.stringify(result.report,null,2)+"\n",reportParts=[];
  store(p+"main3692ReportIdentity",I.identity(reportRaw));
  for(let offset=0;offset<reportRaw.length;offset+=2500000){const row={ordinal:reportParts.length,offset,...await freeze(reportRaw.slice(offset,offset+2500000))};reportParts.push(row);store(p+"main3692ReportParts",reportParts);}
  const reportIndex={schema:"heptatorch.main3692.complete-reconstruction-report-parts.v1",identity:I.identity(reportRaw),encoding:"utf-8",join:"concatenate complete parts in ordinal order without separator",parts:reportParts};
  const reportCustody=await freeze(JSON.stringify(reportIndex,null,2)+"\n");store(p+"main3692ReportCustody",{...reportCustody,data:reportIndex});
  const index={schema:"heptatorch.main3692.exact-source-index.v1",status:"PASS_HOSTED_EXACT_SOURCE_RECONSTRUCTION",fixed_commit:"34da88afacfc5680dc3274f8082edca87be4206a",source:I.identity(result.source),functions:3692,encoding:"utf-8",join:"concatenate complete parts in ordinal order without separator",parts,preparation:load(p+"mainFinalPreparationCustody"),complete_report:{...reportCustody,report_identity:I.identity(reportRaw)},stage_reports:load(p+"mainFinalStageCustody"),common_parent_index:load(p+"core3675FinalCustody").blob,MSE_parent_index:load(p+"mseFinalCustody").blob,execution:result.report.execution,qualification:result.report.qualification};
  const custody=await freeze(JSON.stringify(index,null,2)+"\n");store(p+"main3692FinalCustody",{...custody,data:index});
  store(p+"mainFinalActualAttempt",{status:"PASS",source:index.source,functions:3692,index:custody,report:{...reportCustody,report_identity:reportIndex.identity}});
  text(load(p+"mainFinalActualAttempt"));
 }catch(e){
  const failure={schema:"heptatorch.main3692.final-construction-or-custody-failure.v1",source_constructor_completed:constructed,status:constructed?"SOURCE_COMPLETE_CUSTODY_FAILURE":"CONSTRUCTION_OR_STAGE_CUSTODY_FAILURE",error:{name:e.name,message:e.message,stack:e.stack},completed_stage_custody:load(p+"mainFinalStageCustody"),last_completed_stage:load(p+"mainFinalLastCompletedStage")?.phase||null,source_identity:load(p+"main3692Source")?I.identity(load(p+"main3692Source")):null};
  store(p+"mainFinalActualFailure",failure);try{store(p+"mainFinalActualFailureCustody",await freeze(JSON.stringify(failure,null,2)+"\n"));}catch(c){store(p+"mainFinalFailureFreezeError",{name:c.name,message:c.message});}
  text(failure);throw e;
 }
}