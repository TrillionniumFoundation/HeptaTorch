(async function review(H,IO,G,inputPin){
"use strict";const checks=[],whole=[],routes=[],closure=[];
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const reg=function regions(raw){const out={},m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)];for(let i=0;i<m.length;i++)out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);return out};
function need(ok,name,detail){checks.push({name,pass:!!ok,...(detail===undefined?{}:{detail})});if(!ok)throw Error(name);}
const I=JSON.parse(await IO.read(inputPin)),b={};
const reads=await Promise.allSettled(Object.entries(I.sources).map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
for(let i=0;i<reads.length;i++){need(reads[i].status==="fulfilled","whole-read-"+Object.keys(I.sources)[i]);const x=reads[i].value;b[x.role]=x.raw;for(const key of ["blob_sha","bytes","sha256"])need(H.identity(x.raw)[key]===x.pin[key],x.role+"-whole-"+key);whole.push({role:x.role,pin:x.pin});}
const D=JSON.parse(b.derivation),R=JSON.parse(b.request),prior=JSON.parse(b.prior_input),K=R.contract,C=b.core,S=b.controls,W=b.workflow,c=reg(C),s=reg(S),a=reg(b.typed_core),as=reg(b.typed_source);
need(eq(JSON.parse(C.split("FIXED_CONTRACT = json.loads(r'''")[1].split("''')")[0]),K),"entire-executable-contract-request-equality");
need(R.schema==="heptatorch.mean-comparisons.reader-output-parts.input.v1"&&eq(Object.keys(R),["schema","contract","sources"]),"closed-current-mean-schema");
const sourceMap={program:"core",controls:"controls",prior_input:"prior_input",prior_program:"prior_program",prior_workflow:"prior_workflow"};need(eq(Object.keys(R.sources),Object.keys(sourceMap)),"five-exact-source-roles");for(const [role,key]of Object.entries(sourceMap))need(eq(R.sources[role],I.sources[key]),"exact-fixed-source-"+role);
need(eq(K.prior_input,I.sources.prior_input)&&eq(K.prior_program,I.sources.prior_program)&&eq(prior.program,I.sources.prior_program)&&eq(K.reader_origin.workflow,I.sources.prior_workflow),"all-whole-original-producer-pins");
need(K.reader_origin.run_id===51504012083&&K.reader_origin.job_id===159169199157&&K.reader_origin.head==="80ea1f181c855659bd6ff5d582ec37bffa4e719c"&&K.reader_origin.run_attempt===1,"exact-stopped-reader-origin");
need(K.artifact.id===17740057012&&K.artifact.name==="complete-stopped-seven-comparison-readback-51504012083-1"&&K.artifact.archive_bytes===3887557&&K.artifact.archive_sha256==="5d3c77492a27c35ec11c8b2295035ce6ef64ade3ad5f3f1f740c033fe0f51fbe","exact-new-mean-artifact");
need(K.session_id==="mean-reader515040-artifact17740057012-independent-v1"&&prior.artifact.id===17732128707,"distinct-new-session-and-original-closed-archive");
const roles=["core-mean-a","core-mean-b","public-mean-tensor-a","public-mean-tensor-b","public-mean-functional-a","public-mean-functional-b","readback","archive-manifest","archive-sums","archive-report"];
const members=roles.slice(0,6).map(x=>x+".json").concat(["readback.json","original-archive-manifest.json","original-archive-SHA256SUMS.txt","original-archive-report.json"]);
need(eq(K.targets.map(x=>x.role),roles)&&eq(K.targets.map(x=>x.member),members)&&eq(prior.requests.map(x=>x.role),roles.slice(0,6)),"closed-ten-original-members-and-six-roles");
let total=0;for(let n=0;n<6;n++){need(eq(K.targets[n].identity,prior.requests[n].expected_identity),"whole-known-identity-"+n);if(prior.requests[n].expected_identity){total+=K.targets[n].identity.bytes;need(K.targets[n].limit===K.targets[n].identity.bytes,"exact-known-bound-"+n);}else need(K.targets[n].limit===16777216,"unknown-comparison-original-bound-"+n);}
need(total===5516988&&eq(K.targets[2].identity,K.targets[3].identity)&&K.targets[2].identity.blob_sha==="cda48e0d5dfb770065ff6e84f4011cd5e5bc893f","two-separate-original-roles-same-whole-body");
need(eq(Object.values(K.limits),[3887557,10,67108864,400000,180,800000,30,900,2097152,65536]),"exact-explicit-current-bounds");
need(eq(K.targets.slice(6).map(x=>x.limit),[1048576,16777216,8192,16777216])&&K.targets[7].limit<prior.manifest_limit&&K.targets[9].limit<prior.manifest_limit,"explicit-new-control-file-caps");
const typedK=JSON.parse(b.typed_core.split("FIXED_CONTRACT = json.loads(r'''")[1].split("''')")[0]);
need(eq(K.policy,typedK.policy),"unchanged-fixed-one-plus-one-180-pair-no-retry-policy");
for(const [kind,oldRaw,newRaw,oldPin,newPin]of [["core",b.typed_core,C,I.sources.typed_core,I.sources.core],["source",b.typed_source,S,I.sources.typed_source,I.sources.controls]]){
const d=D[kind],old=reg(oldRaw),now=reg(newRaw);need(eq(d.before,oldPin)&&eq(d.after,newPin)&&eq(d.complete_order,Object.keys(now)),"complete-"+kind+"-lineage-identities-and-order");
need(d.complete_before_header===oldRaw.slice(0,oldRaw.search(/^(?:def|class) /m)),"complete-"+kind+"-original-header");
let reconstructed=d.complete_after_header;let reverse=d.complete_before_header;
for(const row of d.definitions){need(row.complete_after===now[row.name]&&eq(row.after_identity,H.identity(now[row.name]))&&eq(row.before_identity,H.identity(old[row.name])),"whole-"+kind+"-definition-"+row.name);
if(row.whole_original_preserved){need(row.complete_after===old[row.name]&&row.complete_before===null,"whole-"+kind+"-preserved-"+row.name);reverse+=row.complete_after;}
else{need(row.complete_before===old[row.name],"whole-"+kind+"-changed-before-"+row.name);need(oldRaw.split(row.complete_before).length===2&&newRaw.split(row.complete_after).length===2,"complete-"+kind+"-unique-region-"+row.name);reverse+=row.complete_before;routes.push({kind,name:row.name,before:row.before_identity,after:row.after_identity,complete_forward:true,complete_inverse:true});}
reconstructed+=row.complete_after;}
need(reconstructed===newRaw&&reverse===oldRaw,"entire-"+kind+"-full-forward-inverse-byte-reassembly");}
need(Object.keys(c).length===32&&D.core.definitions.filter(x=>x.whole_original_preserved).length===24&&D.source.definitions.filter(x=>x.whole_original_preserved).length===6,"twentyfour-core-six-source-whole-helpers");
for(const name of ["whole","save","NoRedirect","storage_request","safe_error","bounded_response","blob_api_request","blob_api_response","manifest_frames","split_blob_parts","immutable_blob_roundtrip"])need(c[name]===a[name],"complete-bounded-transport-helper-"+name);
need(c.download_once===a.download_once.replaceAll("17738999231","17740057012"),"one-independent-artifact-only-download-derivation");
need(c.checked_exact_members===a.checked_exact_members.replaceAll("ELEVEN","TEN").replace(/\b11\b/g,"10"),"exact-closed10-all-ZIP-header-boundary");
need(c.unpack_bundle===a.unpack_bundle.replaceAll("ELEVEN","TEN").replace(/\b11\b/g,"10"),"complete10-ZIP-CRC-UTF8-original-byte-boundary");
need(D.workflow.complete_before===b.typed_workflow&&D.workflow.complete_after===W&&eq(D.workflow.after,I.sources.workflow),"complete-workflow-whole-forward-inverse");
for(const marker of ["SIX_EXACT_ORIGINAL_REQUESTS","SIX_UNIQUE_SELECTED_REPORT_ROWS","TWO_ORIGINAL_INDEX_IDENTITIES","ENTIRE_SELECTED_ORDER_MATCHES_ORIGINAL_MANIFEST","SELECTED_WHOLE_BODY_IDENTITY_AND_MANIFEST_JOIN","EXACT_ORIGINAL_DEDUPLICATED_BODY_ROLE","ALL_ORIGINAL_COMPLETE_COUNTS_AND_BODY_ROLES"])need(c.validate_original_records.includes(marker),"full-six-original-semantic-association-"+marker);
need(c.validate_original_records.includes('"heptatorch.stopped-seven-comparison-readback.v1"')&&c.validate_original_records.includes('"PASS_COMPLETE_SIX_STOPPED_COMPARISON_READBACK"'),"actual-prior-readback-schema-status");
need(c.validate_original_records.includes('"heptatorch.public4019-unified-native.complete-archive.v1"')&&c.validate_original_records.includes('"PASS_COMPLETE_SINGLE_COMMON_BUILD_MODE_PRESERVING_ARCHIVE_READBACK"'),"actual-prior-archive-report-schema-status");
need(c.validate_original_records.includes('type(member["size"]) is int and 0 < member["size"] == len(body)')&&c.validate_original_records.includes('unique[key] = "comparison-body-" + str(len(unique))'),"original-nonempty-comparison-and-dedup-contract");
need(c.validate_original_records.includes('same_value(row["original_member"], member)')&&c.validate_original_records.includes('same_value(row["identity"], fact)')&&c.validate_original_records.includes('same_value(report["complete_fixed_inputs_after"], [source, program])'),"complete-original-body-source-and-manifest-association");
need(b.prior_program.includes('save(output / (request["role"] + ".json"), body)')&&b.prior_program.includes('unique_bodies[key] = ("comparison-body-"'),"whole-original-writer-exact-filenames-and-dedup");
for(const name of members.slice(6))need(b.prior_program.includes('"'+name+'"'),"prior-complete-control-name-"+name);
need(b.prior_workflow.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02")&&b.prior_workflow.includes("path: ${{ runner.temp }}/seven-stopped-comparison-readback-${{ github.run_id }}-${{ github.run_attempt }}/"),"whole-original-single-output-directory-upload");
need(c.capture.indexOf("source.read_complete_source(")<c.capture.indexOf("raw = download_once(")&&c.capture.indexOf("predicted_stream, predicted_frame = manifest_frames(")<c.capture.indexOf('immutable_blob_roundtrip(chunk["raw"]'),"SOURCE-before-network-and-full-console-preflight-before-POST");
need(c.capture.includes("reader_run=51504012083")&&c.capture.includes("artifact_id=17740057012")&&!c.capture.includes("51506614585")&&!c.download_once.includes("17738999231"),"no-typed-session-reopen");
need(c.capture.includes('os.environ.pop("HEPTA_IMMUTABLE_PART_TOKEN", None)')&&c.capture.includes("failure = safe_error(error)")&&c.capture.includes("ALL_TEN_LOCAL_ORIGINALS_RECHECKED"),"bounded-token-and-complete-after-readback");
need(K.source_names.length===32&&new Set(K.source_names).size===32,"exact-SOURCE32-profile");
for(const name of K.source_names)need(S.includes('"'+name+'"'),"actual-source-case-"+name);
need(s.synthetic_originals.includes('status="PASS_COMPLETE_SIX_STOPPED_COMPARISON_READBACK"')&&s.synthetic_originals.includes('schema="heptatorch.public4019-unified-native.complete-archive.v1"')&&s.synthetic_originals.includes('complete_selected_files=6'),"positive-synthetic-fixture-matches-actual-original-schema");
need(s.synthetic_originals.includes('ordinal=2 if ordinal == 3 else ordinal')&&s.run.includes("COMPLETE_SHARED_ORIGINAL_BODY_TWO_ROLES_NOT_DROPPED")&&s.run.includes("five_complete_unique_synthetic_comparisons=True"),"actual-positive-two-roles-share-one-body-not-dropped");
need(s.run.includes('large_body = b"x" * 7000000')&&7000000*10>67108864,"actual-ten-member-aggregate-refusal-exceeds-current-limit");
need(s.run.includes('core.need("HEPTA_IMMUTABLE_PART_TOKEN" not in os.environ')&&s.run.includes("set(cases)==set(names) and len(cases)==32")&&s.run.includes("(caught is None)==(expected is None)"),"actual-token-free-closed-positive-refusal-run");
need(s.read_complete_source.includes("len(actual_files) == 65")&&s.read_complete_source.includes('actual_dirs == {".", "inputs", "controls"}')&&s.read_complete_source.includes('core.same_value(core.decode(body), row["value"])'),"whole-stopped-65file3dir-source-readback");
const paths=W.split("          sparse-checkout: |\n")[1].split("      - name:")[0].trimEnd().split("\n").map(x=>x.trim().replace(/^\//,""));
need(eq(paths,I.exact_runtime_paths)&&paths.length===7&&new Set(paths).size===7,"exact-seven-current-sparse-paths");
need(eq(JSON.parse(W.split("pins=json.loads(r'''")[1].split("''')")[0]),Object.values(R.sources).concat([I.sources.request])),"whole-six-bootstrap-inputs");
for(const x of ["permissions:\n  actions: read\n  contents: write","persist-credentials: false","sparse-checkout-cone-mode: false","github.run_attempt == 1","--kill-after=30s 180s","--kill-after=30s 960s","timeout-minutes: 30","if: always()","include-hidden-files: true"])need(W.includes(x),"actual-workflow-"+x);
need(W.split("HEPTA_IMMUTABLE_PART_TOKEN: ${{ github.token }}").length===2&&!W.split("    steps:\n")[0].includes("${{ runner."),"capture-only-token-no-job-runner-context");
need(W.includes("paths:\n      - '"+I.sources.request.path+"'")&&W.split('--request-sha256 "'+I.sources.request.sha256+'"').length===3,"only-new-mean-request-trigger-and-both-CLI-digests");
need(!W.includes("typed-common")&&W.includes('test ! -s "$HEPTA_MEAN_PARTS_SCOPE/source.stderr"')&&W.includes("assert len(out)+len(err)<=65536"),"independent-mean-scope-combined-console-reserve");
const runs=[],lines=W.split("\n");for(let i=0;i<lines.length;i++)if(lines[i]==="        run: |"){const v=[];for(i++;i<lines.length&&lines[i].startsWith("          ");i++)v.push(lines[i].slice(10));i--;runs.push(v.join("\n")+"\n");}need(runs.length===3,"three-complete-run-blocks");for(let i=0;i<runs.length;i++)need(runs[i].length<=21000,"run-character-limit-"+i,{characters:runs[i].length});
const pins=Object.values(R.sources).concat([I.sources.request,I.sources.workflow]);
const found=await Promise.allSettled(pins.map(async pin=>({pin,node:await G.readPath(I.base.tree,pin.path)})));
for(let i=0;i<found.length;i++){need(found[i].status==="fulfilled","base-tree-read-"+i);const {pin,node}=found[i].value,old=["prior_input","prior_program","prior_workflow"].some(k=>R.sources[k].path===pin.path);need(old?node&&node.sha===pin.blob_sha&&node.type==="blob":node===null,"existing-exact-or-new-runtime-path-"+i);closure.push({path:pin.path,before:node,after:pin,existing_exact:old});}
return{schema:"heptatorch.mean-comparisons.immutable-parts.complete-review.v1",status:"PASS_SOURCE_FIRST_EXACT_TEN_FILE_CONSTRUCTION_ONLY",input:inputPin,checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,x)=>n+x.pin.bytes,0),complete_region_forward_inverse:routes,complete_runtime_path_closure:closure,fixed_contract:K,actual_CPython_SOURCE:false,actual_archive_GET:false,actual_original_parts_POST:false,typed_session_reopened:false,old_logs_or_archive_reopened:false,actual_native:false,qualification:false,refs_written:false};
})