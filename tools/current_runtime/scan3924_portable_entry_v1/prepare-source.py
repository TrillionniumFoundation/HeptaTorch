#!/usr/bin/env python3
"""Derive an isolated source gate by explicit full-file path inverses; preserve every original gate."""
import argparse,ast,hashlib,json,os,stat
from pathlib import Path
SOURCE_PREFIX='/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2/source/'
SOURCE_INDEX={'bytes':1711,'sha256':'5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90'}
OLD='/tmp/HeptaTorch-scan3924-native-H-v2'
OLD_SOURCE='/tmp/HeptaTorch-scanad3924-common-graph-H-v2'
OLD_PARTITION='/tmp/HeptaTorch-scan3924-complete31-carry-H-v1/actual/partition'
PARENT='/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta'
CANONICAL='/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta'
MATH='/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta'
BASE='/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary complete source')
 b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'stable complete source')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole frozen source pin')
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'complete fresh source output')
def apply(before,edits):
 s=before.decode()
 for e in edits:
  need(s.count(e['before'])==e.get('count',1),'exact full forward anchor');s=s.replace(e['before'],e['after'],e.get('count',1))
 after=s.encode();r=s
 for e in reversed(edits):
  need(r.count(e['after'])==e.get('count',1),'exact full reverse anchor');r=r.replace(e['after'],e['before'],e.get('count',1))
 need(r.encode()==before,'whole original source inverse');return after
def path_edits(before,mapping):
 tree=ast.parse(before);text=before.decode();edits=[]
 for old,new in mapping.items():
  nodes=[n for n in ast.walk(tree)if isinstance(n,ast.Constant)and n.value==old]
  need(len(nodes)==1,'one exact known path literal '+old)
  edits.append(dict(before=ast.get_source_segment(text,nodes[0]),after=repr(new),count=1,kind='explicit_original_path_literal'))
 after=apply(before,edits)
 class Inverse(ast.NodeTransformer):
  def visit_Constant(self,node):
   if isinstance(node.value,str)and node.value in set(mapping.values()):
    return ast.copy_location(ast.Constant(next(k for k,v in mapping.items()if v==node.value)),node)
   return node
 need(ast.dump(tree,include_attributes=False)==ast.dump(Inverse().visit(ast.parse(after)),include_attributes=False),'entire AST differs only at declared path literals')
 return after,edits
PARENT_HELPER = '''PORTABLE_PARENT_PROOF = None

def portable_parent_gate():
    global PORTABLE_PARENT_PROOF
    binding_raw = read(HERE / 'portable-parent-binding.json')
    binding = json.loads(binding_raw)
    need(set(binding) == {'schema', 'tree_root', 'original', 'derived', 'edits'}
         and binding['schema'] == 'scan3924.portable-parent-paths.v1', 'closed explicit parent path binding')
    root = Path(binding['tree_root'])
    need(root.is_absolute() and root.is_dir() and not root.is_symlink(), 'actual isolated restored input tree')
    expected = [
        '/tmp/HeptaTorch-scan3924-native-H-v2',
        '/tmp/HeptaTorch-scanad3924-common-graph-H-v2',
        '/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta',
        '/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta',
        '/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta',
    ]
    need(OLD == root / expected[0][1:]
         and OLD_SOURCE == root / expected[1][1:] / 'generated/aggregate.hepta'
         and OLD_PARTITION == root / 'tmp/HeptaTorch-scan3924-complete31-carry-H-v1/actual/partition',
         'complete current and parent paths share one restored tree')
    before = read(HERE / 'parent-check.py',
        dict(bytes=12194, sha256='e8b81cbf7beb4474389c13bb581324ba9150e747780276fb2f4373e8d024178f'))
    after = read(HERE / 'portable-parent-check.py')
    need(pin(before) == binding['original'] and pin(after) == binding['derived'],
         'both complete actual parent gate identities')
    old_tree = ast.parse(before)
    edits = []
    for old in expected:
        nodes = [n for n in ast.walk(old_tree) if isinstance(n, ast.Constant) and n.value == old]
        need(len(nodes) == 1, 'one whole original parent path literal')
        edits.append(dict(before=ast.get_source_segment(before.decode(), nodes[0]),
                          after=repr(str(root / old[1:])), count=1, kind='explicit_original_path_literal'))
    need(edits == binding['edits'], 'only the five explicit original parent path constants')
    text = before.decode()
    for edit in edits:
        need(text.count(edit['before']) == 1, 'one forward parent path anchor')
        text = text.replace(edit['before'], edit['after'], 1)
    need(text.encode() == after, 'entire relocated parent gate including every original predicate')
    for edit in reversed(edits):
        need(text.count(edit['after']) == 1, 'one reverse parent path anchor')
        text = text.replace(edit['after'], edit['before'], 1)
    need(text.encode() == before, 'entire original parent gate recovered')
    PORTABLE_PARENT_PROOF = dict(binding=pin(binding_raw), original=pin(before), derived=pin(after),
        explicit_path_literals=5, whole_forward_equal=True, whole_reverse_equal=True,
        all_original_predicates_preserved=True, old_physical_qualification_transferred=False)
    return module(HERE / 'portable-parent-check.py', 'audit_tail_portable_complete_parent_gate')

'''
def prepare(restored,output):
 restored=Path(restored).resolve(strict=True);output=Path(output).absolute()
 restoration=json.loads(read(restored/'report.json'))
 need(restoration['status']=='PASS_WHOLE_IMMUTABLE_INPUT_RESTORE'and restoration['records']==177
      and restoration['objects']==167 and not restoration['old_physical_qualification_transferred'],'complete new physical immutable input restore')
 tree=restored/'tree';mapping=restoration['mapping']
 def fixed(path):
  need(path in mapping,'declared complete immutable source '+path)
  row=mapping[path];p=Path(row['path']);need(p==tree/path[1:],'complete mapped input path')
  b=read(p,row);need(stat.S_IMODE(p.stat().st_mode)==row['mode'],'fixed original source mode');return b
 index_raw=fixed(SOURCE_PREFIX+'source-index.json');need(pin(index_raw)==SOURCE_INDEX,'entire source13 index')
 index=json.loads(index_raw);need(len(index['files'])==12,'whole original source13')
 originals={n:fixed(SOURCE_PREFIX+n)for n in index['files']}
 for n,b in originals.items():need(pin(b)==index['files'][n],'complete original source13 member')
 originals['source-index.json']=index_raw
 need(not output.exists()and not output.is_symlink(),'fresh isolated source root');output.mkdir(parents=True)
 need(pin(originals['parent-check.py'])==dict(bytes=12194,sha256='e8b81cbf7beb4474389c13bb581324ba9150e747780276fb2f4373e8d024178f'),'whole original parent gate')
 relocated=lambda p:str(tree/p[1:])
 paths={p:relocated(p)for p in [OLD,OLD_SOURCE,PARENT,CANONICAL,MATH]}
 parent,parent_edits=path_edits(originals['parent-check.py'],paths)
 source=dict(originals);source.pop('source-index.json')
 source['portable-parent-check.py']=parent
 source['portable-parent-binding.json']=enc(dict(schema='scan3924.portable-parent-paths.v1',tree_root=str(tree),original=pin(originals['parent-check.py']),derived=pin(parent),edits=parent_edits))
 check,check_edits=path_edits(originals['check.py'],{
  OLD:relocated(OLD),OLD_SOURCE+'/generated/aggregate.hepta':relocated(OLD_SOURCE+'/generated/aggregate.hepta'),OLD_PARTITION:relocated(OLD_PARTITION)})
 changes=[
  dict(before='def main():\n',after=PARENT_HELPER+'def main():\n',count=1,kind='complete_parent_path_inverse_verifier'),
  dict(before="parent_checker = module(OLD / 'strict31-package-v3/check.py', 'audit_tail_unchanged_parent_gate')",after='parent_checker = portable_parent_gate()',count=1,kind='execute_whole_path_only_parent_gate'),
  dict(before="sys.argv = [str(OLD / 'strict31-package-v3/check.py'), '--partition', str(OLD_PARTITION),",after="sys.argv = [str(HERE / 'portable-parent-check.py'), '--partition', str(OLD_PARTITION),",count=1,kind='actual_parent_module_argv_identity'),
  dict(before='paired_builder_whole_inverse=builder_proof, checker_whole_inverse=checker_proof,',after='paired_builder_whole_inverse=builder_proof, checker_whole_inverse=checker_proof,\n                  portable_parent_path_inverse=PORTABLE_PARENT_PROOF,',count=1,kind='record_full_parent_path_inverse')
 ]
 check=apply(check,changes);check_edits+=changes;source['check.py']=check
 cp=json.loads(originals['check-inverse.json']);cp['derived']=pin(check);cp['edits']+=check_edits
 source['check-inverse.json']=enc(cp)
 need(apply(originals['v1-check.py'],cp['edits'])==check,'whole old v1 checker through original layout and explicit path successor')
 build,build_edits=path_edits(originals['build-paired.py'],{p:relocated(p)for p in[OLD,OLD_SOURCE,BASE]})
 source['build-paired.py']=build
 bp=json.loads(originals['build-paired-inverse.json']);bp['derived']=pin(build);bp['edits']+=build_edits
 source['build-paired-inverse.json']=enc(bp)
 need(apply(originals['parent-build-paired.py'],bp['edits'])==build,'whole original builder retained through all complete inverses')
 old_tree,new_tree=ast.parse(originals['build-paired.py']),ast.parse(build)
 for name in ['need','pin','js','ident','read','save','mod','main']:
  a=next(n for n in old_tree.body if isinstance(n,ast.FunctionDef)and n.name==name)
  b=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef)and n.name==name)
  need(ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False),'entire paired function AST unchanged '+name)
 need(source['before.hepta']==originals['before.hepta']and source['after.hepta']==originals['after.hepta']
      and source['layout.py']==originals['layout.py']and source['layout-plan.json']==originals['layout-plan.json'],'all HIA and full layout semantics unchanged')
 new_index=enc(dict(schema=index['schema'],files={n:pin(b)for n,b in sorted(source.items())}))
 source['source-index.json']=new_index
 need(len(source)==15,'exact original13 plus parent module and path-binding record')
 for n,b in source.items():save(output/'source'/n,b)
 for n,b in originals.items():save(output/'portable-basis'/n,b)
 proof=dict(schema='scan3924.portable-source-preparation.v1',status='PASS_COMPLETE_ORIGINALS_AND_PATH_ONLY_DERIVATION',basis_source_index=SOURCE_INDEX,source_index=pin(new_index),source_files=15,original_source_files=13,unchanged_originals=[n for n in originals if n in source and source[n]==originals[n]],parent_gate=dict(before=pin(originals['parent-check.py']),after=pin(parent),edits=parent_edits,whole_inverse=True),current_checker=dict(before=pin(originals['check.py']),after=pin(check),edits=check_edits,whole_inverse=True),paired_builder=dict(before=pin(originals['build-paired.py']),after=pin(build),edits=build_edits,whole_inverse=True,all_function_AST_unchanged=True),input_tree=str(tree),source_root=str(output),source_package=str(output/'source'),original31_units_preserved=True,original14_limits_preserved=True,original_phase_seconds=1200,source_gate_executed=False,compiler_executed=False,native_executed=False,reference_reexecuted=False,numerical_qualification=False,old_physical_qualification_transferred=False)
 save(output/'portable-preparation.json',enc(proof));return proof
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restored-inputs',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args();os.umask(0o022)
 p=prepare(a.restored_inputs,a.output);print(json.dumps({k:v for k,v in p.items()if k not in('parent_gate','current_checker','paired_builder','unchanged_originals')},sort_keys=True))
if __name__=='__main__':main()
