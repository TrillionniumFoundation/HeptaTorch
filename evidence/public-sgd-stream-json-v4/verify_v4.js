function verifyPublicStateStreamV4(bundle,h){
  const need=(x,m)=>{if(!x)throw Error(m)};
  const pin=t=>{const b=h.utf8(t);return {bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}};
  const pick=r=>({bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1});
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const parent=JSON.parse(bundle.parent_review_text);
  const pack=JSON.parse(bundle.source_pack_text);
  const old=Object.fromEntries(parent.files.map(r=>[r.path,r]));
  const current=Object.fromEntries(pack.files.map(r=>[r.path,r]));
  need(parent.files.length===57&&pack.files.length===57,"all 57 sources");
  const changed=["stream_inputs.py","run_one_bounded.py","check_streaming_original.py"];
  need(eq(pack.changed_paths,changed)&&pack.changes.length===3,"exact three changed sources");
  for(const r of parent.files)need(eq(pin(r.text),pick(r)),"parent whole "+r.path);
  for(const r of pack.files)need(eq(pin(r.text),pick(r)),"new whole "+r.path);
  const oldSHA=old["stream_inputs.py"].sha256,newSHA=current["stream_inputs.py"].sha256;
  need(oldSHA==="22d4b2cdd39e02df52edd6e194db1c992bff0112122180cf1d52e9820647d078","original reader");
  need(newSHA==="c2f734bd07d9d4f7eb0b55cab2e40500f9ce87fcd3ad4ee1208e5cb30a1d0b95","new reader");
  const inserts=[
    ["                    cursor.take(',')\n                cursor.take(']')",
     "                    cursor.take(',')\n                    need(cursor.peek() != ']', 'no trailing comma in original structural array')\n                cursor.take(']')"],
    ["            cursor.take(',')\n        cursor.take('}')",
     "            cursor.take(',')\n            need(cursor.peek() != '}', 'no trailing comma in original observation object')\n        cursor.take('}')"]];
  function replace(t,a,b){need(t.split(a).length===2,"unique edit");return t.replace(a,b);}
  let t=old["stream_inputs.py"].text;
  for(const[a,b]of inserts)t=replace(t,a,b);
  need(t===current["stream_inputs.py"].text,"two guards only");
  for(const[a,b]of [...inserts].reverse())t=replace(t,b,a);
  need(t===old["stream_inputs.py"].text,"whole reader inverse");
  for(const path of changed.slice(1)){
    need(replace(old[path].text,oldSHA,newSHA)===current[path].text,"one hash update "+path);
    need(replace(current[path].text,newSHA,oldSHA)===old[path].text,"whole hash inverse "+path);
  }
  const same=Object.keys(old).filter(p=>!changed.includes(p));
  need(same.length===54&&same.every(p=>old[p].text===current[p].text),"54 sources unchanged");
  for(const c of pack.changes){
    need(c.before.text===old[c.path].text&&c.after.text===current[c.path].text,"whole endpoints");
    let a=c.before.text;for(const e of c.edits)a=replace(a,e.before,e.after);
    need(a===c.after.text,"whole forward");
    for(const e of [...c.edits].reverse())a=replace(a,e.after,e.before);
    need(a===c.before.text,"whole reverse");
  }
  const g=JSON.parse(bundle.grammar_result_text);
  need(g.status==="PASS_TWO_ORIGINAL_MALFORMED_REJECTED_AND_ALL_VALID_BYTES_EQUAL","actual grammar result");
  need(g.original_failures_preserved.length===2,"two original malformed fixtures");
  for(const r of g.original_failures_preserved){
    need(r.parent_accepted===true&&r.strict_json_rejected===true&&r.candidate_error.type==="AssertionError","old accept/new reject");
    need(eq(pin(r.raw_utf8),r.identity),"whole original negative fixture");
  }
  need(g.valid_fixture.identity.bytes===280547&&g.valid_fixture.identity.sha256==="6d393d39295d1b88bc0bd7a8fbebc76b9d6f8d5865d7a841233d50f60280d428","same legal fixture");
  need(eq(pin(bundle.valid_fixture_text),g.valid_fixture.identity),"complete legal bytes");
  need(g.valid_fixture.parent_candidate_values_equal&&g.valid_fixture.whole_encoded_bytes_equal&&g.valid_fixture.disk_encoded_bytes_equal,"complete legal equality");
  need(g.frozen_STREAM_hash===newSHA&&g.original_full_validator_hash===newSHA,"both explicit frozen hashes");
  need(g.native_executed===false&&g.Torch_imported===false&&g.UNKNOWN_replayed===false,"no product");
  const w=JSON.parse(bundle.whole_result_text),oldw=JSON.parse(bundle.original_validation_text);
  for(const k of["original","lazy","disk","complete_structural_rows","original_frames","original_whole_Owner","compressed_journal"])
    need(eq(w[k],oldw[k]),"unchanged actual original observation "+k);
  need(w.original.bytes===54764065&&w.original.sha256==="ffc55425f4c84f5e4336d24bbbf7affa4911ca185b5a5d90c01ee987abe1f85a","same full fixed original body");
  need(w.complete_structural_rows===6096&&w.original_frames===6096&&w.original_whole_Owner===12914,"full original populations");
  need(w.sources["stream_inputs.py"].sha256===newSHA&&w.native_executed===false&&w.Torch_executed===false&&w.all_predicates_unchanged===true,"actual source-only whole original");
  for(const name of["stream_rows.py","stream_capture.py"])need(eq(w.sources[name],oldw.sources[name]),"unchanged stream helper "+name);
  need(bundle.grammar_actual.sdk.exit_code===0&&bundle.whole_terminal.sdk.exit_code===0,"both actual exit0");
  need(eq(JSON.parse(bundle.whole_terminal.sdk.output),w),"whole stdout/body JSON equality");
  const stdout=JSON.parse(bundle.grammar_actual.sdk.output);
  need(eq(stdout.result,pin(bundle.grammar_result_text))&&stdout.malformed_cases===2&&stdout.valid_bytes===280547,"grammar original stdout binds result");
  return {schema:"heptatorch.public-new-state-five.stream-v4.closed-source-verification",
    status:"PASS_TWO_GUARDS_TWO_FROZEN_HASH_UPDATES_AND_ALL_FIXED_ORIGINAL_BYTES",
    source_files:57,source_bytes:pack.files.reduce((n,r)=>n+r.bytes,0),changed,unchanged_sources:54,
    whole_module_inverses:3,reader_insertions:2,hash_updates:2,
    legal_fixture:pin(bundle.valid_fixture_text),fixed_original:w.original,
    structural_rows:w.complete_structural_rows,frames:w.original_frames,Owner_rows:w.original_whole_Owner,
    same_compressed_journal:w.compressed_journal,
    grammar_result:pin(bundle.grammar_result_text),whole_result:pin(bundle.whole_result_text),
    reference_lifecycle_schema_changed:false,default_consumer_changed:false,
    native_executed:false,Torch_executed:false,UNKNOWN_replayed:false,qualification:false};
}