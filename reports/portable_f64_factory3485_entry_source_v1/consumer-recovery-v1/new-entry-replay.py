"""Replay the unchanged entry producer through the original complete output reader."""
import ast
from pathlib import Path
import types


def reader(K):
    path=Path(__file__).resolve().parent/'final_replay.py'
    raw=K.read(path,{'bytes':10140,'sha256':'019a8d6016a0f925c7e4027a74148d7505bf35f73c84564f71bed154167242b4'},0o644)[0]
    changes=[
      (b'KINDS={\n',b"KINDS={\n    'entry-source':(b'    args = parser.parse_args()\\n',b'    args = parser.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\\n'),\n"),
      (b'view=Outputs(K,output,expected_outputs);derived,inverse=adapt(K,raw,kind)',
       b'view=_ENTRY_OUTPUTS(K,output,expected_outputs);derived,inverse=adapt(K,raw,kind)'),
      (b"K.need(value is None,'original CLI returned normally')",
       b"K.need(type(value) is int and value==0,'original entry CLI returned its actual zero exit code')")]
    derived=raw;edits=[]
    for before,after in changes:
        K.need(derived.count(before)==1,'one exact entry replay adaptation')
        at=derived.index(before);edits.append(dict(offset=at,before=before.decode(),after=after.decode()))
        derived=derived[:at]+after+derived[at+len(before):]
    restored=derived
    for row in reversed(edits):
        at=row['offset'];before=row['before'].encode();after=row['after'].encode()
        K.need(restored[at:at+len(after)]==after,'exact entry replay inverse span')
        restored=restored[:at]+before+restored[at+len(after):]
    K.need(restored==raw,'complete original final replay reader inverse')
    def definitions(source):
        return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(source).body
                if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
    before,after=definitions(raw),definitions(derived)
    K.need(set(before)==set(after) and [n for n in before if before[n]!=after[n]]==['execute'],
           'all original output comparisons, writer classes, and adaptation functions unchanged')
    module=types.ModuleType('_entry3485_original_output_reader');module.__file__=str(path)
    exec(compile(derived,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    class EntryNode(module.Node):
        def absolute(self):
            self.view.need(self.path.is_absolute() and self.path.resolve(strict=True)==self.path,
                           'canonical original entry output spelling')
            return self
        def __truediv__(self,name):
            original=super().__truediv__(name)
            return EntryNode(self.view,original.path)
        @property
        def parent(self):
            if self.path==self.view.root:return self.path.parent
            return EntryNode(self.view,self.path.parent)
        def exists(self):
            self.view.need(self.path==self.view.argument or self.path in self.view.files,
                           'only original exclusive entry output predicates')
            if self.path in self.view.files:
                self.view.need(str(self.path.relative_to(self.view.root)) not in self.view.consumed,
                               'entry producer may create each complete output only once')
            return False
    class EntryOutputs(module.Outputs):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs);self.output=EntryNode(self,self.argument)
    module._ENTRY_OUTPUTS=EntryOutputs
    return module,dict(original=K.pin(raw),derived=K.pin(derived),edits=edits,whole_inverse=True,
        complete_original_output_comparison_unchanged=True,only_new_entry_path_API=True)


def execute(K,script,expected_source,argv,output,expected_outputs,expected_stdout):
    original,proof=reader(K)
    result=original.execute(K,script,expected_source,argv,output,expected_outputs,expected_stdout,'entry-source')
    return dict(result,complete_original_output_reader_inverse=proof)
