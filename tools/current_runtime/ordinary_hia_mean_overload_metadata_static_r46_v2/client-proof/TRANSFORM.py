import ast,copy,hashlib,re,textwrap
MEAN_ERROR_IF="                if operation == 8 and isinstance(keepdim, bool):\n                    raise TypeError(\n                        \"mean() received an invalid combination of arguments - got (keepdim=bool, ), but expected one of:\\n\"\n                        \" * (*, torch.dtype dtype = None)\\n\"\n                        \" * (tuple of ints dim, bool keepdim = False, *, torch.dtype dtype = None)\\n\")\n"
ACC_NAME_METHOD="def name(self):\n    return \"torch::autograd::AccumulateGrad\"\n"
BEFORE_SHA256="ee6033167be16befea8b5e8dc6bd5e05047e944e2935f7754db5e0ea6c309072"
PUBLIC=("_saved_self_sym_sizes","_saved_self_sym_numel","_saved_dim","_saved_keepdim")
BASE_PROPERTIES='''    @property
    def _saved_self_sym_sizes(self):
        return self._mean_saved_metadata()[0]

    @property
    def _saved_self_sym_numel(self):
        return math.prod(self._mean_saved_metadata()[0])

    @property
    def _saved_dim(self):
        return self._mean_saved_metadata()[1]

    @property
    def _saved_keepdim(self):
        return self._mean_saved_metadata()[2]
'''
OLD_MEAN_CLASSES='''class MeanBackward0(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_dim(self):
        raise AttributeError("'MeanBackward0' object has no attribute '_saved_dim'")

    @property
    def _saved_keepdim(self):
        raise AttributeError("'MeanBackward0' object has no attribute '_saved_keepdim'")


class MeanBackward1(_NativeGradNode):
    __slots__ = ()
'''
NEW_MEAN_CLASSES='''class MeanBackward0(_NativeGradNode):
    __slots__ = ()

    @property
    def _saved_self_sym_sizes(self):
        return self._mean_saved_metadata()[0]

    @property
    def _saved_self_sym_numel(self):
        return math.prod(self._mean_saved_metadata()[0])


class MeanBackward1(_NativeGradNode):
    __slots__ = ()

'''+BASE_PROPERTIES
def digest(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def transform(before):
 assert digest(before)=={"bytes":141917,"sha256":BEFORE_SHA256}
 s=before.decode();steps=[]
 def change(old,new,count):
  nonlocal s
  assert s.count(old)==count,(old,s.count(old),count)
  positions=[m.start() for m in re.finditer(re.escape(old),s)]
  previous=s;s=s.replace(old,new)
  after_positions=[p+i*(len(new)-len(old)) for i,p in enumerate(positions)]
  back=s
  for p in reversed(after_positions):
   assert back[p:p+len(new)]==new
   back=back[:p]+old+back[p+len(new):]
  assert back==previous
  steps.append({"before":old,"after":new,"count":count,"positions":positions,"after_positions":after_positions,"before_pin":digest(previous.encode()),"after_pin":digest(s.encode())})
 change(BASE_PROPERTIES,"",1)
 change(OLD_MEAN_CLASSES,NEW_MEAN_CLASSES,1)
 change('"_saved_words"','"_mean_metadata_words"',2)
 change("._saved_words","._mean_metadata_words",3)
 change("                raise TypeError(\"keepdim requires an explicit dim; use dim=None to reduce all dimensions\")",MEAN_ERROR_IF+"                raise TypeError(\"keepdim requires an explicit dim; use dim=None to reduce all dimensions\")",1)
 change("class AccumulateGrad(_NativeGradNode):\n    __slots__ = ()\n","class AccumulateGrad(_NativeGradNode):\n    __slots__ = ()\n\n    def name(self):\n        return \"torch::autograd::AccumulateGrad\"\n",1)
 after=s.encode();assert inverse(after,steps)==before
 proof=verify(before,after)
 return after,steps,proof
def inverse(after,steps):
 s=after.decode()
 for e in reversed(steps):
  assert digest(s.encode())==e["after_pin"]
  for p in reversed(e["after_positions"]):
   assert s[p:p+len(e["after"])]==e["after"]
   s=s[:p]+e["before"]+s[p+len(e["after"]):]
  assert digest(s.encode())==e["before_pin"]
 return s.encode()
def verify(before,after):
 B=ast.parse(before);A=ast.parse(after);dump=lambda n:ast.dump(n,include_attributes=False)
 classes=lambda n:{x.name:x for x in n.body if isinstance(x,ast.ClassDef)}
 bc,ac=classes(B),classes(A)
 for name,wanted in (("_NativeGradNode",set()),("MeanBackward0",set(PUBLIC[:2])),("MeanBackward1",set(PUBLIC))):
  actual={n.name for n in ac[name].body if isinstance(n,ast.FunctionDef) and n.name.startswith("_saved_")}
  assert actual==wanted,(name,actual)
 base_props={n.name:n for n in bc["_NativeGradNode"].body if isinstance(n,ast.FunctionDef) and n.name in PUBLIC}
 assert set(base_props)==set(PUBLIC)
 for name,attrs in (("MeanBackward0",PUBLIC[:2]),("MeanBackward1",PUBLIC)):
  new_props={n.name:n for n in ac[name].body if isinstance(n,ast.FunctionDef)}
  for prop in attrs:assert dump(new_props[prop])==dump(base_props[prop])
 class RenameBack(ast.NodeTransformer):
  def visit_Attribute(self,n):
   self.generic_visit(n)
   if n.attr=="_mean_metadata_words":n.attr="_saved_words"
   return n
  def visit_Constant(self,n):
   if n.value=="_mean_metadata_words":n.value="_saved_words"
   return n
 a=RenameBack().visit(copy.deepcopy(A));b=copy.deepcopy(B)
 for module in (a,b):
  for node in module.body:
   if isinstance(node,ast.ClassDef) and node.name in ("_NativeGradNode","MeanBackward0","MeanBackward1"):
    node.body=[n for n in node.body if not(isinstance(n,ast.FunctionDef) and n.name in PUBLIC)]
 acc=classes(a)["AccumulateGrad"]
 nm=next(n for n in acc.body if isinstance(n,ast.FunctionDef) and n.name=="name")
 assert dump(nm)==dump(ast.parse(ACC_NAME_METHOD).body[0])
 acc.body.remove(nm)
 expected_if=dump(ast.parse(textwrap.dedent(MEAN_ERROR_IF)).body[0])
 class RemoveNewError(ast.NodeTransformer):
  count=0
  def visit_If(self,n):
   if dump(n)==expected_if:self.count+=1;return None
   return self.generic_visit(n)
 remover=RemoveNewError();a=remover.visit(a);assert remover.count==1
 assert dump(a)==dump(b),"AST changed beyond the six declared surface repairs"
 init_before=next(n for n in bc["_NativeGradNode"].body if isinstance(n,ast.FunctionDef) and n.name=="__init__")
 init_after=next(n for n in ac["_NativeGradNode"].body if isinstance(n,ast.FunctionDef) and n.name=="__init__")
 assert dump(init_before.args)==dump(init_after.args),"private constructor ABI changed"
 assert before.count(b'"_saved_words"')==2 and before.count(b"._saved_words")==3
 assert after.count(b'"_mean_metadata_words"')==2 and after.count(b"._mean_metadata_words")==3
 return {"schema":"mean-saved-surface-AST-v1","property_owners":{"_NativeGradNode":[],"MeanBackward0":list(PUBLIC[:2]),"MeanBackward1":list(PUBLIC)},"moved_getters_exact_AST":True,"all_other_AST_equal_after_exact_internal_slot_rename":True,"constructor_arguments_unchanged":True,"internal_slot_string_renames":2,"internal_attribute_renames":3,"accumulator_name_exact_observed_text":True,"tensor_omitted_dim_boolean_keepdim_error_exact_observed_text":True,"HIA_and_native_protocol_unchanged":True}

FUNCTIONAL_BEFORE="def mean(input, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):\n    \"\"\"Reduce values with the native Tensor mean command.\"\"\"\n    return _input(input, \"mean\").mean(dim, keepdim)\n"
FUNCTIONAL_AFTER="def mean(input, dim=_REDUCTION_UNSPECIFIED, keepdim=_REDUCTION_UNSPECIFIED):\n    \"\"\"Reduce values with the native Tensor mean command.\"\"\"\n    value = _input(input, \"mean\")\n    if dim is _REDUCTION_UNSPECIFIED and isinstance(keepdim, bool):\n        raise TypeError(\n            \"mean() received an invalid combination of arguments - got (Tensor, keepdim=bool), but expected one of:\\n\"\n            \" * (Tensor input, *, torch.dtype dtype = None, Tensor out = None)\\n\"\n            \" * (Tensor input, tuple of ints dim, bool keepdim = False, *, torch.dtype dtype = None, Tensor out = None)\\n\")\n    return value.mean(dim, keepdim)\n"
def transform_functional(before):
 assert digest(before)=={"bytes":57090,"sha256":"ef68c386fc8e90c3eeac91c834baac943f03859c14516fcf1967769b8a67a8c4"}
 s=before.decode();assert s.count(FUNCTIONAL_BEFORE)==1
 pos=s.index(FUNCTIONAL_BEFORE);after=s.replace(FUNCTIONAL_BEFORE,FUNCTIONAL_AFTER).encode()
 step={"before":FUNCTIONAL_BEFORE,"after":FUNCTIONAL_AFTER,"count":1,"positions":[pos],"after_positions":[pos],"before_pin":digest(before),"after_pin":digest(after)}
 assert inverse(after,[step])==before
 B=ast.parse(before);A=ast.parse(after);dump=lambda n:ast.dump(n,include_attributes=False)
 old=next(n for n in B.body if isinstance(n,ast.FunctionDef) and n.name=="mean")
 new=next(n for n in A.body if isinstance(n,ast.FunctionDef) and n.name=="mean")
 assert dump(old)==dump(ast.parse(FUNCTIONAL_BEFORE).body[0]) and dump(new)==dump(ast.parse(FUNCTIONAL_AFTER).body[0])
 assert dump(old.args)==dump(new.args)
 A.body[A.body.index(new)]=old
 assert dump(A)==dump(B)
 return after,[step],{"only_function_changed":"mean","signature_unchanged":True,"all_other_AST_unchanged":True,"input_validation_remains_first":True,"functional_omitted_dim_boolean_keepdim_error_exact_observed_text":True}
