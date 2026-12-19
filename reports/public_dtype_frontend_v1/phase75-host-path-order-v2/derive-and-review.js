function repairDtypePhase75PathOrder(I,U){
 const checks=[],need=(x,m)=>{if(!x)throw Error(m);checks.push(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const oldOrder=' function order(a,b){const x=Array.from(a),y=Array.from(b);for(let i=0;i<Math.min(x.length,y.length);i++){const d=x[i].codePointAt(0)-y[i].codePointAt(0);if(d)return d;}return x.length-y.length;}';
 const newOrder=' function order(a,b){const x=a.split("/"),y=b.split("/");for(let part=0;part<Math.min(x.length,y.length);part++){const u=Array.from(x[part]),v=Array.from(y[part]);for(let i=0;i<Math.min(u.length,v.length);i++){const d=u[i].codePointAt(0)-v[i].codePointAt(0);if(d)return d;}if(u.length!==v.length)return u.length-v.length;}return x.length-y.length;}';
 const before=I.complete_transport,at=before.indexOf(oldOrder);need(at>=0&&before.indexOf(oldOrder,at+1)<0,"unique whole original Unicode scalar comparator");
 const after=before.slice(0,at)+newOrder+before.slice(at+oldOrder.length);
 need(after.slice(0,at)+oldOrder+after.slice(at+newOrder.length)===before,"entire original transport reverse");
 const edit={label:"match sorted POSIX Path by Unicode components",offset:at,before:oldOrder,after:newOrder,input:U.identity(before),output:U.identity(after)};
 need(I.complete_original_driver.includes('paths = sorted(path for path in output.rglob("*") if path.is_file()')&&I.complete_original_driver.includes('relative = path.relative_to(output).as_posix()'),"whole real producer sorts Path objects before relative as_posix");
 for(const token of ['def _parts_normcase(self):','self._parts_normcase_cached = self._str_normcase.split(self._flavour.sep)','return self._parts_normcase < other._parts_normcase','if _is_case_sensitive(self._flavour):','self._str_normcase_cached = str(self)','class PurePosixPath(PurePath):','_flavour = posixpath'])need(I.complete_CPython_pathlib.includes(token),"complete official CPython component comparison "+token);
 const oldCmp=new Function("return ("+oldOrder.trim()+");")(),cmp=new Function("return ("+newOrder.trim()+");")();
 const relativeLine=before.split("\n").find(x=>x.startsWith(" function relative("));
 need(relativeLine===after.split("\n").find(x=>x.startsWith(" function relative(")),"entire canonical relative-path guard unchanged");
 const relative=new Function("need","return ("+relativeLine.trim()+");")((x,m)=>{if(!x)throw Error(m);});
 const parseJSON=new Function(I.complete_strictJSON)(),parsed=parseJSON(I.complete_inventory_raw),inv=parsed.value;
 need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"entire actual inventory strict/lossless");
 need(eq(U.identity(I.complete_inventory_raw),{bytes:71609,sha256:"8c3403168444fe09069adf930bf2bba1c185804f3a0a101ea869702fb6674371"}),"whole actual inventory fixed identity");
 need(inv.files.length===94&&inv.file_count===94,"entire94 actual exported original and metadata files");
 let previous=null,parts=0;const seen=new Set(),oldBreaks=[],rows=[],flat=[];
 for(let k=0;k<inv.files.length;k++){const f=inv.files[k];relative(f.path);need(f.ordinal===k&&!seen.has(f.path),"exact actual ordinal and unique path "+k);if(previous!==null){need(cmp(previous,f.path)<0,"strict actual POSIX component order "+k);if(oldCmp(previous,f.path)>=0)oldBreaks.push({previous:k-1,next:k,path_before:previous,path_after:f.path,old_scalar_compare:oldCmp(previous,f.path),component_compare:cmp(previous,f.path)});}seen.add(f.path);previous=f.path;parts+=f.complete_parts.length;rows.push({ordinal:k,path:f.path,complete_identity:f.complete_identity,part_count:f.complete_parts.length});for(const p of f.complete_parts)flat.push({path:f.path,index:p.index,start:p.start,end:p.end,raw_identity:p.raw_identity});}
 need(parts===101&&eq(oldBreaks.map(x=>x.next),[23,31]),"entire101 parts and exactly two original scalar-order divergences");
 const failure=JSON.parse(I.complete_first_failure);
 need(failure.status==="HOST_RECEPTION_FAILED"&&failure.complete_error.includes("exact sorted unique whole file order")&&failure.partial_saved_original_parts.length===24,"complete original actual failure and24 persisted parts retained");
 need(failure.complete_part_storage.length===24,"all24 complete original storage receipts");
 for(let k=0;k<24;k++){const r=failure.partial_saved_original_parts[k],s=failure.complete_part_storage[k],f=flat[k];need(r.path===f.path&&r.index===f.index&&s.path===f.path&&s.index===f.index&&s.start===f.start&&s.end===f.end&&eq(s.raw_identity,f.raw_identity)&&s.storage.blob===r.receipt.blob_sha,"entire actual persisted prefix receipt "+k);}
 need(flat[24].path===oldBreaks[0].path_after&&flat[24].index===0,"first actual failure is before the next original file's first part");
 const originalGuard='need(f.ordinal===ordinal&&!paths.has(f.path)&&(lastPath===null||order(lastPath,f.path)<0),"exact sorted unique whole file order");';
 need(before.includes(originalGuard)&&after.includes(originalGuard),"full ordinal uniqueness and strict-order guard unchanged");
 const corpus=[["a/x","a-process/y"],["a/b/c","a/b!/x"],["a","a/b"],["A/z","a/a"],["x/\ue000","x/\u{10000}"],["x/\u00e9/a","x/\u00e9-/z"]];
 const boundary=[];
 for(const pair of corpus){relative(pair[0]);relative(pair[1]);need(cmp(...pair)<0&&cmp(pair[1],pair[0])>0&&cmp(pair[0],pair[0])===0,"Unicode/POSIX strict comparison boundary "+JSON.stringify(pair));boundary.push({paths:pair,forward:cmp(...pair),reverse:cmp(pair[1],pair[0]),equal:cmp(pair[0],pair[0])});}
 function validate(files){const paths=new Set();let lastPath=null;for(let ordinal=0;ordinal<files.length;ordinal++){const f=files[ordinal];relative(f.path);if(!(f.ordinal===ordinal&&!paths.has(f.path)&&(lastPath===null||cmp(lastPath,f.path)<0)))throw Error("exact sorted unique whole file order");paths.add(f.path);lastPath=f.path;}return true;}
 need(validate(inv.files),"same original predicate accepts complete actual94 under correct comparator");
 const reject=[];
 function refused(name,files){let error=null;try{validate(files);}catch(e){error=String(e.message);}need(error!==null,"mandatory refusal "+name);reject.push({name,error});}
 const paths=inv.files.map(f=>({ordinal:f.ordinal,path:f.path}));
 for(const next of [23,31]){const copy=paths.map(x=>({...x}));[copy[next-1].path,copy[next].path]=[copy[next].path,copy[next-1].path];refused("reverse-actual-POSIX-pair-"+next,copy);}
 const duplicate=paths.map(x=>({...x}));duplicate[1].path=duplicate[0].path;refused("duplicate-original-path",duplicate);
 const wrong=paths.map(x=>({...x}));wrong[1].ordinal=0;refused("incorrect-actual-ordinal",wrong);
 const scalarSorted=paths.map(x=>x.path).sort(oldCmp).map((path,ordinal)=>({path,ordinal}));refused("old-whole-string-sorted-permutation",scalarSorted);
 for(const path of ["a//b","a/../b","./a","/a","a\\b","a\0b"])refused("noncanonical:"+JSON.stringify(path),[{ordinal:0,path}]);
 const files={"transport.js":after},packetEdits=[];
 for(const name of ["receive-inputs.json","bound-receive-inputs.json"]){const raw=I.complete_receive_inputs[name],p=JSON.parse(raw);need(eq(p.sources.transport,{blob_sha:"1805b1ea04a89e86d973e72eec64712e640bf7ad",bytes:13285,sha256:"160bef706a9ead5b51dd4e52fa4a4217f085e61cf2986f2b6d9db497c808900a"}),"full old fixed transport pin "+name);p.sources.transport={blob_sha:I.current_transport_blob_sha,...U.identity(after)};const out=JSON.stringify(p,null,2)+"\n";need(out!==raw,"one complete updated input map "+name);const reverse=JSON.parse(out);reverse.sources.transport=JSON.parse(raw).sources.transport;need(JSON.stringify(reverse,null,2)+"\n"===raw,"entire input map inverse "+name);files[name]=out;packetEdits.push({name,before:raw,after:out,input:U.identity(raw),output:U.identity(out)});}
 return{schema:"heptatorch.dtype-phase75-host.posix-order-repair.v1",status:"PASS_EXACT_SOURCE_AND_ACTUAL_INVENTORY_ORDER_ONLY",complete_transport_edit:edit,complete_input_map_edits:packetEdits,complete_files:files,checks,check_count:checks.length,complete_actual_file_order:rows,actual_inventory:U.identity(I.complete_inventory_raw),whole_actual_log:I.complete_log_identity,original_first_failure:U.identity(I.complete_first_failure),complete_original_partial_receipts:failure.partial_saved_original_parts,actual_string_order_divergences:oldBreaks,complete_comparison_boundaries:boundary,complete_rejections:reject,actual_files_decoded_by_this_review:0,actual_inventory_only_decoded:true,all_original75_bytes_received:false,original_77_scope_complete:false,limits_changed:false,canonical_path_guard_changed:false,unique_or_ordinal_guard_changed:false,Python_executed:false,native_reexecuted:false,Torch_reexecuted:false,original_failure_reclassified:false,refs_written:false};
}