async function replayUnified3960ELFCommonPinFix(fixed,readRaw,capture) {
 if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("whole SOURCE read and pre-comparison capture required");
 const reads=[];
 const uraw=await readRaw(fixed.identity_factory),U=new Function(uraw)();
 const graw=await readRaw(fixed.Git_factory),G=new Function(graw+";return gitBlobSha;")();
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function check(raw,pin,label){const got=identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(got[k]!==pin[k])throw Error("complete identity "+label+"/"+k);reads.push({role:label,pin,complete:got});return raw;}
 check(uraw,fixed.identity_factory,"identity-factory");check(graw,fixed.Git_factory,"Git-factory");
 async function whole(pin,label){return check(await readRaw(pin),pin,label);}
 const program=await whole(fixed.program,"repair-program"),source={};
 for(const [name,pin] of Object.entries(fixed.sources))source[name]=await whole(pin,"before/"+name);
 const result=new Function(program+";return repairUnified3960ELFCommonPin;")()(source,U,G);
 const raw=JSON.stringify(result,null,2)+"\n";
 capture("complete-generation-before-comparison",raw);
 const expected=await whole(fixed.expected,"expected-complete-generation");
 if(raw!==expected)throw Error("entire generated result mismatch");
 for(const row of result.rows){const pin=fixed.production.find(p=>p.path===row.path);if(!pin)throw Error("missing exact production role");const remote=await whole(pin,"after/"+row.role);if(remote!==row.complete_after)throw Error("entire production mismatch");}
 return {schema:"heptatorch.unified3960.ELF-common-fix-fresh-source.v1",status:"PASS_EXACT_SOURCE_REPLAY_ONLY",generation:identity(raw),checks:result.check_count,complete_source_reads:reads,all_three_afterimages_exact:true,all_four_inverse_edits_exact:true,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
}