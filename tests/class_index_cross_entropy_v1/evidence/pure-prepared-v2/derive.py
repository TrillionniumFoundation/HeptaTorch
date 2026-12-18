from pathlib import Path
import ast,copy,hashlib,json
ROOT=Path('/tmp/heptatorch-class-index-ce-v3');OLD=ROOT/'pure-v1';NEW=ROOT/'pure-v2'
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,raw):
 if not isinstance(raw,str):raw=json.dumps(raw,sort_keys=True,indent=2)+'\n'
 (NEW/name).write_text(raw)
def derive(name,basis,rules,inverse_name):
 old=(OLD/name).read_text();new=old;edits=[]
 for before,after,count in rules:
  assert new.count(before)==count,(name,before[:120],new.count(before),count)
  new=new.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 back=new
 for e in edits[::-1]:
  assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
 assert back==old
 save(basis,old);save(name,new);save(inverse_name,dict(schema='heptatorch.class-index-ce.pure-environment-schema-whole-inverse.v2',original=pin(old),derived=pin(new),edits=edits,whole_original_inverse=True,original_numeric_population_and_comparators_unchanged=True))
helper='''def original_environment_predicates(provenance,original_raw,need,pin):
    need(pin(original_raw)==dict(bytes=7112,sha256="c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"),"entire original fixed environment observer")
    values=[]
    for node in ast.walk(ast.parse(original_raw)):
        if isinstance(node,ast.keyword) and node.arg=="mathematical_cases":values.append(ast.literal_eval(node.value))
        if isinstance(node,ast.Dict):
            for key,value in zip(node.keys,node.values):
                if isinstance(key,ast.Constant) and key.value=="mathematical_cases":values.append(ast.literal_eval(value))
    need(len(values)==1 and type(values[0]) is int and values[0]==0,"original environment observer explicitly declares zero mathematical cases")
    need(type(provenance["mathematical_cases"]) is int and provenance["mathematical_cases"]==values[0],"original eleven environment predicates remain separate from the complete203 numerical reference")
    oracle=provenance["oracle_provenance"]
    names={"direct_url_archive_sha256_matches","direct_url_matches","distribution_version_matches","git_matches_oracle_build_pin","pip_report_archive_sha256_matches","pip_report_requested","pip_report_url_matches","pip_report_version_matches","platform_matches","python_matches","version_backend_matches"}
    need(oracle["status"]=="PASS" and oracle["metadata_error"] is None and set(oracle["checks"])==names and len(names)==11 and all(value is True for value in oracle["checks"].values()),"all eleven complete unchanged original fixed provenance predicates")
    need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and provenance["Torch_executed"] is True and provenance["HeptaTorch_native_executed"] is False and provenance["all_complete_source_inputs_unchanged"] is True,"complete original environment proof execution and input scope")
    return dict(original_environment_mathematical_cases=0,complete_original_eleven_predicate_names=sorted(names),all_original_predicates=True)
'''
derive('fixed_reference_admission.py','basis-fixed-reference-admission-v1.py',[
 ('def admit(C,bind,pin,need):\n',helper+'def admit(C,bind,pin,need):\n',1),
 ('    need(provenance["oracle_provenance"] and provenance["mathematical_cases"],"complete original predicate proof is retained")\n','    original_environment_predicates(provenance,bind(package/"observe.py",dict(bytes=7112,sha256="c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"),0o644),need,pin)\n',1)
], 'fixed-reference-inverse-v2.json')
inverse='''def inverse(old,new,rule,count):
    need(pin(old)==rule["original"] and pin(new)==rule["derived"] and len(rule["edits"])==count and rule["whole_original_inverse"] is True,"complete pure schema-reader inverse pins")
    forward=old.decode()
    for e in rule["edits"]:
        need(forward.count(e["before"])==e["count"],"whole pure schema forward cardinality");forward=forward.replace(e["before"],e["after"])
    back=new.decode()
    for e in reversed(rule["edits"]):
        need(back.count(e["after"])==e["count"],"whole pure schema inverse cardinality");back=back.replace(e["after"],e["before"])
    need(forward.encode()==new and back.encode()==old,"every original pure source byte restored")
'''
checks='''    inverse(files['basis-fixed-reference-admission-v1.py'],files['fixed_reference_admission.py'],json.loads(files['fixed-reference-inverse-v2.json']),2)
    inverse(files['basis-pure-source-check-v1.py'],files['source_check.py'],json.loads(files['pure-source-check-inverse-v2.json']),3)
    need(pin(files['basis-fixed-eleven-report.json'])==dict(bytes=17108,sha256='9b7bcb608ecc0e2316a874daa3ee0965897bd99254e36388370fc66abffe29e4'),'complete original actual eleven-predicate fixture')
    original_provenance=json.loads(files['basis-fixed-eleven-report.json'])
    sp=importlib.util.spec_from_file_location('ce_pure_original_provenance_schema',root/'fixed_reference_admission.py');schema=importlib.util.module_from_spec(sp);sp.loader.exec_module(schema)
    original_scope=schema.original_environment_predicates(original_provenance,files['basis-fixed-observe.py'],need,pin)
    need(not bool(original_provenance['oracle_provenance'] and original_provenance['mathematical_cases']),'actual prior incorrect nonzero-environment-case assumption reproduces the preserved5426 rejection')
    provenance_controls=[]
    for name in ('invented_environment_case','false_original_predicate','omitted_original_predicate'):
        damaged=json.loads(files['basis-fixed-eleven-report.json'])
        if name=='invented_environment_case':damaged['mathematical_cases']=1
        elif name=='false_original_predicate':damaged['oracle_provenance']['checks']['direct_url_matches']=False
        else:del damaged['oracle_provenance']['checks']['direct_url_matches']
        try:schema.original_environment_predicates(damaged,files['basis-fixed-observe.py'],need,pin)
        except ValueError:provenance_controls.append(dict(name=name,original_provenance_corruption_rejected=True))
        else:raise ValueError('original provenance schema corruption admitted')
'''
derive('source_check.py','basis-pure-source-check-v1.py',[
 ('def verify(root,exercise_audit=True):\n',inverse+'def verify(root,exercise_audit=True):\n',1),
 ('    audit_controls=[]\n',checks+'    audit_controls=[]\n',1),
 ("        source_inputs={n:pin(b) for n,b in files.items()},source_index=pin(index_raw),source_corruptions=controls,audit_corruptions=audit_controls,\n","        source_inputs={n:pin(b) for n,b in files.items()},source_index=pin(index_raw),source_corruptions=controls,audit_corruptions=audit_controls,\n        original_provenance_scope=original_scope,provenance_schema_controls=provenance_controls,whole_reader_inverse_preserved=True,\n",1)
], 'pure-source-check-inverse-v2.json')
files={p.name:p.read_bytes() for p in NEW.iterdir() if p.name!='source-index.json'}
assert 'basis-fixed-observe.py' in files,'original complete observer still required'
for n,b in files.items():
 if n.endswith('.py'):ast.parse(b)
save('source-index.json',dict(schema='heptatorch.class-index-ce.complete-pure-source-index.v1',files={n:pin(b) for n,b in sorted(files.items())}))
print(json.dumps(dict(files=len(files)+1,original_fixed_observe=pin(files['basis-fixed-observe.py']),reader=pin(files['fixed_reference_admission.py']),source_gate=pin(files['source_check.py']),whole_old_reader_inverse=True,whole_original_numeric_sources_unchanged=True)))
