function observeLegacyVariableParentBoundary(input){
"use strict";
const {raw,boundary,tokens,live_roles,baselines,table_baselines,gradient_baselines,work_baselines,plan,identity,captureTensor,observeEmptyOwner}=input;
const need=(v,m)=>{if(!v)throw Error("normal cat/stack boundary "+boundary.label+": "+m);},B=139264,TAG=1n<<63n,MASK=TAG-1n;
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,v=>v.toString(16).padStart(2,"0")).join("");
const before=identity(raw),q=at=>{at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"whole u64 extent");let x=0n;for(let i=7;i>=0;i--)x=x*256n+BigInt(raw[at+i]);return x;};
const words=(at,n)=>Array.from({length:n},(_,i)=>q(Number(at)+8*i));
need(q(64)===3616483195992888392n&&q(B)===3616476577615795272n&&q(B+8)===2n,"unchanged original Owner ABI");
const slots=Number(q(B+16)),pool=Number(q(B+24)),base=B+144+552*slots,end=q(8);
need(slots>=4&&slots<=65536&&base+pool===raw.length&&end>0n&&end<=65536n,"original complete Owner layout");
function row(kind,token,live=true){
 token=BigInt(token);const slot=Number(token&0xffffffn);
 need((token>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"typed token slot");
 const at=B+128+((kind-1)*slots+slot-1)*64,v=words(at,8),isLive=v[0]===token>>32n&&v[1]===1n;
 if(live)need(isLive,"exact live row generation");
 return{token:String(token),offset:at,complete_words:v.map(String),original_generation_still_live:isLive};
}
function descriptor(node){
 node=BigInt(node);need(node>0n&&node<end,"actual descriptor index");
 const page=q(4096+8*Number(node>>8n));need((page&TAG)!==0n,"logical page pointer");
 const at=base+Number(page&MASK)+672*Number(node&255n),d=words(at,84);
 return{node:String(node),offset:at,words:d};
}
function storage(token){
 const r=row(2,token),v=r.complete_words.map(BigInt),at=base+Number(v[2]);
 need(v[3]<=v[4]&&v[5]>0n&&v[7]===0n&&at>=base&&at+Number(v[4])<=raw.length,"complete live storage bounds");
 return{...r,physical_offset:at,complete_bytes_hex:hex(raw.slice(at,at+Number(v[3])))};
}
function count(word){const v=BigInt(word),low=v&4294967295n;if(v===0n||v===1n)return v;need(v>>32n===1n&&low>=2n,"original canonical public-reference count");return low;}
const census={};
for(let kind=1;kind<=8;kind++){
 const live=[];
 for(let slot=1;slot<=slots;slot++){
  const at=B+128+((kind-1)*slots+slot-1)*64,v=words(at,8);
  need(v[1]===0n||v[1]===1n,"all original table liveness domains");
  if(v[1]===1n){need(v[0]>0n&&v[0]<=4294967295n,"all live table generation domains");const token=(v[0]<<32n)|(BigInt(kind)<<24n)|BigInt(slot);live.push({slot,token:String(token),offset:at,complete_words:v.map(String)});}
 }
 census[String(kind)]=live;
}
const descriptors=[];
for(let node=1n;node<end;node++){
 const n=descriptor(node),d=n.words;need(d[38]===0n||d[38]===1n,"all initialized descriptor liveness domains");
 need(d[52]===0n,"all original descriptor416 audit markers restored after public commands");
 descriptors.push({node:String(node),offset:n.offset,complete_words:d.map(String)});
}
const referenceConservation={all_live_Tensor_captures:{},Storage_referrers:{},Version_referrers:{}};
const addReference=(groups,token,who)=>(groups[String(token)]??=[]).push(who);
const sameKeys=(a,b)=>eq(Object.keys(a).sort(),Object.keys(b).sort());
const liveRows=Object.fromEntries(Object.entries(census).map(([kind,rows])=>[kind,Object.fromEntries(rows.map(r=>[r.token,r]))]));
for(const kind of [4,5,7,8])need(census[String(kind)].length===0,"this normal fixture has no extra Saved/lease/RNG/optimizer reference owners");
for(const record of descriptors){
 const d=record.complete_words.map(BigInt);if(d[38]!==1n)continue;
 const token=String(d[24]),tr=liveRows["1"][token];
 need(tr&&tr.complete_words[6]===record.node,"all live descriptors reverse-bound to exact Tensor rows");
 const c=captureTensor(raw,token);
 need(c.node===record.node&&eq(c.complete_descriptor_words,record.complete_words),"complete current live descriptor/Tensor/Storage/Version source binding");
 need(!referenceConservation.all_live_Tensor_captures[token],"one complete descriptor per live Tensor row");
 referenceConservation.all_live_Tensor_captures[token]=c;
 addReference(referenceConservation.Storage_referrers,d[27],{kind:1,token,node:record.node,offset_bytes:String(d[29])});
 addReference(referenceConservation.Version_referrers,d[28],{kind:1,token,node:record.node});
}
need(sameKeys(referenceConservation.all_live_Tensor_captures,liveRows["1"]),"all live Tensor rows have exactly one complete descriptor");
for(const h of census["6"]){
 const hw=h.complete_words.map(BigInt);
 need(hw[3]<=1n&&hw[4]<=3n&&(hw[3]!==1n||hw[4]===0n)&&hw.slice(5).every(x=>x===0n),"all ordinary Hold role words follow original so_audit_records");
 row(2,hw[2]);
 addReference(referenceConservation.Storage_referrers,hw[2],{kind:6,token:h.token});
}
need(sameKeys(referenceConservation.Storage_referrers,liveRows["2"]),"all Storage rows are reverse-accounted by every live Tensor and Hold");
need(sameKeys(referenceConservation.Version_referrers,liveRows["3"]),"all Version rows are reverse-accounted by every live Tensor");
for(const [token,referrers]of Object.entries(referenceConservation.Storage_referrers)){
 const sw=liveRows["2"][token].complete_words.map(BigInt);
 need(sw[5]===BigInt(referrers.length)&&sw[6]===1n&&sw[7]===0n,"exact whole Storage reference/owner counters from original all-row census "+token);
 storage(token);
}
for(const [token,referrers]of Object.entries(referenceConservation.Version_referrers)){
 const vw=liveRows["3"][token].complete_words.map(BigInt);
 need(vw[3]===BigInt(referrers.length)&&vw.slice(4).every(x=>x===0n),"exact whole Version reference counters and metadata from original all-row census "+token);
}
function content(c){
 const storageWords=c.complete_storage_row.slice(),versionWords=c.complete_Version_row.slice();
 storageWords[5]="INDEPENDENT_ALL_LIVE_ROW_REFERENCE_CENSUS";
 versionWords[3]="INDEPENDENT_ALL_LIVE_ROW_REFERENCE_CENSUS";
 return{dtype:c.dtype,shape:c.shape,strides:c.strides,offset_bytes:c.offset_bytes,requires_grad:c.requires_grad,complete_tensor_row:c.complete_tensor_row,complete_storage_row:storageWords,complete_Version_row:versionWords,physical_hex:c.physical_hex,logical_hex:c.logical_hex};
}
const tensors={},tables={},bindings={},retired={},requirements=boundary.requirements;
for(const role of live_roles){
 const c=captureTensor(raw,tokens[role]),d=c.complete_descriptor_words.map(BigInt);
 need(c.dtype===0&&c.rank<=4&&count(d[25])===1n&&c.complete_tensor_row[7]==="0","normal public owning inline F32 tensor with one reference");
 need(d[35]===0n&&d[36]===0n&&d[37]===0n,"this exact normal cat/stack fixture has no ordinary Saved rows");
 tensors[role]=c;
 if(baselines[role])need(eq(content(c),content(baselines[role])),"whole Tensor/Storage/Version/data unchanged for "+role);
}

const workRecords={};
const completedBackwards=plan.events.filter(e=>e.index<=boundary.after_event&&e.ordinary_original57);
for(const role of ["a","b","cat","stack"]){
 if(!tensors[role])continue;
 const c=tensors[role],d=c.complete_descriptor_words.map(BigInt),first=baselines[role];
 need(first&&first.node===c.node,"original full public creation capture for work ownership "+role);
 const visitedEpoch=role==="a"||role==="b"?completedBackwards.length:completedBackwards.findIndex(e=>e.words[1]==="$"+"{"+role+"}")+1;
 const saved=work_baselines[role];
 if(visitedEpoch===0){
  need(d[20]===BigInt(first.complete_descriptor_words[20])&&d[32]===BigInt(first.complete_descriptor_words[32])&&d[20]>0n&&d[32]>0n&&d[21]===0n,"unvisited original work pointer/Hold and traversal epoch stay exact "+role);
  const hold=row(6,d[32]),hw=hold.complete_words.map(BigInt),s=storage(hw[2]),sw=s.complete_words.map(BigInt);
  need(eq(hw.slice(3).map(String),["1","0","0","0","0"])&&d[20]===TAG+sw[2]&&sw[3]===d[1]*4n,"entire original work Hold/Storage span "+role);
  const original={role,node:c.node,incarnation:c.complete_descriptor_words[40],pointer:String(d[20]),hold_token:String(d[32]),complete_Hold:hold,storage_token:String(hw[2]),complete_Storage:s};
  if(saved)need(eq(saved,original),"all unvisited original work allocation bytes and generations unchanged "+role);
  workRecords[role]={visited_epoch:"0",original_baseline:original,current_work_pointer:String(d[20]),current_work_hold:String(d[32]),original_hold_retired:false};
 }else{
  need(saved&&saved.node===c.node&&saved.incarnation===c.complete_descriptor_words[40],"full earlier unvisited work allocation witness "+role);
  need(d[21]===BigInt(visitedEpoch)&&[20,32,60,67,68,69,70,71].every(i=>d[i]===0n),"visited ordinary57 work pointer/Hold and all incoming_drop_cache fields exactly cleared "+role);
  const hold=row(6,saved.hold_token,false),srow=row(2,saved.storage_token,false);
  need(!hold.original_generation_still_live,"visited work original Hold generation retired "+role);
  let liveStorage=null,remainingReferrers=[];
  if(srow.original_generation_still_live){
   liveStorage=storage(saved.storage_token);remainingReferrers=referenceConservation.Storage_referrers[saved.storage_token]||[];
   need(remainingReferrers.length>0&&remainingReferrers.every(x=>x.kind===1),"retired work Storage survives only through complete live Tensor owners "+role);
   for(let i=0;i<8;i++)if(i!==5)need(liveStorage.complete_words[i]===saved.complete_Storage.complete_words[i],"entire retained work Storage metadata except independently conserved refs "+role+" word "+i);
   for(const ref of remainingReferrers){const tensor=referenceConservation.all_live_Tensor_captures[ref.token];need(tensor&&tensor.requires_grad==="0"&&tensor.complete_descriptor_words[5]==="0","original work Storage adoption is a complete plain gradient Tensor "+role);}
  }else need(!referenceConservation.Storage_referrers[saved.storage_token],"retired work Storage generation has no current referrers "+role);
  workRecords[role]={visited_epoch:String(visitedEpoch),original_baseline:saved,current_work_pointer:"0",current_work_hold:"0",original_hold_retired:true,current_original_Hold_row:hold,current_original_Storage_row:srow,complete_live_adopted_Storage:liveStorage,complete_remaining_Storage_referrers:remainingReferrers};
 }
}
for(const role of ["a","b"]){
 if(!tensors[role])continue;
 const c=tensors[role],d=c.complete_descriptor_words.map(BigInt),prior=baselines[role];
 need(d[5]===0n&&d[4]===1n&&d[8]===BigInt(c.node)&&d[50]===0n,"original required owning leaf family "+role);
 if(prior){
  const mutable=new Set([11,20,21,26,32,45,48,49]);
  for(let i=0;i<84;i++)if(!mutable.has(i))need(c.complete_descriptor_words[i]===prior.complete_descriptor_words[i],"entire stable leaf descriptor "+role+" word "+i);
 }
 if(requirements.input_private_parent_refs)need(d[26]===BigInt(requirements.input_private_parent_refs[role]),"per-occurrence private incoming reference count "+role);
 if(requirements.input_captured_leaf_edges)need(d[11]===BigInt(requirements.input_captured_leaf_edges[role]),"per-occurrence captured required-leaf edge count "+role);
 if(requirements.input_epoch===0)need(d[21]===0n,"initial leaf traversal epoch");
 if(requirements.input_epoch?.positive||requirements.input_epoch_still_positive)need(d[21]>0n&&d[21]<=q(24),"normal post-backward traversal epoch within original global epoch");
 if(requirements.input_epoch?.increments_per_original_backward===1)need(d[21]===(boundary.label.endsWith(":cat")?1n:2n),"separate original backwards increment leaf epoch once");
 if(requirements.input_binding==="absent")need(d[45]===0n&&d[48]===0n&&d[49]===0n,"complete cleared leaf gradient binding "+role);
 if(requirements.input_binding==="active"){
  need(d[45]===1n&&d[48]>0n&&d[49]>0n,"all active leaf binding fields "+role);
  const g=descriptor(d[48]),gd=g.words,gs=storage(gd[27]),gv=row(3,gd[28]);
  need(gd[38]===1n&&gd[30]===1n&&gd[40]===d[49]&&gd[4]===0n&&gd[5]===0n&&gd[72]===0n,"entire gradient binding node/incarnation/type "+role);
  need(gd[50]===1n&&gd[26]===1n,"one private leaf gradient reference, including total private references "+role);
  need(gd[0]===1n&&gd[1]===2n&&gd[12]===2n&&gd[16]===1n,"exact ordinary leaf gradient shape and strides "+role);
  const sw=gs.complete_words.map(BigInt),gradientCapture=referenceConservation.all_live_Tensor_captures[String(gd[24])];
  need(gradientCapture&&gradientCapture.node===String(d[48])&&eq(gradientCapture.complete_descriptor_words,gd.map(String)),"complete gradient descriptor equals its original full capture "+role);
  need(gd[2]===TAG+sw[2]+gd[29]&&gd[29]%4n===0n&&gd[29]+8n<=sw[3]&&gv.complete_words[3]!=="0","complete original gradient slice Storage/Version binding "+role);
  const phase=boundary.label.endsWith(":cat")?"cat":"stack",expected=plan.reference.gradients[phase][role];
  need(gradientCapture.logical_hex===expected.logical_hex&&gradientCapture.physical_hex===gs.complete_bytes_hex,"all independently predicted active gradient logical F32 bits and whole shared Storage bytes "+role);
  const publicCount=count(gd[25]),tensorRow=gd[24]===0n?null:row(1,gd[24]);
  need(publicCount<=1n&&(publicCount===0n||tensorRow!==null),"canonical optional publication of bound gradient");
  bindings[role]={owner_node:c.node,owner_incarnation:c.complete_descriptor_words[40],gradient_node:String(d[48]),gradient_incarnation:String(d[49]),complete_gradient_descriptor_words:gd.map(String),complete_gradient_Storage:gs,complete_gradient_Version:gv,complete_gradient_Tensor:tensorRow,complete_gradient_capture:gradientCapture,public_count:String(publicCount),expected_complete_logical_hex:expected.logical_hex};
 }
}
const liveTableNames=["cat","stack"].filter(n=>live_roles.includes(n));
for(const name of liveTableNames){
 const c=tensors[name],d=c.complete_descriptor_words.map(BigInt),wanted=name==="cat"?37n:38n;
 need(d[5]===wanted&&d[4]===1n&&d[22]===0n&&d[23]>0n&&d[33]>0n,"original cat/stack descriptor and parent table "+name);
 const hold=row(6,d[33]),hw=hold.complete_words.map(BigInt),s=storage(hw[2]),sw=s.complete_words.map(BigInt);
 need(eq(hw.slice(3).map(String),["1","0","0","0","0"])&&sw[3]===56n&&sw[5]===1n&&sw[6]===1n&&d[23]===TAG+sw[2],"exact original unique parent-table Hold/Storage span "+name);
 const a=BigInt(tensors.a.node),b=BigInt(tensors.b.node),want=[3n,a,1n,b,1n,a,1n],actual=words(s.physical_offset,7);
 need(eq(actual.map(String),want.map(String)),"all seven original parent-table words including duplicate parent and captured flags "+name);
 const value={root_node:c.node,root_handle:c.handle,root_incarnation:c.complete_descriptor_words[40],internal_operation:String(wanted),logical_pointer:String(d[23]),hold_token:String(d[33]),complete_Hold:hold,storage_token:String(hw[2]),complete_Storage:s,complete_table_words:actual.map(String)};
 if(table_baselines[name])need(eq(value,table_baselines[name]),"entire table allocation/generation/bytes unchanged while root lives "+name);
 tables[name]=value;
 for(const tensor of Object.values(tensors))need(String(hw[2])!==tensor.complete_descriptor_words[27],"parent table independent of public tensor data Storage "+name);
}
if(tables.cat&&tables.stack)need(tables.cat.hold_token!==tables.stack.hold_token&&tables.cat.storage_token!==tables.stack.storage_token,"both whole parent tables have distinct Hold/Storage objects");

for(const role of requirements.retired_table_roles||[]){
 const old=table_baselines[role];need(old,"complete earlier live table witness exists "+role);
 const hold=row(6,old.hold_token,false),s=row(2,old.storage_token,false),n=descriptor(old.root_node);
 need(!hold.original_generation_still_live&&!s.original_generation_still_live&&n.words[38]===0n,"original table Hold/Storage generations and owner node retired "+role);
 retired[role]={original:old,current_Hold_row:hold,current_Storage_row:s,current_root_descriptor_words:n.words.map(String)};
}
for(const [role,prior]of Object.entries(gradient_baselines)){
 if(!tensors[role])continue;
 const now=tensors[role],d=now.complete_descriptor_words.map(BigInt);
 need(eq(content(now),content(prior)),"whole held gradient data and Tensor/Storage/Version survive clear/other backward "+role);
 for(let i=0;i<84;i++)if(i!==26&&i!==50)need(now.complete_descriptor_words[i]===prior.complete_descriptor_words[i],"entire stable held gradient descriptor "+role+" word "+i);
 const cycle=role.startsWith("cat_")?"cat":"stack";
 const clearEvent=plan.events.find(e=>e.label==="clear:"+cycle+":"+role.slice(role.lastIndexOf("_")+1));
 need(clearEvent,"planned original clear corresponding to each held gradient");
 if(boundary.after_event>=clearEvent.index)need(d[26]===0n&&d[50]===0n,"cleared gradient private counts zero while one public reference keeps it live "+role);
}
let emptyOwner=null;
if(requirements.original_empty_owner_predicate){
 need(live_roles.length===0,"all ten acquired public references released");
 emptyOwner=observeEmptyOwner(raw,[]);
 need(descriptors.every(x=>x.complete_words[38]==="0"),"no live join/leaf/gradient/seed descriptor remains");
}
need(q(0)===0n&&eq(identity(raw),before),"complete boundary reader leaves all Owner bytes and original error unchanged");
return{label:boundary.label,after_event:boundary.after_event,complete_state:before,requirements,slots,pool,descriptor_end:String(end),global_traversal_epoch:String(q(24)),tensors,table_records:tables,active_gradient_bindings:bindings,retired_table_records:retired,complete_eight_live_kind_tables:census,complete_descriptor_census:descriptors,complete_reference_conservation:referenceConservation,complete_original_work_lifecycle:workRecords,complete_original_empty_Owner:emptyOwner,scope:"Read-only complete original Owner observations for one fixed normal cat/stack fixture. Both parent tables are preserved per node. All live Tensor/Hold Storage and Tensor Version references are independently conserved; gradient data uses original offset/strided capture. No matmul Saved/freed-marker or zero-history assumptions.",HIA_VM_invoked_by_reader:false,Owner_modified_by_reader:false};
}
