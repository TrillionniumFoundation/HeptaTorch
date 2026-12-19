function reviewBool25XZFinalSourcePeer(input, identity, originalReview) {
  "use strict";
  const prior=originalReview(input.original,identity),checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const check=(x,name,detail=null)=>{if(!x)throw Error(name);checks.push({name,pass:true,detail});};
  check(prior.check_count===250&&prior.status==="SOURCE_PEER_SELECTED_COPY_IDENTITY_GATE_REQUIRED","preserve complete original250 source review and real source omission");
  const old=input.original.initial_driver,now=input.corrected_driver,es=input.complete_driver_edits;
  check(same(identity(now),{bytes:27108,sha256:"309fc2908684cad1ff70ba76a648aaab32c619fc371c668379d679c7a441bc52"}),"exact complete corrected driver");
  check(es.length===6,"six explicit source edits including adjacent separate readback additions");
  function transform(raw,reverse){
    let end=0,result="";
    for(const e of es){
      const offset=reverse?e.after_offset:e.before_offset,from=reverse?e.after:e.before,to=reverse?e.before:e.after;
      check(offset>=end&&raw.slice(offset,offset+from.length)===from,"full exact edit coordinates "+reverse+" "+offset);
      result+=raw.slice(end,offset)+to;end=offset+from.length;
    }
    return result+raw.slice(end);
  }
  check(transform(old,false)===now,"whole six-edit forward derivation");
  check(transform(now,true)===old,"whole coordinate inverse exact original");
  let inverse=now;
  for(const e of [...es].reverse()){
    check(e.after!==""&&inverse.split(e.after).length===2,"one exact complete changed block for text inverse");
    inverse=inverse.replace(e.after,e.before);
  }
  check(inverse===old,"independent complete text inverse");
  const defs=raw=>{const m=[...raw.matchAll(/^def ([a-z_]+)\(/gm)],out={};for(let i=0;i<m.length;i++)out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);return out;};
  const a=defs(old),b=defs(now);
  check(same(Object.keys(a),Object.keys(b)),"complete public/private Python function roster unchanged");
  for(const name of Object.keys(a))if(!["archive","export"].includes(name))
    check(a[name]===b[name],"whole original function unchanged "+name,identity(a[name]));
  const predicates=[
    'tar_before=tar_path.stat()',
    'not tar_path.is_symlink() and stat.S_ISREG(tar_before.st_mode) and tar_before.st_nlink==1',
    'saved,physical=stable(output/"selected"/name,rows[name]["identity"])',
    'identity(saved)==tar["selected_original_rows"][name]["identity"]',
    'current_transport_physical={k:str(v) for k,v in physical.items()}',
    'dump(output/"complete-selected-file-readback.json",selected_readback)',
    'while block:=source.read(1<<20):',
    'tar_count<=xz["expanded"]["bytes"]',
    'tar_hash.update(block)',
    'dict(bytes=tar_count,sha256=tar_hash.hexdigest())==xz["expanded"]',
    'all(getattr(tar_before,k)==getattr(tar_path.stat(),k) for k in FIELDS)',
    '"complete-original-source-binding.json","complete-selected-file-readback.json","complete-official-custody.json"]',
    'selected_readback=parse(stable(output/"complete-selected-file-readback.json")[0])',
    'set(selected_readback)==set(selected)',
    'original=selected_readback[name[len("selected/"):]]',
    'raw,physical=stable(output/name,original["identity"])',
    '{k:str(v) for k,v in physical.items()}==original["current_transport_physical"]',
    'expected=contract["manifest"] if name=="complete-original-manifest.json" else (',
    'contract["checksums"] if name=="original-checksums.json" else None)',
    'raw,physical=stable(output/name,expected)'
  ];
  for(const x of predicates)check(now.includes(x),"new complete custody predicate "+x);
  check(now.indexOf('tar_before=tar_path.stat()')<now.indexOf('tar=X.consume_tar(')
    &&now.indexOf('tar=X.consume_tar(')<now.indexOf('tar_hash,tar_count=')
    &&now.indexOf('tar_hash,tar_count=')<now.indexOf('whole materialized decoded TAR reread matches exact XZ bytes'),
    "same physical TAR spans consume and complete streaming readback");
  check(b.export.indexOf('stable(output/name,original["identity"])')<b.export.indexOf('records.append(')
    &&b.export.indexOf('need(total+len(inventory_raw)')<b.export.indexOf('for row in initial:'),
    "selected expected identity gate before plan and whole bounded plan before any payload emission");
  const finding={...prior.findings[0],resolved_by_this_review:true,resolution:"Exact driver v2 selected stable(expected manifest) plus TAR identity equality and export same physical/identity readback; full materialized TAR also rehashed",corrected_driver:identity(now)};
  return {
    schema:"heptatorch.bool25-xz-pax-final-independent-source-peer.v1",
    status:"PASS_LIMITED_COMPLETE_SOURCE_AND_DRIVER_INTERFACES_ONLY",
    base_review:prior,complete_corrected_driver_identity:identity(now),
    complete_six_source_edits:es,revision_checks:checks,
    revision_check_count:checks.length,check_count:prior.check_count+checks.length,
    findings:[finding],remaining_confirmed_source_blockers:[],
    manual_verdict:"Single XZ/PAX core, exact54 to47 original stage binding, whole selected native/Owner/transport/reference export and corrected persisted-byte custody are source-consistent. Actual CPython/parser controls/archive receipt remain pending.",
    parser_controls_defined:{positive:2,rejection:14,executed:false},
    Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,
    original_artifact_received:false,production_changed_by_peer:false,qualification:"HOLD"
  };
}
