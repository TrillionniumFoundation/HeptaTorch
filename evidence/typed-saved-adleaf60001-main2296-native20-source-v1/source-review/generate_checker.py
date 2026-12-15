#!/usr/bin/env python3
"""Derive a source-only checker with explicit main2296 inputs; never activate product stages."""
from pathlib import Path
import argparse, hashlib, json, difflib, ast

def pin(s):
    if isinstance(s,str):s=s.encode()
    return dict(bytes=len(s),sha256=hashlib.sha256(s).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(s)).encode()+b'\0'+s).hexdigest())

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args()
    parent=json.loads((a.root/'inputs/old-artifacts.json').read_bytes())['check_integration_v4.py']['text']
    text=parent.replace('saved_adleaf60001','saved_adleaf60001_main2296').replace('typed-saved-adleaf60001-native20','typed-saved-adleaf60001-main2296-native20')
    text=text.replace('Source-only complete SavedADleaf60001 same-run20 interface checker.', 'Source-only complete fixed-main2296 SavedADleaf60001 original20 integration checker.')
    replacements=[('==79','==82'),('all79','all82'),('complete79','complete82'),('complete79','complete82'),('available=79','available=82'),('==31','==34'),('actual31','actual34'),('derived=31','derived=34'),('whole24native/3pure unchanged','whole27native/3pure unchanged'),('entire27 native source census','entire30 native source census'),('original_native_sources=24','original_native_sources=27'),("root/'compare_saved_adleaf20_template.py'","root/'inputs/comparison-template.py'"),('complete79 acyclic','complete82 acyclic'),('exact81','exact84'),('len(triggers)==81','len(triggers)==84')]
    for before,after in replacements:text=text.replace(before,after)
    start=text.index(' # Existing reports establish interfaces only')
    end=text.index(' result=dict(',start)
    tail=r''' # The same finite report schema is checked as source. No old native report activates this workflow.
 imain=next(n for n in ast.parse(files[base+'/integrated.py']).body if isinstance(n,ast.FunctionDef)and n.name=='main');literal={}
 for n in imain.body:
  if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ('expected','expected_gradients'):
   need(isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='dict','literal complete expected census')
   literal[n.targets[0].id]={kw.arg:ast.literal_eval(kw.value)for kw in n.value.keywords}
 ctree=ast.parse(records['comparison'])
 ec=next(n for n in ctree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='EXPECTED_COUNTS')
 complete_counts={kw.arg:ast.literal_eval(kw.value)for kw in ec.value.keywords}
 need(complete_counts==literal['expected'],'every strict comparator count preserved in the integrator')
 need(literal['expected_gradients']==dict(observations=1030,present=830,absent=200,snapshot_fields=14110,public_identity_relations=4425,public_relation_fields=17700,binding_identity_relations=170,binding_relation_fields=680,gradient_access_fields=1190,backward_leaf_fields=2380),'entire original gradient denominator, no new observation claimed')
 need(const(records['comparison'],'FIELDS')==('shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last','dtype','element_width','is_view','base_is_none'),'complete exact17 field order')
 need(const(records['comparison'],'RELATION_FIELDS')==('same_tensor','same_storage','left_version','right_version'),'all directed relation values retained')
 need(functions(records['comparison'])==functions(original['comparison']),'all current-main strict comparison functions byte-identical')
 need(records['original_comparison_whole_inverse']==original['comparison_inverse'],'full current-main comparison inverse preserved')
 need(records['native_files']['fixed-inputs.json']==original['official']['reference/fixed-inputs.json']['text'],'same whole20 native and official plan')
 need(pin(records['native_files']['fixed-inputs.json'])==dict(bytes=14316,sha256='77d2d102d32ce405b85bbe2998c5aee6e6b1756237239b96ddb898fa9720cd30',git_blob_sha1='a4dc8d555e200b0094add93c44dfcb4c2736b4c6'),'immutable original20 recipe population')
 need(generation['source']==original['fixed_product']==const(files[base+'/admission.py'],'SOURCE'),'whole main2296 source identity')
 need(lock['functions']==2296 and lock['units']==42 and lock['dual_compile_link_processes']==86 and lock['full_artifacts']==132,'distinct main2296 build population')
 need(all(lock[k]is None for k in ('actual_SOURCE','actual_first_cold','actual_second_cold','actual_pair','actual_ELF','actual_native20','actual_pure20','actual_reference20','actual_comparison')),'all future actual stages stay null')
 need('result[\'native\']=={k:elf[k]for k in (\'bytes\',\'sha256\')}'in files[base+'/admission.py'],'two-field pair identity and separate whole executable retained')
 need('actual_native_artifact_records'in files[base+'/admission.py']and'complete_receipts'in files[base+'/admission.py'],'complete physical pair/receipt binding retained')
 # Installation/custody commands are unchanged except their independent run directory.
 parent_wf=original['parent_workflow']
 def stage(text,title):
  a=text.index('      - name: '+title+'\n');b=text.find('      - name: ',a+10)
  return text[a:]if b<0 else text[a:b]
 run_old='typed-saved-adleaf60001-native20-ci';run_new='typed-saved-adleaf60001-main2296-native20-ci'
 preserved=[]
 for title in ('Install fixed official Torch and copy a complete independent interpreter','Collect20 original SavedVariable lifetimes under private custody','Report every original case and its exact observed Versions','Run all20 original native Saved lifetimes under the original supervisor','Replay every original frame and complete Owner without native execution','Compare all original20 full17 snapshots Saved events and directed four-field relations'):
  original_stage=stage(parent_wf,title);current_stage=stage(wf,title)
  need(current_stage.replace(run_new,run_old)==original_stage,('whole immutable original stage apart from output namespace',title));preserved.append(dict(stage=title,before=pin(original_stage),after=pin(current_stage)))
 need('timeout-minutes: 180'in wf and'--only-index'not in wf,'original finite whole20 workflow and resource duration')
 need(records['native_files']['original-process.py']==(repo/'tests/current_runtime_process.py').read_text(),'complete original supervisor body')
 need('m.execute(command,out/\'process\',2400,cwd=HERE)'in records['native_files']['run-native-supervised.py'],'original native supervisory limit retained')
 need('resource.RLIMIT_AS' in records['native_files']['native/qualify.py'] and '512<<20'in records['native_files']['native/qualify.py'],'original native resource and disk gates retained')
 for field in ('schema','status'):
  need(field in records['native_files']['native/qualify.py'],'original complete report shape')
'''
    text=text[:start]+tail+text[end:]
    text=text.replace('existing_report_schema_only=', 'frozen_report_schema_only=').replace('scope.saved-adleaf60001.same-run20.static-interface-check.v1','runtime.main2296.saved-adleaf60001.same-run20.static-interface-check.v1')
    text=text.replace('all_original20_numeric_Owner_and620_controls_unchanged=True,','all_original20_numeric_Owner_and620_controls_unchanged=True,\n  six_original_protocol_expectations_preserved=pin(records[\'native_files\'][\'current-main-protocol-proof.json\']),whole_original_stages=preserved,')
    compile(text,'check_integration.py','exec',dont_inherit=True,optimize=0)
    target=a.root/'check_integration.py'
    with target.open('x')as f:f.write(text)
    aa,bb=parent.splitlines(keepends=True),text.splitlines(keepends=True);changes=[]
    for tag,i,j,k,l in difflib.SequenceMatcher(a=aa,b=bb,autojunk=False).get_opcodes():
        if tag!='equal':changes.append(dict(before_start=i,before_end=j,after_start=k,after_end=l,before=''.join(aa[i:j]),after=''.join(bb[k:l])))
    forward,reverse=aa[:],bb[:]
    for e in reversed(changes):
        forward[e['before_start']:e['before_end']]=e['after'].splitlines(keepends=True)
        reverse[e['after_start']:e['after_end']]=e['before'].splitlines(keepends=True)
    assert ''.join(forward)==text and ''.join(reverse)==parent
    inverse=dict(before=parent,after=text,before_pin=pin(parent),after_pin=pin(text),line_edits=changes,whole_forward_inverse=True)
    (a.root/'checker-whole-inverse.json').write_text(json.dumps(inverse,sort_keys=True,indent=2)+'\n')
    data=json.loads((a.root/'inputs/original-inputs.json').read_bytes())
    comparison=data['comparison'];line=next(x for x in comparison.splitlines()if x.startswith('ELF_SHA='))
    (a.root/'inputs/comparison-template.py').write_text(comparison.replace(line,'ELF_SHA=None'))
    print(json.dumps(dict(status='PASS_SOURCE_CHECKER_DERIVATION',checker=pin(text),whole_edits=len(changes)),sort_keys=True))

if __name__=='__main__':main()
