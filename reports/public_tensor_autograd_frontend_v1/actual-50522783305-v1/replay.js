"use strict";
async function replayPublicAutogradE209Terminal(pins, io) {
    if(pins.schema!=="heptatorch.public-autograd-e209-terminal.replay-inputs.v1" ||
       !io || typeof io.fetchBlob!=="function") throw new Error("e209 replay exact input/API");
    const identityRaw=await io.fetchBlob(pins.identity.blob_sha);
    if(typeof identityRaw!=="string") throw new Error("whole original identity text required");
    const U=new Function(identityRaw)();
    const seen=new Map(),read=[];
    function verify(raw,pin,label) {
        if(typeof raw!=="string") throw new Error("whole immutable text "+label);
        const x=U.identity(raw);
        if(x.bytes!==pin.bytes||x.sha256!==pin.sha256)throw new Error("complete immutable identity "+label);
        read.push({label,blob_sha:pin.blob_sha,identity:x});return raw;
    }
    verify(identityRaw,pins.identity,"identity");seen.set(pins.identity.blob_sha,identityRaw);
    async function get(pin,label) {
        let raw=seen.get(pin.blob_sha);
        if(raw===undefined){raw=await io.fetchBlob(pin.blob_sha);seen.set(pin.blob_sha,raw);}
        return verify(raw,pin,label);
    }
    const results=await Promise.allSettled([
        get(pins.program,"program"),get(pins.complete_input,"complete-input"),
        get(pins.expected_complete_output,"complete-expected-output")
    ]);
    for(const row of results) if(row.status!=="fulfilled")throw row.reason;
    const [program,inputRaw,expected]=results.map(x=>x.value), input=JSON.parse(inputRaw);
    for(const [role,pin] of Object.entries(pins.originals)) {
        const raw=await get(pin,role), at=role.indexOf("/"),
              group=role.slice(0,at),name=role.slice(at+1);
        const inner=(group==="official"?input.complete_official:input.complete_sources)[name];
        if(!inner || inner.raw!==raw)throw new Error("whole original differs from complete input: "+role);
    }
    const report=new Function(program+";return reviewPublicAutogradE209Terminal;")()(input,U);
    const raw=JSON.stringify(report,null,2)+"\n";
    if(raw!==expected)throw new Error("entire original failure review output not reproduced byte for byte");
    read.sort((a,b)=>a.label<b.label?-1:a.label>b.label?1:0);
    return {schema:"heptatorch.public-autograd-e209-terminal.replay.v1",
       status:"PASS_COMPLETE_ORIGINAL_FAILURE_REVIEW_REPLAY_ONLY",complete_reads:read,
       unique_blobs:seen.size,complete_review_identity:U.identity(raw),checks:report.check_count,
       complete_original_failure_report_preserved:true,production_changed:false,
       original_failure_reclassified:false,ZIP_or_archive_decoder_executed:false};
}
