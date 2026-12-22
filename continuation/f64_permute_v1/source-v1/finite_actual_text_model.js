"use strict";
function permuteFiniteModel(component,support) {
 const sources={};for(const row of support.functions)sources[row.name]=row.complete_body;for(const row of component.complete_replacements)sources[row.name]=row.complete_after;
 sources["original:sd_permute_tensor"]=component.complete_replacements.find(r=>r.name==="sd_permute_tensor").complete_before;
 sources["historical:f64permview_source_v1"]="fn f64permview_source_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64)\n  pv1:u64 = call(s,node) {\"function\":\"f64cloneview_parent_v1\"}\n  pv2:u64 = const() {\"value\":1}\n  pv3:bool = compare.eq(pv1,pv2)\n  branch pv3 layout(s,node) permutation(s,node)\nblock layout(ls:mutbuf,ln:u64)\n  pv4:u64 = const() {\"value\":408}\n  pv5:u64 = call(ls,ln,pv4) {\"function\":\"cumprodad3845_field\"}\n  pv6:u64 = const() {\"value\":0}\n  pv7:bool = compare.eq(pv5,pv6)\n  pv8:u64 = const() {\"value\":664}\n  pv9:u64 = call(ls,ln,pv8) {\"function\":\"cumprodad3845_field\"}\n  pv10:u64 = const() {\"value\":0}\n  pv11:bool = compare.eq(pv9,pv10)\n  pv12:u64 = call(ls,ln) {\"function\":\"is_dense\"}\n  pv13:u64 = const() {\"value\":1}\n  pv14:bool = compare.eq(pv12,pv13)\n  pv15:bool = bool.and(pv7,pv11)\n  pv16:bool = bool.and(pv15,pv14)\n  pv17:u64 = const() {\"value\":1}\n  pv18:u64 = const() {\"value\":0}\n  pv19:u64 = select(pv16,pv17,pv18)\n  ret(pv19)\nblock permutation(pms:mutbuf,pmn:u64)\n  pm_valid:u64 = call(pms,pmn) {\"function\":\"f64permview_valid_v1\"}\n  pm_one:u64 = const() {\"value\":1}\n  pm_ok:bool = compare.eq(pm_valid,pm_one)\n  branch pm_ok unique(pms,pmn) no()\nblock unique(pus:mutbuf,pun:u64)\n  pu_unique:u64 = call(pus,pun) {\"function\":\"f64stridedview_unique_v1\"}\n  ret(pu_unique)\nblock no()\n  pv20:u64 = const() {\"value\":0}\n  ret(pv20)\nend\n";
 const parsed=new Map(),executed=new Set(),primitives=new Set();let operations=0,checks=0;const cases=[];
 const check=(ok,msg)=>{checks++;if(!ok)throw Error(msg);};
 const mask=(1n<<64n)-1n,wrap=x=>x&mask;
 function parse(text){const lines=text.trimEnd().split("\n"),h=lines[0].match(/^fn ([^(]+)\(([^)]*)\).* entry\(([^)]+)\)$/),blocks=new Map();if(!h)throw Error("actual body header");let block;
  for(const line of lines.slice(1)){const m=line.match(/^block ([^(]+)\(([^)]*)\)$/);if(m){block={parameters:m[2]?m[2].split(",").map(p=>p.split(":")[0]):[],lines:[]};blocks.set(m[1],block);}else if(line!=="end")block.lines.push(line.trim());}return {entry:h[3],blocks};}
 function run(name,values,M){
  if(!(name in sources)){primitives.add(name);return primitive(name,values,M);}
  executed.add(name);let p=parsed.get(name);if(!p){p=parse(sources[name]);parsed.set(name,p);}let label=p.entry,bindings=values;
  for(;;){const b=p.blocks.get(label);if(!b||b.parameters.length!==bindings.length)throw Error("block ABI "+name);const env=new Map(b.parameters.map((n,i)=>[n,bindings[i]]));let next=false;
   const args=t=>t?t.split(",").map(n=>{if(!env.has(n))throw Error("scope "+n);return env.get(n);}):[];
   for(const line of b.lines){if(++operations>30000000)throw Error("finite instruction bound");let m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);if(m){const yes=env.get(m[1]);label=yes?m[2]:m[4];bindings=args(yes?m[3]:m[5]);next=true;break;}
    m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){label=m[1];bindings=args(m[2]);next=true;break;}
    m=line.match(/^ret\(([^)]*)\)$/);if(m)return args(m[1])[0];
    m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);if(!m)throw Error("instruction "+line);const [,out,,op,argtext,meta]=m,a=args(argtext);let value;
    if(op==="const"){const x=meta.match(/"value":\s*(\d+)/);if(!x)throw Error("exact unsigned literal");value=BigInt(x[1]);}
    else if(op==="call")value=run(JSON.parse(meta).function,a,M);
    else if(op==="compare.eq")value=a[0]===a[1];else if(op==="compare.ne")value=a[0]!==a[1];
    else if(op==="compare.lt")value=a[0]<a[1];else if(op==="compare.le")value=a[0]<=a[1];else if(op==="compare.gt")value=a[0]>a[1];else if(op==="compare.ge")value=a[0]>=a[1];
    else if(op==="bool.and")value=a[0]&&a[1];else if(op==="bool.or")value=a[0]||a[1];
    else if(op==="int.add.wrap")value=wrap(a[0]+a[1]);else if(op==="int.sub.wrap")value=wrap(a[0]-a[1]);else if(op==="int.mul.wrap")value=wrap(a[0]*a[1]);
    else if(op==="bit.and")value=a[0]&a[1];else if(op==="bit.or")value=a[0]|a[1];else if(op==="bit.xor")value=a[0]^a[1];
    else if(op==="int.shl.checked"){if(a[1]>=64n)throw Error("checked shift");value=wrap(a[0]<<a[1]);}
    else if(op==="select")value=a[0]?a[1]:a[2];else throw Error("unmodelled intrinsic "+op);env.set(out,value);
   }if(!next)throw Error("missing terminator");
  }
 }
 function memory(){return {words:new Map(),nodes:new Set(),slots:new Map(),storage:new Map(),versions:new Map(),gradients:new Map(),retained:new Map(),calls:[],next:10240n,nextStorage:1n};}
 const get=(M,a)=>M.words.get(a)||0n,put=(M,a,v)=>{M.words.set(a,wrap(v));return 1n;};
 const field=(M,n,o)=>get(M,n+BigInt(o));
 const shape=(M,n)=>Array.from({length:Number(field(M,n,0))},(_,i)=>Number(field(M,n,96+i*8)));
 const strides=(M,n)=>Array.from({length:Number(field(M,n,0))},(_,i)=>Number(field(M,n,128+i*8)));
 const dense=sh=>{let stride=1;return sh.map((_,i)=>{let p=1;for(let j=i+1;j<sh.length;j++)p*=Math.max(sh[j],1);return p;});};
 function address(M,n,i){let index=Number(i),offset=0;const sh=shape(M,n),st=strides(M,n);for(let d=sh.length-1;d>=0;d--){if(!sh[d])throw Error("empty address");offset+=(index%sh[d])*st[d];index=Math.floor(index/sh[d]);}if(index)throw Error("logical address bound");return field(M,n,16)+BigInt(offset*8);}
 function alloc(M,sh,req=0n,dtype=4n,words=null,own=true){
  const n=M.next;M.next+=1024n;M.nodes.add(n);put(M,n,BigInt(sh.length));const count=sh.reduce((a,b)=>a*b,1);put(M,n+8n,BigInt(count));put(M,n+32n,req);put(M,n+64n,n);put(M,n+192n,n);put(M,n+200n,2n);put(M,n+208n,1n);put(M,n+240n,1n);put(M,n+320n,n/1024n);put(M,n+576n,dtype);
  const st=dense(sh);for(let i=0;i<sh.length;i++){put(M,n+96n+BigInt(i*8),BigInt(sh[i]));put(M,n+128n+BigInt(i*8),BigInt(st[i]));}
  M.slots.set(n,50000000n+n);if(own){const id=M.nextStorage++;const sr=100000000n+id*128n,data=1000000000n+id*65536n,version=1000000n+id;M.storage.set(id,{row:sr,data,refs:1});M.versions.set(version,{epoch:0n,refs:1});put(M,sr+24n,BigInt(count*8));put(M,n+16n,data);put(M,n+216n,id);put(M,n+224n,version);for(let i=0;i<count;i++)put(M,data+BigInt(i*8),words?words[i]:0n);}return n;
 }
 function validGeometry(M,n){if(!M.nodes.has(n))return false;const sh=shape(M,n);return sh.length<=4&&field(M,n,8)===BigInt(sh.reduce((a,b)=>a*b,1))&&field(M,n,32)<=1n&&M.storage.has(field(M,n,216))&&M.versions.has(field(M,n,224));}
 function isDense(M,n){const sh=shape(M,n),st=strides(M,n);if(sh.some(x=>x===0))return true;let want=1;for(let i=sh.length-1;i>=0;i--){if(sh[i]!==1&&st[i]!==want)return false;want*=sh[i];}return true;}
 function words(M,n){return Array.from({length:Number(field(M,n,8))},(_,i)=>get(M,address(M,n,BigInt(i))));}
 const toHex=a=>a.map(x=>x.toString(16).padStart(16,"0"));
 function fromNumber(n){const b=new ArrayBuffer(8),v=new DataView(b);v.setFloat64(0,n,true);return v.getBigUint64(0,true);}
 function toNumber(n){const b=new ArrayBuffer(8),v=new DataView(b);v.setBigUint64(0,n,true);return v.getFloat64(0,true);}
 function primitive(name,a,M){
  const s=a[0],n=a[1];M.calls.push(name);
  if(name==="dptr")return M.nodes.has(n)?n:0n;
  if(name==="getw"||name==="main3884calls_getw_41"||name==="main3884calls_getw_18"||name==="so_uget")return get(M,n);
  if(name==="putw"||name==="so_uput")return put(M,n,a[2]);
  if(name==="cumprodad3845_field")return get(M,n+a[2]);
  if(name==="terror"){if(get(M,0n)===0n)put(M,0n,n);return 0n;}
  if(name==="to_view_public")return validGeometry(M,n)?n:0n;
  if(name==="rankn_previous_valid")return validGeometry(M,n)?n:0n;
  if(name==="tensor_dtype")return field(M,n,576);
  if(name==="f64ad_geometry")return validGeometry(M,n)&&field(M,n,576)===4n&&field(M,n,64)===n?1n:0n;
  if(name==="f64ad_binding_valid")return M.nodes.has(n)?1n:0n;
  if(name==="f64leafviewad_previous_leaf_valid_v1")return validGeometry(M,n)&&field(M,n,32)===1n&&field(M,n,40)===0n&&field(M,n,408)===0n&&field(M,n,664)===0n&&field(M,n,8)<=256n?1n:0n;
  if(name==="f64mmad2806_clone_valid")return validGeometry(M,n)&&field(M,n,32)===1n&&field(M,n,40)===17n?1n:0n;
  if(name==="is_dense")return isDense(M,n)?1n:0n;
  if(name==="taddr")return address(M,n,a[2]);if(name==="tget")return get(M,address(M,n,a[2]));
  if(name==="tversion")return M.versions.get(field(M,n,224))?.epoch||0n;
  if(name==="memory_fill"){if(a[2]%8n)throw Error("word fill");for(let p=0n;p<a[2];p+=8n)put(M,n+p,a[3]);return 1n;}
  if(name==="typed_descriptor"){const sh=Array.from({length:Number(n)},(_,i)=>Number(get(M,a[2]+BigInt(i*8))));M.calls.push("allocator_requires="+a[3]);return alloc(M,sh,a[3],a[5],null,Boolean(a[4]));}
  if(name==="so_storage_retain"){const x=M.storage.get(n);if(!x)return 1n;x.refs++;return 0n;}
  if(name==="so_version_retain"){const x=M.versions.get(n);if(!x)return 1n;x.refs++;return 0n;}
  if(name==="so_storage_live")return M.storage.get(n)?.row||0n;
  if(name==="so_slot_lookup")return M.slots.get(a[2])||0n;
  if(name==="node_retain"){if(!M.nodes.has(n))return 0n;put(M,n+208n,field(M,n,208)+1n);return 1n;}
  if(name==="rankn_adview_common_private_base")return M.nodes.has(n)&&field(M,n,320)===a[2]?n:0n;
  if(name==="record"){put(M,n+40n,a[2]);put(M,n+48n,a[3]);put(M,n+56n,a[4]);put(M,n+72n,field(M,a[3],32));put(M,n+80n,a[4]?field(M,a[4],32):0n);if(a[3])primitive("node_retain",[M,a[3]],M);return 1n;}
  if(name==="f64ad_empty_like")return alloc(M,shape(M,n),0n,4n);
  if(name==="typed_store"){if(a[2]!==8n)throw Error("typed width");return put(M,n,a[3]);}
  if(name==="rankn_as_strided_vjp_overlap_add")return fromNumber(toNumber(a[0])+toNumber(a[1]));
  if(name==="f64binaryad_retain"){if(field(M,n,328)===1n){const x=words(M,a[2]),old=M.retained.get(n);M.retained.set(n,old?x.map((w,i)=>fromNumber(toNumber(old[i])+toNumber(w))):x);}return 1n;}
  if(name==="f64inplacead_gradient_layout")return JSON.stringify(shape(M,n))===JSON.stringify(shape(M,a[2]))?a[2]:0n;
  if(name==="f64savedfix_accumulate_body"){const x=words(M,a[2]),old=M.gradients.get(n);M.gradients.set(n,old?x.map((w,i)=>fromNumber(toNumber(old[i])+toNumber(w))):x);return 1n;}
  throw Error("undeclared model primitive "+name);
 }
 function permute(M,n,dims,old=false){put(M,0n,0n);dims.forEach((d,i)=>put(M,512n+BigInt(i*8),BigInt.asUintN(64,BigInt(d))));return run(old?"original:sd_permute_tensor":"sd_permute_tensor",[M,n,BigInt(dims.length),512n,544n,576n],M);}
 function alias(M,parent,sh,st,offset=0,tracked=true){const n=alloc(M,sh,0n,4n,null,false);check(run("bind_alias",[M,n,parent],M)===1n,"actual bind_alias");put(M,n+16n,field(M,parent,16)+BigInt(offset*8));put(M,n+232n,field(M,parent,232)+BigInt(offset*8));put(M,n+32n,tracked?1n:0n);for(let i=0;i<sh.length;i++)put(M,n+128n+BigInt(i*8),BigInt(st[i]));if(tracked)primitive("record",[M,n,44n,parent,0n],M);check(run("to_view_root_retain",[M,n,parent],M)===1n,"actual root retain");return n;}
 function describe(M,n){return {shape:shape(M,n),strides:strides(M,n),offset_bytes:String(field(M,n,232)),words:toHex(words(M,n)),storage:String(field(M,n,216)),version:String(field(M,n,224)),direct_parent:String(field(M,n,48)),retained_root:String(field(M,n,640))};}

 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const inputWords=n=>Array.from({length:n},(_,i)=>fromNumber(i+1));
 function evaluate(name,sh,dims,tracked=true,seedWords=null){
  const M=memory(),count=sh.reduce((a,b)=>a*b,1),root=alloc(M,sh,tracked?1n:0n,4n,inputWords(count));put(M,root+328n,1n);
  const out=permute(M,root,dims);check(out>0n&&get(M,0n)===0n,name+" native-text forward");const norm=dims.map(d=>d<0?d+sh.length:d),osh=norm.map(d=>sh[d]),ost=norm.map(d=>dense(sh)[d]);
  check(equal(shape(M,out),osh)&&equal(strides(M,out),ost),name+" normalized shape and strides");check(field(M,out,216)===field(M,root,216)&&field(M,out,224)===field(M,root,224)&&field(M,out,232)===field(M,root,232),name+" exact alias geometry");check(field(M,out,640)===root,name+" root hold");check(M.storage.get(field(M,root,216)).refs===2&&M.versions.get(field(M,root,224)).refs===2,name+" one alias reference increment");
  const indices=[];for(let i=0;i<count;i++){let x=i,original=0;for(let d=osh.length-1;d>=0;d--){const coord=x%osh[d];x=Math.floor(x/osh[d]);original+=coord*dense(sh)[norm[d]];}indices.push(original);}
  check(equal(toHex(words(M,out)),toHex(indices.map(i=>inputWords(count)[i]))),name+" logical sequence");
  let gradient=null;if(tracked){put(M,out+328n,1n);const incoming=seedWords||inputWords(count),seed=alloc(M,osh,0n,4n,incoming);check(run("f64permview_accumulate_v1",[M,out,seed],M)===1n,name+" actual-text reverse chain");const expected=Array(count).fill(0n);indices.forEach((at,i)=>expected[at]=incoming[i]);check(equal(toHex(M.gradients.get(root)),toHex(expected)),name+" inverse permutation words");check(equal(toHex(M.retained.get(out)),toHex(incoming)),name+" retained output words");gradient=toHex(M.gradients.get(root));}
  check(M.calls.filter(x=>x==="typed_descriptor").length===1&&M.calls.includes("allocator_requires=0"),name+" selected allocation starts without tracked F32 buffers");
  cases.push({name,classification:"NON_NATIVE_ACTUAL_TEXT_WITH_DECLARED_PRIMITIVES",output:describe(M,out),root_gradient:gradient});return {M,root,out};
 }
 evaluate("scalar-explicit-empty-axes",[],[],true,[0x8000000000000000n]);
 evaluate("rank1-negative-axis",[3],[-1]);
 evaluate("rank2-swap",[2,3],[1,0]);
 evaluate("rank3-mixed-negative",[2,2,3],[-1,0,1]);
 evaluate("rank4-mixed-negative",[2,1,2,3],[-1,0,-2,1]);
 evaluate("empty-rank3",[2,0,3],[2,0,1]);
 evaluate("plain-count257",[257],[0],false);
 evaluate("tracked-boundary256",[16,16],[1,0]);
 evaluate("raw-nonfinite-seed-payload",[2,3],[1,0],true,[0n,0x8000000000000000n,0x7ff8000000000042n,0x7ff0000000000000n,0xfff0000000000000n,1n]);
 {
  const M=memory(),root=alloc(M,[2,3],1n,4n,inputWords(6)),a=permute(M,root,[1,0]),b=permute(M,a,[1,0]),c=permute(M,b,[1,0]);
  for(const n of [a,b,c])put(M,n+328n,1n);
  const seed=alloc(M,[3,2],0n,4n,inputWords(6));check(run("f64permview_accumulate_v1",[M,c,seed],M)===1n,"three successive actual permutes reverse");
  check(field(M,c,48)===b&&field(M,b,48)===a&&field(M,a,48)===root,"all direct parents retained");
  check([a,b,c].every(n=>field(M,n,640)===root)&&field(M,root,600)===3n,"three flattened root references");
  check(equal(toHex(M.gradients.get(root)),toHex([1,3,5,2,4,6].map(fromNumber))),"three-level complete inverse");
  check(M.retained.has(a)&&M.retained.has(b)&&M.retained.has(c),"each retained direct parent observed");
  put(M,a+328n,2n);check(run("f64permview_valid_v1",[M,c],M)===0n,"deep malformed ancestor rejected before root pullback");
  cases.push({name:"three-permutes-complete-ancestor-validation",root_gradient:toHex(M.gradients.get(root)),all_direct_parents_retained:true,deep_corruption_rejected:true});
 }

 {
  const M=memory(),root=alloc(M,[6],1n,4n,inputWords(6));
  const parent=alias(M,root,[3,2],[1,3]);put(M,parent+328n,1n);
  const out=permute(M,parent,[-1,0]);put(M,out+328n,1n);check(out>0n&&field(M,out,48)===parent&&field(M,out,640)===root,"direct parent differs from flattened root");
  check(equal(toHex(words(M,out)),toHex(inputWords(6))),"noncontiguous inverse forward");
  const seed=alloc(M,[2,3],0n,4n,inputWords(6));check(run("f64permview_accumulate_v1",[M,out,seed],M)===1n,"noncontiguous parent reverse");
  check(equal(toHex(M.gradients.get(root)),toHex(inputWords(6))),"two view reverse reaches dense leaf");
  check(equal(toHex(M.retained.get(parent)),toHex([1,4,2,5,3,6].map(fromNumber))),"intermediate view logical gradient");
  check(run("f64permview_source_v1",[M,parent],M)===0n,"shared reshape selector rejects noncontiguous view");
  check(run("historical:f64permview_source_v1",[M,parent],M)===1n,"historical helper accepts the noncontiguous node");
  check(run("f64permview_source_v1",[M,out],M)===1n,"shared selector accepts fully validated dense view");
  cases.push({name:"composite-parent-root-separation-and-shared-selector-domain",output:describe(M,out),root_gradient:toHex(M.gradients.get(root)),parent_gradient:toHex(M.retained.get(parent)),historical_helper_domain_is_broader:true,actual_view_corruption_demonstrated:false});
 }
 {
  const M=memory(),root=alloc(M,[8],1n,4n,inputWords(8)),parent=alias(M,root,[2,2],[3,1],1);put(M,parent+328n,1n);
  const out=permute(M,parent,[1,0]);const seed=alloc(M,[2,2],0n,4n,inputWords(4));check(run("f64permview_accumulate_v1",[M,out,seed],M)===1n,"offset composite VJP");
  const expected=[0,1,3,0,2,4,0,0].map(fromNumber);check(equal(toHex(M.gradients.get(root)),toHex(expected)),"full root gradient and holes");check(field(M,out,232)===8n,"offset preserved");
  cases.push({name:"offset-subview-permute",output:describe(M,out),root_gradient:toHex(M.gradients.get(root))});
 }
 {
  const M=memory(),root=alloc(M,[2,3],1n,4n,inputWords(6)),clone=alloc(M,[2,3],1n,4n,inputWords(6));primitive("record",[M,clone,17n,root,0n],M);put(M,clone+328n,1n);
  const out=permute(M,clone,[1,0]),seed=alloc(M,[3,2],0n,4n,inputWords(6));check(run("f64permview_accumulate_v1",[M,out,seed],M)===1n,"clone rooted reverse");const expected=[1,3,5,2,4,6].map(fromNumber);check(equal(toHex(M.gradients.get(root)),toHex(expected))&&equal(toHex(M.retained.get(clone)),toHex(expected)),"clone and leaf words");
  cases.push({name:"clone-parent",output:describe(M,out),root_gradient:toHex(M.gradients.get(root))});
 }
 {
  const M=memory(),root=alloc(M,[2],1n,4n,inputWords(2)),parent=alias(M,root,[2,2],[0,1]),count=M.nodes.size;check(run("f64permview_valid_v1",[M,parent],M)===1n,"existing overlapping child itself remains valid");
  check(permute(M,parent,[1,0])===0n&&get(M,0n)===5n&&M.nodes.size===count,"tracked overlapping parent rejected before output allocation");cases.push({name:"tracked-overlapping-parent-explicitly-unsupported",status:5,native_qualification:false});
 }
 for(const [name,dims,status] of [["duplicate",[0,0],7],["positive-out-of-range",[2,0],2],["negative-out-of-range",[-3,0],2],["rank-count-mismatch",[0],7]]){
  const M=memory(),root=alloc(M,[2,3],1n,4n,inputWords(6)),size=M.nodes.size;check(permute(M,root,dims)===0n&&get(M,0n)===BigInt(status),name+" exact native-text status");check(M.nodes.size===size,name+" refusal precedes allocation");cases.push({name,status});
 }
 {
  const M=memory(),root=alloc(M,[257],1n,4n,inputWords(257));check(permute(M,root,[0])===0n&&get(M,0n)===5n,"tracked count257 boundary");cases.push({name:"tracked-count257-refusal",status:5});
 }
 for(const [name,offset,value] of [["self-parent",48,"self"],["wrong-root-incarnation",648,99999],["future-view-version",656,99],["forbidden-f32-gradient-buffer",160,1],["invalid-retain-flag",328,2]]){
  const M=memory(),root=alloc(M,[2,3],1n,4n,inputWords(6)),parent=alias(M,root,[3,2],[1,3]);put(M,parent+BigInt(offset),value==="self"?parent:BigInt(value));check(run("f64permview_valid_v1",[M,parent],M)===0n,name+" complete validation refuses");cases.push({name,accepted:false});
 }
 for(const dims of [[1,0],[-1,-2],[0,0],[2,0]]){
  const left=memory(),right=memory(),a=alloc(left,[2,3],1n,0n,inputWords(6)),b=alloc(right,[2,3],1n,0n,inputWords(6));
  const x=permute(left,a,dims,true),y=permute(right,b,dims,false);check(get(left,0n)===get(right,0n)&&Boolean(x)===Boolean(y),"unchanged F32 selector status");
  if(x)check(equal(describe(left,x),describe(right,y))&&field(left,x,176)===field(right,y,176)&&field(left,x,184)===field(right,y,184),"unchanged F32 geometry and packed axes");
  cases.push({name:"old-F32-control-"+dims.join(","),status:Number(get(right,0n)),output:y?describe(right,y):null});
 }
 return {schema:"heptatorch.native-permute.finite-actual-text-model.v1",classification:"NON_NATIVE_ACTUAL_TEXT_WITH_DECLARED_PRIMITIVES",checks,operations,cases,executed_complete_functions:[...executed].sort(),declared_model_primitives:[...primitives].sort(),actual_native:false,actual_Torch:false,actual_compiler:false,actual_allocator:false,actual_owner_transaction:false,limitations:["Uses exact candidate and fixed helper HIA bodies interpreted in JavaScript; not compiled HIA.","Descriptor allocation, object tables, geometry and leaf admission, retained/leaf gradient copies, and Owner state are explicitly bounded model primitives.","Storage/root reference bodies bind_alias/to_view_root_retain/to_view_base_node are actual text, but their object retain and private-base primitives are modeled.","No runtime Owner rollback, physical capability, allocator, complete AD graph, or fixed-Torch qualification follows from this finite model.","The historical shared-source helper accepts noncontiguous nodes. The complete current view function has an earlier is_contiguous guard; this helper-only comparison is not evidence that actual view executes an incorrect reshape."]};
}
return permuteFiniteModel;
