function independentCommon3692Review(input,H) {
 const files=input.files, manifest=input.manifest, common=input.common;
 const need=(ok,m)=>{if(!ok)throw Error(m);};
 const pin=s=>H.pin(H.utf8(s));
 function split(raw){
  const positions=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];
  need(positions.length>0,"complete function capture");
  const out={};for(let i=0;i<positions.length;i++){
   const n=positions[i][1];need(!(n in out),"unique function "+n);
   out[n]=raw.slice(positions[i].index,positions[i+1]?.index??raw.length);
  }
  need(Object.values(out).join("")===raw,"no omitted capture bytes");return out;
 }
 const root="tools/current_runtime/combined_core3692_v5/source-package/";
 const fullRead=[];
 for(const [name,text] of Object.entries(files)){
  const record=manifest.files.find(r=>r.path===root+name),p=pin(text);
  need(record&&record.bytes===p.bytes&&record.sha256===p.sha256&&record.git_blob_sha===H.blob(H.utf8(text)),
       "complete immutable selected source "+name);
  fullRead.push({name,...p});
 }
 const lock=JSON.parse(files["source-lock.json"]),recipe=JSON.parse(files["composition.json"]);
 const commonRead=[];
 for(const [path,text] of Object.entries(common)){
  if(!path.startsWith("common-core3675/"))continue;
  const name="basis-core3675/"+path.slice("common-core3675/".length),p=pin(text),want=lock.files[name];
  const published=manifest.files.find(r=>r.path===root+name);
  need(want&&want.bytes===p.bytes&&want.sha256===p.sha256&&published&&
       published.bytes===p.bytes&&published.sha256===p.sha256&&published.git_blob_sha===H.blob(H.utf8(text)),
       "entire independently retained common input "+name);
  commonRead.push({name,...p});
 }
 need(commonRead.length===87,"all87 original common producer inputs");
 const old=split(files["mse-original.hepta"]),rep=split(files["mse-replace.hepta"]),add=split(files["mse-add.hepta"]);
 const changed=["command","gradient_direct","record_body","incoming_describe","partial_apply_node"];
 need(JSON.stringify(Object.keys(old))===JSON.stringify(changed)&&JSON.stringify(Object.keys(rep))===JSON.stringify(changed),
      "entire five captures");
 need(Object.keys(add).length===17&&JSON.stringify(Object.keys(add))===JSON.stringify(recipe.added_functions),
      "seventeen complete additions");
 for(const [n,b] of Object.entries(old))need(JSON.stringify(pin(b))===JSON.stringify(recipe.original_functions[n]),"old whole pin "+n);
 for(const [n,b] of Object.entries({...rep,...add}))need(JSON.stringify(pin(b))===JSON.stringify(recipe.successor_functions[n]),"new whole pin "+n);
 const aliases=[];
 for(const [n,a] of Object.entries(recipe.aliases)){
  const declaration="fn "+a+"(";need(add[a].split(declaration).length===2,"unique alias declaration");
  need(add[a].replace(declaration,"fn "+n+"(")===old[n],"entire inherited function inverse "+n);
  aliases.push({original:n,alias:a,old:pin(old[n]),derived:pin(add[a]),whole_file_inverse:true});
 }
 need(aliases.length===4,"four predecessor aliases");
 const e=recipe.record_body_edit;
 need(e.count===1&&old.record_body.split(e.before).length===2&&rep.record_body.split(e.after).length===2&&
      old.record_body.replace(e.before,e.after)===rep.record_body&&
      rep.record_body.replace(e.after,e.before)===old.record_body,"entire record body one-block two-way inverse");
 function block(body,name){
  const lines=body.split("\n"),at=lines.findIndex(s=>s.startsWith("block "+name+"("));
  need(at>=0,"real block "+name);let end=at+1;
  while(end<lines.length&&!lines[end].startsWith("block ")&&lines[end]!=="end")end++;
  return lines.slice(at+1,end).filter(Boolean);
 }
 function execute(lines,env){
  const value=n=>{need(n in env,"bound "+n);return env[n];};
  for(const line of lines){
   const s=line.trim();
   let m=s.match(/^([A-Za-z0-9_]+):(u64|bool) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?$/);
   if(m){
    const [,name,,op,args,attr]=m,vs=args?args.split(",").map(value):[];
    const a=attr?JSON.parse(attr):{};
    let v;
    if(op==="const")v=BigInt(a.value);
    else if(op==="compare.eq")v=vs[0]===vs[1];
    else if(op==="compare.ne")v=vs[0]!==vs[1];
    else if(op==="compare.ge")v=vs[0]>=vs[1];
    else if(op==="compare.le")v=vs[0]<=vs[1];
    else if(op==="bool.and")v=vs[0]&&vs[1];
    else if(op==="bool.or")v=vs[0]||vs[1];
    else if(op==="bit.or")v=vs[0]|vs[1];
    else if(op==="select")v=vs[0]?vs[1]:vs[2];
    else if(op==="call"){
     need(a.function==="mse3608_selected"&&vs.length===1,"only complete pure selector");
     const result=execute(block(add.mse3608_selected,"start"),{start_op:vs[0]});
     need(result.return!==undefined,"selector full return");v=result.return;
    } else throw Error("unsupported side effect "+op);
    env[name]=v;continue;
   }
   m=s.match(/^ret\(([^)]*)\)$/);if(m)return {return:value(m[1])};
   m=s.match(/^branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/);
   if(m){const yes=value(m[1]);return {target:yes?m[2]:m[4],args:(yes?m[3]:m[5]).split(",").map(value)};}
   throw Error("unconsumed pure instruction "+s);
  }
  throw Error("missing complete block terminator");
 }
 const boundary=[0n,3n,4n,63270n,63271n,63280n,63283n,1n<<64n],partitions=[];
 const same=(a,b)=>JSON.stringify(a,(_,x)=>typeof x==="bigint"?x.toString():x)===JSON.stringify(b,(_,x)=>typeof x==="bigint"?x.toString():x);
 let combinations=0;
 for(let i=0;i<boundary.length-1;i++){
  const low=boundary[i],high=boundary[i+1]-1n;
  const endpoints=[...new Set([low,high])];
  for(const tag of endpoints)for(const left of [0n,1n])for(const right of [0n,1n]){
   const selected=execute(block(add.mse3608_selected,"start"),{start_op:tag}).return;
   need(selected===((tag>=63280n&&tag<=63282n)?1n:0n),"exact complete selector domain");
   const args={v212:"state",v213:1n,v214:tag,v215:2n,v216:3n,v217:4n,v218:left,v219:right};
   const a=execute(block(old.record_body,"b23"),{...args}),b=execute(block(rep.record_body,"b23"),{...args});
   if(!selected)need(same(a,b),"all original tag/flag behaviors retained");
   else need(b.target==="b26"&&b.args[8]===(left|right)&&b.args[9]===(left|right)&&b.args[10]===0n,"MSE only Saved operands");
   combinations++;
  }
  partitions.push({first:low.toString(),last:high.toString(),selected_MSE:low>=63280n&&high<=63282n});
 }
 const deps=JSON.parse(files["basis-mse3619/basis-hooks/dependencies.json"]),depRows=[];
 for(const [name,row] of Object.entries(deps.functions)){
  const p=pin(row.body);need(row.body.startsWith("fn "+name+"(")&&p.bytes===row.bytes&&p.sha256===row.sha256,
                             "complete original dependency "+name);depRows.push({name,...p});
 }
 need(depRows.length===28,"all28 captured original contribution dependencies");
 need(add.mse3608_backward.split('{"function":"incoming_gadd_first"}').length===2&&
      add.mse3608_backward.split('{"function":"incoming_gadd_second"}').length===2,
      "both distinct explicit final backward edge calls");
 need(add.mse3608_previous_partial_apply_node.includes('{"value":63270}')&&
      add.mse3608_previous_partial_apply_node.includes('{"function":"classnll3410_backward"}'),
      "whole inherited N-D dispatch remains present");
 const composer=files["compose.py"];
 for(const text of [
  'all(old[n] == base[n] for n in changed)',
  'all(current[n] == body for n, body in old.items() if n not in CHANGED)',
  'len(dependencies) == 28 and all(current[n] == donor[n] for n in dependencies)',
  'len(inverses) == 15',
  'need(text.encode() == expected',
  '"native_softmax_backward_add_f32", "classweight3471_backward"',
  '"classnll3410_backward", "softmax_group", "softmax_forward_group", "back_softmax_group"',
  'numerical_tests_executed=False, numerical_qualification_transferred=False'
 ])need(composer.includes(text),"full source guard remains: "+text);
 return {
  schema:"heptatorch.common3692.independent-complete-wrapper-source-review.v1",
  status:"PASS_INDEPENDENT_WRAPPER_INVERSES_AND_INHERITED_ND_DISPATCH_REVIEW_ONLY",
  immutable_source_ref:"99fa9186649799fb9c75cc3a929d4bbf2754e72f",
  selected_complete_source_files:fullRead,all87_retained_common_inputs:commonRead,
  all22_capture_bodies_verified:true,complete_alias_inverses:aliases,complete_record_single_edit_inverse:true,
  original_record_selector_partitions:partitions,actual_source_block_interpretations:combinations,
  complete_dependency28_original_pins:depRows,
  dependency_capture_is_pre_hook3617:true,
  final_dependency_equality_must_use_reconstructed_final_MSE_donor:true,
  original_ND_kind63270_routes_preserved_by_whole_aliases:true,
  MSE_public_opcode:60121,MSE_graph_tags:[63280,63281,63282],
  full_3692_composer_executed:false,all_fifteen_full_source_inverses_executed_by_this_review:false,
  full_source_gate_pending:true,new_native_or_reference_execution:false,
  numerical_qualification_granted:false,private_fourteen_field_qualification_granted:false,
  primary_unavailable_for_complete_aggregate_reconstruction:true
 };
}
