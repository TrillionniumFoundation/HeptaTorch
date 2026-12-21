function createTensor188BoundedCaptureV2(U,UTF8,Git,J,C){
"use strict";
const schema="heptatorch.public.tensor3908.bounded-capture.v2";
const bounds=Object.freeze({object_bytes:675000,whole_git_bytes:33554432,unique_string_bytes:268435456,large_string_threshold:4096,maximum_events:4096,maximum_nodes:262144,maximum_entries:1048576,maximum_objects:65536,rows_per_page:2048,string_characters_per_part:65536,binary_bytes_per_part:49152,maximum_page_depth:8});
const objects=new Map(),verifiedTexts=new Map(),byObjectText=new Map(),roots=new Map(),attempts=[];
const need=(v,m)=>{if(!v)throw Error("Tensor188 bounded capture v2: "+m);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=bounds.whole_git_bytes&&/^[0-9a-f]{64}$/.test(p.sha256),"bounded complete immutable pin");return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function rawId(raw){need(typeof raw==="string","whole original text");const bytes=UTF8.encode(raw);need(bytes.length<=bounds.whole_git_bytes,"unchanged whole Git bound before hashing");return{blob_sha:Git.gitBlob(bytes),...U.identity(bytes)};}
function stringify(v){return JSON.stringify(v).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";}
function add(value,dependencies=[]){
 const raw=stringify(value);need(raw.length<=bounds.object_bytes,"one complete new capture object at most675000 ASCII bytes");
 const p=rawId(raw),old=objects.get(p.blob_sha);
 if(old){need(old.raw===raw&&eq(old.dependencies,dependencies.map(pin)),"same immutable graph object and dependency order");return p;}
 need(objects.size<bounds.maximum_objects,"bounded capture object registry");
 const row={pin:p,raw,dependencies:dependencies.map(pin),remote_readback:null,pending_storage:null,complete_publication:null};objects.set(p.blob_sha,row);byObjectText.set(raw,p);return p;
}
function rememberVerified(raw,expected,evidence){
 const p=pin(expected);need(eq(rawId(raw),p),"positive entire immutable text verification before any reference");
 need(evidence&&typeof evidence==="object"&&evidence.complete_remote_readback_verified===true,"explicit positive whole remote readback evidence");
 const old=verifiedTexts.get(raw);need(!old||eq(old.pin,p),"one immutable identity for exact complete text");
 const value={pin:p,evidence:JSON.parse(stringify(evidence))};verifiedTexts.set(raw,value);
 const object=objects.get(p.blob_sha);if(object){need(object.raw===raw,"exact generated object readback");object.remote_readback=value.evidence;}
 return p;
}
function writeRows(kind,rows){
 need(Array.isArray(rows)&&rows.length<=bounds.maximum_entries,"complete bounded record sequence");
 const children=[],rowLengths=rows.map(row=>stringify(row).length-1);
 for(let start=0;start<rows.length||start===0;){
  const values=[];let contentLength=0;
  while(start+values.length<rows.length&&values.length<bounds.rows_per_page){
   const nextCount=values.length+1,nextLength=contentLength+rowLengths[start+values.length]+(values.length===0?0:1);
   const wholeLength=stringify({schema:schema+".rows",kind,start,count:nextCount,rows:[]}).length+nextLength;
   if(wholeLength>bounds.object_bytes){need(values.length>0,"one complete field row fits original small-object bound");break;}
   contentLength=nextLength;values.push(rows[start+values.length]);
  }
  const p=add({schema:schema+".rows",kind,start,count:values.length,rows:values});children.push({start,count:values.length,pin:p});
  if(rows.length===0)break;need(values.length>0,"positive exact record interval");start+=values.length;
 }
 let level=0,list=children;
 while(list.length>1){
  need(++level<=bounds.maximum_page_depth,"bounded sequence index depth");const next=[];
  for(let i=0;i<list.length;i+=bounds.rows_per_page){const batch=list.slice(i,i+bounds.rows_per_page),start=batch[0].start,count=batch.reduce((n,r)=>n+r.count,0),p=add({schema:schema+".index",kind,start,count,children:batch},batch.map(r=>r.pin));next.push({start,count,pin:p});}
  list=next;
 }
 return{kind,count:rows.length,root:list[0].pin,depth:level};
}
function countBytes(text){let n=0;for(const c of text){const q=c.codePointAt(0);n+=q<128?1:q<2048?2:q<65536?3:4;need(n<=bounds.unique_string_bytes,"one original string exceeds unchanged268MiB bound");}return n;}
function localClosure(pins){
 const rows=[],seen=new Set(),active=new Set();
 function visit(expected){const p=pin(expected);if(seen.has(p.blob_sha))return;need(!active.has(p.blob_sha),"capture dependency graph acyclic");active.add(p.blob_sha);const r=objects.get(p.blob_sha);if(r){need(eq(r.pin,p),"exact local dependency identity");for(const d of r.dependencies)visit(d);rows.push(r);}else need([...verifiedTexts.values()].some(v=>eq(v.pin,p)),"whole verified external text remains resolvable");active.delete(p.blob_sha);seen.add(p.blob_sha);}
 for(const p of pins)visit(p);return rows;
}
function capture(value,label){
 need(typeof label==="string"&&label.length>0&&label.length<=256,"explicit bounded capture label");need(attempts.length<bounds.maximum_events,"unchanged4096 capture event bound");
 const attempt={ordinal:attempts.length,label,complete_original_value:value,returned:false,throw_present:false,complete_original_throw:undefined,result:null,original_logical_whole_identity_generated:false};attempts.push(attempt);
 try{
const rootIntrinsicErrorStack=Object.getOwnPropertyDescriptor(new Error("Root intrinsic Error.stack descriptor"),"stack"),rootAccessorReads=[],rootAccessorThrows=new Map();
function rootReadIntrinsicStack(value,path,descriptor){const formatting=Object.getOwnPropertyDescriptor(Error,"prepareStackTrace");need(!formatting||(Object.hasOwn(formatting,"value")&&formatting.value===undefined),"custom Error stack formatter refused before intrinsic read");const row={ordinal:rootAccessorReads.length,path:path.slice(),exact_intrinsic_getter:true,exact_intrinsic_setter:true,complete_descriptor:{kind:"accessor",enumerable:descriptor.enumerable,configurable:descriptor.configurable,get_source:rootFunctionSource(descriptor.get),set_source:rootFunctionSource(descriptor.set)},attempted:true,returned:false,thrown:false,complete_original_return:undefined,original_throw_present:false,original_throw_type:null};rootAccessorReads.push(row);try{const result=Reflect.apply(rootIntrinsicErrorStack.get,value,[]);row.returned=true;row.complete_original_return=result;return result;}catch(e){row.thrown=true;row.original_throw_present=true;row.original_throw_type=e===null?"null":typeof e;rootAccessorThrows.set(row.ordinal,e);throw e;}}
function rootDescriptor(object,key){if(object===null||(typeof object!=="object"&&typeof object!=="function"))return null;let current=object,depth=0;const seen=new Set();while(current!==null){if(seen.has(current))throw Error("Root descriptor prototype cycle");seen.add(current);const descriptor=Object.getOwnPropertyDescriptor(current,key);if(descriptor)return{descriptor,prototype_depth:depth};current=Object.getPrototypeOf(current);depth++;}return null;}
function rootFunctionSource(fn){return typeof fn==="function"?Function.prototype.toString.call(fn):null;}
function rootDescriptorSummary(object,key){const found=rootDescriptor(object,key);if(!found)return{found:false,kind:null,prototype_depth:null};const d=found.descriptor,data=Object.hasOwn(d,"value");return{found:true,kind:data?"data":"accessor",prototype_depth:found.prototype_depth,enumerable:d.enumerable,configurable:d.configurable,writable:data?d.writable:null,data_type:data?(d.value===null?"null":typeof d.value):null,get_source:rootFunctionSource(d.get),set_source:rootFunctionSource(d.set),accessor_read:false};}
function rootDataField(object,key){const found=rootDescriptor(object,key);return found&&Object.hasOwn(found.descriptor,"value")?found.descriptor.value:undefined;}
function rootDescriptorDescription(e){const r={value_type:e===null?"null":typeof e,complete_descriptor_summaries:{},intrinsic_stack_read_ordinal:null};for(const k of ["name","message","stack"]){const summary=rootDescriptorSummary(e,k);r.complete_descriptor_summaries[k]=summary;const value=summary.kind==="data"?rootDataField(e,k):undefined;r[k]=typeof value==="string"?value:null;}return r;}
function describe(e){return rootDescriptorDescription(e);}
function rootIsIntrinsicStack(value,key,d){return value instanceof Error&&key==="stack"&&d&&rootIntrinsicErrorStack&&!Object.hasOwn(d,"value")&&!Object.hasOwn(rootIntrinsicErrorStack,"value")&&typeof rootIntrinsicErrorStack.get==="function"&&d.get===rootIntrinsicErrorStack.get&&d.set===rootIntrinsicErrorStack.set&&d.enumerable===rootIntrinsicErrorStack.enumerable&&d.configurable===rootIntrinsicErrorStack.configurable;}
function rootPrototypeName(value){const ctor=rootDescriptor(Object.getPrototypeOf(value),"constructor");need(!ctor||Object.hasOwn(ctor.descriptor,"value"),"no Error prototype constructor accessor");if(!ctor)return null;const named=rootDescriptor(ctor.descriptor.value,"name");need(!named||Object.hasOwn(named.descriptor,"value"),"no Error constructor name accessor");return named&&typeof named.descriptor.value==="string"?named.descriptor.value:null;}
function rootPreflightError(value,keys){for(const key of keys){const d=Object.getOwnPropertyDescriptor(value,key);need(d&&(Object.hasOwn(d,"value")||rootIsIntrinsicStack(value,key,d)),"Error own accessor refused before any intrinsic read");}for(const key of ["name","message"]){const found=rootDescriptor(value,key);need(!found||Object.hasOwn(found.descriptor,"value"),"Error formatting accessor refused before intrinsic read");if(found){const v=found.descriptor.value;need(v===null||(typeof v!=="object"&&typeof v!=="function"),"Error formatting object coercion refused before intrinsic read");}}return rootPrototypeName(value);}


  const seen=new Map(),queue=[],nodes=[],allProperties=[],textRows=[],textParts=[],binaryRows=[],binaryParts=[],externalRows=[],textIndex=new Map(),externalIndex=new Map(),nodePaths=[],localDependencies=[],dependencySet=new Set();
  let entries=0,uniqueStringBytes=0;
  function dependency(p){p=pin(p);if(!dependencySet.has(p.blob_sha)){dependencySet.add(p.blob_sha);localDependencies.push(p);}}
  function charge(s){const bytes=countBytes(s);need(uniqueStringBytes+bytes<=bounds.unique_string_bytes,"unchanged268MiB unique original string bound");uniqueStringBytes+=bytes;const index={ordinal:textRows.length,bytes};textIndex.set(s,index);textRows.push(null);return index;}
  function textToken(s){
   need(typeof s==="string","text token");
   const local=byObjectText.get(s),verified=verifiedTexts.get(s);
   if(s.length<bounds.large_string_threshold&&!local&&!verified)return{type:"text-inline",value:s};
   const prior=textIndex.get(s);if(prior)return{type:"text",index:prior.ordinal};
   const counted=charge(s);
   if(local||verified){
    const p=local??verified.pin;dependency(p);
    let ext=externalIndex.get(p.blob_sha);
    if(ext===undefined){ext=externalRows.length;externalIndex.set(p.blob_sha,ext);externalRows.push({index:ext,pin:p,source:local?"COMPLETE_LOCAL_CAPTURE_OBJECT":"COMPLETE_REMOTE_VERIFIED_TEXT",remote_readback:verified?.evidence??objects.get(p.blob_sha)?.remote_readback??null});}
    textRows[counted.ordinal]={index:counted.ordinal,kind:"immutable",characters:s.length,utf8_bytes:counted.bytes,external:ext};
   }else{
    const start=textParts.length;let at=0;
    do{const end=Math.min(s.length,at+bounds.string_characters_per_part),part=s.slice(at,end);
     textParts.push({text:counted.ordinal,index:textParts.length-start,character_start:at,character_end_exclusive:end,complete_text:part});at=end;
    }while(at<s.length);
    textRows[counted.ordinal]={index:counted.ordinal,kind:"parts",characters:s.length,utf8_bytes:counted.bytes,piece_start:start,piece_count:textParts.length-start};
   }
   return{type:"text",index:counted.ordinal};
  }
  function bits(n){const bytes=new Uint8Array(8),d=new DataView(bytes.buffer);d.setFloat64(0,n,false);return Array.from(bytes,b=>b.toString(16).padStart(2,"0")).join("");}
  function token(v,path){
   if(v===null)return{type:"null"};
   if(v===undefined)return{type:"undefined"};
   if(typeof v==="boolean")return{type:"boolean",value:v};
   if(typeof v==="string")return textToken(v);
   if(typeof v==="bigint")return{type:"bigint",decimal:textToken(v.toString())};
   if(typeof v==="number")return Number.isSafeInteger(v)&&!Object.is(v,-0)?{type:"integer",value:v}:{type:"binary64",bits:bits(v)};
   need(typeof v==="object","original functions and symbols remain refused");
   if(seen.has(v))return{type:"node",index:seen.get(v)};
   need(queue.length<bounds.maximum_nodes,"bounded original graph nodes");const index=queue.length;seen.set(v,index);queue.push(v);nodePaths.push(path);return{type:"node",index};
  }
  function drain(){
   for(let index=nodes.length;index<queue.length;index++){
    const v=queue[index],path=nodePaths[index];need(Object.getOwnPropertySymbols(v).length===0,"original own symbol fields refused");
    if(v instanceof Uint8Array){
     const binaryKeys=Object.getOwnPropertyNames(v);
     need(Object.getPrototypeOf(v)===Uint8Array.prototype&&binaryKeys.length===v.length&&binaryKeys.every((k,i)=>k===String(i)),"plain original Uint8Array with no unrepresented extra fields");
     need(v.length<=bounds.unique_string_bytes,"bounded complete original binary value");
     const first=binaryParts.length;for(let start=0;start<v.length||start===0;start+=bounds.binary_bytes_per_part){
      const end=Math.min(v.length,start+bounds.binary_bytes_per_part),bytes=v.slice(start,end),encoded=C.encodeBase64(bytes);
      binaryParts.push({binary:binaryRows.length,index:binaryParts.length-first,start,end,complete_canonical_base64:encoded});if(v.length===0)break;
     }
     const b={index:binaryRows.length,node:index,bytes:v.length,piece_start:first,piece_count:binaryParts.length-first};binaryRows.push(b);nodes.push({index,kind:"binary",binary:b.index});continue;
    }
    const isError=v instanceof Error,isArray=Array.isArray(v);
    need(isError||isArray||Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null,"original plain value, array, bytes or Error only");
    const keys=Object.getOwnPropertyNames(v);if(isArray){need(Object.getPrototypeOf(v)===Array.prototype,"original plain array prototype");need(keys.length===v.length+1&&keys[keys.length-1]==="length"&&keys.slice(0,-1).every((k,i)=>k===String(i)),"original dense array only");}
    let error=null;
    if(isError){const prototypeName=rootPreflightError(v,keys);error={prototype_name:prototypeName,description:describe(v),complete_own_property_descriptors:keys.map(k=>{const d=Object.getOwnPropertyDescriptor(v,k);return{key:k,kind:Object.hasOwn(d,"value")?"data":"accessor",enumerable:d.enumerable,configurable:d.configurable,writable:d.writable??null,get_source:rootFunctionSource(d.get),set_source:rootFunctionSource(d.set)};})};}
    const properties=[];
    for(const key of keys){
     const d=Object.getOwnPropertyDescriptor(v,key),intrinsic=isError&&rootIsIntrinsicStack(v,key,d);
     need(d&&(Object.hasOwn(d,"value")||intrinsic),"only original data properties or exact intrinsic Error.stack accessor");
     const original=intrinsic?rootReadIntrinsicStack(v,path.concat(key),d):d.value;
     if(intrinsic){need(typeof original==="string"||original===undefined,"intrinsic Error.stack string or undefined");const observed=rootAccessorReads[rootAccessorReads.length-1];error.description.stack=typeof original==="string"?original:null;error.description.intrinsic_stack_read_ordinal=observed.ordinal;error.description.complete_descriptor_summaries.stack.accessor_read=true;}
     need(++entries<=bounds.maximum_entries,"bounded complete original field population");
     properties.push({key:textToken(key),value:token(original,path.concat(isArray&&key!=="length"?Number(key):key)),descriptor:{kind:intrinsic?"observed-intrinsic-Error-stack":"data",enumerable:d.enumerable,configurable:d.configurable,writable:intrinsic?null:d.writable}});
    }
    const section={start:allProperties.length,count:properties.length};allProperties.push(...properties);
    const errorToken=error===null?null:token(error,path.concat("$complete_error_metadata"));
    nodes.push({index,kind:isError?"error":isArray?"array":Object.getPrototypeOf(v)===null?"null-object":"object",array_length:isArray?v.length:null,properties:section,error_metadata:errorToken});
   }
  }
  const root=token(value,[]);drain();
  const intrinsicToken=token(rootAccessorReads,["$complete_intrinsic_stack_reads"]);drain();
  const sections={nodes:writeRows("nodes",nodes),properties:writeRows("properties",allProperties),texts:writeRows("texts",textRows),text_parts:writeRows("text_parts",textParts),binaries:writeRows("binaries",binaryRows),binary_parts:writeRows("binary_parts",binaryParts),external:writeRows("external",externalRows)};
  for(const s of Object.values(sections))dependency(s.root);
  need(rootAccessorThrows.size===0,"intrinsic stack throw leaves complete local original; no partial success");
  const closureRows=localClosure(localDependencies).map((r,i)=>({index:i,pin:r.pin}));
  const objectSection=writeRows("complete-local-object-closure",closureRows);dependency(objectSection.root);
  const resultValue={schema,label,complete_root_value:root,complete_intrinsic_stack_reads:intrinsicToken,sections,complete_local_object_closure:objectSection,counts:{nodes:nodes.length,properties:entries,texts:textRows.length,text_parts:textParts.length,binaries:binaryRows.length,binary_parts:binaryParts.length,external:externalRows.length,unique_large_string_bytes:uniqueStringBytes},bounds,all_original_fields_and_order_bound:true,all_original_numeric_bits_bound:true,all_reference_and_cycle_targets_bound:true,old_complete_capture_identity:null,old_complete_capture_identity_was_generated:false,remote_persistence_claimed:false};
  const rootPin=add(resultValue,localDependencies),raw=objects.get(rootPin.blob_sha).raw;
  const result={schema:schema+".result",raw,pin:rootPin,complete_original_typed_capture:null,complete_capture_representation:{schema,root:rootPin,old_whole_identity_generated:false},logical_fields_and_EOF_complete:true,remote_persistence_claimed:false};
  roots.set(rootPin.blob_sha,result);attempt.result=result;attempt.returned=true;return result;
 }catch(e){attempt.throw_present=true;attempt.complete_original_throw=e;throw e;}
}

function closure(result){
 need(result&&eq(rawId(result.raw),pin(result.pin))&&roots.has(result.pin.blob_sha),"exact complete registered capture root");return localClosure([result.pin]).map(r=>({pin:r.pin,raw:r.raw,remote_readback:r.remote_readback}));
}
async function persist(result,directory,put,read){
 need(typeof directory==="string"&&directory.length>0&&typeof put==="function"&&typeof read==="function","explicit independent bounded storage interface");
 const rows=closure(result),published=[],verified=[],reuse=[];
 for(const row of rows){
  need(row.raw.length<=bounds.object_bytes,"physical object cap unchanged");
  const registered=objects.get(row.pin.blob_sha);
  if(registered.complete_publication!==null){
   need(registered.remote_readback?.complete_remote_readback_verified===true,"only whole readback plus complete publication can be reused");
   reuse.push({pin:row.pin,complete_publication:registered.complete_publication});verified.push(row.pin);continue;
  }
  if(registered.pending_storage!==null){
   need(registered.remote_readback?.complete_remote_readback_verified===true&&eq(pin(registered.pending_storage),row.pin),"pending whole positive readback remains in this exact required publication roster");
   published.push(registered.pending_storage);verified.push(row.pin);continue;
  }
  const path=directory+"/objects/"+row.pin.blob_sha+".json",receipt=await put(path,row.raw,row.pin);
  need(receipt&&eq(pin(receipt),row.pin),"whole publisher identity before any subsequent read");
  const returned=await read(row.pin,"bounded capture v2 complete readback");
  need(eq(rawId(returned),row.pin)&&returned===row.raw,"every complete capture object readback through EOF");
  rememberVerified(returned,row.pin,{complete_remote_readback_verified:true,path,source:"EXPLICIT_BOUNDED_CAPTURE_V2_READBACK"});
  const stored={path,...row.pin};registered.pending_storage=stored;published.push(stored);verified.push(row.pin);
 }
 const reconstructed=await restore(result,async p=>localRead(p));
 need(reconstructed.complete_logical_reconstruction===true&&eq(reconstructed.complete_root,pin(result.pin)),"whole graph restored from all exact readback texts and prior whole verified immutable references");
 return{schema:schema+".durable",root:pin(result.pin),complete_object_count:rows.length,complete_objects:verified,rows:published,complete_reused_published_objects:reuse,all_complete_objects_remote_readback:true,complete_logical_readback_reconstruction:{complete_root:reconstructed.complete_root,complete_logical_reconstruction:true,complete_verified_read_roster:reconstructed.complete_read_roster,reads_are_verified_capture_cache_not_new_remote_IO:true,old_complete_capture_identity:null},old_whole_identity_generated:false,publication_not_inferred_from_blob_readback:true};
}
function confirmPublication(durable,proof){
 need(durable&&durable.schema===schema+".durable"&&durable.all_complete_objects_remote_readback===true&&durable.complete_logical_readback_reconstruction?.complete_logical_reconstruction===true,"complete successful graph storage and logical readback");
 need(proof?.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&/^[0-9a-f]{40}$/.test(proof.commit)&&/^[0-9a-f]{40}$/.test(proof.tree)&&Array.isArray(proof.complete_roster),"explicit original publisher complete post-tree proof");
 const registeredRoot=roots.get(durable.root.blob_sha);need(registeredRoot&&eq(pin(registeredRoot.pin),pin(durable.root)),"known complete root for publication");
 const exact=closure(registeredRoot),exactPins=new Map(exact.map(r=>[r.pin.blob_sha,r.pin]));
 need(durable.complete_object_count===exact.length&&eq(exact.map(r=>r.pin),durable.complete_objects),"all complete local graph objects in original dependency order");
 const pathRows=new Map();for(const r of proof.complete_roster){need(typeof r.path==="string"&&!pathRows.has(r.path),"whole unique original publication path");pathRows.set(r.path,pin(r));}
 const covered=new Set(),pending=[];
 for(const r of durable.rows){
  const p=pin(r),registered=objects.get(p.blob_sha);
  need(!covered.has(p.blob_sha)&&eq(exactPins.get(p.blob_sha),p)&&registered&&registered.remote_readback?.complete_remote_readback_verified===true&&eq(pathRows.get(r.path),p),"every new graph path belongs to the exact complete publication");
  const previous=registered.complete_publication;
  need(previous===null?eq(registered.pending_storage,r):previous.commit===proof.commit&&previous.tree===proof.tree&&previous.path===r.path&&eq(previous.pin,p),"pending row or identical already-confirmed same transaction");
  covered.add(p.blob_sha);pending.push({registered,row:r,pin:p});
 }
 const reused=new Set();for(const r of durable.complete_reused_published_objects){
  const p=pin(r.pin),registered=objects.get(p.blob_sha);need(!reused.has(p.blob_sha)&&!covered.has(p.blob_sha)&&eq(exactPins.get(p.blob_sha),p)&&registered&&eq(registered.complete_publication,r.complete_publication),"all reused graph objects retain their complete prior publication");
  reused.add(p.blob_sha);
 }
 need(covered.size+reused.size===exact.length,"every graph object is covered by this or its exact preceding publication");
 for(const item of pending){item.registered.complete_publication={status:proof.status,commit:proof.commit,tree:proof.tree,path:item.row.path,pin:item.pin};item.registered.pending_storage=null;}
 let released=0;
 for(const a of attempts)if(a.returned&&a.result!==null&&!a.original_value_released_after_complete_publication&&objects.get(a.result.pin.blob_sha)?.complete_publication){
  a.complete_original_value=undefined;a.original_value_released_after_complete_publication=true;a.complete_durable_original_value={root:pin(a.result.pin),complete_publication:objects.get(a.result.pin.blob_sha).complete_publication};released++;
 }
 return{schema:schema+".publication-confirmed",root:pin(durable.root),complete_publication:{commit:proof.commit,tree:proof.tree},all_local_graph_objects_committed:true,original_values_released_only_after_complete_readback_and_commit:released,old_complete_capture_identity:null};
}
function localRead(expected){
 const p=pin(expected),o=objects.get(p.blob_sha);if(o){need(eq(o.pin,p),"whole local capture identity");return o.raw;}
 const matches=[...verifiedTexts].filter(([,v])=>eq(v.pin,p));need(matches.length===1,"one entire verified immutable text");return matches[0][0];
}
async function restore(result,readRaw){
 need(result&&typeof readRaw==="function"&&eq(rawId(result.raw),pin(result.pin)),"complete bounded root before independent restoration");
 const reads=[],readPins=new Map(),jsonCache=new Map(),activePages=new Set();
 function keys(value,expected,label){need(value&&typeof value==="object"&&!Array.isArray(value)&&Object.keys(value).sort().join(",")===expected.slice().sort().join(","),"exact "+label+" fields");}
 async function read(p,object){
  p=pin(p);if(object)need(p.bytes<=bounds.object_bytes,"all graph objects fit675000 unchanged");let raw=await readRaw(p);
  need(typeof raw==="string"&&eq(rawId(raw),p),"whole immutable body length/SHA/Git and EOF");
  const prior=readPins.get(p.blob_sha);need(!prior||eq(prior,p),"one immutable pin on every use");readPins.set(p.blob_sha,p);reads.push(p);
  return raw;
 }
 async function json(p){
  p=pin(p);need(p.bytes<=bounds.object_bytes,"all cached graph objects fit675000 unchanged");
  if(jsonCache.has(p.blob_sha)){need(readPins.has(p.blob_sha)&&eq(readPins.get(p.blob_sha),p),"complete exact cached graph pin on every use");return jsonCache.get(p.blob_sha);}
  const raw=await read(p,true),parsed=J(raw);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved&&parsed.stats.exact_unsafe_integer_tokens===0&&parsed.stats.exact_nonfinite_number_tokens===0,"complete canonical safe graph JSON");
  const v=parsed.value;need(stringify(v)===raw,"whole graph canonical representation");jsonCache.set(p.blob_sha,v);return v;
 }
 async function rows(section,kind){
  keys(section,["kind","count","root","depth"],"sequence");need(section.kind===kind&&Number.isSafeInteger(section.count)&&section.count>=0&&section.count<=bounds.maximum_entries&&Number.isSafeInteger(section.depth)&&section.depth>=0&&section.depth<=bounds.maximum_page_depth,"complete sequence kind/count/depth");
  async function walk(p,start,count,depth){
   need(!activePages.has(p.blob_sha),"acyclic sequence page index");activePages.add(p.blob_sha);
   try{
    const v=await json(p);need(v.kind===kind&&v.start===start&&v.count===count,"entire ordered sequence interval");
    if(depth===0){
     keys(v,["schema","kind","start","count","rows"],"leaf page");need(v.schema===schema+".rows"&&Array.isArray(v.rows)&&v.rows.length===count&&count<=bounds.rows_per_page,"complete leaf rows");return v.rows;
    }
    keys(v,["schema","kind","start","count","children"],"index page");need(v.schema===schema+".index"&&Array.isArray(v.children)&&v.children.length>=1&&v.children.length<=bounds.rows_per_page,"complete index children");
    const out=[];let at=start;
    for(const child of v.children){keys(child,["start","count","pin"],"child");need(child.start===at&&Number.isSafeInteger(child.count)&&child.count>0,"contiguous positive child interval");out.push(...await walk(child.pin,at,child.count,depth-1));at+=child.count;}
    need(at===start+count&&out.length===count,"complete indexed rows through EOF");return out;
   }finally{activePages.delete(p.blob_sha);}
  }
  return walk(section.root,0,section.count,section.depth);
 }
 const root=await json(result.pin);
 keys(root,["schema","label","complete_root_value","complete_intrinsic_stack_reads","sections","complete_local_object_closure","counts","bounds","all_original_fields_and_order_bound","all_original_numeric_bits_bound","all_reference_and_cycle_targets_bound","old_complete_capture_identity","old_complete_capture_identity_was_generated","remote_persistence_claimed"],"root");
 need(root.schema===schema&&eq(root.bounds,bounds)&&root.old_complete_capture_identity===null&&root.old_complete_capture_identity_was_generated===false&&root.remote_persistence_claimed===false,"exact new format, original caps, no fabricated old id or persistence");
 for(const k of ["all_original_fields_and_order_bound","all_original_numeric_bits_bound","all_reference_and_cycle_targets_bound"])need(root[k]===true,"complete field claim "+k);
 keys(root.sections,["nodes","properties","texts","text_parts","binaries","binary_parts","external"],"root sections");
 const nodeRows=await rows(root.sections.nodes,"nodes"),allProperties=await rows(root.sections.properties,"properties"),textRows=await rows(root.sections.texts,"texts"),textParts=await rows(root.sections.text_parts,"text_parts"),binaryRows=await rows(root.sections.binaries,"binaries"),binaryParts=await rows(root.sections.binary_parts,"binary_parts"),externalRows=await rows(root.sections.external,"external");
 const declared=await rows(root.complete_local_object_closure,"complete-local-object-closure"),declaredSeen=new Set();
 for(let i=0;i<declared.length;i++){const r=declared[i];keys(r,["index","pin"],"complete local object");need(r.index===i&&!declaredSeen.has(r.pin.blob_sha),"whole unique declared object order");declaredSeen.add(r.pin.blob_sha);await json(r.pin);}
 keys(root.counts,["nodes","properties","texts","text_parts","binaries","binary_parts","external","unique_large_string_bytes"],"counts");
 need(nodeRows.length===root.counts.nodes&&allProperties.length===root.counts.properties&&textParts.length===root.counts.text_parts&&binaryParts.length===root.counts.binary_parts&&textRows.length===root.counts.texts&&binaryRows.length===root.counts.binaries&&externalRows.length===root.counts.external&&nodeRows.length<=bounds.maximum_nodes&&root.counts.properties<=bounds.maximum_entries,"complete graph populations");
 const texts=[],externals=[],usedText=new Set(),usedNodes=new Set(),usedBinary=new Set(),usedExternal=new Set();
 for(let i=0;i<externalRows.length;i++){
  const r=externalRows[i];keys(r,["index","pin","source","remote_readback"],"immutable text row");need(r.index===i&&["COMPLETE_LOCAL_CAPTURE_OBJECT","COMPLETE_REMOTE_VERIFIED_TEXT"].includes(r.source),"exact immutable origin");
  if(r.source==="COMPLETE_REMOTE_VERIFIED_TEXT")need(r.remote_readback?.complete_remote_readback_verified===true,"positive entire prior remote readback");
  else need(declaredSeen.has(r.pin.blob_sha),"entire referenced local object declared");externals.push(await read(r.pin,false));
 }
 let stringBytes=0,textPartAt=0;
 for(let i=0;i<textRows.length;i++){
  const r=textRows[i];need(r.index===i&&Number.isSafeInteger(r.characters)&&r.characters>=0&&Number.isSafeInteger(r.utf8_bytes)&&r.utf8_bytes>=0,"complete long text shape");
  let text;
  if(r.kind==="immutable"){keys(r,["index","kind","characters","utf8_bytes","external"],"immutable text");need(Number.isSafeInteger(r.external)&&r.external>=0&&r.external<externals.length,"existing complete external string");text=externals[r.external];usedExternal.add(r.external);}
  else{
   keys(r,["index","kind","characters","utf8_bytes","piece_start","piece_count"],"partitioned text");need(r.kind==="parts"&&r.characters>=bounds.large_string_threshold&&r.piece_start===textPartAt&&Number.isSafeInteger(r.piece_count)&&r.piece_count>0,"exact split long text kind and original table frontier");const pieces=textParts.slice(r.piece_start,r.piece_start+r.piece_count),parts=[];need(pieces.length===r.piece_count,"all declared literal pieces");let at=0;
   for(let j=0;j<pieces.length;j++){const v=pieces[j];keys(v,["text","index","character_start","character_end_exclusive","complete_text"],"text part");need(v.text===i&&v.index===j&&v.character_start===at&&Number.isSafeInteger(v.character_end_exclusive)&&v.character_end_exclusive>at&&v.character_end_exclusive-at<=bounds.string_characters_per_part&&typeof v.complete_text==="string"&&v.complete_text.length===v.character_end_exclusive-at,"entire original string fragment in exact order");parts.push(v.complete_text);at=v.character_end_exclusive;}textPartAt+=r.piece_count;
   need(at===r.characters,"all original UTF16 code units through EOF");text=parts.join("");
  }
  need(text.length===r.characters&&countBytes(text)===r.utf8_bytes,"whole text UTF16 and UTF8 length");stringBytes+=r.utf8_bytes;need(stringBytes<=bounds.unique_string_bytes,"unchanged268MiB unique text bound");texts.push(text);
 }
 need(textPartAt===textParts.length&&new Set(texts).size===texts.length&&stringBytes===root.counts.unique_large_string_bytes,"unique full text table and precise byte total");

 const values=[],properties=[],errors=[];let propertyAt=0,binaryPartAt=0;
 for(let i=0;i<nodeRows.length;i++){
  const n=nodeRows[i];need(n.index===i,"complete node index order");
  if(n.kind==="binary"){keys(n,["index","kind","binary"],"binary node");need(Number.isSafeInteger(n.binary)&&n.binary>=0&&n.binary<binaryRows.length&&!usedBinary.has(n.binary),"unique complete binary record");usedBinary.add(n.binary);const r=binaryRows[n.binary];keys(r,["index","node","bytes","piece_start","piece_count"],"binary");need(r.index===n.binary&&r.node===i&&Number.isSafeInteger(r.bytes)&&r.bytes>=0&&r.bytes<=bounds.unique_string_bytes&&r.piece_start===binaryPartAt&&Number.isSafeInteger(r.piece_count)&&r.piece_count>0,"complete binary bounds and original frontier");
   const pieces=binaryParts.slice(r.piece_start,r.piece_start+r.piece_count),out=new Uint8Array(r.bytes);need(pieces.length===r.piece_count,"all declared binary pieces");let at=0;
   for(let j=0;j<pieces.length;j++){const v=pieces[j];keys(v,["binary","index","start","end","complete_canonical_base64"],"binary part");need(v.binary===n.binary&&v.index===j&&v.start===at&&Number.isSafeInteger(v.end)&&v.end>=at&&v.end-at<=bounds.binary_bytes_per_part&&(v.end>at||r.bytes===0&&j===0&&pieces.length===1),"binary part exact ordinal and bounds");const bytes=C.decodeBase64(v.complete_canonical_base64);need(bytes.length===v.end-at&&C.encodeBase64(bytes)===v.complete_canonical_base64,"canonical complete original binary bytes");out.set(bytes,at);at=v.end;}binaryPartAt+=r.piece_count;
   need(at===r.bytes,"binary EOF");values.push(out);properties.push(null);continue;
  }
  keys(n,["index","kind","array_length","properties","error_metadata"],"object node");need(["error","array","null-object","object"].includes(n.kind),"explicit original node type");
  if(n.kind==="array")need(Number.isSafeInteger(n.array_length)&&n.array_length>=0&&n.array_length<=bounds.maximum_entries,"bounded original array length");else need(n.array_length===null,"nonarray has no synthetic length");
  need(n.kind==="error"?n.error_metadata!==null:n.error_metadata===null,"full Error metadata presence");
  values.push(n.kind==="array"?[]:n.kind==="error"?Object.create(Error.prototype):n.kind==="null-object"?Object.create(null):{});
  keys(n.properties,["start","count"],"node property interval");need(n.properties.start===propertyAt&&Number.isSafeInteger(n.properties.count)&&n.properties.count>=0,"complete property table frontier");
  const ownRows=allProperties.slice(propertyAt,propertyAt+n.properties.count);need(ownRows.length===n.properties.count,"all original own fields");properties.push(ownRows);propertyAt+=n.properties.count;
 }
 function decode(t,mark=true){
  need(t&&typeof t==="object"&&!Array.isArray(t)&&typeof t.type==="string","explicit complete typed token");
  switch(t.type){
   case"null":keys(t,["type"],"null token");return null;
   case"undefined":keys(t,["type"],"undefined token");return undefined;
   case"boolean":keys(t,["type","value"],"boolean token");need(typeof t.value==="boolean","original boolean");return t.value;
   case"integer":keys(t,["type","value"],"integer token");need(Number.isSafeInteger(t.value)&&!Object.is(t.value,-0),"original exact safe integer");return t.value;
   case"binary64":{keys(t,["type","bits"],"binary64 token");need(/^[0-9a-f]{16}$/.test(t.bits),"complete binary64 bits");const b=new Uint8Array(8);for(let i=0;i<8;i++)b[i]=parseInt(t.bits.slice(i*2,i*2+2),16);return new DataView(b.buffer).getFloat64(0,false);}
   case"text-inline":keys(t,["type","value"],"inline text token");need(typeof t.value==="string"&&t.value.length<bounds.large_string_threshold,"original complete small string");return t.value;
   case"text":keys(t,["type","index"],"text token");need(Number.isSafeInteger(t.index)&&t.index>=0&&t.index<texts.length,"complete long string target");if(mark)usedText.add(t.index);return texts[t.index];
   case"bigint":{keys(t,["type","decimal"],"bigint token");const s=decode(t.decimal,mark);need(typeof s==="string"&&/^(0|-[1-9][0-9]*|[1-9][0-9]*)$/.test(s),"entire canonical bigint decimal");return BigInt(s);}
   case"node":keys(t,["type","index"],"node token");need(Number.isSafeInteger(t.index)&&t.index>=0&&t.index<values.length,"complete reference/cycle target");if(mark)usedNodes.add(t.index);return values[t.index];
   default:throw Error("Tensor188 bounded capture v2: unknown original type");
  }
 }

 need(propertyAt===allProperties.length&&binaryPartAt===binaryParts.length,"complete property/binary table EOF");
 let fieldCount=0;
 for(let i=0;i<nodeRows.length;i++){
  const n=nodeRows[i],props=properties[i];if(props===null)continue;const allKeys=new Set();
  for(const row of props){
   keys(row,["key","value","descriptor"],"complete property");const key=decode(row.key,false);need(typeof key==="string"&&!allKeys.has(key),"original unique key and exact property sequence");allKeys.add(key);
   const d=row.descriptor;keys(d,["kind","enumerable","configurable","writable"],"property descriptor");need(typeof d.enumerable==="boolean"&&typeof d.configurable==="boolean"&&((d.kind==="data"&&typeof d.writable==="boolean")||(d.kind==="observed-intrinsic-Error-stack"&&n.kind==="error"&&key==="stack"&&d.writable===null)),"original data or observed intrinsic stack descriptor only");
   const val=decode(row.value,false);Object.defineProperty(values[i],key,{value:val,enumerable:d.enumerable,configurable:d.configurable,writable:d.kind==="data"?d.writable:true});fieldCount++;
  }
  need(Object.getOwnPropertyNames(values[i]).length===props.length&&Object.getOwnPropertyNames(values[i]).every((k,j)=>k===decode(props[j].key,false)),"complete reconstructed own property order");
  if(n.kind==="array")need(values[i].length===n.array_length&&props.length===n.array_length+1&&Object.getOwnPropertyNames(values[i]).slice(0,-1).every((k,j)=>k===String(j)),"dense original array and exact length");
 }
 need(fieldCount===root.counts.properties,"every original field restored");
 const pending=[root.complete_root_value,root.complete_intrinsic_stack_reads],visited=new Set();
 while(pending.length){
  const t=pending.pop();decode(t,true);
  if(t.type==="bigint")pending.push(t.decimal);
  if(t.type!=="node"||visited.has(t.index))continue;visited.add(t.index);
  const n=nodeRows[t.index];if(n.kind!=="binary"){for(const p of properties[t.index]){pending.push(p.key,p.value);}if(n.error_metadata!==null)pending.push(n.error_metadata);}
 }
 need(visited.size===nodeRows.length&&usedText.size===textRows.length&&usedBinary.size===binaryRows.length&&usedExternal.size===externalRows.length,"all original node/text/binary/immutable rows reachable and complete");
 for(let i=0;i<nodeRows.length;i++)if(nodeRows[i].kind==="error"){
  const info=decode(nodeRows[i].error_metadata,false);need(info&&typeof info==="object"&&Array.isArray(info.complete_own_property_descriptors)&&info.complete_own_property_descriptors.length===properties[i].length,"complete original Error descriptor table");
  for(let j=0;j<properties[i].length;j++){const a=info.complete_own_property_descriptors[j],p=properties[i][j],key=decode(p.key,false);need(a.key===key&&a.enumerable===p.descriptor.enumerable&&a.configurable===p.descriptor.configurable&&a.writable===p.descriptor.writable&&a.kind===(p.descriptor.kind==="data"?"data":"accessor"),"every original Error descriptor and observed stack bit");}
  const standard={Error,EvalError,RangeError,ReferenceError,SyntaxError,TypeError,URIError};if(typeof AggregateError==="function")standard.AggregateError=AggregateError;
  if(Object.hasOwn(standard,info.prototype_name))Object.setPrototypeOf(values[i],standard[info.prototype_name].prototype);
  errors.push({node:i,complete_original_Error_metadata:info,materialized_Error_has_observed_stack_data:true,original_intrinsic_accessor_descriptor_retained:true});
 }
 for(const p of readPins.values())need(p.blob_sha===result.pin.blob_sha||declaredSeen.has(p.blob_sha)||externalRows.some(r=>r.pin.blob_sha===p.blob_sha)||jsonCache.get(p.blob_sha)?.kind==="complete-local-object-closure","all read objects belong to bound capture closure");
 return{value:decode(root.complete_root_value,false),complete_intrinsic_stack_reads:decode(root.complete_intrinsic_stack_reads,false),complete_Error_metadata:errors,complete_read_roster:reads,complete_root:pin(result.pin),complete_logical_reconstruction:true,old_complete_capture_identity:null,unsafe_number_lexemes_coerced:false};
}
return Object.freeze({schema,bounds,capture,rememberVerified,closure,persist,confirmPublication,restore,localRead,implementationSource:()=>createTensor188BoundedCaptureV2.toString()+"\n",originalAttempt:index=>attempts[index]??null,attemptCount:()=>attempts.length,rawId,verifyRoot:(raw,p)=>{need(eq(rawId(raw),pin(p)),"entire bounded root identity");const v=J(raw).value;need(v.schema===schema&&v.old_complete_capture_identity===null&&v.old_complete_capture_identity_was_generated===false,"explicit v2 root; no fabricated old whole identity");return v;},inspectLocal:result=>({root:pin(result.pin),complete_objects:closure(result).map(r=>r.pin),old_whole_identity_generated:false})});
}
