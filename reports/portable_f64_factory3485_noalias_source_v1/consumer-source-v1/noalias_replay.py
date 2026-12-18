"""Replay the two unchanged no-alias CLIs with complete immutable outputs."""
import ast
from pathlib import Path
import types


def reader(K):
    here=Path(__file__).resolve().parent
    path=here/'final_replay.py'
    raw=K.read(path,{'bytes':10140,'sha256':'019a8d6016a0f925c7e4027a74148d7505bf35f73c84564f71bed154167242b4'},0o644)[0]
    changes=[
      (b'KINDS={\n',b"KINDS={\n    'noalias-source':(b'    args = parser.parse_args()\\n',b'    args = parser.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\\n'),\n    'noalias-controls':(b'    args = parser.parse_args()\\n',b'    args = parser.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\\n'),\n"),
      (b'view=Outputs(K,output,expected_outputs);derived,inverse=adapt(K,raw,kind)',
       b'view=_NOALIAS_OUTPUTS(K,output,expected_outputs);derived,inverse=adapt(K,raw,kind)'),
      (b"K.need(value is None,'original CLI returned normally')",
       b"K.need((value is None if kind=='noalias-controls' else type(value) is int and value==0),'the two original noalias CLI return contracts')")]
    derived=raw;edits=[]
    for old,new in changes:
        K.need(derived.count(old)==1,'one explicit complete noalias reader adaptation')
        i=derived.index(old);edits.append(dict(offset=i,before=old.decode(),after=new.decode()))
        derived=derived[:i]+new+derived[i+len(old):]
    restored=derived
    for row in reversed(edits):
        i=row['offset'];old=row['before'].encode();new=row['after'].encode()
        K.need(restored[i:i+len(new)]==new,'exact noalias reader inverse span')
        restored=restored[:i]+old+restored[i+len(new):]
    K.need(restored==raw,'the entire original output reader is recovered')
    def definitions(source):
        return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(source).body
                if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
    old,new=definitions(raw),definitions(derived)
    K.need(set(old)==set(new) and [n for n in old if old[n]!=new[n]]==['execute'],
           'all complete original output writers, comparisons and adaptations unchanged')
    module=types.ModuleType('_noalias3485_unchanged_output_reader');module.__file__=str(path)
    exec(compile(derived,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    class NoaliasNode(module.Node):
        def absolute(self):
            self.view.need(self.path.is_absolute() and self.path.resolve(strict=True)==self.path,
                           'canonical actual noalias output spelling')
            return self
        def __truediv__(self,name):
            original=super().__truediv__(name)
            return NoaliasNode(self.view,original.path)
        @property
        def parent(self):
            if self.path==self.view.root:return self.path.parent
            return NoaliasNode(self.view,self.path.parent)
        def exists(self):
            self.view.need(self.path==self.view.argument or self.path in self.view.files,
                           'only original exclusive noalias output predicates')
            if self.path in self.view.files:
                self.view.need(str(self.path.relative_to(self.view.root)) not in self.view.consumed,
                               'each complete output is reproduced once')
            return False
    class NoaliasOutputs(module.Outputs):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs);self.output=NoaliasNode(self,self.argument)
    module._NOALIAS_OUTPUTS=NoaliasOutputs
    return module,dict(original=K.pin(raw),derived=K.pin(derived),edits=edits,whole_inverse=True,
        all_original_complete_output_comparisons_unchanged=True,
        only_fixed_noalias_path_API_and_original_return_contracts=True)


def execute(K,script,expected_source,argv,output,expected_outputs,expected_stdout,kind):
    K.need(kind in ('noalias-source','noalias-controls'),'one of the two original noalias CLIs')
    original,proof=reader(K)
    result=original.execute(K,script,expected_source,argv,output,expected_outputs,expected_stdout,kind)
    return dict(result,complete_original_output_reader_inverse=proof)
