function verifyMainSaved697(input){
 const H=eval("("+load("htRootBinaryTransportHelpersV256Source")+")")(),canon=eval("("+load("htRootCanonicalJsonFunctionV256Source")+")"),header="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
 const need=(x,m)=>{if(!x)throw Error(m)},identity=t=>{const b=H.utf8(t);return{bytes:b.length,sha256:H.sha256(b),git_blob_sha1:H.gitBlob(b)}};
 function pinned(t,p,label){const a=identity(t);for(const k of ["bytes","sha256","git_blob_sha1"])if(p[k]!==undefined)need(a[k]===p[k],label+" "+k);return a;}
 function functions(t,aggregate=true){const out=new Map(),rx=/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm;let cursor=aggregate?header.length:0;if(aggregate)need(t.startsWith(header),"header");for(const m of t.matchAll(rx)){need(m.index===cursor&&!out.has(m[1]),"complete unique function "+m[1]);out.set(m[1],m[0]);cursor=m.index+m[0].length;}need(cursor===t.length&&out.size===(t.match(/^fn /gm)||[]).length,"complete suffix/census");return out;}
 const inv=input.inverse,report=input.report,parents=functions(input.parent),candidate=functions(input.candidate),saved=functions(input.saved),kernels=functions(input.kernels,false),changes=functions(input.changes,false);
 const same=(a,b)=>canon(a)===canon(b);
 const pins={parent:pinned(input.parent,inv.parent,"parent"),candidate:pinned(input.candidate,inv.candidate,"candidate"),saved:pinned(input.saved,inv.independent_saved_parent,"saved"),registry_before:pinned(inv.registry.before_text,inv.registry.before,"registry before"),registry_after:pinned(input.registry,inv.registry.after,"registry after")};
 need(inv.registry.after_text===input.registry,"whole final registry");
 need(parents.size===2275&&candidate.size===2296&&saved.size===2136&&kernels.size===21&&changes.size===4,"fixed function counts");
 const added=[...candidate.keys()].filter(n=>!parents.has(n)),removed=[...parents.keys()].filter(n=>!candidate.has(n)),changed=[...parents.keys()].filter(n=>candidate.get(n)!==parents.get(n));
 need(removed.length===0&&same(added.slice().sort(),Object.keys(inv.appended_functions).sort())&&same(changed.slice().sort(),inv.replacements.map(x=>x.name).sort()),"exact new/replaced sets");
 need(same(report.added.slice().sort(),added.slice().sort())&&same(report.replaced.slice().sort(),changed.slice().sort()),"report exact sets");
 const rows=[],beforePins={};
 for(const [n,b]of parents){const pin=pinned(b,report.whole_parent_function_pins[n],"whole parent body "+n);beforePins[n]=pin;if(!changed.includes(n))need(candidate.get(n)===b,"untouched body "+n);}
 need(Object.keys(report.whole_parent_function_pins).length===parents.size,"full parent pin census");
 let forward=input.parent,reverse=input.candidate;
 function replaceOnce(t,b,a,label){need(b!==a&&t.split(b).length===2,"one complete replacement "+label);const u=t.replace(b,a);need(u.split(a).length===2&&u.replace(a,b)===t,"literal inverse "+label);return u;}
 for(const x of inv.replacements){need(parents.get(x.name)===x.before_text&&candidate.get(x.name)===x.after_text&&changes.get(x.name)===x.after_text,"replaced whole bodies "+x.name);pinned(x.before_text,x.before,"old "+x.name);pinned(x.after_text,x.after,"new "+x.name);const signature=t=>{const line=t.split("\n")[0],m=/^fn [A-Za-z_][A-Za-z0-9_]*\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([A-Za-z_][A-Za-z0-9_]*\)$/.exec(line);need(m,"complete declaration");return {parameters:m[1]?m[1].split(",").map(p=>p.split(":")[1]):[],results:m[2]?m[2].split(","):[],effects:m[3]?m[3].split(","):[]};};need(same(signature(x.before_text),signature(x.after_text))&&same(signature(x.after_text),x.signature),"exact public signature "+x.name);forward=replaceOnce(forward,x.before_text,x.after_text,x.name);rows.push({name:x.name,before:x.before,after:x.after});}
 need([...kernels.keys()].every((n,i)=>n===added[i]),"appended exact original order");
 for(const n of added){const x=inv.appended_functions[n],b=candidate.get(n);need(n.startsWith("saved_adleaf60001_")&&b===kernels.get(n)&&b===x.text,"complete appended body "+n);pinned(b,x,"appended "+n);}
 forward+=input.kernels;
 need(forward===input.candidate&&reverse.endsWith(input.kernels),"forward whole aggregate/suffix");
 reverse=reverse.slice(0,-input.kernels.length);
 for(const x of inv.replacements.slice().reverse())reverse=replaceOnce(reverse,x.after_text,x.before_text,"reverse "+x.name);
 need(reverse===input.parent,"full exact parent inverse");
 const adapted=new Map(inv.saved_compatibility_inverses.map(x=>[x.name,x])),originalSaved=[...saved.keys()].filter(n=>n.startsWith("saved_adleaf60001_"));
 need(originalSaved.length===21&&adapted.size===5&&same(originalSaved.slice().sort(),added.slice().sort()),"original namespace");
 const unchangedSaved=[],adaptedRows=[];
 for(const n of added){const x=adapted.get(n),old=saved.get(n),b=candidate.get(n);if(!x){need(old===b,"unchanged saved body "+n);unchangedSaved.push(n);}else{need(old===x.before_text&&b===x.after_text&&old!==b,"saved adaptation "+n);pinned(old,x.before,"saved old "+n);pinned(b,x.after,"saved new "+n);if(x.fixed_main_delegate){const d=x.fixed_main_delegate;need(parents.get(d.name)===d.text&&b===d.text.replace("fn "+d.name+"(","fn "+n+"("),"complete current main delegate "+n);pinned(d.text,d.identity,"delegate "+n);}adaptedRows.push({name:n,before:x.before,after:x.after});}}
 need(unchangedSaved.length===16&&same(unchangedSaved.slice().sort(),report.byte_identical_saved_functions.slice().sort()),"16 original exact saved bodies");
 const protectedRows=[];for(const [n,p]of Object.entries(report.protected_functions)){need(candidate.get(n)===parents.get(n),"protected full main body "+n);pinned(candidate.get(n),p,"protected "+n);protectedRows.push({name:n,...p});}need(protectedRows.length===32,"protected 32");
 function external(fs){const ext=new Set();for(const b of fs.values())for(const m of b.matchAll(/"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"/g))if(!fs.has(m[1]))ext.add(m[1]);return [...ext].sort();}
 const parentExternal=external(parents),newExternal=external(candidate);need(same(parentExternal,newExternal)&&same(newExternal,report.inherited_external.slice().sort()),"no new unresolved callees");
 const oldReg=JSON.parse(inv.registry.before_text),newReg=JSON.parse(input.registry),newExtension=newReg.extensions[newReg.extensions.length-1];
 need(newReg.audited_main===inv.fixed_main&&newReg.extensions.length===oldReg.extensions.length+1&&same(newReg.extensions.slice(0,-1),oldReg.extensions),"preserved registry entries");
 need(same(newReg.scope,[...oldReg.scope,60001]),"registry opcode scope");
 const oldRest={...oldReg},newRest={...newReg};for(const k of ["audited_main","extensions","scope"]){delete oldRest[k];delete newRest[k];}need(same(oldRest,newRest),"all other registry fields");
 need(newExtension.opcode===60001&&newExtension.handler==="saved_adleaf60001_command"&&newExtension.hold.bytes===192&&newExtension.hold.magic_u64==="3544385916372079688"&&newExtension.status==="source-candidate-not-runtime-qualified","bounded new registry");
 pinned(candidate.get(newExtension.router.function),newExtension.router.body,"registered complete router");pinned(candidate.get(newExtension.response.function),newExtension.response.body,"registered complete response");
 need(report.compilation===null&&report.native===null&&report.official_reference===null&&report.qualification_transferred===false,"source stage boundary");
 return {schema:"heptatorch.root-independent-main2296-complete-function-verification.v697",status:"PASS_COMPLETE_SOURCE_AND_INVERSE_ONLY",fixed_main:inv.fixed_main,endpoint:inv.endpoint,pins,parent_functions:parents.size,candidate_functions:candidate.size,unchanged_parent_functions:parents.size-changed.length,replacements:rows,appended_functions:added,whole_forward_matches_candidate:true,whole_reverse_matches_parent:true,original_saved_functions:originalSaved.length,byte_identical_saved_functions:unchangedSaved,adapted_saved_functions:adaptedRows,protected_current_main_functions:protectedRows,inherited_external:newExternal,registry_old_extensions:oldReg.extensions.length,registry_new_extensions:newReg.extensions.length,registry_other_fields_unchanged:true,whole_parent_function_pins:beforePins,actual_execution:{engine:"ROOT V8",source_identity_checks:true,function_inverse_checks:true,compiler:false,native:false,Torch:false},qualification:{default_functions:800,default_units:15,full_native_contracts:0,full_derivative_contracts:0,full_system_contracts:0}};
}
