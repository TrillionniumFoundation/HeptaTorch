"""Finite FE source routing plus independent complete captured family replay.

This is an extra prerequisite for using the unchanged historical FE endpoint
predicate. It does not edit that predicate, infer intermediate Owner snapshots,
compute tensor values, or qualify nonzero-family paths.
"""
import hashlib,json,stat,struct,zlib
from pathlib import Path

SOURCE="2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE="f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
FAMILY_SELECTORS={168,217,218,220,221}
WRAPPERS={
 "gradient_binding":"eb66fe3e47cfa0f15bf56a22d3e6c26ff1a5ed1c24af626012146b500dc52569",
 "tensor_row_release":"00c43b8f8d5c878c7a28988f60ddc0491794f23d019fdfdd3adbf17f5ac94767",
 "dtype_original_graph_node_release":"de513fa7a6cc12a17629b92dbdf1552e8b325d8f38113852cddee272df6f0768"}
CORE={
 "ua_family":"95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e",
 "ua_frame_family":"f2f7a6ab8936ffe110a1ebd03451cac71147fc59f1f48aa2bc062ecc0865ae7c",
 "entry":"59decba7e1d8b9f73c89ea3597718a467bec98482170f0872e8d8b5ec306ddb0",
 "ua2019_entry":"8ae178972aaabfaeb454f0e7269881ee8460499e4a1c4456276bd0ed239db615",
 "state_header":"53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86",
 "rankn_expand225_previous_command":"b23f447dca35540f9f3714199bc77b386585c79da1649f46a5b56b34f3e0a0e8"}
FALLBACKS={
 "gradient_binding":"06858b8c440e423010ae3fe23d6d7fb03336b8f7fc6554b33ca1dc1c57eb603f",
 "tensor_row_release":"4273d90b7e5083c44960476b7e840e59b350afc6f2181fb187811e0c32e51ca8",
 "dtype_original_graph_node_release":"7949759fc5ba5a2197d9c4743ba35161bd3349aa91110e8825433d4bd0ab0c9b"}
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
require=need
def source_obligations(actual,original,parser):
    for name,digest in CORE.items():need(sha(actual[name])==digest,"whole family machinery: "+name)
    need(actual["frame_valid"]==original["frame_valid"],"whole original malformed-envelope validator unchanged")
    rows={}
    for name,digest in WRAPPERS.items():
        body=actual[name];alias="ua2019_"+name
        need(sha(body)==digest and sha(actual[alias])==FALLBACKS[name],"whole current family router and selected body: "+name)
        need(parser.rename(actual[alias],alias,name)==original[name],"whole original800 body after declaration inverse: "+name)
        # The complete wrapper hashes above bind both nonzero alternatives too.
        # These exact terminal base blocks select the restored body only for
        # family values other than217/220. The observed scope below requires0.
        tail=('block base(v16:mutbuf,v17:u64)\n'
              '  v18:u64 = call(v16,v17) {"function":"'+alias+'"}\n'
              '  ret(v18)\nend\n').encode()
        need(body.endswith(tail),"exact family-zero terminal branch: "+name)
        rows[name]=dict(wrapper_sha256=digest,selected_name=alias,selected_sha256=FALLBACKS[name],
                        historical_sha256=sha(original[name]),whole_declaration_inverse_exact=True)
    return dict(schema="heptatorch.exact2350.FE-family-zero-source-condition.v1",
        source_sha256=SOURCE,changed_wrappers=rows,whole_family_machinery=CORE,
        original_frame_validator_sha256=sha(original["frame_valid"]),
        required_actual_state_word_offset=4088,required_actual_family=0,
        excluded_actual_request_opcodes=sorted(FAMILY_SELECTORS),
        family_getter_masks_low8_bits=True,frame_selector_only_uses_listed_opcodes=True,
        success_restores_initial_family_without_selector_claim=True,
        complete_actual_entry_raw_family_replay_mandatory=True,
        nonzero_family_equivalence_claimed=False,intermediate_owner_observed=False,
        original_all84words_all8tables_and_allocator_comparisons_unchanged=True,
        native_executed=False,Torch_executed=False)
def frames(raw, magic):
    result, at = [], 0
    while at<len(raw):
        require(at+16<=len(raw), 'complete physical frame header')
        observed,size = struct.unpack_from('<8sQ',raw,at)
        require(observed==magic and at+16+size<=len(raw) and size<=1<<20, 'physical frame extent and magic')
        result.append((raw[at:at+16+size],raw[at+16:at+16+size]))
        at += 16+size
    require(at==len(raw), 'all physical frame bytes consumed')
    return result
def replay_entry_family(native,inputs):
    directory=Path(native)/"entry-00"
    need(directory.is_dir(),"one original complete entry session")
    manifest_raw=inputs.bind(directory/"owner-blob-manifest.json")
    manifest=json.loads(manifest_raw)
    need(isinstance(manifest,dict) and manifest,"complete original Owner blob manifest")
    observed={};logical=0
    for digest,row in sorted(manifest.items()):
        need(digest==row["sha256"] and row["path"]=="complete-owner/"+digest+".bin.gz",
             "exact original content-addressed Owner path")
        path=directory/row["path"];compressed=inputs.bind(path,row["compressed_sha256"])
        need(len(compressed)==row["compressed_bytes"] and stat.S_IMODE(path.lstat().st_mode)==row["mode"],
             "whole original compressed Owner size and mode")
        decoder=zlib.decompressobj(31);raw=decoder.decompress(compressed,(64<<20)+1)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
             and len(raw)==row["bytes"]<=64<<20 and sha(raw)==digest,
             "complete original Owner bytes, CRC and SHA")
        if raw:
            need(len(raw)>=4096 and raw[64:72]==b"HTSINT02","whole native state prefix present")
            family=struct.unpack_from("<Q",raw,4088)[0]
            need(family==0,"actual complete Owner family is exactly zero")
        else:family=None
        observed[digest]=dict(bytes=len(raw),family=family);logical+=len(raw)
    need({p.name for p in (directory/"complete-owner").iterdir()}==
         {digest+".bin.gz" for digest in manifest},"all original complete Owner files included")
    journal_raw=inputs.bind(directory/"owner-frames.jsonl")
    journal=[json.loads(line) for line in journal_raw.splitlines()]
    requests_raw=inputs.bind(directory/"raw/requests.frames.bin")
    responses_raw=inputs.bind(directory/"raw/responses.frames.bin")
    requests=frames(requests_raw,b"HTOWNR01");responses=frames(responses_raw,b"HTOWNS01")
    intents_raw=inputs.bind(directory/"raw/request-intents.jsonl")
    intents=[json.loads(line) for line in intents_raw.splitlines()]
    transport=json.loads(inputs.bind(directory/"raw/transport.json"))
    need(len(journal)==len(requests)==len(responses)==len(intents)==transport["frames"],
         "complete raw request-response-journal-intent census")
    need(transport["schema"]=="heptatorch.f64.tensor-actual-transport.v1"
         and transport["status"]=="PASS" and transport["errors"]==[]
         and transport["exit_code"]==0 and transport["forced_cleanup"] is False
         and transport["stdout_EOF"] is True and transport["stderr_EOF"] is True
         and transport["selected_image_unchanged"] is True
         and transport["selected_native_sha256"]==transport["actual_proc_exe_sha256"]==IMAGE
         and transport["request_stream_sha256"]==sha(requests_raw)
         and transport["response_stream_sha256"]==sha(responses_raw),
         "complete actual original transport schema, native identity, streams and both EOFs")
    for filename,size_key,hash_key in (("stderr.bin","stderr_bytes","stderr_sha256"),
            ("extra-stdout-after-frames.bin","extra_stdout_bytes","extra_stdout_sha256")):
        raw=inputs.bind(directory/"raw"/filename,transport[hash_key])
        need(raw==b"" and transport[size_key]==0,"whole original native residual stream empty")
    fe=[];opcodes=set();commands_total=0;malformed=[]
    for i,(row,request,response,intent) in enumerate(zip(journal,requests,responses,intents)):
        physical,body=request;reply=response[1]
        need(row["index"]==i and row["request_bytes"]==len(body) and row["request_sha256"]==sha(body)
             and row["response_bytes"]==len(reply) and row["response_sha256"]==sha(reply),
             "all original journal physical request and response joins")
        need(intent["frame"]==i+1 and intent["intended_bytes"]==len(physical)
             and intent["intended_sha256"]==sha(physical),"whole actual transmitted request intent")
        commands = []
        if len(body) >= 32 and body[:8] == b'HTORCH03':
            count = struct.unpack_from('<Q', body, 8)[0]
            if 32 + count * 64 <= len(body):
                commands = [list(struct.unpack_from('<8Q', body, 32 + i * 64)) for i in range(count)]
        table_present=(len(body)>=32 and body[:8]==b"HTORCH03"
            and 32+64*struct.unpack_from("<Q",body,8)[0]<=len(body))
        if not table_present:
            need(row["status"]!=0 and row["records"]==0
                 and all(row["before"][key]==row["after"][key] for key in ("length","pointer","sha256")),
                 "original malformed envelope retains captured error and complete Owner rollback")
            malformed.append(dict(frame=i+1,label=row["label"],bytes=len(body),actual_status=row["status"]))
        need(commands==row["commands"],"every original command field read from raw bytes")
        values={command[0] for command in commands}
        need(not values&FAMILY_SELECTORS,"no request can activate a nonzero family inside a frame")
        opcodes.update(values);commands_total+=len(commands)
        for side in ("before","after"):
            endpoint=row[side];item=observed[endpoint["sha256"]]
            need(endpoint["length"]==item["bytes"] and (item["family"]==0 or item["bytes"]==0),
                 "every full original frame endpoint has the proven actual family")
        if row["label"] in ("same-frame-half-FE-binary-5","same-frame-half-FE-binary-6"):
            need(row["status"]==0 and row["records"]==2 and len(body)==228 and len(commands)==2
                 and [c[0] for c in commands]==[97,2],"whole exact successful FE source-proof scope")
            fe.append(dict(label=row["label"],frame=i+1,request_sha256=sha(body),
                           before=row["before"]["sha256"],after=row["after"]["sha256"],actual_family=0))
    need([x["label"] for x in fe]==["same-frame-half-FE-binary-5","same-frame-half-FE-binary-6"],
         "both original FE promotion requests actually executed once in original order")
    return dict(schema="heptatorch.exact2350.FE-family-zero-complete-raw-replay.v1",
        status="PASS_ALL_ACTUAL_ENTRY_FAMILY_ZERO_AND_SELECTED_OLD_FE_FUNCTIONS",
        complete_frames=len(journal),complete_commands=commands_total,
        complete_owner_blobs=len(manifest),complete_owner_logical_bytes=logical,
        actual_family_values=[0],excluded_selectors=sorted(FAMILY_SELECTORS),observed_opcodes=sorted(opcodes),
        original_malformed_envelopes=malformed,original_physical_frame_parser_whole_function_reused=True,
        exact_two_FE_requests=fe,all_original_full_Owner_and_numeric_replay_still_required=True,
        no_new_numeric_expected_values=True,intermediate_owner_snapshots_inferred=False,
        raw_manifest_sha256=sha(manifest_raw),journal_sha256=sha(journal_raw),
        complete_requests_sha256=sha(requests_raw),complete_responses_sha256=sha(responses_raw),
        complete_intents_sha256=sha(intents_raw),native_executed=False,Torch_executed=False)
