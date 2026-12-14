#!/usr/bin/env python3
"""Create a complete, unexecuted fixed60 qualification package from frozen sources.

This generator performs local byte derivation and Python syntax checks only.
It never imports a production module or invokes a remote process.
"""
from pathlib import Path
import ast, base64, copy, hashlib, json, os, stat, zlib

BASE=Path(__file__).resolve().parent
OUT=BASE/'final-generated-v1'
B='/home/qq/heptatorch-work/20261210-96be4b2d'
C=B+'/continuation-inputs'
P=B+'/HeptaTorch/tools/current_runtime/tensor_where_unified1493_fixed48_qualification_v1'
Q=B+'/HeptaTorch/tools/current_runtime/tensor_where_unified1524_fixed60_qualification_v1'
O=B+'/where1524-fixed60-qualification-preparation-v1'
SCRIPT=C+'/prepare-runtime-where1524-fixed60-qualification-v1.py'
PAYLOAD=C+'/runtime-where1524-fixed60-qualification-inputs-zlib-v1.json'
DERIVATION=C+'/runtime-where1524-fixed60-qualification-preparer-derivation-v1.json'
INTENT=C+'/runtime-where1524-fixed60-qualification-preparation-intent-v1.json'
PARENT_SHA='ef5c01a5689f39a2bdffc5674b12123798c7e5c8dcffbf18e60ae9a468b1de86'

def need(value,message):
    if not value: raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def js(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def canon(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw))
def get(name):return (BASE/name).read_bytes()
def load(name):return json.loads(get(name))
def body(path,raw,mode=384):return dict(path=path,text=raw.decode(),mode=mode,**pin(raw))
def replace(text,before,after,edits,label):
    need(before!=after and text.count(before)==1,'one entire edit site '+label)
    edits.append(dict(before=before,after=after,count=1,label=label))
    return text.replace(before,after,1)
def endpoints(before,after,edits,label):
    forward=before.decode();inverse=after.decode()
    for e in edits:
        need(forward.count(e['before'])==e['count'],'forward count '+label)
        forward=forward.replace(e['before'],e['after'],e['count'])
    for e in reversed(edits):
        need(inverse.count(e['after'])==e['count'],'inverse count '+label)
        inverse=inverse.replace(e['after'],e['before'],e['count'])
    need(forward.encode()==after and inverse.encode()==before,'whole two-way endpoints '+label)
def function_bytes(raw,name):
    text=raw.decode();lines=text.splitlines(keepends=True)
    tree=ast.parse(text)
    found=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
    need(len(found)==1,'one helper '+name)
    n=found[0];return ''.join(lines[n.lineno-1:n.end_lineno]).encode()

def main():
    need(not OUT.exists(),'new isolated local generation directory')
    frozen=load('frozen-inputs-manifest.json')
    for row in frozen:
        raw=get(row['path']);need(pin(raw)=={k:row[k]for k in('bytes','sha256','git_blob_sha1')},'complete frozen body '+row['path'])
    oldraw=get('parent247/source-contract.json');need(sha(oldraw)==PARENT_SHA,'actual247 contract')
    old=json.loads(oldraw)
    originals={n:get('parent247/'+n)for n in old['local_inputs']}
    modes={n:r['mode']for n,r in old['local_inputs'].items()}
    need(len(originals)==246,'all246 parent local files')
    for name,raw in originals.items():
        r=old['local_inputs'][name]
        need(len(raw)==r['bytes']and sha(raw)==r['sha256']and stat.S_IMODE((BASE/'parent247'/name).stat().st_mode)==r['mode'],'whole247 body and original mode '+name)
    need({p.relative_to(BASE/'parent247').as_posix()for p in(BASE/'parent247').rglob('*')if p.is_file()}==set(originals)|{'source-contract.json'},'exact parent247 census')
    actual=load('actual-bindings.json')
    need(all(v is not None for domain in actual.values()for v in domain.values()),'all actual bindings frozen')
    need(actual['source']['job_id']=='1a27206770b-10ced-1584f'and actual['cold']['job_id']=='1a2723d06bf-10ced-15a68','own actual source and cold')
    source_report=load('actual1524/source-report.json');source_proof=load('actual1524/source-proof.json');build=load('actual1524/cold-build.json')
    need(actual['source']['output_bindings']==source_report['outputs'],'complete actual SOURCE outputs')
    for role in('source','cold'):
        authority=load('actual1524/'+role+'-original-H.json')
        need(authority['request']==actual[role]['request']and authority['job_id']==actual[role]['job_id'],'exact original actual request')
        need(sha(get('actual1524/'+role+'-original-H.json'))==actual[role]['authority_sha256'],'whole original authority')
        need(sha(get('actual1524/'+role+'-root-review.json'))==actual[role]['root_review_sha256'],'actual root closure')
    lineage=load('frozen-v3/whole247-derivation.json')
    need(lineage['previous_contract_sha256']==PARENT_SHA and lineage['previous_complete_files']==247,'original full247 derivation')
    replacements={}
    for name in lineage['files']:
        replacements[name]=get('frozen-v3/admit.py'if name=='admit.py'else'frozen-v2/new60/'+name)
        endpoints(originals[name],replacements[name],lineage['files'][name]['edits'],name+' frozen-v3')
    final_binding_edits={}
    text=replacements['admit.py'].decode();edits=[]
    text=replace(text,'ADMISSION_BOUND=False','ADMISSION_BOUND=True',edits,'freeze actual admission')
    old_literal=next(line for line in text.splitlines()if line.startswith('ACTUAL=json.loads('))
    text=replace(text,old_literal,'ACTUAL=json.loads('+repr(canon(actual).decode())+')',edits,'whole actual SOURCE cold and custody object')
    actual_node=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='ACTUAL'for t in n.targets))
    need(json.loads(ast.literal_eval(actual_node.value.args[0]))==actual,'complete actual JSON survives Python literal decoding without losing inline source bytes')
    replacements['admit.py']=text.encode();final_binding_edits['admit.py']=edits
    admit_sha=sha(replacements['admit.py'])
    for name,literal in(('qualify.py','EXPECTED_ADMIT_SHA'),('source_controls.py','ADMIT_SHA')):
        text=replacements[name].decode();edits=[]
        text=replace(text,'ADMISSION_BOUND=False','ADMISSION_BOUND=True',edits,'freeze reviewed admission')
        text=replace(text,literal+'=None',literal+'='+repr(admit_sha),edits,'whole actual admission source pin')
        replacements[name]=text.encode();final_binding_edits[name]=edits
    readme='''# Unified1524 where: fixed48 plus fixed12 qualification source

This independent source package binds the actual unified1524 SOURCE job1584f and its own cold build15a68: 29 newly compiled objects and one link, with no ELF execution during preparation. The full 247-file qualification predecessor is preserved byte for byte, including historical failures, original contracts, all earlier source predicates and the unchanged gate, native transport, three-input observer and arena.

The two immutable reference corpora remain distinct. The original48 contains45 successful observations, two broadcast operator refusals and one constructor refusal at40. The separately measured12 contains12 successful observations. The planned native scope is57 numerical comparisons (43 same-dtype and14 promotions), two broadcast refusals and one reference-only constructor boundary. Both complete original corpora, original record indices, provenance, and the new12 whole installed-before/after tables are bound by the admission code. No new Torch run is proposed.

The unchanged gate preserves every17-field snapshot, raw bytes, input/output/alias Version checks, complete Owner state, dense rank1 mutation proxies, request/response frames and release order. Planned repeated native snapshot comparisons are2469; the reference snapshots remain2007. The original83 protocol requests remain82 refusals plus the original accepted promotion packet, with eight late failures included. Their original inputs and control predicates are unchanged.

Only final actual binding literals activate the already reviewed fixed60 admission and entry modules. The complete original247-source inverse, current96-file product SOURCE, three whole HIA branch inverses, actual29-object build and fixed compiler limits are all rechecked. Earlier1493 numerical results are historical evidence only. This package does not qualify fill163, leaf164, AD views, default entry behavior, or the complete upstream API.

The preparation request installs and checks source bytes only. Exact SOURCE controls and native qualification require separate review after the actual preparation result. This generated package has not executed preparation, SOURCE controls, Torch, HIA, or its native candidate.
'''.encode()
    replacements['README.md']=readme
    changes=copy.deepcopy(lineage['files'])
    for name,eds in final_binding_edits.items():changes[name]['edits'].extend(eds)
    changes['README.md']=dict(origin='before-unified1524/README.md',edits=[dict(before=originals['README.md'].decode(),after=readme.decode(),count=1,label='complete independent fixed60 documentation')])
    for name,row in changes.items():
        row.update(original_bytes=len(originals[name]),original_sha256=sha(originals[name]),derived_bytes=len(replacements[name]),derived_sha256=sha(replacements[name]))
        endpoints(originals[name],replacements[name],row['edits'],name+' final')
    need(set(changes)=={'admit.py','build_binding.py','cases.py','qualify.py','source_controls.py','README.md'},'six declared whole-file changes')
    files=dict(originals)
    for name,row in changes.items():
        need(row['origin']=='before-unified1524/'+name and row['origin']not in files,'unique before image')
        files[row['origin']]=originals[name];modes[row['origin']]=modes[name];files[name]=replacements[name]
    files['before-unified1524/source-contract.json']=oldraw;modes['before-unified1524/source-contract.json']=420
    lineage.update(files=changes,previous_root=P)
    original_full={**old['local_inputs'],'source-contract.json':dict(bytes=len(oldraw),sha256=PARENT_SHA,mode=420)}
    lineage['complete_predecessor_projection']={name:dict(origin=('before-unified1524/source-contract.json'if name=='source-contract.json'else changes[name]['origin']if name in changes else name),**r)for name,r in original_full.items()}
    additions={
      'unified1524-successor-derivation.json':js(lineage),
      'fixed60-scope-plan.json':get('frozen-v2/new60/fixed60-scope-plan.json'),
      'evidence/unified1524-source-original-H.json':get('actual1524/source-original-H.json'),
      'evidence/unified1524-source-report.json':get('actual1524/source-report.json'),
      'evidence/unified1524-cold-original-H.json':get('actual1524/cold-original-H.json'),
      'evidence/unified1524-source-root-review.json':get('actual1524/source-root-review.json'),
      'evidence/unified1524-cold-root-review.json':get('actual1524/cold-root-review.json'),
      'evidence/reference12-original-H.json':get('frozen-v2/reference/conversion12/original-H.json'),
      'evidence/reference12-semantic-root-review.json':get('frozen-v2/reference/conversion12/semantic-root-review.json'),
      'evidence/reference12-complete-custody-root-review.json':get('frozen-v3/reference12-complete-custody-root.json'),
      'reference/conversion12/official-wheel-members.json':get('frozen-v2/reference/conversion12/official-wheel-members.json')}
    need(len(additions)==11 and not(set(additions)&set(files)),'eleven unique complete evidence and scope bodies')
    for name,raw in additions.items():files[name]=raw;modes[name]=384
    core=load('frozen-v3/expected-contract-core.json')
    core['actual_bindings']=actual
    core['candidate']['build_sha256']=actual['cold']['build_sha256'];core['candidate']['native_sha256']=actual['cold']['native_sha256']
    core['guard_observer_revision']=old['guard_observer_revision']
    core['previous_finite_scope']={k:old[k]for k in('fixed_reference','native_scope','mutation_proxy')}
    core['local_inputs']={n:dict(bytes=len(raw),sha256=sha(raw),mode=modes[n])for n,raw in sorted(files.items())}
    contract_raw=js(core);contract_sha=sha(contract_raw)
    need(len(files)==264,'264 whole local bodies plus generated contract')
    for name,r in lineage['complete_predecessor_projection'].items():
        raw=files[r['origin']];need(len(raw)==r['bytes']and sha(raw)==r['sha256']and modes[r['origin']]==r['mode'],'all247 inverse projection bytes and modes')
    for name in('gate.py','native.py','observer.py','arena.py','arena_controls.py','wire/protocol.py','wire/owner_client.py','fixed48-scope-plan.json','fixed48-descriptor-request-plan.json','protocol-guard-successor-derivation.json','promotion-successor-derivation.json'):
        need(files[name]==originals[name],'full retained capture and protocol source '+name)
    for name,raw in files.items():
        if name.endswith('.py'):compile(raw,str(Path(Q)/name),'exec',dont_inherit=True,optimize=0)
    source_preflight=dict(source_proof=dict(path=source_report['outputs']['source-proof.json']['path'],bytes=len(get('actual1524/source-proof.json')),sha256=sha(get('actual1524/source-proof.json'))),
      source_input_count=96,build_report=dict(path=B+'/tensor-unified-leaf-where1524-draft-v1/native-build-v1/build.json',bytes=len(get('actual1524/cold-build.json')),sha256=sha(get('actual1524/cold-build.json'))),build_input_count=35,
      reference_observations=dict(path=B+'/where162-fixed48-reference-v1/observations.jsonl',bytes=918723,sha256=core['fixed_reference']['corpora']['fixed48']['observations_sha256']),
      reference_report=copy.deepcopy(load('original-parent247-decoded-payload.json')['source_preflight']['reference_report']))
    # Preserve the exact old preflight row from the complete pinned, actual preparer input.
    parent_payload_raw=get('original-parent247-decoded-payload.json')
    need(len(parent_payload_raw)==463101 and sha(parent_payload_raw)=='29b0717d819931f2335bcc59d8844462c1e839dd5e06c37ca7137b6766f096ca','entire original247 preparation payload')
    need(source_preflight['reference_report']['path']==B+'/where162-fixed48-reference-v1/report.json'
         and source_preflight['reference_report']['sha256']==core['fixed_reference']['corpora']['fixed48']['report_sha256']
         and source_preflight['reference_report']['bytes']==51484,'unchanged actual original48 report preflight')
    need(source_proof['functions']==1524 and len(source_proof['inputs'])==96 and len(build['inputs'])==35,'actual source/build populations')
    data=dict(schema='heptatorch.where1524.complete247-source-preparation-input.v1',parent_root=P,root=Q,output=O,parent_contract_sha256=PARENT_SHA,
      previous_complete_files=247,changes=changes,replacements={n:body(n,raw,modes[n])for n,raw in replacements.items()},
      unchanged_original_names=sorted(set(originals)-set(changes)),additional={n:body(n,r,384)for n,r in additions.items()},
      contract=body('source-contract.json',contract_raw,420),local_inputs=264,complete_source_files=265,source_preflight=source_preflight)
    data_raw=js(data);compressed=zlib.compress(data_raw,9)
    packed=dict(schema='heptatorch.where1524.complete-source-preparation-transport.v1',codec='zlib-base64',bytes=len(data_raw),sha256=sha(data_raw),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),data_base64=base64.b64encode(compressed).decode())
    packed_raw=js(packed)
    original=get('parent247-actual-prepare.py');text=original.decode();edits=[]
    def e(before,after,label):
        nonlocal text
        text=replace(text,before,after,edits,label)
    e('"""Prepare unchanged fixed48 qualification on actual own1493; preserve all235 ancestor sources; no Tensor execution."""','"""Prepare fixed60 on actual own1524; preserve all247 ancestor sources and both actual corpora; no Tensor execution."""','scope docstring')
    e('P=T/"tensor_where_promotion_fixed48_qualification_v2";Q=T/"tensor_where_unified1493_fixed48_qualification_v1"','P=T/"tensor_where_unified1493_fixed48_qualification_v1";Q=T/"tensor_where_unified1524_fixed60_qualification_v1"','exact isolated parent and successor')
    e('O=B/"where1493-fixed48-qualification-preparation-v1"','O=B/"where1524-fixed60-qualification-preparation-v1"','isolated output')
    e('PAYLOAD=C/"scope-where1493-fixed48-qualification-inputs-zlib-v1.json"','PAYLOAD=C/"runtime-where1524-fixed60-qualification-inputs-zlib-v1.json"','exact payload path')
    oldconstants=text[text.index('PAYLOAD_SHA='):text.index('WATCH={}')]
    newconstants='PAYLOAD_SHA='+repr(sha(packed_raw))+'\nPARENT='+repr(PARENT_SHA)+'\nCONTRACT='+repr(contract_sha)+'\nDECODED_BYTES='+str(len(data_raw))+'\nDECODED_SHA='+repr(sha(data_raw))+'\nCOMPRESSED_BYTES='+str(len(compressed))+'\nCOMPRESSED_SHA='+repr(sha(compressed))+'\nBUILD_INPUT_COUNT=35\n'
    e(oldconstants,newconstants,'all presealed actual payload contract and build constants')
    e('need(PREPARATION_BOUND is True,"exact actual1493 source/cold bindings required")','need(PREPARATION_BOUND is True,"exact actual1524 source/cold and dual-reference bindings required")','actual admission precondition')
    e('"create-only independent unified1493 qualification source"','"create-only independent unified1524 qualification source"','explicit new scope')
    e('packed["schema"]=="heptatorch.where1493.complete-source-preparation-transport.v1"','packed["schema"]=="heptatorch.where1524.complete-source-preparation-transport.v1"','transport schema')
    e('data["schema"]=="heptatorch.where1493.complete235-source-preparation-input.v1"','data["schema"]=="heptatorch.where1524.complete247-source-preparation-input.v1"','complete payload schema')
    e('data["parent_contract_sha256"]==PARENT and data["previous_complete_files"]==235,\n      "exact entire235 predecessor and independent output namespace"','data["parent_contract_sha256"]==PARENT and data["previous_complete_files"]==247,\n      "exact entire247 predecessor and independent output namespace"','exact complete predecessor')
    e('"complete previous235 source directory without extra files"','"complete previous247 source directory without extra files"','strict parent census label')
    e('"whole235 original bytes and mode "+name','"whole247 original bytes and mode "+name','complete parent bytes label')
    e('need(len(originals)==234 and stat.S_IMODE((P/"source-contract.json").stat().st_mode)==420,\n      "complete235 population and exact contract mode")','need(len(originals)==246 and stat.S_IMODE((P/"source-contract.json").stat().st_mode)==420,\n      "complete247 population and exact contract mode")','complete predecessor population')
    e('need(set(changes)==set(data["replacements"])=={"admit.py","qualify.py","build_binding.py","source_controls.py","README.md"}\n      and set(changes)<=set(originals),"only declared admission/build/identity changes")','need(set(changes)==set(data["replacements"])=={"admit.py","qualify.py","build_binding.py","cases.py","source_controls.py","README.md"}\n      and set(changes)<=set(originals),"only declared complete admission/build/dual-projection/entry changes")','six explicit source changes')
    e('row["origin"]=="before-unified1493/"+name','row["origin"]=="before-unified1524/"+name','new before-image namespace')
    e('"complete235 forward occurrence "+name','"complete247 forward occurrence "+name','whole forward label')
    e('"complete235 inverse occurrence "+name','"complete247 inverse occurrence "+name','whole inverse label')
    e('and len(data["unchanged_original_names"])==229,"all229 unchanged original local files retained")','and len(data["unchanged_original_names"])==240,"all240 unchanged original local files retained")','exact unchanged predecessor population')
    e('files["before-unified1493/source-contract.json"]=oldraw;modes["before-unified1493/source-contract.json"]=420','files["before-unified1524/source-contract.json"]=oldraw;modes["before-unified1524/source-contract.json"]=420','whole original contract retained')
    start=text.index(' need(set(data["additional"])');end=text.index(' for name,row in data["additional"].items():',start)
    replacement=' need(set(data["additional"])=='+repr(set(additions))+',"exact eleven current lineage/reference/evidence bodies")\n'
    # Sorted tuple-to-set expression keeps the generated controller deterministic.
    replacement=' need(set(data["additional"])==set('+repr(tuple(sorted(additions)))+'),"exact eleven current lineage/reference/evidence bodies")\n'
    e(text[start:end],replacement,'eleven exact whole additional inputs')
    e('lineage=json.loads(files["unified1493-successor-derivation.json"])','lineage=json.loads(files["unified1524-successor-derivation.json"])','whole new lineage path')
    e('lineage["schema"]=="heptatorch.where1493.complete235-source-inverse.v1"','lineage["schema"]=="heptatorch.where1524.complete247-source-inverse.v1"','whole lineage schema')
    e('and lineage["previous_complete_files"]==235 and lineage["previous_root"]==str(P),\n      "complete whole235 predecessor inverse")','and lineage["previous_complete_files"]==247 and lineage["previous_root"]==str(P),\n      "complete whole247 predecessor inverse")','exact full inverse population')
    e('"all235 original projection rows"','"all247 original projection rows"','projection population label')
    e('origin=("before-unified1493/source-contract.json"if name=="source-contract.json"','origin=("before-unified1524/source-contract.json"if name=="source-contract.json"','actual contract projection path')
    e('and source["mode"]==420 and len(files)==data["local_inputs"]==246\n      and len(files)+1==data["complete_source_files"]==247,\n      "whole presealed247 contract and complete local population")','and source["mode"]==420 and len(files)==data["local_inputs"]==264\n      and len(files)+1==data["complete_source_files"]==265,\n      "whole presealed265 contract and complete local population")','entire new source population')
    e('"all246 current complete source bindings"','"all264 current complete source bindings"','entire local binding label')
    e('for name in("gate.py","cases.py","native.py","observer.py","arena.py","arena_controls.py",','for name in("gate.py","native.py","observer.py","arena.py","arena_controls.py",','cases has declared whole dual-reference inverse; capture remains unchanged')
    oldscope=' need(contract["guard_observer_revision"]==old["guard_observer_revision"]\n      and contract["native_scope"]==old["native_scope"]and contract["fixed_reference"]==old["fixed_reference"]\n      and contract["mutation_proxy"]==old["mutation_proxy"],"whole original guard/finite48/reference/proxy contracts retained")'
    newscope=''' need(contract["guard_observer_revision"]==old["guard_observer_revision"]
      and contract["previous_finite_scope"]=={k:old[k]for k in("fixed_reference","native_scope","mutation_proxy")}
      and contract["fixed_reference"]["corpora"]["fixed48"]==old["fixed_reference"]
      and contract["fixed_reference"]["cases"]==60 and contract["fixed_reference"]["successful"]==57
      and contract["native_scope"]["numerical_cases"]==57
      and contract["native_scope"]["matching_broadcast_refusals"]==2
      and contract["native_scope"]["reference_only_constructor_cases"]==1,
      "whole original guard/finite48/reference/proxy retained plus separately frozen twelve")'''
    e(oldscope,newscope,'preserve original finite scope and bind complete extension')
    e('and proof["functions"]==1493\n      and len(proof["inputs"])==pre["source_input_count"]==809,\n      "all809 actual unified1493 source inputs"','and proof["functions"]==1524\n      and len(proof["inputs"])==pre["source_input_count"]==96,\n      "all96 actual unified1524 source inputs"','actual own1524 source-proof inputs')
    e('build["functions"]==1493','build["functions"]==1524','actual cold core population')
    e('"whole actual own1493 cold inputs"','"whole actual own1524 cold inputs"','actual build label')
    oldauth=''' for role,name in(("source","source148c7-original-H.json"),("cold","own1493-cold-original-H.json")):
  authority=json.loads(files["evidence/"+name])
  need(authority["schema"]=="heptatorch.original-H-authority.v1"
       and authority["request"]==contract["actual_"+role+"_request"],"entire current original SOURCE/cold request")'''
    newauth=''' for role,name in(("source","unified1524-source-original-H.json"),("cold","unified1524-cold-original-H.json")):
  authority=json.loads(files["evidence/"+name]);expected=contract["actual_bindings"][role]
  need(set(authority)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
       and authority["schema"]=="heptatorch.original-H-authority.v1"
       and authority["job_id"]==expected["job_id"]and authority["request"]==expected["request"]
       and sha(files["evidence/"+name])==expected["authority_sha256"],
       "entire current original SOURCE/cold authority and request")'''
    e(oldauth,newauth,'exact six-field own source and cold authorities')
    start=text.index(' admit=module(Q/"admit.py"');end=text.index(' need(gate.ACTIONS==',start)
    newtail=''' admit=module(Q/"admit.py","where1524_prepare_local",sha(files["admit.py"]))
 actual,ledger=admit.verify_local(CONTRACT);need(actual==contract,"complete new265 local admission")
 reference,bound=admit.reference_binding(contract,ledger)
 plan=json.loads(files["fixed60-scope-plan.json"])
 need(bound["plan"]==plan["plan"]and bound["entries"]==plan["entries"]
      and bound["origins"]==plan["origins"]and len(bound["original"])==60
      and bound["plan"]["original48_plan"]==json.loads(files["fixed48-scope-plan.json"])["plan"],
      "all original48 plus separate12 complete reference/projection/scope bindings")
 gate=admit.module(Q/"gate.py","where1524_prepare_unchanged_gate",sha(files["gate.py"]),ledger)
'''
    e(text[start:end],newtail,'whole dual-reference preparation binding with retained gate')
    start=text.index(' report=dict(status=');end=text.index(' write(O/"report.json"',start)
    newreport=''' report=dict(status="PASS_COMPLETE_WHERE1524_FIXED60_SOURCE_PREPARATION_ONLY",source_contract_sha256=CONTRACT,
  files=len(files)+1,previous_complete_files=247,whole_file_changes=sorted(changes),whole_inverse=True,
  unchanged_original_local_files=240,complete_previous_source_inverse=True,
  original_failed149be_evidence_preserved=True,original_native14d96_not_rerun=True,
  all_python_compile=True,original_native_capture_unchanged=True,unchanged_native_capture_sha256=sha(files["native.py"]),
  original_gate_17field_observer_unchanged=True,complete_dual_reference_cases_inverse=True,original_arena_unchanged=True,
  whole_source_preflight_inputs=96,whole_build_preflight_inputs=BUILD_INPUT_COUNT,
  scope_plan=bound["plan"],original_reference_cases=48,original_reference_success=45,
  separate_reference_cases=12,separate_reference_success=12,complete_reference_admission=reference,
  numerical_comparisons_planned=57,broadcast_refusals_planned=2,reference_only_constructor_cases=1,
  all48_upstream_compatible=False,all60_upstream_compatible=False,full_upstream_contract_qualified=False,
  protocol_transactions_planned=83,protocol_refusals_planned=82,protocol_acceptances_planned=1,late_transactions_included=8,
  changed_observer_source_positive_required=114,changed_observer_source_refusals_required=18,
  original_parent_controls_rerun=False,original_reference_negative_controls_rerun=False,
  source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,HIA_interpreted=False,
  native_qualification_transferred=False,fill163_numerical_qualification_claimed=False,leaf164_numerical_qualification_claimed=False)
'''
    e(text[start:end],newreport,'complete source-only report with original and added reference domains separated')
    preparer=text.encode();endpoints(original,preparer,edits,'complete preparer')
    compile(preparer,SCRIPT,'exec',dont_inherit=True,optimize=0)
    helpers=('need','sha','js','read','write','module')
    helper_rows={name:pin(function_bytes(original,name))for name in helpers}
    for name in helpers:need(function_bytes(original,name)==function_bytes(preparer,name),'unchanged complete helper '+name)
    deriv=dict(schema='heptatorch.where1524.complete247-preparer-derivation.v1',original=body('prepare-scope-where1493-fixed48-qualification-v1.py',original),derived=body(Path(SCRIPT).name,preparer),edits=edits,
      unchanged_helper_names=list(helpers),unchanged_helper_full_bytes=helper_rows,whole_forward_and_inverse=True,previous_complete_sources=247,complete_source_files=265,
      only_new_source_preparation=True,native_executed=False,Torch_executed=False)
    deriv_raw=js(deriv)
    request=load('parent247-actual-request.json');original_request=copy.deepcopy(request)
    request['args'][3]=SCRIPT;request['idempotency_key']='runtime-validation-where1524-fixed60-qualification-preparation-v1'
    request_inverse=copy.deepcopy(request);request_inverse['args'][3]=original_request['args'][3];request_inverse['idempotency_key']=original_request['idempotency_key']
    need(request_inverse==original_request,'only original preparation script and key changed')
    cfiles=[(SCRIPT,preparer),(PAYLOAD,packed_raw),(DERIVATION,deriv_raw)]
    intent=dict(schema='heptatorch.exact-source-preparation-intent.v1',status='FROZEN_PENDING_ROOT_REVIEW_NO_H_DISPATCH',request=request,
      canonical_request_sha256=sha(canon(request)),session_timeout_seconds=120,planned_root=Q,planned_output=O,
      source_contract=pin(contract_raw),complete_source_files=265,complete_parent_source_files=247,
      source_input_files=[dict(path=p,mode=384,**pin(raw))for p,raw in cfiles],
      actual_SOURCE_root=dict(git_blob_sha1='2d1bebf4c8a14b49e5cd59879fd5aba3f96967e4',**{k:pin(get('actual1524/source-root-review.json'))[k]for k in('bytes','sha256')}),
      actual_cold_root=dict(git_blob_sha1='fa42e39e8793797bd785de25cafe8cd6bf2edc39',**{k:pin(get('actual1524/cold-root-review.json'))[k]for k in('bytes','sha256')}),
      reference12_custody_root=dict(git_blob_sha1='41ebc53ee550d25d8455f7ec1b982062a74759cf',**{k:pin(get('frozen-v3/reference12-complete-custody-root.json'))[k]for k in('bytes','sha256')}),
      original_parent_preparation_authority=pin(get('parent247-actual-authority.json')),original_parent_preparation_request=original_request,
      request_edits=[dict(path=['args',3],before=original_request['args'][3],after=request['args'][3]),dict(path=['idempotency_key'],before=original_request['idempotency_key'],after=request['idempotency_key'])],
      original_failed_histories_preserved=True,source_controls_authorized=False,native_authorized=False,Torch_executed=False)
    intent_raw=js(intent);cfiles.append((INTENT,intent_raw))
    materialization=[]
    for path,raw in cfiles:
        calls=[]
        if len(raw)<=1048576:
            calls.append(dict(tool='h_binary_write',request=dict(host='ai395',path=path,expected_version='absent',data_base64=base64.b64encode(raw).decode())))
        else:
            need(path==PAYLOAD,'only the complete compressed payload requires bounded upload')
            common=dict(host='ai395',path=path,size=len(raw),sha256=sha(raw),upload_id='runtime-where1524-fixed60-'+sha(raw)[:32],expected_version='absent')
            for offset in range(0,len(raw),262144):
                calls.append(dict(tool='h_binary_upload',request=dict(common,action='chunk',offset=offset,data_base64=base64.b64encode(raw[offset:offset+262144]).decode())))
            calls.append(dict(tool='h_binary_upload',request=dict(common,action='commit')))
        materialization.append(dict(path=path,expected_file_info=dict(bytes=len(raw),sha256=sha(raw),mode=384,nlink=1),calls=calls,independent_full_file_info_required=True))
    source_request=copy.deepcopy(original_request);source_request['args']=['-I','-S','-B',Q+'/source_controls.py','--expected-contract-sha256',contract_sha,'--output',B+'/where1524-fixed60-source-controls-v1'];source_request['idempotency_key']='runtime-validation-where1524-fixed60-source-controls-v1'
    native_request=copy.deepcopy(original_request);native_request['args']=['-I','-S','-B',Q+'/qualify.py','--expected-contract-sha256',contract_sha,'--expected-native-sha256',actual['cold']['native_sha256'],'--output',B+'/where1524-fixed60-native-qualification-v1'];native_request['idempotency_key']='runtime-validation-where1524-fixed60-native-qualification-v1'
    future=dict(status='DRAFT_ONLY_NOT_AUTHORIZED',SOURCE=dict(request=source_request,session_timeout_seconds=120,requires_actual_preparation=True),native=dict(request=native_request,session_timeout_seconds=120,requires_actual_preparation=True,requires_actual_SOURCE=True),no_future_request_dispatched=True)
    newfiles={**files,'source-contract.json':contract_raw};newmodes={**modes,'source-contract.json':420}
    rows=[dict(path=n,source_path=Q+'/'+n,mode=newmodes[n],**pin(raw))for n,raw in sorted(newfiles.items())]
    fullsource=[body(n,raw,newmodes[n])for n,raw in sorted(newfiles.items())]
    checks=dict(status='PASS_LOCAL_COMPLETE_BYTE_DERIVATION_AND_SYNTAX_ONLY',frozen_inputs=len(frozen),parent_complete_files=247,parent_bytes=sum(map(len,originals.values()))+len(oldraw),complete_sources=len(newfiles),local_inputs=len(files),
      whole_source_bytes=sum(map(len,newfiles.values())),changed_modules=sorted(changes),unchanged_parent_local_files=240,whole_source_edits={n:len(r['edits'])for n,r in changes.items()},
      final_actual_binding_only_edits={n:len(es)for n,es in final_binding_edits.items()},preparer_edits=len(edits),unchanged_preparer_helpers=6,original247_all_bytes_and_modes_restored=True,
      original48_reference_unchanged=True,separate12_reference_unchanged=True,original_gate_native_observer_arena_unchanged=True,
      all_python_syntax_compiled=True,production_modules_imported=False,remote_requests_dispatched=0,source_controls_executed=False,native_executed=False,Torch_executed=False)
    whole=dict(schema='heptatorch.where1524.fixed60.final-preparation-complete-review.v1',status='COMPLETE_LOCAL_SOURCE_PACKAGE_PENDING_ROOT_EXACT_REVIEW',
      complete_sources=fullsource,source_manifest=rows,complete_preparer=body(Path(SCRIPT).name,preparer),complete_transport=body(Path(PAYLOAD).name,packed_raw),
      complete_preparer_derivation=body(Path(DERIVATION).name,deriv_raw),complete_intent=body(Path(INTENT).name,intent_raw),
      complete_decoded_preparation_input=body('decoded-preparation-input.json',data_raw),exact_materialization=materialization,exact_request=request,
      future_requests=future,local_static_result=checks,complete_actual_bindings=actual,
      parent247_correct_master=dict(git_blob_sha1='04edf9f3efbd770223f807a2868ff578f314e43f',bytes=9898,sha256='8d94dce1c48a3b4b87fcf0836cddfc82a452d21d26fc317756dfbfd1b9f8cd74'),
      parent247_original_actual=dict(git_blob_sha1='94e23f30c275582cc8b81e15b6950e08061a5374',bytes=1642745,sha256='9a34ce884a6542a463921c8c95606b1d61b6c9f6b0759af963d2f6185887eb85'),
      malformed_historical_locator_retained='04edf9f3efbd770223f807a2868ff578f314e43f9898',
      correct_locator_basis='Independent original scope message and complete actual Git master; not truncation of malformed value.',
      parent247_original_authority=body('parent247-actual-authority.json',get('parent247-actual-authority.json')),
      complete_original_preparation_input=body('original-parent247-decoded-payload.json',get('original-parent247-decoded-payload.json')),
      complete_actual1524_evidence=[body('actual1524/'+p.name,p.read_bytes())for p in sorted((BASE/'actual1524').iterdir())if p.is_file()],
      complete_actual1524_source_basis=[body('basis1524/v2/'+p.name,p.read_bytes())for p in sorted((BASE/'frozen-v2/basis1524/v2').iterdir())if p.is_file()],
      complete_local_generator=body('generate_final_package.py',Path(__file__).read_bytes()),
      retained_local_generation_history=[body('generation-history/'+p.name,p.read_bytes())for p in sorted((BASE/'generation-history').iterdir())if p.is_file()],
      complete_reference_evidence=[body(p.relative_to(BASE/'frozen-v2').as_posix(),p.read_bytes())for p in sorted((BASE/'frozen-v2/reference').rglob('*'))if p.is_file()],
      frozen_v3_review=dict(git_blob_sha1='65e240d27b640d56a3db08c3e4adc33870d9c316',bytes=555801,sha256='da4e753f08360fd5a66d385957f08e5b8e6c3c490bd9dcdeff82c824f4d22310'))
    allout={'complete-review.json':js(whole),'source-manifest.json':js(rows),'source-contract.json':contract_raw,'local-static-result.json':js(checks),
      'preparer.py':preparer,'payload-zlib.json':packed_raw,'decoded-preparation-input.json':data_raw,'preparer-derivation.json':deriv_raw,'intent.json':intent_raw,
      'materialization.json':js(materialization),'future-request-drafts.json':js(future),'actual-bindings.json':js(actual)}
    OUT.mkdir()
    for name,raw in newfiles.items():
        target=OUT/'source'/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb')as stream:stream.write(raw)
        target.chmod(newmodes[name]);need(target.read_bytes()==raw,'full local final source write')
    for name,raw in allout.items():
        with (OUT/name).open('xb')as stream:stream.write(raw)
    print(json.dumps(dict(status=checks['status'],output=str(OUT),files=checks['complete_sources'],source_bytes=checks['whole_source_bytes'],contract=pin(contract_raw),preparer=pin(preparer),payload=pin(packed_raw),intent=pin(intent_raw),review=pin(allout['complete-review.json']),preparer_edits=len(edits),canonical_request_sha256=sha(canon(request))),sort_keys=True))

if __name__=='__main__':main()
