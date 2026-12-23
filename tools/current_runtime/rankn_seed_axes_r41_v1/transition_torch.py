#!/usr/bin/env python3
"""Actual pinned Torch counterpart to the two former domain-refusal cases."""
import argparse,importlib,json,sys,types
from pathlib import Path
def module(name,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 P=Path(__file__).absolute().parent;M=module('actual_oracle_helpers',P/'torch_reference.py');D=module('exact_original_inputs',P/'transition_inputs.py')
 M.need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site and __debug__,'actual -I -B Torch execution')
 M.need(a.repository.is_absolute()and a.output.is_absolute()and not a.output.exists(),'fresh absolute result')
 for path in(Path(__file__).absolute(),P/'torch_reference.py',P/'transition_inputs.py'):M.read(path)
 cases,pins=D.load(a.repository)
 for name,pin in pins.items():M.read(Path(name),pin['sha256'])
 prefix=Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/lib/python3.12/site-packages/torch')
 M.read(prefix/'__init__.py','7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db')
 M.read(prefix/'_C.cpython-312-x86_64-linux-gnu.so','b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0')
 torch=importlib.import_module('torch');M.need(torch.__version__=='2.15.0+cpu'and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','same actual Torch build')
 M.need(Path(torch.__file__).resolve()==prefix/'__init__.py'and Path(torch._C.__file__).resolve()==prefix/'_C.cpython-312-x86_64-linux-gnu.so','same actual imports')
 torch.set_num_threads(1);M.need(torch.backends.cpu.get_cpu_capability()=='AVX512','original CPU capability')
 a.output.mkdir(parents=True,exist_ok=False);M.save(a.output/'request.json',{'cases':cases,'source_pins':pins,'inputs_before':M.watch.copy()});rows=[]
 for case in cases:
  rank=case['rank'];base,view=M.create(torch,case['original_case']['right'],rank,True);view.retain_grad()
  first=torch.ones(case['first_shape'],dtype=torch.float64);M.need(M.pack(first)==case['first_hex'],'original first seed bytes');view.backward(first,retain_graph=True)
  leaf,retained=base.grad,view.grad;initial={'right_base':M.snap(leaf),'right':M.snap(retained)}
  held=[(retained,M.snap(retained))]
  seed_base,seed=M.create(torch,case['original_case']['seed'],rank,False)
  M.need(M.pack(seed_base)==case['original_case']['seed']['data_hex'],'exact original raw storage including unused NaNs')
  del seed_base
  before={'base':M.snap(base),'view':M.snap(view),'first':M.snap(first),'seed':M.snap(seed)}
  events=[]
  for index,incoming in enumerate((seed,first)):
   view.backward(incoming,retain_graph=index==0)
   M.need(base.grad is leaf and view.grad is not held[-1][0],'leaf and retained identities')
   for obj,old in held:M.need(M.snap(obj)==old,'held retained aliases unchanged')
   events.append({'right_base':M.snap(base.grad),'right':M.snap(view.grad),'incoming':'original_strided_seed'if index==0 else'original_ones_retry'})
   held.append((view.grad,M.snap(view.grad)))
   M.need({'base':M.snap(base),'view':M.snap(view),'first':M.snap(first),'seed':M.snap(seed)}==before,'forward and seed preserved')
  row={'id':case['id'],'case':case,'initial':initial,'events':events,'seed':before['seed'],'status':'PASS','initial_gradients_preserved_as_aliases':True,'seed_parent_reference_dropped':True}
  rows.append(row);M.save(a.output/'cases'/case['id']/'result.json',row);print(json.dumps({'id':case['id'],'status':'PASS'}),flush=True)
 for path,meta in list(M.watch.items()):M.read(Path(path),meta['sha256']);M.need(M.watch[path]==meta,'complete inputs unchanged')
 reference={'schema':'heptatorch.rankn-seed-axes.domain-transition.actual-torch2.r41.v1','cases':rows,'native_results_used':False,'source_pins':pins}
 rp=M.save(a.output/'reference.json',reference)
 report={'status':'PASS_ACTUAL_TORCH2','cases':2,'passed':2,'reference':rp,'inputs_after':M.watch,'torch_version':torch.__version__,'torch_git_version':torch.version.git_version,'cpu_capability':torch.backends.cpu.get_cpu_capability(),'num_threads':torch.get_num_threads(),'all_inputs_unchanged':True,'complete_installation_revalidated':False,'source_geometry_is_original_fixed_prefix':True,'native_executions':0}
 ppin=M.save(a.output/'report.json',report);print(json.dumps({'status':report['status'],'reference':rp,'report':ppin}),flush=True)
if __name__=='__main__':main()
