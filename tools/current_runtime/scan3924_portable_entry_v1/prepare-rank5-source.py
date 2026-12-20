#!/usr/bin/env python3
"""Derive portable v3 only through full original source and counted path inverses."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,stat
HERE=Path(__file__).resolve().parent
ORIGINAL='/tmp/HeptaTorch-scan3924-native-H-v2'
PARENT='/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2'
SOURCE='/tmp/HeptaTorch-scanad3924-common-graph-H-v2'
BASE='/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis'
INDEX=dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'regular whole source')
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'stable whole source')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole source pin '+str(p))
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'whole fresh source')
def apply(before,edits):
 text=before.decode()
 for edit in edits:
  need(text.count(edit['before'])==edit['count']==1,'one exact full source edit');text=text.replace(edit['before'],edit['after'],1)
 after=text.encode()
 for edit in reversed(edits):
  need(text.count(edit['after'])==edit['count']==1,'one exact inverse source edit');text=text.replace(edit['after'],edit['before'],1)
 need(text.encode()==before,'whole original source inverse');return after
def paths(before,mapping):
 tree=ast.parse(before);edits=[]
 for old,new in mapping.items():
  nodes=[n for n in ast.walk(tree)if isinstance(n,ast.Constant)and n.value==old];need(len(nodes)==1,'one original whole path literal')
  edits.append(dict(before=ast.get_source_segment(before.decode(),nodes[0]),after=repr(new),count=1,kind='explicit_original_path_literal'))
 after=apply(before,edits)
 class Inverse(ast.NodeTransformer):
  def visit_Constant(self,node):
   if isinstance(node.value,str)and node.value in mapping.values():return ast.copy_location(ast.Constant(next(k for k,v in mapping.items()if v==node.value)),node)
   return node
 need(ast.dump(tree,include_attributes=False)==ast.dump(Inverse().visit(ast.parse(after)),include_attributes=False),'whole AST differs only in explicit paths')
 return after,edits
HELPER='''def verify_portable_derivation():
    binding_raw=read(HERE/'portable-binding.json');binding=json.loads(binding_raw)
    need(set(binding)=={'schema','tree_root','parent_root','parent_source_index','parent_preparation','original_v3_source_index'}
         and binding['schema']=='scan3924.portable-rank5-binding.v3','closed portable v3 binding')
    root=Path(binding['tree_root'])
    need(root.is_absolute()and root.is_dir()and not root.is_symlink()
         and PARENT==Path(binding['parent_root'])and ORIGINAL==root/'tmp/HeptaTorch-scan3924-native-H-v2',
         'actual fresh parent and immutable tree paths')
    need(binding['original_v3_source_index']==dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39'),
         'entire original frozen9 v3 package identity')
    basis=NEW/'portable-basis';old_index=read(basis/'source-index.json',binding['original_v3_source_index'])
    old=json.loads(old_index)
    need(len(old['files'])==8 and {p.name for p in basis.iterdir()}==set(old['files'])|{'source-index.json'},'closed original9 v3 source')
    for name,want in old['files'].items():read(basis/name,want)
    preparation=read(PARENT/'portable-preparation.json',binding['parent_preparation']);parent=json.loads(preparation)
    need(parent['status']=='PASS_COMPLETE_ORIGINALS_AND_PATH_ONLY_DERIVATION'and parent['source_files']==15
         and parent['original_source_files']==13 and parent['source_index']==binding['parent_source_index']
         and parent['input_tree']==str(root)and parent['source_root']==str(PARENT)
         and parent['original31_units_preserved']and parent['original14_limits_preserved']
         and parent['original_phase_seconds']==1200 and not parent['old_physical_qualification_transferred'],
         'complete path-only v2 parent preparation and preserved original budgets')
    read(PARENT/'source/source-index.json',binding['parent_source_index'])
    old_parent_index=read(PARENT/'portable-basis/source-index.json',dict(bytes=1711,sha256='5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90'))
    old_parent=json.loads(old_parent_index)
    need(len(old_parent['files'])==12 and {p.name for p in (PARENT/'portable-basis').iterdir()}==set(old_parent['files'])|{'source-index.json'},'closed original13 parent source')
    for name,want in old_parent['files'].items():read(PARENT/'portable-basis'/name,want)
    before=read(basis/'check.py');after=read(HERE/'check.py');proof=json.loads(read(HERE/'portable-check-inverse.json'))
    need(pin(before)==proof['basis']and pin(after)==proof['derived']and len(proof['edits'])==9,'complete v3 checker and exact9 adaptation edits')
    text=before.decode()
    for edit in proof['edits']:
        need(text.count(edit['before'])==edit['count']==1,'one exact forward portable edit');text=text.replace(edit['before'],edit['after'],1)
    need(text.encode()==after,'whole portable checker forward')
    for edit in reversed(proof['edits']):
        need(text.count(edit['after'])==edit['count']==1,'one exact reverse portable edit');text=text.replace(edit['after'],edit['before'],1)
    need(text.encode()==before,'whole original v3 checker recovered')
    trees=[ast.parse(raw)for raw in(before,after)]
    names=('need','pin','encode','ident','read','save','module','closed','verify_patch','derive_unit')
    for name in names:
        nodes=[next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
        need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'entire unchanged original v3 helper '+name)
    for name in ('before.hepta','after.hepta','inverse.json','parent-check.py','parent-build-paired.py'):
        need(read(HERE/name)==read(basis/name),'whole unchanged HIA body/inverse and original parent '+name)
    return dict(schema='scan3924.portable-rank5-source-path-inverse.v3',binding=pin(binding_raw),basis=pin(before),derived=pin(after),
                whole_original_inverse=True,explicit_checker_path_literals=2,checker_inverse_edits=9,unchanged_original_helpers=list(names),
                parent_source_index=binding['parent_source_index'],parent_preparation=pin(preparation),original_v3_source_index=pin(old_index),
                original_v2_source_index=pin(old_parent_index),original_HIA_and_limits_preserved=True,old_physical_qualification_transferred=False)

'''
def prepare(restored,parent,basis,output):
 restored=Path(restored).resolve(strict=True);parent=Path(parent).resolve(strict=True);basis=Path(basis).resolve(strict=True);output=Path(output).absolute()
 restoration=json.loads(read(restored/'report.json'));tree=restored/'tree'
 need(restoration['status']=='PASS_WHOLE_IMMUTABLE_INPUT_RESTORE'and restoration['records']==177 and restoration['objects']==167 and not restoration['old_physical_qualification_transferred'],'all177 new physical immutable inputs')
 parent_preparation=read(parent/'portable-preparation.json');pp=json.loads(parent_preparation)
 need(pp['status']=='PASS_COMPLETE_ORIGINALS_AND_PATH_ONLY_DERIVATION'and pp['source_files']==15 and pp['source_root']==str(parent)and pp['input_tree']==str(tree),'complete actual15-source parent preparation')
 parent_index=read(parent/'source/source-index.json',pp['source_index'])
 original_index=read(basis/'source-index.json',INDEX);index=json.loads(original_index)
 need(len(index['files'])==8 and {p.name for p in basis.iterdir()}==set(index['files'])|{'source-index.json'},'closed original9 v3 source')
 originals={name:read(basis/name,want)for name,want in index['files'].items()};originals['source-index.json']=original_index
 binding=dict(schema='scan3924.portable-rank5-binding.v3',tree_root=str(tree),parent_root=str(parent),parent_source_index=pin(parent_index),parent_preparation=pin(parent_preparation),original_v3_source_index=INDEX)
 source=dict(originals);source.pop('source-index.json')
 check,path_edits=paths(originals['check.py'],{PARENT:str(parent),ORIGINAL:str(tree/ORIGINAL[1:])})
 changes=[
  dict(before="read(PARENT / 'source/build-paired.py')",after="read(PARENT / 'portable-basis/build-paired.py')",count=1,kind='whole_original_parent_builder_custody'),
  dict(before="parent_raw_code = read(PARENT / 'source/check.py',",after="parent_raw_code = read(PARENT / 'portable-basis/check.py',",count=1,kind='whole_original_parent_checker_custody'),
  dict(before='def main():\n',after=HELPER+'def main():\n',count=1,kind='complete_portable_derivation_verifier'),
  dict(before='    builder_proof = verify_builder()\n',after='    portable_proof = verify_portable_derivation()\n    builder_proof = verify_builder()\n',count=1,kind='require_entire_portable_inverse_before_original_gates'),
  dict(before="'--source-lock-sha256', '5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90', '--output'",after="'--source-lock-sha256', portable_proof['parent_source_index']['sha256'], '--output'",count=1,kind='actual_whole_portable_parent_source_index'),
  dict(before="parent_index_raw = read(PARENT / 'source/source-index.json', dict(bytes=1711, sha256='5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90'))",after="parent_index_raw = read(PARENT / 'source/source-index.json', portable_proof['parent_source_index'])",count=1,kind='whole_actual_parent15_source_reread'),
  dict(before='paired_builder_whole_inverse=builder_proof,all_earlier_audit_checks_and_legacy_fallback_preserved=True',after='paired_builder_whole_inverse=builder_proof,portable_source_path_inverse=portable_proof,all_earlier_audit_checks_and_legacy_fallback_preserved=True',count=1,kind='record_complete_portable_inverse')]
 check=apply(check,changes);check_edits=path_edits+changes;need(len(check_edits)==9,'exact9 source adaptations')
 source['check.py']=check;source['portable-check-inverse.json']=enc(dict(basis=pin(originals['check.py']),derived=pin(check),edits=check_edits))
 source['portable-binding.json']=enc(binding)
 build,build_edits=paths(originals['build-paired.py'],{p:str(tree/p[1:])for p in[ORIGINAL,SOURCE,BASE]})
 source['build-paired.py']=build;bp=json.loads(originals['build-paired-inverse.json']);bp['after']=pin(build);bp['edits']+=build_edits
 source['build-paired-inverse.json']=enc(bp)
 need(apply(originals['parent-build-paired.py'],bp['edits'])==build,'whole original paired builder through v3 and portable path inverses')
 oldtree,newtree=ast.parse(originals['build-paired.py']),ast.parse(build)
 for name in('need','pin','js','ident','read','save','mod','main'):
  nodes=[next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)for t in(oldtree,newtree)]
  need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'whole paired function unchanged '+name)
 need(not output.exists()and not output.is_symlink(),'fresh v3 source destination');output.mkdir(parents=True)
 for name,b in originals.items():save(output/'portable-basis'/name,b)
 newindex=enc(dict(schema=index['schema'],files={n:pin(b)for n,b in sorted(source.items())}));source['source-index.json']=newindex
 need(len(source)==11,'closed original9 plus binding and full checker inverse')
 for name,b in source.items():save(output/'source'/name,b)
 proof=dict(schema='scan3924.portable-rank5-preparation.v3',status='PASS_COMPLETE_ORIGINAL_V3_AND_PORTABLE_PARENT_DERIVATION',source_files=11,original_source_files=9,source_index=pin(newindex),basis_source_index=INDEX,
  parent_source_index=pin(parent_index),parent_preparation=pin(parent_preparation),input_tree=str(tree),source_root=str(output),parent_root=str(parent),
  checker=dict(before=pin(originals['check.py']),after=pin(check),edits=check_edits,whole_inverse=True),paired_builder=dict(before=pin(originals['build-paired.py']),after=pin(build),edits=build_edits,whole_inverse=True,all_function_AST_unchanged=True),
  original_HIA_bodies_unchanged=True,original31_placement_unchanged=True,original14_limits_unchanged=True,original_phase_seconds=1200,compiler_executed=False,native_executed=False,Torch_executed=False,old_physical_qualification_transferred=False)
 save(output/'portable-preparation.json',enc(proof));return proof
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored-inputs',required=True,type=Path);p.add_argument('--parent-root',required=True,type=Path);p.add_argument('--rank5-source',type=Path,default=HERE/'rank5-source-basis');p.add_argument('--output',required=True,type=Path);a=p.parse_args();os.umask(0o022)
 r=prepare(a.restored_inputs,a.parent_root,a.rank5_source,a.output);print(json.dumps({k:v for k,v in r.items()if k not in('checker','paired_builder')},sort_keys=True))
if __name__=='__main__':main()
