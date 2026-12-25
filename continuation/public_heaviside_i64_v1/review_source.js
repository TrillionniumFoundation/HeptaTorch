(async function reviewPublicHeavisideCore(read, identity) {
  const checks = [];
  const whole = new Map();
  const same = (a,b) => {
    if (typeof a !== typeof b || Array.isArray(a) !== Array.isArray(b)) return false;
    if (a === null || b === null || typeof a !== "object") return a === b;
    if (Array.isArray(a)) return a.length === b.length && a.every((x,i)=>same(x,b[i]));
    return Object.keys(a).length === Object.keys(b).length &&
      Object.keys(a).every(k => Object.prototype.hasOwnProperty.call(b,k) && same(a[k],b[k]));
  };
  function need(ok, name) { if (!ok) throw Error(name); checks.push(name); }
  async function get(p) {
    const raw = await read(p), actual = identity(raw);
    need(same(actual, {blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256}), "whole "+p.path);
    whole.set(p.path,{...p});
    return raw;
  }
  const inputPin = {"path":"continuation/public_heaviside_i64_v1/input.json","blob_sha":"ef10c603fd1d9c591a57ebfe399744cbe03852cf","bytes":26011,"sha256":"34f60377fecf1fc95b1f42a9e5ed5943582d50534c0b43bb8ecb3fe84b32a503"};
  const I = JSON.parse(await get(inputPin));
  need(I.schema === "heptatorch.public-heaviside-i64.input.v1", "fixed schema");
  const paths=I.files.map(p=>p.path);
  need(paths.length === 29 && same(paths,[...new Set(paths)].sort()), "29 exact ordered dependencies");
  need(I.file_count === 29 && I.python_count === 22 &&
    I.files.filter(p=>p.path.endsWith(".py")).length === 22 &&
    I.full_file_bytes === 1849091 && I.files.reduce((s,p)=>s+p.bytes,0)===1849091, "exact complete census");
  const bodies={}; for (const p of I.files) bodies[p.path]=await get(p);
  const D=JSON.parse(bodies[I.fixed.delta.path]), K=JSON.parse(bodies[I.fixed.contract.path]);
  for(const key of ["before_client14","after_client14","before_sources","after_sources"])
    need(same(D[key],I[key]),"complete delta/input "+key);
  const B={}, A={};for(const [name,p] of Object.entries(I.before_sources)) B[name]=bodies[p.path];
  for(const [name,p] of Object.entries(I.after_sources)) A[name]=bodies[p.path];
  need(Object.keys(B).length===14&&same(Object.keys(B).sort(),Object.keys(A).sort()),"complete14 names");
  for(const name of Object.keys(B)) {
    need(same(identity(B[name]),I.before_client14[name]),"complete before "+name);
    need(same(identity(A[name]),I.after_client14[name]),"complete after "+name);
  }
  need(D.routes.length===3,"three routes");
  for(const r of D.routes) {
    need(same(r.before,I.before_sources[r.path])&&same(r.after,I.after_sources[r.path]),"route endpoint "+r.path);
    let forward=B[r.path];
    for(const edit of r.replacements) {
      need(edit.count===1&&edit.before.length>0&&edit.after.length>0&&edit.before!==edit.after,
        "nonempty one literal "+r.path);
      need(forward.split(edit.before).length-1===1 && !forward.includes(edit.after),"unique forward "+r.path);
      forward=forward.replace(edit.before,edit.after);
    }
    need(forward===A[r.path],"whole forward "+r.path);
    let inverse=A[r.path];
    for(const edit of [...r.replacements].reverse()) {
      need(inverse.split(edit.after).length-1===1,"unique inverse "+r.path);
      inverse=inverse.replace(edit.after,edit.before);
    }
    need(inverse===B[r.path],"whole inverse "+r.path);
  }
  const changed=Object.keys(B).filter(p=>B[p]!==A[p]).sort(), unchanged=Object.keys(B).filter(p=>B[p]===A[p]).sort();
  need(same(changed,D.changed_files)&&changed.length===3,"only three changed files");
  need(same(unchanged,D.unchanged_files)&&unchanged.length===11,"eleven complete unchanged files");
  need(Object.values(B).reduce((s,r)=>s+identity(r).bytes,0)===285643 &&
    Object.values(A).reduce((s,r)=>s+identity(r).bytes,0)===286432 &&
    D.added_bytes===789,"whole client byte totals");
  need(B["heptatorch/_tensor.py"].includes(K.unchanged_i64_binary_body) &&
    A["heptatorch/_tensor.py"].includes(K.unchanged_i64_binary_body), "whole original I64 binary method");
  need(A["heptatorch/_functional_binary.py"].includes('if not isinstance(input, Tensor):\n        raise TypeError("heaviside(): input must be a Tensor")') &&
    A["heptatorch/_functional_binary.py"].includes('if not isinstance(values, Tensor):\n        raise TypeError("heaviside(): values must be a Tensor")') &&
    A["heptatorch/_functional_binary.py"].includes("return input._i64_binary(150, 7, values)"),"exact typed native delegation");
  need(K.upstream.commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457" &&
    K.upstream.complete_files.length===5 &&
    same(K.upstream.complete_files.map(p=>p.carrier),I.official_sources),"five complete fixed official sources");
  for(const row of K.complete_upstream_function_bodies) {
    need(same(identity(row.body),{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"complete official function "+row.name);
    need(I.official_sources.some(p=>bodies[p.path].includes(row.body.trimEnd())),"official complete body belongs to source "+row.name);
  }
  need(K.reference_versions.complete_source_equivalence_claimed===false,"source/wheel version distinction");
  for(const role of ["command","combine"])
    need(same(K.HIA[role],I.fixed["hia_"+role]),"complete HIA proof "+role);
  const program=bodies[I.programs.apply.path], controls=bodies[I.programs.controls.path];
  need(program.includes('controls = C.run(types.SimpleNamespace(need=need), L, before, after, client_root)'),
    "library-safe SOURCE API");
  need(program.includes('raw == encode(expected)') && program.includes('fresh = Custody()') &&
    program.includes('complete independent stopped SOURCE readback'),"full fresh run/read path");
  need(program.includes('compile(body, str(root / row["path"]), "exec", dont_inherit=True, optimize=0)'),
    "whole fixed Python compilation before module loading");
  need(controls.includes('len(observations) == 19') &&
    controls.includes('native.calls == metadata_calls + [operation]') &&
    controls.includes('len(encoded) == 96') &&
    controls.includes('error is original_error and error.status == 2'),"complete finite call-boundary population");
  need(I.qualification.actual_Torch===false&&I.qualification.actual_HIA===false&&
    I.qualification.native_numeric_qualification===false&&I.qualification.full_PyTorch_qualification===false&&
    I.qualification.default_main800_changed===false&&I.qualification.optional_profile_baseline14_changed===false,
    "explicit source-only and independent baseline boundaries");
  return {schema:"heptatorch.public-heaviside-i64.hosted-review.v1",
    status:"PASS_COMPLETE_SOURCE_DERIVATION_STATIC_ONLY", checks, check_count:checks.length,
    input:inputPin, complete_files:[...whole.values()], whole_count:whole.size,
    whole_bytes:[...whole.values()].reduce((s,p)=>s+p.bytes,0),
    changed_files:changed,unchanged_files:unchanged,
    source_controls_planned:19,actual_CPython:false,actual_Torch:false,actual_HIA:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false};
})