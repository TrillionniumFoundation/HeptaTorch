
function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
async function runMainF32Current86UnionReview(IO,H) {
 const INPUT={"path":"continuation/main_f32_current86_source_union_v1/input.json","blob_sha":"3570f6e4a4577d31395a2f18e6134b565acba7cf","bytes":68745,"sha256":"d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81"}, RECOVERY_ENTRY={"path":"continuation/main_f32_actual_source_recovery_v1/review_entry.js","blob_sha":"b7a73304bea049874b5bffb2c727b27170be136e","bytes":1244,"sha256":"c3c98044a98ab5246e4c5f620c4921b52ff3a0c377d95e62691e8ec1582bdc5b"};
 const checks=[],reads=new Map(),id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 const eq=(a,b)=>{if(a===b)return true;if(typeof a!==typeof b||a===null||b===null)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>eq(x,b[i]));if(typeof a==="object"){const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();return eq(ka,kb)&&ka.every(k=>eq(a[k],b[k]));}return false;};
 async function read(pin){const raw=await IO.read(pin);need(eq(H.identity(raw),id3(pin)),"whole3ID:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);return raw;}
 const I=JSON.parse(await read(INPUT)),recoveryEntry=await read(RECOVERY_ENTRY);
 const recoveryResult=await Function(recoveryEntry+";return runMainF32SourceRecoveryEntry")()(IO,H);
 need(recoveryResult.status==="PASS_COMPLETE_ROOT_REPLAY","complete independent main96 recovery replay");
 need(I.schema==="heptatorch.main-f32-current86-source-union.input.v1"&&I.profile==="main-f32-current86-source-union-v1","independent source profile");
 need(I.file_count===I.files.length&&new Set(I.files.map(x=>x.path)).size===I.files.length&&I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0),"whole dependency census");
 const raws=new Map();
 for(let i=0;i<I.files.length;i+=8){const ps=I.files.slice(i,i+8),rs=await Promise.allSettled(ps.map(p=>IO.read(p)));for(let j=0;j<ps.length;j++){if(rs[j].status!=="fulfilled")throw rs[j].reason;const p=ps[j],raw=rs[j].value;need(eq(H.identity(raw),id3(p)),"whole runtime input:"+p.path);reads.set(p.path+"\0"+p.blob_sha,p);raws.set(p.path,raw);}}
 const rawFor=p=>{const raw=raws.get(p.path);need(typeof raw==="string","runtime body available:"+p.path);need(eq(H.identity(raw),id3(p)),"full pinned runtime body:"+p.path);return raw;};
 const D=JSON.parse(rawFor(I.derivation)),RI=JSON.parse(rawFor(I.recovery_input)),M=JSON.parse(rawFor(RI.history.export_manifest));
 const main={parent82:{},client14:{}};
 for(const domain of ["parent82","client14"])for(const [name,row] of Object.entries(M.domains[domain])){let offset=0;const raw=row.parts.map(p=>{need(p.offset===offset,"main part interval");offset+=p.bytes;return rawFor(RI.parts[p.blob_sha]);}).join("");need(eq(H.identity(raw),RI.logical[domain][name]),"whole original recovered domain:"+domain+"/"+name);main[domain][name]=raw;}
 async function joined(pin,expected){let raw=raws.get(pin.path);if(raw===undefined)raw=await read(pin);const value=JSON.parse(raw),parts=[];let offset=0;
 for(let i=0;i<value.parts.length;i++){const row=value.parts[i];need(row.ordinal===i&&row.byte_offset===offset,"complete aggregate interval");let body=raws.get(row.pin.path);if(body===undefined)body=await read(row.pin);else need(eq(H.identity(body),id3(row.pin)),"complete aggregate part identity");parts.push(body);offset+=row.pin.bytes;}
 const body=parts.join("");need(offset===expected.bytes&&eq(H.identity(body),id3(expected)),"whole rejoined aggregate three identities");return body;}
 const aRaw=main.parent82["tools/current_runtime/source/runtime.hepta"],bRaw=await joined(I.current86_parts,D.current86_runtime),zRaw=await joined(D.baseline6fa_parts,D.baseline6fa_runtime),qRaw=await joined(I.after_parts,D.after_runtime);
 const A=parseCompleteHIA(aRaw),B=parseCompleteHIA(bRaw),Z=parseCompleteHIA(zRaw),Q=parseCompleteHIA(qRaw);
 need(A.order.length===4374&&B.order.length===4230&&Z.order.length===4211&&Q.order.length===4393,"all four complete function populations");
 const same=[],different=[],mainOnly=[],currentOnly=[];
 for(const n of A.order){if(!Object.hasOwn(B.definitions,n))mainOnly.push(n);else if(A.definitions[n]===B.definitions[n])same.push(n);else different.push(n);}
 for(const n of B.order)if(!Object.hasOwn(A.definitions,n))currentOnly.push(n);
 need(eq(same,D.complete_same_4101_names)&&same.length===4101&&different.length===110&&eq(different,D.complete_different_110_functions.map(x=>x.name)),"complete shared same/different population");
 need(eq(mainOnly,D.main_only_163_names)&&mainOnly.length===163&&eq(currentOnly,D.current86_only_19_names)&&currentOnly.length===19,"complete source-specific populations");
 for(const r of D.complete_different_110_functions){need(eq({offset:A.offsets[r.name],...H.identity(A.definitions[r.name])},r.main)&&eq({offset:B.offsets[r.name],...H.identity(B.definitions[r.name])},r.current86)&&eq(H.identity(Z.definitions[r.name]),r.baseline6fa),"all110 complete function identities and offsets");need((A.definitions[r.name]!==Z.definitions[r.name])===r.main_changed_from_6fa&&(B.definitions[r.name]!==Z.definitions[r.name])===r.current_changed_from_6fa,"exact three-way classification");}
 let derived=aRaw;
 for(const r of D.modified9){need(A.definitions[r.name]===r.before_body&&B.definitions[r.name]===r.after_body&&eq(H.identity(r.before_body),r.before)&&eq(H.identity(r.after_body),r.after),"complete unchanged-origin modified function");need(derived.split(r.before_body).length===2,"unique before function");derived=derived.replace(r.before_body,r.after_body);}
 const suffix=D.added19.map(r=>{need(!Object.hasOwn(A.definitions,r.name)&&B.definitions[r.name]===r.body&&eq(H.identity(r.body),r.identity),"complete current19 addition");return r.body;}).join("");derived+=suffix;
 need(derived===qRaw,"whole candidate aggregate exactly derived");
 let inverse=qRaw.slice(0,-suffix.length);for(const r of [...D.modified9].reverse()){need(inverse.split(r.after_body).length===2,"unique aggregate inverse");inverse=inverse.replace(r.after_body,r.before_body);}need(inverse===aRaw,"whole aggregate inverse equals original main");
 const selected=new Set(D.modified9.map(r=>r.name));
 need(selected.size===9&&D.added19.length===19,"exact nine replacement and nineteen append routes");
 let unchangedMain=0,exactCurrent=0;
 for(const n of A.order){need(eq(A.signatures[n],Q.signatures[n]),"all4374 original complete ABI:"+n);if(!selected.has(n)){need(A.definitions[n]===Q.definitions[n],"unchanged complete main body:"+n);unchangedMain++;}}
 for(const n of B.order)if(B.definitions[n]===Q.definitions[n])exactCurrent++;
 need(unchangedMain===4365&&exactCurrent===4129&&mainOnly.every(n=>Q.definitions[n]===A.definitions[n]),"main4365/163 and current4129 complete bodies");
 const mainModified101=different.filter(n=>A.definitions[n]!==Z.definitions[n]&&B.definitions[n]===Z.definitions[n]&&!selected.has(n));
 need(mainModified101.length===101&&eq(mainModified101,D.main_only_modifications_preserved101),"101 complete main changes retained");
 function blocks(body){const ms=[...body.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\)\n/gm)],out={};for(let i=0;i<ms.length;i++){const end=i+1<ms.length?ms[i+1].index:body.lastIndexOf("end\n");out[ms[i][1]]=body.slice(ms[i].index,end);}return out;}
 const aCombine=blocks(A.definitions.rankn_i64_binary_combine),bCombine=blocks(B.definitions.rankn_i64_binary_combine);
 for(const n of ["addition","subtraction","multiplication","start"])need(aCombine[n]===bCombine[n],"original I64 action block unchanged:"+n);
 const projectedGate=bCombine.subtract_gate.replace("multiply_or_divrem(sg_action,sg_left,sg_right)","multiplication(sg_left,sg_right)");
 need(projectedGate===aCombine.subtract_gate,"only explicit divrem gate extends old multiply route");
 need(bCombine.power_gate.includes('{"value":8}')&&bCombine.heaviside_gate.includes('{"value":7}')&&bCombine.multiply_or_divrem.includes('{"value":4}')&&bCombine.multiply_or_divrem.includes('{"value":6}'),"new action gates are disjoint from original1..3");
 const oldCmd=A.definitions.rankn_i64_default_command,newCmd=B.definitions.rankn_i64_default_command;
 need(oldCmd.replace('ac_three:u64 = const() {"value":3}','ac_eight:u64 = const() {"value":8}').replace("compare.le(operation,ac_three)","compare.le(operation,ac_eight)")===newCmd,"default caller only explicit3-to8 ceiling");
 need(selected.has("rankn_i64_default_fill")&&selected.has("rankn_i64_bitwise_command")&&selected.has("rankn_i64_bitwise_combine"),"three main regressions explicitly restore existing current routes");
 const candidate={...main.parent82};candidate["tools/current_runtime/source/runtime.hepta"]=qRaw;
 for(const r of D.after_file_pins.units)candidate[r.source_path]=rawFor(r.pin);
 candidate["tools/current_runtime/build.py"]=rawFor(D.after_file_pins.builder);
 candidate["tools/current_runtime/source/manifest.json"]=rawFor(D.after_file_pins.manifest);
 need(eq(Object.keys(candidate).sort(),Object.keys(D.source82_after).sort()),"complete82 candidate path set");
 for(const [p,raw] of Object.entries(candidate))need(eq(H.identity(raw),D.source82_after[p]),"whole candidate source file:"+p);
 const changedPaths=Object.keys(candidate).filter(p=>candidate[p]!==main.parent82[p]);need(eq(changedPaths,D.changed_source_paths)&&changedPaths.length===11,"11 changed/71 untouched full files");
 const beforeBuilder=main.parent82["tools/current_runtime/build.py"],afterBuilder=candidate["tools/current_runtime/build.py"];
 need(beforeBuilder.split(D.builder.only_literal_before).length===2&&beforeBuilder.replace(D.builder.only_literal_before,D.builder.only_literal_after)===afterBuilder&&afterBuilder.replace(D.builder.only_literal_after,D.builder.only_literal_before)===beforeBuilder,"whole builder support-only forward/inverse");
 const MA=JSON.parse(main.parent82["tools/current_runtime/source/manifest.json"]),MQ=JSON.parse(candidate["tools/current_runtime/source/manifest.json"]);
 need(MQ.name===MA.name+"_current86_source_union_v1"&&MQ.units.length===64&&eq(MA.units.map(x=>[x.name,x.path]),MQ.units.map(x=>[x.name,x.path])),"fixed64 original module names/order; distinct candidate name");
 const expectedManifest=JSON.parse(JSON.stringify(MA));expectedManifest.name+="_current86_source_union_v1";expectedManifest.runtime={...expectedManifest.runtime,sha256:D.after_runtime.sha256,functions:4393,blocks:44939,instructions:209423};
 for(const e of expectedManifest.units)e.sha256=H.identity(candidate["tools/current_runtime/source/"+e.path]).sha256;
 need(eq(expectedManifest,MQ),"manifest exact field changes only");
 const providers={},oldOwners={},newOwners={},units=[],dependencies={};let unchangedUnits=0;
 for(let i=0;i<MQ.units.length;i++){const e=MQ.units[i],path="tools/current_runtime/source/"+e.path,old=parseCompleteHIA(main.parent82[path],true),u=parseCompleteHIA(candidate[path],true),record=D.module_plan.census.find(x=>x.name===e.name);
 need(eq(u.stats,record.stats)&&eq(Object.keys(u.imports),record.imports)&&eq(u.order,record.definitions),"exact complete module census:"+e.name);
 need(candidate[path].slice(0,candidate[path].indexOf("\n")+1)===main.parent82[path].slice(0,main.parent82[path].indexOf("\n")+1),"old module source header retained");
 need(eq(u.exports.filter(n=>old.exports.includes(n)),old.exports),"old export relative order retained");
 for(const n of old.order){need(eq(u.signatures[n],old.signatures[n]),"old unit-local ABI retained:"+n);if(!["rng03","owners"].includes(e.name))oldOwners[n]=e.name;}
 need(eq(Object.keys(u.imports).filter(n=>!Object.hasOwn(old.imports,n)),record.added_imports),"only declared added external names:"+e.name);
 for(const n of Object.keys(old.imports))need(eq(u.imports[n],old.imports[n]),"old imported ABI/effect retained:"+e.name+":"+n);
 if(candidate[path]===main.parent82[path])unchangedUnits++;
 if(!["rng03","owners"].includes(e.name)){need(eq(u.exports.slice().sort(),u.order.slice().sort()),"all complete core bodies exported");for(const n of u.order){need(Q.definitions[n]===u.definitions[n]&&!Object.hasOwn(newOwners,n),"whole unit/aggregate equality:"+n);newOwners[n]=e.name;}}
 for(const n of u.exports){need(!providers[n],"unique complete export:"+n);providers[n]={unit:e.name,sig:u.signatures[n]};}
 const external=Object.values(u.callSites).flat().filter(n=>Object.hasOwn(u.imports,n)).length;
 need(external===record.external_calls,"full source call census:"+e.name);
 units.push({name:e.name,path,identity:H.identity(candidate[path]),before_identity:H.identity(main.parent82[path]),stats:u.stats,external_calls:external,imports:Object.keys(u.imports),signatures:u.signatures});}
 need(unchangedUnits===56&&Object.keys(newOwners).length===4393&&Object.keys(oldOwners).length===4374,"complete module/body populations");
 for(const [n,owner] of Object.entries(oldOwners))need(newOwners[n]===owner,"all4374 original ownership retained:"+n);
 for(const r of D.added19)need(newOwners[r.name]===r.owner,"declared new ownership:"+r.name);
 for(const u of units){dependencies[u.name]=[...new Set(u.imports.map(n=>{const p=providers[n];need(p&&p.unit!==u.name&&eq(p.sig,u.signatures[n]),"complete import/provider ABI:"+u.name+":"+n);return p.unit;}))].sort();}
 need(eq(dependencies,D.module_plan.dependencies),"complete all64 module edge graph");
 const resolved=new Set(),layers=[];while(resolved.size<64){const ready=units.filter(u=>!resolved.has(u.name)&&dependencies[u.name].every(n=>resolved.has(n))).map(u=>u.name);need(ready.length>0,"acyclic64 dependency closure");layers.push(ready);for(const n of ready)resolved.add(n);}need(eq(layers,D.module_plan.topological_layers),"full deterministic topological layers");
 const ownerPath="tools/current_runtime/source/units/owners.hepta",oldOwner=parseCompleteHIA(main.parent82[ownerPath],true),newOwner=parseCompleteHIA(candidate[ownerPath],true);
 need(eq(H.identity(oldOwner.definitions.step_impl),D.support.step_before)&&eq(H.identity(newOwner.definitions.step_impl),D.support.step_after),"two complete Owner step identities");
 let ownerInverse=candidate[ownerPath].replace(newOwner.definitions.step_impl,oldOwner.definitions.step_impl);
 for(const n of D.support.extra_imports){const re=new RegExp("^fn "+n+"\\([^\\n]*\\) -> \\([^\\n]*\\) effects\\([^\\n]*\\) external\\(\\)\\n","m");need(re.test(ownerInverse),"new Owner external declaration");ownerInverse=ownerInverse.replace(re,"");}
 need(ownerInverse===main.parent82[ownerPath],"entire Owner inverse; original9 bodies and20 declarations retained");
 need(Q.stats.functions===4393&&Q.stats.blocks===44939&&Q.stats.instructions===209423&&units.reduce((n,u)=>n+u.external_calls,0)===24362,"candidate4393/44939/209423/24362 SOURCE totals");
 need(eq(D.module_plan.original_limits,RI.limits)&&D.module_plan.original_limits.objects===64,"all14 original limits unchanged");
 const currentInput=JSON.parse(await read(D.current86_input)),clientComparison=[];
 for(const row of D.current86_client_carriers){const raw=rawFor(row.pin),mainRaw=main.client14[row.name];need(eq(H.identity(raw),currentInput.client14[row.name]),"current86 complete client binding");clientComparison.push({name:row.name,main:H.identity(mainRaw),current86:H.identity(raw),whole_equal:mainRaw===raw});}
 need(eq(clientComparison,D.client14_whole_comparison)&&clientComparison.filter(x=>!x.whole_equal).length===8,"separate fourteen-client domains and8 remaining conflicts");
 need(D.public_client_merge_complete===false&&I.public_API_merge_complete===false,"no unearned public API union claim");
 const program=rawFor(I.program);need(program.includes('R.read_recovery(root, RI, input_fact, recovery_output)')&&program.includes('B.check_sources(')&&program.includes('raw == R.encode(value) and R.same(R.decode(raw), value)'),"production original recovery/full builder/independent report bindings");
 const whole=[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 return {schema:"heptatorch.main-f32-current86-source-union.complete-hosted-review.v1",status:"PASS_COMPLETE_SOURCE_COMPOSITION_HOSTED_REVIEW",input:INPUT,program:I.program,derivation:I.derivation,recovery_entry:RECOVERY_ENTRY,recovery_replay:recoveryResult,check_count:checks.length,whole_read_count:whole.length,whole_read_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole_reads:whole,before_runtime:D.before_runtime,current86_runtime:D.current86_runtime,baseline6fa_runtime:D.baseline6fa_runtime,after_runtime:D.after_runtime,before_counts:D.before_counts,after_counts:D.after_counts,nine_modified_functions:D.modified9.map(({before_body,after_body,...r})=>r),nineteen_added_functions:D.added19.map(({body,...r})=>r),complete_same_names:4101,complete_different_functions:110,main_only:163,current_only:19,main_modified101_preserved:D.main_only_modifications_preserved101,original_complete_bodies_preserved:4365,original_ABIs_and_owners_preserved:4374,exact_current86_bodies:4129,changed_source_paths:changedPaths,unchanged_source_files:71,units:units.map(({signatures,...u})=>u),unchanged_modules:56,dependencies,topological_layers:layers,original_limits:RI.limits,client14_comparison:clientComparison,public_API_merge_complete:false,i64_semantic_resolution:D.i64_semantic_resolution,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,actual_Torch:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,object_image_stack_limits_not_yet_executed:true,refs_written:false,old_logs_or_artifacts_requested:false};
}
