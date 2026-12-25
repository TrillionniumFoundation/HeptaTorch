"use strict";
function derivePrivateImportWorkflow(H, oldWorkflowRaw, oldInputRaw, newInputRaw, oldProgramRaw, newProgramRaw, pins) {
    const same = (a,b) => JSON.stringify(order(a)) === JSON.stringify(order(b));
    function order(x) {
        if(Array.isArray(x)) return x.map(order);
        if(x!==null && typeof x==="object") return Object.fromEntries(Object.keys(x).sort().map(k=>[k,order(x[k])]));
        return x;
    }
    const checkLog = [];
    const check = (ok, label) => { if(!ok) throw new Error(label); checkLog.push(label); };
    const counts = (raw,s) => raw.split(s).length-1;
    const identity = (raw,pin) => { const got=H.identity(raw); for(const k of ["blob_sha","bytes","sha256"])check(got[k]===pin[k],"whole fixed "+pin.path+" "+k); };
    identity(oldWorkflowRaw,pins.before_workflow);
    identity(oldInputRaw,pins.before_input);
    identity(newInputRaw,pins.after_input);
    identity(oldProgramRaw,pins.before_program);
    identity(newProgramRaw,pins.after_program);
    const before=JSON.parse(oldWorkflowRaw),oldW=JSON.parse(oldInputRaw),W=JSON.parse(newInputRaw);
    const after=JSON.parse(oldWorkflowRaw),job="portable-pytorch-source-oracle";
    const oldPrefix=pins.before_program.path.slice(0,-"/workflow.py".length);
    const prefix=pins.after_program.path.slice(0,-"/workflow.py".length);
    const getConst=(raw,key)=>{
        const prefix=key+" = ";
        const rows=raw.split("\n").filter(x=>x.startsWith(prefix));
        check(rows.length===1,"one complete static constant "+key);
        const value=JSON.parse(rows[0].slice(prefix.length));
        check(typeof value==="string","ordinary string constant "+key);
        return value;
    };
    const oldSchema=getConst(oldProgramRaw,"SCHEMA"),schema=getConst(newProgramRaw,"SCHEMA");
    check(getConst(oldProgramRaw,"PREFIX")===oldPrefix && getConst(newProgramRaw,"PREFIX")===prefix,"actual program namespace");
    check(pins.before_input.path===oldPrefix+"/workflow-input.json" && pins.after_input.path===prefix+"/workflow-input.json","exact actions input locations");
    check(same(Object.keys(before.jobs),[job]) && before.jobs[job]["timeout-minutes"]===360,"original real job and hard cap");
    check(same(before.on,{push:{branches:["hia/continuation-20261215"],paths:[oldW.selection_path]}}),"single original future selection trigger");
    check(W.selection_path===prefix+"/actual-producer-selection.json","new future-only selection location");
    check(W.job===oldW.job && W.job===job,"same real consumer job");
    check(same(oldW.retained_files,W.retained_files) && oldW.retained_file_count===68 && W.retained_file_count===68
        && W.retained_commit===oldW.retained_commit && W.retained_tree===oldW.retained_tree
        && W.retained_file_bytes===oldW.retained_file_bytes,"all original68 retained identities");
    for(const field of ["budget","outer_budget","branch_caps","supervision_caps","emission"])
        check(same(oldW[field],W[field]),"whole unchanged contract "+field);
    check(same(W.fixed.cases,oldW.fixed.cases),"original37-case complete source identity");
    check(same(W.programs.workflow,pins.after_program),"new input binds whole actual launcher");
    const names=W.files.map(x=>x.path), sorted=[...new Set(names)].sort();
    check(same(names,sorted) && names.length===W.file_count &&
          W.files.reduce((n,p)=>n+p.bytes,0)===W.file_bytes &&
          W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count,"exact new ordered execution census");
    for(const p of W.files) check(same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]) &&
        /^[0-9a-f]{40}$/.test(p.blob_sha) && /^[0-9a-f]{64}$/.test(p.sha256) &&
        Number.isSafeInteger(p.bytes) && p.bytes>0,"complete runtime descriptor "+p.path);
    check(!names.includes(W.selection_path) && !names.includes(pins.after_input.path) &&
          !names.includes(pins.after_workflow_path),"selection, self input and workflow are external checkout additions");
    const oldCheckout=[...oldW.files.map(x=>x.path),pins.before_input.path,pins.before_workflow.path,oldW.selection_path].sort().map(x=>"/"+x);
    check(same(before.jobs[job].steps[0].with["sparse-checkout"].split("\n"),oldCheckout),"entire old rooted checkout union");
    const newCheckout=[...names,pins.after_input.path,pins.after_workflow_path,W.selection_path].sort().map(x=>"/"+x);
    check(new Set(newCheckout).size===newCheckout.length && newCheckout.length===W.file_count+3,"entire new rooted checkout union");
    after.on.push.paths=[W.selection_path];
    after.jobs[job].steps[0].with["sparse-checkout"]=newCheckout.join("\n");
    const literalRoutes=[];
    for(let n=1;n<=4;n++) {
        const original=before.jobs[job].steps[n].run;
        let raw=original;
        const edits=[];
        function replace(beforeText,afterText,count,label) {
            check(beforeText.length>0 && counts(raw,beforeText)===count,"YAML stage"+n+" "+label+" count");
            edits.push({before:beforeText,after:afterText,count,label});
            raw=raw.split(beforeText).join(afterText);
        }
        if(n===1) {
            const m=raw.match(/^expected=(\{[^\r\n]+\})$/m);
            check(m!==null && same(JSON.parse(m[1]),pins.before_input),"complete inline input descriptor");
            replace("expected="+m[1],"expected="+JSON.stringify(pins.after_input),1,"fixed inline whole input");
            check(oldSchema===schema && oldSchema.endsWith(".v1"),"original Actions schema unchanged");
            check(counts(raw,oldSchema.slice(0,-3)+".initial-compile.v1")===1,"original initial report schema retained");
        }
        replace('"$GITHUB_WORKSPACE/'+pins.before_program.path+'"',
                '"$GITHUB_WORKSPACE/'+pins.after_program.path+'"',1,"actual launcher path");
        replace('"$GITHUB_WORKSPACE/'+pins.before_input.path+'"',
                '"$GITHUB_WORKSPACE/'+pins.after_input.path+'"',1,"actual input path");
        replace("--input-sha256 "+pins.before_input.sha256,
                "--input-sha256 "+pins.after_input.sha256,1,"externally fixed full input SHA");
        let inverse=raw;
        for(const e of [...edits].reverse()) {
            check(counts(inverse,e.after)===e.count,"whole YAML inverse stage"+n+" "+e.label);
            inverse=inverse.split(e.after).join(e.before);
        }
        check(inverse===original,"entire stage"+n+" body reverse equality");
        after.jobs[job].steps[n].run=raw;
        literalRoutes.push({stage:n,edits,before:H.identity(original),after:H.identity(raw)});
    }
    const leafPaths=[["on","push","paths"],["jobs",job,"steps",0,"with","sparse-checkout"],
        ...[1,2,3,4].map(n=>["jobs",job,"steps",n,"run"])];
    const valueAt=(obj,path)=>path.reduce((o,k)=>o[k],obj);
    const setAt=(obj,path,value)=>{let o=obj;for(const k of path.slice(0,-1))o=o[k];o[path.at(-1)]=value;};
    const operations=leafPaths.map(path=>({path,before:valueAt(before,path),after:valueAt(after,path)}));
    const reverse=JSON.parse(JSON.stringify(after));
    for(const op of operations) {
        check(same(valueAt(reverse,op.path),op.after),"complete actual YAML after leaf");
        setAt(reverse,op.path,op.before);
    }
    check(JSON.stringify(reverse,null,2)+"\n"===oldWorkflowRaw,"whole YAML exact inverse");
    check(same(after.permissions,before.permissions) && same(after.jobs[job].steps[5],before.jobs[job].steps[5]),"original permissions and always artifact upload whole preserved");
    check(same(after.jobs[job].steps.map(x=>x["timeout-minutes"]),[7,24,6,316,1,5]),"all359 explicit step minutes");
    check(same(after.jobs[job].steps.map(x=>x.env||null),before.jobs[job].steps.map(x=>x.env||null)),"original token exposure boundaries");
    const raw=JSON.stringify(after,null,2)+"\n";
    return {raw,value:after,operations,literal_routes:literalRoutes,checks:checkLog,
        checkout:{before_count:oldCheckout.length,after_count:newCheckout.length,paths:newCheckout},
        census:{files:W.file_count,python:W.python_count,bytes:W.file_bytes},
        limits:{job_minutes:360,total_step_minutes:359,acquisition_envelope_seconds:1435,
                acquisition_step_seconds:1440,controller_seconds:18900,controller_grace_seconds:30}};
}


async function reviewPrivateImportYaml(IO,H,R) {
    const checks=[],reads=[];
    const order=x=>Array.isArray(x)?x.map(order):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,order(x[k])])):x;
    const same=(a,b)=>JSON.stringify(order(a))===JSON.stringify(order(b));
    function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
    function pin3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
    async function many(pins) {
        const rs=await Promise.allSettled(pins.map(p=>IO.read(p)));
        const raw=[];
        for(let i=0;i<pins.length;i++){
            need(rs[i].status==="fulfilled","whole read "+pins[i].path);
            need(same(H.identity(rs[i].value),pin3(pins[i])),"whole three identities "+pins[i].path);
            reads.push(pins[i]);raw.push(rs[i].value);
        }
        return raw;
    }
    const names=["workflow","input","program","READY","controller","preflight","controller_input"];
    const beforePins=names.map(k=>R.before[k]),afterKeys=names.filter(k=>k!=="READY"),afterPins=afterKeys.map(k=>R.after[k]);
    const rr=await many([R.derivation,...beforePins,...afterPins,R.authority.READY,
       R.authority.consumer,R.authority.input,R.authority.acquisition_input,R.authority.request_schema,
       R.actual_selection_prepared_by_root_not_in_payload,R.original_cases,R.foundation]);
    let at=0;
    const D=JSON.parse(rr[at++]),before={},after={};
    names.forEach(k=>before[k]=rr[at++]);afterKeys.forEach(k=>after[k]=rr[at++]);
    const authorityReady=JSON.parse(rr[at++]),consumerRaw=rr[at++],PI=JSON.parse(rr[at++]),
          AI=JSON.parse(rr[at++]),requestSchema=JSON.parse(rr[at++]),selection=JSON.parse(rr[at++]),
          cases=JSON.parse(rr[at++]),foundationRaw=rr[at++];
    need(at===rr.length,"all fixed small inputs consumed in exact order");
    const F=Function(foundationRaw+";return completePythonDefinitions;")();
    const ow=JSON.parse(before.workflow),w=JSON.parse(after.workflow),OW=JSON.parse(before.input),W=JSON.parse(after.input);
    const OC=JSON.parse(before.controller_input),C=JSON.parse(after.controller_input);
    const pins={before_workflow:R.before.workflow,before_input:R.before.input,before_program:R.before.program,
       after_input:R.after.input,after_program:R.after.program,after_workflow_path:R.after.workflow.path};
    const derived=derivePrivateImportWorkflow(H,before.workflow,before.input,after.input,before.program,after.program,pins);
    checks.push(...derived.checks);
    need(derived.raw===after.workflow,"entire new YAML byte identity from original fixed workflow");
    need(same(derived.operations,D.workflow) && same(derived.literal_routes,D.literals),
       "all six YAML leaves and13 literal groups independently regenerated");
    need(derived.operations.length===6 && derived.literal_routes.reduce((n,x)=>n+x.edits.length,0)===13,
       "bounded exact YAML delta");
    need(same(derived.checkout,D.checkout) && same(derived.census,D.census),"complete descriptor-derived checkout and census");
    need(derived.checkout.before_count===211 && derived.checkout.after_count===W.file_count+3 &&
       W.file_count===D.census.files && W.python_count===D.census.python && W.file_bytes===D.census.bytes,
       "original211 and final exact rooted checkout and runtime descriptor census");

    const route=D.launcher_whole_three_literal_inverse;
    let forward=before.program;
    for(const e of route.edits){
        need(forward.split(e.before).length-1===e.count,"complete launcher forward literal");
        forward=forward.split(e.before).join(e.after);
    }
    need(forward===after.program,"entire launcher three-literal forward");
    for(const e of [...route.edits].reverse()){
        need(forward.split(e.after).length-1===e.count,"complete launcher inverse literal");
        forward=forward.split(e.after).join(e.before);
    }
    need(forward===before.program && route.edits.length===3,"entire launcher exact inverse to c758");
    const defFacts={};
    for(const role of ["program","controller","preflight"]){
        const b=F(before[role]),a=F(after[role]),bm=new Map(b.map(x=>[x.name,x.body])),am=new Map(a.map(x=>[x.name,x.body]));
        need(same(b.map(x=>x.name),a.map(x=>x.name)),"complete "+role+" definition roster unchanged");
        const changed=b.filter(x=>am.get(x.name)!==x.body).map(x=>x.name);
        need(same(changed,role==="program"?["acquire"]:[]),"only declared actual "+role+" callable changes");
        for(const d of b) if(!changed.includes(d.name)) need(am.get(d.name)===d.body,"entire protected "+role+"."+d.name);
        if(role==="program"){
            need(bm.get("acquire").replace('producer="PASS_COMPLETE_STOPPED_REAL_PRODUCER24_CHECKOUT"',
               'producer="PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"')===am.get("acquire"),
               "actual acquisition changes only original producer success state27");
            need(same(route.definitions_before,b.map(x=>x.name))&&same(route.definitions_after,a.map(x=>x.name)),
               "derivation includes the complete actual launcher definition inventory");
        }
        defFacts[role]={count:a.length,changed,unchanged:a.length-changed.length};
    }
    need(defFacts.program.count===29 && defFacts.controller.count===27 && defFacts.preflight.count===8,
       "complete launcher29/controller27/preflight8 counts");

    const all=new Map();
    function add(p) {
        need(typeof p.path==="string" && /^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)
           && Number.isSafeInteger(p.bytes)&&p.bytes>0,"complete closure descriptor "+p.path);
        if(all.has(p.path))need(same(all.get(p.path),p),"same-path complete identity "+p.path);else all.set(p.path,p);
    }
    [...OW.files,...C.files,...AI.files,...Object.values(W.fixed),R.after.program].forEach(add);
    const union=[...all.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
    need(same(union,W.files),"exact old208 plus actual controller/acquisition and fixed roles, no missing or extra runtime");
    need(OW.files.every(p=>W.files.some(q=>same(p,q))),"every old208 complete descriptor unchanged");
    need(same(W.fixed.controller,R.after.controller)&&same(W.fixed.preflight,R.after.preflight)
       && same(W.fixed.controller_input,R.after.controller_input)
       && same(C.programs.controller,R.after.controller)&&same(C.programs.preflight,R.after.preflight),
       "actual Actions to controller and preflight whole bindings");
    need(same(C.fixed.consumer,R.authority.consumer)&&same(C.fixed.consumer_input,R.authority.input)
       && same(W.fixed.acquisition_input,R.authority.acquisition_input)
       && same(AI.portable_input,R.authority.input)&&same(W.fixed.common,PI.programs.common)
       && same(C.fixed.common,PI.programs.common),
       "both preparation branches bind the same actual private-import authority");
    need(same(AI.original_producer,PI.producer) && same(authorityReady.input,R.authority.input)
       && same(authorityReady.acquisition_input,R.authority.acquisition_input),
       "fixed published authority READY and both complete inputs agree");
    need(same(C.profile,OC.profile)&&same(C.fixed.profile,OC.fixed.profile)
       && same(C.fixed.profile_input,OC.fixed.profile_input)
       && C.profile==="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1",
       "original86 profile and complete14-client-producing input remain exactly fixed");
    need(same(C.original_functional_population,OC.original_functional_population)
       && same(W.fixed.cases,R.original_cases)&&same(C.original_functional_population.cases_pin,R.original_cases)
       && cases.case_count===37 && cases.primary_calls===111 && cases.expected_refusals===0
       && same(cases.forms,["method","function","operator"])
       && C.original_functional_population.calls===111,
       "original37 cases x3 forms and full case source retained");
    need(same(C.retained_files,OC.retained_files)&&same(C.retained_files,W.retained_files)
       && C.retained_file_count===68 && C.retained_commit===W.retained_commit && C.retained_tree===W.retained_tree,
       "same complete retained68 inputs and exact historical commit/tree");
    for(const field of ["budget","phase_caps","branch_caps","controller_seconds","grace_seconds"])
       need(same(C[field],OC[field]),"whole original controller limit "+field);
    need(W.emission.role_count===415 && W.emission.priority_count===239 && W.emission.console_bytes===2097152
       && same(W.emission,OW.emission),"entire original415 roles/239 priorities/one2MiB emission");

    const job=W.job,oj=ow.jobs[job],j=w.jobs[job],steps=j.steps,outer=W.outer_budget;
    need(same(Object.keys(w.jobs),[job])&&job==="portable-pytorch-source-oracle","same one actual consumer job");
    need(j["runs-on"]==="ubuntu-24.04"&&j["timeout-minutes"]===360&&steps.length===6,"same runner and360-minute job");
    need(same(steps.map(s=>s["timeout-minutes"]),[7,24,6,316,1,5])&&steps.reduce((n,s)=>n+s["timeout-minutes"],0)===359,
       "six original bounded steps total359 inside360");
    need(same(outer,OW.outer_budget)&&outer.explicit_acquisition_command_bound_seconds===1435
       &&outer.actions_acquisition_seconds===1440&&outer.initial_compile_seconds+outer.initial_report_seconds
          +outer.setup_seconds+outer.acquisition_body_seconds+outer.acquisition_final_report_seconds===1435,
       "complete acquisition initialization/body/final retention1435 inside1440");
    need(outer.setup_includes_complete_acquired_read_and_original_bootstrap===true
       &&outer.controller_wrapper_setup_seconds+outer.original_controller_seconds+outer.original_controller_grace_seconds===18950
       &&outer.actions_controller_seconds===18960,"complete controller preparation and18900+30 inside18960");
    need(same(C.phase_caps,{functional_read:4200,functional_run:7800,hia:4200,portable_read:2400,portable_run:4200})
       &&same(C.branch_caps,{hia:4320,portable:6720}),"independent preparation and full run/read caps retained");
    need(same(W.branch_caps,{artifact:1200,producer:600,retained:600})
       &&same(W.supervision_caps,{artifact:1230,producer:630,retained:630})
       &&outer.cleanup_children===3&&outer.cleanup_wait_seconds_per_child===5,
       "acquisition caps, monitor margins and three cleanup waits retained");
    need(same(W.budget,OW.budget)&&W.budget.total_step_minutes===357
       &&outer.old_controller_budget_retained_as_historical===true&&outer.total_step_minutes===359,
       "historical357 controller plan distinct from actual359 Actions allocation");
    const checkout=steps[0]["with"];
    need(checkout.path==="."&&checkout.ref===("$"+"{{ github.sha }}")&&checkout["fetch-depth"]===1
       &&checkout["persist-credentials"]===false&&checkout["sparse-checkout-cone-mode"]===false,
       "real current checkout at workspace root and exact current Git commit");
    need(same(w.permissions,{actions:"read",contents:"read"})&&same(Object.keys(w.on),["push"])
       &&same(w.on.push.branches,["hia/continuation-20261215"])&&same(w.on.push.paths,[W.selection_path]),
       "read-only permissions and sole exact future selection push trigger");
    need(!w.on.push.paths.includes(R.after.workflow.path)&&!W.files.some(p=>p.path===W.selection_path),
       "workflow does not self-trigger and manifest does not fabricate selection");
    need(same(steps[1].env,{HEPTATORCH_ACQUISITION_TOKEN:"$"+"{{ github.token }}"})
       &&steps.filter((s,i)=>i!==1).every(s=>!s.env||!("HEPTATORCH_ACQUISITION_TOKEN" in s.env)),
       "only acquisition step receives the short-lived GitHub token");
    need(steps[1].run.includes("env -u HEPTATORCH_ACQUISITION_TOKEN python3.12 -I -S -B")
       &&steps[1].run.includes('need("HEPTATORCH_ACQUISITION_TOKEN" not in os.environ')
       &&steps[1].run.includes("signal.setitimer(signal.ITIMER_REAL,20)")
       &&steps[1].run.includes("signal.setitimer(signal.ITIMER_REAL,5)"),
       "initial whole Python compilation has no acquisition token and retains20+5 caps");
    const modes=["acquire","preflight","execute","emit"];
    for(let k=0;k<modes.length;k++){
        const s=steps[k+1].run;
        need(s.includes('python3.12 -I -S -B "$GITHUB_WORKSPACE/'+R.after.program.path+'" --mode '+modes[k])
           &&s.includes('--repository "$GITHUB_WORKSPACE"')
           &&s.includes('--input "$GITHUB_WORKSPACE/'+R.after.input.path+'" --input-sha256 '+R.after.input.sha256),
           "actual no-site launcher and full final input: "+modes[k]);
    }
    const expectedLine=steps[1].run.split("\n").filter(x=>x.startsWith("expected="));
    need(expectedLine.length===1&&same(JSON.parse(expectedLine[0].slice(9)),R.after.input),
       "inline initial validator binds all three final input identities");
    need(steps[4].if===("$"+"{{ always() }}")&&same(steps[5],oj.steps[5])
       &&steps[5].with["include-hidden-files"]===true&&steps[5].with["compression-level"]===0
       &&steps[5].with.path.split("\n").length===12,"always emission and original12-root complete retention intact");
    const programDefs=new Map(F(after.program).map(x=>[x.name,x.body]));
    const deadline=programDefs.get("stage_deadline"),main=programDefs.get("main"),
       prepare=programDefs.get("prepare_execute"),selectionBody=programDefs.get("current_selection"),
       branch=programDefs.get("branch_command"),acquire=programDefs.get("acquire");
    need(deadline.startsWith("@contextlib.contextmanager\ndef stage_deadline(")&&deadline.includes("yield")
       &&deadline.includes("expired[0]")&&deadline.includes("time.monotonic()")&&deadline.includes("finally:")
       &&main.includes('with stage_deadline(SETUP_SECONDS,')&&main.includes("prepared=prepare_execute(X)")
       &&prepare.includes("value=acquired(X)")&&prepare.includes("XC=C.bootstrap("),
       "decorated setup context covers acquired read and original controller bootstrap");
    need(main.includes('need(TOKEN not in os.environ')&&prepare.includes('need(TOKEN not in os.environ'),
       "later stages and ordinary numerical parents reject leftover acquisition token");
    need(selectionBody.includes("raw = whole(path,limit=1 << 20)")
       &&selectionBody.includes("request = S.request_value(A,A.decode(raw))")
       &&selectionBody.includes('descriptors=sorted([pin,Wpin(X),X["W"]["programs"]["workflow"]]')
       &&selectionBody.includes('A.collect_checkout(git,root,X["job"]["GITHUB_SHA"],descriptors)')
       &&selectionBody.includes("A.verify_checkout(")
       &&selectionBody.includes("return request,dict(path=str(path),**identity(raw)),fact"),
       "actual current Git proof binds complete selection plus input and launcher");
    need(branch.includes('"--request",request["path"],"--request-sha256",request["sha256"]')
       &&branch.includes('if role in ("artifact","producer"):')
       &&branch.includes('"--read-output",str(P["actions"]/"readbacks"/(role+".json"))'),
       "both original acquisition branches receive same whole selection and external SHA");
    need(acquire.includes('producer="PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"')
       &&acquire.includes('value["context"]==X["job"]')&&acquire.includes('and value["request"]==request')
       &&acquire.includes('origin["producer"]["context10"]["GITHUB_SHA"]==request["producer"]["head_sha"]')
       &&acquire.includes("verify_processes(X,report)"),
       "strict actual27 checkout/readback and producer/consumer context separation retained");
    need(same(Object.keys(selection).sort(),["artifact","producer","repository","schema"])
       &&same(Object.keys(selection.producer).sort(),["head_sha","job_id","run_attempt","run_id"])
       &&same(Object.keys(selection.artifact).sort(),["id","name"]),"actual root selection exactly original4/4/2 fields");
    need(requestSchema.additionalProperties===false&&requestSchema.properties.producer.additionalProperties===false
       &&requestSchema.properties.artifact.additionalProperties===false
       &&same(requestSchema.required.slice().sort(),Object.keys(selection).sort()),
       "strict original request schema permits no unbound fields");
    need(selection.schema===requestSchema.properties.schema.const
       &&selection.repository===requestSchema.properties.repository.const&&/^[0-9a-f]{40}$/.test(selection.producer.head_sha)
       &&[selection.producer.run_id,selection.producer.run_attempt,selection.producer.job_id,selection.artifact.id]
          .every(x=>Number.isSafeInteger(x)&&x>0)
       &&selection.artifact.name==="frozen-pytorch-cpu-private-imports-"+selection.producer.run_id+"-"+selection.producer.run_attempt,
       "genuine root selection uses exact private-import run/attempt artifact naming");
    need(selection.producer.run_id===51753297089&&selection.producer.run_attempt===1
       &&selection.producer.job_id===159990972074
       &&selection.producer.head_sha==="1f0918731eb957a970efb22e9d58900ce719aad5"&&selection.artifact.id===17850008853,
       "root-prepared selection is supplied real producer/artifact, not an invented fixture");
    need(R.actual_selection_prepared_by_root_not_in_payload.path===W.selection_path,
       "external root selection path equals sole future trigger and actual launcher input");

    const extraKeys=["source_derivation","source_READY","functional_input","reference_before",
       "reference_after","probe","blocker","intermediate_workflow"];
    const extraRaw=await many(extraKeys.map(k=>R.resolved_scanner[k]));
    const E=Object.fromEntries(extraKeys.map((k,i)=>[k,extraRaw[i]])),
       SD=JSON.parse(E.source_derivation),SR=JSON.parse(E.source_READY),FI=JSON.parse(E.functional_input);
    need(same(SR.execution.programs.actions,R.after.program)&&same(SR.execution.programs.controller,R.after.controller)
       &&same(SR.execution.programs.controllerPreflight,R.after.preflight)&&same(SR.execution.inputs.actions,R.after.input)
       &&same(SR.execution.inputs.controller,R.after.controller_input)
       &&same(SR.execution.inputs.functional,R.resolved_scanner.functional_input),
       "final corrected functional/controller/Actions READY binds all executed versions");
    need(same(C.fixed.functional_input,R.resolved_scanner.functional_input)
       &&same(FI.programs.reference,R.resolved_scanner.reference_after)
       &&same(FI.programs.private_import_probe,R.resolved_scanner.probe)&&same(PI.producer.probe,R.resolved_scanner.probe)
       &&same(FI.programs.portable_oracle,R.authority.consumer)&&same(FI.inputs.portable_oracle,R.authority.input),
       "controller and reference bind exact same frozen private probe as consumer");
    need(same(FI.cases,R.original_cases)&&FI.case_count===37&&FI.primary_calls===111&&same(FI.forms,cases.forms),
       "final reference retains exact37x3 fixed case source and forms");
    const sr=SD.private_import_scan_correction.complete_middle_transitions.find(x=>x.role==="reference");
    need(sr&&sr.literals.length===1&&same(pin3(sr.before),pin3(R.resolved_scanner.reference_before))
       &&same(sr.after,R.resolved_scanner.reference_after),"before and corrected reference complete pins retained");
    let ref=E.reference_before;
    for(const edit of sr.literals){
        need(ref.split(edit.before).length-1===edit.count,"whole imported-origin scanner forward literal");
        ref=ref.split(edit.before).join(edit.after);
    }
    need(ref===E.reference_after,"entire reference changes only fixed scanner block");
    for(const edit of [...sr.literals].reverse()){
        need(ref.split(edit.after).length-1===edit.count,"whole imported-origin scanner inverse literal");
        ref=ref.split(edit.after).join(edit.before);
    }
    need(ref===E.reference_before,"all reference numerical loops and all other bytes retained");
    const referenceDefs=new Map(F(E.reference_after).map(x=>[x.name,x.body])),
       probeDefs=new Map(F(E.probe).map(x=>[x.name,x.body])),
       rm=referenceDefs.get("main"),pm=probeDefs.get("imported_origins");
    need(rm.includes("imported, synthetic = private_probe.imported_origins(torch, installed, report)")
       &&rm.includes('A.same(probe_pin, portable_input["producer"]["probe"])')
       &&rm.includes('report["import_origin_scan_complete"] is True')
       &&rm.includes('A.same(report["synthetic_torch_modules"], synthetic)'),
       "reference uses original three-argument probe and retains complete ordinary/synthetic maps");
    need(pm.includes('ORIGIN_CONTRACT["source_commit"] == torch.version.git_version')
       &&pm.includes('for name, descriptor in ORIGIN_CONTRACT["source_files"].items():')
       &&pm.includes('module is vars(torch)[spec["torch_attribute"]]')
       &&pm.includes('type(module) is cls and cls.__module__ == spec["owner"]')
       &&pm.includes('vars(cls)["__file__"] == spec["sentinel"]')
       &&pm.includes('need(resolved.is_relative_to(environment)')
       &&pm.includes('set(synthetic) == set(ORIGIN_CONTRACT["synthetic_namespaces"])'),
       "original probe keeps full owner identities, exact objects/types/sentinels and private physical paths");
    need(D.resolved_intermediate_blocker.runtime_executed===false
       &&same(D.resolved_intermediate_blocker.reference_after,R.resolved_scanner.reference_after)
       &&same(D.resolved_intermediate_blocker.downstream_complete_derivation,R.resolved_scanner.source_derivation),
       "discovered intermediate blocker documented and corrected without execution claims");
    let mid=E.intermediate_workflow;
    for(const edit of D.resolved_intermediate_blocker.intermediate_to_final_yaml){
        need(mid.split(edit.before).length-1===edit.count,"intermediate YAML complete identity forward");
        mid=mid.split(edit.before).join(edit.after);
    }
    need(mid===after.workflow,"final YAML follows corrected scanner identity cascade exactly");
    for(const edit of [...D.resolved_intermediate_blocker.intermediate_to_final_yaml].reverse())
        mid=mid.split(edit.after).join(edit.before);
    need(mid===E.intermediate_workflow,"intermediate YAML preserved with entire inverse");

    return {
      schema:"heptatorch.portable-private-import-yaml.author-review.v1",
      status:"PASS_COMPLETE_LIMITED_YAML_SOURCE_BINDING_REVIEW",
      scope:"Whole fixed YAML and small Python/interface inputs, full descriptor set and inverse; no CPython, source aggregate, artifact, native or Actions execution.",
      author_relationship:"Author of this YAML binding and published portable private-import authority; root and held perform independent reviews.",
      checked_inputs:R,checks:{count:checks.length,items:checks},
      whole_reads:{count:reads.length,bytes:reads.reduce((n,p)=>n+p.bytes,0),files:reads},
      whole_program_definitions:defFacts,runtime_descriptors:derived.census,
      checkout:{current:derived.checkout.after_count,retained:C.retained_file_count,selection_future_root_publication:true},
      YAML_delta:{complete_json_leaves:D.workflow.length,literal_groups:D.literals.reduce((n,x)=>n+x.edits.length,0),
        whole_forward_and_inverse:true,intermediate_identity_only_cascade:true},
      actual_limits:{step_minutes:steps.map(s=>s["timeout-minutes"]),total_minutes:359,job_minutes:360,
        acquisition_seconds:1435,acquisition_step_seconds:1440,controller_seconds:18950,controller_step_seconds:18960},
      preserved:{profile:C.profile,cases:37,forms:3,primary_calls:111,retained:68,emission_roles:415,priority_roles:239,console_bytes:2097152},
      blocker:{record:R.resolved_scanner.blocker,old_reference:R.resolved_scanner.reference_before,
        corrected_reference:R.resolved_scanner.reference_after,exact_probe:R.resolved_scanner.probe,whole_single_block_inverse:true},
      qualification:{CPython_executed:false,artifact_downloaded:false,Actions_executed:false,native_numeric_qualification:false,
        full_PyTorch_qualification:false,full_runtime_bodies_reloaded:false,all_runtime_descriptors_verified:true,
        selection_created_by_this_component:false,refs_written:false}
    };
}

return reviewPrivateImportYaml;
