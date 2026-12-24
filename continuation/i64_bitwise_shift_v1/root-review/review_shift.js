function replayI64ShiftRootReview(H, createReader, assets, request) {
 const checks=[], need=(ok,message)=>{if(!ok)throw Error(message);checks.push(message);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function read(pin){const raw=assets[pin.path];need(typeof raw==="string","whole text supplied "+pin.path);
  const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole three-field identity "+pin.path);return raw;}
 const I=JSON.parse(read(request.input));
 const byPath=new Map(request.files.map(p=>[p.path,p]));
 for(const p of request.files)read(p);
 const U=(1n<<64n)-1n, sign=x=>x<(1n<<63n)?x:x-(1n<<64n);
 const original={},after={},unitResults=[];
 for(const route of I.whole_function_routes) {
   const old=read(route.before), cur=read(route.after);original[route.name]=old;after[route.name]=cur;
   let fw=old,bw=cur;
   for(const e of route.edits){need(e.count===1&&fw.split(e.before).length===2,"one forward edit "+route.name);fw=fw.replace(e.before,e.after);}
   for(const e of [...route.edits].reverse()){need(bw.split(e.after).length===2,"one inverse edit "+route.name);bw=bw.replace(e.after,e.before);}
   need(fw===cur&&bw===old,"complete function forward inverse "+route.name);
   need(old.split("\n")[0]===cur.split("\n")[0],"unchanged complete signature "+route.name);
   const unit=request.units.find(x=>x.owner===route.owner_unit);need(!!unit,"exact owner unit");
   const beforeUnit=read(unit.before),afterUnit=read(unit.after);
   need(beforeUnit.split(old).length===2&&beforeUnit.replace(old,cur)===afterUnit&&afterUnit.replace(cur,old)===beforeUnit,"complete owner unit forward inverse");
   const definitions=s=>new Map([...s.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]+ entry\([A-Za-z0-9_]+\)\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
   const a=definitions(beforeUnit),b=definitions(afterUnit);
   need(eq([...a.keys()],[...b.keys()]),"complete original ordered function roster");
   const changes=[...a].filter(([n,v])=>v!==b.get(n)).map(([n])=>n);
   need(eq(changes,[route.name]),"only named complete function changed");
   const interfaces=s=>s.split("\n").filter(l=>/^(import|export) /.test(l));
   need(eq(interfaces(beforeUnit),interfaces(afterUnit)),"all imports and exports unchanged");
   const calls=s=>[...s.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]);
   need(eq(calls(beforeUnit),calls(afterUnit)),"all ordered call sites unchanged");
   unitResults.push({owner:route.owner_unit,before:unit.before,after:unit.after,complete_functions:a.size,changed:changes,complete_forward_inverse:true,ordered_calls_and_interfaces_unchanged:true});
 }
 const before=createReader(original.rankn_i64_bitwise_combine),current=createReader(after.rankn_i64_bitwise_combine);
 const words=request.words.map(s=>{need(/^0x[0-9a-f]{16}$/.test(s),"full exact unsigned word");return BigInt(s);});
 const counts=request.signed_counts.map(s=>{need(/^-?(0|[1-9][0-9]*)$/.test(s),"exact signed decimal count");return BigInt(s);});
 need(new Set(request.words).size===255&&words.length===255&&new Set(request.signed_counts).size===83&&counts.length===83,"fixed finite input population");
 let shifts=0,legacy=0;const reached=new Set();
 for(const word of words)for(const count of counts)for(const action of [4n,5n]){
   const expected=action===4n?(count>=0n&&count<64n?(word<<count)&U:0n):(sign(word)>>(count>=0n&&count<63n?count:63n))&U;
   const r=current.run([action,word,count&U]);
   if(r.value!==expected)throw Error("shift word mismatch "+action+" "+word+" "+count);
   r.blocks.forEach(b=>reached.add(b));shifts++;
 }
 for(const x of words.slice(0,11))for(const y of words.slice(0,11))for(const action of [1n,2n,3n]){
   const expected=action===1n?x&y:action===2n?x|y:x^y;
   const a=before.run([action,x,y]),b=current.run([action,x,y]);
   if(a.value!==expected||b.value!==expected)throw Error("old action regression");
   b.blocks.forEach(z=>reached.add(z));legacy++;
 }
 need(shifts===42330&&legacy===363&&reached.size===current.block_count,"complete finite comparisons and all actual candidate blocks");
 return {schema:"heptatorch.root.i64-shift.reproducible-source-review.v1",status:"PASS_COMPLETE_SOURCE_WORDS_AND_TWO_UNITS",input:request.input,
   files_read:request.files.length,total_file_bytes:request.files.reduce((s,p)=>s+p.bytes,0),whole_units:unitResults,
   scalar:{word_count:words.length,signed_count_count:counts.length,shift_comparisons:shifts,legacy_bitwise_comparisons:legacy,
     blocks:current.block_count,unique_SSA:current.unique_SSA,instructions:current.instructions,blocks_reached:[...reached].sort()},
   check_count:checks.length,checks,all_integer_values_full_width:true,
   execution:{hosted_JavaScript_source_interpretation:true,actual_CPython:false,actual_HIA_compilation:false,actual_HIA_image:false,actual_Torch:false,full_PyTorch_qualification:false}};
}
