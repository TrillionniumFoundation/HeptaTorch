(async function review(H,IO,G,inputPin){
"use strict";
const checks=[],whole=[],routes=[],closure=[];
function need(ok,name,detail){checks.push({name,pass:!!ok,...(detail===undefined?{}:{detail})});if(!ok)throw Error(name);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),count=(v,x)=>v.split(x).length-1;
const reg=function regions(raw){const out={},m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)];for(let i=0;i<m.length;i++)out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);return out};
const I=JSON.parse(await IO.read(inputPin)),b={};
const reads=await Promise.allSettled(Object.entries(I.sources).map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
for(let i=0;i<reads.length;i++){need(reads[i].status==="fulfilled","whole-read-"+Object.keys(I.sources)[i]);const x=reads[i].value;b[x.role]=x.raw;for(const key of ["blob_sha","bytes","sha256"])need(H.identity(x.raw)[key]===x.pin[key],x.role+"-"+key);whole.push({role:x.role,pin:x.pin,complete_read:true});}
const C=b.core,S=b.controls,W=b.workflow,P=b.prior_program,PW=b.prior_workflow;
const R=JSON.parse(b.request),D=JSON.parse(b.derivation),prior=JSON.parse(b.prior_input);
const K=JSON.parse(C.split("FIXED_CONTRACT = json.loads(r'''")[1].split("''')")[0]);
const c=reg(C),a=reg(b.ancestor),s=reg(S);
need(eq(Object.keys(R),["schema","contract","sources"])&&R.schema==="heptatorch.typed-common.reader-output-parts.input.v1"&&eq(R.contract,K),"closed-whole-current-contract");
const map={program:"core",controls:"controls",prior_input:"prior_input",prior_program:"prior_program",prior_workflow:"prior_workflow"};
need(eq(Object.keys(R.sources),Object.keys(map)),"five-exact-fixed-source-roles");
for(const [role,key]of Object.entries(map))need(eq(R.sources[role],I.sources[key]),"complete-source-"+role);
need(eq(prior.program,I.sources.prior_program)&&eq(K.prior_input,I.sources.prior_input)&&eq(K.prior_program,I.sources.prior_program)&&eq(K.reader_origin.workflow,I.sources.prior_workflow),"entire-original-source-association");
need(K.reader_origin.run_id===51506614585&&K.reader_origin.job_id===159177746524&&K.reader_origin.head==="42a3b658036aa2f3c8cee8f2f4196b84b3a2033c"&&K.reader_origin.run_attempt===1,"fixed-successful-reader-origin");
need(K.artifact.id===17738999231&&K.artifact.archive_bytes===1645097&&K.artifact.archive_sha256==="8f4d39feb77fbe0ba5fe88115ed226c51941be024450e45eaac8d27a33605ffc"&&K.artifact.name==="complete-stopped-typed-common-readback-51506614585-1","exact-new-artifact-identity");
const roles=["candidate-build-stdout","candidate-build-stderr","current-native-entry-source-controls","common-report","logical-report","tracked-report","complete-source-readmission","readback","archive-manifest","archive-sums","archive-report"];
const members=roles.slice(0,7).map(x=>x+".raw").concat(["readback.json","original-archive-manifest.json","original-archive-SHA256SUMS.txt","original-archive-report.json"]);
need(eq(K.targets.map(x=>x.role),roles)&&eq(K.targets.map(x=>x.member),members)&&eq(prior.requests.map(x=>x.role),roles.slice(0,7)),"exact-eleven-names-and-seven-original-requests");
let bytes=0;for(let i=0;i<7;i++){need(eq(K.targets[i].identity,prior.requests[i].expected_identity),"full-original-index-"+i);if(i>=2){bytes+=K.targets[i].identity.bytes;need(K.targets[i].limit===K.targets[i].identity.bytes,"exact-known-bytes-"+i);}else need(K.targets[i].limit===16777216,"stream-cap-"+i);}
need(bytes===12120829,"known-five-complete-byte-total");
need(eq(K.targets.slice(7).map(x=>x.limit),[1048576,16777216,8192,16777216])&&K.targets[8].limit<prior.manifest_limit&&K.targets[10].limit<prior.manifest_limit,"explicit-stricter-control-caps");
need(eq(Object.values(K.limits),[1645097,11,67108864,400000,180,800000,30,900,2097152,65536]),"all-fixed-byte-time-parts-console-bounds");
for(const [key,value]of Object.entries({api_requests_max:1,storage_redirect_requests_max:1,automatic_retries:0,require_one_storage_redirect:true,HTTPS_only:true,cross_host_Authorization:false,immutable_blob_POSTs_max:180,immutable_blob_GETs_max:180,refs_or_trees_or_commits_written:false,source_artifact_data_executed:false,old_log_and_archive_budgets_reopened:false}))need(K.policy[key]===value,"exact-policy-"+key);
const preserved=["ReaderError","need","utc","identity","encoded","decode","whole","save","fresh_output","NoRedirect","storage_request","safe_error","bounded_response","blob_api_request","blob_api_response","packet","manifest_frames"];
need(eq(D.whole_original_helpers_preserved,preserved),"seventeen-whole-original-helpers");
for(const name of preserved)need(c[name]===a[name],"whole-original-helper-"+name,{identity:H.identity(c[name])});
const changes=[
{name:"download_once",edits:[["17715734938","17738999231",2]]},
{name:"split_blob_parts",edits:[['    raw.decode("utf-8", errors="strict")\n','    raw.decode("utf-8", errors="strict")\n    if raw == b"":\n        return [dict(ordinal=0, offset=0, identity=identity(raw), raw=raw)]\n',1]]},
{name:"immutable_blob_roundtrip",edits:[["0 < len(raw)","0 <= len(raw)",1]]},
{name:"checked_exact_members",edits:[['== 4, "EXACT_FOUR_DISTINCT_TARGET_NAMES"','== 11, "EXACT_ELEVEN_DISTINCT_TARGET_NAMES"',1],['need(set(selected) == set(names), "ZIP_ALL_EXACT_TARGET_MEMBERS_REQUIRED")','need(set(selected) == set(names) and len(infos) == 11\n         and set(seen) == set(names), "ZIP_CLOSED_EXACT_ELEVEN_MEMBERS_REQUIRED")',1],['    return selected, rows\n\n\n\n','    return selected, rows\n\n\n\n\n',1]]}
];
for(const route of changes){let v=a[route.name];for(let n=0;n<route.edits.length;n++){const [x,y,k]=route.edits[n];need(count(v,x)===k,"forward-count-"+route.name+"-"+n);v=v.split(x).join(y);}need(v===c[route.name],"whole-forward-"+route.name);for(let n=route.edits.length-1;n>=0;n--){const [x,y,k]=route.edits[n];need(count(v,y)===k,"inverse-count-"+route.name+"-"+n);v=v.split(y).join(x);}need(v===a[route.name],"whole-inverse-"+route.name);routes.push({...route,before:H.identity(a[route.name]),after:H.identity(c[route.name]),complete_forward:true,complete_inverse:true});}
need(eq(D.complete_definition_order,Object.keys(c))&&D.definitions.length===32,"all-thirtytwo-complete-definition-order");
for(const row of D.definitions){need(row.complete_source===c[row.name]&&eq(H.identity(row.complete_source),row.identity),"whole-assembly-"+row.name);if(row.complete_before_source!==null)need(row.complete_before_source===a[row.name],"whole-assembly-before-"+row.name);}
need(D.complete_header+D.definitions.map(x=>x.complete_source).join("")===C,"entire-core-assembly");
need(D.complete_source_control_file===S&&eq(D.source_controls,I.sources.controls),"entire-SOURCE-assembly");
need(D.complete_workflow===W&&eq(D.workflow,I.sources.workflow)&&eq(D.fixed_input,I.sources.request)&&eq(D.new_program,I.sources.core),"entire-workflow-and-input-assembly");
for(const key of ["actual_CPython","actual_archive_GET","actual_immutable_original_report_POST","refs_written"])need(D[key]===false,"no-unperformed-claim-"+key);
need(P.includes('save(output / (request["role"] + ".raw"), body)')&&P.includes('save(output / "readback.json", report_raw)'),"original-reader-exact-raw-file-writer");
for(const name of members.slice(8))need(P.includes('"'+name+'"'),"original-control-member-"+name);
need(PW.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02")&&PW.includes("complete-stopped-typed-common-readback-${{ github.run_id }}-${{ github.run_attempt }}"),"whole-prior-upload-action-and-artifact-name");
for(const token of ["WHOLE_ORIGINAL_SUCCESSFUL_READER_NOT_NATIVE_QUALIFICATION","COMPLETE_ORIGINAL_FAILED_RUN_ORIGIN","ORIGINAL_FAILED_STATES_REMAIN_FAILURE","ORIGINAL_PAX_ARTIFACT_METADATA","ORIGINAL_PAX_ARTIFACT_ORIGIN","PRIOR_READER_SOURCE_WHOLE_IDENTITY","ALL_ORIGINAL_READER_SOURCES_UNCHANGED","WHOLE_ORIGINAL_ARCHIVE_MANIFEST","ORIGINAL_FULL_PAX_IDENTITY_JOIN","EXACT_ORIGINAL_TWO_CHECKSUM_LINES","ORIGINAL_ARCHIVE_REPORT_COMPLETE_JOIN","ORIGINAL_CONTROL_FILE_FULL_IDENTITY","UNIQUE_COMPLETE_ORIGINAL_MANIFEST_MEMBERS","ORIGINAL_MANIFEST_CANONICAL_MEMBER","SEVEN_EXACT_ORIGINAL_REQUESTS","SEVEN_UNIQUE_SELECTED_REPORT_ROWS","ENTIRE_SELECTED_ORDER_MATCHES_ORIGINAL_MANIFEST","SELECTED_ROLE_AND_ORIGINAL_MEMBER_JOIN","SELECTED_WHOLE_BODY_IDENTITY_AND_MANIFEST_JOIN","FIVE_ORIGINAL_INDEX_IDENTITIES","WHOLE_ORIGINAL_SOURCE_JSON_OBJECT","EXACT_ORIGINAL_DEDUPLICATED_BODY_ROLE","ALL_ORIGINAL_COMPLETE_COUNTS_AND_BODY_ROLES"])need(c.validate_original_records.includes('"'+token+'"'),"complete-join-"+token);
need(c.validate_original_records.includes('same_value(row["original_member"], member)')&&c.validate_original_records.includes('same_value(row["identity"], fact)')&&c.validate_original_records.includes('same_value(fact, request["expected_identity"])'),"whole-original-member-three-identities");
need(c.capture.indexOf("source.read_complete_source(")<c.capture.indexOf("raw = download_once("),"complete-stopped-SOURCE-before-network");
need(c.capture.indexOf("predicted_stream, predicted_frame = manifest_frames(")<c.capture.indexOf('immutable_blob_roundtrip(chunk["raw"]'),"full-manifest-preflight-before-first-POST");
for(const marker of ["COMPLETE_EXACT_PART_RECEIPT","ALL_CURRENT_READER_SOURCES_PHYSICALLY_UNCHANGED","ALL_ELEVEN_LOCAL_ORIGINALS_RECHECKED"])need(c.capture.includes(marker),"actual-after-readback-"+marker);
need(c.capture.includes('os.environ.pop("HEPTA_IMMUTABLE_PART_TOKEN", None)')&&c.capture.includes("del token\n        token = None")&&c.capture.includes("signed_URL_retained=False")&&c.capture.includes("failure = safe_error(error)"),"token-lifetime-and-error-sanitization");
need(!C.includes('"/git/refs"')&&!C.includes('"/git/trees"')&&!C.includes('"/git/commits"')&&c.blob_api_request.includes('"/" + expected_sha'),"fixed-Git-blob-only-API");
need(c.plan_parts.includes("original_files_JSON_reserialized=False")&&c.plan_parts.includes("source_data_executed=False"),"original-bytes-data-only");
const names=K.source_names;need(names.length===32&&new Set(names).size===32,"closed-SOURCE32-names");
for(const name of names)need(S.includes('"'+name+'"'),"source-case-"+name);
for(const call of ["core.unpack_bundle","core.validate_original_records","core.split_blob_parts","core.immutable_blob_roundtrip","core.storage_request","core.manifest_frames","core.input_contract"])need(s.run.includes(call),"actual-source-call-"+call);
need(s.run.includes('core.need("HEPTA_IMMUTABLE_PART_TOKEN" not in os.environ')&&s.run.includes("synthetic_fixture_data_explicit=True")&&s.run.includes("actual_network=False"),"SOURCE-token-free-explicit-offline-fixtures");
need(s.run.includes("set(cases)==set(names) and len(cases)==32")&&s.run.includes("(caught is None)==(expected is None)"),"actual-positive-and-required-refusal");
for(const marker of ['value["size"] = float(value["size"])','value["content"] = "A==="',"crc[at] ^= 1",'large_body = b"x" * 6200000'])need(S.includes(marker),"concrete-negative-input-"+marker);
need(s.read_complete_source.includes("len(actual_files) == 65")&&s.read_complete_source.includes('actual_dirs == {".", "inputs", "controls"}')&&s.read_complete_source.includes('core.same_value(core.decode(body), row["value"])'),"stopped-whole65file3dir-reader");
need(s.run.includes('traceback="".join(traceback.format_exception(error))')&&s.run.includes("len(core.encoded(summary)) <= core.CONSOLE_RESERVE"),"complete-source-failure-primary-with-console-cap");
const paths=W.split("          sparse-checkout: |\n")[1].split("      - name:")[0].trimEnd().split("\n").map(x=>x.trim().replace(/^\//,""));
need(eq(paths,I.expected_runtime_paths)&&paths.length===7&&new Set(paths).size===7,"exact-seven-sparse-checkout-paths");
need(eq(JSON.parse(W.split("pins=json.loads(r'''")[1].split("''')")[0]),Object.values(R.sources).concat([I.sources.request])),"exact-six-bootstrap-whole-pins");
need(W.includes("permissions:\n  actions: read\n  contents: write")&&count(W,"HEPTA_IMMUTABLE_PART_TOKEN: ${{ github.token }}")===1,"minimal-permissions-capture-only-token");
need(W.includes("paths:\n      - '"+I.sources.request.path+"'")&&W.includes("github.run_attempt == 1")&&W.includes("cancel-in-progress: false"),"single-request-first-attempt-trigger");
for(const x of ["persist-credentials: false","sparse-checkout-cone-mode: false","ref: ${{ github.sha }}","timeout-minutes: 30","--kill-after=30s 180s","--kill-after=30s 960s","if: always()","include-hidden-files: true"])need(W.includes(x),"workflow-contract-"+x);
need(!W.split("    steps:\n")[0].includes("${{ runner."),"no-job-runner-context");
need(count(W,'--request-sha256 "'+I.sources.request.sha256+'"')===2,"both-CLI-digests");
need(W.includes('test "$(cat "$HEPTA_TYPED_PARTS_SCOPE/source.exit")" = "0"')&&W.includes('test ! -s "$HEPTA_TYPED_PARTS_SCOPE/source.stderr"')&&W.includes("assert len(out)+len(err)<=65536"),"SOURCE-exit-and-combined-console-reserve");
const runBlocks=[],lines=W.split("\n");for(let i=0;i<lines.length;i++)if(lines[i]==="        run: |"){const out=[];for(i++;i<lines.length&&lines[i].startsWith("          ");i++)out.push(lines[i].slice(10));i--;runBlocks.push(out.join("\n")+"\n");}
need(runBlocks.length===3,"three-complete-run-blocks");for(let i=0;i<runBlocks.length;i++)need(runBlocks[i].length<=21000,"inline-run-limit-"+i,{characters:runBlocks[i].length});
const pins=Object.values(R.sources).concat([I.sources.request,I.sources.workflow]);
const found=await Promise.allSettled(pins.map(async pin=>({pin,node:await G.readPath(I.tree,pin.path)})));
for(let i=0;i<found.length;i++){need(found[i].status==="fulfilled","base-tree-read-"+i);const {pin,node}=found[i].value,existing=["prior_input","prior_program","prior_workflow"].some(k=>R.sources[k].path===pin.path);need(existing?node&&node.sha===pin.blob_sha&&node.type==="blob":node===null,"base-tree-path-identity-"+i);closure.push({path:pin.path,before:node,after:pin,existing_exact:existing});}
return{schema:"heptatorch.typed-common.immutable-parts.complete-hosted-review.v1",status:"PASS_COMPLETE_SOURCE_AND_FIXED_TRANSPORT_CONSTRUCTION_ONLY",input:inputPin,checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((v,x)=>v+x.pin.bytes,0),complete_forward_inverse_routes:routes,exact_runtime_path_closure:closure,fixed_session:K,actual_CPython_SOURCE_executed:false,actual_archive_GET:false,actual_original_parts_POST:false,actual_native:false,qualification:false,refs_written:false,remaining_required:"actual CPython SOURCE32; exact new artifact; all eleven original identity joins; every immutable part POST+GET; root whole reconstruction"};
})