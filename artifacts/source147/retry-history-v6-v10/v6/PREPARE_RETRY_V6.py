import ast,copy,hashlib,json,pathlib,types
ROOT=pathlib.Path(__file__).resolve().parent
TMP=pathlib.Path('/tmp/heptatorch-source147-query-context-repair-v6')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
def defs(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n).encode()for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 old=(ROOT/'inputs/MATERIALIZE_SOURCE147.original.py').read_bytes();raw=old;edits=[]
 def change(a,b):
  nonlocal raw
  a,b=a.encode(),b.encode();assert raw.count(a)==1
  at=raw.index(a);after=raw[:at]+b+raw[at+len(a):]
  edits.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(after)));raw=after
 for field,suffix in [('STAGE','controls'),('INPUTROOT','inputs'),('AUDIT','materialization'),('PROPOSAL','proposal'),('ACTUAL','actual')]:
  change(field+'=H+"/r56-current110-source147-'+suffix+'-v1"',field+'=H+"/r56-current110-source147-'+suffix+'-v6"')
 addition=(ROOT/'DERIVE_RETRY_ADDITION.py').read_text()
 change('def main():',addition+'\ndef main():')
 change('values=decode_bundle(parts,q);del parts;gc.collect()',
        'values=decode_bundle(parts,q);values,retry_review=derive_source147_retry(values,q);need(pin(enc(retry_review))==q["retry_derivation"],"entire deterministic retry derivation");del parts;gc.collect()')
 change('spec,review=preflight(values,q)','spec,review=preflight(values,q);review["retry_derivation"]=q["retry_derivation"]')
 change('  query=parse(bind(spec["query_materialization_report"]))','  verify_previous_source147_failure(bind,spec)\n  verify_current_entity_observation(bind,spec,inputs)\n  query=parse(bind(spec["query_materialization_report"]))')
 ast.parse(raw);compile(raw,'MATERIALIZE_SOURCE147.v6.py','exec')
 before_defs,after_defs=defs(old),defs(raw)
 unchanged=[n for n in before_defs if n!='main']
 assert all(before_defs[n]==after_defs[n]for n in unchanged)
 proof=dict(schema='heptatorch.current110.source147.materializer-whole-inverse.v6',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,unchanged_complete_definitions=unchanged,original_RESOURCE_unchanged=True)
 ns=types.ModuleType('retry');ns.__file__=H+'/r56-current110-source147-v6.MATERIALIZE.py';exec(compile(raw,ns.__file__,'exec'),ns.__dict__)
 assert ns.replay_inverse(proof)==(old,raw)
 values={p.relative_to(TMP/'original-values').as_posix():p.read_bytes()for p in(TMP/'original-values').rglob('*')if p.is_file()}
 q=json.loads((ROOT/'inputs/MATERIALIZATION_REQUEST.original.json').read_bytes());q['predecessor_spec']=dict(q['spec'])
 after,derivation=ns.derive_source147_retry(values,q)
 q['controller']=dict(path=ns.__file__,**pin(raw));q['spec']=pin(after['metadata/INSTALL_SPEC.json']);q['retry_derivation']=pin(ns.enc(derivation))
 spec,review=ns.preflight(after,q)
 out=ROOT/'prepared';out.mkdir(exist_ok=True)
 for name,b in {'MATERIALIZE_SOURCE147.v6.py':raw,'MATERIALIZATION_REQUEST.v6.json':ns.enc(q),'MATERIALIZER_WHOLE_INVERSE.json':ns.enc(proof),'DERIVATION.json':ns.enc(derivation),'PREFLIGHT_REVIEW.json':ns.enc(review),'SOURCE_EXECUTION_ARGS.json':after['metadata/SOURCE_EXECUTION_ARGS.json']}.items():(out/name).write_bytes(b)
 request_inverse=dict(schema='heptatorch.current110.source147.materializer-request-delta.v6',before=dict(pin((ROOT/'inputs/MATERIALIZATION_REQUEST.original.json').read_bytes()),whole_utf8=(ROOT/'inputs/MATERIALIZATION_REQUEST.original.json').read_text()),after=dict(pin(ns.enc(q)),whole_utf8=ns.enc(q).decode()),changed_fields=['controller','spec'],added_fields=['predecessor_spec','retry_derivation'],all_original_bundle_parts_and88_members_unchanged=True)
 (out/'MATERIALIZATION_REQUEST_WHOLE_ENDPOINTS.json').write_bytes(ns.enc(request_inverse))
 target=TMP/'derived-values';target.mkdir(exist_ok=True)
 for name,b in after.items():
  p=target/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 qpath=H+'/r56-current110-source147-v6.MATERIALIZATION_REQUEST.json'
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',ns.__file__,'--request',qpath,'--request-sha256',pin(ns.enc(q))['sha256']],cwd=H,env={'PYTHONHASHSEED':'0'},idempotency_key='heptatorch-r56-current110-source147-materialize-query-context-retry-v6',memory_max_bytes=268435456,nice=19,timeout_seconds=35)
 (out/'MATERIALIZATION_LAUNCH.json').write_bytes(ns.enc(launch))
 (out/'EXACT_CONTROL_DELIVERY.json').write_bytes(ns.enc({'schema':'heptatorch.current110.source147.retry-control-delivery.v6','files':[dict(path=ns.__file__,**pin(raw),utf8=raw.decode()),dict(path=qpath,**pin(ns.enc(q)),utf8=ns.enc(q).decode())]}))
 print(json.dumps({'controller':pin(raw),'request':pin(ns.enc(q)),'proof':pin(ns.enc(derivation)),'fixed':len(spec['fixed_inputs']),'closed':len(spec['closed_directories']),'stage':derivation['stage'],'unchanged_helpers':len(unchanged)},sort_keys=True))
if __name__=='__main__':main()
