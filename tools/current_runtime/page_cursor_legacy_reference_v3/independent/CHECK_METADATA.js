function checkLegacyMetadata(F,B){
const need=(x,m)=>{if(!x)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ident=r=>({bytes:r.bytes,sha256:r.sha256});
function exactMetadata(raw){
 let quoted=false,esc=false,count=0,from=0,segments=[],preserved=[];
 need(!raw.includes('"$r47_original_number_token"'),"reserved lossless token");
 for(let i=0;i<raw.length;i++){const c=raw[i];if(quoted){if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')quoted=false;continue;}if(c==='"'){quoted=true;continue;}if(c==="-"||/[0-9]/.test(c)){const m=raw.slice(i).match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);need(m,"number syntax");count++;if(!/^-?\d+$/.test(m[0])||!Number.isSafeInteger(Number(m[0]))||m[0]==="-0"){segments.push(raw.slice(from,i),JSON.stringify({$r47_original_number_token:m[0]}));from=i+m[0].length;preserved.push({offset:i,literal:m[0]});}i+=m[0].length-1;}}
 segments.push(raw.slice(from));return {value:JSON.parse(segments.join("")),numeric_tokens:count,preserved};
}
function relative(s){need(typeof s==="string"&&s&&!s.startsWith("/")&&!s.split("/").some(x=>!x||x==="."||x===".."),"normalized relative path");return s;}
function full(r){need(r&&typeof r==="object"&&typeof r.path==="string"&&r.path.startsWith("/")&&!r.path.split("/").includes("..")&&Number.isSafeInteger(r.bytes)&&r.bytes>=0&&/^[0-9a-f]{64}$/.test(r.sha256),"whole absolute identity");}
const root="/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2",docs=[],versions={};
for(const d of F.all_original_invalid_documents){need(same(B.pin(d.whole_original_utf8),ident(d.logical))&&same(ident(d.actual),ident(d.logical)),"whole fixture");full(d.logical);full(d.actual);need(d.logical.path===root+"/"+d.name,"fixed logical locator");const parsed=exactMetadata(d.whole_original_utf8),numeric_tokens=parsed.numeric_tokens,original=parsed.value,projected=exactMetadata(d.whole_original_utf8).value,rels=[];
function at(value,path){for(const k of path)value=value[k];return value;}
function change(path,base){const before=at(original,path),after=at(projected,path);relative(before.path);need(base.startsWith("/")&&!base.split("/").includes(".."),"base");after.path=base+"/"+before.path;full(after);rels.push({pointer:path,declared:before,absolute_metadata:after,base,actual_file_read:false});}
if(d.name==="CONTROL_POPULATION_MAP.json"){for(const[key,n]of [["original186",186],["original163query",163]]){need(Object.keys(original[key]).length===n,"population");for(const name of Object.keys(original[key]))change([key,name],root);}}
else if(d.name==="model_records/controls/MANIFEST.json"){need(original.files.length===11,"manifest");original.files.forEach((x,i)=>change(["files",i],root+"/model_records/controls"));}
else if(d.name==="model_records/HANDOFF.json"){need(original.pending_full_proofs.length===3&&original.full_proofs_in_this_archive===false,"pending");original.pending_full_proofs.forEach((x,i)=>change(["pending_full_proofs",i],original.original_root));}
else{need(["query_core/ACTUAL_NAMED_CASES.json","semantic_core/ACTUAL_NAMED_CASES.json"].includes(d.name)&&original.cases.length===4,"named cases");full(original.owner_index);const base=original.owner_index.path.slice(0,original.owner_index.path.lastIndexOf("/"));original.cases.forEach((c,i)=>{full(c.census.identity);need(same(B.pin(c.census.whole_utf8),ident(c.census.identity)),"whole census");change(["cases",i,"original_index_row","census"],base);need(same(at(projected,["cases",i,"original_index_row","census"]),c.census.identity),"embedded census exact relation");});}
need(rels.length===d.invalid_reference_rows.length,"relative census population");const restored=JSON.parse(JSON.stringify(projected));for(const r of rels)at(restored,r.pointer).path=r.declared.path;need(same(restored,original),"complete metadata inverse");
function note(v){if(!v||typeof v!=="object")return;if(!Array.isArray(v)&&["path","bytes","sha256"].every(k=>k in v)){full(v);(versions[v.path]??=new Map()).set(v.bytes+":"+v.sha256,ident(v));}for(const value of Object.values(v))note(value);}note(projected);
docs.push({name:d.name,logical:d.logical,actual:d.actual,numeric_tokens,lossless_number_tokens:parsed.preserved,relative_count:rels.length,relations:rels,complete_inverse:true,metadata_not_current_file_read:true});
}
need(docs.length===5&&docs.reduce((s,d)=>s+d.relative_count,0)===371,"whole371");
const target=root+"/FULL_SEMANTIC_CONTRACT.json",old=versions[target];need(old&&[...old.values()].some(v=>v.bytes===2986&&v.sha256==="efe7b2ebc4aeb92e21652018cf2de6ffead64abc64c84b94c45fc558d4552ca0"),"historic identity retained");
const negative=[];for(const value of ["../escape","./x","a//b","/absolute","x/",".",""]){let error;try{relative(value);}catch(e){error=e.message;}need(error==="normalized relative path","relative negative");negative.push({value,error});}
return {schema:"r47.legacy-reference-binder.independent-metadata-review.v1",status:"PASS_FIXED_371_METADATA_RELATIONS_ONLY",documents:docs,total_relative_relations:371,normalized_absolute_paths:Object.keys(versions).length,historical_full_contract:{path:target,versions:[...old.values()],current_file_read:false,current_identity_inferred:false},relative_path_negatives:negative,binder_executed:false,source_or_machine_replayed:false,original32_executed:false};
}