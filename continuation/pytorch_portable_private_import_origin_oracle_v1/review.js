async function reviewPrivateImportAuthority(IO, H, R) {
    "use strict";
    const checks = [], reads = [], bodies = new Map();
    function canonical(x) {
        if (Array.isArray(x)) return x.map(canonical);
        if (x !== null && typeof x === "object") {
            const out = {};
            for (const key of Object.keys(x).sort()) out[key] = canonical(x[key]);
            return out;
        }
        return x;
    }
    const same = (a, b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
    const encode = x => JSON.stringify(canonical(x), null, 2) + "\n";
    const clone = x => JSON.parse(JSON.stringify(x));
    function need(value, message) {
        if (!value) throw new Error(message);
        checks.push(message);
    }
    function id3(pin) {
        return {blob_sha: pin.blob_sha, bytes: pin.bytes, sha256: pin.sha256};
    }
    function pinCheck(pin) {
        need(pin && typeof pin.path === "string" && /^[0-9a-f]{40}$/.test(pin.blob_sha)
             && Number.isSafeInteger(pin.bytes) && pin.bytes > 0 && /^[0-9a-f]{64}$/.test(pin.sha256),
             "complete fixed path and three identities: " + (pin && pin.path));
    }
    async function many(pins) {
        for (const pin of pins) pinCheck(pin);
        const results = await Promise.allSettled(pins.map(async pin => {
            const raw = bodies.has(pin.blob_sha) ? bodies.get(pin.blob_sha) : await IO.read(pin);
            return {pin, raw};
        }));
        const answer = [];
        for (let i = 0; i < pins.length; i++) {
            const result = results[i], pin = pins[i];
            need(result.status === "fulfilled", "complete whole read returned: " + pin.path);
            const raw = result.value.raw;
            need(typeof raw === "string" && same(H.identity(raw), id3(pin)),
                 "whole read three identities: " + pin.path);
            bodies.set(pin.blob_sha, raw);
            reads.push(pin);
            answer.push(raw);
        }
        return answer;
    }
    async function read(pin) { return (await many([pin]))[0]; }
    const D = JSON.parse(await read(R.derivation));
    const foundational = await many([R.consumer_input, R.acquisition_input, R.predecessor,
        R.original_ready, R.actual_ready, R.actual_capture, R.foundation, R.wheel_parts,
        R.original_probe, R.new_probe]);
    const [piRaw, aiRaw, predecessorRaw, originalReadyRaw, actualReadyRaw,
           captureRaw, foundationRaw, partsRaw, oldProbeRaw, newProbeRaw] = foundational;
    const PI = JSON.parse(piRaw), AI = JSON.parse(aiRaw);
    const predecessor = JSON.parse(predecessorRaw), actualReady = JSON.parse(actualReadyRaw);
    const capture = JSON.parse(captureRaw), parts = JSON.parse(partsRaw);
    const defs = Function(foundationRaw + ";return completePythonDefinitions;")();
    need(D.schema === "heptatorch.portable-private-import-authority.derivation.v1",
         "complete explicit successor derivation schema");
    need(D.status === "COMPLETE_EXPLICIT_SOURCE_SUCCESSION_NO_EXECUTION",
         "SOURCE-only derivation does not grant execution");
    need(D.program_routes.length === 9 && D.json_routes.length === 4,
         "exact nine programs and four JSON routes");

    const wheelPieces = await many(parts.parts.map(x => x.pin));
    let offset = 0, wheelRaw = "";
    for (let i = 0; i < parts.parts.length; i++) {
        const item = parts.parts[i];
        need(item.ordinal === i && item.byte_offset === offset,
             "complete wheel-index part position " + i);
        offset += item.pin.bytes;
        wheelRaw += wheelPieces[i];
    }
    need(parts.parts.length === 6 && offset === 2227036
         && same(H.identity(wheelRaw), parts.identity),
         "six full parts reconstruct the complete original wheel-member table");
    bodies.set(parts.identity.blob_sha, wheelRaw);
    const wheelPin = {path: parts.original_path, ...parts.identity};
    need(PI.files.some(x => same(x, wheelPin)) && AI.files.some(x => same(x, wheelPin)),
         "old d0 wheel table is retained solely as the fixed historical input");
    const runtime = new Map();
    function add(pin) {
        pinCheck(pin);
        if (runtime.has(pin.path)) need(same(runtime.get(pin.path), pin),
            "shared runtime descriptor identity: " + pin.path);
        else runtime.set(pin.path, pin);
    }
    PI.files.forEach(add); AI.files.forEach(add);
    const runtimePins = [...runtime.values()].sort((a, b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);
    await many(runtimePins);
    const programPairs = new Map(), definitionFacts = [];
    function count(raw, literal) { return raw.split(literal).length - 1; }
    function applyLiterals(raw, edits, inverse, label) {
        let value = raw;
        const ordered = inverse ? [...edits].reverse() : edits;
        for (let n = 0; n < ordered.length; n++) {
            const row = ordered[n], before = inverse ? row.after : row.before;
            const after = inverse ? row.before : row.after;
            need(typeof before === "string" && before.length > 0
                 && typeof after === "string" && Number.isSafeInteger(row.count) && row.count > 0,
                 label + " complete literal " + n);
            need(count(value, before) === row.count, label + " occurrence count " + n);
            value = value.split(before).join(after);
        }
        return value;
    }
    for (const route of D.program_routes) {
        const [before, after] = await many([route.before, route.after]);
        need(applyLiterals(before, route.literals, false, route.role + " forward") === after,
             route.role + " full-file forward equality");
        need(applyLiterals(after, route.literals, true, route.role + " inverse") === before,
             route.role + " full-file inverse equality");
        const b = defs(before), a = defs(after);
        const bm = new Map(b.map(x => [x.name, x.body])), am = new Map(a.map(x => [x.name, x.body]));
        need(bm.size === b.length && am.size === a.length, route.role + " unique complete definitions");
        const changed = b.filter(x => am.has(x.name) && am.get(x.name) !== x.body).map(x => x.name);
        const unchanged = b.filter(x => am.get(x.name) === x.body).map(x => x.name);
        const added = a.filter(x => !bm.has(x.name)).map(x => x.name);
        need(b.every(x => am.has(x.name)), route.role + " no original complete definition removed");
        const observed = {before: b.map(x => x.name), after: a.map(x => x.name), changed, added, unchanged};
        need(same(observed, route.definitions), route.role + " entire definition census matches derivation");
        definitionFacts.push({role: route.role, before: route.before, after: route.after, ...observed});
        programPairs.set(route.role, {before, after, bm, am});
    }
    const jsonPairs = new Map();
    function patch(value, ops, inverse, label) {
        const result = clone(value);
        for (const op of (inverse ? [...ops].reverse() : ops)) {
            const expectedExists = inverse ? op.after_exists : op.before_exists;
            const resultingExists = inverse ? op.before_exists : op.after_exists;
            const expected = inverse ? op.after : op.before;
            const replacement = inverse ? op.before : op.after;
            need(Array.isArray(op.path) && op.path.length > 0, label + " nonempty JSON path");
            let target = result;
            for (const key of op.path.slice(0, -1)) {
                need(target !== null && typeof target === "object" && !Array.isArray(target)
                     && Object.hasOwn(target, key), label + " existing JSON ancestor " + key);
                target = target[key];
            }
            const key = op.path[op.path.length - 1];
            need(Object.hasOwn(target, key) === expectedExists
                 && (!expectedExists || same(target[key], expected)),
                 label + " exact original JSON value " + op.path.join("/"));
            if (resultingExists) target[key] = clone(replacement);
            else delete target[key];
        }
        return result;
    }
    for (const route of D.json_routes) {
        const [beforeRaw, afterRaw] = await many([route.before, route.after]);
        const before = JSON.parse(beforeRaw), after = JSON.parse(afterRaw);
        need(same(patch(before, route.operations, false, route.role), after),
             route.role + " complete JSON forward equality");
        need(same(patch(after, route.operations, true, route.role), before),
             route.role + " complete JSON inverse equality");
        need(JSON.stringify(after, null, 2) + "\n" === afterRaw, route.role + " complete fixed-order JSON encoding");
        jsonPairs.set(route.role, {before, after, beforeRaw, afterRaw});
    }

    const OI = JSON.parse(await read(D.actual_producer.input));
    const oldOI = JSON.parse(await read(jsonPairs.get("consumerInput").before.producer.input));
    const producerRaw = await read(D.actual_producer.program);
    const producerDefs = new Map(defs(producerRaw).map(x => [x.name, x.body]));
    const actualWF = await read(D.actual_producer.workflow);
    const producer = Object.fromEntries(["program", "input", "workflow", "probe"]
        .map(k => [k, D.actual_producer[k]]));
    need(same(PI.producer, producer) && same(AI.original_producer, producer),
         "consumer and acquisition bind the complete same actual four-role authority");
    need(same(actualReady.input, producer.input) && same(actualReady.workflow, producer.workflow)
         && same(actualReady.programs.build, producer.program)
         && same(actualReady.programs.probe, producer.probe),
         "actual immutable READY binds all selected producer execution roles");
    function union(groups) {
        const m = new Map();
        for (const row of groups.flat()) {
            if (m.has(row.path)) need(same(m.get(row.path), row), "union same-path identity " + row.path);
            else m.set(row.path, row);
        }
        return [...m.values()].sort((a,b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);
    }
    function census(spec, name, expected) {
        need(Array.isArray(spec.files), name + " complete input roster");
        need(spec.file_count === spec.files.length
             && spec.python_files === spec.files.filter(x => x.path.endsWith(".py")).length
             && spec.file_bytes === spec.files.reduce((n,x) => n+x.bytes,0),
             name + " exact whole-file census");
        need(same([spec.file_count,spec.python_files,spec.file_bytes], expected),
             name + " fixed complete census values");
        need(same(union([spec.files]), spec.files), name + " exact Python-compatible path ordering");
    }
    census(PI,"consumer",[32,14,3154615]);
    census(AI,"acquisition",[38,18,3248222]);
    need(OI.file_count === OI.files.length && OI.file_count === 25
         && OI.python_files === OI.files.filter(x=>x.path.endsWith(".py")).length
         && OI.python_files === 9 && OI.file_bytes === OI.files.reduce((n,x)=>n+x.bytes,0)
         && OI.file_bytes === 2984626, "complete actual producer25/9/2984626");
    need(same(PI.files, union([OI.files,[producer.input,producer.workflow],Object.values(PI.programs)])),
         "consumer32 is exact original25 plus input/workflow and five new modules");
    need(same(AI.files, union([PI.files,[R.consumer_input,AI.artifact_contract],Object.values(AI.programs)])),
         "acquisition38 is exact consumer32 plus input/contract and four acquisition modules");
    need(union([OI.files,[producer.input,producer.workflow]]).length === 27,
         "producer27 real commit/tree proof includes every actual input plus input and workflow");
    need(same(AI.portable_input,R.consumer_input), "acquisition uses final consumer input");
    need(same(PI.budgets,jsonPairs.get("consumerInput").before.budgets)
         && same(AI.budgets,jsonPairs.get("acqInput").before.budgets),
         "all original byte ceilings and run/read deadlines preserved");
    need(same(OI.source,oldOI.source) && same(OI.budgets,oldOI.budgets)
         && same(OI.requirements,oldOI.requirements)
         && same(OI.build_environment,oldOI.build_environment),
         "actual original source, requirements, build environment and budgets retained");
    need(PI.source_commit === "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         && PI.source_tree === "156b7013e253ac50abaa4de8a4d2e6dd7acbbb56"
         && PI.build_version === "2.15.0+cpu.frozen31a77fc9"
         && OI.source.previous_wheel_commit === "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         && OI.source.previous_wheel_commit !== PI.source_commit,
         "exact31a source identity remains distinct from the old d0 wheel");
    const origin = OI.private_import_origins;
    need(origin.schema === "heptatorch.frozen-pytorch.private-import-origins.v1"
         && origin.source_commit === PI.source_commit
         && same(Object.keys(origin.source_files).sort(),["torch","torch._classes","torch._ops"])
         && same(Object.keys(origin.synthetic_namespaces).sort(),["torch.classes","torch.ops"]),
         "fixed three physical owners and exact two synthetic namespaces");
    for (const [name,row] of Object.entries(origin.source_files)) {
        const path = "continuation/pytorch_private_import_origin_oracle_v1/upstream/" + row.relative;
        const pin = OI.files.find(x=>x.path===path);
        need(pin && same(id3(pin),row.identity) && bodies.has(pin.blob_sha),
             "whole actual frozen namespace owner source " + name);
    }
    const F = (role,name,which="am") => {
        const body = programPairs.get(role)[which].get(name);
        need(typeof body === "string", "complete callable " + role + "." + name);
        return body;
    };
    const projection = D.historical_private_origin_projection;
    const originalHelper = producerDefs.get(projection.original_function);
    const historicalHelper = F("sourceContent",projection.after_function);
    need(same(H.identity(originalHelper), projection.original_whole_function),
         "whole original physical private-origin reader identity");
    need(same(H.identity(historicalHelper), projection.after_whole_function),
         "whole relocated historical private-origin reader identity");
    need(applyLiterals(originalHelper,projection.literals,false,"historical helper forward")===historicalHelper
         && applyLiterals(historicalHelper,projection.literals,true,"historical helper inverse")===originalHelper,
         "entire physical-to-historical reader projection is reversible");
    need(historicalHelper.includes('A.same(owners[name], expected)')
         && historicalHelper.includes('A.same(O.simple(wheel_members[relative_name]), descriptor["identity"])')
         && historicalHelper.includes('A.same(synthetic[name], expected)')
         && !historicalHelper.includes('file_fact(')
         && !historicalHelper.includes('.resolve()'),
         "historical all-nine facts remain original while complete wheel bytes supply relocated membership");
    need(F("sourceContent","verify_content").includes('A.same(private_origins, readback["private_import_origins"])')
         && F("sourceContent","verify_content").includes("historical_private_import_origins=private_origins"),
         "original complete READBACK private-origin summary is strictly recomputed");
    need(F("consumer","validate_installation").includes(
        'private_origins = O.read_private_import_origins(\n        probe, installed, output / "work/installed", OI["private_import_origins"])')
         && F("consumer","validate_installation").includes("private_import_origins=private_origins"),
         "fresh installed wheel invokes the unchanged actual original physical reader");
    need(newProbeRaw.includes('import_origin_contract') && newProbeRaw.includes('synthetic_torch_modules')
         && newProbeRaw.includes('import_origin_scan_complete')
         && !oldProbeRaw.includes('synthetic_torch_modules'),
         "fresh identity uses the fixed explicit private-origin probe, not the old sentinel-blind probe");
    need(F("consumer","identity_command").includes('OI["programs"]["probe"]'),
         "unchanged actual probe command resolves the selected original input");
    for (const name of ["run","read_installation"]) {
        const body=F("consumer",name);
        need(body===F("consumer",name,"bm"),"entire consumer "+name+" body unchanged");
        const header=body.slice(0,body.indexOf("):")+2);
        const args=header.slice(header.indexOf("(")+1,header.lastIndexOf(")")).split(",").map(x=>x.trim());
        need(args.length===9 && args.join(",")==="repository,input_path,input_sha256,origin_path,origin_sha256,producer_checkout,artifact_root,artifact_archive,output",
             "consumer "+name+" exact nine positions");
    }
    for(const role of ["acquire","checkout"]) for(const name of ["run","read_complete"]) {
        const body=F(role,name), header=body.slice(0,body.indexOf("):")+2);
        const args=header.slice(header.indexOf("(")+1,header.lastIndexOf(")")).split(",").map(x=>x.trim());
        need(args.length===6 && args.join(",")==="repository,input_path,input_sha256,request_path,request_sha256,output",
             role+" "+name+" exact six positions");
    }
    const protectedFunctions = {
        common:["consumer_context","clean_environment","deadline","collect_checkout","verify_checkout","Custody"],
        sourceContent:["verify_artifact_archive","source_archive","materializations","dependencies","pip_report","ExportFiles"],
        admission:["_processes","_manifest","_physical","_read"],
        consumer:["roots","read_origin","current_environment","verify_export","process_readback","install_commands",
                  "identity_request","identity_command","identity_environment","run","read_installation","main"],
        support:["context","resources","token","safe_error","bind_metadata","locate_layout"],
        acquire:["NoRedirect","Network","zip_plan","extract","verify_saved","run","read_complete","main"],
        checkout:["GitProcesses","physical_files","process_readback","read_complete","main"]
    };
    for (const [role,names] of Object.entries(protectedFunctions)) for(const name of names)
        need(F(role,name)===F(role,name,"bm"), "complete protected original callable unchanged "+role+"."+name);

    need(F("common","checkout_spec").includes('len(rows) == 27')
         && F("common","checkout_spec").includes('original25 plus input and workflow'),
         "common real Git proof has exactly27 paths");
    need(F("admission","admit_original").includes('OI["file_count"] == 25')
         && F("admission","admit_original").includes('OI["python_files"] == 9')
         && F("admission","admit_original").includes('2984626'),
         "admission strict complete producer25 identity domain");
    const contract = jsonPairs.get("contract").after, schema = jsonPairs.get("requestSchema").after;
    need(contract.artifact_name_pattern === "frozen-pytorch-cpu-private-imports-RUN_ID-RUN_ATTEMPT"
         && schema.properties.artifact.properties.name.pattern === "^frozen-pytorch-cpu-private-imports-[1-9][0-9]*-[1-9][0-9]*$"
         && contract.original_scope_basename === "heptatorch-frozen-pytorch-cpu-canonical-RUN_ID-RUN_ATTEMPT"
         && contract.original_transport_basename === "heptatorch-frozen-pytorch-cpu-canonical-RUN_ID-RUN_ATTEMPT-transport",
         "new actual upload name and unchanged actual physical scope remain separate");
    const wf = JSON.parse(actualWF);
    const upload = wf.jobs["frozen-pytorch-cpu-canonical"].steps.filter(
        x => typeof x.uses === "string" && x.uses.startsWith("actions/upload-artifact@"));
    need(wf.name === "Build exact frozen PyTorch CPU source and verify private module origins"
         && upload.length === 1
         && upload[0].with.name === "frozen-pytorch-cpu-private-imports-" + "$" + "{{ github.run_id }}-" + "$" + "{{ github.run_attempt }}"
         && upload[0].with["include-hidden-files"] === true
         && upload[0].with["compression-level"] === 0
         && upload[0].with["retention-days"] === 14,
         "actual whole workflow binds the fixed original upload contract");
    need(F("support","request_value").includes('"frozen-pytorch-cpu-private-imports-%d-%d"')
         && F("admission","admit_original").includes("frozen-pytorch-cpu-private-imports-"),
         "both acquisition request and portable admission reject the previous artifact name");
    const acquireRun=F("acquire","run");
    need(acquireRun.indexOf("S.bind_metadata(") >= 0
         && acquireRun.indexOf("S.bind_metadata(") < acquireRun.indexOf(".download("),
         "whole original actual metadata validation precedes any artifact download");
    need(F("support","report_origin").includes('readback["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK"')
         && F("support","report_origin").includes('readback.get("exact_source_oracle_qualification") is True')
         && F("sourceContent","verify_content").includes('readback["exact_source_oracle_qualification"] is True'),
         "successful failure-retention readback cannot admit an oracle");
    need(programPairs.get("checkout").after.includes('READ_PASS = "PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"')
         && programPairs.get("checkout").after.includes('PASS = "PASS_COMPLETE_REAL_PRODUCER27_CHECKOUT"')
         && F("checkout","verify_saved").includes("status=READ_PASS")
         && F("checkout","run").includes("report.update(status=PASS")
         && !programPairs.get("checkout").after.includes("PRODUCER24_CHECKOUT"),
         "explicit new27 checkout status requires later caller succession");
    need(PI.consumer_job==="portable-pytorch-source-oracle"
         && AI.consumer_job===PI.consumer_job
         && F("common","consumer_context").includes('sys.flags.no_site == 1')
         && F("common","consumer_context").includes('GITHUB_WORKSPACE')
         && F("consumer","identity_command").includes('"-I", "-B"')
         && !F("consumer","identity_command").includes('"-S"'),
         "real no-site consumer parent and site-enabled fresh Torch child retain separate context");
    need(programPairs.get("consumer").after.includes('READ_PASS = "PASS_COMPLETE_PORTABLE_EXACT31A_CPU_ORACLE_READBACK"')
         && F("consumer","read_installation").includes("status=READ_PASS"),
         "portable installed-oracle read status remains unchanged");
    need(capture.run===51753297089 && capture.job===159990972074 && capture.run_attempt===1
         && capture.head==="1f0918731eb957a970efb22e9d58900ce719aad5"
         && capture.workflow_path===producer.workflow.path
         && capture.original_run_conclusion==="success" && capture.original_job_conclusion==="success"
         && capture.log_GET_count===1 && capture.qualification_claimed===false,
         "retained small original capture confirms successful authority without another log request");
    need(AI.authority.successful_artifact_supplied===false
         && AI.known_boundary.portable_original_artifact_admission_completed===false
         && AI.known_boundary.current_success_from_retained_capture_only===true
         && contract.current_artifact_identity===null && contract.successful_artifact_provided===false,
         "actual successful producer is distinct from not-yet-admitted artifact bytes");
    need(AI.permissions.actions==="read" && AI.permissions.contents==="read"
         && same(Object.keys(AI.permissions).sort(),["actions","contents"]),
         "acquisition requests only the existing two read permissions");
    need(runtimePins.every(x=>!x.path.endsWith("/actual-producer-selection.json")),
         "new closure creates no triggering actual producer selection");
    need(Object.values(D.authority).every(x=>typeof x==="boolean")
         && D.authority.actual_CPython===false && D.authority.actual_download===false
         && D.authority.actual_Torch===false && D.authority.no_selection_created===true
         && D.authority.no_workflow_created===true && D.authority.no_refs_written===true,
         "author SOURCE review does not impersonate Python, network, native or publication");
    const ledger=new Map();
    for(const pin of reads) {
        const key=pin.path+"@"+pin.blob_sha;
        if(!ledger.has(key)) ledger.set(key,pin);
    }
    const whole=[...ledger.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:1);
    return {
        schema:"heptatorch.portable-private-import-authority.source-review.v1",
        status:"PASS_COMPLETE_EXPLICIT_PRIVATE_IMPORT_AUTHORITY_SOURCE_REVIEW",
        review_scope:"Complete immutable source and input comparison only; no CPython, successful fixture, artifact download, checkout or Torch execution.",
        author_relationship:"The reviewer is the author of this explicit successor. Independent interface peer is separately identified when sealed.",
        checks:checks.length,
        check_ledger:checks,
        whole_reads:{requests:reads.length,unique_path_versions:whole.length,
                     bytes:whole.reduce((n,x)=>n+x.bytes,0),files:whole},
        derivation:R.derivation,
        runtime:D.runtime,
        definitions:definitionFacts,
        authority:{old:R.predecessor,actual:D.actual_producer,actual_capture:R.actual_capture},
        immutable_input_differences:{program_routes:D.program_routes.length,
            literal_groups:D.program_routes.reduce((n,x)=>n+x.literals.length,0),
            json_routes:D.json_routes.length,json_operations:D.json_routes.reduce((n,x)=>n+x.operations.length,0)},
        boundaries:{
            original_success_confirmed_from_retained_capture:true,
            terminal_or_artifact_retrieved:false,artifact_bytes_admitted:false,
            actual_installed_import_observed:false,actual_CPython:false,actual_Torch:false,
            synthetic_namespaces:2,physical_namespace_owners:3,
            historical_facts_preserved:true,fresh_physical_reader_is_original:true,
            downstream_controller_and_actions_explicit_binding_required:true,
            no_triggering_selection_created:true,no_new_workflow:true,no_refs_written:true,
            original_numeric_population_unchanged:true,full_PyTorch_qualification:false,
            portable_installed_oracle_qualification:false,native_numeric_qualification:false
        }
    };
}
