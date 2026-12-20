"""Complete inherited controller gate and explicit audit-tail report-binding inverse."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result
def check(root):
    root=Path(root)
    need(root.is_dir() and not root.is_symlink(),'ordinary successor source root')
    basis_names={'run.py','basis-run.py','primary-inverse.json','source_check.py',
                 'process-supervisor.py','supervise.py','source-lock.json'}
    own={'run.py','audit_tail_admission.py','source_check.py','successor-inverse.json',
         'process-supervisor.py','supervise.py','binding.json','source-lock.json'}
    names=own|{'basis/'+name for name in basis_names}
    need(not any(p.is_symlink()for p in root.rglob('*'))
         and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,
         'closed complete15 source package')
    lock=json.loads((root/'source-lock.json').read_bytes())
    need({row['path']for row in lock['files']}==names-{'source-lock.json'},'exact14-member source lock')
    for row in lock['files']:
        path=root/row['path'];st=path.lstat();raw=path.read_bytes()
        need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o644
             and pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete source bytes and original0644')
        if path.suffix=='.py':compile(raw,str(path),'exec')
    inherited=module(root/'basis/source_check.py','original480_primary_source_check').check(root/'basis')
    need(inherited['status']=='PASS_SOURCE_ONLY' and inherited['source_files']==7
         and inherited['whole_inverse_edits']==9 and inherited['whole_original_functions']==8
         and inherited['original14_limits_unchanged'] and inherited['original_supervisor_unchanged']
         and inherited['deadline_seconds']==1200,'entire unchanged predecessor source gate')
    old=(root/'basis/run.py').read_bytes();new=(root/'run.py').read_bytes()
    inverse=json.loads((root/'successor-inverse.json').read_bytes())
    need(pin(old)==inverse['basis']==dict(bytes=15518,sha256='a14d943dc9f43336e889a047e53b1115921cc9603d703ddfc78f7f7603c6e6af')
         and pin(new)==inverse['derived'],'complete actual predecessor/successor identity')
    current=old.decode()
    for edit in inverse['edits']:
        need(current.count(edit['before'])==1,'single complete successor forward anchor')
        current=current.replace(edit['before'],edit['after'],1)
    need(current.encode()==new,'whole successor derivation')
    for edit in reversed(inverse['edits']):
        need(current.count(edit['after'])==1,'single complete successor reverse anchor')
        current=current.replace(edit['after'],edit['before'],1)
    need(current.encode()==old and len(inverse['edits'])==11,'whole11-edit predecessor inverse')
    trees=[ast.parse(raw)for raw in(old,new)]
    unchanged=('need','pin','encode','identity','read','module','recorded_input','admit_paired','admit_primary_diagnostic')
    for name in unchanged:
        nodes=[next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name)for tree in trees]
        need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),
             'complete unchanged predecessor function '+name)
    limits=lambda tree:[ast.dump(n,include_attributes=False)for n in tree.body if isinstance(n,ast.Assign)
                       and any(isinstance(t,ast.Name)and t.id=='LIMITS'for t in n.targets)]
    need(limits(trees[0])==limits(trees[1]),'all original14 limits unchanged')
    mains=[next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')for tree in trees]
    observe=lambda node:[ast.dump(n,include_attributes=False)for n in ast.walk(node)
                         if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all']
    need(observe(mains[0])==observe(mains[1]) and len(observe(mains[1]))==1,'unchanged full480 observation call')
    calls=[n.func.id for n in ast.walk(mains[1])if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)]
    need('admit_paired'not in calls and 'admit_primary_diagnostic'not in calls,
         'new report schema uses distinct successor admission without claiming old physical custody')
    text=new.decode()
    need("module('scan480_audit_tail_admission',Path(__file__).resolve().parent/'audit_tail_admission.py').admit(sys.modules[__name__])"in text,
         'exact explicit complete successor report admission')
    for literal in("diagnostic_only=True,public31_gate_passed=False","historical_desktop_physical_admission_reexecuted=False",
                    "desktop_job_status='UNKNOWN'","desktop_job_restarted=False","production_native_qualified=False","original35_qualified=False"):
        need(literal in text,'preserved diagnostic-only boundary '+literal)
    for name in('process-supervisor.py','supervise.py'):
        need((root/name).read_bytes()==(root/'basis'/name).read_bytes(),'entire unchanged supervisor '+name)
    need(pin((root/'process-supervisor.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
         'original complete9586 supervisor')
    supervisor=ast.parse((root/'supervise.py').read_bytes())
    budgets=[n.args[2].value for n in ast.walk(supervisor)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)
             and n.func.attr=='execute'and len(n.args)>=3 and isinstance(n.args[2],ast.Constant)]
    need(budgets==[1200],'original1200 supervisor budget')
    binding=json.loads((root/'binding.json').read_bytes())
    need(binding['scope']=='PRIMARY_NEW_HOST_DIAGNOSTIC' and binding['desktop9e83_status']=='UNKNOWN',
         'separate successor host qualification')
    return dict(schema='scan3924.audit-tail.primary-source.v1',status='PASS_SOURCE_ONLY',
        scope='PRIMARY_NEW_HOST_DIAGNOSTIC',source_files=15,whole_inverse_edits=11,
        inherited_complete_source_gate=inherited,whole_unchanged_functions=9,
        original14_limits_unchanged=True,original_supervisors_unchanged=True,deadline_seconds=1200,
        original480_observer_unchanged=True,original_fixed_reference_unchanged=True,
        desktop9e83_status='UNKNOWN',production_qualification_granted=False,native_executed=False,
        reference_reexecuted=False,basis=pin(old),derived=pin(new))
