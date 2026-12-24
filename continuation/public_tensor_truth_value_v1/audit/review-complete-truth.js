async function reviewTruthValue(input, read, identity) {
  const checks = [];
  const seen = new Map();
  function check(label, ok, detail = null) {
    if (!ok) throw new Error(label + ": " + JSON.stringify(detail));
    checks.push({label, passed: true});
  }
  const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  async function whole(pin) {
    let raw = seen.get(pin.blob_sha)?.raw;
    if (raw === undefined) raw = await read(pin);
    check("whole-identity:" + pin.path, equal(identity(raw), {
      blob_sha: pin.blob_sha, bytes: pin.bytes, sha256: pin.sha256
    }));
    seen.set(pin.blob_sha, {raw, identity: identity(raw)});
    return raw;
  }
  check("review-schema", input.schema === "heptatorch.tensor-truth-value.hosted-review-input.v1");
  const bodies = {};
  for (const pin of input.operational) {
    check("unique-publication-path:" + pin.path, !(pin.path in bodies));
    bodies[pin.path] = await whole(pin);
  }
  const I = JSON.parse(await whole(input.input));
  const D = JSON.parse(await whole(input.derivation));
  const P = input.expected_namespace;
  const C = JSON.parse(bodies[I.cases.path]);
  const original = bodies[I.baseline_tensor.path];
  const candidate = bodies[I.client["_tensor.py"].path];
  const wf = bodies[input.workflow.path];
  const py = I.files.filter(p => p.path.endsWith(".py"));
  check("input-schema", I.schema === "heptatorch.tensor-truth-value.inputs.v1");
  check("complete-registry-counts", I.files.length === 29 && py.length === 22 &&
      I.complete_input_files === 29 && I.complete_python_files === 22);
  check("complete-registry-byte-sum", I.full_file_bytes === I.files.reduce((n,p)=>n+p.bytes,0));
  check("registry-order-complete", equal(I.files,input.operational.slice(0,-2)));
  check("no-self-hash-cycle", !I.files.some(p=>p.path===input.input.path || p.path===input.workflow.path));
  check("whole-file-forward", original.split(D.before_method).length === 2 &&
      original.replace(D.before_method,D.after_method) === candidate);
  check("whole-file-inverse", candidate.split(D.after_method).length === 2 &&
      candidate.replace(D.after_method,D.before_method) === original);
  check("method-size", D.before_method.length===57 && D.after_method.length===371);
  check("native-cardinality-with-existing-lock",
      D.after_method.startsWith("    def __bool__(self):\n        with self._session._gate:\n            count = self.numel()\n"));
  check("distinct-exact-errors", D.after_method.includes('if count == 0:\n                raise RuntimeError("Boolean value of Tensor with no values is ambiguous")') &&
      D.after_method.includes('if count > 1:\n                raise RuntimeError("Boolean value of Tensor with more than one value is ambiguous")'));
  check("existing-native-item-used", D.after_method.endsWith("            return bool(self.item())\n"));
  check("all-fourteen-client-files", Object.keys(I.client).length===14 && D.client_before.length===14 && D.client_after.length===14);
  for (let i=0;i<D.client_before.length;i++) {
    const before = D.client_before[i], after = D.client_after[i], name=before.path.split("/").pop();
    check("whole-client-row:" + name, equal(after,I.client[name]) && name === after.path.split("/").pop());
    if (name !== "_tensor.py") check("unchanged-sibling:" + name,
      before.blob_sha===after.blob_sha && before.bytes===after.bytes && before.sha256===after.sha256);
  }
  check("both-main-snapshots-fixed", D.main_source.commit === input.source_main.commit &&
      input.fresh_main.commit === "fbacd3681ba12533e41ee1aba2cfc664490a526b" &&
      input.fresh_main.client_tree === "16cf984f8373626454f2c41ded62feffcffa9020" &&
      input.fresh_main.tensor.sha === "bdb6f1b4f70385b708c0df33108b173396630d05");
  const prim=bodies[D.primary.is_nonzero.path], binding=bodies[D.primary.python_binding.path];
  check("frozen-primary-commit", D.primary.commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457");
  check("primary-is-nonzero-whole", prim.includes('bool is_nonzero(const Tensor& self) {') &&
      prim.includes('TORCH_CHECK(n != 0, "Boolean value of Tensor with no values is ambiguous");') &&
      prim.includes('n < 2, "Boolean value of Tensor with more than one value is ambiguous"') &&
      prim.includes('Scalar localScalar = self.item();') &&
      prim.includes('localScalar.to<c10::complex<double>>() !=') &&
      prim.includes('localScalar.to<int64_t>() != 0'));
  check("actual-python-bool-dispatch", binding.includes("static PyObject * THPVariable_bool_scalar(") &&
      binding.includes('return THPVariable_is_nonzero(self, args);'));
  check("original-item-remains", original.includes('raise ValueError("item() requires exactly one Tensor element")') &&
      candidate.includes('raise ValueError("item() requires exactly one Tensor element")'));
  check("license-retained", bodies[D.primary.license.path].length > 1000);
  const registry=new Map(I.files.map(p=>[p.path,p]));
  for(const [role,pin] of Object.entries(I.programs)) check("whole-program-role:"+role,equal(registry.get(pin.path),pin));
  for(const key of ["cases","derivation","baseline_tensor","owner_observer","owner_client","native_basis"])
    check("whole-input-role:"+key,equal(registry.get(I[key].path),I[key]));
  const nativeBasis=JSON.parse(bodies[I.native_basis.path]);
  check("original-image-exact", equal(I.native_image,nativeBasis.native) &&
      I.native_image.bytes===16101376 &&
      I.native_image.sha256==="4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747");
  check("original-owner-bodies", I.owner_observer.bytes===14175 &&
      I.owner_observer.sha256==="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318" &&
      I.owner_client.bytes===9780 &&
      I.owner_client.sha256==="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b");
  const source=bodies[I.programs.source.path], native=bodies[I.programs.native.path],
        suite=bodies[I.programs.suite.path], common=bodies[I.programs.common.path],
        emitter=bodies[I.programs.emitter.path];
  const widths={float32:4,float64:8,int64:8,bool:1,complex64:8,complex128:16};
  const product=a=>a.reduce((n,x)=>n*x,1);
  function nonzero(dtype,hex) {
    if(dtype==="bool" || dtype==="int64") return /[1-9a-f]/.test(hex);
    const components=dtype.startsWith("complex")?2:1, width=widths[dtype]/components;
    let answer=false;
    for(let j=0;j<components;j++) {
      const part=hex.slice(j*width*2,(j+1)*width*2);
      let bits=0n;
      for(let i=0;i<width;i++)bits|=BigInt("0x"+part.slice(i*2,i*2+2))<<BigInt(8*i);
      const magnitude=bits & ((1n<<BigInt(width*8-1))-1n);
      answer ||= magnitude!==0n;
    }
    return answer;
  }
  const ids=new Set(), dtypeCount={};let returns=0,errors=0;
  for(const row of C.cases) {
    check("case-id:"+row.id,!ids.has(row.id));ids.add(row.id);
    dtypeCount[row.dtype]=(dtypeCount[row.dtype]||0)+1;
    check("case-byte-extent:"+row.id,row.base_raw.length===product(row.base_shape)*widths[row.dtype]*2 &&
          row.logical_raw.length===product(row.shape)*widths[row.dtype]*2);
    const n=product(row.shape);
    if(n===1) {
      returns++;
      check("fixed-primary-bit-semantics:"+row.id,equal(row.expected,{kind:"return",value:nonzero(row.dtype,row.logical_raw)}));
    } else {
      errors++;
      check("fixed-primary-ambiguity:"+row.id,equal(row.expected,{kind:"raise",type:"RuntimeError",
        message:n===0?"Boolean value of Tensor with no values is ambiguous":"Boolean value of Tensor with more than one value is ambiguous"}));
    }
    if(row.layout==="direct")check("direct-whole-bytes:"+row.id,row.base_raw===row.logical_raw && equal(row.base_shape,row.shape));
    if(row.layout==="offset-one")check("offset-view-full-byte-relation:"+row.id,
      equal(row.base_shape,[3]) && equal(row.shape,[1]) && equal(row.stride,[2]) && row.storage_offset===1 &&
      row.logical_raw===row.base_raw.slice(widths[row.dtype]*2,widths[row.dtype]*4));
    if(row.layout==="transpose") {
      const atoms=Array.from({length:4},(_,i)=>row.base_raw.slice(i*widths[row.dtype]*2,(i+1)*widths[row.dtype]*2));
      check("noncontiguous-full-byte-relation:"+row.id,equal(row.shape,[2,2]) && equal(row.stride,[1,2]) &&
        row.logical_raw===[atoms[0],atoms[2],atoms[1],atoms[3]].join(""));
    }
  }
  check("complete-populations", C.cases.length===79 && returns===55 && errors===24 && ids.size===79 &&
      C.expected_cases===79 && C.expected_returns===55 && C.expected_ambiguity_errors===24);
  check("six-dtypes", Object.keys(dtypeCount).sort().join(",")==="bool,complex128,complex64,float32,float64,int64");
  check("five-real-python-contexts", equal(C.operations,["bool","if","not","and","or"]) &&
      suite.includes("value = bool(tensor)") && suite.includes("if tensor:") &&
      suite.includes("value = not tensor") && suite.includes("value = tensor and marker") &&
      suite.includes("value = tensor or marker"));
  check("actual-full-frontend-source-construction", suite.includes("object.__new__(package.TensorSession)") &&
      suite.includes("tensor = package.Tensor(session, HANDLE, _key=tm._TOKEN)") &&
      suite.includes('old_bool(baseline_tensor)') && suite.includes("session._gate.depth == 0"));
  check("source-fixture-honesty", suite.includes("This starts no HIA process.") &&
      source.includes('"native_execution_performed": False') &&
      source.includes('"protocol_fixture_only": True') &&
      source.includes('PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY'));
  check("independent-item-and-malformed-controls", suite.includes('for mode in ("metadata", "values", "released", "closed"):') &&
      suite.includes('type(tensor.item()).__name__') && suite.includes('result["type"] == "ProtocolError"'));
  check("native-real-construction-and-views", native.includes("session = H.TensorSession(") &&
      native.includes("root = session.from_bytes(") && native.includes("root.as_strided((1,), (2,), 1)") &&
      native.includes("root.transpose(0, 1)"));
  check("native-exact-owner-preservation", native.includes('before["raw"] == after["raw"]') &&
      native.includes('before["record"]["pointer"] == after["record"]["pointer"]') &&
      native.includes("collector.finish_after_release()") && native.includes("session.audit()"));
  check("native-complete-replay", native.includes("with OWNER.replay_type(H.NativeSession)(") &&
      native.includes('original == restored') && native.includes('proof["reads"] == proof["expected_reads"] > 0') &&
      native.includes('transport["clean_eof"] is True') &&
      native.includes('transport["stderr"]["bytes"] == transport["stdout_after_responses"]["bytes"] == 0'));
  check("native-call-pattern-check", native.includes('frames[interval["start"]:interval["end"]] == pattern') &&
      native.includes('else [[13, 96]]') && native.includes('[[13, 96]] * 3 + [[98]]'));
  check("fresh-source-before-native", native.indexOf("source.run(C, root, inputs, own") <
      native.indexOf("for case in S.fixed_cases(") && native.includes('fresh actual same-package SOURCE before HIA'));
  check("all-native-cases-required", native.includes('len(rows) == 79 and all(') &&
      native.includes("complete_original_and_fresh_native_processes=158") &&
      native.includes("truth_operations_passed=395"));
  check("actual-image-only", native.includes('raw.startswith(b"\\x7fELF")') &&
      native.includes('C.identity(raw)["sha256"] == expected["sha256"]') &&
      native.includes('"native_image_recompiled_here": False'));
  check("primary-retention-separation", source.includes('"retention": []') &&
      native.includes('"retention": []') && native.includes('traceback.format_exc()'));
  check("actual-source-flags", common.includes('sys.version_info[:2] == (3, 12)') &&
      common.includes('sys.flags.isolated == 1') && common.includes('sys.flags.no_site == 1') &&
      common.includes('sys.dont_write_bytecode'));
  check("complete-physical-inputs", common.includes("os.O_NOFOLLOW") &&
      common.includes("before.st_nlink == 1") && common.includes("os.fstat(fd)") &&
      common.includes("path.lstat()") && common.includes("compile(body"));
  check("JSON-native-reports", common.includes('need(decode(raw) == value, "report is JSON native")'));
  check("full-package-cleanup", common.includes("complete candidate namespace cleanup") &&
      source.includes("C.unload_package(*package_state)") && native.includes("C.unload_package(*package_state)"));
  const ancestor=await whole(input.emitter_ancestor);
  const a=ancestor.indexOf('PREFIX="LOGICAL-TRACKED-COMMON-PIPELINE-SOURCE"');
  const s=ancestor.indexOf("          def packet(",a),e=ancestor.indexOf("          def controls(",s);
  const helpers=ancestor.slice(s,e).split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n");
  check("four-complete-original-emitter-helpers", s>=0 && e>s && emitter.includes(helpers) &&
      [...helpers.matchAll(/^def /gm)].length===4);
  check("one-fixed-console-budget", emitter.includes("CONSOLE_LIMIT = 2097152") &&
      emitter.includes("LIMIT = CONSOLE_LIMIT - 8192") && emitter.includes('partial_payload_emitted=False'));
  const sparse=wf.split("          sparse-checkout: |\n")[1].split("\n      - name:")[0]
    .split("\n").filter(Boolean).map(l=>l.trim().slice(1));
  check("exact-complete-sparse-checkout", equal(sparse,input.expected_checkout_paths) &&
      sparse.length===31 && new Set(sparse).size===31);
  check("exact-trigger-set", input.expected_checkout_paths.every(p=>wf.includes("      - '"+p+"'")) &&
      input.expected_checkout_paths.length===input.operational.length);
  check("source-cli-input-exact", wf.includes("--input-sha256 "+input.input.sha256) &&
      wf.includes('"$GITHUB_WORKSPACE/'+I.programs.source.path+'"') &&
      wf.includes("timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -S -B"));
  check("CLI-all-required-args", ["repository","input","input-sha256","output"].every(s=>source.includes('"'+s+'"')) &&
      ["repository","input","input-sha256","binary","output"].every(s=>native.includes('"'+s+'"')));
  check("bounded-job-and-full-failure-files", wf.includes("timeout-minutes: 20") &&
      wf.includes('>"$TASK_SCOPE/source.stdout" 2>"$TASK_SCOPE/source.stderr"') &&
      wf.includes('>"$TASK_SCOPE/source.exit"') && wf.includes('exit "$source_exit"') &&
      wf.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"));
  check("no-job-env-runner-reference", !wf.includes("runner.temp") &&
      wf.includes('printf \'TASK_SCOPE=%s\\n\' "$task_scope" >> "$GITHUB_ENV"'));
  check("no-overlarge-inline-run", wf.split("        run: |\n").slice(1)
      .every(r=>r.split("\n      - name:")[0].length<=21000));
  check("no-native-in-source-workflow", !wf.includes("run_native.py\"") &&
      !wf.includes("--binary ") && wf.includes("contents: read"));
  check("qualification-remains-bounded", I.native_execution_performed===false &&
      I.full_PyTorch_qualification===false && input.actual_CPython_pending===true &&
      input.native_pending===true && D.native_run==="PENDING_ACTUAL_PINNED_HIA_IMAGE");
  return {schema:"heptatorch.tensor-truth-value.complete-hosted-review.v1",
    status:"PASS_HOSTED_WHOLE_METHOD_FILES_AND_FIXED_CASE_RELATIONS_ONLY",
    checks:checks.length,complete_checks:checks,whole_unique_bodies:seen.size,
    whole_unique_bytes:[...seen.values()].reduce((n,v)=>n+v.identity.bytes,0),
    complete_operational:input.operational,case_population:{cases:79,returns,errors,truth_operations:395,dtypes:dtypeCount},
    whole_method_forward_inverse:true,original_thirteen_siblings_unchanged:true,
    primary_source_bound:true,actual_CPython_execution:false,actual_HIA_execution:false,
    full_PyTorch_qualification:false};
}