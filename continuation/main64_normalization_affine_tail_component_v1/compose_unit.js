function createAffineTailComposition(H) {
"use strict";
const HELPER = "capacity_f32_normalization_affine_tail_r46_v1";
const NAMES = ["layernorm", "batchnorm_eval"];
const DEAD = [
["block b13(v148:mutbuf)\n","block b13()\n"],
["block b21(v250:mutbuf)\n","block b21()\n"],
["block b26(v306:mutbuf)\n","block b26()\n"],
["  branch v122 b13(v106) b11(","  branch v122 b13() b11("],
["  branch v147 b13(v123) b14(","  branch v147 b13() b14("],
["  branch v249 b21(v227) b23(","  branch v249 b21() b23("],
["  branch v305 b26(v283) b28(","  branch v305 b26() b28("]
];
function compose(x) {
let checks=0;
function need(v,label){ checks++; if(!v) throw Error(label); }
function same(a,b,label){ need(JSON.stringify(a)===JSON.stringify(b),label); }
function ident(t){ return H.identity(t); }
function replace(t,a,b,label) {
need(a!=="" && a!==b,label+": real literal");
need(t.split(a).length===2,label+": unique before");
const out=t.replace(a,b);
need(out.split(b).length===2,label+": unique after");
need(out.replace(b,a)===t,label+": inverse");
return out;
}
function pairs(raw){
if(raw==="") return [];
return raw.split(",").map(s=>{const m=/^(\w+):(\w+)$/.exec(s); need(!!m,"typed parameter "+s); return [m[1],m[2]];});
}
function declaration(line){
const m=/^fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) (entry\((\w+)\)|external\(\))$/.exec(line);
need(!!m,"complete declaration");
return {name:m[1],params:pairs(m[2]),returns:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(",").sort():[],entry:m[6]||null,line};
}
function sig(d){return [d.params.map(p=>p[1]),d.returns,d.effects];}
function unit(raw){
need(raw.endsWith("end\n"),"whole unit final LF");
const lines=raw.split("\n");
need(lines[0]==="hia-asm.v1 hepta.hia.program.v8 scan3920v1_19","unit owner");
const em=/^exports\((.*)\)$/.exec(lines[1]);need(!!em,"unit exports");
const exports=em[1]?em[1].split(","):[];
const definitions={}, order=[], declarations={}, imports=[];
const re=/^fn (\w+)\([^\n]* entry\(\w+\)\n[\s\S]*?^end\n/gm;
let m,first=null,end=null;
while((m=re.exec(raw))){
if(first===null)first=m.index;else need(m.index===end,"contiguous full definitions");
need(!definitions[m[1]],"unique full definition");
definitions[m[1]]=m[0];order.push(m[1]);end=m.index+m[0].length;
declarations[m[1]]=declaration(m[0].split("\n")[0]);
}
need(first!==null && end===raw.length,"all function suffix bytes covered");
const prefix=raw.slice(0,first);
const prefixLines=prefix.split("\n");
need(prefixLines.pop()==="","prefix trailing LF");
need(prefixLines.slice(2).every(s=>/^fn \w+\([^\n]* external\(\)$/.test(s)),"all prefix lines are declarations");
for(const line of prefixLines.slice(2)){
const d=declaration(line);need(!declarations[d.name],"no import/definition collision");declarations[d.name]=d;imports.push(line+"\n");
}
same([...exports].sort(),[...order].sort(),"all definitions exported exactly");
need(new Set(exports).size===exports.length,"export uniqueness");
return {raw,definitions,order,declarations,imports,exports,exportLine:lines[1]+"\n",prefix};
}
function blocks(raw){
need(raw.endsWith("end\n"),"whole function final LF");
const header=raw.slice(0,raw.indexOf("\n"));
const d=declaration(header), order=[], map={};
const re=/^block (\w+)\(([^()]*)\)\n/gm;let m,all=[];
while((m=re.exec(raw)))all.push({name:m[1],params:pairs(m[2]),start:m.index,bodyStart:m.index+m[0].length});
need(all.length>0 && all[0].start===header.length+1,"header/block boundary");
all.forEach((z,i)=>{
need(!map[z.name],"unique block");
z.raw=raw.slice(z.start,i+1<all.length?all[i+1].start:raw.length-4);
z.lines=raw.slice(z.bodyStart,i+1<all.length?all[i+1].start:raw.length-4).split("\n");
need(z.lines.pop()==="","block trailing LF");order.push(z.name);map[z.name]=z;
});
need(map[d.entry]!==undefined,"entry exists");same(map[d.entry].params,d.params,"entry signature");
return {d,header,order,map};
}
function audit(raw,decls){
const p=blocks(raw);let assignments=0,calls=0,edges=0,terminators=0;
const callRows=[];
for(const name of p.order){
const b=p.map[name], values=new Map(b.params), used=new Set();
need(values.size===b.params.length,"unique block arguments");
function args(s){return s===""?[]:s.split(",");}
function types(a){return a.map(v=>{need(values.has(v),p.d.name+":"+name+" local value "+v);used.add(v);return values.get(v);});}
function edge(target,a){
need(!!p.map[target],"target exists");same(types(args(a)),p.map[target].params.map(z=>z[1]),"edge arity and types");edges++;
}
for(let i=0;i<b.lines.length;i++){
const line=b.lines[i];need(line.startsWith("  "),"instruction indentation");
let m=/^  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.+))?$/.exec(line);
if(m){
need(i<b.lines.length-1,"assignment before terminator");
need(!values.has(m[1]),"unique local SSA");const ts=types(args(m[4]));assignments++;
if(m[3]==="call"){
const a=JSON.parse(m[5]);need(Object.keys(a).length===1 && typeof a.function==="string","literal callee");
const cd=decls[a.function];need(!!cd,"callee declaration "+a.function);
same(ts,cd.params.map(z=>z[1]),"call argument types");same([m[2]],cd.returns,"call result type");
need(cd.effects.every(e=>p.d.effects.includes(e)),"call effects");
calls++;callRows.push({block:name,line,callee:a.function});
}else if(m[3]==="const"){
need(ts.length===0 && !!m[5],"constant syntax");
}else if(m[3].startsWith("compare.")){
need(m[2]==="bool" && ts.length===2 && ts[0]===ts[1],"comparison type");
}else{
need(m[3].startsWith("int.") && ts.length===2 && ts.every(t=>t===m[2]),"integer operation type");
}
values.set(m[1],m[2]);continue;
}
need(i===b.lines.length-1,"terminator is final");terminators++;
if((m=/^  jump (\w+)\(([^()]*)\)$/.exec(line)))edge(m[1],m[2]);
else if((m=/^  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)$/.exec(line))){
same(types([m[1]]),["bool"],"branch predicate");edge(m[2],m[3]);edge(m[4],m[5]);
}else if((m=/^  ret\(([^()]*)\)$/.exec(line)))same(types(args(m[1])),p.d.returns,"return type");
else need(false,"unknown terminator "+line);
}
need(b.lines.length>0,"nonempty block");
}
return {blocks:p.order.length,assignments,terminators,instructions:assignments+terminators,calls,edges,call_rows:callRows};
}
const before=unit(x.base_unit), original=JSON.parse(x.affine_inverse), bnD=JSON.parse(x.bn_derivation);
same(original.names,NAMES,"original names");need(original.helper===HELPER && original.whole_helper===x.helper,"complete original helper");
same(bnD.complete_literal_edits.map(z=>[z.before,z.after]),DEAD,"seven exact BN literals");
need(x.bn_before===x.affine_bn_before,"same original BN whole body");
const originals={layernorm:x.affine_ln_before,batchnorm_eval:x.affine_bn_before};
const affines={layernorm:x.affine_ln_after,batchnorm_eval:x.affine_bn_after};
const tails={}, composition={};
for(const name of NAMES){
const r=original.records[name];need(!!r,"original full inverse record");
need(r.whole_before===originals[name] && r.whole_after===affines[name],"original functions exact "+name);
need(r.whole_retained_prefix+r.whole_original_tail+"end\n"===originals[name],"whole original prefix+tail");
need(r.whole_retained_prefix+r.whole_new_tail+"end\n"===affines[name],"whole original affine prefix+tail");
need(r.whole_forward_reverse_exact===true,"original inverse field");
const old=blocks(originals[name]),after=blocks(affines[name]);
const isLayer=name==="layernorm";
const expectedCut=isLayer?"b20":"b28";
const expectedRemoved=isLayer?["b21","b23","b24","b26"]:["b29","b31","b32","b34"];
const marker=isLayer?'  v204:u64 = call(v187,v191) {"function":"constant_tensor"}\n':'  v341:u64 = call(v327,v333) {"function":"constant_tensor"}\n';
const expectedArgs=isLayer?["v187","v200","v203","v191","v189","v190","v193"]:["v327","v340","v338","v333","v331","v332","v335"];
const expectedPrefixCalls=isLayer?["reduce_axis","binary","binary","reduce_axis"]:["channel_view","channel_view","binary"];
need(r.cut===expectedCut && r.first_shared_operation+"\n"===marker,"fixed original transform cut/marker");
const markerAt=old.map[expectedCut].raw.indexOf(marker);
need(markerAt>=0 && old.map[expectedCut].raw.split(marker).length===2,"unique original shared first operation");
same(old.order.slice(old.order.indexOf(expectedCut)+1),expectedRemoved,"fixed removed tail blocks");
const prefixInBlock=old.map[expectedCut].raw.slice(0,markerAt);
same([...prefixInBlock.matchAll(/ = call\([^()\n]*\) \{"function":"([^"]+)"\}/g)].map(m=>m[1]),expectedPrefixCalls,"exact pre-cut call order");
const derivedPrefix=old.header+"\n"+old.order.slice(0,old.order.indexOf(expectedCut)).map(b=>old.map[b].raw).join("")+prefixInBlock;
const derivedSuffix='  normalization_shared_mode:u64 = const() {"value":'+(isLayer?0:1)+'}\n  normalization_shared_result:u64 = call('+expectedArgs.concat("normalization_shared_mode").join(",")+') {"function":"'+HELPER+'"}\n  ret(normalization_shared_result)\n';
need(r.whole_retained_prefix===derivedPrefix && r.whole_new_tail===derivedSuffix,"fixed original transform prefix/suffix reproduced");
need(derivedPrefix+derivedSuffix+"end\n"===affines[name],"fixed original transform result reproduced");
need(old.header===after.header,"public header unchanged");
need(old.order.includes(r.cut),"original cut exists");
const at=old.order.indexOf(r.cut);
same(old.order.slice(at),r.original_suffix_blocks,"exact old tail block order");
same(after.order,old.order.slice(0,at+1),"exact after block order");
for(const b of old.order.slice(0,at))need(old.map[b].raw===after.map[b].raw,"retained original block "+b);
tails[name]={before:r.whole_original_tail,after:r.whole_new_tail,prefix:r.whole_retained_prefix,cut:r.cut};
}
let dead=x.bn_before;for(const e of DEAD)dead=replace(dead,e[0],e[1],"original BN cleanup");
need(dead===x.bn_after,"complete published BN after");
need(before.definitions.batchnorm_eval===x.bn_after,"explicit base BN after");
need(before.definitions.layernorm===x.affine_ln_before,"explicit base LN before");
let affineThenDead=x.affine_bn_after;
for(const e of DEAD){
need(x.bn_before.indexOf(e[0])>=0 && x.bn_before.indexOf(e[0])+e[0].length<=tails.batchnorm_eval.prefix.length,"BN literal lies entirely in affine retained prefix");
affineThenDead=replace(affineThenDead,e[0],e[1],"affine then BN");
}
const deadThenAffine=replace(x.bn_after,tails.batchnorm_eval.before,tails.batchnorm_eval.after,"BN then affine");
need(deadThenAffine===affineThenDead,"both orders full bytes equal");
let inverseDead=affineThenDead;
for(const e of [...DEAD].reverse())inverseDead=replace(inverseDead,e[1],e[0],"inverse cleanup from affine");
need(inverseDead===x.affine_bn_after,"inverse cleanup gives original affine");
need(replace(deadThenAffine,tails.batchnorm_eval.after,tails.batchnorm_eval.before,"inverse affine from cleanup")===x.bn_after,"inverse affine gives published BN");
let bnReverse=x.bn_after;
for(const e of [...DEAD].reverse())bnReverse=replace(bnReverse,e[1],e[0],"inverse cleanup original");
need(bnReverse===x.bn_before,"full cleanup inverse");
composition.batchnorm_eval={original:ident(x.bn_before),dead_only:ident(x.bn_after),affine_only:ident(x.affine_bn_after),composed:ident(deadThenAffine),two_orders_complete_byte_equal:true,separate_full_inverses:true,seven_changes_entirely_before_affine_cut:true};
const graph=JSON.parse(x.fixed_graph);
need(graph.node_count===Object.keys(graph.nodes).length,"fixed complete graph identity structure");
const nameMatches=Object.entries(graph.nodes).filter(([id,v])=>v[0]===HELPER);
need(nameMatches.length===0,"new name absent from fixed complete parent declarations");
need(!before.declarations[HELPER] && !before.exports.includes(HELPER),"new name absent in complete latest unit");
const helperD=declaration(x.helper.split("\n")[0]);need(helperD.name===HELPER,"helper name");
const decls={...before.declarations,[HELPER]:helperD};
const ABI=JSON.parse(x.called_abi);
need(ABI.helper_header===helperD.line,"fixed helper header");
for(const n of new Set([...x.helper.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]))){
need(!!before.declarations[n] && !!ABI.calls[n],"existing helper callee");same(sig(before.declarations[n]),ABI.calls[n].signature,"fixed helper callee ABI "+n);
}
const auditRows={};
for(const [label,body] of Object.entries({ln_before:x.affine_ln_before,ln_after:x.affine_ln_after,bn_original:x.bn_before,bn_dead:x.bn_after,bn_affine:x.affine_bn_after,bn_composed:deadThenAffine,helper:x.helper}))auditRows[label]=audit(body,decls);
const exportAfter=before.exportLine.slice(0,-2)+","+HELPER+")\n";
const edits=[
{role:"exports",before:before.exportLine,after:exportAfter},
{role:"layernorm",before:before.definitions.layernorm,after:x.affine_ln_after},
{role:"batchnorm_eval",before:before.definitions.batchnorm_eval,after:deadThenAffine}
];
let afterRaw=x.base_unit;
for(const e of edits)afterRaw=replace(afterRaw,e.before,e.after,e.role+" full replacement");
need(afterRaw.endsWith("end\n") && !afterRaw.endsWith("\n\n"),"append directly after existing final LF");
afterRaw+=x.helper;
let reversed=afterRaw;
need(reversed.endsWith(x.helper),"full helper at final suffix");reversed=reversed.slice(0,-x.helper.length);
for(const e of [...edits].reverse())reversed=replace(reversed,e.after,e.before,"unit inverse "+e.role);
need(reversed===x.base_unit,"whole latest unit inverse");
const after=unit(afterRaw);
same(before.imports,after.imports,"all original imports exact");
same(after.exports,before.exports.concat(HELPER),"original export relative order");
same(after.order,before.order.concat(HELPER),"all definitions order");
const unchanged=before.order.filter(n=>!NAMES.includes(n));
for(const n of unchanged)need(before.definitions[n]===after.definitions[n],"other full function "+n);
for(const n of NAMES)need(before.declarations[n].line===after.declarations[n].line,"original full public declaration "+n);
const current=blocks(x.current_caller), historical=blocks(x.original_caller);
need(current.d.name==="softmin_protocol_previous_command" && current.header===historical.header,"caller ABI");
const callerRows=[];
for(const target of NAMES){
const find=p=>p.order.filter(b=>p.map[b].raw.includes('{"function":"'+target+'"}'));
const a=find(current),b=find(historical);need(a.length===1 && b.length===1,"one real caller per target");
need(current.map[a[0]].raw===historical.map[b[0]].raw,"complete target block equal "+target);
callerRows.push({target,current_block:a[0],historical_block:b[0],whole_block:current.map[a[0]].raw,current_caller:ident(x.current_caller),historical_caller:ident(x.original_caller),complete_block_equal:true,complete_caller_equal:x.current_caller===x.original_caller});
}
const limits=JSON.parse(x.source_input).original14_limits;need(Object.keys(limits).length===14,"original fourteen limits");
const count=t=>({source_bytes:ident(t).bytes,definitions:[...t.matchAll(/^fn \w+\([^\n]* entry\(/gm)].length,imports:[...t.matchAll(/^fn \w+\([^\n]* external\(/gm)].length,blocks:[...t.matchAll(/^block /gm)].length,instructions:[...t.matchAll(/^  /gm)].length,calls:[...t.matchAll(/ = call\(/g)].length});
const bc=count(x.base_unit),ac=count(afterRaw);
need(ac.definitions+ac.imports<=limits.functions,"local signature capacity");
need(ac.blocks<=limits.blocks && ac.instructions<=limits.instructions && ac.source_bytes<=limits.source_bytes,"unchanged local capacity limits");
return {status:"PASS_FINITE_AFFINE_DEAD_PARAMS_UNIT_COMPOSITION",checks,after_unit:afterRaw,after_batchnorm:deadThenAffine,edits,helper_append:x.helper,whole_unit_inverse_equal:true,composition,original_tail_records:tails,audit:auditRows,before_counts:bc,after_counts:ac,unchanged_function_names:unchanged,unchanged_imports:before.imports,export_before:before.exportLine,export_after:exportAfter,original14_limits:limits,fixed_graph_name_check:{parent:ident(x.fixed_graph),node_count:graph.node_count,matches:nameMatches},callers:callerRows,boundaries:{python_executed:false,old_capsule_or_closed_entry_executed:false,complete_current_scope_replayed:false,whole_SOURCE_runtime:null,whole_SOURCE_manifest:null,native_execution:false,qualification_transferred:false,old_full_caller_is_current:false,original_tail_effect_proof_not_reexecuted:true,active_SOURCE4397_unchanged:true}};
}
return {compose};
}
