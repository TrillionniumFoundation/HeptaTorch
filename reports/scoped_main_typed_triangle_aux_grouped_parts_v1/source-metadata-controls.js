function runGroupedMetadataControls(census,contract,identity) {
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(v,m)=>{if(!v)throw Error(m);};
 const copy=x=>JSON.parse(JSON.stringify(x));
 const canonical=name=>{
  need(typeof name==="string"&&name.length&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0"),"ordinary relative name");
  need(name.split("/").every(x=>x&&x!=="."&&x!==".."),"canonical components");return name;
 };
 function plan(input,ct){
  need(Array.isArray(input)&&input.length>0&&input.length<=ct.maximum_selected_files+3,"file population");
  const names=input.map(x=>x.path);need(same(names,names.slice().sort())&&new Set(names).size===names.length,"ordered unique files");
  const files=[],groups=[];let offset=0;
  for(const item of input){
   need(item&&Object.keys(item).sort().join("|")==="identity|path|role","whole descriptor fields");
   const path=canonical(item.path),f=item.identity;
   need(typeof item.role==="string"&&item.role.length&&f&&Object.keys(f).sort().join("|")==="bytes|sha256"&&Number.isSafeInteger(f.bytes)&&f.bytes>=0&&f.bytes<=ct.max_report_bytes&&typeof f.sha256==="string"&&/^[0-9a-f]{64}$/.test(f.sha256),"whole file type and size");
   if(!groups.length||groups.at(-1).bytes+f.bytes>ct.max_report_bytes)groups.push({index:groups.length,offset,bytes:0,first_file_index:files.length,file_count:0});
   const g=groups.at(-1);
   files.push({...copy(item),bundle_offset:offset,group_index:g.index,group_offset:g.bytes});g.bytes+=f.bytes;g.file_count++;offset+=f.bytes;
  }
  let start=0;const parts=[],summaries=[];
  for(const g of groups){
   need(g.bytes>0&&g.bytes<=ct.max_report_bytes&&g.file_count>0,"positive group EOF");
   g.part_count=Math.ceil(g.bytes/ct.part_bytes);g.first_part_index=start;
   need(g.part_count<=ct.maximum_parts_per_group,"independent matrix bound");
   for(let i=0;i<g.part_count;i++){const at=i*ct.part_bytes;parts.push({index:start+i,offset:g.offset+at,group_index:g.index,group_part_index:i,group_offset:at,bytes:Math.min(ct.part_bytes,g.bytes-at)});}
   start+=g.part_count;
   summaries.push({index:g.index,bytes:g.bytes,files:g.file_count,part_count:g.part_count,first_file:files[g.first_file_index].path,last_file:files[g.first_file_index+g.file_count-1].path});
  }
  need(groups.length===ct.group_count&&groups.length===6&&same(summaries,ct.group_partition),"exact six observed groups");
  need(same({files:files.length,bytes:offset,part_jobs:start,group_count:groups.length},ct.exact_original_selection)&&start<=ct.maximum_part_jobs,"complete population");
  return {files,groups,parts,bytes:offset,part_count:start};
 }
 function prefixOracle(input,limit,partSize){
  const prefixes=[0];for(const f of input)prefixes.push(prefixes.at(-1)+f.identity.bytes);
  const groups=[];let first=0,partIndex=0;
  while(first<input.length){let last=first;
   while(last<input.length&&prefixes[last+1]-prefixes[first]<=limit)last++;
   need(last>first,"whole file must fit");
   const bytes=prefixes[last]-prefixes[first],parts=Math.ceil(bytes/partSize);
   groups.push({index:groups.length,offset:prefixes[first],bytes,first_file_index:first,file_count:last-first,part_count:parts,first_part_index:partIndex});
   first=last;partIndex+=parts;
  }
  return groups;
 }
 const accepted=[],rejected=[];
 const accept=(name,fn)=>{const r=fn();accepted.push(name);return r;};
 const reject=(name,fn)=>{let failed=false;try{fn();}catch(e){failed=true;rejected.push({name,reason:String(e.message)});}need(failed,"incorrectly accepted: "+name);};
 const result=accept("whole actual1078-file census",()=>plan(census.complete_files,contract));
 need(same(result.groups,prefixOracle(census.complete_files,contract.max_report_bytes,contract.part_bytes)),"independent full prefix partition");
 accepted.push("independent prefix-boundary oracle on every original file");
 let cursor=0;for(const p of result.parts){need(p.offset===cursor&&p.bytes>0&&p.bytes<=contract.part_bytes,"exact whole interval coverage");cursor+=p.bytes;}
 need(cursor===271120489&&result.parts.length===262,"whole stream extent");accepted.push("all262 parts form exact global EOF without overlap or omission");
 for(const [name,mutate]of [
  ["duplicate path",a=>a.push(copy(a.at(-1)))],
  ["missing empty file",a=>a.splice(a.findIndex(x=>x.identity.bytes===0),1)],
  ["reordered files",a=>a.reverse()],
  ["noncanonical path",a=>a[0].path="../outside"],
  ["boolean size",a=>a[0].identity.bytes=true],
  ["negative size",a=>a[0].identity.bytes=-1],
  ["file exceeds64MiB",a=>a[0].identity.bytes=contract.max_report_bytes+1],
  ["malformed SHA256",a=>a[0].identity.sha256="x"],
  ["unexpected file field",a=>a[0].unexpected=true]]){
  const v=copy(census.complete_files);mutate(v);reject(name,()=>plan(v,contract));
 }
 const validate=value=>need(same(value,result),"entire ordered file/group/part metadata mismatch");
 for(const[name,mutate]of[
  ["missing group",x=>x.groups.pop()],["duplicate group",x=>x.groups.push(copy(x.groups[0]))],
  ["wrong group order",x=>x.groups.reverse()],["wrong file group",x=>x.files[9].group_index=0],
  ["file offset gap",x=>x.files[9].bundle_offset++],["file offset overlap",x=>x.files[9].bundle_offset--],
  ["missing final file",x=>x.files.pop()],["duplicate global part",x=>x.parts[1]=copy(x.parts[0])],
  ["wrong last EOF",x=>x.parts.at(-1).bytes--],["part outside group",x=>x.parts[0].group_index=1],
  ["boolean part offset",x=>x.parts[0].offset=false],["single-matrix total substituted",x=>x.part_count=259]]){
  const v=copy(result);mutate(v);reject(name,()=>validate(v));
 }
 const sizes=[67108864,0,67108863,1,1,67108863,67108864,67108864,67108864];
 const synthetic=sizes.map((bytes,i)=>({path:"original-files/"+String.fromCharCode(97+i),role:"synthetic-metadata",identity:{bytes,sha256:"0".repeat(64)}}));
 const small=copy(contract);
 const bounds=prefixOracle(synthetic,67108864,1048576);
 small.group_partition=bounds.map(g=>({index:g.index,bytes:g.bytes,files:g.file_count,part_count:g.part_count,first_file:synthetic[g.first_file_index].path,last_file:synthetic[g.first_file_index+g.file_count-1].path}));
 small.exact_original_selection={files:9,bytes:402653184,part_jobs:384,group_count:6};
 const boundary=accept("synthetic six exact64MiB groups including empty EOF file",()=>plan(synthetic,small));
 need(boundary.files[1].group_index===0&&boundary.files[1].group_offset===67108864&&boundary.files[2].group_index===1&&boundary.files[2].group_offset===0,"empty boundary belongs to preceding complete group");
 const tooBig=copy(synthetic);tooBig.at(-1).identity.bytes++;reject("single file cannot spill into another group",()=>plan(tooBig,small));
 const zero=copy(synthetic);zero.forEach(x=>x.identity.bytes=0);reject("all-zero overall data cannot create a successful payload",()=>plan(zero,small));
 function inventory(rows,final){
  const result={},seen=new Set();
  for(const row of rows){const path=canonical(row.path);need(!seen.has(path),"duplicate canonical physical path");seen.add(path);
   need(row.kind==="file"||row.kind==="directory","no symbolic or special path");
   const rootIndex=!path.includes("/")&&["readback.json","payload-plan.json"].includes(path);
   need(!rootIndex||(final&&row.kind==="file"),"root index collision");
   if(row.kind==="file")result[path]=row.identity;
  }return result;
 }
 const nested=[
  {path:"original-files/reference/evidence/domain-reference/readback.json",kind:"file",identity:census.complete_files.find(x=>x.path.endsWith("/domain-reference/readback.json")).identity},
  {path:"original-files/nested/payload-plan.json",kind:"file",identity:identity("complete nested original")},
  {path:"original-files/empty.stderr",kind:"file",identity:identity("")}];
 accept("nested original index basenames and empty files remain in complete inventory",()=>inventory(nested,false));
 const indexes=[{path:"readback.json",kind:"file",identity:identity("{}\n")},{path:"payload-plan.json",kind:"file",identity:identity("{}\n")}];
 accept("final root index files plus every original nested file",()=>inventory([...nested,...indexes],true));
 for(const[name,row,final]of[
  ["root readback file collision",indexes[0],false],["root plan file collision",indexes[1],false],
  ["root index directory collision",{path:"readback.json",kind:"directory"},false],
  ["final root index directory collision",{path:"readback.json",kind:"directory"},true],
  ["symbolic file",{path:"alias",kind:"symlink"},false],["special member",{path:"fifo",kind:"fifo"},false],
  ["noncanonical directory",{path:"back\\slash",kind:"directory"},false],
  ["dot path alias",{path:"original-files/./empty.stderr",kind:"file"},false],
  ["parent escape",{path:"../outside",kind:"file"},false]]){
  reject(name,()=>inventory([...nested,row],final));
 }
 reject("duplicate normalized original inventory member",()=>inventory([...nested,copy(nested[0])],false));
 return {schema:"heptatorch.typed-main2877.grouped-payload.javascript-metadata-controls.v1",
  status:"PASS_INDEPENDENT_JAVASCRIPT_GROUP_AND_PATH_METADATA_CONTROLS",
  scope:{Python_executed:false,actual_original_artifact_downloaded:false,actual_group_bytes_read:false,actual_group_hashes_computed:false,source_metadata_only:true,native_or_Torch_executed:false,original_failure_reclassified:false},
  accepted,rejected,accepted_count:accepted.length,rejected_count:rejected.length,
  actual_complete_file_population:census.complete_files.length,actual_census_total_bytes:census.total_bytes,empty_original_files:census.complete_files.filter(x=>x.identity.bytes===0).length,
  complete_groups:result.groups,complete_part_intervals:result.parts,complete_file_placement:result.files,
  synthetic_boundary_groups:boundary.groups,all_actual_group_sizes_from_fixed_census_only:true};
}
return runGroupedMetadataControls;