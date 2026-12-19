"use strict";
const E209_COMPLETE_IDENTITIES = {
  "official/run": {
    "bytes": 13807,
    "sha256": "d972aba7edcd87f2c25244c8f91841218bf5639cdd57ceb5a242bc0c65a3f2f2"
  },
  "official/jobs": {
    "bytes": 15404,
    "sha256": "3b9e7891135e4d0d52d5eba7f42a232c7b71c8498307d9bdb6a20e71c4d5f9b8"
  },
  "official/artifacts": {
    "bytes": 1554,
    "sha256": "4f646c69853c527d0ecce16f3c1d01858272583da53b03708250b3b5ee8d83c2"
  },
  "official/job-log": {
    "bytes": 2233886,
    "sha256": "e82f3cc40e1f91a57e04b2190e1e35b09690b202eaf758fb79842469958ac2ea"
  },
  "source/baseline_run": {
    "bytes": 4576,
    "sha256": "8d8ae2c4d156c90321df0dbc12a44aa0ef8c6005af81fbeca2228ef358bbd501"
  },
  "source/baseline_readback": {
    "bytes": 31281,
    "sha256": "14dcbedce886332daf58ac55bfb2413b9c42a2ed81948d51722a52c7890a5586"
  },
  "source/common": {
    "bytes": 5488,
    "sha256": "635a21c41c79fcefb974df6e390e0b5d1f4ab64cda1e50a9beabdb111f3427f0"
  },
  "source/contract": {
    "bytes": 24701,
    "sha256": "8fbcf5cd5a57015b266c1699e674a33c72655dde3cf7e3141963a01bb523018e"
  },
  "source/workflow": {
    "bytes": 141671,
    "sha256": "e3a1c9be389612114caf95282a4c429f31a121aaf93ba7f601a98298533e3dd4"
  },
  "source/baseline_observe": {
    "bytes": 18540,
    "sha256": "9d74ecbc895e1f48ec71005e58cea950ea31c27a66a163f61015591749bfb07e"
  },
  "source/Runtime": {
    "bytes": 43601,
    "sha256": "2098d15fe8b5f4d5697d555cd275c7f471236257dada8586b2c72184ecf39cb9"
  }
};

function reviewPublicAutogradE209Terminal(input, U) {
    const checks = [];
    function need(ok, reason, facts) {
        if (!ok) throw new Error("e209 complete terminal review: " + reason);
        checks.push({ordinal:checks.length+1,reason,facts:facts===undefined?null:facts});
    }
    function same(a,b) { return JSON.stringify(a) === JSON.stringify(b); }
    function definition(source,name) {
        const at=source.indexOf("def "+name+"(");
        need(at>=0 && (at===0 || source[at-1]==="\n"),"exact top-level function "+name);
        const end=source.indexOf("\ndef ",at+1);
        return source.slice(at,end<0?source.length:end).replace(/\n+$/,"")+"\n";
    }
    const f=input.fixed;
    need(input.schema==="heptatorch.public-autograd-e209-terminal.complete-inputs.v1","complete input schema");
    need(f.repository==="TrillionniumFoundation/HeptaTorch" && f.run_id===50522783305 &&
        f.job_id===155895648838 && f.head_sha==="e2096550858d6d387041d7fe6b83632b93e500b9" &&
        f.run_attempt===1 && f.workflow_id===460478916 &&
        f.workflow_path===".github/workflows/hia-public-tensor-autograd-frontend.yml" &&
        f.branch==="hia/continuation-20261215","complete immutable original execution tuple");
    const evidence={}, source={};
    need(same(Object.keys(input.complete_official),["run","jobs","artifacts","job-log"]),"all four complete official originals");
    need(same(Object.keys(input.complete_sources),["baseline_run","baseline_readback","common","contract","workflow","baseline_observe","Runtime"]),"all seven complete exact-head source originals");
    for (const [group,rows] of [["official",input.complete_official],["source",input.complete_sources]]) {
        for (const [role,row] of Object.entries(rows)) {
            need(typeof row.raw==="string","whole original UTF8 text "+group+"/"+role);
            const actual=U.identity(row.raw), want=E209_COMPLETE_IDENTITIES[group+"/"+role];
            need(same(actual,want) && same(actual,{bytes:row.origin.bytes,sha256:row.origin.sha256}),
                "entire immutable identity "+group+"/"+role,actual);
            need(/^[0-9a-f]{40}$/.test(row.origin.blob_sha),"complete Git locator "+group+"/"+role);
            if(group==="source") {
                need(row.origin.repository_full_name===f.repository && row.origin.ref===f.head_sha,
                     "original source is from actual e209 head "+role);
                source[role]=row.raw;
            } else evidence[role]=row.raw;
        }
    }
    const run=JSON.parse(evidence.run), jobs=JSON.parse(evidence.jobs), artifacts=JSON.parse(evidence.artifacts);
    need(run.id===f.run_id && run.workflow_id===f.workflow_id && run.head_sha===f.head_sha &&
        run.head_branch===f.branch && run.run_attempt===f.run_attempt && run.path===f.workflow_path &&
        run.repository.full_name===f.repository,"official run exact source and attempt");
    need(run.status==="completed" && run.conclusion==="failure","actual run remains completed failure");
    need(jobs.total_count===1 && Array.isArray(jobs.jobs) && jobs.jobs.length===1,"complete one-job list");
    const job=jobs.jobs[0];
    need(job.id===f.job_id && job.run_id===f.run_id && job.head_sha===f.head_sha &&
        job.run_attempt===f.run_attempt && job.head_branch===f.branch,"official job exact source and attempt");
    need(job.status==="completed" && job.conclusion==="failure" &&
        typeof job.completed_at==="string" && Date.parse(job.completed_at)>Date.parse(job.started_at),
        "original job terminal failure and whole lifetime");
    const numbers=[...Array.from({length:58},(_,i)=>i+1),...Array.from({length:8},(_,i)=>110+i)];
    need(same(job.steps.map(s=>s.number),numbers),"complete official 66-step order including setup and post steps");
    const skipped=new Set([45,46,47,48,49,50,53,57]);
    for(const step of job.steps) {
        need(step.status==="completed" && step.conclusion===
            (step.number===44?"failure":skipped.has(step.number)?"skipped":"success"),
            "actual complete step "+step.number,{name:step.name,conclusion:step.conclusion});
    }
    const firstFailure=job.steps.filter(s=>s.conclusion==="failure");
    need(firstFailure.length===1 && firstFailure[0].number===44 &&
        firstFailure[0].name==="Execute ordinary Tensor creation add query read release and persistent Owner lifetimes on both fresh images",
        "exact first and only failed step");
    const names=source.workflow.split("\n").filter(x=>/^\s+(?:- )?name: /.test(x)).map(x=>{
        const value=x.replace(/^\s+(?:- )?name: /,"");
        return value[0]==='"'?JSON.parse(value):value;
    });
    for(const step of job.steps.filter(s=>s.number>=2&&s.number<=58))
        need(names.includes(step.name),"whole fixed workflow contains actual step "+step.number);
    const lines=evidence["job-log"].split("\n");
    const traces=lines.map((s,i)=>s.includes("Traceback (most recent call last):")?i:-1).filter(i=>i>=0);
    need(traces.length===1,"one complete original Python traceback");
    const end=lines.findIndex((s,i)=>i>traces[0]&&s.includes("##[error]Process completed with exit code"));
    need(end>traces[0] && lines[end].endsWith("##[error]Process completed with exit code 1."),
        "traceback ends at original exit one");
    const traceback=lines.slice(traces[0],end+1).join("\n")+"\n";
    for(const fragment of [
        'baseline_run.py", line 68, in run',
        'conclusion = pure.review_observation(contract, installed, selected, side)',
        'baseline_readback.py", line 336, in review_observation',
        'session, history = read_session(row, c, contract, proof)',
        'baseline_readback.py", line 157, in read_session',
        'c.need(runtime["schema"] == "heptatorch.public.tensor-autograd-runtime.v1"',
        'common.py", line 17, in need',
        'ValueError: public Tensor: actual original persistent session and honest closure boundary'
    ]) need(traceback.includes(fragment),"entire observed stack fragment "+fragment);
    need(lines.filter(x=>x.includes("##[error]")).length===1,"no later archive error overwrites the first failure");
    const readSession=definition(source.baseline_readback,"read_session");
    const predicateStart=readSession.indexOf('    c.need(runtime["schema"]');
    const predicateEnd=readSession.indexOf('\n    for fact in runtime["complete_source_and_image_inputs"]:',predicateStart);
    need(predicateStart>=0&&predicateEnd>predicateStart,"complete original failed compound predicate bounded by its original successor");
    const predicate=readSession.slice(predicateStart,predicateEnd)+"\n";
    need(predicate.includes('and runtime["complete_original_build_readback"] == build_proof') &&
         !predicate.includes("canonical("),"this historical failed reader still contains direct Python proof equality");
    need(source.baseline_readback.split("\n")[156].trim()==='c.need(runtime["schema"] == "heptatorch.public.tensor-autograd-runtime.v1"' &&
         source.baseline_readback.split("\n")[335].trim()==="session, history = read_session(row, c, contract, proof)",
         "whole immutable source line coordinates agree with actual traceback");
    need(source.baseline_run.indexOf("pure.process_receipt(record, c, contract)") <
         source.baseline_run.indexOf("conclusion = pure.review_observation(contract, installed, selected, side)"),
         "source control flow reaches read_session only after outer process receipt call; receipt bytes not received");
    need(source.baseline_run.includes('for side in ("a", "b"):') &&
         source.baseline_run.includes('record["status"] = "PASS_FINITE_NATIVE_APPLICATION"') &&
         source.baseline_run.indexOf('record["status"] = "PASS_FINITE_NATIVE_APPLICATION"') >
         source.baseline_run.indexOf("conclusion = pure.review_observation(contract, installed, selected, side)"),
         "no application success record is set before failed pure review");
    const contract=JSON.parse(source.contract);
    for(const role of ["baseline_run","baseline_readback","common","baseline_observe","Runtime"]) {
        const path=input.complete_sources[role].origin.path;
        need(same(contract.production_files[path],U.identity(source[role])),
             "actual contract pins complete original "+role);
    }
    need(source.workflow.includes(input.complete_sources.contract.origin.sha256),"whole workflow pins actual complete contract");
    need(source.baseline_observe.includes('journal=str(runtime.journal)') &&
         source.baseline_observe.includes('report["sessions"].append(item)') &&
         source.baseline_observe.includes('len(report["sessions"]) == 3'),
         "any future journal paths must come from complete actual observation sessions; source plan alone is not actual");
    need(source.Runtime.includes('complete_original_build_readback=self._proof') &&
         source.Runtime.includes('_dump(self._journal / "runtime.json", dict('),
         "complete runtime source writes full original proof into runtime.json");
    need(artifacts.total_count===2 && Array.isArray(artifacts.artifacts) && artifacts.artifacts.length===2,
         "complete two-artifact original list");
    const wanted=[
        {id:17326170444,name:"hia-public-dtype-frontend-50522783305-1",size_in_bytes:1597052729,
         digest:"sha256:30c6bf22afec7b1d7de1234751cc3d2f1a02f695eb2abf5d0641ebc7dd2179bc"},
        {id:17324749758,name:"hia-main3777-qualified-streamed-50522783305-1",size_in_bytes:110295556,
         digest:"sha256:419bb31f0faf21f73127e093e986a63d606e5d61753157db9079f7173d03ca47"}
    ];
    for(const want of wanted) {
        const a=artifacts.artifacts.find(x=>x.id===want.id);
        need(a && Object.entries(want).every(([k,v])=>a[k]===v) && a.expired===false,
             "entire exact original artifact descriptor "+want.id,want);
        need(a.workflow_run.id===f.run_id && a.workflow_run.head_sha===f.head_sha &&
             a.workflow_run.head_branch===f.branch,"artifact source custody "+want.id);
        need(evidence["job-log"].includes("Final size is "+want.size_in_bytes+" bytes. Artifact ID is "+want.id) &&
             evidence["job-log"].includes("SHA256 digest of uploaded artifact zip is "+want.digest.slice(7)),
             "complete upload log independently agrees with artifact descriptor "+want.id);
    }
    const archiveRows=[];
    for(const line of lines) {
        const m=/^\d{4}-\d\d-\d\dT[0-9:.]+Z (\{.*\})$/.exec(line);
        if(!m || m[1].includes('"encoded"')) continue;
        let row;try{row=JSON.parse(m[1]);}catch{continue;}
        if(/ARCHIVE_READBACK|EVIDENCE_UPLOAD_FINALIZED/.test(row.status||""))archiveRows.push({raw:m[1],value:row});
    }
    need(same(archiveRows.map(x=>x.raw),input.expected_archive_records),"complete uncompressed archive and finalized upload records recovered from original whole log");
    need(archiveRows.length===2,"exact two relevant original uncompressed archive records");
    const tar=archiveRows.find(x=>x.value.status==="PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK").value;
    need(tar.archive_sha256==="4d6d2ffb7d21dc380cc4f108576c63cc7e787b208e3304059608861ae753b0db" &&
         tar.full_payload_bytes===4079272719 && tar.members===44284 && tar.qualification==="transport-only",
         "producer-reported whole TAR readback, explicitly not host byte receipt");
    const finalized=archiveRows.find(x=>x.value.status==="COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED").value;
    need(finalized.artifact_id===17324749758 && finalized.earlier_failure_conclusions_changed===false,
         "archive completion does not reclassify failed computation");
    return {
        schema:"heptatorch.public-autograd-e209-terminal.complete-review.v1",
        status:"PASS_COMPLETE_ORIGINAL_TERMINAL_FAILURE_RECORD_ONLY",
        check_count:checks.length,complete_checks:checks,
        original_execution:f,official_conclusion:"failure",
        complete_original_input_identities:E209_COMPLETE_IDENTITIES,
        complete_original_steps:job.steps,
        complete_original_artifacts:artifacts.artifacts,
        complete_original_traceback:traceback,
        whole_log_lines:lines.length,traceback_line_interval:[traces[0]+1,end+1],
        exact_failed_source_function:readSession,
        exact_failed_compound_predicate:predicate,
        complete_original_archive_stdout:archiveRows,
        source_inference:{
            outer_process_receipt_call_returned_before_trace_location:true,
            actual_original_outer_process_receipt_received:false,
            failed_reader_uses_direct_Python_proof_equality:true,
            failed_inner_clause_identified_from_original_runtime_bytes:false,
            tuple_list_is_not_asserted_as_actual_inner_failure:true
        },
        missing_actual_original_bytes:{
            application_report:true,observation_report:true,runtime_json_and_complete_build_proof:true,
            raw_Owner_and_request_and_stdout_and_stderr:true,complete_native_archive_reports:true,
            whole_artifact_ZIPs_and_TAR_payloads:true
        },
        honest_execution_boundary:{
            original_public_dtype_steps_34_and_35_success_in_official_job:true,
            original_baseline_step_44_failed:true,
            autograd_steps_46_and_47_skipped:true,
            pinned_Torch_step_49_skipped:true,final_qualifier_step_50_skipped:true,
            actual_matmul_numerical_qualification:false,actual_autograd_numerical_qualification:false,
            previous_source_only_checks_reclassified:false,original_failure_reclassified:false,
            new_native_or_Python_or_Torch_execution:false,ZIP_or_archive_decoder_executed:false,
            production_or_contract_or_source_pins_changed:false,refs_written:false
        }
    };
}
