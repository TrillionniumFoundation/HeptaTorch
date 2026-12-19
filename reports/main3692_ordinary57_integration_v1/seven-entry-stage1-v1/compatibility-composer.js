function createMain3692CompatibilityComposer(identity, primitives) {
  const MAIN={bytes:11877133,sha256:"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"};
  const DONOR={bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"};
  const ROOTS=["backward_command","ranknmmad3128_input","ranknmmad3128_backward","ranknf64suffix_preflight","ranknf64prefix_contains","gradient_assign","gradient_direct"];
  const RANK={bytes:2920,sha256:"f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf"};
  const need=(v,m)=>{if(!v)throw Error("main3692 isolated compatibility: "+m);};
  const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
  const equal=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const count=(s,t)=>s.split(t).length-1;
  const source=(raw,want,n)=>{need(typeof raw==="string"&&equal(identity(raw),want),"complete fixed "+n+" aggregate");return primitives.strictSource(raw);};
  const closure=(parsed,roots)=>{const seen=new Set(),todo=[...roots],external=new Set();while(todo.length){const n=todo.pop();if(seen.has(n))continue;if(!Object.hasOwn(parsed.definitions,n)){external.add(n);continue;}seen.add(n);todo.push(...parsed.calls[n]);}return {names:parsed.order.filter(n=>seen.has(n)),external:[...external].sort()};};
  const records=(parsed,names)=>Object.fromEntries(names.map(n=>[n,{...identity(parsed.definitions[n]),signature:parsed.signatures[n],callees:parsed.calls[n]}]));
  function parents(mainRaw,donorRaw){
    const main=source(mainRaw,MAIN,"main3692"),donor=source(donorRaw,DONOR,"Boolordinary3435");
    need(main.functions===3692&&donor.functions===3435,"both complete function censuses");
    need(ROOTS.every(n=>Object.hasOwn(main.definitions,n)&&Object.hasOwn(donor.definitions,n)),"seven complete parent entries");
    need(equal(identity(main.definitions.gradient_direct),RANK),"complete corrected MSE rank guard retained");
    primitives.callGraph(main.definitions,main.definitions);primitives.callGraph(donor.definitions,donor.definitions);
    const shared=donor.order.filter(n=>Object.hasOwn(main.definitions,n));
    const differences=shared.filter(n=>main.definitions[n]!==donor.definitions[n]);
    const mainClosure=closure(main,ROOTS),donorClosure=closure(donor,ROOTS);
    return {main,donor,audit:{schema:"heptatorch.main3692.compatibility-parent-audit.v1",main:MAIN,donor:DONOR,roots:ROOTS,main_functions:3692,donor_functions:3435,
      shared_identical:shared.filter(n=>main.definitions[n]===donor.definitions[n]),
      complete_shared_differences:Object.fromEntries(differences.map(n=>[n,{main:identity(main.definitions[n]),donor:identity(donor.definitions[n]),main_signature:main.signatures[n],donor_signature:donor.signatures[n]}])),
      only_main:main.order.filter(n=>!Object.hasOwn(donor.definitions,n)),only_donor:donor.order.filter(n=>!Object.hasOwn(main.definitions,n)),
      main_entry_closure:records(main,mainClosure.names),main_external:mainClosure.external,donor_entry_closure:records(donor,donorClosure.names),donor_external:donorClosure.external,
      native_executed:false,Torch_executed:false,qualification_transferred:false}};
  }
  function auditParents(mainRaw,donorRaw){return parents(mainRaw,donorRaw).audit;}
  function compose(mainRaw,donorRaw,lock) {
    const {main,donor,audit}=parents(mainRaw,donorRaw);
    need(lock&&lock.schema==="heptatorch.main3692.reviewed-function-conflict-lock.v1"&&lock.source_only_review_complete===true,"explicit completed source conflict lock");
    need(equal(lock.parents,{main:MAIN,donor:DONOR}),"exact two whole parents");
    need(equal(lock.complete_shared_differences,audit.complete_shared_differences),"no omitted or unreviewed full-function conflict");
    need(equal(Object.keys(lock.root_dispositions).sort(),[...ROOTS].sort()),"all seven entry dispositions");
    need(Array.isArray(lock.replacements)&&Array.isArray(lock.additions)&&lock.replacements.length>0,"explicit finite source change population");
    const replacedNames=lock.replacements.map(r=>r.name),addedNames=lock.additions.map(r=>r.name);
    need(new Set(replacedNames).size===replacedNames.length&&new Set(addedNames).size===addedNames.length,"unique function edits");
    need(!replacedNames.includes("gradient_direct"),"final main MSE rank body cannot be replaced");
    let raw=mainRaw;const ledger=[];
    for(const row of lock.replacements){
      need(Object.hasOwn(main.definitions,row.name)&&row.before===main.definitions[row.name]&&equal(identity(row.before),row.original),"whole original main replacement");
      need(typeof row.after==="string"&&row.after!==row.before&&equal(identity(row.after),row.derived),"whole complete replacement body");
      primitives.originalFunctionChecks(row.name,row.after);
      const single=primitives.strictSource("hia-asm.v1 hepta.hia.program.v8 isolated_change\n"+row.after);
      need(single.functions===1&&single.order[0]===row.name&&equal(single.signatures[row.name],main.signatures[row.name]),"preserved original entry ABI");
      need(count(raw,row.before)===1&&count(raw,row.after)===0,"unambiguous complete replacement");
      const at=raw.indexOf(row.before),before=identity(raw);raw=raw.slice(0,at)+row.after+raw.slice(at+row.before.length);
      ledger.push({kind:"replace",name:row.name,offset_in_stage:at,before:row.before,after:row.after,original:before,derived:identity(raw)});
    }
    for(const row of lock.additions){
      need(!Object.hasOwn(main.definitions,row.name)&&typeof row.body==="string"&&equal(identity(row.body),row.identity),"new complete appended function");
      primitives.originalFunctionChecks(row.name,row.body);
      const single=primitives.strictSource("hia-asm.v1 hepta.hia.program.v8 isolated_addition\n"+row.body);
      need(single.functions===1&&single.order[0]===row.name&&count(raw,row.body)===0,"one exact new appended definition");
      const at=raw.length,before=identity(raw);raw+=row.body;
      ledger.push({kind:"append",name:row.name,offset_in_stage:at,before:"",after:row.body,original:before,derived:identity(raw)});
    }
    const candidate=primitives.strictSource(raw);
    need(equal(candidate.order,[...main.order,...addedNames]),"all original main function order and explicit append order");
    const changed=main.order.filter(n=>main.definitions[n]!==candidate.definitions[n]);
    need(equal([...changed].sort(),[...replacedNames].sort()),"no hidden original function modification");
    for(const n of main.order)if(!replacedNames.includes(n))need(candidate.definitions[n]===main.definitions[n],"complete main body preservation "+n);
    need(candidate.definitions.gradient_direct===main.definitions.gradient_direct&&equal(identity(candidate.definitions.gradient_direct),RANK),"MSE rank correction remains exact");
    const calls=primitives.callGraph(main.definitions,candidate.definitions);
    const reverse={};for(const n of main.order)for(const callee of main.calls[n])(reverse[callee]??=[]).push(n);
    const consumers=new Set(),todo=[...replacedNames];while(todo.length){const n=todo.pop();for(const caller of reverse[n]||[])if(!consumers.has(caller)){consumers.add(caller);todo.push(caller);}}
    const affected=main.order.filter(n=>consumers.has(n));
    need(equal(affected,lock.complete_original_transitive_callers),"all affected original main consumers explicitly reviewed");
    for(const root of ROOTS){const disposition=lock.root_dispositions[root];need(["preserve_main","replace_explicit"].includes(disposition),"exact root decision");need((disposition==="replace_explicit")===replacedNames.includes(root),"root decision matches actual edit");}
    let restored=raw;
    for(const row of [...ledger].reverse()){
      need(equal(identity(restored),row.derived)&&restored.slice(row.offset_in_stage,row.offset_in_stage+row.after.length)===row.after,"complete stage coordinate inverse");
      if(row.kind==="append")need(row.offset_in_stage+row.after.length===restored.length,"complete appended suffix");
      else need(count(restored,row.after)===1,"complete replacement global inverse");
      const coordinate=restored.slice(0,row.offset_in_stage)+row.before+restored.slice(row.offset_in_stage+row.after.length);
      const global=row.kind==="append"?restored.slice(0,-row.after.length):restored.replace(row.after,row.before);
      need(global===coordinate&&equal(identity(coordinate),row.original),"both whole-source inverses");
      restored=coordinate;
    }
    need(restored===mainRaw,"entire main aggregate recovered unchanged");
    return {source:raw,report:{schema:"heptatorch.main3692.isolated-compatibility-composition.v1",status:"SOURCE_COMPOSED_UNQUALIFIED",parents:{main:MAIN,donor:DONOR},source:identity(raw),functions:candidate.functions,
      replaced:replacedNames,added:addedNames,unchanged_main_functions:main.functions-changed.length,complete_original_transitive_callers:affected,whole_source_global_and_coordinate_inverse:true,
      final_MSE_rank_guard_unchanged:true,whole_call_ABI_and_DAG:calls,complete_derivation:ledger,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,whole_PyTorch_complete:false,qualification:"HOLD"}};
  }
  return {auditParents,compose,required_parents:{main:MAIN,donor:DONOR},entry_roots:ROOTS};
}