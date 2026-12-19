function observePortableOwner(raw,handles) {
 const need=(x,m)=>{if(!x)throw Error("portable Owner: "+m);},BASE=139264,TAG=1n<<63n,U=TAG-1n,UNION=5931051888428469041n,GEOMETRY=5931051888428470065n;
 const q=at=>{at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"whole word extent");let v=0n;for(let i=7;i>=0;i--)v=(v<<8n)|BigInt(raw[at+i]);return v;};
 const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),words=(at,n)=>Array.from({length:n},(_,i)=>q(at+8*i)),eq=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 need(q(64)===3616483195992888392n&&q(BASE)===3616476577615795272n&&q(BASE+8)===2n,"exact HIA Owner ABI");
 const slots=Number(q(BASE+16)),pool=Number(q(BASE+24)),start=BASE+144+552*slots;need(slots>=4&&slots<=65536&&start+pool===raw.length,"whole Owner extent");
 function row(kind,token){const slot=Number(token&0xffffffn);need((token>>24n&255n)===BigInt(kind)&&slot>0&&slot<=slots,"typed handle");const r=words(BASE+128+((kind-1)*slots+slot-1)*64,8);need(r[0]===token>>32n&&r[1]===1n,"live generation");return r;}
 function node(n){need(n>0n&&n<q(8),"descriptor index");const page=q(4096+8*Number(n>>8n));need((page&TAG)!==0n,"page tag");return words(start+Number(page&U)+672*Number(n&255n),84);}
 function storage(token){const r=row(2,token),at=start+Number(r[2]),bytes=Number(r[3]);need(r[5]>0n&&r[7]===0n&&r[4]>=r[3]&&at>=start&&at+Number(r[4])<=raw.length,"whole live storage span");return{row:r,bytes:raw.slice(at,at+bytes)};}
 const seen={},dataCounts={},versionCounts={},geometryHolds=new Set(),geometryStores=new Set(),dataStores=new Set();
 for(const ht of [...new Set(handles.map(String))]){
  const token=BigInt(ht),tr=row(1,token),n=tr[6],d=node(n),rank=Number(d[0]),dtype=Number(d[72]),width=dtype===4?8:dtype===0?4:[5,6].includes(dtype)?2:0;
  need(rank>=0&&rank<=64&&width>0&&d[24]===token&&d[25]===1n&&d[30]===1n&&d[38]===1n&&d[40]>0n,"exact public selected descriptor");
  const data=storage(d[27]),vr=row(3,d[28]);need(eq(tr.slice(2),[d[27],d[28],d[29],data.row[3]>=d[29]?data.row[3]-d[29]:0n,n,0n]),"all complete Tensor row fields");
  need(d[29]%BigInt(width)===0n&&vr[3]>0n&&eq(vr.slice(4),[0n,0n,0n,0n]),"aligned data and entire Version row");
  let shape,strides,geometry=null;
  if(rank<=4){shape=d.slice(12,12+rank);strides=d.slice(16,16+rank);}
  else {
   const gh=d[13],hr=row(6,gh),gs=storage(hr[2]),bytes=64+16*rank,gw=Array.from({length:bytes/8},(_,i)=>{let v=0n;for(let j=7;j>=0;j--)v=(v<<8n)|BigInt(gs.bytes[8*i+j]);return v;});
   need(eq(d.slice(12,20),[UNION,gh,BigInt(bytes),n,d[40],BigInt(rank),0n,0n]),"entire extended geometry union");
   need(eq(hr.slice(3),[1n,4n,n,d[40],BigInt(bytes)])&&gs.bytes.length===bytes&&eq(gs.row.slice(3),[BigInt(bytes),BigInt(bytes),1n,1n,0n]),"entire geometry ownership");
   need(eq(gw.slice(0,8),[GEOMETRY,1n,BigInt(rank),n,d[40],d[1],BigInt(bytes),0n]),"all eight geometry header words");
   shape=gw.slice(8,8+rank);strides=gw.slice(8+rank);need(!geometryHolds.has(String(gh))&&!geometryStores.has(String(hr[2])),"unique complete geometry objects");geometryHolds.add(String(gh));geometryStores.add(String(hr[2]));geometry={hold:gh,hold_row:hr,storage_token:hr[2],storage_row:gs.row,complete_bytes_hex:hex(gs.bytes)};
  }
  const count=shape.reduce((a,b)=>a*b,1n);need(count===d[1],"exact logical product");
  const expected=Array(84).fill(0n);expected[0]=BigInt(rank);expected[1]=count;expected[2]=TAG+data.row[2]+d[29];expected[4]=d[4];need(d[4]===0n||d[4]===1n,"bounded requires flag");expected[8]=n;
  if(rank<=4){shape.forEach((x,i)=>expected[12+i]=x);strides.forEach((x,i)=>expected[16+i]=x);}else d.slice(12,20).forEach((x,i)=>expected[12+i]=x);
  [token,1n,0n,d[27],d[28],d[29],1n].forEach((x,i)=>expected[24+i]=x);expected[38]=1n;expected[40]=d[40];expected[72]=BigInt(dtype);
  need(eq(d,expected),"all 84 no-history descriptor words");
  let logical=null;
  if(count<=10000n){const out=new Uint8Array(Number(count)*width);for(let i=0n;i<count;i++){let remain=i,at=d[29];for(let j=rank-1;j>=0;j--){const c=remain%shape[j];remain/=shape[j];at+=c*strides[j]*BigInt(width);}need(remain===0n&&at>=0n&&at+BigInt(width)<=BigInt(data.bytes.length),"complete logical gather extent");out.set(data.bytes.slice(Number(at),Number(at)+width),Number(i)*width);}logical=hex(out);}
  dataCounts[String(d[27])]=(dataCounts[String(d[27])]||0)+1;versionCounts[String(d[28])]=(versionCounts[String(d[28])]||0)+1;dataStores.add(String(d[27]));
  seen[ht]={token,node:n,incarnation:d[40],dtype,width,rank,shape,strides,numel:count,offset_bytes:d[29],descriptor:d,tensor_row:tr,storage_token:d[27],storage_row:data.row,version_handle:d[28],version_row:vr,physical_hex:hex(data.bytes),logical_hex:logical,logical_materialized:logical!==null,geometry};
 }
 const pageStorages=[],pageHolds=[],pageRecords=[];
 for(let i=0;i<Math.ceil(Number(q(8))/256);i++){
  const ptr=q(4096+8*i),hold=q(6144+8*i);if(q(8)===1n&&ptr===0n&&hold===0n)continue;
  const hr=row(6,hold),data=storage(hr[2]);need((ptr&TAG)!==0n&&eq(hr.slice(3),[1n,0n,0n,0n,0n])&&eq(data.row.slice(2),[ptr&U,172032n,172032n,1n,1n,0n]),"whole permanent page Hold/Storage");
  pageStorages.push(String(hr[2]));pageHolds.push(String(hold));pageRecords.push({page:i,pointer:ptr,hold,hold_row:hr,storage:hr[2],storage_row:data.row});
 }
 const groups=[dataStores,geometryStores,new Set(pageStorages)];for(let i=0;i<groups.length;i++)for(let j=i+1;j<groups.length;j++)need([...groups[i]].every(x=>!groups[j].has(x)),"disjoint data/geometry/page storage");
 const tables={},expectedTables={1:Object.keys(seen),2:[...dataStores,...geometryStores,...pageStorages],3:Object.keys(versionCounts),4:[],5:[],6:[...geometryHolds,...pageHolds],7:[],8:[]};
 for(let kind=1;kind<=8;kind++){const found={};for(let slot=1;slot<=slots;slot++){const r=words(BASE+128+((kind-1)*slots+slot-1)*64,8);need(r[1]===0n||r[1]===1n,"all row domains");if(r[1]){need(r[0]>0n&&r[0]<=0xffffffffn,"all live generation bounds");const token=(r[0]<<32n)|(BigInt(kind)<<24n)|BigInt(slot);found[String(token)]=r;}}need(JSON.stringify(Object.keys(found).sort())===JSON.stringify([...new Set(expectedTables[kind])].sort()),"complete reverse-owned table "+kind);tables[kind]=found;}
 for(const v of Object.values(seen)){need(eq(v.storage_row.slice(5),[BigInt(dataCounts[String(v.storage_token)]),1n,0n])&&v.version_row[3]===BigInt(versionCounts[String(v.version_handle)]),"complete data/Version reference counters");}
 const liveNodes=[];for(let n=1n;n<q(8);n++){const d=node(n);if(d[38])liveNodes.push(String(n));else need([11,25,26,30,38,39,45,48,49,50,75,83].every(i=>d[i]===0n),"all retired descriptor ownership fields");}
 need(JSON.stringify(liveNodes.sort())===JSON.stringify(Object.values(seen).map(x=>String(x.node)).sort()),"all live descriptors reverse closed");
 return JSON.parse(JSON.stringify({seen,slots,pool,start,complete_eight_tables:tables,complete_page_pairs:pageRecords,live_nodes:liveNodes},(_,v)=>typeof v==="bigint"?String(v):v));
}