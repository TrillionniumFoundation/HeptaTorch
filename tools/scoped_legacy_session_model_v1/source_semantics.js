"use strict";
function check(gatewaySource, actualFrames) {
  const U64=(1n<<64n)-1n, programs=new Map();
  const need=(x,m)=>{if(!x)throw new Error(m);};
  function parameters(s){return s?s.split(",").map(x=>x.split(":")[0]):[];}
  for(const m of gatewaySource.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\([^\n]*\) entry\((\w+)\)\n([\s\S]*?)^end\n/gm)){
    const blocks=new Map(), all=[...m[5].matchAll(/^block (\w+)\(([^)]*)\)\n/gm)];
    for(let i=0;i<all.length;i++){
      const b=all[i], text=m[5].slice(b.index+b[0].length,all[i+1]?.index??m[5].length);
      const instructions=text.trimEnd().split("\n").map(line=>{
        let x=line.match(/^  (\w+):(\w+) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/);
        if(x){let attr=x[5]||"";return {kind:"assign",name:x[1],type:x[2],op:x[3],args:parameters(x[4]),
          value:attr.includes('"value"')?BigInt(attr.match(/"value":([0-9]+)/)[1]):null,
          callee:attr.includes('"function"')?JSON.parse(attr).function:null};}
        x=line.match(/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
        if(x)return {kind:"branch",condition:x[1],yes:x[2],ya:parameters(x[3]),no:x[4],na:parameters(x[5])};
        x=line.match(/^  jump (\w+)\(([^)]*)\)$/);if(x)return {kind:"jump",to:x[1],args:parameters(x[2])};
        x=line.match(/^  ret\(([^)]*)\)$/);if(x)return {kind:"ret",args:parameters(x[1])};
        throw new Error("unsupported complete source instruction: "+line);
      });blocks.set(b[1],{params:parameters(b[2]),instructions});
    }
    programs.set(m[1],{params:parameters(m[2]),entry:m[4],blocks});
  }
  need(programs.size===4&&[...programs.keys()].join(",")==="entry,command,state_header,scope2440_frame_family","exact four source functions");
  function get(buf,at){at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=buf.length,"whole buffer read");let x=0n;for(let j=7;j>=0;j--)x=(x<<8n)|BigInt(buf[at+j]);return x;}
  function put(buf,at,value){at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=buf.length,"whole buffer write");for(let j=0;j<8;j++){buf[at+j]=Number(value&255n);value>>=8n;}return 0n;}
  function run(name,args,external={}){
    const p=programs.get(name);need(p&&p.params.length===args.length,"source call arity");
    let block=p.entry, values=args, budget=100000;
    while(budget-->0){const b=p.blocks.get(block);need(b&&b.params.length===values.length,"source branch arity");const local=new Map(b.params.map((n,i)=>[n,values[i]]));
      const read=n=>{need(local.has(n),"defined source operand "+n);return local.get(n);};
      let jumped=false;
      for(const i of b.instructions){
        if(i.kind==="ret"){need(i.args.length===1,"one source return");return read(i.args[0]);}
        if(i.kind==="jump"||i.kind==="branch"){const yes=i.kind==="branch"?read(i.condition):true;block=i.kind==="jump"?i.to:yes?i.yes:i.no;values=(i.kind==="jump"?i.args:yes?i.ya:i.na).map(read);jumped=true;break;}
        const a=i.args.map(read);let v;
        if(i.op==="const")v=i.value;
        else if(i.op==="call"){if(programs.has(i.callee))v=run(i.callee,a,external);
          else if(i.callee==="getw"||i.callee==="getr")v=get(...a);
          else if(i.callee==="putw")v=put(...a);
          else {need(typeof external[i.callee]==="function","explicit external boundary "+i.callee);v=external[i.callee](...a);}}
        else if(i.op==="buffer.len")v=BigInt(a[0].length);
        else if(i.op==="int.cast"){let bits=i.type==="usize"?64:Number(i.type.slice(1));v=BigInt.asUintN(bits,a[0]);}
        else if(i.op==="int.add.wrap")v=(a[0]+a[1])&U64;
        else if(i.op==="int.mul.wrap")v=(a[0]*a[1])&U64;
        else if(i.op==="bit.and")v=a[0]&a[1];
        else if(i.op==="bit.or")v=a[0]|a[1];
        else if(i.op==="bool.and")v=a[0]&&a[1];
        else if(i.op==="bool.or")v=a[0]||a[1];
        else if(i.op==="select")v=a[0]?a[1]:a[2];
        else if(i.op==="compare.eq")v=a[0]===a[1];
        else if(i.op==="compare.ne")v=a[0]!==a[1];
        else if(i.op==="compare.lt")v=a[0]<a[1];
        else if(i.op==="compare.le")v=a[0]<=a[1];
        else if(i.op==="compare.gt")v=a[0]>a[1];
        else if(i.op==="compare.ge")v=a[0]>=a[1];
        else throw new Error("source operation "+i.op);
        local.set(i.name,v);
      }
      need(jumped,"terminated whole source block");
    }throw new Error("source interpreter instruction bound");
  }
  const validModes=[0n,217n,220n,223n];
  const family=(op,version)=>version!==1n?0n:[168n,217n,218n].includes(op)?217n:[220n,221n].includes(op)?220n:op===2300n?223n:0n;
  function reference(mode,commands){if(!validModes.includes(mode))return U64;let selected=false;
    for(const [op,v]of commands){const f=family(op,v);if(!f)continue;if(mode&&mode!==f)return U64;mode=f;selected=true;}
    return selected?mode|256n:mode;}
  function frame(commands){const r=new Uint8Array(32+64*commands.length);put(r,8n,BigInt(commands.length));commands.forEach((c,i)=>c.forEach((w,j)=>put(r,BigInt(32+i*64+j*8),BigInt(w))));return r;}
  const state=new Uint8Array(4096);let classifiers=0,effects=0,headers=0;
  function classifier(mode,commands){put(state,4088n,mode);const expected=reference(mode,commands),actual=run("scope2440_frame_family",[frame(commands),state]);need(actual===expected,"frame classification "+mode+" "+commands);classifiers++;}
  const representatives=[[0n,1n],[168n,1n],[217n,1n],[218n,1n],[220n,1n],[221n,1n],[2300n,1n],[217n,2n],[220n,3n],[2300n,2n],[U64,U64]];
  for(let m=0n;m<1024n;m++)for(const command of representatives)classifier(m,[command]);
  for(const command of representatives)classifier(U64,[command]);
  for(const mode of validModes)for(let op=0n;op<=2401n;op++)for(const v of [0n,1n,2n,3n,U64])classifier(mode,[[op,v]]);
  for(const mode of validModes){classifier(mode,[]);for(const a of representatives)for(const b of representatives){classifier(mode,[a,b]);for(const c of representatives)classifier(mode,[a,b,c]);}}
  const testedModes=[0n,217n,220n,223n,256n,473n,476n,479n,729n,732n,735n,U64];
  const opcodes=[0n,167n,168n,169n,216n,217n,218n,219n,220n,221n,222n,2299n,2300n,2301n,U64];
  for(const mode of testedModes)for(const op of opcodes)for(const version of [0n,1n,2n,3n,U64])
    for(let action=0n;action<=11n;action++)for(const payload of [0n,1n])for(const error of [0n,7n]){
      const request=frame([[op,version,action]]),reply=new Uint8Array(128);put(reply,48n,payload);put(state,4088n,mode);put(state,0n,error);
      const shouldClaim=error===0n&&version===1n&&(op===168n||op===218n||op===2300n||
        ([217n,220n,221n].includes(op)&&([1n,6n,7n,10n].includes(action)||(action===2n&&payload!==0n))))&&(mode&256n)!==0n;
      const result=run("command",[request,reply,state,32n,32n,96n],{scope2440_previous_command:()=>123n});
      need(result===123n&&get(state,4088n)===(shouldClaim?mode|512n:mode),"successful-effect source mask");effects++;
    }
  for(let mode=0n;mode<=1024n;mode++)for(const previous of [0n,1n,7n,9n]){
    put(state,4088n,mode);const result=run("state_header",[state],{scope2440_previous_state_header:()=>previous});
    need(result===(previous!==0n?previous:validModes.includes(mode)?0n:7n),"header source family");headers++;
  }
  const empty=new Uint8Array(0);for(const prior of [0n,7n]){need(run("state_header",[empty],{scope2440_previous_state_header:()=>prior})===prior,"empty state delegation");headers++;}
  let entries=0;
  const entryCommands=[[],[[0n,1n]],[[217n,1n]],[[218n,1n]],[[220n,1n]],[[2300n,1n]],[[217n,2n]],[[2300n,2n]],[[217n,1n],[2300n,1n]]];
  for(const initial of [0n,217n,220n,223n,256n,473n,U64])for(const commands of entryCommands)
    for(const outputSize of [0,31,32,96])for(const stateSize of [0,4095,4096])
      for(const format of [0n,1n])for(const status of [0n,7n])for(const claim of [false,true]){
        const request=frame(commands),reply=new Uint8Array(outputSize),owner=new Uint8Array(stateSize),scratch=new Uint8Array(0);
        if(stateSize>=4096)put(owner,4088n,initial);
        let called=0;
        const delegated=outputSize<32||format!==0n,classified=reference(initial,commands);
        const refused=!delegated&&(stateSize<4096||classified===U64);
        const expectedBeforeAlias=delegated?initial:classified;
        let expectedAfterAlias=expectedBeforeAlias;
        if(stateSize>=4096&&claim&&(expectedAfterAlias&256n)!==0n)expectedAfterAlias|=512n;
        const result=run("entry",[request,reply,owner,scratch],{
          frame_valid:()=>format,
          scope2440_previous_entry:(r,o,s,k)=>{
            need(r===request&&o===reply&&s===owner&&k===scratch,"exact original entry arguments");
            called++;if(o.length>=32)put(o,24n,status);
            if(s.length>=4096&&claim&&(get(s,4088n)&256n)!==0n)put(s,4088n,get(s,4088n)|512n);
            return 17n;
          },
          reply_error:(out,error)=>{put(out,24n,error);return 32n;}
        });
        need(result===(refused?32n:17n)&&called===(refused?0:1),"complete entry forwarding/refusal");
        if(refused)need(get(reply,24n)===7n,"original refusal word7");
        if(stateSize>=4096){
          const wanted=refused?initial:delegated||status!==0n?expectedAfterAlias:
            (expectedAfterAlias&512n)!==0n?expectedAfterAlias&255n:initial;
          need(get(owner,4088n)===wanted,"entry success commit, unchanged query and explicit failed-candidate boundary");
        }
        entries++;
      }
  const originalFrames=[];let mode=0n;
  for(const row of actualFrames){
    const raw=Uint8Array.from(row.complete_request_hex.match(/../g),x=>parseInt(x,16));const commands=[];
    for(let i=0;i<Number(get(raw,8n));i++)commands.push([get(raw,BigInt(32+64*i)),get(raw,BigInt(40+64*i))]);
    put(state,4088n,mode);const sourceResult=run("scope2440_frame_family",[raw,state]);
    need(sourceResult===reference(mode,commands),"actual complete request source classification");
    const prior=mode;
    if(sourceResult!==U64&&row.observed_status===0&&commands.some(c=>family(...c)))mode=sourceResult&255n;
    originalFrames.push({frame:row.frame,label:row.label,committed_family_before:prior.toString(),
      source_classifier:sourceResult.toString(),family_after_successful_effect_model:mode.toString(),
      original_observed_status:row.observed_status,original_expected_status:row.expected_status,
      actual_request_bytes:raw.length});
  }
  need(originalFrames.length===15&&originalFrames[14].source_classifier===U64.toString()
    &&originalFrames[13].source_classifier===U64.toString()&&originalFrames[4].family_after_successful_effect_model==="223",
    "complete saved failure request and preceding successful-create family model");
  return {schema:"heptatorch.scoped-legacy-session.complete-source-model.v1",
    source_functions:[...programs.keys()],classification_checks:classifiers,
    successful_effect_checks:effects,state_header_checks:headers,entry_boundary_checks:entries,
    complete_saved_request_classifications:originalFrames,
    all_source_only_model_checks_passed:true,
    original_command_bodies_are_explicit_test_boundaries:true,
    native_execution_performed:false,Torch_execution_performed:false,
    transaction_rollback_not_proved_by_this_model:true,
    source_qualification_does_not_transfer_runtime_results:true,public_qualification:"HOLD"};
}
