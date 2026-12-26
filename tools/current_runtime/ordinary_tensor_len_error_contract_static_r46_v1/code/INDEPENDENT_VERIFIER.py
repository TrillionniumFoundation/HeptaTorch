"""Independent whole-client verifier for the scalar length error text."""
import ast,copy,hashlib
def verify(before,after):
    def extract(raw):
        tree=ast.parse(raw)
        classes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="Tensor"]
        assert len(classes)==1,"one real Tensor class"
        methods=[n for n in classes[0].body if isinstance(n,ast.FunctionDef) and n.name=="__len__"]
        assert len(methods)==1,"one length method"
        n=methods[0];lines=raw.splitlines(keepends=True)
        a=sum(map(len,lines[:n.lineno-1]));b=sum(map(len,lines[:n.end_lineno]))
        return n,a,b,raw[a:b]
    old,a,b,whole_old=extract(before);new,c,d,whole_new=extract(after)
    assert before[:a]==after[:c] and before[b:]==after[d:],"all non-length bytes unchanged"
    assert len(old.body)==len(new.body)==3 and not old.decorator_list and not new.decorator_list
    assert len(old.args.args)==1 and old.args.args[0].arg=="self"
    expected_old=b'    def __len__(self):\n        shape = self.shape\n        if not shape:\n            raise TypeError("len() is undefined for a scalar Tensor")\n        return shape[0]\n'
    expected_new=b'    def __len__(self):\n        shape = self.shape\n        if not shape:\n            raise TypeError("len() of a 0-d tensor")\n        return shape[0]\n'
    assert whole_old==expected_old and whole_new==expected_new,"complete independent expected bodies"
    normalized=copy.deepcopy(new)
    constants=[n for n in ast.walk(normalized) if isinstance(n,ast.Constant) and n.value=="len() of a 0-d tensor"]
    assert len(constants)==1
    constants[0].value="len() is undefined for a scalar Tensor"
    assert ast.dump(old,include_attributes=False)==ast.dump(normalized,include_attributes=False),"only exception text"
    assert before[:a]+whole_new+before[b:]==after and after[:c]+whole_old+after[d:]==before
    def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
    return dict(before=pin(before),after=pin(after),method_before=pin(whole_old),method_after=pin(whole_new),
        full_forward_inverse=True,one_shape_observation=True,exception_type_and_control_unchanged=True,
        all_other_client_bytes_unchanged=True,HIA_changed=False)
