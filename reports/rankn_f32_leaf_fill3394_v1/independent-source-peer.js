function independentlyReview3394LeafFillSource(subject,parent) {
 const id=new Function(subject.complete_identity_utility)().identity;
 const need=(ok,m)=>{if(!ok)throw Error("independent3394 source: "+m);};
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 function index(raw) {
  const header=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(header&& !/[^\x00-\x7f]/.test(raw),"full ASCII program header");
  const re=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n[\s\S]*?^end\n/gm;
  let cursor=header[0].length,m;const rows=[],map={};
  while((m=re.exec(raw))){need(m.index===cursor&&!Object.hasOwn(map,m[1]),"whole ordered unique function "+m[1]);const row={name:m[1],body:m[0],offset:m.index,abi:[m[2],m[3],m[4]],entry:m[5]};rows.push(row);map[row.name]=row;cursor=re.lastIndex;}
  need(cursor===raw.length,"exact whole source EOF");return {header:header[0],rows,map};
 }
 const parentId=id(parent);need(eq(parentId,subject.parent.identity),"exact3393 source identity");
 const old=index(parent);need(old.rows.length===3393,"old3393 count");
 const wrapperNames=["ranknf64prefix_previous_u1524_rankn_fill_lookup","ranknf64prefix_previous_u1524_rankn_fill_admit"];
 const oldTarget='{"function":"f64ranknfill3219_candidate"}',newTarget='{"function":"ranknf32fill3394_candidate"}';
 const stages=[];let current=parent;
 for(const name of wrapperNames){const before=old.map[name].body;need(before.split(oldTarget).length===2,"one old target "+name);const after=before.replace(oldTarget,newTarget);need(after===subject.complete_component.wrappers[name],"only callee changed "+name);need(current.split(before).length===2,"unique whole wrapper "+name);const offset=current.indexOf(before),prior=current;current=current.replace(before,after);need(current.replace(after,before)===prior,"whole global inverse "+name);need(current.slice(0,offset)+before+current.slice(offset+after.length)===prior,"whole coordinate inverse "+name);stages.push({name,offset,before,after});}
 const helper=subject.complete_component.helper;need(helper.startsWith("fn ranknf32fill3394_candidate(")&&helper.endsWith("end\n"),"whole new helper");need(current.endsWith("end\n")&&!current.includes("fn ranknf32fill3394_candidate("),"exact append boundary");stages.push({name:"ranknf32fill3394_candidate",offset:current.length,before:"",after:helper});current+=helper;
 const currentId=id(current);need(eq(currentId,subject.complete_report.source),"exact whole3394 source identity");
 const fresh=index(current);need(fresh.rows.length===3394&&fresh.header===old.header,"new count and unchanged program header");need(eq(fresh.rows.map(x=>x.name),[...old.rows.map(x=>x.name),"ranknf32fill3394_candidate"]),"all original function order");
 const unchanged=[];for(const row of old.rows){const now=fresh.map[row.name];need(eq(now.abi,row.abi)&&now.entry===row.entry,"unchanged original signature and entry "+row.name);if(!wrapperNames.includes(row.name)){need(now.body===row.body,"whole unchanged original body "+row.name);unchanged.push(row.name);}}
 need(unchanged.length===3391,"unchanged function count");
 let inverse=current;for(const s of [...stages].reverse()){need(inverse.slice(s.offset,s.offset+s.after.length)===s.after,"exact inverse range "+s.name);inverse=inverse.slice(0,s.offset)+s.before+inverse.slice(s.offset+s.after.length);}need(inverse===parent,"all complete coordinate inverse");
 inverse=current.slice(0,-helper.length);for(const s of [...stages.slice(0,2)].reverse())inverse=inverse.replace(s.after,s.before);need(inverse===parent,"all complete global inverse");
 const donor=old.map.stridedchain2414_incoming_valid.body;need(donor===subject.complete_component.donor,"full census donor identity");
 const censusStart="block start(start_s:mutbuf,start_node:u64)\n";const donorCensus=donor.slice(donor.indexOf(censusStart));const helperCensus=helper.slice(helper.indexOf(censusStart));
 const oldCompare="v9:bool = compare.eq(v7,v8)",newCompare="v9:bool = compare.eq(v7,v4)";
 need(donorCensus.split(oldCompare).length===2&&donorCensus.replace(oldCompare,newCompare)===helperCensus,"entire old census with only88==208 comparison");
 need(helperCensus.replace(newCompare,oldCompare)===donorCensus,"whole census inverse");
 const namesOf=body=>[...new Set([...body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))].sort();
 function closure(roots){const seen=new Set(),stack=[...roots];while(stack.length){const n=stack.pop();if(seen.has(n))continue;need(Object.hasOwn(fresh.map,n),"every complete dependency "+n);seen.add(n);stack.push(...namesOf(fresh.map[n].body));}return [...seen].sort();}
 const fullClosure=closure(["ranknf32fill3394_candidate"]);
 const f32Closure=closure(["ranknmmad3128_leaf","f64ranknfill3219_readonly_rankn_previous_valid","gradient_parent_count","graph_parent_at","dptr","getw"]);
 need(eq(fullClosure,Object.keys(subject.complete_helper_call_closure).sort()),"exact complete41 supplied closure");
 for(const n of fullClosure)need(fresh.map[n].body===subject.complete_helper_call_closure[n],"whole closure input "+n);
 need(fullClosure.length===41&&f32Closure.length===31,"full/new F32 closure census");
 need(eq(fullClosure,subject.complete_report.complete_helper_call_closure.map(x=>x.name))&&eq(f32Closure,subject.complete_report.complete_new_f32_path_callee_closure.map(x=>x.name)),"reported closure names");
 const readOnlyOps=new Set(["bit.and","bit.or","bool.and","bool.or","buffer.load","call","compare.eq","compare.ge","compare.gt","compare.le","compare.lt","compare.ne","const","int.add.wrap","int.cast","int.div.checked","int.mul.wrap","int.rem.checked","int.shl.checked","int.shr.checked","int.sub.wrap","select"]);
 const closureOps=fullClosure.map(name=>{const body=fresh.map[name].body,ops=[...new Set([...body.matchAll(/ = ([\w.]+)\(/g)].map(m=>m[1]))].sort();for(const op of ops)need(readOnlyOps.has(op),"read-only operation whitelist "+name+"."+op);for(const line of body.split("\n"))need(!line.startsWith("  ")||line.includes(" = ")||/^  (branch |jump |ret\()/.test(line),"every body operation accounted "+name);return {name,identity:id(body),operations:ops,calls:namesOf(body)};});
 need(!f32Closure.some(n=>/saved|fresh|snapshot/i.test(n)),"new F32 closure has no Saved or freshness callable");
 const oldF64=fresh.map.f64ranknfill3219_candidate.body;need(oldF64===old.map.f64ranknfill3219_candidate.body,"F64 candidate unchanged");
 need(helper.includes('fill_original:u64 = call(fill_s,fill_node) {"function":"f64ranknfill3219_candidate"}')&&helper.includes("branch fill_was_admitted fill_yes() fill_live(fill_s,fill_node)")&&helper.includes("block fill_yes()\n  fill_answer:u64 = const() {\"value\":1}\n  ret(fill_answer)"),"accepted old F64 returned before new F32 path");
 const requiredHelper=[
  "fill_high:bool = compare.gt(fill_rank,fill_four)","fill_f32:bool = compare.eq(fill_dtype_code,fill_zero)",
  "fill_selected:bool = bool.and(fill_high,fill_f32)","fill_leaf_value:u64 = call(fill_leaf_s,fill_leaf_node) {\"function\":\"ranknmmad3128_leaf\"}",
  "v9:bool = compare.eq(v7,v4)","v11:bool = compare.le(v4,v10)","v23:bool = compare.eq(v21,v22)","v28:bool = compare.eq(v26,v27)",
  'v30:u64 = call(parents_s,parents_index) {"function":"gradient_parent_count"}',
  'v33:u64 = call(edge_s,edge_index,edge_edge) {"function":"graph_parent_at"}',
  "v34:bool = compare.eq(v33,edge_node)","v37:u64 = select(v34,v35,v36)","v39:bool = compare.le(v38,edge_internal)",
  "v44:bool = compare.eq(done_internal,done_total)","v47:u64 = select(v44,v45,v46)"
 ];for(const literal of requiredHelper)need(helper.split(literal).length===2,"full helper predicate literal "+literal);
 const protects=["rng_command","owner69_f32_strided_view","rankn_command","rankngraph147_query_lookup","ranknshared147_query_lookup","u1524_rankn_fill_lookup","u1524_rankn_fill_admit","f64ranknfill3219_candidate","u1524_rankn_fill_tensor","u1524_rankn_fill_address","version_can_bump","bump_version","typed_store"];
 const protectedBodies=Object.fromEntries(protects.map(n=>[n,fresh.map[n].body]));
 for(const n of protects)need(protectedBodies[n]===old.map[n].body,"protected original writer/admission "+n);
 const fill=fresh.map.u1524_rankn_fill_tensor.body;
 for(const literal of ['v69:bool = compare.eq(v62,v68)','v90:bool = compare.ne(v88,v89)','v105:u64 = const() {"value":5}','v108:u64 = call(v98,v99,v107) {"function":"version_can_bump"}','v156:u64 = call(v175,v181,v179,v177) {"function":"typed_store"}','v159:u64 = call(v147,v148) {"function":"bump_version"}'])need(fill.includes(literal),"unchanged actual fill guard/writer "+literal);
 const d=subject.complete_typed_reviewer_derivation;need(d.complete_derived===subject.complete_typed_reviewer&&eq(id(d.complete_original),d.original)&&eq(id(d.complete_derived),d.derived),"complete reviewer identities");need(d.complete_original.split(d.before).length===2&&d.complete_original.indexOf(d.before)===d.offset,"reviewer one original literal");need(d.complete_original.replace(d.before,d.after)===d.complete_derived,"complete reviewer forward");need(d.complete_derived.split(d.after).length===2&&d.complete_derived.replace(d.after,d.before)===d.complete_original,"complete reviewer global inverse");need(d.complete_derived.slice(0,d.offset)+d.before+d.complete_derived.slice(d.offset+d.after.length)===d.complete_original,"complete reviewer coordinate inverse");
 const signature=Object.fromEntries(fresh.rows.map(r=>[r.name,[r.abi[0]?r.abi[0].split(",").map(x=>x.split(":")[1]):[],r.abi[1]?r.abi[1].split(","):[],r.abi[2]?r.abi[2].split(",").sort():[]]]));
 const typed=new Function("return ("+subject.complete_typed_reviewer+");")();const positive=[...Object.values(subject.complete_component.wrappers),helper].map(raw=>typed(raw,signature));need(eq(positive,subject.complete_report.complete_typed_reports),"all complete actual typed reports");
 return {schema:"heptatorch.current3394.independent-source-peer.v1",status:"SOURCE_HIA_PASS_TYPED_SCOPE_REQUIRES_U64_CLOSURE",parent:parentId,source:currentId,functions:3394,changed:wrapperNames,added:["ranknf32fill3394_candidate"],unchanged_functions:unchanged.length,all_original_ABIs_and_entries_unchanged:true,all_original_function_order_unchanged:true,whole_global_inverse:true,whole_coordinate_inverse:true,complete_original_census_with_only88_equals208:true,whole_closure:closureOps,new_F32_closure_names:f32Closure,new_F32_closure_read_only:true,new_F32_closure_has_no_Saved_freshness_dependency:true,F64_original_candidate_preserved:true,complete_protected_bodies:protectedBodies,typed_positive:positive,reviewer_whole_inverse:true,typed_scope_finding:{old_added_branch_allows:["u8","u16","u32","u64","usize"],required_added_branch:["u64"],HIA_body_change_required:false},scope:{only_hosted_JS_source_review:true,HIA_executed:false,VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,finite_mutation_or_backward_results_not_reexecuted:true,complete_source_report_reproduction_is_not_runtime_qualification:true}};
}
