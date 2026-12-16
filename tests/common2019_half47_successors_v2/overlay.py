"""Exact full original division-wrapper inverse plus ten explicit original slots."""
import ast,hashlib,types
from pathlib import Path
from common2019_half47_successors_v2.cases import require
SHA="f31377a5aa6450e29bb7220c1af2e0bc1fa8a5405efe04b81c48e56cf7b3aeb8"
CHANGES=[["        accepted_div=[];names=","        accepted_div=[];accepted_current=[];names="],["        def reject(driver,label,body,expected,**kwargs):\n            if label not in self.rows:","        def reject(driver,label,body,expected,**kwargs):\n            if label in self.current_ten.rows:\n                require(not kwargs and len(accepted_current)<10 and label==self.current_ten.proof['labels'][len(accepted_current)],\n                    'only the ten ordered exact original sqrt/view/alias slots change')\n                status=self.current_ten.success(driver,label,body,expected,original_entry.__globals__['WIRE'])\n                accepted_current.append(label);return status\n            if label not in self.rows:"],["not any((accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div))","not any((accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_current))"],["and accepted_fe==self.addsub.proof['same_frame_FE_labels'] and accepted_div==self.proof['labels'],","and accepted_fe==self.addsub.proof['same_frame_FE_labels'] and accepted_div==self.proof['labels']\n                and accepted_current==self.current_ten.proof['labels'],"],["all88 actual arithmetic successors","all88 prior arithmetic and10 explicit current successors"],["(self.addsub.rows,accepted_addsub),(self.addsub.fe_rows,accepted_fe),(self.rows,accepted_div))","(self.addsub.rows,accepted_addsub),(self.addsub.fe_rows,accepted_fe),(self.rows,accepted_div),(self.current_ten.rows,accepted_current))"],["len(successful)==88 and len(retained)==151","len(successful)==98 and len(retained)==141"],["exact151 refusals plus22/2/40/2/22 genuine successes with no unmatched request","exact141 refusals plus22/2/40/2/22 prior and2sqrt/4view/4alias successes with no unmatched request"],["return dict(details,actual_refusals=151","return dict(details,actual_refusals=141"],["                addsub_successor=self.addsub.proof,division_successor=self.proof)","                addsub_successor=self.addsub.proof,division_successor=self.proof,\n                actual_successful_sqrt=2,actual_successful_views=4,actual_successful_FE_views=2,\n                actual_successful_detach=2,actual_successful_data_alias=2,actual_alias_version_probes=4,\n                current_ten_successor=self.current_ten.proof)"]]
ROOT=Path(__file__).resolve().parents[2]
path=ROOT/"tests/current_runtime_half_div_successor.py";original=path.read_bytes()
require(hashlib.sha256(original).hexdigest()==SHA,"whole original division successor")
current=original
for before,after in CHANGES:
    before,after=before.encode(),after.encode()
    require(current.count(before)==1,"exact declared wrapper composition edit");current=current.replace(before,after,1)
back=current
for before,after in reversed(CHANGES):
    before,after=before.encode(),after.encode()
    require(back.count(after)==1,"exact wrapper inverse edit");back=back.replace(after,before,1)
require(back==original,"entire original division module restored")
def defs(raw):
    tree=ast.parse(raw)
    return{n.name:ast.dump(n,include_attributes=False)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=defs(original),defs(current)
require(a.keys()==b.keys()and{n for n in a if a[n]!=b[n]}=={"Successor"},"only the explicit wrapper composition class changes")
def methods(raw):
    c=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)and n.name=="Successor")
    return{n.name:ast.dump(n,include_attributes=False)for n in c.body if isinstance(n,ast.FunctionDef)}
a,b=methods(original),methods(current)
require(a.keys()==b.keys()and{n for n in a if a[n]!=b[n]}=={"wrap_entry"},"all previous arithmetic admission/numerical/Owner functions unchanged")
module=types.ModuleType("explicit_half47_ten_division_wrapper");module.__file__=str(path)
exec(compile(current,str(path)+"::ten-explicit-slots","exec",dont_inherit=True,optimize=0),module.__dict__)
class Overlay:
    def __init__(self,prior,current_ten):
        self.prior=prior;self.current_ten=current_ten
        require(Path(prior.wrap_entry.__code__.co_filename).resolve()==path,"actual unchanged predecessor wrapper")
    def __getattr__(self,name):return getattr(self.prior,name)
    def wrap_entry(self,entry):return module.Successor.wrap_entry(self,entry)
