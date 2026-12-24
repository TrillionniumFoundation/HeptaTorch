function createVerifiedTarReader(H, index, contract, onTarget) {
 const targets=[
 "tools/current_runtime/source/units/scan3920v1_01.hepta",
 "tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta",
 "tools/current_runtime/source/units/scan3920v1_04.hepta",
 "tools/current_runtime/source/units/scan3920v1_22.hepta",
 "tools/current_runtime/build.py"
 ];
 const byhash=new Map(targets.map(path=>[contract.source70[path].sha256,{path,...contract.source70[path]}]));
 const MAX_MEMBER=64*1024*1024;
 let offset=0,header=new Uint8Array(512),headerPos=0,body=null,bodyPos=0,padding=0,current=null,manifest=null,zeroHeaders=0,ended=false;
 const roster=[],seen=new Set(),recovered=[];
 const need=(ok,s)=>{if(!ok)throw Error("retained tar: "+s);};
 function ascii(b){let out="";for(let p=0;p<b.length;p+=8192){const part=b.subarray(p,p+8192);for(const c of part)need(c<128,"expected original ASCII bytes");out+=String.fromCharCode(...part);}return out;}
 function field(start,size){let end=start;while(end<start+size&&header[end])end++;for(let i=end;i<start+size;i++)need(header[i]===0,"nonzero fixed-field suffix");return ascii(header.subarray(start,end));}
 function oct(start,size){const raw=ascii(header.subarray(start,start+size));need(/^[\x00 ]*[0-7]+[\x00 ]*$/.test(raw),"canonical bounded octal");const v=parseInt(raw.replace(/[\x00 ]/g,""),8);need(Number.isSafeInteger(v)&&v>=0,"safe integer octal");return v;}
 function eq(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 function wholeRoots(expected){
  const keys=Object.keys(expected).sort(),anchor=keys[0],roots=[];
  for(const [name,row]of Object.entries(manifest.files)){
   if(!name.endsWith("/"+anchor)||!eq(row,expected[anchor]))continue;
   const prefix=name.slice(0,-anchor.length),rows=Object.keys(manifest.files).filter(k=>k.startsWith(prefix));
   if(rows.length===keys.length&&rows.every(k=>Object.hasOwn(expected,k.slice(prefix.length))&&eq(manifest.files[k],expected[k.slice(prefix.length)])))roots.push(prefix.slice(0,-1));
  }
  need(roots.length>0,"no exact complete original source root");
  return roots.sort();
 }
 function finishMember(){
  const sha=H.digest(body);
  const expected=current.name==="MANIFEST.json"?index.manifest:manifest.contents[current.name.slice(9)];
  need(eq({bytes:body.length,sha256:sha},expected),"whole original member identity "+current.name);
  roster.push({...current,sha256:sha});
  if(current.name==="MANIFEST.json"){
   const raw=ascii(body);manifest=JSON.parse(raw);
   need(manifest.files_count===index.files&&Object.keys(manifest.files).length===index.files&&manifest.total_file_bytes===index.raw_bytes,"manifest complete5771 population");
   need(manifest.unique_contents===index.unique_contents&&Object.keys(manifest.contents).length===index.unique_contents,"manifest complete2708 unique population");
   let total=0;
   for(const [name,row]of Object.entries(manifest.files)){
    need(name!==""&&!name.startsWith("/")&&!name.split("/").includes("..")&&!name.includes("\\")&&name.split("/").every(p=>p!==""&&p!=="."),"normalized original member alias");
    need(Object.hasOwn(manifest.contents,row.sha256)&&eq(row,manifest.contents[row.sha256]),"original alias binds a whole content");
    total+=row.bytes;
   }
   need(total===index.raw_bytes,"all original alias byte counts");
   const uniqueBytes=Object.values(manifest.contents).reduce((n,e)=>n+e.bytes,0);
   need(uniqueBytes===index.unique_bytes,"all unique original content bytes");
   const roots={source70:wholeRoots(contract.source70),client14:wholeRoots(contract.hardsigmoid_client14)};
   onTarget({kind:"manifest",raw,identity:{bytes:body.length,sha256:sha},roots});
  }else{
   const key=current.name.slice(9),t=byhash.get(key);
   if(t){need(eq(t,{bytes:body.length,sha256:sha}),"fixed original source70 content");
    const raw=ascii(body);const id=H.identity(raw);need(id.bytes===t.bytes&&id.sha256===t.sha256,"lossless original source text");
    const aliases=Object.keys(manifest.files).filter(n=>manifest.files[n].sha256===key).sort();
    const result={kind:"source",path:t.path,raw,identity:id,original_aliases:aliases,member:roster[roster.length-1]};
    onTarget(result);recovered.push({path:t.path,identity:id,original_aliases:aliases,tar_header_offset:current.header_offset,tar_body_offset:current.body_offset});
   }
  }
  body=null;bodyPos=0;
 }
 function parseHeader(){
  if(header.every(x=>x===0)){zeroHeaders++;ended=true;headerPos=0;return;}
  need(!ended,"nonzero data after original tar end");let sum=0;
  for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:header[i];
  need(oct(148,8)===sum,"whole tar header checksum");
  const name=field(0,100),prefix=field(345,155),full=prefix?prefix+"/"+name:name;
  need(header[156]===0||header[156]===48,"only original regular complete members");
  need(oct(100,8)===384,"original mode0600");
  need(field(157,100)==="","no original tar links");
  const size=oct(124,12);need(size<=MAX_MEMBER,"fixed complete member budget");
  if(manifest===null){need(roster.length===0&&full==="MANIFEST.json"&&size===index.manifest.bytes,"exact first original manifest");}
  else{need(full.startsWith("contents/")&&/^[0-9a-f]{64}$/.test(full.slice(9))&&Object.hasOwn(manifest.contents,full.slice(9)),"fixed unique content member");
   need(!seen.has(full)&&size===manifest.contents[full.slice(9)].bytes,"unique complete member with exact original size");seen.add(full);}
  current={name:full,bytes:size,mode:384,header_offset:offset-512,body_offset:offset,header_checksum:sum};
  body=new Uint8Array(size);bodyPos=0;padding=(512-(size%512))%512;headerPos=0;
  if(size===0)finishMember();
 }
 return {
  push(data){
   let at=0;
   while(at<data.length){
    if(body!==null){const n=Math.min(body.length-bodyPos,data.length-at);body.set(data.subarray(at,at+n),bodyPos);bodyPos+=n;at+=n;offset+=n;if(bodyPos===body.length)finishMember();continue;}
    if(padding){const n=Math.min(padding,data.length-at);for(let k=0;k<n;k++)need(data[at+k]===0,"original tar member zero padding");padding-=n;at+=n;offset+=n;continue;}
    const n=Math.min(512-headerPos,data.length-at);header.set(data.subarray(at,at+n),headerPos);headerPos+=n;at+=n;offset+=n;if(headerPos===512)parseHeader();
   }
  },
  finish(){
   need(body===null&&padding===0&&headerPos===0&&ended&&zeroHeaders>=2,"complete original tar end with no partial member");
   need(manifest!==null&&seen.size===index.unique_contents&&Object.keys(manifest.contents).every(k=>seen.has("contents/"+k)),"all2708 original unique contents present exactly once");
   need(recovered.length===targets.length&&new Set(recovered.map(r=>r.path)).size===targets.length,"all five exact requested original source files");
   return {uncompressed_tar_bytes:offset,original_regular_members:roster.length,whole_members:roster,complete_original_unique_contents:seen.size,zero_end_blocks:zeroHeaders,recovered,all_original_content_hashes_equal:true};
  }
 };
}