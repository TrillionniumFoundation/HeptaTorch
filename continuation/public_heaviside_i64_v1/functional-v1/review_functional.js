async function reviewPublicHeavisideFunctional(reader, identity) {
    const D_PIN = {"path":"continuation/public_heaviside_i64_v1/functional-v1/complete-derivation.json","blob_sha":"cdb55778feb47a22283e188ce69aec020cbf7990","bytes":171082,"sha256":"0394b4fad1a82c286bb2af0bd6c3c2a839d2cb3564a530176ae504a0589a21b4"};
    const findings = [], observed = new Map(), cache = new Map();
    function need(value, label) { if (!value) throw new Error(label); findings.push(label); }
    function same(a, b) {
        if (a === b) return true;
        if (a === null || b === null || typeof a !== typeof b) return false;
        if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b) &&
            a.length === b.length && a.every((v, i) => same(v, b[i]));
        if (typeof a !== "object") return false;
        const ka=Object.keys(a).sort(), kb=Object.keys(b).sort();
        return same(ka,kb) && ka.every(k=>same(a[k],b[k]));
    }
    function core(pin) { return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}; }
    async function whole(pin) {
        need(pin && typeof pin.path==="string" && Number.isInteger(pin.bytes) && pin.bytes>0,
             "complete ordinary pin "+(pin?.path||"missing"));
        const key=pin.path+"@"+pin.blob_sha;
        if(cache.has(key))return cache.get(key);
        const raw=await reader(pin);
        need(typeof raw==="string" && same(identity(raw),core(pin)), "whole three-identity read "+pin.path);
        cache.set(key,raw);observed.set(key,pin);return raw;
    }
    function once(raw,before,after,count,label) {
        need(typeof before==="string" && before.length>0 && before!==after &&
             Number.isInteger(count) && count>0 && raw.split(before).length-1===count,
             "declared complete literal count "+label);
        return raw.split(before).join(after);
    }
    function functionBody(raw,name,indent="") {
        const head=indent+"def "+name+"(";
        const at=raw.indexOf(head);
        need(at>=0 && (at===0||raw[at-1]==="\n") && raw.indexOf(head,at+head.length)===-1,
             "unique complete function "+name);
        const end=raw.indexOf("\n"+indent+"def ",at+head.length);
        return raw.slice(at,end<0?raw.length:end+1);
    }
    const D=JSON.parse(await whole(D_PIN));
    need(D.schema==="heptatorch.public-heaviside-i64.complete-functional-derivation.v1",
         "fixed functional derivation schema");
    const I=JSON.parse(await whole(D.programs.input));
    const N=await whole(D.programs.native), R=await whole(D.programs.runner);
    need(same(D.programs.native,I.programs.native) && same(D.programs.runner,I.programs.runner),
         "exact native and parent roles");
    need(I.schema==="heptatorch.public-heaviside-i64.functional-input.v1" &&
         I.profile==="operator-inputs-gc-775ed" && I.client_variant==="i64-heaviside-v1",
         "explicit source profile and public client variant");
    need(I.file_count===122 && I.python_count===66 && I.full_file_bytes===23049033 &&
         I.files.length===122 && I.files.filter(p=>p.path.endsWith(".py")).length===66 &&
         I.files.reduce((n,p)=>n+p.bytes,0)===23049033 &&
         same(I.files.map(p=>p.path), [...new Set(I.files.map(p=>p.path))].sort()),
         "complete sorted 122 files 66 Python 23049033 bytes");
    const M=JSON.parse(await whole(D.whole_runtime.original_wheel_transport));
    need(M.parts.length===4 && M.logical_original.bytes===2227036,
         "original complete wheel manifest transport only");
    const parts=await Promise.allSettled(M.parts.map(whole));
    let wheel="";
    for(let n=0;n<parts.length;n++){need(parts[n].status==="fulfilled","whole wheel part "+n);wheel+=parts[n].value;}
    need(same(identity(wheel),core(M.logical_original)),"complete original wheel reassembled with no separator");
    const bodies={};
    const readResults=await Promise.allSettled(I.files.map(async pin=>{
        if(pin.path===M.logical_original.path){
            need(same(pin,M.logical_original),"unchanged logical wheel runtime identity");
            observed.set(pin.path+"@"+pin.blob_sha,pin);cache.set(pin.path+"@"+pin.blob_sha,wheel);
            return [pin.path,wheel];
        }
        return [pin.path,await whole(pin)];
    }));
    for(let n=0;n<readResults.length;n++){
        need(readResults[n].status==="fulfilled","whole runtime dependency "+I.files[n].path);
        const [path,raw]=readResults[n].value;bodies[path]=raw;
    }
    need(same(D.whole_runtime.files,I.files) && D.whole_runtime.file_count===122 &&
         D.whole_runtime.python_count===66 && D.whole_runtime.bytes===23049033,
         "derivation and runtime closure exactly agree");
    for(const pin of [...Object.values(I.programs),...Object.values(I.inputs),...Object.values(I.variant_programs)]){
        need(bodies[pin.path]!==undefined && same(identity(bodies[pin.path]),core(pin)),
             "every role is a whole runtime file "+pin.path);
    }
    const P=await whole(D.fixed_original_public_support);
    for(const row of D.complete_original_inherited_methods){
        need(P.includes(row.complete_body) && same(identity(row.complete_body),row.identity),
             "complete unchanged original public method "+row.name);
        if(["snapshot","success"].includes(row.name))
            need(row.dispatch==="exact original body invoked through super by failure-evidence wrapper",
                 "explicit delegated original method "+row.name);
        else need(row.dispatch==="inherited original method","explicit inherited original method "+row.name);
    }
    const sub=N.slice(N.indexOf("def make_public_run"),N.indexOf("def verify_transport"));
    need(same([...sub.matchAll(/^        def (\w+)\(/gm)].map(m=>m[1]),
              ["__init__","snapshot","success","case"]),
         "only factory case and two failure-evidence overrides");
    need(sub.includes("super().snapshot(tensor, label, output=output)") &&
         sub.includes("super().success(route, expected, left, right, before, recovery=recovery)") &&
         sub.includes('self.A.json_report(self.output / "current-operation-failure.json", failure)') &&
         sub.includes('self.current_operation["actual_observed"] = self.A.decode(self.A.encode(observed))'),
         "original comparison predicates retained and current observation saved on failure");
    const failure=D.failure_retention_derivation;
    const oldN=await whole(failure.before);
    let forward=oldN;
    for(let n=0;n<failure.edits.length;n++){
        const e=failure.edits[n];forward=once(forward,e.old,e.new,e.count,"failure retention "+n);
    }
    need(forward===N && N===failure.raw && same(failure.after,D.programs.native),
         "whole failure retention successor forward equality");
    for(let n=failure.edits.length-1;n>=0;n--){
        const e=failure.edits[n];forward=once(forward,e.new,e.old,e.count,"failure retention inverse "+n);
    }
    need(forward===oldN,"whole failure retention inverse equality");
    for(const [key,fn] of [["complete_transport_derivation","verify_transport"],["complete_stopped_reader_derivation","read_native"]]){
        const route=D[key];
        need(P.includes(route.before),"whole original derivation function "+key);
        let changed=route.before;
        for(let n=0;n<route.edits.length;n++){
            const e=route.edits[n];changed=once(changed,e.before,e.after,e.count,key+" "+n);
        }
        need(changed===route.raw && N.includes(route.raw),"whole new function derived "+fn);
        for(let n=route.edits.length-1;n>=0;n--){
            const e=route.edits[n];changed=once(changed,e.after,e.before,e.count,key+" inverse "+n);
        }
        need(changed===route.before,"whole exact inverse "+fn);
    }
    need(D.complete_transport_derivation.edits.length===8 &&
         D.complete_stopped_reader_derivation.edits.length===11,
         "eight complete transport and eleven stopped reader literals");
    const released=await whole(D.original_release.program);
    need(released.includes(D.original_release.body) &&
         same(identity(D.original_release.body),D.original_release.identity) &&
         N.includes('self.modules["release"].released(self.A, memory)') &&
         N.includes('modules["release"].released(A, final_owner)') &&
         !N.includes("owner_cleanup_source_controls("),
         "complete original eight-table release helper called without new test population");
    const beforeCase=P.slice(P.indexOf("    def success("),P.indexOf("    def case("));
    need(beforeCase.includes('"all nine actual public output fields equal fixed Torch reference"') &&
         beforeCase.includes('"whole public native failed frame Owner pointer/length/live/bytes rollback"') &&
         beforeCase.includes('"actual post-error bitwise-and identity continuation"'),
         "unchanged nine-field equality refusal rollback and continuation predicates");
    need(I.cases===52 && I.primary_calls===104 && I.reference_successes===100 &&
         I.shape_refusals===4 && I.continuations===4 && I.native_operations===108 &&
         I.source_controls===19 &&
         same(D.population,{source19:19,original_Torch_cases:52,public_forms:["method","function"],
             primary_calls:104,reference_successes:100,shape_refusals:4,
             original_bitwise_and_continuations:4,native_operations:108,new_protocol_or_memory_trials:0}),
         "finite original52 and exact104 plus4 public population");
    need(N.includes('with V.open_variant(installation, source_profile=PROFILE, client_variant=VARIANT) as bound:') &&
         N.split("active = make_public_run(P)(A, custody, modules, bound, output)").length-1===1 &&
         sub.includes('bound.session(timeout=120, trace_directory=output / "transport")') &&
         N.includes('for row in admitted["references"]["heaviside"].values():') &&
         N.includes('active.session.close()'),
         "one complete admitted variant context and one original session across the original52");
    need(I.source_runtime.blob_sha==="775ed658a4e089c07c87319302018fee264f2f42" &&
         I.source_runtime.bytes===14696970 &&
         I.source_runtime.sha256==="7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c" &&
         same(I.runtime_counts,{functions:4230,blocks:43453,instructions:199759}),
         "whole fixed775 source identity and exact counts");
    const BI=JSON.parse(bodies[I.inputs.profile.path]);
    need(same(BI.after_runtime,I.source_runtime) && same(BI.after_counts,I.runtime_counts) &&
         Object.keys(BI.unchanged_objects).length===45 && BI.external_calls===22463 &&
         same(I.retained_files,BI.retained_files) && I.retained_files.length===68 &&
         I.retained_commit===BI.retained_commit && I.retained_tree===BI.retained_tree,
         "profile45 original objects22463 calls and original68 retained inputs");
    const CI=JSON.parse(bodies[I.inputs.source.path]);
    need(same(I.client14,CI.after_client14),"all fourteen public Heaviside client identities");
    const RI=JSON.parse(bodies[I.inputs.reference.path]);
    for(const pin of Object.values(RI.dependencies)) need(bodies[pin.path]!==undefined &&
        same(identity(bodies[pin.path]),core(pin)),"original full reference dependency "+pin.path);
    need(I.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457" &&
         I.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" &&
         I.qualification.target_source_version_equivalence_qualified===false &&
         I.qualification.full_PyTorch_qualification===false,
         "source31a and actual fixed wheel identity remain distinct");
    need(same(I.phase_seconds,{source:600,"source-read":600,reference:2040,native:600}) &&
         I.serial_phase_seconds===3840 && I.native_seconds===600 &&
         I.reference_parent_seconds===2040 && I.private_Torch_child_seconds===600 &&
         D.process_contract.serial_phase_seconds===3840 &&
         D.process_contract.reference_private_child_is_nested===true,
         "original four serial phase caps and nested private600");
    need(R.includes('("source", 600), ("source-read", 600), ("reference", 2040), ("native", 600)') &&
         R.includes('B.stopped(B.api(), custody, S, directory, argv, seconds, saved, {0}, False)') &&
         R.includes('"timed_out" not in saved and "execution_error" not in saved') &&
         R.includes('argv, directory, seconds, cwd=root, mirror_stderr=False') &&
         R.includes('if primary is not None:\n        raise primary'),
         "original supervisor return shape clean stop gate and primary rethrow");
    need(N.includes('for role in ("source", "reference", "variant"):') &&
         N.includes('"entire post-stop admission unchanged: " + role') &&
         R.includes('"entire installed source, two-cold binary and fourteen clients unchanged"'),
         "complete SOURCE reference and variant admissions reread after stop");
    const prep=await whole(D.complete_original_preparation.program);
    need(prep.includes('test ! -e build') && prep.includes('tools/strict_private_reference_v1/prepare.py') &&
         prep.includes('tools/private_reference_single_link_v1/prepare.py') &&
         D.complete_original_preparation.outer_seconds===2040 &&
         D.complete_original_preparation.internal_private_verification_seconds===900 &&
         D.complete_original_preparation.inside_runtime_files===false &&
         D.complete_original_preparation.outer_workflow_must_add_exact_shell===true,
         "unchanged original external preparation shell explicit outer integration obligation");
    need(I.failure_observation.path==="native/current-operation-failure.json" &&
         I.failure_observation.complete_expected_reference===true &&
         I.failure_observation.complete_current_observed_snapshot===true &&
         I.failure_observation.original_success_and_snapshot_predicates_unchanged===true,
         "first priority complete failed operation observation");
    need(D.actual_CPython_executed===false && D.actual_Torch_executed===false &&
         D.actual_HIA_executed===false && D.numeric_qualification===false,
         "hosted source review is not CPython Torch HIA or numeric qualification");
    return {schema:"heptatorch.public-heaviside-i64.functional-hosted-review.v1",
        status:"PASS_COMPLETE_FIXED_SOURCE_DERIVATION_AND_INTERFACE_BINDINGS",
        derivation:D_PIN,programs:D.programs,checks:findings.length,findings:findings.slice().sort(),
        whole_files:[...observed.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0),whole_file_count:observed.size,
        whole_bytes:[...observed.values()].reduce((n,p)=>n+p.bytes,0),
        runtime_files:122,runtime_python_files:66,runtime_bytes:23049033,
        original_methods:7,transport_literals:8,reader_literals:11,failure_retention_literals:3,
        source19:19,Torch_cases:52,primary_calls:104,continuations:4,native_operations:108,
        serial_phase_seconds:3840,actual_CPython_executed:false,actual_Torch_executed:false,
        actual_HIA_executed:false,numeric_qualification:false,
        source_or_default_profile_modified:false,refs_or_Actions_written:false};
}
