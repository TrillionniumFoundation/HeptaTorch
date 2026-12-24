function reviewUnaryNative(H, F, I) {
    const checks = [], whole = [], routeResults = [];
    function check(ok, label) {
        if (!ok) throw Error(label);
        checks.push(label);
    }
    function same(a,b) {
        if (typeof a !== typeof b || a === null || b === null) return a === b;
        if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b)
            && a.length === b.length && a.every((v,i)=>same(v,b[i]));
        if (typeof a !== "object") return a === b;
        const x=Object.keys(a).sort(), y=Object.keys(b).sort();
        return same(x,y) && x.every(k=>same(a[k],b[k]));
    }
    function identity(pin) { return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}; }
    const pins = new Map();
    for (const p of I.files) {
        check(typeof p.path === "string" && !pins.has(p.path), "unique complete review input: "+p.path);
        check(typeof F[p.path] === "string" && same(H.identity(F[p.path]),identity(p)),
              "whole three-identity read: "+p.path);
        pins.set(p.path,p); whole.push({path:p.path,...identity(p)});
    }
    function read(p) {
        check(pins.has(p.path) && same(pins.get(p.path),p), "exact whole role: "+p.path);
        return F[p.path];
    }
    function json(p) { return JSON.parse(read(p)); }
    const N=json(I.native_input), D=json(I.derivations);
    check(N.schema==="heptatorch.i64-unary-public.native-gate-input.v1","fixed native input schema");
    check(D.routes.length===2,"two complete original-reference/native code routes");
    let groups=0, occurrences=0;
    for (const route of D.routes) {
        const before=read(route.before), after=read(route.after);
        let text=before;
        for (let index=0;index<route.edits.length;index++) {
            const edit=route.edits[index], label=route.after.path+" edit "+index;
            check(same(H.identity(text),edit.complete_before),label+" complete before");
            const offsets=[];let at=text.indexOf(edit.before_literal);
            while(at>=0){offsets.push(at);at=text.indexOf(edit.before_literal,at+edit.before_literal.length);}
            check(edit.before_literal.length>0 && same(offsets,edit.before_offsets)
                  && offsets.length===edit.occurrences,label+" every original occurrence");
            let next=text;
            for(const position of [...offsets].reverse())
                next=next.slice(0,position)+edit.after_literal+next.slice(position+edit.before_literal.length);
            check(same(H.identity(next),edit.complete_after),label+" complete after");
            check(edit.after_offsets.length===edit.occurrences
                  && edit.after_offsets.every(p=>next.slice(p,p+edit.after_literal.length)===edit.after_literal),
                  label+" exact inverse intervals");
            text=next;groups++;occurrences+=edit.occurrences;
        }
        check(text===after,"complete forward original to candidate: "+route.after.path);
        for (const edit of [...route.edits].reverse()) {
            check(same(H.identity(text),edit.complete_after),"inverse complete candidate "+route.after.path);
            for (const at of [...edit.after_offsets].reverse()) {
                check(text.slice(at,at+edit.after_literal.length)===edit.after_literal,"inverse whole recorded interval");
                text=text.slice(0,at)+edit.before_literal+text.slice(at+edit.after_literal.length);
            }
            check(same(H.identity(text),edit.complete_before),"inverse complete parent "+route.before.path);
        }
        check(text===before,"entire original parent restored: "+route.before.path);
        routeResults.push({before:route.before,after:route.after,groups:route.edits.length,
                           occurrences:route.edits.reduce((n,e)=>n+e.occurrences,0),
                           full_forward_equal:true,full_inverse_equal:true});
    }
    check(groups===97 && occurrences===143,"exact97 complete literal groups and143 occurrences");
    const native=read(N.programs.native_worker), reference=read(N.programs.reference);
    const cases=read(N.programs.cases), selection=json(N.selection), RI=json(N.reference_input);
    const U=json(N.standalone_client_source), M=json(N.metadata_client_source);
    const mp=read(M.program), mc=read(M.controls), md=json(M.delta), mh=json(M.original_HIA_contract);
    const runtime=N.fixed_checkout_files;
    check(runtime.length===N.fixed_checkout_file_count && runtime.length===67,
          "complete67 runtime paths separate from the input itself");
    check(runtime.every((p,i)=>i===0 || runtime[i-1].path<p.path),"runtime exact ordered unique paths");
    check(runtime.reduce((n,p)=>n+p.bytes,0)===N.fixed_checkout_bytes
          && N.fixed_checkout_bytes===4961929,"all runtime declared bytes including original wheel anchor");
    check(runtime.filter(p=>p.path.endsWith(".py")).length===48
          && N.fixed_checkout_Python_count===48,"all48 actual runtime Python sources");
    for(const p of [N.programs.native_worker,N.programs.reference,N.programs.cases,N.reference_input,N.selection,
                    N.standalone_client_source,N.metadata_client_source,...Object.values(M).filter(v=>v&&v.path&&v.blob_sha)])
        check(runtime.some(q=>same(q,p)),"exact runtime role "+p.path);
    check(RI.parent_reference.blob_sha==="f38788e16069e69142d6086589b51e72f4d55ae2"
          && same(RI.programs.reference,N.programs.reference)
          && same(RI.cases_source,N.programs.cases) && same(RI.selection,N.selection),
          "whole reference self/input/cases/selection roles");
    check(RI.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
          && RI.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
          && RI.source_semantics_commit!==RI.actual_oracle_build_commit,
          "source semantics and actual wheel commit are distinct");
    const expectedIds=["rank-00-dense","rank-01-dense","rank-02-dense","rank-04-dense",
       "rank-05-dense","rank-16-dense","rank-32-dense","rank-64-dense","rank-02-permuted",
       "rank-05-permuted","rank-02-gapped","rank-05-zero","rank-05-overlap",
       "rank-01-max-stride","rank-05-max-stride","rank-64-max-stride",
       "rank-01-empty-at-extent","rank-05-empty-at-extent","rank-64-empty-at-extent"];
    check(same(selection.selections.map(r=>r.case_id),expectedIds)
          && selection.selections.every(r=>same(r.actions,[1,2,3,4])),
          "all19 complete ordered selections and all76 actions");
    check(selection.selected_case_count===19 && selection.actual_reference_attempts===76
          && selection.reference_children===1,"one private actual reference child population");
    for(const literal of ["CASE_COUNT = 19","ACTION_COUNT = 76","LEGACY_COUNT = 16",
        "RANKN_COUNT = 60","OWNER_COUNT = 172",'struct.pack("<q", values[index % len(values)])',
        'MIN = -(1 << 63)','MAX = (1 << 63) - 1','(1 << 53) + 1',
        'need(sum(2 for name, mode, rankn in result if not rankn) == LEGACY_COUNT'])
        check(cases.includes(literal),"complete exact case-source boundary "+literal);
    const ranks=expectedIds.map(id=>Number(id.slice(5,7)));
    check(ranks.filter(r=>r<=4).length*2===16 && 76-16===60
          && 19*(3+4+2)+1===172,"independent finite route and Owner population arithmetic");
    check(N.population.native_parser_SOURCE_controls===98
          && N.population.native_parser_positive_controls===77
          && N.population.native_parser_negative_controls===21,
          "explicit98 parser SOURCE controls pending CPython");
    check(native.includes('len(controls) == 98') && native.includes('== 77')
          && native.includes('== 21') && native.includes('synthetic_SOURCE_only=True')
          && native.includes('actual_native_executed=False'),
          "parser report cannot grant actual native authority");
    for(const literal of ["def run_unary_native(A, custody, repository, binary, expected_binary_pin,",
        "def read_unary_report(A, custody, repository, binary, expected_binary_pin,",
        "client14, client_admission, reference_path, reference_pin, output)",
        "def source_controls(A, reader):", "reader.parse_application_request is parse_application_request",
        'return read_unary_report(A, custody, repository, binary, expected_binary_pin,',
        'sys.platform == "linux" and os.uname().machine == "x86_64"',
        'sys.version_info[:2] == (3, 12)'])
        check(native.includes(literal),"actual entry/caller boundary "+literal);
    check(N.native_contract.arguments.length===10
          && N.native_contract.original_child_timeout_seconds===600
          && N.reference_contract.original_child_timeout_seconds===600,
          "ten-argument native API and original600-second child limits");
    for(const literal of ["def read_complete_reference(","def bind_family(",
          'choices=("source", "run", "child", "read")',
          'case_plan(A, R, modules, selection)','return 0','unary-reference.json'])
        check(reference.includes(literal),"whole actual reference interface "+literal);
    for(const literal of ['private.begin(','private.finish(','private.read('])
        check(reference.includes(literal),"original complete private custody call "+literal);
    check(!cases.includes("import torch") && !native.includes("import torch"),
          "only independent actual reference imports Torch");
    check(!native.includes('"neg": "negative"')
          && native.includes('{"abs": "absolute"}.get(name, name)'),
          "actual existing neg/abs aliases without invented negative method");
    check(native.includes('and set(controls["standalone_families"])')
          && !native.includes('set(report["standalone_families"])'),
          "exact producer nested standalone family location");
    check(native.includes('"unconditional-empty-offset", "offset-signed-bound-removed", "storage-signed-bound-removed"')
          && native.includes('"prefix-overflow-bound-removed", "nonempty-address-bound-removed"'),
          "all5 ordered metadata mutation identities");
    check(native.includes('controls["final_source_observation_total"] == 1837')
          && native.includes('controls["metadata_source_controls"] == 214')
          && native.includes('metadata["exact_changed_observations"] == 52')
          && native.includes('len(changed) == 52 and A.same(changed, metadata["changed_observations"])'),
          "complete1837/214/52 metadata admission contract");
    check(mp.includes('final_source_observation_total=1837')
          && mp.includes('metadata_source_controls=214')
          && mp.includes('all1623_interface_observations_reexecuted_after_metadata_repair=True'),
          "actual final producer exposes those precise fields");
    check(mp.includes('source_producer=I["program"]')
          && mp.includes('source_input=dict(path=PREFIX + "input.json"')
          && native.includes('A.same(report["source_producer"], I["program"])')
          && native.includes('A.same(report["source_input"], METADATA_INPUT)'),
          "whole final producer and source input exact identities");
    check(native.includes('module.exercise(parent_controls, actual, "unary_current_metadata214", repaired=True)')
          && native.includes('A.same(current, metadata["candidate"])')
          && mc.includes('def exercise(parent, raw14, tag, *, repaired):')
          && mc.includes('controls=len(records), cases=records'),
          "actual214 complete metadata records are reexecuted and compared");
    check(native.includes('U.exercise(parent_controls, actual, "hia_unary_merged_actual_SOURCE", candidate=True)')
          && native.includes('A.same(current, controls["merged_controls"]["unary"])')
          && native.includes('current["controls"] == 361'),
          "actual361 unary SOURCE records on the same final14 are reexecuted");
    check(Object.keys(md.after).length===14
          && same(M.candidate,md.candidate)
          && same(H.identity(read(M.candidate)),md.after["heptatorch/_rankn.py"]),
          "entire exact root metadata candidate in final fourteen-file identity map");
    for(const row of mh.functions) {
        const unit=read(row.source), at=row.source_offset_bytes, body=row.body;
        check(unit.slice(at,at+body.length)===body && same(H.identity(body),row.identity),
              "complete unchanged original geometry source: "+row.name);
    }
    check(mh.functions.length===2 && mh.HIA_changed===false,
          "metadata requires original geometry source but changes no HIA");
    for(const literal of ['raw14, source, source_paths = bind_client(',
       'result.release()','for tensor in reversed(held):','active.session.audit() is True',
       'active.session.close()','len(active.owner_records) == 172',
       'observed["storage"] != before["left"]["storage"]',
       'observed["version_handle"] != before["left"]["version_handle"]',
       'self.unchanged(memory, before)','used_evidence == evidence_set',
       'final_owner.live_tensor_count() == 0 and final_owner.geometry_holds() == {}',
       'stopped_process_only=True, new_native_execution=False'])
        check(native.includes(literal),"complete actual Owner/lifecycle/readback boundary "+literal);
    for(const literal of ['summary["process_stopped"] is True','summary["clean_eof"] is True',
       'summary["exit_code"] == 0','summary["cleanup_errors"] == []',
       'summary["automatic_request_retry"] is False','complete_transport_replayed=True',
       'A.same(observed["metadata"], expected["default"])','all172_original_Owner_bytes_read=True'])
        check(native.includes(literal),"complete unchanged actual byte and terminal comparison "+literal);
    check(N.scope.HIA_functions_changed===0 && N.scope.actual_CPython===false
          && N.scope.actual_Torch===false && N.scope.actual_HIA===false
          && N.scope.native_numeric_qualification===false && N.scope.full_PyTorch_qualification===false,
          "candidate construction cannot claim execution");
    return {schema:"heptatorch.i64-unary-public.native-construction-review.v1",
      status:"PASS_COMPLETE_HOSTED_CONSTRUCTION_ONLY",checks:checks.length,labels:checks,
      whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),
      whole_inputs:whole,complete_routes:routeResults,literal_groups:groups,literal_occurrences:occurrences,
      finite_population:N.population,reference_program:N.programs.reference,native_worker:N.programs.native_worker,
      fixed_runtime_file_count:67,fixed_runtime_bytes:4961929,
      private_wheel_anchor_whole_read_in_this_review:false,
      actual_CPython_SOURCE_executed:false,actual_Torch_executed:false,actual_HIA_executed:false,
      qualification:false,full_PyTorch_qualification:false,
      pending:["actual original98 parser SOURCE","actual private Torch76",
        "actual same-job two-cold native76 and172 Owner snapshots","complete stopped-process independent replay"]};
}
