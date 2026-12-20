#!/usr/bin/env python3
"""Prepare v4 from complete original v4 and portable v3 through whole path inverses."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os
HERE=Path(__file__).resolve().parent
PARENT='/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3'
ORIGINAL='/tmp/HeptaTorch-scan3924-native-H-v2'
SOURCE='/tmp/HeptaTorch-scanad3924-common-graph-H-v2'
BASE='/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis'
INDEX=dict(bytes=1312,sha256='1f378f6698ab08c1974760d82b8746cc4f7549949c9f17864333a949c93dd863')
def helpers():
 raw=(HERE/'prepare-rank5-source.py').read_bytes()
 original=json.loads((HERE/'entry-source-index.json').read_bytes())
 assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==original['files']['prepare-rank5-source.py']
 spec=importlib.util.spec_from_file_location('complete_original_rank5_preparation_helpers',HERE/'prepare-rank5-source.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
HELPER='''def verify_portable_tracked_leaf_derivation():
    binding_raw=read(HERE/'portable-binding.json');binding=json.loads(binding_raw)
    need(set(binding)=={'schema','tree_root','parent_root','parent_source_index','parent_preparation','original_v4_source_index'}
         and binding['schema']=='scan3924.portable-tracked-leaf-binding.v4','closed complete portable v4 binding')
    tree=Path(binding['tree_root'])
    need(tree.is_absolute()and tree.is_dir()and not tree.is_symlink()
         and PARENT==Path(binding['parent_root'])and ORIGINAL==tree/'tmp/HeptaTorch-scan3924-native-H-v2',
         'actual restored immutable tree and fresh portable v3 parent')
    need(binding['original_v4_source_index']==dict(bytes=1312,sha256='1f378f6698ab08c1974760d82b8746cc4f7549949c9f17864333a949c93dd863'),
         'entire original10 v4 source identity')
    basis=NEW/'portable-basis';old_index=read(basis/'source-index.json',binding['original_v4_source_index']);old=json.loads(old_index)
    need(len(old['files'])==9 and {p.name for p in basis.iterdir()}==set(old['files'])|{'source-index.json'},'closed complete original10 v4 source')
    for name,want in old['files'].items():read(basis/name,want)
    preparation_raw=read(PARENT/'portable-preparation.json',binding['parent_preparation']);parent=json.loads(preparation_raw)
    need(parent['status']=='PASS_COMPLETE_ORIGINAL_V3_AND_PORTABLE_PARENT_DERIVATION'
         and parent['source_files']==11 and parent['original_source_files']==9
         and parent['source_index']==binding['parent_source_index']and parent['input_tree']==str(tree)
         and parent['source_root']==str(PARENT)and parent['original_HIA_bodies_unchanged']
         and parent['original31_placement_unchanged']and parent['original14_limits_unchanged']
         and parent['original_phase_seconds']==1200 and not parent['old_physical_qualification_transferred'],
         'entire portable parent derivation and every original limit')
    read(PARENT/'source/source-index.json',binding['parent_source_index'])
    old_parent_index=read(PARENT/'portable-basis/source-index.json',dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39'))
    old_parent=json.loads(old_parent_index)
    need(len(old_parent['files'])==8 and {p.name for p in(PARENT/'portable-basis').iterdir()}==set(old_parent['files'])|{'source-index.json'},'closed whole original9 v3 parent source')
    for name,want in old_parent['files'].items():read(PARENT/'portable-basis'/name,want)
    before=read(basis/'check.py');after=read(HERE/'check.py');proof=json.loads(read(HERE/'portable-check-inverse.json'))
    need(pin(before)==proof['basis']and pin(after)==proof['derived']and len(proof['edits'])==10,'complete current checker and exact10 portability edits')
    text=before.decode()
    for edit in proof['edits']:
        need(text.count(edit['before'])==edit['count']==1,'one exact portable v4 forward edit');text=text.replace(edit['before'],edit['after'],1)
    need(text.encode()==after,'whole portable v4 checker forward equality')
    for edit in reversed(proof['edits']):
        need(text.count(edit['after'])==edit['count']==1,'one exact portable v4 inverse edit');text=text.replace(edit['after'],edit['before'],1)
    need(text.encode()==before,'entire original v4 checker recovered')
    trees=[ast.parse(raw)for raw in(before,after)]
    names=('need','pin','encode','ident','read','save','module','closed','verify_patch','derive_unit')
    for name in names:
        nodes=[next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
        need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'complete unchanged original v4 helper '+name)
    for name in('before.hepta','after.hepta','inverse.json','parent-check.py','parent-build-paired.py'):
        need(read(HERE/name)==read(basis/name),'whole unchanged HIA and original parent '+name)
    return dict(schema='scan3924.portable-tracked-leaf-source-path-inverse.v4',binding=pin(binding_raw),basis=pin(before),derived=pin(after),
        whole_original_inverse=True,explicit_checker_path_literals=2,checker_inverse_edits=10,unchanged_original_helpers=list(names),
        parent_source_index=binding['parent_source_index'],parent_preparation=pin(preparation_raw),original_v4_source_index=pin(old_index),
        original_v3_source_index=pin(old_parent_index),original_HIA_and_limits_preserved=True,old_physical_qualification_transferred=False)

'''
def prepare(restored,parent,basis,output):
 G=helpers();need,pin,enc,read,save,apply,paths=G.need,G.pin,G.enc,G.read,G.save,G.apply,G.paths
 restored=Path(restored).resolve(strict=True);parent=Path(parent).resolve(strict=True);basis=Path(basis).resolve(strict=True);output=Path(output).absolute()
 restoration=json.loads(read(restored/'report.json'));tree=restored/'tree'
 need(restoration['status']=='PASS_WHOLE_IMMUTABLE_INPUT_RESTORE'and restoration['records']==177 and restoration['objects']==167 and not restoration['old_physical_qualification_transferred'],'all177 restored whole inputs')
 preparation=read(parent/'portable-preparation.json');pp=json.loads(preparation)
 need(pp['status']=='PASS_COMPLETE_ORIGINAL_V3_AND_PORTABLE_PARENT_DERIVATION'and pp['source_files']==11 and pp['source_root']==str(parent)and pp['input_tree']==str(tree),'complete portable v3 preparation')
 parent_index=read(parent/'source/source-index.json',pp['source_index']);original_index=read(basis/'source-index.json',INDEX);index=json.loads(original_index)
 need(len(index['files'])==9 and {p.name for p in basis.iterdir()}==set(index['files'])|{'source-index.json'},'closed entire original10 v4 package')
 originals={name:read(basis/name,want)for name,want in index['files'].items()};originals['source-index.json']=original_index
 binding=dict(schema='scan3924.portable-tracked-leaf-binding.v4',tree_root=str(tree),parent_root=str(parent),parent_source_index=pin(parent_index),parent_preparation=pin(preparation),original_v4_source_index=INDEX)
 source=dict(originals);source.pop('source-index.json')
 check,path_edits=paths(originals['check.py'],{PARENT:str(parent),ORIGINAL:str(tree/ORIGINAL[1:])})
 changes=[
  dict(before="read(PARENT / 'source/check.py')",after="read(PARENT / 'portable-basis/check.py')",count=1,kind='entire_original_v3_checker_custody'),
  dict(before="read(PARENT / 'source/build-paired.py')",after="read(PARENT / 'portable-basis/build-paired.py')",count=1,kind='entire_original_v3_builder_custody'),
  dict(before="parent_raw_code = read(PARENT / 'source/check.py',",after="parent_raw_code = read(PARENT / 'portable-basis/check.py',",count=1,kind='whole_original_parent_source_AST'),
  dict(before='def main():\n',after=HELPER+'def main():\n',count=1,kind='complete_portable_v4_inverse_verifier'),
  dict(before='    verify_checker()\n',after='    portable_proof = verify_portable_tracked_leaf_derivation()\n    verify_checker()\n',count=1,kind='require_entire_portable_v4_inverse'),
  dict(before="'--source-lock-sha256', '7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39', '--output'",after="'--source-lock-sha256', portable_proof['parent_source_index']['sha256'], '--output'",count=1,kind='actual_whole_portable_parent_index'),
  dict(before="parent_index_raw = read(PARENT / 'source/source-index.json', dict(bytes=1174, sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39'))",after="parent_index_raw = read(PARENT / 'source/source-index.json', portable_proof['parent_source_index'])",count=1,kind='entire_actual_parent11_index'),
  dict(before='paired_builder_whole_inverse=builder_proof,all_earlier_audit_checks_and_legacy_fallback_preserved=True',after='paired_builder_whole_inverse=builder_proof,portable_tracked_leaf_path_inverse=portable_proof,all_earlier_audit_checks_and_legacy_fallback_preserved=True',count=1,kind='record_whole_portable_v4_inverse')]
 check=apply(check,changes);check_edits=path_edits+changes;need(len(check_edits)==10,'exact10 v4 source adaptations')
 source['check.py']=check;source['portable-check-inverse.json']=enc(dict(basis=pin(originals['check.py']),derived=pin(check),edits=check_edits));source['portable-binding.json']=enc(binding)
 cp=json.loads(originals['checker-inverse.json']);cp['after']=pin(check);cp['edits']+=check_edits
 whole=originals['parent-check.py'].decode()
 for e in cp['edits']:
  need(type(e['count'])is int and e['count']>0 and whole.count(e['before'])==e['count'],'whole original counted checker forward');whole=whole.replace(e['before'],e['after'],e['count'])
 need(whole.encode()==check,'complete original v3-to-v4-to-portable checker forward')
 for e in reversed(cp['edits']):
  need(whole.count(e['after'])==e['count'],'whole original counted checker reverse');whole=whole.replace(e['after'],e['before'],e['count'])
 need(whole.encode()==originals['parent-check.py'],'entire original v3 checker restored');source['checker-inverse.json']=enc(cp)
 build,build_edits=paths(originals['build-paired.py'],{p:str(tree/p[1:])for p in[ORIGINAL,SOURCE,BASE]});source['build-paired.py']=build
 bp=json.loads(originals['build-paired-inverse.json']);bp['after']=pin(build);bp['edits']+=build_edits
 need(apply(originals['parent-build-paired.py'],bp['edits'])==build,'whole original paired builder through v4 and path inverses');source['build-paired-inverse.json']=enc(bp)
 trees=[ast.parse(raw)for raw in(originals['build-paired.py'],build)]
 for name in('need','pin','js','ident','read','save','mod','main'):
  nodes=[next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
  need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'entire paired function unchanged '+name)
 need(not output.exists()and not output.is_symlink(),'fresh entire v4 source');output.mkdir(parents=True)
 for name,b in originals.items():save(output/'portable-basis'/name,b)
 newindex=enc(dict(schema=index['schema'],files={n:pin(b)for n,b in sorted(source.items())}));source['source-index.json']=newindex;need(len(source)==12,'closed original10 plus2 portable records')
 for name,b in source.items():save(output/'source'/name,b)
 proof=dict(schema='scan3924.portable-tracked-leaf-preparation.v4',status='PASS_COMPLETE_ORIGINAL_V4_AND_PORTABLE_PARENT_DERIVATION',source_files=12,original_source_files=10,source_index=pin(newindex),basis_source_index=INDEX,
  parent_source_index=pin(parent_index),parent_preparation=pin(preparation),input_tree=str(tree),source_root=str(output),parent_root=str(parent),checker=dict(before=pin(originals['check.py']),after=pin(check),edits=check_edits,whole_inverse=True),
  paired_builder=dict(before=pin(originals['build-paired.py']),after=pin(build),edits=build_edits,whole_inverse=True,all_function_AST_unchanged=True),original_HIA_bodies_unchanged=True,original31_placement_unchanged=True,
  original14_limits_unchanged=True,original_phase_seconds=1200,compiler_executed=False,native_executed=False,Torch_executed=False,old_physical_qualification_transferred=False)
 save(output/'portable-preparation.json',enc(proof));return proof
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored-inputs',type=Path,required=True);p.add_argument('--parent-root',type=Path,required=True);p.add_argument('--tracked-leaf-source',type=Path,default=HERE/'tracked-leaf-source-basis');p.add_argument('--output',type=Path,required=True);a=p.parse_args();os.umask(0o022)
 r=prepare(a.restored_inputs,a.parent_root,a.tracked_leaf_source,a.output);print(json.dumps({k:v for k,v in r.items()if k not in('checker','paired_builder')},sort_keys=True))
if __name__=='__main__':main()
