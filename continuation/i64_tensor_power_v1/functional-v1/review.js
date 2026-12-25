async function reviewExactPowerFunctional(IO, H, RI) {
    const checks = [], reads = [], bodies = new Map();
    const canonical = value => Array.isArray(value) ? value.map(canonical) :
        value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
    const same = (a,b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
    const need = (ok, label) => { if (!ok) throw Error(label); checks.push(label); };
    const p3 = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
    const key = p => p.path + "\0" + p.blob_sha;
    async function group(pins, label, overrides=new Map()) {
        const results = await Promise.allSettled(pins.map(p => overrides.has(key(p)) ? overrides.get(key(p)) : IO.read(p)));
        const raw = [];
        for (let i=0;i<pins.length;i++) {
            const p=pins[i], item=results[i];
            if (item.status !== "fulfilled") throw Error(label+" "+p.path+": "+String(item.reason));
            const s=item.value;
            need(typeof s === "string" && same(H.identity(s),p3(p)), label+" whole "+p.path);
            bodies.set(key(p),s);
            reads.push({role:label,pin:p,source:overrides.has(key(p))?"complete-fixed-parts":"whole-blob"});
            raw.push(s);
        }
        return raw;
    }
    const [dRaw,iRaw,hRaw,readme] = await group([RI.derivation,RI.input,RI.handoff,RI.readme],"binding");
    const D=JSON.parse(dRaw), I=JSON.parse(iRaw), handoff=JSON.parse(hRaw);
    need(D.schema==="heptatorch.i64-tensor-power.exact-source-functional-derivation.v1","derivation schema");
    need(I.schema==="heptatorch.i64-tensor-power.functional-input.v1","complete input schema");
    need(same(D.input,RI.input) && same(handoff.input,RI.input),"same immutable input in both contracts");
    need(same(D.complete_runtime,{files:I.files,file_count:I.file_count,python_count:I.python_count,full_file_bytes:I.full_file_bytes}),"entire runtime census declaration");
    need(I.file_count===123 && I.python_count===52 && I.full_file_bytes===23576605,"final 123/52/23576605 census");
    need(I.files.length===123 && same(I.files.map(p=>p.path),[...new Set(I.files.map(p=>p.path))].sort()),"all runtime paths unique and Python lexical order");
    need(I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes && I.files.filter(p=>p.path.endsWith(".py")).length===52,"actual descriptor totals");
    const [wiRaw] = await group([RI.wheel_parts],"original provenance wheel parts index");
    const WI=JSON.parse(wiRaw);
    need(WI.parts.length===6 && WI.identity.bytes===2227036,"six complete old anchor parts");
    const pieces = await group(WI.parts.map(x=>x.pin),"original provenance wheel part");
    let offset=0;
    for(let j=0;j<WI.parts.length;j++) {
        need(WI.parts[j].ordinal===j && WI.parts[j].byte_offset===offset,"old anchor ordinal and byte offset "+j);
        offset += H.identity(pieces[j]).bytes;
    }
    const wheel=pieces.join("");
    need(same(H.identity(wheel),WI.identity) && offset===WI.identity.bytes,"entire old provenance anchor reconstructed with all three identities");
    const wp=I.files.find(p=>p.path===WI.original_path);
    need(!!wp && same(p3(wp),WI.identity),"original anchor belongs to exact runtime closure");
    const override=new Map([[key(wp),wheel]]);
    const runtime = await group(I.files,"runtime",override);
    const byPath=Object.fromEntries(I.files.map((p,j)=>[p.path,runtime[j]]));
    const fileByPath=Object.fromEntries(I.files.map(p=>[p.path,p]));
    const allRoles=[...Object.entries(I.programs),...Object.entries(I.inputs),["cases",I.cases]];
    for(const [name,p] of allRoles) need(same(fileByPath[p.path],p),"exact whole role in runtime "+name);
    const PI=JSON.parse(byPath[I.inputs.profile.path]), OI=JSON.parse(byPath[I.inputs.oracle.path]);
    need(I.programs.profile.blob_sha==="7b54f20e76698a9a0092af3519b3652462708050" && I.inputs.profile.blob_sha==="fc1a5417ad4107f08dd70e3e1ba98a19b2c77756","final repaired power producer, not the historical blocked original");
    need(same(PI.programs.build,I.programs.profile),"nested power producer self binding");
    need(same(OI.programs.build,I.programs.oracle),"nested canonical oracle producer self binding");
    for(const [label,values] of [["profile",PI.files],["oracle",OI.files]]) for(const p of values)
        need(same(fileByPath[p.path],p),"complete nested "+label+" dependency "+p.path);
    need(same(I.source_runtime,PI.after_runtime) && same(I.client14,PI.client14),"exact independent power runtime and all14 clients");
    need(Object.keys(I.client14).length===14 && Object.values(I.client14).reduce((n,p)=>n+p.bytes,0)===286187,"whole fourteen-client population");
    for(const [name,p] of Object.entries(I.client14)) {
        const carrier=I.files.find(q=>same(p3(q),p3(p)));
        need(!!carrier && same(H.identity(byPath[carrier.path]),p3(p)),"whole actual final client "+name);
    }
    need(I.source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457" && OI.source.commit===I.source_commit,"exact frozen31a source commit");
    need(I.oracle_build_version===OI.build_version && I.oracle_build_version==="2.15.0+cpu.frozen31a77fc9","exact source-built wheel version");
    need(OI.source.previous_wheel_commit!==I.source_commit,"old wheel Git identity remains explicitly different");
    need(I.overload==="pow.Tensor_Tensor" && I.dtype==="int64" && I.requires_grad===false,"only no-grad I64 Tensor/Tensor overload");
    need(same(I.forms,["method","function","operator"]) && I.case_count===37 && I.primary_calls===111,"all three public forms and fixed population");
    need(Object.values(I.readiness).every(x=>x===false),"input does not claim actual execution or transferred qualification");
    const extraPins=[RI.pure_reference,RI.transport_template,D.complete_failure_retention_changes.originals.native,D.complete_failure_retention_changes.originals.reference,D.source_contract_repair_ready,D.oracle_ready];
    await group(extraPins,"complete source predecessor");
    const S=byPath[I.programs.support.path], N=byPath[I.programs.native.path], R=byPath[I.programs.reference.path], F=byPath[I.programs.runner.path], preflight=byPath[I.programs.preflight.path];
    const extract = function extract(raw,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);if(!m)throw Error(name);const n=/^def \w+\(/gm;n.lastIndex=m.index+1;const next=n.exec(raw);return raw.slice(m.index,next?.index||raw.length);};
    function brackets(raw){let stack=[],i=0,line=1;while(i<raw.length){const c=raw[i];if(c==="\n"){line++;i++;continue;}if(c==="#"){while(i<raw.length&&raw[i]!=="\n")i++;continue;}if(c==="'"||c==='"'){const q=raw.slice(i,i+3)===c.repeat(3)?c.repeat(3):c;i+=q.length;let closed=false;while(i<raw.length){if(raw[i]==="\\"){if(raw[i+1]==="\n")line++;i+=2;continue;}if(raw.slice(i,i+q.length)===q){i+=q.length;closed=true;break;}if(raw[i]==="\n")line++;i++;}if(!closed)throw Error("unclosed string at "+line);continue;}if("([{".includes(c)){stack.push([c,line]);}else if(")]}".includes(c)){const prev=stack.pop();if(!prev||"([{".indexOf(prev[0])!==")]}".indexOf(c))throw Error("mismatch "+c+" line "+line+" prev "+JSON.stringify(prev));}i++;}if(stack.length)throw Error("unclosed "+JSON.stringify(stack));return {lines:line,balanced:true};}
    const lex=[];
    for(const [role,p] of Object.entries(I.programs).filter(([n])=>["support","native","reference","runner","preflight"].includes(n))) {
        const result=brackets(byPath[p.path]);
        lex.push({role,pin:p,delimiter_check:result,CPython_compiled:false});
        need(result.balanced===true,"finite new program delimiters "+role);
    }
    function jsonConstant(raw,name) {
        const mark=name+" = ", start=raw.indexOf(mark);
        if(start<0) throw Error("missing constant "+name);
        const begin=raw.indexOf("{",start), end=raw.indexOf("\n}",begin);
        if(begin<0||end<0) throw Error("missing complete JSON literal "+name);
        return JSON.parse(raw.slice(begin,end+2));
    }
    need(same(jsonConstant(S,"UTILITY"),I.programs.utility),"support complete original utility binding");
    for(const [name,raw] of [["reference",R],["native",N],["runner",F]]) need(same(jsonConstant(raw,"SUPPORT"),I.programs.support),"full support identity "+name);
    const originalPure=bodies.get(key(RI.pure_reference));
    for(const row of D.copied_pure_reference_functions) {
        need(row.original.blob_sha===RI.pure_reference.blob_sha && same(row.candidate,I.programs.reference),"pure reference original and candidate "+row.name);
        const old=extract(originalPure,row.name), after=extract(R,row.name);
        need(old===row.body && after===old && same(H.identity(old),row.identity),"complete byte-identical pure Torch function "+row.name);
    }
    const t=D.transport_adaptation;
    need(same(t.original,RI.transport_template) && same(t.candidate,I.programs.native),"transport adaptation exact whole providers");
    need(extract(bodies.get(key(RI.transport_template)),t.name)===t.before && extract(N,t.name)===t.after,"complete transport function before and after");
    for(const role of ["native","reference"]) {
        const change=D.complete_failure_retention_changes;
        let raw=bodies.get(key(change.originals[role]));
        const expected=byPath[change.candidates[role].path];
        for(const [j,e] of change.edits[role].entries()){
            need(e.count===1 && e.before!==e.after && e.before.length>0 && raw.split(e.before).length-1===1,"retention literal original count "+role+"/"+j);
            raw=raw.replace(e.before,e.after);
        }
        need(raw===expected,"complete failure retention forward "+role);
        for(const [j,e] of [...change.edits[role]].reverse().entries()){
            need(raw.split(e.after).length-1===1,"retention literal reverse count "+role+"/"+j);
            raw=raw.replace(e.after,e.before);
        }
        need(raw===bodies.get(key(change.originals[role])),"complete failure retention inverse "+role);
    }
    const cases=JSON.parse(byPath[I.cases.path]);
    need(cases.schema==="heptatorch.i64-tensor-power.ordinary-cases.v1" && cases.source_commit===I.source_commit && cases.profile===I.profile,"complete case schema and profile/source binding");
    need(cases.case_count===37 && cases.cases.length===37 && new Set(cases.cases.map(c=>c.id)).size===37 && cases.primary_calls===111,"all37 unique fixed recipes");
    need(cases.expected_refusals===0 && cases.scalar_grid_values===437 && cases.no_scalar_overload===true && cases.no_protocol_or_memory_test_population===true,"unchanged ordinary population boundary");
    need(same(cases.forms,I.forms) && cases.ordinary_result_shapes.length===37,"same forms and complete shape list");
    const broadcast=(a,b)=>{const out=[];for(let k=1;k<=Math.max(a.length,b.length);k++){const x=a[a.length-k]??1,y=b[b.length-k]??1;if(x!==y&&x!==1&&y!==1)throw Error("incompatible fixed geometry");out.unshift(x===1?y:y===1?x:x);}return out;};
    const caseFacts=[];let outputElements=0,storedWords=0;
    for(let j=0;j<cases.cases.length;j++){
        const row=cases.cases[j];
        need(same(row.actions,[8]) && row.expected_error===null && ["independent","same-handle","shared-storage"].includes(row.relation),"ordinary case action and relation "+row.id);
        for(const side of ["left","right"]){
            const d=row[side];
            need(d.dtype===2&&d.width===8&&Array.isArray(d.shape)&&Array.isArray(d.strides)&&d.shape.length===d.strides.length
                && d.shape.every(x=>Number.isSafeInteger(x)&&x>=0)&&d.strides.every(x=>Number.isSafeInteger(x)&&x>=0)
                &&Number.isSafeInteger(d.offset)&&d.offset>=0&&Number.isSafeInteger(d.storage_elements)&&d.storage_elements>=0,"complete ordinary descriptor "+row.id+"/"+side);
            need(typeof d.physical_hex==="string"&&/^(?:[0-9a-f]{16})*$/.test(d.physical_hex)&&d.physical_hex.length===d.storage_elements*16,"complete exact I64 storage bytes "+row.id+"/"+side);
            const count=d.shape.reduce((n,x)=>n*x,1), last=d.offset+d.shape.reduce((n,x,k)=>n+(x-1)*d.strides[k],0);
            need(count===0?d.offset<=d.storage_elements:last<d.storage_elements,"ordinary view inside fixed backing "+row.id+"/"+side);
            for(let k=0;k<d.storage_elements;k++){
                const h=d.physical_hex.slice(k*16,k*16+16).match(/../g).reverse().join("");
                const u=BigInt("0x"+h), v=BigInt.asIntN(64,u);
                if(BigInt.asUintN(64,v)!==u)throw Error("I64 byte roundtrip");
            }
            storedWords+=d.storage_elements;
        }
        if(row.relation==="same-handle")need(same(row.left,row.right),"same-handle exact shared descriptor");
        if(row.relation==="shared-storage")need(row.left.physical_hex===row.right.physical_hex && row.left.storage_elements===row.right.storage_elements,"same complete backing for shared-storage recipe");
        const shape=broadcast(row.left.shape,row.right.shape), elems=shape.reduce((n,x)=>n*x,1);
        need(same(cases.ordinary_result_shapes[j],{id:row.id,shape}),"exact existing broadcast shape "+row.id);
        outputElements+=elems;
        caseFacts.push({id:row.id,shape,elements:elems,forms:I.forms,expected_values:"actual exact31a only"});
    }
    need(outputElements===641 && outputElements===D.finite_population.logical_output_elements_per_form,"all641 logical outputs per form");
    const grid=caseFacts.find(x=>x.id==="all437-scalar-values-broadcast");
    need(same(grid.shape,[19,23]) && grid.elements===437,"original437 scalar pairs retained through ordinary broadcast");
    const include=(raw,parts,label)=>{for(const x of parts)need(raw.includes(x),label+" "+x);};
    include(S,['O.read_complete(root, value, input_pin, facts, Path(oracle_root).absolute())',
        'O.context(root, Path(oracle_root).absolute(), "read")',
        'expected_job["GITHUB_JOB"] == "frozen-pytorch-cpu-canonical"',
        'modules["profile"].read_profile(', 'value["all108_tool_processes_stopped"] is True',
        'value["all114_product_instances_read"] is True and value["all57_products_equal"] is True',
        'compile(body, str(root / p["path"]), "exec", dont_inherit=True, optimize=0)',
        'actual = modules["oracle"].file_fact(pin["path"], 2 << 30)'],"support ordinary complete interface");
    include(R,['import torch','sys.prefix','request["environment"]','torch.pow(left, right)','left.pow(right)','left ** right',
        '"import_files_before"','"import_files_after"','torch.version.git_version',
        'complete_failed_output','physical_hex=bytes(value.untyped_storage()).hex()','primary_failure','construct(A, torch, row)',
        'snapshot(A, torch, value)'],"actual reference body");
    include(N,['class PowerRun(P.PublicRun):','return super().invoke(route, left, right)',
        'return left ** right','super().snapshot(tensor, label, output=output)',
        'super().success(route, expected, left, right, before, recovery=False)',
        'self.modules["release"].released(self.A, memory)',
        'modules["release"].released(A, memory)',
        'active.session.native.pid','active.session.close()',
        'modules["client_import"].import_client(raw14, Path(profile["client_root"]), package_name)',
        'value["version"] = value["witness"]["version_row"][2]',
        'native_numeric_qualification=False','requires_parent_oracle_admission=True',
        'actual_observation_retention_error','current-operation-failure.json',
        'decoder.decompress(zipped, REPORT_LIMIT + 1)',
        'all_original_Owner_bytes_read=True'],"native ordinary unchanged gate interface");
    include(F,['modules["oracle"].context(root, oracle_root, "read")',
        '"heptatorch-i64-power-values-" + job["GITHUB_RUN_ID"]',
        '"timed_out" not in value and "execution_error" not in value',
        'modules["profile"].run_process(A, custody, modules["supervisor"], argv, directory, seconds,',
        'S.oracle_read(A, I, root, modules, oracle_root)','N.read_native(', 'report["actual_Torch_executed"] = None','report["actual_HIA_execution"] = None',
        'report["primary_failure"]','full_PyTorch_qualification=False',
        'source_commit=S.COMMIT','original_failed_processes=observed',
        'actual_Torch_reexecuted=False, actual_HIA_reexecuted=False'],"parent exact interface");
    need(!R.includes("value._version()"),"actual output version is the original integer property");
    need(!F.includes('pip install')&&!F.includes('git clone')&&!R.includes('pip install')&&!N.includes('pip install'),"collector does not install or download an alternate oracle");
    include(preflight,['compile(', 'dont_inherit=True, optimize=0', 'whole(', 'st_ctime_ns', 'st_nlink',
        'args.input_sha256', 'python_count', 'full_file_bytes'],"actual preflight full input compile interface");
    need(same(D.budgets,I.budgets) && same(handoff.budgets,I.budgets),"all complete budget declarations agree");
    need(I.reference_seconds===600&&I.native_seconds===600&&I.oracle_read_seconds===1200&&I.profile_read_seconds===600&&I.outer_seconds===5400&&I.read_seconds===3600,"original finite phase caps");
    need(D.integration_boundary.workflow_included===false&&D.integration_boundary.appending_to_original_canonical_workflow_accepted===false,"no over-budget Actions workflow delivered");
    need(D.integration_boundary.original_canonical_job_minutes===360&&D.integration_boundary.original_explicit_noncheckout_minutes===354,"original CPU workflow critical limit retained");
    need(D.integration_boundary.collector_run_explicit_nested_cap_sum_seconds===4800&&D.integration_boundary.collector_read_explicit_nested_cap_sum_seconds===2400,"explicit sequential collector caps");
    need(same(handoff.complete_reference_case_paths,cases.cases.map(x=>"reference/cases/"+x.id+".json"))&&same(handoff.complete_native_case_paths,cases.cases.map(x=>"native/cases/"+x.id+".json")),"every full case retained in handoff");
    need(handoff.reference_observation_paths.length===222&&new Set(handoff.reference_observation_paths).size===222,"all111 before/actual reference path pairs");
    need(readme.includes("contains no Actions workflow") && readme.includes("360-minute")&&readme.includes("111 calls"),"documented actual execution and integration boundary");
    need(Object.values(D.qualification).filter(x=>x===true).length===1&&D.qualification.hosted_complete_source_review_only===true,"finding cannot imply numerical execution");
    return {
        schema:"heptatorch.i64-tensor-power.complete-hosted-functional-review.v1",
        status:"PASS_COMPLETE_HOSTED_FUNCTIONAL_SOURCE_INTERFACES_ONLY",
        check_count:checks.length,checks,
        whole_reads:reads,whole_read_count:reads.length,whole_read_bytes:reads.reduce((n,x)=>n+x.pin.bytes,0),
        runtime:{files:I.files,file_count:I.file_count,python_count:I.python_count,full_file_bytes:I.full_file_bytes},
        finite_population:{cases:37,calls_per_engine:111,forms:I.forms,case_facts:caseFacts,logical_output_elements_per_form:outputElements,complete_input_storage_words:storedWords},
        original_reference_functions:D.copied_pure_reference_functions.map(x=>({name:x.name,identity:x.identity,byte_equal:true})),
        original_transport_adaptation:{before:H.identity(t.before),after:H.identity(t.after)},
        lexical_source_checks:lex,
        profile_program:I.programs.profile,profile_input:I.inputs.profile,source_runtime:I.source_runtime,
        oracle_program:I.programs.oracle,oracle_input:I.inputs.oracle,source_commit:I.source_commit,
        integration_boundary:D.integration_boundary,
        actual_CPython_executed:false,actual_Torch_executed:false,actual_HIA_executed:false,
        native_numeric_qualification:false,full_PyTorch_qualification:false
    };
}
