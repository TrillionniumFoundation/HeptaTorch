#!/usr/bin/env python3
"""Bind the unchanged original public192 matrix to the new complete3618 image."""
import ast,difflib,gzip,hashlib,json,stat
from pathlib import Path
ROOT=Path('/tmp/heptatorch-nd3618-public192-v2')
OLD=Path('/tmp/heptatorch-class-index-nd3613-public192-v1/native-package-v1')
COLD=Path('/tmp/heptatorch-nd3618-logmath-cold-v2/package')
OUT=ROOT/'package'
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2)+'\n'
def jd(v):return json.dumps(v,separators=(',',':'))
om=json.loads((OLD/'source-manifest.json').read_bytes())
old={n:(OLD/n).read_text() for n in [*om['files'],'source-manifest.json']}
for n,v in old.items():
 if n!='source-manifest.json':assert pin(v)==om['files'][n],n
ev=json.loads((ROOT/'build-evidence.json').read_bytes());reports=ev['reports']
pair=json.loads(reports['native-sampled-v1/build/report.json']);outer=json.loads(reports['native-sampled-v1/report.json'])
SOURCE=pair['source'];NATIVE=pair['native'];PAIR=pin(reports['native-sampled-v1/build/report.json'])
assert SOURCE==dict(bytes=11678901,sha256='a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b')
assert pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['units']==31
assert outer['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and outer['sample_count']==59
assert len(pair['inputs'])==108 and outer['complete_input_count']==96
files={k:v for k,v in old.items() if not k.startswith('joint-source/') and k not in ('native-source-manifest.json','source-manifest.json')}
cm=json.loads((COLD/'native-source-manifest.json').read_bytes())
for n in [*cm['files'],'native-source-manifest.json']:
 b=(COLD/n).read_text()
 if n!='native-source-manifest.json':assert pin(b)==cm['files'][n],n
 files['joint-source/'+n]=b
for n in ('image_admission.py','public_image_prefix.py','source_check.py'):files['basis-spatial192/'+n]=old[n]
newroot='/tmp/HeptaTorch-class-index-nd3618-logmath-native-H-v2'
lock=json.loads(old['actual-image-report-lock.json'])
lock['root']=newroot+'/native-sampled-v1';lock['package']=newroot+'/source'
lock['reports']={n:pin(reports['native-sampled-v1/'+n]) for n in lock['reports']}
lock['reports']['build/original-spatial-source/source-admission.json']=pin(reports['native-sampled-v1/build/original-spatial-source/source-admission.json'])
files['actual-image-report-lock.json']=js(lock)
files['image-authority-sdk.json']=js(ev['authority_sdk'])
files['image-complete-streams-sdk.json']=js(ev['complete_streams_sdk'])
cfg=json.loads(old['config.json']);cfg.update(build_output=lock['root'],source=SOURCE,native=NATIVE,pair=PAIR)
files['config.json']=js(cfg)
changes={}
def edit(name,before,after,count=1):
 s=files[name];assert s.count(before)==count,(name,before,s.count(before))
 files[name]=s.replace(before,after);changes.setdefault(name,[]).append(dict(before=before,after=after,count=count))
original_source=json.loads(old['config.json'])['source'];original_native=json.loads(old['config.json'])['native'];original_pair=json.loads(old['config.json'])['pair']
for name in ('image_admission.py','public_image_prefix.py'):
 edit(name,'SOURCE='+jd(original_source),'SOURCE='+jd(SOURCE)+'\nND_PARENT='+jd(original_source))
 edit(name,'NATIVE='+jd(original_native),'NATIVE='+jd(NATIVE))
edit('image_admission.py','PAIR='+jd(original_pair),'PAIR='+jd(PAIR))
for a,b in [
 ("len(lock['reports'])==9","len(lock['reports'])==10"),
 ("'1a28ac3d4fc-774e-6444'","'1a28afb7507-774e-65b1'"),
 ("('stdout',5445)","('stdout',6870)"),
 ("len(manifest['files'])==61","len(manifest['files'])==78"),
 ("len(producer)==13,'all thirteen spatial composer inputs'","len(producer)==22,'all twenty-two spatial arithmetic producer inputs'"),
 ("package/'basis-nan3595/compose.py'","package/'basis-nd3613/basis-nan3595/compose.py'"),
 ("package/'basis-nan3595/basis-saved3595/compose.py'","package/'basis-nd3613/basis-nan3595/basis-saved3595/compose.py'"),
]:
 # parent-source phase also uses the same exact compose path: preserve all occurrences explicitly.
 edit('image_admission.py',a,b,files['image_admission.py'].count(a))
edit('image_admission.py',"    M=load(package/'basis-nd3613/basis-nan3595/compose.py'",
"""    S=load(package/'basis-nd3613/compose.py','spatial192_complete_original_ND_composer')
    spatial=obj(build/'original-spatial-source/source-admission.json')
    M=load(package/'basis-nd3613/basis-nan3595/compose.py'""")
edit('image_admission.py',"nan_proof=obj(build/'parent-source/source-admission.json',G.PARENT_PROOF)","nan_proof=obj(build/'parent-source/source-admission.json',S.PARENT_PROOF)")
edit('image_admission.py',"nan_proof==proof['proof']['complete_original_parent_source_proof'] and get(build/'parent-source/source-admission.json')==get(package/'parent3595-source-admission.json')","nan_proof==spatial['proof']['complete_original_parent_source_proof'] and get(build/'parent-source/source-admission.json')==get(package/'basis-nd3613/parent3595-source-admission.json')")
edit('image_admission.py',"pin(nan_source)==G.PARENT and get(build/'parent-source/aggregate.hepta',G.PARENT)==nan_source","pin(nan_source)==S.PARENT and get(build/'parent-source/aggregate.hepta',S.PARENT)==nan_source")
before="""    source,reproof,current=G.generate(nan_source)
    controls=G.negative_controls(nan_source,source,current)
    need(pin(source)==SOURCE and get(build/'source/aggregate.hepta',SOURCE)==source and reproof==proof['proof'] and controls==proof['negative_controls'] and len(controls)==19 and all(r['status']=='REJECTED' for r in controls),'whole current spatial source and all nineteen controls reexecuted')
    need(proof['parent_input']==dict(path=str(build/'parent-source/aggregate.hepta'),compressed=False,**G.PARENT),'complete actual physical spatial parent input')
    del parents,previous,source,nan_source,context,original,reinputs,current
"""
after="""    spatial_source,spatial_reproof,spatial_current=S.generate(nan_source)
    spatial_controls=S.negative_controls(nan_source,spatial_source,spatial_current)
    need(pin(spatial_source)==ND_PARENT and get(build/'original-spatial-source/aggregate.hepta',ND_PARENT)==spatial_source and
         spatial_reproof==spatial['proof'] and spatial_controls==spatial['negative_controls'] and len(spatial_controls)==19 and
         all(r['status']=='REJECTED' for r in spatial_controls),'whole original N-D source and all nineteen original controls reexecuted')
    need(spatial['parent_input']==dict(path=str(build/'parent-source/aggregate.hepta'),compressed=False,**S.PARENT),'complete actual original spatial parent input')
    source,reproof,current=G.generate(spatial_source)
    controls=G.negative_controls(spatial_source,source,current)
    need(pin(source)==SOURCE and get(build/'source/aggregate.hepta',SOURCE)==source and reproof==proof['proof'] and
         controls==proof['negative_controls'] and len(controls)==16 and all(r['status']=='REJECTED' for r in controls) and
         reproof['complete_original_ND_producer_replay']==spatial_reproof and reproof['complete_original_ND_negative_controls']==spatial_controls,
         'whole corrected source and all original plus sixteen successor controls reexecuted')
    need(proof['parent_input']==dict(path=str(build/'original-spatial-source/aggregate.hepta'),compressed=False,**G.PARENT),'complete actual corrected source parent input')
    frozen=dict(reproof['complete_original_parent_source_proof']);observed=dict(spatial)
    need(frozen.pop('parent_input')['sha256']==observed.pop('parent_input')['sha256']==S.PARENT['sha256'] and frozen==observed,
         'complete original physical proof recovered; only its explicit parent path relocation')
    del parents,previous,source,nan_source,context,original,reinputs,current,spatial_source,spatial_current
"""
edit('image_admission.py',before,after)
edit('image_admission.py',"expected_pair[str(build/'parent-source/aggregate.hepta')]=G.PARENT\n    expected_pair[str(build/'parent-source/source-admission.json')]=G.PARENT_PROOF",
"expected_pair[str(build/'parent-source/aggregate.hepta')]=S.PARENT\n    expected_pair[str(build/'parent-source/source-admission.json')]=S.PARENT_PROOF\n    expected_pair[str(build/'original-spatial-source/aggregate.hepta')]=ND_PARENT\n    expected_pair[str(build/'original-spatial-source/source-admission.json')]=pin(get(build/'original-spatial-source/source-admission.json'))")
for a,b in [
 ("len(expected_pair)==89,'all89","len(expected_pair)==108,'all108"),
 ("partition['complete_core_bodies_matched']==3613","partition['complete_core_bodies_matched']==3618"),
 ("('source',package/'compose.py',['--parent',build/'parent-source/aggregate.hepta','--output',build/'source']),","('source',package/'basis-nd3613/compose.py',['--parent',build/'parent-source/aggregate.hepta','--output',build/'original-spatial-source']),\n        ('logmath-source',package/'compose.py',['--parent',build/'original-spatial-source/aggregate.hepta','--output',build/'source']),"),
 ("'--name','class-index-nd3613','--prefix','class_index_nd3613'","'--name','class-index-nd3618','--prefix','class_index_nd3618'"),
 ("'all five complete actual stages'","'all six complete actual stages'"),
 ("report['profile']=='class-index-nd3613' and report['complete_core_bodies_matched']==3613","report['profile']=='class-index-nd3618' and report['complete_core_bodies_matched']==3618"),
 ("'class_index_nd3613_'+str(i)","'class_index_nd3618_'+str(i)"),
 ("outer['complete_input_count']==79,'all79","outer['complete_input_count']==96,'all96"),
 ("outer['sample_count']==48","outer['sample_count']==59"),
 ("source=SOURCE,native=NATIVE,pair=PAIR,functions=3613,units_per_build=31,products_per_build=100,resource_samples=48","source=SOURCE,native=NATIVE,pair=PAIR,functions=3618,units_per_build=31,products_per_build=100,resource_samples=59"),
 ("all_five_phase_terminals=phase_records","all_six_phase_terminals=phase_records,all_original_spatial_negative_controls=spatial_controls"),
]:edit('image_admission.py',a,b)
# Prefix: keep the entire original spatial/NaN/Saved proof predicates as another explicit layer.
p='public_image_prefix.py'
for a,b in [
 ("resource['whole_3613_runtime_built']","resource['whole_3618_runtime_built']"),
 ("pair['functions']==3613","pair['functions']==3618"),
 ("build['functions']==3613","build['functions']==3618"),
]:edit(p,a,b)
edit(p,"    current_proof=proof\n    need(proof['source']==SOURCE",r"""    current_proof=proof
    need(proof['status']=='PASS_COMPLETE_SPATIAL_LOGSOFTMAX_SOURCE_CORRECTION_ONLY' and
         proof['source']==SOURCE and proof['functions']==3618 and proof['all_inputs_unchanged'] and
         proof['proof']['whole_parent_inverse'] and proof['proof']['all3618_original_SSA_checks'] and
         proof['proof']['complete_dense_source_envelope'] and proof['proof']['parent']==ND_PARENT and
         proof['proof']['unchanged_original_functions']==3610 and len(proof['proof']['added'])==5 and
         set(proof['proof']['replacements'])=={'softmax_group','softmax_forward_group','back_softmax_group'} and
         proof['proof']['all18_original_ND_functions_unchanged'] and
         len(proof['negative_controls'])==16 and all(c['status']=='REJECTED' for c in proof['negative_controls']) and
         len(proof['proof']['complete_original_ND_negative_controls'])==19 and
         all(c['status']=='REJECTED' for c in proof['proof']['complete_original_ND_negative_controls']) and
         proof['proof']['spatial_input_ranks']==[3,4] and proof['proof']['class_axis']==1 and
         not proof['numerically_qualified'] and not proof['numerical_qualification_transferred'],
         'whole corrected arithmetic source and every original control')
    proof=json.loads(admit(a.build_output/'build/original-spatial-source/source-admission.json'))
    need(proof['proof']==current_proof['proof']['complete_original_ND_producer_replay'] and
         proof['negative_controls']==current_proof['proof']['complete_original_ND_negative_controls'],
         'actual complete original N-D producer and proof identity')
    need(proof['source']==ND_PARENT""")
# Source gate: execute all original public96/public48 controls, then both complete source inverse layers.
s='source_check.py'
edit(s,"    for name,row in derived.items():inverse(files['basis-public96/'+name],files[name],row)",
"""    for name,row in derived.items():
        original_target=files['basis-spatial192/'+name] if name in ('image_admission.py','public_image_prefix.py') else files[name]
        inverse(files['basis-public96/'+name],original_target,row)
    successor=json.loads(files['logmath-public-inverses.json'])
    need(set(successor)=={'image_admission.py','public_image_prefix.py','source_check.py'},'three whole image/source admission adaptations only')
    for name,row in successor.items():inverse(files['basis-spatial192/'+name],files[name],row)""")
edit(s,"need(len(G.source_inputs())==13,'whole current source producer inputs')","need(len(G.source_inputs())==22,'whole current source producer inputs')")
edit(s,"'whole-public-inverses.json'):\n        damaged=dict(files)","'whole-public-inverses.json','logmath-public-inverses.json','joint-source/graft.py','basis-spatial192/source_check.py'):\n        damaged=dict(files)")
edit(s,"whole_current_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in derived.items()},","whole_current_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in derived.items()},\n        whole_successor_file_inverses={n:dict(original=r['original'],derived=r['derived'],edits=len(r['edits'])) for n,r in successor.items()},")
# Exact forward and reverse entire files; never only hash replacement.
inv={}
for n,ee in changes.items():
 a=old[n];b=files[n];actual=a
 for e in ee:
  assert actual.count(e['before'])==e['count'],(n,e['before'])
  actual=actual.replace(e['before'],e['after'])
 assert actual==b,n
 for e in reversed(ee):
  assert actual.count(e['after'])==e['count'],(n,e['after'])
  actual=actual.replace(e['after'],e['before'])
 assert actual==a,n
 inv[n]=dict(original=pin(a),derived=pin(b),whole_original_inverse=True,edits=ee)
files['logmath-public-inverses.json']=js(inv)
assert set(inv)=={'image_admission.py','public_image_prefix.py','source_check.py'}
for n in ('driver.py','native.py','compare.py','run_native.py','fixed_reference_admission.py','public_wire.py','current_runtime_process.py','basis-resource.py','cases.json','make_cases.py','reference-lock.json','whole-public-inverses.json'):
 assert files[n]==old[n],n
files['README.md']="""# Original public192 on corrected N-D3618\n\nThe complete original 192 cases, 384 successful backward cycles, 2,850 snapshots, 12 public fields, all 9,444 protocol frames and exact comparison rules are unchanged. Driver, native observation, comparison, resource wrapper, transport and fixed-reference admission remain byte exact. Only the complete image/source admission layers change, with three full-file forward/inverse records. Every original public96/public48 source gate remains executable, and the current cold reader independently regenerates NaN3595, original N-D3613 and corrected N-D3618 with all source controls.\n\nThis exact image is source a5a01d…902b / native dd3b5130…84002 / pair 7f9051…93d4. Its two fresh builds contain 31 units and all 100 products, 108 complete paired inputs, 96 resource inputs and 59 actual resource samples. Six entire phase requests, compiler/linker streams, original budgets and final full inventory rereads remain mandatory. The original native64ee/pure651b failure is retained. New public numerical qualification requires this successor's actual native observations and unchanged pure comparison; no old result or paused private14/Owner qualification is transferred.\n"""
native_manifest=json.loads(old['native-source-manifest.json'])
native_manifest['files']={n:pin(v) for n,v in sorted(files.items())}
files['native-source-manifest.json']=js(native_manifest)
source_manifest=dict(om);source_manifest['files']={n:pin(v) for n,v in sorted(files.items())}
files['source-manifest.json']=js(source_manifest)
OUT.mkdir(parents=True,exist_ok=False)
for n,v in files.items():
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v);p.chmod(0o644)
 if n.endswith('.py'):ast.parse(v,filename=n)
raw=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n').encode()
assert len(raw)<4194304,('unchanged source capsule bound',len(raw))
z=gzip.compress(raw,mtime=0);(ROOT/'capsule.json.gz').write_bytes(z)
(ROOT/'package-summary.json').write_text(js(dict(files=len(files),plain=pin(raw),gzip=pin(z),inverses={k:len(v['edits']) for k,v in inv.items()},source=SOURCE,native=NATIVE,pair=PAIR)))
print((ROOT/'package-summary.json').read_text())
