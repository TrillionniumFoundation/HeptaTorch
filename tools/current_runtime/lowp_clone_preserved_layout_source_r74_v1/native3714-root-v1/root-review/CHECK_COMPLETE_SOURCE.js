function(){
const C=eval(load("source:codec:raw")),canon=eval("("+load("r70:canonical-JSON-function")+")"),replay=eval("("+load("r71:replay-full-inverse-function")+")"),need=(v,m)=>{if(!v)throw Error(m);},eq=(a,b)=>canon(a)===canon(b),pin=s=>C.pin(C.bytes(s)),pair=p=>({bytes:p.bytes,sha256:p.sha256}),norm=p=>({...pair(p),git_blob_sha:p.git_blob_sha??p.sha});
const j=JSON.parse(load("r74:clone-source-inverse").raw),r=j.complete_runtime_unit_relation,p=JSON.parse(load("r74:clone-patch").raw),op=JSON.parse(load("r74:n2c2f-profile").raw),np=JSON.parse(load("r74:clone-profile").raw),g=JSON.parse(load("r74:clone-source-report").raw),oc=JSON.parse(load("r74:n2c2f-census-v2").raw),nc=j.complete64_census;
need(eq(r.patch,p)&&eq(norm(r.patch_pin),norm(load("r74:clone-patch").pin)),"actual patch");
for(const x of [j.profile,j.ENTRY,j.client_tensor,r.manifest,...Object.values(r.units)])need(eq(pin(x.complete_before),norm(x.before))&&eq(pin(x.complete_after),norm(x.after)),"complete whole inverse identity");
need(j.profile.complete_before===load("r74:n2c2f-profile").raw&&j.profile.complete_after===load("r74:clone-profile").raw&&j.ENTRY.complete_before===load("r74:n2c2f-entry").raw,"actual complete PROFILE and ENTRY");
replay(j.ENTRY.complete_before,[{before:"EXPECTED_PROFILE = "+JSON.stringify(pair(j.profile.before)),after:"EXPECTED_PROFILE = "+JSON.stringify(pair(j.profile.after)),count:1}],j.ENTRY.complete_after);
for(const k of ["original14_limits","original_supervised_gate","original_tool_calls","toolchain","builder","stack_inspector"])need(eq(op[k],np[k]),"original policy "+k);
const files=(x,pp)=>({...x.files,[x.builder.path]:x.builder,[x.stack_inspector.path]:x.stack_inspector,"PROFILE.json":pp}),a=files(op,j.profile.before),b=files(np,j.profile.after);
need(Object.keys(a).length===113&&Object.keys(b).length===113&&j.all113.length===113&&new Set(j.all113.map(x=>x.path)).size===113,"all113");
const changed=[];for(const x of j.all113){need(a[x.path]&&b[x.path]&&eq(pair(x.before),pair(a[x.path]))&&eq(pair(x.after),pair(b[x.path])),"actual complete member "+x.path);need(x.unchanged===eq(x.before,x.after),"change flag");if(!x.unchanged)changed.push(x.path);}
need(eq(changed.slice().sort(),["PROFILE.json",r.manifest.path,"source82/tools/current_runtime/source/runtime.hepta",...Object.keys(r.units)].sort()),"only5 declared changes");
const modified=new Map(p.changed.map(x=>[x.name,x])),added=new Map(p.added.map(x=>[x.name,x]));need(modified.size===2&&added.size===4,"two original plus four private");
for(const x of p.added){need(eq(pin(x.source_before),x.source_pin)&&eq(pin(x.text),x.pin),"full helper identity");replay(x.source_before,x.edits,x.text);need(x.source_before.split("\n")[0].replace("fn "+x.source_function+"(","fn "+x.name+"(")===x.text.split("\n")[0],"private complete ABI");}
for(const x of p.changed){need(eq(pin(x.before),x.before_pin)&&eq(pin(x.after),x.after_pin),"changed full body");replay(x.before,x.edits,x.after);need(x.before.split("\n")[0]===x.after.split("\n")[0],"old ABI");}

const defs=s=>new Map([...s.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
const count=s=>{const d=defs(s);return{functions:d.size,blocks:(s.match(/^block /gm)||[]).length,instructions:(s.match(/^  (?:[A-Za-z0-9_]+:[^\n]*|_) = /gm)||[]).length,declarations:(s.match(/^fn /gm)||[]).length,imported_calls:[...s.matchAll(/= call\([^\n]*\) \{"function":"([^"]+)"\}/g)].filter(m=>!d.has(m[1])).length};};
const delta={functions:0,blocks:0,instructions:0,imported_calls:0},unitReports=[];let maxNames=0;
for(const[path,u]of Object.entries(r.units)){
 const tail=p.added.filter(x=>u.appended_helpers.includes(x.name)).map(x=>x.text).join("");need(u.complete_after.endsWith(tail),"whole helper append");
 replay(u.complete_before,u.edits,tail.length?u.complete_after.slice(0,-tail.length):u.complete_after);
 const before=count(u.complete_before),after=count(u.complete_after),o=oc.units.find(x=>x.name===u.name),n=nc.units.find(x=>x.unit===u.name);
 need(o&&n&&eq(norm(o.content),norm(u.before))&&eq(norm(n.source),norm(u.after)),"actual unit sources");
 need(eq(before,{functions:o.functions,blocks:o.blocks,instructions:o.instructions,declarations:o.declarations,imported_calls:o.imported_call_instructions}),"all old counts "+u.name);
 need(eq(after,{functions:n.definitions,blocks:n.blocks,instructions:n.instructions,declarations:n.declarations,imported_calls:n.imported_call_sites}),"all new counts "+u.name);
 need(after.declarations===u.declarations&&after.declarations<=256,"original declaration bound");
 const od=defs(u.complete_before),nd=defs(u.complete_after);need(nd.size===od.size+u.appended_helpers.length,"exact full function population");
 for(const[name,body]of od)need(nd.get(name)===(modified.get(name)?.after??body),"complete original function "+name);
 for(const[name,body]of nd){if(!od.has(name))need(added.has(name)&&added.get(name).text===body,"exact new function "+name);need(!body.split("\n").slice(1,-1).some(x=>x.trim()===""),"no empty body line");const names=new Set([...body.matchAll(/\b([A-Za-z_][A-Za-z0-9_]*):(?:u64|i64|f64|f32|bool|mutbuf|buf)\b/g)].map(m=>m[1]));need(names.size<=2048,"original names bound");maxNames=Math.max(maxNames,names.size);}
 for(const k of Object.keys(delta))delta[k]+=after[k]-before[k];unitReports.push({path,before:u.before,after:u.after,old_counts:before,new_counts:after,appended:u.appended_helpers});
}
need(eq(delta,{functions:4,blocks:97,instructions:900,imported_calls:143}),"complete independent delta");
need(eq(np.source_counts,{functions:4754,blocks:46086,instructions:219439,units_planned:64})&&eq(np.source_counts,g.source_counts),"core counts");
need(nc.units.length===64&&nc.total_unit_definitions===4784&&nc.total_imported_call_sites===28333,"full64 counts");
for(const n of nc.units){const o=oc.units.find(x=>x.name===n.unit);need(o,"all old named units");if(!unitReports.some(x=>x.path.endsWith("/"+n.unit+".hepta")))need(eq(norm(n.source),norm(o.content))&&n.definitions===o.functions&&n.blocks===o.blocks&&n.instructions===o.instructions&&n.declarations===o.declarations&&n.imported_call_sites===o.imported_call_instructions,"complete unchanged other62");}
need(r.all4750_original_functions.length===4750&&new Set(r.all4750_original_functions.map(x=>x.name)).size===4750,"all4750 original records");
for(const f of r.all4750_original_functions){need(f.ABI_unchanged,"old ABI");const x=modified.get(f.name);if(x)need(!f.body_unchanged&&eq(f.before,x.before_pin)&&eq(f.after,x.after_pin),"two declared changed records");else need(f.body_unchanged&&eq(f.before,f.after),"all4748 unchanged content records");}

const om=JSON.parse(r.manifest.complete_before),nm=JSON.parse(r.manifest.complete_after);need(om.units.length===64&&nm.units.length===64,"complete manifest");
for(let i=0;i<64;i++){const x=om.units[i],y=nm.units[i],u=r.units["source82/tools/current_runtime/source/"+y.path];need(x.name===y.name&&x.path===y.path,"manifest order");if(u)need(x.sha256===u.before.sha256&&y.sha256===u.after.sha256,"manifest changed unit");else need(eq(x,y),"unchanged manifest unit");}
const e=j.client_tensor.exact_original_clone_edit;replay(j.client_tensor.complete_before,[{before:e.before,after:e.after,count:1}],j.client_tensor.complete_after);
need(e.before.replace("metadata = self._memory_format_metadata()","metadata = self._memory_format_metadata(allow_low_precision=True)")===e.after,"one24-byte explicit clone client edit");
need(j.client16.length===16&&new Set(j.client16.map(x=>x.path)).size===16,"client16 complete");for(const x of j.client16){if(x.path==="heptatorch/_tensor.py")need(eq(x.before,j.client_tensor.before)&&eq(x.after,j.client_tensor.after)&&!x.unchanged,"complete changed client");else need(x.unchanged&&eq(x.before,x.after),"other15 modules unchanged");}
need(g.status==="PASS_COMPLETE113_AND_ORIGINAL64_SOURCE_ONLY"&&g.all64_value_names_maximum===2044&&g.all64_blank_lines===0&&!g.native_tools_executed&&!g.HIA_VM_executed&&!g.Torch_executed,"actual SOURCE-only result");
need(om.runtime.sha256==="2c2f451fcd15485dd50b4901c1df7014a202476f10076e160bc5bb7233dbca89"&&nm.runtime.sha256==="3714fba5baf62e1364aa3f96a20d4e151e06e2384958ec12075adcf52337f9e2","actual parent/candidate source");
const ci=JSON.parse(load("r74:controller-inverse").raw),controller=load("r74:controller").raw;
need(ci.parent.complete_text===load("r74:n2c2f-native-controller").raw&&ci.candidate.complete_text===controller&&eq(pin(ci.parent.complete_text),norm(ci.parent))&&eq(pin(controller),norm(ci.candidate)),"exact whole native controller chain");
need(replay(ci.parent.complete_text,ci.edits,controller)===9,"all9 complete controller identity substitutions");
return{schema:"heptatorch.root.clone3714-complete-source-review.v1",status:"PASS_COMPLETE113_TWO_UNIT_INVERSES_4750_ORIGINAL_RELATIONS_AND_PRIVATE_CLONE_SCOPE",inverse:load("r74:clone-source-inverse").pin,patch:load("r74:clone-patch").pin,parent:om.runtime.sha256,runtime:nm.runtime.sha256,profile:load("r74:clone-profile").pin,source_report:load("r74:clone-source-report").pin,source_counts:np.source_counts,unit_definitions:4784,imported_calls:28333,changed_package_members:changed,units:unitReports,independent_delta:delta,original_functions:4750,unchanged_original_functions:4748,private_helpers:p.added.map(x=>({name:x.name,origin:x.source_function,content:x.pin,complete_forward_reverse:true})),changed_unit_unique_name_upper_bound:maxNames,original2048_limit_preserved:true,all64_maximum_unique_names:2044,all_original14_unchanged:true,client16_only_explicit_clone_guard_changed:true,controller:load("r74:controller").pin,controller_inverse:load("r74:controller-inverse").pin,whole9_controller_identity_edits:true,scope:p.scope,native_application_qualification:false,full_target_qualification:false};
}
