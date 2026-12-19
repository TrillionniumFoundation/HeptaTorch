"use strict";
async function executeBool116StoredSemanticAuthorizedAttempt(context, tools, helpers) {
    const prefix="BOOL116_SEMANTIC_V2";
    const U=helpers.U,UTF8=helpers.UTF8,Git=helpers.Git;
    function need(ok,label){if(!ok)throw Error("Bool116 stored-semantic authorized driver: "+label);}
    const prior=load(prefix+":guard");
    need(prior&&prior.state==="START_DURABLE_NOT_EXECUTED"&&prior.start_blob===context.start.blob_sha,
         "single immutable START and no earlier semantic attempt");
    const guard={...prior,state:"EXECUTING_ONCE",execution_calls:1};
    store(prefix+":guard",guard);
    const captures=[],reads=[],progress=[];
    store(prefix+":captures",captures);store(prefix+":reads",reads);store(prefix+":progress",progress);
    function pin(raw){return U.identity(raw);}
    function hashEqual(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
    function saveCapture(capture){
        store(prefix+":capture:"+capture.ordinal,capture);
        store(prefix+":capture-count",captures.length);
    }
    async function fetchBlob(sha) {
        const ordinal=reads.length,request={ordinal,blob_sha:sha,status:"STARTED"};
        reads.push(request);store(prefix+":reads",reads);
        let response;
        try{response=await tools.mcp__codex_apps__github_fetch_blob({
            repository_full_name:context.repository,blob_sha:sha});}
        catch(error){request.status="TOOL_EXCEPTION";request.error={message:String(error),stack:error.stack||""};
            store(prefix+":failed-read:"+ordinal,request);store(prefix+":reads",reads);throw error;}
        const raw=response.structuredContent&&response.structuredContent.content;
        if(response.isError===true||typeof raw!=="string"){
            request.status="FAILED_COMPLETE_RESPONSE_SAVED";store(prefix+":failed-read-response:"+ordinal,response);
            store(prefix+":reads",reads);throw Error("complete immutable blob unavailable "+sha);
        }
        request.status="COMPLETE_UTF8_RECEIVED";request.identity=pin(raw);store(prefix+":reads",reads);
        return raw;
    }
    async function publish(encoded,label) {
        need(typeof encoded==="string"&&typeof label==="string","whole immutable text publication");
        const bytes=UTF8.encode(encoded),id=pin(bytes),expected=Git.gitBlob(bytes);
        need(id.bytes<=900000&&/^[0-9a-f]{40}$/.test(expected),"bounded exact canonical publication");
        const capture={ordinal:captures.length,label,complete_text:encoded,identity:id,expected_git_sha:expected,
            status:"CAPTURED_SYNCHRONOUSLY_BEFORE_CREATE",create_attempt_count:0};
        captures.push(capture);saveCapture(capture);
        notify({stage:"durable-publication-captured",ordinal:capture.ordinal,label,bytes:id.bytes,sha256:id.sha256,expected_git_sha:expected});
        let response=null,exception=null;
        capture.create_attempt_count=1;capture.status="ONE_CREATE_IN_FLIGHT";saveCapture(capture);
        try{response=await tools.mcp__codex_apps__github_create_blob({
            repository_full_name:context.repository,content:encoded,encoding:"utf-8"});}
        catch(error){exception={message:String(error),stack:error.stack||""};}
        capture.complete_create_response=response;capture.complete_create_exception=exception;
        capture.status="CREATE_RESPONSE_CAPTURED";saveCapture(capture);
        const returned=response&&response.structuredContent&&response.structuredContent.sha;
        if(returned!==undefined&&returned!==expected) {
            capture.status="FAIL_WRONG_CREATED_GIT_ID";saveCapture(capture);
            throw Error("created blob differs from expected immutable Git ID "+label);
        }
        let fresh,readResponse;
        try{
            readResponse=await tools.mcp__codex_apps__github_fetch_blob({
                repository_full_name:context.repository,blob_sha:expected});
            fresh=readResponse.structuredContent&&readResponse.structuredContent.content;
        }catch(error){
            capture.readback_exception={message:String(error),stack:error.stack||""};
            capture.status="FAIL_READBACK_AFTER_ONE_CREATE_NO_RETRY";saveCapture(capture);throw error;
        }
        if(readResponse.isError===true||typeof fresh!=="string"){
            capture.complete_failed_readback_response=readResponse;
            capture.status="FAIL_READBACK_AFTER_ONE_CREATE_NO_RETRY";saveCapture(capture);
            throw Error("whole immutable readback unavailable "+label);
        }
        capture.remote_readback_identity=pin(fresh);
        need(fresh===encoded&&hashEqual(capture.remote_readback_identity,id)&&
            Git.gitBlob(UTF8.encode(fresh))===expected,"whole remote text and Git SHA exact "+label);
        capture.status=returned===expected&&response.isError!==true?
            "PASS_ONE_CREATE_AND_COMPLETE_READBACK":"PASS_READ_ONLY_PROBE_AFTER_UNKNOWN_CREATE";
        capture.complete_remote_readback_verified=true;saveCapture(capture);
        return{blob_sha:expected,bytes:id.bytes,sha256:id.sha256,
            expected_git_sha:expected,create_attempt_count:1,
            complete_creation_response:response,complete_creation_exception:exception,
            disposition:capture.status,complete_remote_readback_verified:true};
    }
    function b64(raw) {
        const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",parts=[];
        let out="";for(let i=0;i<raw.length;i+=3){const left=raw.length-i;
            const n=(raw[i]<<16)|((left>1?raw[i+1]:0)<<8)|(left>2?raw[i+2]:0);
            out+=abc[(n>>>18)&63]+abc[(n>>>12)&63]+(left>1?abc[(n>>>6)&63]:"=")+(left>2?abc[n&63]:"=");
            if(out.length>=16384){parts.push(out);out="";}
        }if(out)parts.push(out);return parts.join("");
    }
    async function freezeJSON(raw,label) {
        const bytes=UTF8.encode(raw);need(bytes.length<=16777216,"bounded whole returned JSON");
        const rows=[];let at=0;
        do{
            const end=Math.min(at+675000,bytes.length),part=bytes.subarray(at,end),encoded=b64(part);
            const saved=await publish(encoded,label+".part-"+String(rows.length).padStart(4,"0")+".b64");
            rows.push({index:rows.length,start:at,end,raw_identity:pin(part),base64_identity:pin(encoded),...saved});
            at=end;
        }while(at<bytes.length);
        return{label,identity:pin(bytes),encoding:"canonical-base64",complete_parts:rows,complete_remote_readback_verified:true};
    }
    let outcome=null,failure=null;
    try{
        const startRaw=await fetchBlob(context.start.blob_sha);
        need(hashEqual(pin(startRaw),context.start),"durable START full identity");
        const start=JSON.parse(startRaw);
        need(start.execution_attempt===1&&start.execute_actual_semantic_review===true&&
            start.semantic_host.blob_sha==="97fde7ceb5c881a81af8d7940e578e13d9d1e508"&&
            start.semantic_inputs.blob_sha==="e64a81f919c65e832777ad229d15ec075e07311f",
            "exact root-authorized semantic-only host and stored-member inputs");
        const hostRaw=await fetchBlob(start.semantic_host.blob_sha),inputsRaw=await fetchBlob(start.semantic_inputs.blob_sha);
        need(hashEqual(pin(hostRaw),start.semantic_host)&&hashEqual(pin(inputsRaw),start.semantic_inputs),
             "entire fixed semantic-only host and input identities");
        notify({stage:"single-stored-semantic-host-call",START:context.start.blob_sha,execution_calls:1,selected_members:116,stored_member_parts:120,original_ZIP_parts:0});
        store(prefix+":actual-call-started",true);
        outcome=await new Function(hostRaw+";return loadBool116StoredSemanticOnly;")()(JSON.parse(inputsRaw),{
            fetchBlob,saveResult:async raw=>{
                store(prefix+":complete_inner_result_raw",raw);
                store(prefix+":complete_inner_result_identity",pin(raw));
                return await freezeJSON(raw,"complete-inner-semantic-result.json");
            },onProgress:async event=>{
                progress.push(event);store(prefix+":progress",progress);store(prefix+":last-progress",event);
                if(event.index===1||event.index===event.count||event.index%10===0)
                    notify({stage:"actual-progress",...event});
            }
        },{execute_actual_semantic_review:true});
        const raw=JSON.stringify(outcome,null,2)+"\n";
        store(prefix+":complete_host_return",outcome);store(prefix+":complete_host_return_raw",raw);
        store(prefix+":guard",{...guard,state:"HOST_RETURN_CAPTURED_SYNCHRONOUSLY",host_result_identity:pin(raw)});
        const frozen=await freezeJSON(raw,"complete-host-return.json");
        store(prefix+":complete_host_return_origin",frozen);
    }catch(error){
        failure={name:error.name,message:error.message,stack:error.stack||""};
        store(prefix+":complete_driver_failure",failure);
        store(prefix+":guard",{...guard,state:"FAILED_NO_RESTART",complete_failure:failure});
    }
    const captureMetadata=captures.map(({complete_text,...rest})=>rest);
    const audit={schema:"heptatorch.bool25-original116.stored-semantic-driver-audit.v2",START:context.start,
        source_semantic_host:context.host,source_semantic_inputs:context.loader_inputs,execution_calls:1,
        complete_read_events:reads,complete_publication_events:captureMetadata,complete_progress:progress,
        complete_host_return_origin:load(prefix+":complete_host_return_origin")||null,
        complete_driver_failure:failure,archive_program_executed:false,native_executed:false,
        ZIP_decoder_executed:false,original_ZIP_parts_fetched:0,repeated_semantic_call:false,qualification:"HOLD_FULL_ORIGINAL_QUALIFIER_BOUNDARIES"};
    const auditRaw=JSON.stringify(audit,null,2)+"\n";
    store(prefix+":complete_audit",audit);store(prefix+":complete_audit_raw",auditRaw);
    let auditOrigin=null,auditFailure=null;
    try{auditOrigin=await freezeJSON(auditRaw,"complete-driver-audit.json");store(prefix+":complete_audit_origin",auditOrigin);}
    catch(error){auditFailure={message:String(error),stack:error.stack||""};store(prefix+":audit_save_failure",auditFailure);}
    const status=failure||auditFailure?"FAIL_PRESERVED_NO_RESTART":
        (outcome&&outcome.result&&outcome.result.status);
    const terminal={schema:"heptatorch.bool25-original116.stored-semantic-driver-terminal.v2",status,
        START:context.start,complete_host_return_origin:load(prefix+":complete_host_return_origin")||null,
        complete_audit_origin:auditOrigin,complete_driver_failure:failure,audit_save_failure:auditFailure,
        published_capture_count:captures.length,read_count:reads.length,execution_calls:1,
        qualification:"HOLD_FULL_ORIGINAL_QUALIFIER_BOUNDARIES"};
    store(prefix+":complete_terminal",terminal);
    store(prefix+":guard",{...guard,state:"TERMINAL_PRESERVED_NO_RESTART",status});
    notify({stage:"actual-terminal",status,selected_members:outcome?.result.complete_original_member_readbacks?.length||0,
        inner_failure:outcome?.result.complete_failure||null,
        complete_host_return_origin:terminal.complete_host_return_origin,complete_audit_origin:auditOrigin,
        complete_driver_failure:failure,audit_save_failure:auditFailure});
    return terminal;
}
