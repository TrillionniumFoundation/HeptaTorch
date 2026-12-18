function recognizeLegacyInlineF32MatmulWork(raw,capture){
 const d=capture.complete_descriptor_words.map(BigInt),TAG=1n<<63n,B=139264;
 if(capture.dtype!==0||capture.rank<0||capture.rank>4||capture.requires_grad!=="1"||d[5]!==25n||d[20]===0n||d[32]===0n)return null;
 const need=(v,m)=>{if(!v)throw Error("legacy inline F32 matmul protocol: "+m);},q=at=>{at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"whole u64 extent");let v=0n;for(let j=7;j>=0;j--)v=v*256n+BigInt(raw[at+j]);return v;};
 need(d.length===84&&capture.rank===Number(d[0])&&d[4]===1n&&d[72]===0n&&String(d[24])===capture.handle,"complete captured descriptor family");
 for(let i=0;i<84;i++)need(q(capture.descriptor_offset+8*i)===d[i],"captured descriptor equals actual memory");
 const slots=Number(q(B+16)),pool=Number(q(B+24)),base=B+144+552*slots;
 need(slots>=4&&slots<=65536&&base+pool===raw.length,"whole original Owner layout");
 const row=(kind,token)=>{const slot=Number(token&0xffffffn);need((token>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"exact typed private token");const at=B+128+((kind-1)*slots+slot-1)*64,words=Array.from({length:8},(_,i)=>q(at+8*i));need(words[0]===token>>32n&&words[1]===1n,"whole live generation");return{at,words};};
 const hold=row(6,d[32]),storage=row(2,hold.words[2]),bytes=d[1]*4n,sw=storage.words;
 need(hold.words[3]===1n&&sw[3]===bytes,"original private_hold unique count and exact length");
 need(sw[3]<=sw[4]&&sw[2]%4n===0n&&BigInt(base)+sw[2]+sw[4]<=BigInt(raw.length)&&sw[5]>0n&&sw[7]===0n,"whole work Storage allocation");
 need(d[20]===TAG+sw[2]&&hold.words[2]!==d[27],"exact separately owned F32 gradient-work pointer");
 return{family:"legacy-inline-F32-matmul-private-work",handle:capture.handle,node:capture.node,rank:capture.rank,work_pointer:String(d[20]),work_hold:String(d[32]),complete_work_Hold_row:hold.words.map(String),work_storage:String(hold.words[2]),complete_work_Storage_row:sw.map(String),work_bytes:String(bytes),query_opcode:147,read_opcode:147,release_opcode:147,release_action:5};
}