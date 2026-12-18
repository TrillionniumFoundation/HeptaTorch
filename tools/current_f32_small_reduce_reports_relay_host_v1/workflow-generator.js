function generateOwner69CriticalRelayWorkflow(files, identity) {
    const ns="tools/current_f32_small_reduce_reports_relay_v1";
    const ledger=JSON.parse(files[ns+"/source-edits.json"]);
    const contract=JSON.parse(files[ns+"/source-contract.json"]);
    const pins={...ledger.current_sources,...ledger.fixed_original_source_pins,
        [ns+"/source-edits.json"]:identity(files[ns+"/source-edits.json"])};
    const sorted=Object.fromEntries(Object.entries(pins).sort(([a],[b])=>a<b?-1:a>b?1:0));
    const sparse=[ns,contract.current_workflow,"tools/current_f32_small_reduce_failure_recovery_v1",
        ".github/workflows/hia-current-f32-small-reduce-failure-recovery.yml",
        "tools/explicit2492_short32_failure_recovery_v1/recover.py",
        "tools/scoped_complete2487_binary_pure_values_v1/receive.py"].join("\n");
    const upload={path:"${{ runner.temp }}/owner69-critical-relay","include-hidden-files":true,
        "if-no-files-found":"error","retention-days":30,"compression-level":6};
    const workflow={name:"Relay ten complete original Owner69 reports without native replay",
        on:{push:{branches:["main","hia/continuation-20261215"],
            paths:[contract.current_workflow,ns+"/**"]},workflow_dispatch:{}},
        permissions:{contents:"read",actions:"read"},
        jobs:{relay:{"runs-on":"ubuntu-24.04","timeout-minutes":30,
            steps:[
                {name:"Check out complete relay and unchanged original receiver",
                 uses:"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
                 with:{"persist-credentials":false,"sparse-checkout":sparse,"sparse-checkout-cone-mode":false}},
                {name:"Pin every complete source and execute unchanged original source controls",
                 run:ledger.workflow_pin_prefix+JSON.stringify(sorted,null,2)+ledger.workflow_pin_suffix},
                {name:"Read the fixed reports ZIP and relay ten complete original files",
                 id:"receipt",env:{GITHUB_TOKEN:"${{ github.token }}"},
                 run:'set -euo pipefail\npython3.12 -I -S -B '+ns+'/receive.py --output "$RUNNER_TEMP/owner69-critical-relay/received"\n'},
                {name:"Upload the entire received reports archive and source evidence",id:"evidence",if:"always()",
                 uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
                 with:{name:"owner69-ten-original-reports-${{ github.run_id }}-${{ github.run_attempt }}",...upload}},
                {name:"Retry the entire retained evidence upload once",id:"retry",
                 if:"always() && steps.evidence.outcome == 'failure'",
                 uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
                 with:{name:"owner69-ten-original-reports-${{ github.run_id }}-${{ github.run_attempt }}-retry",...upload}},
                {name:"Require the complete finalized relay artifact identity",if:"always()",
                 env:{GITHUB_TOKEN:"${{ github.token }}",FIRST_OUTCOME:"${{ steps.evidence.outcome }}",
                    FIRST_ID:"${{ steps.evidence.outputs.artifact-id }}",FIRST_DIGEST:"${{ steps.evidence.outputs.artifact-digest }}",
                    RETRY_OUTCOME:"${{ steps.retry.outcome }}",RETRY_ID:"${{ steps.retry.outputs.artifact-id }}",
                    RETRY_DIGEST:"${{ steps.retry.outputs.artifact-digest }}",RECEIPT_OUTCOME:"${{ steps.receipt.outcome }}"},
                 run:ledger.finalizer_whole_after}
            ]}}};
    return JSON.stringify(workflow,null,2)+"\n";
}