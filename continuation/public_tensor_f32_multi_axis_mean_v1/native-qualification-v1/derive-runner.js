function createMultiAxisMeanRunner(H) {
  const checks=[];
  function need(value,label) { if (!value) throw Error(label); checks.push(label); }
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function whole(pin,raw,label) {
    const id=H.identity(raw);
    need(id.blob_sha===pin.blob_sha && id.bytes===pin.bytes && id.sha256===pin.sha256,label);
    return raw;
  }
  function blocks(raw) {
    const rows=Array.from(raw.matchAll(/^(?:def|class) ([A-Za-z0-9_]+)[(:]/gm));
    const out={};
    for(let i=0;i<rows.length;i++)out[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);
    return out;
  }
  return {run(I,readWhole) {
    checks.length=0;
    need(I.schema==="heptatorch.public-f32-multi-axis-mean.runner-derivation-input.v1","fixed input schema");
    const before=whole(I.before,readWhole(I.before),"complete original Mean100 driver");
    need(H.utf8(before).length===before.length,"fixed driver bytes use ASCII offsets");
    let after=before;
    const edits=[];
    for(let i=0;i<I.edits.length;i++) {
      const e=I.edits[i],at=e.offset_in_current_before_bytes;
      need(Number.isSafeInteger(at)&&at>=0&&at===e.offset_in_current_after_bytes,"exact sequential offset "+i);
      need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.before!==e.after,"complete distinct edit "+i);
      need(H.utf8(e.before).length===e.before.length&&H.utf8(e.after).length===e.after.length,"fixed ASCII edit "+i);
      need(after.slice(at,at+e.before.length)===e.before,"entire forward span "+i);
      after=after.slice(0,at)+e.after+after.slice(at+e.before.length);
      edits.push(e);
    }
    whole(I.expected_after,after,"complete expected new driver");
    let inverse=after;
    for(let i=edits.length-1;i>=0;i--) {
      const e=edits[i],at=e.offset_in_current_after_bytes;
      need(inverse.slice(at,at+e.after.length)===e.after,"entire inverse span "+i);
      inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);
    }
    need(inverse===before,"whole byte-for-byte inverse to original Mean100 driver");
    const old=blocks(before),current=blocks(after);
    const unchanged=[];
    for(const name of I.unchanged_functions) {
      need(typeof old[name]==="string"&&old[name]===current[name],"entire unchanged helper "+name);
      unchanged.push({name,identity:H.identity(old[name])});
    }
    need(current.verify_mean_component.split("\n").slice(1).join("\n")===old.verify_component.split("\n").slice(1).join("\n"),
         "complete original Mean100 verifier body preserved with explicit name");
    need(edits.length===39&&unchanged.length===17,"fixed finite edit and original helper populations");
    const proof={
      schema:"heptatorch.public-f32-multi-axis-mean.runner-forward-inverse.v1",
      status:"SOURCE_DERIVATION_NATIVE_AND_TORCH_PENDING",
      before:I.before,after:{path:I.after_path,...H.identity(after)},edits,
      complete_before_utf8:before,complete_after_utf8:after,
      complete_inverse:{restored_identity:H.identity(inverse),complete_before_equal:true},
      complete_unchanged_functions:unchanged,
      complete_parent_mean_verifier_body_unchanged:true,
      scope:I.scope,actual_CPython:false,actual_native:false,actual_Torch:false
    };
    return {schema:"heptatorch.public-f32-multi-axis-mean.runner-derivation-return.v1",
      after:proof.after,complete_after_utf8:after,proof,
      checks:checks.slice(),finite_checks:checks.length,
      actual_Hosted_JS:true,actual_CPython:false,actual_native:false,actual_Torch:false};
  }};
}
