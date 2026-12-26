function createSavedWholeTerminalStorageAdapter(H, exact) {
  "use strict";
  const PART = 400000, WHOLE = 550000, CAPTURE = 1048576;
  const need = (ok, message) => { if (!ok) throw Error("saved-terminal-storage: " + message); };
  need(H && typeof H.identity === "function" && exact &&
       typeof exact.parseBody === "function", "fixed identity and strict JSON APIs");
  function same(a,b) {
    if(typeof a!==typeof b)return false;
    if(Object.is(a,b))return true;
    if(a===null||b===null||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
  }
  function keys(v,ks,label) {
    need(v!==null&&typeof v==="object"&&!Array.isArray(v)&&
         same(Object.keys(v).sort(),ks.slice().sort()),label+" exact keys");
  }
  function identity(p,label) {
    need(p&&typeof p==="object"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&
         typeof p.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&
         typeof p.sha256==="string"&&/^[0-9a-f]{64}$/.test(p.sha256),label+" complete three identities");
    return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
  }
  function relative(p,label) {
    need(typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&
         p.split("/").every(x=>x!==""&&x!=="."&&x!==".."),label+" relative path");
  }
  function pin(p,label) {
    keys(p,["path","blob_sha","bytes","sha256"],label);relative(p.path,label);
    return {path:p.path,...identity(p,label)};
  }
  const sameID=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
  function original(raw,p,label) {
    need(typeof raw==="string"&&sameID(H.identity(raw),p),label+" exact original UTF-8 bytes");
  }
  function parsed(raw) { const x=exact.parseBody(raw);need(x&&x.value!==undefined,"strict JSON");return x.value; }
  function splitUTF8(raw) {
    need(typeof raw==="string","UTF-8 string");
    const parts=[];let start=0,size=0;
    for(let i=0;i<raw.length;) {
      const cp=raw.codePointAt(i);
      need(!(cp>=0xd800&&cp<=0xdfff),"unpaired UTF-16 surrogate");
      const units=cp>0xffff?2:1,bytes=cp<0x80?1:cp<0x800?2:cp<0x10000?3:4;
      if(size+bytes>PART){parts.push(raw.slice(start,i));start=i;size=0;}
      size+=bytes;i+=units;
    }
    parts.push(raw.slice(start));
    need(parts.join("")===raw&&parts.every(x=>H.identity(x).bytes<=PART),"complete codepoint-safe split");
    return parts;
  }
  function terminalRange(raw) {
    const ws=at=>{while(at<raw.length&&/[ \t\r\n]/.test(raw[at]))at++;return at;};
    function quoted(at) {
      need(raw[at]==='"',"validated JSON string boundary");
      for(let i=at+1;i<raw.length;i++){if(raw[i]==="\\"){i++;continue;}if(raw[i]==='"')return i+1;}
      throw Error("saved-terminal-storage: unterminated validated string");
    }
    function valueEnd(at) {
      if(raw[at]==='"')return quoted(at);
      if(raw[at]==="{"||raw[at]==="[") {
        let depth=0;
        for(let i=at;i<raw.length;i++){
          if(raw[i]==='"'){i=quoted(i)-1;continue;}
          if(raw[i]==="{"||raw[i]==="[")depth++;
          else if(raw[i]==="}"||raw[i]==="]"){depth--;if(depth===0)return i+1;}
        }
        throw Error("saved-terminal-storage: unterminated validated container");
      }
      let i=at;while(i<raw.length&&raw[i]!==","&&raw[i]!=="}")i++;
      while(i>at&&/[ \t\r\n]/.test(raw[i-1]))i--;return i;
    }
    let at=ws(0),result=null;need(raw[at]==="{","capture JSON object");at=ws(at+1);
    while(raw[at]!=="}"){
      const end=quoted(at),key=JSON.parse(raw.slice(at,end));
      at=ws(end);need(raw[at]===":","validated member colon");
      const start=ws(at+1),stop=valueEnd(start);
      if(key==="terminal"){need(result===null,"one terminal member");result={start,end:stop};}
      at=ws(stop);if(raw[at]==="}")break;
      need(raw[at]===",","validated member separator");at=ws(at+1);
    }
    need(result!==null,"terminal member present");return result;
  }
  function plan(captureRaw,capturePin,terminalRaw,spec,publication) {
    const cp=pin(capturePin,"source capture");need(cp.bytes<=CAPTURE,"reader capture bound");
    original(captureRaw,cp,"source capture");
    keys(spec,["run","job","head","workflow_path","job_name","prefix"],"exact spec");
    need(Number.isSafeInteger(spec.run)&&spec.run>0&&Number.isSafeInteger(spec.job)&&spec.job>0&&
         typeof spec.head==="string"&&/^[0-9a-f]{40}$/.test(spec.head)&&
         typeof spec.workflow_path==="string"&&spec.workflow_path.length>0&&
         typeof spec.job_name==="string"&&spec.job_name.length>0&&
         typeof spec.prefix==="string"&&spec.prefix.endsWith("/"),"fixed target");
    relative(spec.prefix.slice(0,-1),"capture prefix");
    need(cp.path===spec.prefix+"capture.json","original entry's exact required capture path");
    keys(publication,["source_capture_path_state","expected_current_capture"],"publication");
    need(["UNPUBLISHED_SOURCE_CAPTURE","PUBLISHED_SOURCE_CAPTURE"].includes(publication.source_capture_path_state),
         "explicit required-path publication state");
    if(publication.source_capture_path_state==="UNPUBLISHED_SOURCE_CAPTURE")
      need(publication.expected_current_capture===null,"unpublished path requires absent-path lease");
    else need(same(pin(publication.expected_current_capture,"published before"),cp),
              "published path replacement names original capture");
    const cap=parsed(captureRaw);
    need(cap&&typeof cap==="object"&&!Array.isArray(cap)&&
         cap.schema==="heptatorch.actual-completed-job.capture.v1"&&
         cap.run===spec.run&&cap.job===spec.job&&cap.head===spec.head&&
         cap.workflow_path===spec.workflow_path&&cap.job_name===spec.job_name&&
         cap.run_attempt===1&&cap.prefix===spec.prefix&&cap.observed_run_status==="completed"&&
         cap.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"&&
         cap.qualification_claimed===false&&cap.maximum_log_GETs===1&&cap.log_GET_count===1,
         "one exact completed capture without qualification");
    const oldTerminal=cap.terminal;
    keys(oldTerminal,["identity","storage","pin"],"original terminal");
    need(oldTerminal.storage==="whole-file","only saved whole-file terminal adaptation");
    const tp=pin(oldTerminal.pin,"original terminal");
    need(tp.path===spec.prefix+"complete-terminal.txt"&&tp.bytes>0&&tp.bytes<=WHOLE&&
         sameID(identity(oldTerminal.identity,"terminal identity"),tp),"original whole-file helper domain");
    original(terminalRaw,tp,"original terminal");
    const base=spec.prefix+"storage-adaptation-v1/";
    const alias={path:base+"original-capture.whole-file.json",...H.identity(captureRaw)};
    const rows=[],files=[{pin:alias,raw:captureRaw}];let offset=0;
    const chunks=splitUTF8(terminalRaw);
    chunks.forEach((raw,ordinal)=>{
      const p={path:base+"terminal.parts/"+String(ordinal).padStart(4,"0")+".txt",...H.identity(raw)};
      rows.push({ordinal,byte_offset:offset,pin:p});offset+=p.bytes;files.push({pin:p,raw});
    });
    need(offset===tp.bytes&&chunks.join("")===terminalRaw&&sameID(H.identity(chunks.join("")),oldTerminal.identity),
         "complete original body all three identities");
    const manifest={
      schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:tp.path,
      whole_identity:oldTerminal.identity,parts:rows,whole_forward_join_verified:true,
      partial_body_not_substituted:true,original_whole_file:tp,storage_adaptation_only:true
    };
    const manifestRaw=JSON.stringify(manifest,null,2)+"\n";
    const manifestPin={path:base+"terminal.complete-manifest.json",...H.identity(manifestRaw)};
    files.push({pin:manifestPin,raw:manifestRaw});
    const newTerminal={identity:oldTerminal.identity,storage:"complete-UTF8-parts",manifest:manifestPin,parts:rows};
    const range=terminalRange(captureRaw),oldToken=captureRaw.slice(range.start,range.end);
    const newToken=JSON.stringify(newTerminal,null,2).replace(/\n/g,"\n  ");
    const nextRaw=captureRaw.slice(0,range.start)+newToken+captureRaw.slice(range.end);
    const nextPin={path:cp.path,...H.identity(nextRaw)};need(nextPin.bytes<=CAPTURE,"derived reader capture bound");
    const after=parsed(nextRaw);
    need(same(Object.keys(after),Object.keys(cap))&&
         Object.keys(cap).every(k=>k==="terminal"||same(cap[k],after[k]))&&same(after.terminal,newTerminal),
         "every nonterminal field strictly unchanged");
    need(nextRaw.slice(0,range.start)===captureRaw.slice(0,range.start)&&
         nextRaw.slice(range.start+newToken.length)===captureRaw.slice(range.end),"nonterminal raw text unchanged");
    const inverseRange=terminalRange(nextRaw);
    need(nextRaw.slice(0,inverseRange.start)+oldToken+nextRaw.slice(inverseRange.end)===captureRaw,
         "whole capture forward/inverse");
    need(sameID(alias,cp)&&alias.path!==cp.path,"distinct immutable original capture alias");
    const change={
      path:cp.path,source_capture:cp,derived_capture:nextPin,original_alias:alias,
      mode:publication.source_capture_path_state,expected_current_capture:publication.expected_current_capture,
      before:publication.expected_current_capture===null?null:cp.blob_sha,
      remove_original_from_unpublished_payload:publication.source_capture_path_state==="UNPUBLISHED_SOURCE_CAPTURE",
      fresh_root_publication_lease_required:true,no_ref_or_existing_path_written_by_adapter:true
    };
    const d={
      schema:"heptatorch.saved-whole-terminal.storage-adaptation.v1",
      source_capture:cp,original_capture_alias:alias,original_terminal:tp,derived_capture:nextPin,
      terminal_manifest:manifestPin,parts:rows,
      complete_original_capture_raw:captureRaw,complete_derived_capture_raw:nextRaw,
      original_terminal_value:oldTerminal,derived_terminal_value:newTerminal,
      complete_terminal_value_replacement:{before:oldToken,after:newToken},
      nonterminal_fields_strictly_equal:true,nonterminal_source_text_identical:true,
      complete_capture_inverse_verified:true,terminal_bytes_and_all_three_identities_equal:true,
      original_capture_preserved_under_distinct_locator:true,publication:change,part_bytes_bound:PART,
      additional_log_GETs:0,reader_or_entry_calls:0,qualification_promoted:false,
      original_availability_and_failure_fields_not_changed:true
    };
    const dRaw=JSON.stringify(d,null,2)+"\n",dPath=base+"complete-storage-derivation.json";
    let derivation;
    if(H.identity(dRaw).bytes<=PART){
      const p={path:dPath,...H.identity(dRaw)};files.push({pin:p,raw:dRaw});
      derivation={storage:"whole-file",pin:p,identity:H.identity(dRaw)};
    }else{
      let off=0;
      const dr=splitUTF8(dRaw).map((raw,ordinal)=>{
        const p={path:dPath+".parts/"+String(ordinal).padStart(4,"0")+".txt",...H.identity(raw)};
        files.push({pin:p,raw});const row={ordinal,byte_offset:off,pin:p};off+=p.bytes;return row;
      });
      const dm={schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:dPath,
        whole_identity:H.identity(dRaw),parts:dr,whole_forward_join_verified:true,partial_body_not_substituted:true};
      need(off===dm.whole_identity.bytes,"complete derivation parts");
      const raw=JSON.stringify(dm,null,2)+"\n",p={path:dPath+".complete-manifest.json",...H.identity(raw)};
      files.push({pin:p,raw});derivation={storage:"complete-UTF8-parts",manifest:p,identity:dm.whole_identity,parts:dr};
    }
    files.push({pin:nextPin,raw:nextRaw});
    need(new Set(files.map(x=>x.pin.path)).size===files.length,"distinct output locators");
    return {
      schema:"heptatorch.saved-whole-terminal.storage-plan.v1",files,capture:nextPin,
      original_capture:cp,original_capture_alias:alias,original_terminal:tp,terminal:newTerminal,derivation,
      source_capture_path_replacement:change,
      placement:files.map(x=>({...x.pin,before:x.pin.path===cp.path?change.before:null})),
      original_terminal_file_is_not_rewritten:true,additional_log_GETs:0,actual_reader_invocations:0,refs_written:false
    };
  }
  async function adapt(IO,args,onSeal) {
    need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function",
         "read/immutable-put APIs and immediate pin callback");
    keys(args,["capture_pin","expected_spec","publication"],"arguments");
    const cp=pin(args.capture_pin,"source capture");need(cp.bytes<=CAPTURE,"bounded capture before read");
    const captureRaw=await IO.read(cp);original(captureRaw,cp,"source capture");
    const cap=parsed(captureRaw);
    need(cap&&cap.terminal&&cap.terminal.storage==="whole-file","already-saved original whole-file terminal");
    const tp=pin(cap.terminal.pin,"source terminal");
    need(tp.bytes>0&&tp.bytes<=WHOLE,"bounded original terminal before read");
    const terminalRaw=await IO.read(tp);
    const p=plan(captureRaw,cp,terminalRaw,args.expected_spec,args.publication),sealed=[];
    for(const file of p.files){
      const got=await IO.put(file.pin.path,file.raw);
      need(same(pin(got,"sealed output"),file.pin),"sealed output exact identity");
      sealed.push(got);
      onSeal({storage_adaptation_physical_pin:got,ordinal:sealed.length-1,actual_log_GETs:0,actual_reader_invocations:0});
      const again=await IO.read(got);original(again,got,"whole saved output");
      need(again===file.raw,"complete saved output readback equals planned bytes");
    }
    return {
      schema:"heptatorch.saved-whole-terminal.storage-adaptation-result.v1",
      status:"SAVED_PARTS_CAPTURE_REQUIRING_ROOT_PUBLICATION_AND_ORIGINAL_READER",
      capture:p.capture,original_capture:p.original_capture,original_capture_alias:p.original_capture_alias,
      original_terminal:p.original_terminal,terminal:p.terminal,derivation:p.derivation,
      physical_payload:sealed,placement:p.placement,source_capture_path_replacement:p.source_capture_path_replacement,
      terminal_bytes_verified:true,nonterminal_capture_bytes_unchanged:true,
      additional_log_GETs:0,reader_or_entry_calls:0,refs_written:false,qualification_promoted:false
    };
  }
  return {splitUTF8,plan,adapt,limits:{terminal_part_bytes:PART,
    original_helper_whole_terminal_bytes:WHOLE,original_reader_capture_bytes:CAPTURE}};
}
