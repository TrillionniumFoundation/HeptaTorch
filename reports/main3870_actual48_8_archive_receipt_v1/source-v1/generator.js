function generateMain3870CompleteApplicationRelay(input,U){
 const need=(x,m)=>{if(!x)throw Error("main3870 relay source generation: "+m);};
 const clone=x=>JSON.parse(JSON.stringify(x)), enc=x=>JSON.stringify(x,null,2)+"\n";
 const NS="tools/main3870_actual48_8_archive_receipt_v1";
 const WP=".github/workflows/hia-main3870-actual48-8-archive-receipt.yml";
 const gh=x=>"$"+"{{ "+x+" }}";
 const flat=clone(input.complete_new_raw_files);
 need(Object.keys(flat).length===24,"24 complete source/data inputs before README and lock");
 const c=JSON.parse(flat["source-contract.json"]);
 need(c.namespace===NS&&c.current_workflow===WP&&c.run_id===50485801261&&c.job_id===155777459816&&c.artifact_id===17311350463,"fixed original execution");
 const parent=input.complete_parent_workflow;
 const original=parent.jobs.receive.steps;
 const checkout=clone(original[0]);checkout.name="Checkout complete fixed3870 original-archive receiver sources";
 checkout.with["sparse-checkout"]=NS+"\n"+WP;
 checkout.with.ref=gh("github.sha");
 const upload=original.find(x=>x.uses&&x.uses.startsWith("actions/upload-artifact@"));
 need(checkout.uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&upload.uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","complete original action pins retained");
 need(input.complete_download_action_manifest.includes("artifact-ids:")&&input.complete_download_action_manifest.includes("merge-multiple:")&&input.complete_download_action_source.includes("isSingleArtifactDownload || inputs.mergeMultiple"),"full fixed action ID/destination interface");
 flat["README.md"]="# Original main3870 48/8 application archive receipt\n\n"+
 "This independent receiver reads the finalized archive from run 50485801261, job 155777459816, attempt 1, head c6da90ef5a264c324a63b80be136e3e5e0e9a58c. It does not compile, link, import Torch, or execute archived application or qualifier code.\n\n"+
 "The fixed original artifact is 17311350463: 127,450,064 bytes, SHA-256 d471b7e14845fd77a30c247f917c88c62f5d75c032c23d584ebc897e120114f0. Its four complete ZIP members are validated, including the 128,924,447-byte original gzip. The original gzip/TAR reader checks all 4,385 original files, complete headers/PAX/modes, CRC/ISIZE, hashes, padding and EOF. The two original HTTP/ZIP implementations are copied without edits. The TAR reader has only two schema-literal edits with complete forward and reverse evidence.\n\n"+
 "Selection is exact: 56 complete context, reference, report and outer-process files, plus every one of the seven original case files for all 112 processes. There are 840 original files. The nine logical selection groups are not assumed to be nine transport windows. Once all actual bytes exist, deterministic packing assigns whole original files to at most 16 independently bounded windows. Every original file remains complete. No case is selected by success alone.\n\n"+
 "Each transport window preserves the original 128-file, 16 MiB single-file, 64 MiB original-data, 96 MiB export, 4 MiB encoded, 1 MiB stream, 900,000-byte part and 16,384-character chunk bounds. A new explicit cumulative 192 MiB bound applies to the entire selected set. A single complete original file that cannot fit an existing window bound is refused. The source does not claim an actual window count or selected byte total before receipt.\n\n"+
 "Prepare downloads the fixed original ZIP once and writes a complete handoff containing all selected original bytes, every deterministic encoded stream, and the complete window plan. GitHub outputs bind the plan's whole SHA/bytes and the finalized handoff artifact ID. Window jobs use this exact ID, retain their complete emitted JSONL streams, reread all complete files and regenerate every codec row before stdout. They bind the same receiving run/head/attempt/workflow and preserve distinct prepare/window job roles. The handoff action's ZIP is not claimed to have been independently downloaded by the host; original selected bytes and all plan/stream identities are independently checked again.\n\n"+
 "Whole original report relationships are checked separately. If an unexpected report shape or relationship refuses, the complete exception and null actual counts are retained alongside all original bytes. That state is HOLD, not application PASS. Transport success by itself is not an application qualification, a replay of the original comparator, or host receipt of the whole ZIP. The original 12 public fields, 14 archived reference fields, 426 option/domain distinction, and historical four 1 ULP differences are not changed.\n\n"+
 "Source admission uses CPython 3.12 -I -S -B, compiles complete fixed Python sources without executing archived programs, checks all complete input identities before/after, and preserves the original official run/jobs/artifact snapshots. No generic archive control suite is rerun. Current source authoring has not received the ZIP and has not run Python or an application.\n\n"+
 "The workflow has one prepare job and a fail-fast:false window matrix derived only from the actual complete plan. Every diagnostic/window upload runs with always(); finalization retains all original step outcomes and full official artifact identities. A failed window does not make another window PASS. All terminal metadata and complete logs remain required by the subsequent independent host receiver.\n";
 const lock={schema:"heptatorch.main3870.original-application-receipt-source-lock.v1",namespace:NS,files:Object.fromEntries(Object.entries(flat).sort(([a],[b])=>a.localeCompare(b)).map(([n,s])=>[n,U.identity(s)])),qualification:"SOURCE_ONLY",original_programs_executed:false};
 flat["source-lock.json"]=enc(lock);
 const files=Object.fromEntries(Object.entries(flat).map(([n,s])=>[NS+"/"+n,s]));
 const pins=Object.fromEntries(Object.entries(files).sort(([a],[b])=>a.localeCompare(b)).map(([n,s])=>[n,U.identity(s)]));
 const locksha=U.identity(flat["source-lock.json"]).sha256;
 const verify=String.raw`set -euo pipefail
python3.12 -I -S -B - <<'PY'
import hashlib,json,os,stat,sys
from pathlib import Path
assert __debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
pins=`+JSON.stringify(pins,null,2)+String.raw`
root=Path.cwd().resolve(strict=True)
fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
actual={}
for name,expected in sorted(pins.items()):
    path=root/name
    assert path.resolve(strict=True)==path
    before=path.lstat()
    physical={key:getattr(before,key) for key in fields}
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    with path.open("rb") as stream:
        assert physical=={key:getattr(os.fstat(stream.fileno()),key) for key in fields}
        raw=stream.read()
        assert physical=={key:getattr(os.fstat(stream.fileno()),key) for key in fields}
    assert physical=={key:getattr(path.lstat(),key) for key in fields}
    got={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    assert got==expected,name
    if name.endswith(".py"):
        compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    actual[name]=got
print(json.dumps({"status":"PASS_COMPLETE_MAIN3870_ARCHIVE_RECEIPT_SOURCE_PINS","complete_inputs":actual,"native_executed":False,"Torch_executed":False},sort_keys=True),flush=True)
PY
`;
 const sourceStep=role=>({name:"Verify every complete receiver source and all original evidence pins",run:verify+"python3.12 -I -S -B "+NS+"/receive.py --mode source --source-lock-sha256 "+locksha+' --output "$RUNNER_TEMP/main3870-archive-'+role+'/source"\n'});
 const uploadStep=(id,name,path)=>({name:"Preserve "+id+" complete bytes and every failure",id,if:"always()",uses:upload.uses,with:{name,path,"include-hidden-files":true,"if-no-files-found":"error","retention-days":30,"compression-level":6}});
 const prepare=[
 checkout,
 sourceStep("prepare"),
 {name:"Receive the fixed original ZIP once and preserve all840 complete original files",id:"prepare_bytes",env:{GITHUB_TOKEN:gh("github.token")},run:"set -euo pipefail\npython3.12 -I -S -B "+NS+"/receive.py --mode prepare --source-lock-sha256 "+locksha+' --output "$RUNNER_TEMP/main3870-archive-prepare/received" --cache "$RUNNER_TEMP/main3870-archive-original-cache"\n'},
 uploadStep("handoff","main3870-actual48-8-handoff-"+gh("github.run_id")+"-"+gh("github.run_attempt"),gh("runner.temp")+"/main3870-archive-prepare/received/handoff")
 ];
 prepare.push(uploadStep("evidence","main3870-actual48-8-prepare-"+gh("github.run_id")+"-"+gh("github.run_attempt"),gh("runner.temp")+"/main3870-archive-prepare\n!"+gh("runner.temp")+"/main3870-archive-prepare/received/handoff/**"));
 prepare.push({name:"Bind both finalized artifacts without changing the prepare outcome",id:"finalized",if:"always()",env:{
  GITHUB_TOKEN:gh("github.token"),RECEIPT_OUTCOME:gh("steps.prepare_bytes.outcome"),
  HANDOFF_OUTCOME:gh("steps.handoff.outcome"),HANDOFF_ID:gh("steps.handoff.outputs.artifact-id"),HANDOFF_DIGEST:gh("steps.handoff.outputs.artifact-digest"),
  EVIDENCE_OUTCOME:gh("steps.evidence.outcome"),EVIDENCE_ID:gh("steps.evidence.outputs.artifact-id"),EVIDENCE_DIGEST:gh("steps.evidence.outputs.artifact-digest")
 },run:"set -euo pipefail\npython3.12 -I -S -B "+NS+"/finalize.py --role prepare --source-lock-sha256 "+locksha+' --output "$RUNNER_TEMP/main3870-archive-prepare-finalization"\n'});
 const windowCheckout=clone(checkout);
 const window=[
 windowCheckout,sourceStep("window"),
 {name:"Download only the exact finalized same-run complete handoff artifact",
 uses:"actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093",
 with:{"artifact-ids":gh("needs.prepare.outputs.handoff_id"),"merge-multiple":true,path:gh("runner.temp")+"/main3870-archive-handoff"}},
 {name:"Reread all original window files and emit complete source-bound byte ranges",id:"window_bytes",
 env:{PLAN_SHA256:gh("needs.prepare.outputs.plan_sha256"),PLAN_BYTES:gh("needs.prepare.outputs.plan_bytes"),WINDOW_INDEX:gh("matrix.window")},
 run:"set -euo pipefail\npython3.12 -I -S -B "+NS+"/receive.py --mode window --source-lock-sha256 "+locksha+' --handoff-root "$RUNNER_TEMP/main3870-archive-handoff" --plan-sha256 "$PLAN_SHA256" --plan-bytes "$PLAN_BYTES" --window "$WINDOW_INDEX" --output "$RUNNER_TEMP/main3870-archive-window/received"\n'},
 uploadStep("evidence","main3870-actual48-8-window-"+gh("matrix.window")+"-"+gh("github.run_id")+"-"+gh("github.run_attempt"),gh("runner.temp")+"/main3870-archive-window"),
 {name:"Bind this finalized complete window and retain its actual outcome",if:"always()",
 env:{GITHUB_TOKEN:gh("github.token"),RECEIPT_OUTCOME:gh("steps.window_bytes.outcome"),WINDOW_INDEX:gh("matrix.window"),
 EVIDENCE_OUTCOME:gh("steps.evidence.outcome"),EVIDENCE_ID:gh("steps.evidence.outputs.artifact-id"),EVIDENCE_DIGEST:gh("steps.evidence.outputs.artifact-digest")},
 run:"set -euo pipefail\npython3.12 -I -S -B "+NS+"/finalize.py --role window --source-lock-sha256 "+locksha+' --output "$RUNNER_TEMP/main3870-archive-window-finalization"\n'}
 ];
 const wf={name:"Receive complete original main3870 wide48 and wide8 application evidence",
 on:{push:{branches:clone(parent.on.push.branches),paths:[WP,NS+"/**"]},workflow_dispatch:{}},
 permissions:clone(parent.permissions),jobs:{
 prepare:{"runs-on":"ubuntu-24.04","timeout-minutes":30,outputs:{
 plan_sha256:gh("steps.prepare_bytes.outputs.plan_sha256"),plan_bytes:gh("steps.prepare_bytes.outputs.plan_bytes"),windows:gh("steps.prepare_bytes.outputs.windows"),
 handoff_id:gh("steps.finalized.outputs.handoff_id"),handoff_sha256:gh("steps.finalized.outputs.handoff_sha256"),handoff_bytes:gh("steps.finalized.outputs.handoff_bytes")
 },steps:prepare},
 window:{needs:"prepare",if:gh("needs.prepare.result == 'success'"),"runs-on":"ubuntu-24.04","timeout-minutes":30,
 strategy:{"fail-fast":false,"max-parallel":2,matrix:{window:gh("fromJSON(needs.prepare.outputs.windows)")}},steps:window}
 }};
 files[WP]=enc(wf);
 const records=Object.entries(files).map(([path,raw])=>({path,...U.identity(raw)}));
 return {schema:"heptatorch.main3870.complete-original-application-relay-production.v1",namespace:NS,workflow:WP,
 files,complete_roster:records,complete_source_pin_count:Object.keys(pins).length,prepare_steps:prepare.length,window_steps:window.length,
 source_lock:U.identity(flat["source-lock.json"]),source_contract:U.identity(flat["source-contract.json"]),
 complete_parent_workflow:U.identity(input.complete_parent_workflow_raw),download_action:"d3f86a106a0bac45b974a628896c90dbdf5c8093",
 exact_selected_original_files:840,complete_native_cases:112,Python_executed:false,archive_received:false,native_reexecuted:false,qualification:"SOURCE_ONLY"};
}
