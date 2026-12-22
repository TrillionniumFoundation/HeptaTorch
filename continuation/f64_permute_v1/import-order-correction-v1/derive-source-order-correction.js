function deriveSourceImportOrderCorrection(inputRaw, B, H) {
  const I=JSON.parse(inputRaw), checks=[], captures=[], inverse=[];
  const need=(ok,label)=>{checks.push({check:label,passed:!!ok});if(!ok)throw Error(label);};
  const enc=x=>JSON.stringify(x,null,2)+"\n";
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ident=raw=>H.identity(raw);
  const sorted=x=>Array.isArray(x)?x.map(sorted):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x;
  const semantic=(a,b)=>same(sorted(a),sorted(b));
  const verified={};
  const clean=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const pin=(path,raw)=>({path,...ident(raw)});
  const read=p=>{const raw=B[p.blob_sha],prior=verified[p.blob_sha];need(typeof raw==="string","whole UTF-8 input "+p.path);const got=prior?prior.identity:ident(raw);need((!prior||prior.raw===raw)&&same(got,clean(p)),"whole three-identity input "+p.path);verified[p.blob_sha]={raw,identity:got};return raw;};
  const inputs={};for(const [role,p]of Object.entries(I.inputs))inputs[role]=read(p);
  for(const p of I.unit_inputs)read(p);
  need(I.schema==="heptatorch.source.import-order-fixed-input.v1","fixed input schema");
  const S=JSON.parse(inputs.source), oldI=JSON.parse(inputs.interface), C=JSON.parse(inputs.component), U=JSON.parse(inputs.unit_component), PM=JSON.parse(inputs.plan_manifest);
  const planRaw=PM.complete_ordered_parts.map(p=>read(p)).join("");
  need(same(ident(planRaw),S.complete_plan_identity),"complete original seven-part plan");
  const P=JSON.parse(planRaw), unitName="main_callforward_3908_v1_54";
  function parse(raw){
    const defs={},names=[];let m;
    const re=/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n[\s\S]*?^end\n/gm;
    while((m=re.exec(raw))){need(!(m[1] in defs),"unique complete definition "+m[1]);defs[m[1]]=m[0];names.push(m[1]);}
    const external=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* external\(\)\n/gm)].map(m=>({name:m[1],body:m[0]}));
    const ex=/^exports\(([^\n]*)\)\n/m.exec(raw);need(!!ex,"complete exports header");
    need(names.length+external.length===(raw.match(/^fn /gm)||[]).length,"entire function inventory parsed");
    return {defs,names,external,imports:external.map(x=>x.name),exports:ex[1]?ex[1].split(","):[]};
  }
  const current={},prior={},global={},homes={},providers={},headers={},ordinal={};
  for(let i=0;i<S.complete_units.length;i++){
    const p=S.complete_units[i],raw=read(p),q=parse(raw);current[p.name]={pin:p,raw,parsed:q};ordinal[p.name]=i;
    if(!["rng03","owners"].includes(p.name))for(const name of q.names){need(!(name in global),"one core function "+name);global[name]=q.defs[name];homes[name]=providers[name]=p.name;headers[name]=q.defs[name].split("\n")[0]+"\n";}
    else for(const name of q.exports){providers[name]=p.name;headers[name]=q.defs[name].split("\n")[0]+"\n";}
  }
  for(const p of S.parent4005_scalar_binding.parent_units){const raw=read(p);prior[p.name]={pin:p,raw,parsed:parse(raw)};}
  need(Object.keys(current).length===64&&Object.keys(prior).length===64&&Object.keys(global).length===4005,"complete current and scalar units");
  const calls=body=>[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
  function orderReview(table){
    const rows=[];
    for(const p of S.complete_units){
      const name=p.name,r=table[name],old=prior[name];
      const extra=C.additions.filter(x=>x.unit===name).map(x=>x.name),out=C.moves.filter(x=>x.from_unit===name).map(x=>x.name),incoming=C.moves.filter(x=>x.to_unit===name).map(x=>x.name);
      const roots=old.parsed.names.filter(n=>!out.includes(n)).concat(extra,incoming),exports=old.parsed.exports.filter(n=>!out.includes(n)).concat(extra,incoming);
      const affected=!!(extra.length||out.length||incoming.length||old.parsed.names.some(n=>C.replacements.some(x=>x.name===n)));
      if(!affected){rows.push({name,affected,whole_unchanged:r.raw===old.raw});continue;}
      const local=new Set(roots),done=new Set(),visiting=new Set(),order=[];
      function visit(n){if(done.has(n))return;need(!visiting.has(n),"original local DFS acyclic "+n);visiting.add(n);for(const t of calls(global[n]))if(local.has(t))visit(t);visiting.delete(n);done.add(n);order.push(n);}
      for(const n of roots)visit(n);
      const declared=[...new Set(roots.flatMap(n=>calls(global[n])).filter(n=>!local.has(n)))].sort();
      const reproduced=old.raw.slice(0,old.raw.indexOf("\n")+1)+"exports("+exports.join(",")+")\n"+declared.map(n=>headers[n].replace(/ entry\([^)]*\)\n$/," external()\n")).join("")+order.map(n=>global[n]).join("");
      rows.push({name,affected,local_order:same(order,r.parsed.names),exports:same(exports,r.parsed.exports),imports:same(declared,r.parsed.imports),homes:roots.every(n=>homes[n]===name),earlier_providers:declared.every(n=>ordinal[providers[n]]<ordinal[name]),whole_reproduced:reproduced===r.raw,expected_imports:declared,actual_imports:r.parsed.imports,expected_local_order:order,actual_local_order:r.parsed.names});
    }
    return rows;
  }
  const beforeReview=orderReview(current),fail=beforeReview.filter(r=>r.affected&&(!r.local_order||!r.exports||!r.imports||!r.homes||!r.earlier_providers||!r.whole_reproduced));
  need(fail.length===1&&fail[0].name===unitName&&!fail[0].imports&&!fail[0].whole_reproduced&&fail[0].local_order&&fail[0].exports&&fail[0].homes&&fail[0].earlier_providers,"exact original unit54 import-order and reproduction refusal");
  need(beforeReview.filter(x=>x.affected).length===15&&beforeReview.filter(x=>!x.affected).every(x=>x.whole_unchanged),"all other original units satisfy unchanged predicate");
  const oldUnit=current[unitName],move=U.whole_move,line=move.complete_external_header;
  need(oldUnit.raw===U.complete_before&&same(clean(oldUnit.pin),clean(U.unit_before)),"complete exact correction before");
  need(H.utf8(oldUnit.raw).length===oldUnit.raw.length&&oldUnit.raw.slice(move.from_byte,move.from_byte+move.bytes)===line&&oldUnit.raw.slice(move.to_byte,move.to_byte+move.before_next_declaration.length)===move.before_next_declaration,"exact complete ASCII declaration offsets");
  const newRaw=oldUnit.raw.slice(0,move.to_byte)+line+oldUnit.raw.slice(move.to_byte,move.from_byte)+oldUnit.raw.slice(move.from_byte+line.length);
  need(newRaw===U.complete_after&&same(ident(newRaw),clean(U.unit_after)),"complete actual after component");
  const reversed=newRaw.slice(0,move.to_byte)+newRaw.slice(move.to_byte+line.length,move.from_byte+line.length)+line+newRaw.slice(move.from_byte+line.length);
  need(reversed===oldUnit.raw,"whole exact declaration-move inverse");
  const q=parse(newRaw);need(same(q.defs,oldUnit.parsed.defs)&&same(q.names,oldUnit.parsed.names)&&same(q.exports,oldUnit.parsed.exports),"all whole functions, order and exports unchanged");
  const newUnitPin={...oldUnit.pin,...ident(newRaw)},afterTable={...current,[unitName]:{pin:newUnitPin,raw:newRaw,parsed:q}};
  const afterReview=orderReview(afterTable);
  need(afterReview.every(r=>r.affected?r.local_order&&r.exports&&r.imports&&r.homes&&r.earlier_providers&&r.whole_reproduced:r.whole_unchanged),"all64 original exact predicates and whole reproduced units pass");
  const aggregate="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+P.whole_current_aggregate_definition_order.map(n=>global[n]).join("");
  need(same(ident(aggregate),S.complete_source_identity),"whole4005 original aggregate bytes unchanged");
  const unitPins=S.complete_units.map(p=>p.name===unitName?newUnitPin:p);
  const inputPin=pin(I.own_path,inputRaw);
  const correction={schema:"heptatorch.physical-source-import-order-correction.v1",component:I.inputs.unit_component,program:I.program,input:inputPin,prior_source:I.inputs.source,prior_interface:I.inputs.interface,prior_constructor:oldI.constructor,prior_constructor_input:oldI.constructor_input,complete_prior_unit:oldUnit.pin,complete_current_unit:newUnitPin,changed_external_declarations:1,changed_function_bodies:0,changed_call_sites:0,changed_ABIs:0,changed_exports:0,whole_source_unchanged:S.complete_source_identity,actual_CPython:false,actual_native:false,actual_Torch:false,strict_original_checker_predicates_unchanged:true};
  function updateJSON(role,raw,updates){
    const obj=JSON.parse(raw);need(enc(obj)===raw,"complete original insertion JSON bytes "+role);const edits=[];
    for(const [path,value]of updates){let parent=obj;for(const k of path.slice(0,-1))parent=parent[k];const key=path[path.length-1],exists=Object.prototype.hasOwnProperty.call(parent,key),before=parent[key];edits.push({path,before_present:exists,...(exists?{before}:{}),after:value});parent[key]=value;}
    const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
    const serialize=x=>enc(role==="source"?sort(x):x);
    const out=serialize(obj),back=JSON.parse(out);
    for(const e of [...edits].reverse()){let parent=back;for(const k of e.path.slice(0,-1))parent=parent[k];const key=e.path[e.path.length-1];need(semantic(parent[key],e.after),"exact complete inverse after field "+role+" "+e.path.join("."));if(e.before_present)parent[key]=e.before;else delete parent[key];}
    need(serialize(back)===raw,"whole JSON forward/inverse "+role);inverse.push({role,method:"ordered complete JSON field forward and inverse",before:ident(raw),after:ident(out),complete_edits:edits,whole_inverse:true});return {raw:out,value:obj};
  }
  const newI=updateJSON("interface",inputs.interface,[[["complete_units"],unitPins],[["constructor"],I.program],[["constructor_input"],inputPin],[["physical_import_order_correction"],correction]]);
  const iPin=pin(I.inputs.interface.path,newI.raw);
  const manifest=JSON.parse(inputs.manifest),mi=manifest.units.findIndex(x=>x.name===unitName);
  const newManifest=updateJSON("manifest",inputs.manifest,[[["units",mi,"sha256"],newUnitPin.sha256]]);
  const planIndex=P.unit_roster.findIndex(x=>x.name===unitName), oldImports=P.unit_roster[planIndex].imports;
  need(same(oldImports.map(x=>x.name),oldUnit.parsed.imports),"all original plan import rows");
  const importByName=Object.fromEntries(oldImports.map(x=>[x.name,x]));
  const newPlan=updateJSON("plan",planRaw,[[["source_interface"],iPin],[["unit_roster",planIndex,"source"],newUnitPin],[["unit_roster",planIndex,"metrics","pin"],clean(newUnitPin)],[["unit_roster",planIndex,"imports"],q.imports.map(n=>importByName[n])]]);
  const planID=ident(newPlan.raw),partRows=PM.complete_ordered_parts.map(p=>{const text=newPlan.raw.slice(p.start,p.end_exclusive);need(H.utf8(text).length===p.bytes,"original bounded plan partition "+p.ordinal);return {...p,...ident(text)};});
  need(partRows.map(p=>newPlan.raw.slice(p.start,p.end_exclusive)).join("")===newPlan.raw,"whole exact seven physical parts");
  const newPM=updateJSON("plan_manifest",inputs.plan_manifest,[[["whole"],planID],[["complete_ordered_parts"],partRows]]);
  const pmPin=pin(I.inputs.plan_manifest.path,newPM.raw);
  const newD=updateJSON("reconstruction",inputs.reconstruction,[[["complete_units"],unitPins],[["source_interface"],iPin],[["plan"],planID],[["plan_manifest"],pmPin]]);
  const dPin=pin(I.inputs.reconstruction.path,newD.raw);
  const sortSemantic=x=>Array.isArray(x)?x.map(sortSemantic):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sortSemantic(x[k])])):x;
  const Lmatch=/^BINDING = json.loads\(r'''(.*)'''\)$/m.exec(inputs.lineage);need(!!Lmatch&&same(sortSemantic(JSON.parse(Lmatch[1])),sortSemantic(S.parent4005_scalar_binding)),"entire original lineage BINDING");
  const binding=JSON.parse(Lmatch[1]);
  binding.current_units=binding.current_units.map(p=>p.name===unitName?{...p,...ident(newRaw)}:p);
  binding.current_interface={...binding.current_interface,...iPin};
  binding.current_plan={...binding.current_plan,...planID};
  const oldLine=Lmatch[0],newLine="BINDING = json.loads(r'''"+JSON.stringify(binding)+"''')";
  const newL=inputs.lineage.replace(oldLine,newLine);
  need(newL.replace(newLine,oldLine)===inputs.lineage&&newL.split("\n").filter(x=>x!==newLine).join("\n")===inputs.lineage.split("\n").filter(x=>x!==oldLine).join("\n"),"only exact whole lineage binding changes; every function remains byte-identical");
  inverse.push({role:"lineage",method:"one full fixed BINDING literal",before:ident(inputs.lineage),after:ident(newL),complete_before:oldLine,complete_after:newLine,whole_inverse:true});
  const lPin=pin(I.inputs.lineage.path,newL);
  const sourceUpdates=[[["complete_units"],unitPins],[["source_interface"],iPin],[["manifest"],pin(I.inputs.manifest.path,newManifest.raw)],[["complete_plan_identity"],planID],[["complete_plan_manifest"],pmPin],[["aggregate_reconstruction"],dPin],[["complete_aggregate_reconstruction_descriptor"],newD.value],[["parent4005_scalar_binding"],binding],[["lineage"],lPin],[["source_composition","source_candidate_interface"],iPin],[["source_composition","constructor"],I.program],[["source_composition","constructor_input"],inputPin],[["source_composition","physical_import_order_correction"],correction]];
  const newS=updateJSON("source",inputs.source,sourceUpdates),sPin=pin(I.inputs.source.path,newS.raw);
  const contractLine=/^CONTRACT = .+$/m.exec(inputs.checker)?.[0];need(contractLine==="CONTRACT = "+JSON.stringify({bytes:ident(inputs.source).bytes,sha256:ident(inputs.source).sha256}),"original exact checker CONTRACT");
  const newContractLine="CONTRACT = "+JSON.stringify({bytes:sPin.bytes,sha256:sPin.sha256}),newChecker=inputs.checker.replace(contractLine,newContractLine);
  need(newChecker.replace(newContractLine,contractLine)===inputs.checker,"whole checker inverse; original554 and all function bodies unchanged");
  inverse.push({role:"checker",method:"one whole current CONTRACT identity literal",before:ident(inputs.checker),after:ident(newChecker),complete_before:contractLine,complete_after:newContractLine,whole_inverse:true});
  function capture(role,path,raw){captures.push({role,pin:pin(path,raw),raw});}
  capture("unit54",oldUnit.pin.path,newRaw);capture("interface",iPin.path,newI.raw);capture("manifest",I.inputs.manifest.path,newManifest.raw);capture("plan_manifest",pmPin.path,newPM.raw);
  for(const p of partRows)capture("plan_part_"+p.ordinal,p.path,newPlan.raw.slice(p.start,p.end_exclusive));
  capture("reconstruction",dPin.path,newD.raw);capture("lineage",lPin.path,newL);capture("source",sPin.path,newS.raw);capture("checker",I.inputs.checker.path,newChecker);
  need(captures.length===15,"exact fifteen physical outputs including seven plan parts");
  const report={schema:"heptatorch.source.import-order-complete-finite-return.v1",status:"SOURCE_ONLY_COMPLETE_ORDER_REPAIR_NO_IMAGE",program:I.program,input:inputPin,unit_component:I.inputs.unit_component,original_source:I.inputs.source,current_source:sPin,complete_current_aggregate:S.complete_source_identity,old_refusal_reproduced:beforeReview,corrected_strict_original_predicates:afterReview,complete_checks:checks,whole_unit_inverse:true,complete_metadata_inverses:inverse,production_files:captures.map(x=>({role:x.role,after:x.pin})),whole_semantic_function_changes:0,whole_ABI_changes:0,source_bytes_unchanged:true,actual_CPython:false,actual_native:false,actual_Torch:false};
  return {report,captures};
}
