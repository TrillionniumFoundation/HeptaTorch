function reviewFourUnitRelocation(input,bodies,H){
 const need=(x,m)=>{if(!x)throw Error(m);},out={schema:"heptatorch.pure-math-relocation.root-four-unit-review.v1",inputs:input,units:[],functions:[],actual_native:false,actual_compiler:false,actual_Torch:false};
 const maps={old:new Map(),new:new Map()},totals={old:{calls:0,external:0,exports:[]},new:{calls:0,external:0,exports:[]}};
 for(const which of ["old","new"])for(const n of [15,19,27,61]){
  const key=which+":"+n,raw=bodies[key],id=H.identity(raw),p=input.units.find(p=>p.which===which&&p.unit===n).pin;
  for(const k of ["blob_sha","bytes","sha256"])need(id[k]===p[k],"whole unit "+key+" "+k);
  const headers=[...raw.matchAll(/^fn ([^(\s]+)\([^\n]*\n/gm)],imports=new Map(),defs=new Map();
  for(let i=0;i<headers.length;i++){
   const m=headers[i],name=m[1],text=raw.slice(m.index,i+1<headers.length?headers[i+1].index:raw.length).replace(/\n+$/,"\n");
   need(!imports.has(name)&&!defs.has(name),"unique local signature "+key+" "+name);
   if(m[0].trimEnd().endsWith("external()")){need(text===m[0],"one-line complete import "+name);imports.set(name,text);}
   else {need(/\nend\n$/.test(text),"complete function end "+name);defs.set(name,text);need(!maps[which].has(name),"global unique local definition "+name);maps[which].set(name,{unit:n,text});}
  }
  let calls=0,external=0;for(const[name,text]of defs)for(const line of text.split("\n")){
   const m=/\bcall\([^)]*\)\s+(\{.*\})$/.exec(line);if(!m)continue;const target=JSON.parse(m[1]).function;
   need(typeof target==="string"&&(defs.has(target)||imports.has(target)),"call resolves "+key+" "+name+" -> "+target);
   calls++;if(!defs.has(target))external++;
  }
  const exportMatch=/^exports\((.*)\)$/m.exec(raw);need(exportMatch,"whole exports");
  const exports=exportMatch[1]?exportMatch[1].split(","):[];
  need(new Set(exports).size===exports.length&&exports.every(x=>defs.has(x)),"exported local definitions "+key);
  const bodyLines=raw.split("\n").filter(l=>l.startsWith("  ")),instructions=bodyLines.filter(l=>l.includes(" = ")).length,blocks=(raw.match(/^block /gm)||[]).length;
  const terminators=bodyLines.filter(l=>!l.includes(" = "));
  need(terminators.length===blocks&&terminators.every(l=>/^  (ret|branch|jump)\b/.test(l)),"separate one control terminator per block");
  need(headers.length<=256&&instructions<=8192&&blocks<=2560,"original unit SSA operation and signature hard limits "+key);
  totals[which].calls+=calls;totals[which].external+=external;totals[which].exports.push(...exports);
  out.units.push({which,unit:n,pin:p,signatures:headers.length,definitions:defs.size,imports:imports.size,exports:exports.length,blocks,instructions,terminators:terminators.length,all_calls:calls,external_calls:external});
 }
 need(maps.old.size===maps.new.size,"same whole definition population across four units");
 const moves=[];
 for(const[name,before]of maps.old){const after=maps.new.get(name);need(after&&before.text===after.text,"complete function body and header unchanged "+name);const row={name,before_unit:before.unit,after_unit:after.unit,body:H.identity(before.text)};
 out.functions.push(row);if(before.unit!==after.unit)moves.push(row);}
 const want=new Map([["native_elu_fma64",15],["f64tanh3136_previous_avx512_word",19],["f64tanh3136_avx2_q0",27],["f64tanh3136_avx2_q1",27],["f64tanh3136_avx2_q2",27],["f64tanh3136_avx2_q3",27]]);
 need(moves.length===6&&moves.every(x=>want.get(x.name)===x.before_unit&&x.after_unit===61),"exact six whole-body moves");
 need(JSON.stringify(totals.old.exports.sort())===JSON.stringify(totals.new.exports.sort()),"same complete export set");
 need(totals.old.calls===totals.new.calls,"same complete call expressions");
 const reduction=totals.old.external-totals.new.external;need(reduction===870,"actual four-unit external reduction870");
 out.status="PASS_FINITE_FOUR_WHOLE_UNITS_AND_EXACT_SIX_BODY_RELOCATION";
 out.moves=moves;out.full_body_count=maps.old.size;out.totals={old:totals.old,new:totals.new,external_reduction:reduction};
 out.inferred_full_counts={main:{all_calls:input.baseline_main.all_calls,external_calls:input.baseline_main.external_calls-reduction},probe:{all_calls:input.baseline_probe.all_calls,external_calls:input.baseline_probe.external_calls-reduction},reason:"Moved definitions stay inside the four compared units. Other60 units contain none of the moved definitions, so unchanged outside callers remain external or local as before. Whole other60-unit identity requires the complete composer proof."};
 out.delimiter_rule="Function text includes the original header through end; only inter-function trailing blank-line separators normalize to one LF.";
 return out;
}