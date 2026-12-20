#!/usr/bin/env python3
"""Admit an explicitly restored current Half2 source tree through the original mathematical reader."""
import ast,base64,gzip,hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('/run/heptatorch-optimizer-typedrelu776-successor-v3/package-v1')
C=pathlib.Path('/run/heptatorch-optimizer-typedrelu776-custody-rebind-v1/package')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def defs(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def recipe(old,new,edits,schema):
    forward=old;reverse=new
    for e in edits:
        a,b=e['before'].encode(),e['after'].encode();need(forward.count(a)==e['count'],'exact forward anchor');forward=forward.replace(a,b,e['count'])
    for e in reversed(edits):
        a,b=e['before'].encode(),e['after'].encode();need(reverse.count(b)==e['count'],'exact reverse anchor');reverse=reverse.replace(b,a,e['count'])
    need(forward==new and reverse==old,'whole two-way inverse')
    a,b=defs(old),defs(new)
    return dict(schema=schema,original=pin(old),derived=pin(new),edits=edits,changed_functions=[k for k in a if a[k]!=b.get(k)],
        new_functions=sorted(set(b)-set(a)),removed_functions=sorted(set(a)-set(b)),whole_file_inverse_exact=True)
def main():
    old={p.relative_to(B).as_posix():p.read_bytes()for p in B.rglob('*')if p.is_file()};files=dict(old)
    lock=json.loads(old['source-lock.json'])
    need(len(files)==86 and set(files)=={r['path']for r in lock['files']}|{'source-lock.json'},'whole frozen86')
    for row in lock['files']:need(pin(files[row['path']])=={k:row[k]for k in('bytes','sha256')},'each previous complete source')
    for n in('successors.py','helper-inverse.json','check_source.py'):
        files['basis-previous-source-v3/'+n]=old[n]
    custody={p.relative_to(C).as_posix():p.read_bytes()for p in C.rglob('*')if p.is_file()}
    need(len(custody)==11 and pin(custody['source-lock.json'])==dict(bytes=1810,sha256='7905ff525e714c8692939978bb5a4befcc6daf31f3ddd21483ee08cda41be041'),'whole fixed current binding11')
    for n,b in custody.items():files['basis-current-half2-custody/'+n]=b
    actual=(R/'half2-actual-restoration-report.json').read_bytes()
    need(pin(actual)==dict(bytes=4167,sha256='03a168d288bc95234dd47c692a06a555e840c6214de939d4f1eb5ca8752dab5a'),'whole actual original restoration report')
    files['half2-actual-restoration-report.json']=actual
    current=old['successors.py'];edits=[]
    def edit(before,after,label):
        nonlocal current
        a,b=before.encode(),after.encode();need(current.count(a)==1,'one helper edit '+label);current=current.replace(a,b,1)
        edits.append(dict(before=before,after=after,label=label,count=1))
    edit('FACTORY=Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate")',
         'FACTORY=Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/actual-v1/candidate")\n'
         'CURRENT_HALF2_BINDING=Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/package")',
         'explicit independently restored current source root')
    anchor='    lineage=module(HERE/"lineage.py","typedrelu776_actual_selected_lineage",inputs)\n'
    extra='''    binding_lock_raw=inputs.bind(CURRENT_HALF2_BINDING/"source-lock.json",
        "7905ff525e714c8692939978bb5a4befcc6daf31f3ddd21483ee08cda41be041")
    require(binding_lock_raw==inputs.bind(HERE/"basis-current-half2-custody/source-lock.json"),"whole current Half2 binding lock")
    binding_lock=json.loads(binding_lock_raw)
    for row in binding_lock["files"]:
        path=CURRENT_HALF2_BINDING/row["path"]
        value=inputs.bind(path,row["sha256"])
        require(len(value)==row["bytes"]and stat.S_IMODE(path.stat().st_mode)==row["mode"]==0o644 and
                value==inputs.bind(HERE/"basis-current-half2-custody"/row["path"]),"all current binding source bytes and modes")
    binding_gate=module(CURRENT_HALF2_BINDING/"source_check.py","typedrelu776_current_half2_binding_gate",inputs,
        "16e724f9db5bb08f0b54bf45ade14a951a678613f34bc2696f2a001205257c1d").verify()
    restoration_raw=inputs.bind(FACTORY.parent/"report.json","03a168d288bc95234dd47c692a06a555e840c6214de939d4f1eb5ca8752dab5a")
    require(restoration_raw==inputs.bind(HERE/"half2-actual-restoration-report.json"),"whole actual current physical restoration report")
    restoration=json.loads(restoration_raw)
    require(restoration["status"]=="PASS_COMPLETE_ORIGINAL_HALF2_REFERENCE_CURRENT_PHYSICAL_RESTORATION"and
        restoration["original_population"]==18867 and restoration["restored_from_exact_donor"]==161 and
        restoration["immutable_wheel_members"]==12567 and restoration["original_eleven_predicates"]is True and
        restoration["original_candidate_modified"]is restoration["donor_modified"]is restoration["old_physical_identity_reused"]is
        restoration["Torch_executed"]is restoration["native_executed"]is restoration["reference_resampled"]is False,
        "explicit current physical evidence does not replace the historical process or numerical reference")
    for name,key in (("reference-admission.json","full_current_reference_admission"),("copy-index.json","copy_index")):
        value=inputs.bind(FACTORY.parent/name,restoration[key]["sha256"])
        require(len(value)==restoration[key]["bytes"],"every complete actual restoration record")
    current_half2=dict(report=restoration,source_gate=binding_gate,
        original_reference_is_revalidated_by_unchanged_custody=True,original_math_reference_resampled=False)
'''
    edit(anchor,extra+anchor,'complete current source inverse and actual restoration evidence mandatory on every admission')
    edit('factory_inverse=factoryproof,helper_inverse=selfproof,actual_selected_lineage=ancestry)',
         'factory_inverse=factoryproof,helper_inverse=selfproof,actual_selected_lineage=ancestry,current_half2_custody=current_half2)',
         'preserve full independent current binding evidence')
    edit('        reader=module(FACTORY/"tests/original35_half_grad_factory_control/reader.py","typedrelu776_original_half_factory_reader",inputs,\n'
         '                      "7cc88bde51670e704c364fd08910471fc1dc4de96fb39380d97310b53dd2d0cb")',
         '        reader=module(CURRENT_HALF2_BINDING/"reader.py","typedrelu776_original_half_factory_reader",inputs,\n'
         '                      "4cbd02ce52a18d17710cf4ec39eb85478ee283f0268513adade250129c5ff6b0")',
         'whole original reader with only explicit source-path bijection')
    files['successors.py']=current
    files['current-custody-binding-inverse.json']=enc(recipe(old['successors.py'],current,edits,'heptatorch.typedrelu776.current-half2-binding.whole-inverse.v1'))
    previous=json.loads(old['helper-inverse.json'])
    previous['edits']+=edits
    files['helper-inverse.json']=enc(recipe(old['basis/basis-wide405/successors.py'],current,previous['edits'],previous['schema']))
    root_previous=json.loads(old['reference-root-inverse.json'])
    root_previous['edits']+=edits
    files['reference-root-inverse.json']=enc(recipe(old['basis-failed-source-v2/successors.py'],current,root_previous['edits'],root_previous['schema']))
    anchor='    lineage=literal_module("actual_typedrelu_lineage",files["lineage.py"])\n'
    extra='''    recipes["current_half2_binding"]=replay(files["basis-previous-source-v3/successors.py"],
        files["successors.py"],json.loads(files["current-custody-binding-inverse.json"]))
    recipes["previous_current_source_checker"]=replay(files["basis-previous-source-v3/check_source.py"],
        files["check_source.py"],json.loads(files["current-custody-source-check-inverse.json"]))
    recipes["current_half2_reader"]=replay(files["basis-current-half2-custody/basis-reader.py"],
        files["basis-current-half2-custody/reader.py"],json.loads(files["basis-current-half2-custody/reader-inverse.json"]))
    custody_lock=json.loads(files["basis-current-half2-custody/source-lock.json"])
    need(len(custody_lock["files"])==10,"whole current binding11 closure")
    for row in custody_lock["files"]:
        need(pin(files["basis-current-half2-custody/"+row["path"]])=={k:row[k]for k in("bytes","sha256")},
             "every frozen current binding source")
    need(pin(files["half2-actual-restoration-report.json"])==dict(bytes=4167,
        sha256="03a168d288bc95234dd47c692a06a555e840c6214de939d4f1eb5ca8752dab5a"),
        "complete actual restored population record")
'''
    previous_checker=old['check_source.py'];need(previous_checker.count(anchor.encode())==1,'one new gate site')
    new_checker=previous_checker.replace(anchor.encode(),(extra+anchor).encode(),1);files['check_source.py']=new_checker
    gate_edits=[dict(before=anchor,after=extra+anchor,count=1,label='full previous gate plus complete current reader inverse')]
    files['current-custody-source-check-inverse.json']=enc(recipe(previous_checker,new_checker,gate_edits,'heptatorch.typedrelu776.current-custody-source-gate.whole-inverse.v1'))
    gate_previous=json.loads(old['source-check-inverse.json'])
    gate_previous['edits']+=gate_edits
    files['source-check-inverse.json']=enc(recipe(old['basis-failed-source-v2/check_source.py'],new_checker,gate_previous['edits'],gate_previous['schema']))
    for n in('derived-typed-relu.py','factory.py','run.py','basis-process.py','basis-typed-relu-cases.py'):
        need(files[n]==old[n],'entire original mathematical/physical consumer and budget unchanged')
    lock['files']=[dict(path=n,**pin(b),mode=0o644)for n,b in sorted(files.items())if n!='source-lock.json']
    files['source-lock.json']=enc(lock);need(len(files)==103,'whole103 source closure')
    Q=R/'package-v1';Q.mkdir()
    for n,b in files.items():
        if n.endswith('.py'):ast.parse(b,filename=n)
        p=Q/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
    report=dict(schema='heptatorch.typedrelu776.current-half2-source-preparation.v1',status='PASS_WHOLE_SOURCE_DERIVATION_ONLY',
        files=103,source_lock=pin(files['source-lock.json']),original_helper=pin(old['successors.py']),current_helper=pin(current),
        all_original776_mathematical_observer_and_physical_reader_unchanged=True,all_original_budgets_unchanged=True,
        original_half2_reference_unchanged=True,native_executed=False,Torch_executed=False)
    (R/'preparation.json').write_bytes(enc(report))
    payload=enc({n:b.decode()for n,b in sorted(files.items())});packed=gzip.compress(payload,compresslevel=9,mtime=0);wire=base64.b64encode(packed)+b'\n'
    (R/'source-payload.json.gz.b64').write_bytes(wire)
    transport=dict(files=len(files),payload=pin(payload),gzip=pin(packed),transport=pin(wire))
    (R/'payload-pins.json').write_bytes(enc(transport));print(enc(dict(preparation=report,transport=transport)).decode(),end='')
if __name__=='__main__':main()
