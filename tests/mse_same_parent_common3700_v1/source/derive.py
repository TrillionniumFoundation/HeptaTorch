#!/usr/bin/env python3
"""Whole-file same-parent observer derivation from the two unchanged complete bases."""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent
SOURCE={'bytes':11900763,'sha256':'e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03'}
SUPPLEMENT_LOCK={'bytes':16924,'sha256':'1ed4e0a0328bbd91088e6112a294fdfd0e71ad7f9ac6947ae368cd8a48472f1f'}
FACTORY_PIN={"bytes":9932,"sha256":"b305635cf52e379fcdc4406aa2f37c89c572c60ffe2c2debf017b4ee39f8c082"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def subset(files,prefix):return {p[len(prefix):]:v for p,v in files.items() if p.startswith(prefix)}
def scope(raw,path,name):
    ns={'__name__':name,'__file__':str(path)};exec(compile(raw,str(path),'exec'),ns);return ns
def index(files,name,want=None):
    if want is not None:need(pin(files[name])==want,'complete frozen index '+name)
    doc=json.loads(files[name]);need(set(files)==set(doc['files'])|{name},'whole closed source population')
    for p,w in doc['files'].items():need(pin(files[p])==w,'whole source '+p)
    return doc
def function(raw,name):
    lines=raw.decode().splitlines(keepends=True)
    for node in ast.parse(raw).body:
        if isinstance(node,ast.FunctionDef) and node.name==name:return ''.join(lines[node.lineno-1:node.end_lineno]).encode()
    raise ValueError('complete function absent '+name)
def parts(supplement,current,factory):
    need(len(supplement)==110 and len(current)==35,'complete original110 and actual current35')
    index(supplement,'source-lock.json',SUPPLEMENT_LOCK)
    original=scope(supplement['check_source.py'],HERE/'basis-supplement/check_source.py','original63_complete_source')['check'](supplement)
    need(original['cases']==63 and original['cycles']==126 and original['snapshots']==756 and original['fields']==9072,'all original63 source rules')
    cm=index(current,'native-source-manifest.json')
    need(cm['source']==SOURCE and cm['cases']==192 and cm['cycles']==288 and cm['snapshots']==1680 and cm['frames']==6624,'complete current factory population')
    need(pin(factory)==FACTORY_PIN,'whole original same-parent factory helper')
    F=scope(factory,HERE/'basis-factory.py','whole_original_same_parent_factory')
    need(F['literal'](current['native.py'],'SOURCE')==SOURCE and F['literal'](current['native.py'],'NATIVE')==cm['native'],'actual current declaration')
    cold=json.loads(current['actual-cold-admission.json'])
    need(cold['source']==SOURCE and cold['native']==cm['native'] and cold['units']==32 and cold['products']==103 and
         cold['both_full_images_read'] and cold['all_complete_cold_reports_read'] and cold['all_206_product_bytes_and_modes_read'] and
         cold['all_complete_cold_source_inputs_read'] and len(cold['inputs'])>206 and not cold['native_executed'],'complete physical current cold admission')
    changes=[(F['assignment'](supplement['native/native.py'],'SOURCE'),F['assignment'](current['native.py'],'SOURCE')),
             (F['assignment'](supplement['native/native.py'],'NATIVE'),F['assignment'](current['native.py'],'NATIVE')),
             (F['block'](supplement['native/native.py']),F['block'](current['native.py'])),
             ('CANDIDATE_READY=False','CANDIDATE_READY=True'),
             ('heptatorch.mse-loss3608.same-parent63.native-observation.v1','heptatorch.mse-loss3700.same-parent63.native-observation.v1')]
    native,ni=F['derive'](supplement['native/native.py'],changes,'native.py')
    run,ri=F['derive'](supplement['native/run_native.py'],[
        ('CANDIDATE_READY=False','CANDIDATE_READY=True'),
        ('heptatorch.mse-loss3608.same-parent63.native-resource.v1','heptatorch.mse-loss3700.same-parent63.native-resource.v1')],'run_native.py')
    for name in ('need','pin','read','save','wire','options_words','observe'):
        need(function(native,name)==function(supplement['native/native.py'],name),'whole original same-parent function '+name)
    for name in ('BAD','LIMITS','RESOURCE','SUPERVISOR'):
        need(F['literal'](run,name)==F['literal'](supplement['native/run_native.py'],name),'all original resource '+name)
    need(F['block'](native)==F['block'](current['native.py']),'whole new current source/cold block preserved')
    return native,run,ni,ri,F,cm,cold,original
def render(supplement,current,factory,deriver,checker):
    native,run,ni,ri,F,cm,cold,original=parts(supplement,current,factory)
    files={'native.py':native,'run_native.py':run,'basis-factory.py':factory,'derive.py':deriver,'source_check.py':checker}
    for name in ('cases.json','public_wire.py','basis-resource.py'):files[name]=supplement['native/'+name]
    for name in ('common_source_admission.py','joint_source_binding.py','joint_source_admission.py','basis-adam-source-admission.py'):
        files[name]=current[name]
    for name,raw in supplement.items():files['basis-supplement/'+name]=raw
    for name,raw in current.items():files['basis-current3700/'+name]=raw
    files['candidate-inverses.json']=encoded(dict(schema='heptatorch.mse-same-parent3700.complete-inverses.v1',
        native=ni,run_native=ri,entire_current_admission_block_unchanged=True,
        original_supplement_lock=SUPPLEMENT_LOCK,original_factory=FACTORY_PIN,
        actual_current_manifest=pin(current['native-source-manifest.json']),
        actual_cold_admission=pin(current['actual-cold-admission.json']),
        original_same_parent_handle_and_all_lifetimes_unchanged=True,
        original_reference_and_comparison_unchanged=True,first_gradient_version=1,second_gradient_version=2))
    files['native-source-manifest.json']=encoded(dict(schema='heptatorch.mse-same-parent3700.native-source.v1',
        files={p:pin(v) for p,v in sorted(files.items())},source=SOURCE,native=cm['native'],
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,candidate_ready=True,
        original_supplement_lock=SUPPLEMENT_LOCK,reference_manifest=pin(supplement['reference/source-index.json']),
        complete_current_physical_admission=True,numerical_qualification=False))
    comparison,ci=F['expected_compare'](supplement['pure/compare.py'],current['native.py'],files['native-source-manifest.json'])
    pure={'compare.py':comparison,'basis-compare.py':supplement['pure/compare.py'],'comparator-inverse.json':encoded(ci)}
    pure['source-lock.json']=encoded(dict(files={p:pin(v) for p,v in sorted(pure.items())},
        native_manifest=pin(files['native-source-manifest.json']),original_numerical_policy_unchanged=True,
        actual_same_handle_required=True,numerical_qualification=False))
    return files,pure
def check(files,pure):
    manifest=index(files,'native-source-manifest.json');index(pure,'source-lock.json')
    supp=subset(files,'basis-supplement/');current=subset(files,'basis-current3700/')
    wanted,wp=render(supp,current,files['basis-factory.py'],files['derive.py'],files['source_check.py'])
    need(files==wanted and pure==wp,'all complete native and strict pure bytes match whole-file derivations')
    for name,raw in list(files.items())+list(pure.items()):
        if name.endswith('.py'):compile(raw,name,'exec')
    return dict(source=SOURCE,native=manifest['native'],native_source_files=len(files),pure_source_files=len(pure),
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,original_supplement_files=110,current_factory_files=35,
        unchanged_same_parent_observe=True,whole_new_admission_block=True,whole_native_and_resource_inverses=True,
        whole_original_comparator_inverse=True,first_gradient_version=1,second_gradient_version=2,
        native_executed=False,Torch_executed=False,numerical_qualification=False)
