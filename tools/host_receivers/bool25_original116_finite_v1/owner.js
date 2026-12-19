function createBool25OwnerDecoder(S) {
 "use strict";
 const {need,bigint,integer,same,words,hex}=S,BASE=139264,TAG=1n<<63n;
 const SOURCE={bytes:11275915,sha256:"b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"};
 const INITIAL={bytes:305808,sha256:"78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a"};
 const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 const strings=a=>a.map(x=>x.toString());
 class Memory {
  constructor(raw){
   need(raw instanceof Uint8Array&&raw.length>BASE+128&&raw.length<=67108864,"whole original bounded Owner bytes");this.raw=raw;
   need(hex(raw.subarray(64,72))==="485453494e543032"&&hex(raw.subarray(BASE,BASE+8))==="48544f53494e3032"&&this.q(BASE+8)===2n,"complete exact original Owner headers");
   this.slots=integer(this.q(BASE+16),4,65536,"original Owner slot count");this.pool=integer(this.q(BASE+24),0,67108864,"original Owner pool bytes");
   this.start=BASE+144+552*this.slots;need(this.start+this.pool===raw.length,"entire original Owner extent");
  }
  q(at){return S.q(this.raw,at);}
  words(at,n){return words(this.raw,at,n);}
  row(kind,token){
   token=bigint(token);need(Number.isInteger(kind)&&kind>=1&&kind<=8&&token>=0n&&token<1n<<64n,"whole typed original token");
   const slot=integer(token&0xffffffn,1,this.slots,"original token slot");
   need((token>>24n&255n)===BigInt(kind),"original exact object kind");
   const row=this.words(BASE+128+((kind-1)*this.slots+slot-1)*64,8);
   need(row[0]===(token>>32n)&&row[1]===1n,"live exact original token generation");return row;
  }
  node(index){
   index=bigint(index);need(index>0n&&index<this.q(8),"original live descriptor index bound");
   const page=this.q(4096+8*integer(index>>8n,0,255,"original descriptor page index"));
   need((page&TAG)!==0n,"logical original descriptor page tag");
   const at=this.start+integer(page&(TAG-1n),0,this.pool,"descriptor page pool offset")+672*integer(index&255n,0,255,"descriptor in page");
   return this.words(at,84);
  }
  publicNode(token){
   token=bigint(token);const row=this.row(1,token),d=this.node(row[6]);
   need(d[24]===token&&d[25]===1n&&d[30]===1n,"original canonical public handle and owned reference");return row[6];
  }
  storage(token){
   const row=this.row(2,token),at=this.start+integer(row[2],0,this.pool,"Storage pool offset");
   need(row[3]<=row[4]&&at>=this.start&&BigInt(at)+row[4]<=BigInt(this.raw.length)&&row[5]>0n&&row[7]===0n,"entire original live Storage allocation");
   return{row,raw:this.raw.subarray(at,at+integer(row[3],0,this.pool,"Storage logical byte extent"))};
  }
  capture(token){
   token=bigint(token);const tr=this.row(1,token),node=this.publicNode(token),d=this.node(node);
   const rank=integer(d[0],0,64,"finite original rank"),dtype=integer(d[72],0,2,"finite Bool I64 F32 dtype");
   need(d[24]===token&&d[30]===1n&&d[38]===1n&&d[40]>0n,"whole original no-history descriptor");
   const width=[4,1,8][dtype],{row:sw,raw:physical}=this.storage(d[27]),vw=this.row(3,d[28]);
   need(d[29]%BigInt(width)===0n&&physical.length%width===0&&vw[3]>0n,"aligned whole original data and live Version");
   need(same(tr.slice(2),[d[27],d[28],d[29],sw[3]>d[29]?sw[3]-d[29]:0n,node,0n]),"every original Tensor row field");
   need(d[2]===TAG+sw[2]+d[29],"entire logical pointer binds Storage");
   let shape,strides,geometry=null;
   if(rank<=4){shape=d.slice(12,12+rank);strides=d.slice(16,16+rank);}
   else{
    const hold=this.row(6,d[13]),{row:gs,raw:gr}=this.storage(hold[2]),extent=64+16*rank;
    need(gr.length===extent,"entire original extended geometry extent");
    const gw=words(gr,0,extent/8);
    need(same(d.slice(12,20),[5931051888428469041n,d[13],BigInt(extent),node,d[40],BigInt(rank),0n,0n]),"every original extended descriptor union word");
    need(same(hold.slice(3),[1n,4n,node,d[40],BigInt(extent)]),"every original geometry Hold field");
    need(same(gw.slice(0,8),[5931051888428470065n,1n,BigInt(rank),node,d[40],d[1],BigInt(extent),0n]),"every original extended geometry header word");
    shape=gw.slice(8,8+rank);strides=gw.slice(8+rank);
    geometry={hold:d[13].toString(),hold_row:strings(hold),storage:hold[2].toString(),storage_row:strings(gs),complete_bytes_hex:hex(gr)};
    need(same(gs.slice(3),[BigInt(extent),BigInt(extent),1n,1n,0n]),"whole exclusive original geometry Storage");
   }
   const count=shape.reduce((a,b)=>a*b,1n);need(count===d[1]&&count>=0n&&count<=10000n,"entire original finite shape product and cap");
   const n=Number(count),logical=new Uint8Array(n*width);
   for(let index=0;index<n;index++){
    let remaining=BigInt(index),at=d[29];
    for(let axis=rank-1;axis>=0;axis--){need(shape[axis]>0n,"nonempty original indexed axis");at+=(remaining%shape[axis])*strides[axis]*BigInt(width);remaining/=shape[axis];}
    need(remaining===0n&&at>=0n&&at+BigInt(width)<=BigInt(physical.length),"entire original strided gather bound");
    logical.set(physical.subarray(Number(at),Number(at)+width),index*width);
   }
   need(d[51]===0n&&d[83]===0n,"fixed original literals are owning and not base views");
   const query=[1n,BigInt(dtype),BigInt(rank),d[1],d[29]/BigInt(width),sw[3]/BigInt(width),d[27],d[28],vw[2],d[4],d[51],0n,rank>4?d[13]:0n,rank>4?d[14]:0n,...shape,...strides];
   const shapeNumbers=shape.map(x=>integer(x)),strideNumbers=strides.map(x=>integer(x));
   const complete={handle:token.toString(),node:node.toString(),complete_descriptor_words:strings(d),complete_tensor_row:strings(tr),complete_storage_row:strings(sw),complete_Version_row:strings(vw),rank,dtype,width,numel:count.toString(),shape:shapeNumbers,strides:strideNumbers,offset_bytes:d[29].toString(),requires_grad:d[4].toString(),physical_hex:hex(physical),logical_hex:hex(logical),geometry,complete_expected_public_query:strings(query),retained_enabled:0};
   const comparison={dtype:["torch.float32","torch.bool","torch.int64"][dtype],element_size:width,shape:shapeNumbers,strides:strideNumbers,numel:n,storage_bytes:integer(sw[3]),storage_offset_elements:integer(d[29]/BigInt(width)),version:integer(vw[2]),requires_grad:d[4]!==0n,is_leaf:d[5]===0n,is_view:d[51]!==0n,logical_bytes:logical.length,logical_bytes_hex:hex(logical),storage_bytes_hex:hex(physical),grad_fn:d[5]===0n?null:"NATIVE_HISTORY_PRESENT",native_node:integer(node),native_public_token:integer(token),native_incarnation:integer(d[40]),native_storage_id:integer(d[27]),native_version_id:integer(d[28])};
   const expected=Array(84).fill(0n);expected.splice(0,3,BigInt(rank),count,TAG+sw[2]+d[29]);expected[8]=node;
   if(rank<=4){expected.splice(12,rank,...shape);expected.splice(16,rank,...strides);}else expected.splice(12,8,...d.slice(12,20));
   expected.splice(24,7,token,1n,0n,d[27],d[28],d[29],1n);expected[38]=1n;expected[40]=d[40];expected[72]=BigInt(dtype);
   need(same(d,expected)&&same(vw.slice(2),[0n,1n,0n,0n,0n,0n])&&same(sw.slice(5),[1n,1n,0n]),"all84 original no-history descriptor words and exclusive Storage Version");
   need(FIELDS.every(k=>Object.hasOwn(comparison,k)),"all original14 Tensor fields");return{complete,comparison};
  }
  empty(){
   const pages=[],stores=new Set(),holds=new Set(),limit=integer(this.q(8),1,65536,"complete final descriptor census");
   for(let page=0;page<Math.floor((limit+255)/256);page++){
    const pointer=this.q(4096+8*page),ht=this.q(6144+8*page);
    if(limit===1&&pointer===0n&&ht===0n)continue;
    const hold=this.row(6,ht),{row:storage}=this.storage(hold[2]);
    need((pointer&TAG)!==0n&&same(hold.slice(3),[1n,0n,0n,0n,0n])&&same(storage.slice(2),[pointer&(TAG-1n),172032n,172032n,1n,1n,0n]),"entire original permanent page Hold and Storage");
    stores.add(hold[2].toString());holds.add(ht.toString());pages.push({page,pointer:pointer.toString(),hold:ht.toString(),hold_row:strings(hold),storage:hold[2].toString(),storage_row:strings(storage)});
   }
   const tables={};
   for(let kind=1;kind<=8;kind++){
    const found={};
    for(let slot=1;slot<=this.slots;slot++){
     const row=this.words(BASE+128+((kind-1)*this.slots+slot-1)*64,8);
     need(row[1]===0n||row[1]===1n,"entire object table live domain");
     if(row[1]===1n){need(row[0]>0n&&row[0]<=0xffffffffn,"every original live generation");found[((row[0]<<32n)|(BigInt(kind)<<24n)|BigInt(slot)).toString()]=strings(row);}
    }
    const expected=kind===2?stores:kind===6?holds:new Set();
    need(same(Object.keys(found).sort(),[...expected].sort()),"entire original empty reverse-owned table "+kind);tables[String(kind)]=found;
   }
   for(let index=1;index<limit;index++){const d=this.node(BigInt(index));need(d[38]===0n&&[11,25,26,30,38,39,45,48,49,50,75,83].every(i=>d[i]===0n),"all retired descriptor ownership fields no hidden live Tensor");}
   return{seen:{},slots:this.slots,pool:this.pool,start:this.start,complete_eight_tables:tables,complete_page_pairs:pages,live_nodes:[]};
  }
 }
 return Object.freeze({Memory,SOURCE,INITIAL,FIELDS});
}
