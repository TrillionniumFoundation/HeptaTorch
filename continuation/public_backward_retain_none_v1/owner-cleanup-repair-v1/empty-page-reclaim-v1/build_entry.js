function buildEmptyPageReleaseEntry(before) {
const anchor='block b64(v914:readbuf,v915:mutbuf,v916:mutbuf,v917:mutbuf,v922:u64)\n  v929:u32 = int.cast(v922) {"mode":"wrap"}\n  ret(v929)\nend\n';
if(before.split(anchor).length!==2)throw Error("unique complete original success tail");
const blocks=[],base=[["r","readbuf"],["o","mutbuf"],["s","mutbuf"],["t","mutbuf"],["length","u64"]];let serial=0;
function block(name,extra,body){
 const types=[...base,...extra.map(n=>[n,"u64"])],v={};for(const[n]of types)v[n]="eg_"+name+"_"+n;
 const lines=["block eg_"+name+"("+types.map(([n,t])=>v[n]+":"+t).join(",")+")"],constants=new Map();
 function op(t,text){const n="eg_v"+(++serial);lines.push("  "+n+":"+t+" = "+text);return n;}
 function c(value){const k=String(value);if(!constants.has(k))constants.set(k,op("u64",'const() {"value":'+k+"}"));return constants.get(k);}
 function calc(n,a,b,t="u64"){return op(t,n+"("+a+(b===undefined?"":","+b)+")");}
 function call(n,args){return op("u64","call("+args.join(",")+") "+JSON.stringify({function:n}));}
 function add(a,b){return calc("int.add.wrap",a,b);}function mul(a,b){return calc("int.mul.wrap",a,b);}
 function get(a){return call("getw",[v.s,a]);}function uget(a){return call("so_uget",[v.s,a]);}function getr(a){return call("getr",[v.r,a]);}
 function eq(a,b){return calc("compare.eq",a,b,"bool");}function ne(a,b){return calc("compare.ne",a,b,"bool");}
 function lt(a,b){return calc("compare.lt",a,b,"bool");}function and(a,b){return calc("bool.and",a,b,"bool");}function or(a,b){return calc("bool.or",a,b,"bool");}
 function args(extra=[]){return [...base.map(([n])=>v[n]),...extra];}function dest(n,e=[]){return "eg_"+n+"("+args(e).join(",")+")";}
 function jump(n,e=[]){lines.push("  jump "+dest(n,e));}function branch(t,y,ya,n,na){lines.push("  branch "+t+" "+dest(y,ya)+" "+dest(n,na));}
 body({v,op,c,calc,call,add,mul,get,uget,getr,eq,ne,lt,and,or,args,dest,jump,branch,lines});blocks.push(lines.join("\n")+"\n");
}
block("frame",[],b=>{const n=b.getr(b.c(8));b.branch(b.ne(n,b.c(0)),"records",[n,b.c(0)],"unchanged",[]);});
block("records",["count","i"],b=>b.branch(b.lt(b.v.i,b.v.count),"record",[b.v.count,b.v.i],"header",[]));
block("record",["count","i"],b=>{const at=b.add(b.c(32),b.mul(b.v.i,b.c(64))),code=b.getr(at);b.branch(b.eq(code,b.c(41)),"record_next",[b.v.count,b.v.i],"rankn_record",[b.v.count,b.v.i,at,code]);});
block("rankn_record",["count","i","at","code"],b=>{const version=b.getr(b.add(b.v.at,b.c(8))),query=b.getr(b.add(b.v.at,b.c(16))),ok=b.and(b.eq(b.v.code,b.c(147)),b.and(b.eq(version,b.c(1)),b.eq(query,b.c(5))));b.branch(ok,"record_next",[b.v.count,b.v.i],"unchanged",[]);});
block("record_next",["count","i"],b=>b.jump("records",[b.v.count,b.add(b.v.i,b.c(1))]));
block("header",[],b=>{
 let bits=b.c(0);for(const at of [0,40,48,56,80,88,96,104,112,3968,3976,3984,3992,4000,4008])bits=b.calc("bit.or",bits,b.get(b.c(at)));
 const next=b.get(b.c(8)),reset=b.get(b.c(32));
 const valid=b.and(b.ne(next,b.c(0)),b.calc("compare.le",next,b.c(65536),"bool"));
 const nonempty=b.and(b.calc("compare.gt",next,b.c(1),"bool"),b.ne(b.get(b.c(4096)),b.c(0)));
 const safe=b.and(b.and(b.eq(bits,b.c(0)),valid),nonempty);
 b.branch(safe,"tables_start",[],"unchanged",[]);
});
block("tables_start",[],b=>b.jump("tables",[b.uget(b.c(16)),b.c(1),b.c(1),b.c(0),b.c(0)]));
block("tables",["slots","kind","slot","storages","holds"],b=>b.branch(b.calc("compare.le",b.v.kind,b.c(8),"bool"),"table_slots",[b.v.slots,b.v.kind,b.v.slot,b.v.storages,b.v.holds],"pages_start",[b.v.storages,b.v.holds]));
block("table_slots",["slots","kind","slot","storages","holds"],b=>b.branch(b.calc("compare.le",b.v.slot,b.v.slots,"bool"),"table_row",[b.v.slots,b.v.kind,b.v.slot,b.v.storages,b.v.holds],"table_kind_next",[b.v.slots,b.v.kind,b.v.storages,b.v.holds]));
block("table_row",["slots","kind","slot","storages","holds"],b=>{
 const idx=b.calc("int.sub.wrap",b.add(b.mul(b.calc("int.sub.wrap",b.v.kind,b.c(1)),b.v.slots),b.v.slot),b.c(1)),row=b.add(b.c(128),b.mul(idx,b.c(64))),live=b.uget(b.add(row,b.c(8)));
 b.branch(b.eq(live,b.c(0)),"table_next",[b.v.slots,b.v.kind,b.v.slot,b.v.storages,b.v.holds],"table_live",[b.v.slots,b.v.kind,b.v.slot,b.v.storages,b.v.holds,live]);
});
block("table_live",["slots","kind","slot","storages","holds","live"],b=>{const okay=b.and(b.eq(b.v.live,b.c(1)),b.or(b.eq(b.v.kind,b.c(2)),b.eq(b.v.kind,b.c(6))));b.branch(okay,"table_count",[b.v.slots,b.v.kind,b.v.slot,b.v.storages,b.v.holds],"unchanged",[]);});
block("table_count",["slots","kind","slot","storages","holds"],b=>{
 const st=b.op("u64","select("+b.eq(b.v.kind,b.c(2))+","+b.add(b.v.storages,b.c(1))+","+b.v.storages+")"),ho=b.op("u64","select("+b.eq(b.v.kind,b.c(6))+","+b.add(b.v.holds,b.c(1))+","+b.v.holds+")");
 b.branch(b.and(b.calc("compare.le",st,b.c(256),"bool"),b.calc("compare.le",ho,b.c(256),"bool")),"table_next",[b.v.slots,b.v.kind,b.v.slot,st,ho],"unchanged",[]);
});
block("table_next",["slots","kind","slot","storages","holds"],b=>b.jump("table_slots",[b.v.slots,b.v.kind,b.add(b.v.slot,b.c(1)),b.v.storages,b.v.holds]));
block("table_kind_next",["slots","kind","storages","holds"],b=>b.jump("tables",[b.v.slots,b.add(b.v.kind,b.c(1)),b.c(1),b.v.storages,b.v.holds]));

block("pages_start",["storages","holds"],b=>b.branch(b.and(b.ne(b.v.storages,b.c(0)),b.eq(b.v.storages,b.v.holds)),"pages",[b.v.storages,b.c(0),b.c(0)],"unchanged",[]));
block("pages",["expected","page","seen"],b=>b.branch(b.lt(b.v.page,b.c(256)),"page",[b.v.expected,b.v.page,b.v.seen],"pages_complete",[b.v.expected,b.v.seen]));
block("page",["expected","page","seen"],b=>{const d=b.mul(b.v.page,b.c(8)),p=b.get(b.add(b.c(4096),d)),h=b.get(b.add(b.c(6144),d));b.branch(b.eq(p,b.c(0)),"page_absent",[b.v.expected,b.v.page,b.v.seen,h],"page_hold",[b.v.expected,b.v.page,b.v.seen,p,h]);});
block("page_absent",["expected","page","seen","hold"],b=>b.branch(b.eq(b.v.hold,b.c(0)),"page_next",[b.v.expected,b.v.page,b.v.seen],"unchanged",[]));
block("page_hold",["expected","page","seen","ptr","hold"],b=>{const row=b.call("so_slot_lookup",[b.v.s,b.c(6),b.v.hold]);b.branch(b.ne(row,b.c(0)),"page_hold_fields",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.hold,row],"unchanged",[]);});
block("page_hold_fields",["expected","page","seen","ptr","hold","row"],b=>{
 let rest=b.c(0);for(const off of [32,40,48,56])rest=b.calc("bit.or",rest,b.uget(b.add(b.v.row,b.c(off))));
 const okay=b.and(b.eq(rest,b.c(0)),b.eq(b.uget(b.add(b.v.row,b.c(24))),b.c(1))),storage=b.uget(b.add(b.v.row,b.c(16)));
 b.branch(okay,"page_storage",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.hold,storage],"unchanged",[]);
});
block("page_storage",["expected","page","seen","ptr","hold","storage"],b=>{const row=b.call("so_storage_live",[b.v.s,b.v.storage]);b.branch(b.ne(row,b.c(0)),"page_storage_fields",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.hold,row],"unchanged",[]);});
block("page_storage_fields",["expected","page","seen","ptr","hold","row"],b=>{
 let okay=b.eq(b.uget(b.add(b.v.row,b.c(24))),b.c(172032));
 for(const [off,want]of[[32,172032],[40,1],[48,1],[56,0]])okay=b.and(okay,b.eq(b.uget(b.add(b.v.row,b.c(off))),b.c(want)));
 const address=b.add(b.c("9223372036854775808"),b.uget(b.add(b.v.row,b.c(16))));okay=b.and(okay,b.eq(address,b.v.ptr));
 b.branch(okay,"unique",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.hold,b.c(0)],"unchanged",[]);
});
block("unique",["expected","page","seen","ptr","hold","prior"],b=>b.branch(b.lt(b.v.prior,b.v.page),"unique_prior",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.hold,b.v.prior],"descriptors",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.c(0)]));
block("unique_prior",["expected","page","seen","ptr","hold","prior"],b=>{
 const d=b.mul(b.v.prior,b.c(8)),p=b.get(b.add(b.c(4096),d)),h=b.get(b.add(b.c(6144),d));
 b.branch(b.or(b.eq(p,b.v.ptr),b.eq(h,b.v.hold)),"unchanged",[],"unique",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.hold,b.add(b.v.prior,b.c(1))]);
});
block("descriptors",["expected","page","seen","ptr","node"],b=>b.branch(b.lt(b.v.node,b.c(256)),"descriptor",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.v.node],"page_next",[b.v.expected,b.v.page,b.add(b.v.seen,b.c(1))]));
block("descriptor",["expected","page","seen","ptr","node"],b=>{
 const p=b.add(b.v.ptr,b.mul(b.v.node,b.c(672)));let bits=b.c(0);
 for(const off of [200,208,240,304,312,400,432,600])bits=b.calc("bit.or",bits,b.get(b.add(p,b.c(off))));
 b.branch(b.eq(bits,b.c(0)),"descriptors",[b.v.expected,b.v.page,b.v.seen,b.v.ptr,b.add(b.v.node,b.c(1))],"unchanged",[]);
});
block("page_next",["expected","page","seen"],b=>b.jump("pages",[b.v.expected,b.add(b.v.page,b.c(1)),b.v.seen]));
block("pages_complete",["expected","seen"],b=>b.branch(b.eq(b.v.expected,b.v.seen),"release",[b.c(0)],"unchanged",[]));
block("release",["page"],b=>b.branch(b.lt(b.v.page,b.c(256)),"release_page",[b.v.page],"finish",[]));
block("release_page",["page"],b=>{const d=b.mul(b.v.page,b.c(8)),h=b.get(b.add(b.c(6144),d));b.branch(b.ne(h,b.c(0)),"release_lookup",[b.v.page,h],"release_next",[b.v.page]);});
block("release_lookup",["page","hold"],b=>{const h=b.call("so_slot_lookup",[b.v.s,b.c(6),b.v.hold]);b.branch(b.ne(h,b.c(0)),"release_storage",[b.v.page,h],"error",[]);});
block("release_storage",["page","h"],b=>{const token=b.uget(b.add(b.v.h,b.c(16))),row=b.call("so_storage_live",[b.v.s,token]);b.branch(b.ne(row,b.c(0)),"release_extent",[b.v.page,b.v.h,row],"error",[]);});
block("release_extent",["page","h","row"],b=>{const at=b.uget(b.add(b.v.row,b.c(16))),n=b.uget(b.add(b.v.row,b.c(32))),result=b.call("so_extent_release",[b.v.s,at,n]);b.branch(b.eq(result,b.c(0)),"release_rows",[b.v.page,b.v.h,b.v.row],"error",[]);});
block("release_rows",["page","h","row"],b=>{
 b.call("so_fill_range",[b.v.s,b.add(b.v.row,b.c(8)),b.c(56),b.c(0)]);
 b.call("so_fill_range",[b.v.s,b.add(b.v.h,b.c(8)),b.c(56),b.c(0)]);
 const d=b.mul(b.v.page,b.c(8));b.call("putw",[b.v.s,b.add(b.c(4096),d),b.c(0)]);b.call("putw",[b.v.s,b.add(b.c(6144),d),b.c(0)]);b.jump("release_next",[b.v.page]);
});
block("release_next",["page"],b=>b.jump("release",[b.add(b.v.page,b.c(1))]));
block("finish",[],b=>{
 const reset=b.get(b.c(32)),sealed=b.op("u64","select("+b.eq(reset,b.c(0))+","+b.c(1)+","+reset+")");b.call("putw",[b.v.s,b.c(32),sealed]);
 b.call("putw",[b.v.s,b.c(8),b.c(1)]);b.jump("unchanged",[]);
});
block("error",[],b=>{b.call("terror",[b.v.s,b.c(9)]);b.lines.push("  jump b63("+[b.v.r,b.v.o,b.v.s,b.v.t].join(",")+")");});
block("unchanged",[],b=>{const result=b.op("u32",'int.cast('+b.v.length+') {"mode":"wrap"}');b.lines.push("  ret("+result+")");});
const replacement="block b64(v914:readbuf,v915:mutbuf,v916:mutbuf,v917:mutbuf,v922:u64)\n  jump eg_frame(v914,v915,v916,v917,v922)\n"+blocks.join("")+"end\n";
const after=before.replace(anchor,replacement);if(after.replace(replacement,anchor)!==before)throw Error("complete inverse");
return{before,after,anchor,replacement,added_blocks:blocks.length,emitted_ssa:serial};
}

