function auditAutograd533WireAndRoute(input,U) {
  let checks=0;
  function need(x,m){checks++;if(!x)throw Error("Autograd533 exact wire: "+m);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function identity(b,p,label){need(same(U.identity(b),p),label+" complete identity");}
  const requests=input.requests,responses=input.responses,snapshot=input.snapshot;
  identity(requests,{bytes:208876,sha256:"959fcdf70c35eafda9479587a61f88f33079315d8e881471260ed4a5d8191bfa"},"requests");
  identity(responses,{bytes:310648,sha256:"981b50883c78cc2d99c0e4d18af69c48f8a04fa44325354acc5be751d8f448b1"},"responses");
  identity(snapshot,{bytes:699024,sha256:"4efa51a76fb91d64b0af4ab43ca956321760745884509003af7a56d3ee5dc9d3"},"whole Owner before/after wrong seed");
  const q=(b,p)=>{need(Number.isSafeInteger(p)&&p>=0&&p+8<=b.length,"bounded Q");let n=0n;for(let j=7;j>=0;j--)n=(n<<8n)|BigInt(b[p+j]);return n;};
  const num=(n,label)=>{need(n>=0n&&n<=BigInt(Number.MAX_SAFE_INTEGER),label+" safe control integer");return Number(n);};
  const word=(n)=>n<=BigInt(Number.MAX_SAFE_INTEGER)?Number(n):n.toString();
  const ascii=(b,p,n)=>Array.from(b.slice(p,p+n),c=>String.fromCharCode(c)).join("");
  function frames(bytes,magic){let at=0;const out=[];while(at<bytes.length){need(at+16<=bytes.length,"complete outer header");need(ascii(bytes,at,8)===magic,"outer magic");const size=num(q(bytes,at+8),"frame size");need(size>=32&&size<=1048576&&at+16+size<=bytes.length,"full bounded frame");out.push({start:at,end:at+16+size,body:bytes.slice(at+16,at+16+size)});at+=16+size;}need(at===bytes.length,"whole outer EOF");return out;}
  const req=frames(requests,"HTOWNR01"),res=frames(responses,"HTOWNS01"),runtime=input.runtime,rows=[];
  need(req.length===1861&&res.length===1861&&runtime.native_frames===1861&&runtime.complete_request_events.length===1861,"all 1861 actual frames");
  for(let i=0;i<req.length;i++){
    const a=req[i].body,b=res[i].body;
    need(ascii(a,0,8)==="HTORCH03","request v3 magic");
    const count=num(q(a,8),"commands");
    need(count<=16383&&num(q(a,16),"request bytes")===a.length&&q(a,24)===0n&&32+count*64<=a.length,"complete request envelope");
    const commands=[];
    for(let j=0;j<count;j++){const words=[];for(let k=0;k<8;k++)words.push(word(q(a,32+64*j+8*k)));commands.push(words);}
    need(ascii(b,0,8)==="HTORSP03"&&q(b,8)===3n,"response magic/version");
    const rc=num(q(b,16),"record count"),status=num(q(b,24),"native status");let at=32;const records=[];
    if(status){need(rc===0&&b.length===32,"exact refusal frame");}
    else {need(rc===count,"one response per command");for(let j=0;j<rc;j++){need(at+32<=b.length,"complete response record");const opcode=num(q(b,at),"response opcode"),error=num(q(b,at+8),"response error"),value=word(q(b,at+16)),size=num(q(b,at+24),"payload bytes");at+=32;need(error===0&&opcode===commands[j][0]&&at+size<=b.length,"response command/value/payload envelope");records.push({opcode,value,payload_identity:U.identity(b.slice(at,at+size))});at+=size;}need(at===b.length,"entire response consumed");}
    const event=runtime.complete_request_events[i];
    need(event.ordinal===i&&event.native_frame===i+1&&same(event.opcodes,commands.map(x=>x[0])),"exact event ordinal/frame/opcodes");
    need(event.native_status===status&&event.response_records===rc&&same(event.response,U.identity(b)),"exact original event response/status");
    need(event.status===(status?"NATIVE_REFUSAL":"SUCCESS"),"original event terminal status");
    rows.push({frame:i+1,request_range:[req[i].start,req[i].end],request_identity:U.identity(a),commands,response_range:[res[i].start,res[i].end],response_identity:U.identity(b),status,records});
  }
  need(rows[0].commands.length===0&&rows[0].status===0,"initial empty handshake included");
  const case29=input.partial_report.cases[28],fixture=input.fixtures.cases[28];
  need(input.partial_report.cases.length===29&&case29.name===fixture.name&&case29.name==="matmul_original_rank2_triple_and_refusals","first failing original case");
  need(case29.actions.length===35&&case29.final_audit===null,"actual partial boundary");
  need(input.partial_report.cases.slice(0,28).every(c=>c.final_audit.original_audit_passed===true),"28 complete previous actual audits");
  const expect=[{action:12,frame:1741,status:2,seed:68736253957,retain:1},{action:13,frame:1742,status:0,seed:111685926916,retain:1},{action:24,frame:1795,status:0,seed:111685926916,retain:0},{action:34,frame:1847,status:10,seed:111685926916,retain:0}];
  for(const e of expect){const r=rows[e.frame-1];need(same(r.commands,[[57,4311744520,e.seed,e.retain,0,0,0,0]])&&r.status===e.status,"actual public57 case29/action"+e.action);need(case29.actions[e.action].first_frame===e.frame,"actual action to frame "+e.action);}
  need(fixture.actions[12].native_status===2&&fixture.actions[34].native_status===7,"original failed fixture unchanged");
  need(runtime.closed===true&&runtime.native_exit_code===0&&runtime.status==="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO","actual native session closed normally");
  need(rows.slice(1847).length===14&&rows.slice(1847).every(r=>r.status===0&&r.commands.length===1&&r.commands[0][0]===41),"all fourteen actual cleanup releases");
  const slots=num(q(snapshot,139280),"Owner slots"),data=139264+552*slots+144;
  need(slots===64&&data===174736&&q(snapshot,8)===123n,"actual Owner layout");
  const tag=9223372036854775808n,descriptors=[];
  for(let node=1;node<123;node++){const page=q(snapshot,4096+8*(node>>8)),ptr=page+BigInt(node&255)*672n;need(ptr>=tag,"tagged descriptor page");const at=data+num(ptr&9223372036854775807n,"descriptor offset");need(at+672<=snapshot.length,"entire descriptor in Owner");if(q(snapshot,at+304)===0n)continue;const words=[];for(let off=0;off<672;off+=8)words.push(word(q(snapshot,at+off)));descriptors.push({node,physical_range:[at,at+672],whole_identity:U.identity(snapshot.slice(at,at+672)),words});}
  need(same(descriptors.map(r=>r.node),[115,116,117,118,119,120,121,122]),"all eight live original descriptors");
  for(const [i,n] of [120,121,122].entries()){const d=descriptors.find(d=>d.node===n),w=d.words;need(w[0]===2&&w[4]===1&&w[5]===25&&w[23]===[3,2,2][i]&&w[32]!==0&&w[20]!==0&&w[41]===0,"legacy matmul workspace/copy fields "+n);need(w[6]<n&&w[7]<n,"legacy parent ordering "+n);}
  const negative= input.fixtures.cases.slice(-4).flatMap(c=>c.actions.flatMap((a,i)=>Object.prototype.hasOwnProperty.call(a,"native_status")?[{case:c.name,action:i,native_status:a.native_status,torch_exception:a.torch_exception,complete_Owner_rollback:a.complete_Owner_rollback===true}]:[]));
  need(negative.length===2&&negative[0].native_status===2&&negative[1].native_status===7&&negative.every(n=>n.torch_exception==="RuntimeError"),"entire four-case explicit refusal census");
  return {schema:"heptatorch.autograd533.actual-wire-legacy-route.v1",status:"PASS_COMPLETE_NARROW_ORIGINAL_WIRE_AND_SNAPSHOT_AUDIT_FAILURE_PRESERVED",checks,original_application_status:"FAIL",complete_frames:rows,complete_snapshot_live_descriptors:descriptors,case29_backward_events:expect,original_fixture_negative_events:negative,actual_first_mismatch:{case:case29.name,action:34,native_frame:1847,expected:7,actual:10},runtime_closed:true,original_222_file_intake_complete:false,unknown_original_batch_preserved:true,new_native_execution:false,new_Torch_execution:false,new_archive_decoding:false,numerical_qualification:false};
}