function captureExplicitRetained3424Tensor(raw,handle,expectedRetainedFlag) {
 const need=(v,m)=>{if(!v)throw Error("complete tensor capture: "+m);},B=139264,TAG=1n<<63n,MASK=TAG-1n;
 const q=at=>{at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"entire u64 extent");let x=0n;for(let j=7;j>=0;j--)x=x*256n+BigInt(raw[at+j]);return x;};
 const words=(at,n)=>Array.from({length:n},(_,i)=>q(Number(at)+8*i)),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),eq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 need(q(64)===3616483195992888392n&&q(B)===3616476577615795272n&&q(B+8)===2n,"exact whole Owner header");
 const slots=Number(q(B+16)),pool=Number(q(B+24)),dataBase=B+144+552*slots;
 need(slots>=4&&slots<=65536&&dataBase+pool===raw.length,"entire memory layout");
 const row=(kind,token)=>{token=BigInt(token);const slot=Number(token&0xffffffn);need((token>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"typed token and slot");const at=B+128+((kind-1)*slots+slot-1)*64,v=words(at,8);need(v[0]===token>>32n&&v[1]===1n,"live exact generation");return{at,words:v};};
 need(expectedRetainedFlag===0||expectedRetainedFlag===1,"explicit exact expected retention flag");
 const tensor=row(1,handle),node=tensor.words[6];need(node>0n&&node<q(8),"live descriptor index");
 const page=q(4096+8*Number(node>>8n));need((page&TAG)!==0n,"page pointer logical tag");
 const at=dataBase+Number(page&MASK)+672*Number(node&255n),d=words(at,84);
 const rank=Number(d[0]),dtype=Number(d[72]),width=dtype===0?4:(dtype===4||dtype===2)?8:dtype===1?1:0;
 need(width>0&&rank>=0&&rank<=64&&d[24]===BigInt(handle)&&d[30]===1n&&d[38]===1n&&d[40]>0n,"full live typed descriptor");
 const storage=row(2,d[27]),version=row(3,d[28]),sw=storage.words,vw=version.words;
 const start=dataBase+Number(sw[2]);need(sw[3]<=sw[4]&&start>=dataBase&&start+Number(sw[4])<=raw.length&&sw[5]>0n&&sw[7]===0n,"complete storage allocation bounds");
 const physical=raw.slice(start,start+Number(sw[3]));need(d[29]%BigInt(width)===0n&&physical.length%width===0&&vw[3]>0n,"aligned element and live Version counts");
 need(eq(tensor.words.slice(2),[d[27],d[28],d[29],sw[3]>=d[29]?sw[3]-d[29]:0n,node,BigInt(expectedRetainedFlag)]),"all Tensor ABI fields and exact expected retention word bound to descriptor");
 if(expectedRetainedFlag===1)need(d[4]===1n&&d[5]===25n,"enabled fixture is exactly requires-grad matmul");
 need(d[2]===TAG+sw[2]+d[29],"complete logical pointer matches actual storage");
 let shape,strides,geometry=null;
 if(rank<=4){shape=d.slice(12,12+rank);strides=d.slice(16,16+rank);}
 else {
  const hold=row(6,d[13]),gs=row(2,hold.words[2]),gb=64+16*rank,gstart=dataBase+Number(gs.words[2]),graw=raw.slice(gstart,gstart+Number(gs.words[3]));
  need(graw.length===gb,"complete geometry byte extent");
  const gw=words(gstart,gb/8);
  need(eq(d.slice(12,20),[5931051888428469041n,d[13],BigInt(gb),node,d[40],BigInt(rank),0n,0n]),"all extended descriptor geometry words");
  need(eq(hold.words.slice(3),[1n,4n,node,d[40],BigInt(gb)]),"complete geometry Hold fields");
  need(eq(gw.slice(0,8),[5931051888428470065n,1n,BigInt(rank),node,d[40],d[1],BigInt(gb),0n]),"complete geometry header");
  shape=gw.slice(8,8+rank);strides=gw.slice(8+rank);geometry={hold:String(d[13]),hold_row:hold.words.map(String),storage:String(hold.words[2]),storage_row:gs.words.map(String),complete_bytes_hex:hex(graw)};
 }
 need(shape.reduce((x,y)=>x*y,1n)===d[1],"entire logical shape product");
 const count=Number(d[1]);need(Number.isSafeInteger(count)&&count<=10000,"finite complete materialization cap");
 const logical=new Uint8Array(count*width);
 for(let i=0;i<count;i++){let n=BigInt(i),from=d[29];for(let axis=rank-1;axis>=0;axis--){need(shape[axis]>0n,"nonempty indexed axis");from+=(n%shape[axis])*strides[axis]*BigInt(width);n/=shape[axis];}need(n===0n&&from+BigInt(width)<=BigInt(physical.length),"full strided logical read bounds");logical.set(physical.slice(Number(from),Number(from)+width),i*width);}
 need(d[51]===0n||d[51]===1n,"exact public view-flag domain; all84 words retained for original Owner audit");
 let baseHandle=0n,baseView=null;
 if(d[51]===1n){
  need(d[83]===1n&&d[80]>0n&&d[80]<q(8)&&d[81]>0n,"normal view has exact private base node/generation");
  const baseNode=d[80],basePage=q(4096+8*Number(baseNode>>8n));
  need((basePage&TAG)!==0n,"complete base descriptor page pointer");
  const baseAt=dataBase+Number(basePage&MASK)+672*Number(baseNode&255n),bd=words(baseAt,84);
  need(bd[40]===d[81]&&bd[40]<d[40]&&bd[30]===1n&&bd[38]===1n&&bd[75]>0n,"live earlier exact-generation held base descriptor");
  need(bd[51]===0n&&bd[83]===0n&&bd[72]===d[72]&&bd[27]===d[27]&&bd[28]===d[28],"base is owning with identical dtype Storage and Version");
  const bt=row(1,bd[24]);need(bt.words[6]===baseNode&&bt.words[2]===bd[27]&&bt.words[3]===bd[28]&&bt.words[4]===bd[29],"entire live public base Tensor binding");
  baseHandle=bd[24];baseView={handle:String(baseHandle),node:String(baseNode),descriptor_offset:baseAt,complete_descriptor_words:bd.map(String),complete_tensor_row:bt.words.map(String)};
 }else need(d[83]===0n,"normal owning tensor has no private view flags");
 const query=[1n,BigInt(dtype),BigInt(rank),d[1],d[29]/BigInt(width),sw[3]/BigInt(width),d[27],d[28],vw[2],d[4],d[51],baseHandle,rank>4?d[13]:0n,rank>4?d[14]:0n,...shape,...strides];
 return {retained_enabled:expectedRetainedFlag,handle:String(handle),node:String(node),descriptor_offset:at,complete_descriptor_words:d.map(String),complete_tensor_row:tensor.words.map(String),complete_storage_row:sw.map(String),complete_Version_row:vw.map(String),rank,dtype,width,numel:String(d[1]),shape:shape.map(Number),strides:strides.map(Number),offset_bytes:String(d[29]),requires_grad:String(d[4]),physical_hex:hex(physical),logical_hex:hex(logical),geometry,complete_expected_public_query:query.map(String),complete_normal_view_base:baseView,capture_scope:"All84 descriptor words and entire Tensor/Storage/Version/geometry bytes. Other live Owner objects remain in the complete state witness and are checked by original public53, not inferred absent here."};
}