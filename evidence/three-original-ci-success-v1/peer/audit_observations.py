"""Pure checks of retained raw public observations; never imports Torch."""
from audit_archive import *
from collections import Counter
import gzip,importlib.util,itertools,math
WIDTH={'torch.float32':4,'torch.bool':1,'torch.int64':8,'torch.float64':8,'torch.float16':2,'torch.bfloat16':2}
FIELDS=('dtype','shape','strides','offset','numel','width','storage_bytes','physical_hex','logical_hex','version','is_view','requires_grad','is_leaf','grad_fn','has_grad','device','layout')
def module(path,name):
 raw=read(path);tree=ast.parse(raw,str(path))
 for n in ast.walk(tree):
  if isinstance(n,(ast.Import,ast.ImportFrom)):
   names=[x.name for x in n.names]if isinstance(n,ast.Import)else[n.module]
   need(not any(x and x.split('.')[0]in('torch','subprocess','ctypes','socket','requests')for x in names),'pure module imports')
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def check_snapshot(x):
 need(set(x)==set(FIELDS),'all17 actual public fields');shape=x['shape'];strides=x['strides'];width=WIDTH[x['dtype']]
 need(len(shape)==len(strides)and all(type(n)is int and n>=0 for n in shape+strides)and type(x['offset'])is int and x['offset']>=0 and x['width']==width and x['numel']==math.prod(shape),'exact finite geometry')
 raw=bytes.fromhex(x['physical_hex']);out=bytearray();need(len(raw)==x['storage_bytes'],'whole raw storage bytes')
 if math.prod(shape):
  for coord in itertools.product(*(range(n)for n in shape)):
   at=(x['offset']+sum(a*b for a,b in zip(coord,strides)))*width;need(0<=at<=len(raw)-width,'bounded original logical address');out+=raw[at:at+width]
 need(out.hex()==x['logical_hex'],'original Cartesian logical bits')
 need(type(x['version'])is int and x['version']>=0 and x['is_view']is False and x['requires_grad']is False and x['is_leaf']is True and x['grad_fn']is None and x['has_grad']is False and x['device']=='cpu'and x['layout']=='torch.strided','finite noAD public attributes')
def reference_rows(root,m,label):
 if label=='select':
  local='payload/source/tests/rankn_select_backward60003_corrected2364_recomparison_v1';base='payload/run/official/compact/payload/capture/reference';strict_name='payload/run/strict/comparison.json';count=72;lives=144;shared=1128
 else:
  local='payload/reference-repository/tests/rankn_slice_backward60004_corrected2364_reference_v1';base='payload/capture/reference';strict_name='payload/reference-comparison.json';count=132;lives=264;shared=1920
 cases=module(root/'members'/local/'cases.py',label+'_original_cases');public=module(root/'members'/local/'public_arguments.py',label+'_original_public')
 report_raw=body(root,m,base+'/report.json');report=doc(report_raw);compressed=body(root,m,base+'/observations.jsonl.gz',report['observations']);raw=gzip.decompress(compressed)
 need(raw.endswith(b'\n'),'complete JSONL terminal newline');rows=[doc(x)for x in raw.splitlines()];samples=cases.cases()
 need(len(samples)==count and len(rows)==lives and tuple(cases.FIELDS)==FIELDS,'complete original finite recipes/fields')
 need(report['cases']==count and report['calls']==lives and report['snapshots']==8*lives and report['fields']==136*lives and report['captured_exceptions']==0 and report['population_sha256']==cases.digest(samples),'original population report')
 need(report['torch_version']=='2.15.0+cpu'and report['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'and report['cpu_capability']=='AVX2'and report['threads']==report['interop_threads']==1,'actual fixed official package/CPU')
 need(report['operator_schema']==public.OPERATOR_SCHEMA and report['native_executed']is False,'direct public operator')
 need(report['environment_before']==report['environment_after']and report['complete_environment_unchanged']is True,'whole original environment report equality')
 wheel=report['wheel']['wheel'];need(wheel['bytes']==209530490 and wheel['sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3','original fixed wheel')
 counts=Counter();versions={};domains=Counter();exceptions=Counter();all_errors=[]
 for i,row in enumerate(rows):
  sample=samples[i//2]
  need(row['input']==sample and row['input_sha256']==cases.digest(sample)and row['release_order']==cases.RELEASE_ORDERS[i%2]and row['status']=='captured'and row['operator_schema']==public.OPERATOR_SCHEMA,'entire original row/recipe/order')
  need(len(row['observations'])==5 and row['snapshots']==8 and row['fields']==136,'all stages and snapshots')
  need([e['stage']for e in row['observations']]==['source-created','copied','source-mutated','output-mutated','survivor'],'ordered original lifecycle')
  for e in row['observations']:
   need(set(e['snapshots'])==set(e['identities']),'all live identities')
   for role,x in e['snapshots'].items():
    check_snapshot(x);counts['snapshots']+=1;counts['fields']+=17;versions.setdefault(e['stage']+'/'+role,Counter())[str(x['version'])]+=1
   identities=list(e['identities'].values())
   for x in identities:need(set(x)=={'python_object','storage_data_ptr','storage_bytes'},'literal public identity fields')
   if len(identities)==2:
    x,y=identities;counts['relations']+=1;need(x['python_object']!=y['python_object'],'distinct actual public objects')
    if x['storage_bytes']and y['storage_bytes']:need(x['storage_data_ptr']!=y['storage_data_ptr'],'original independent nonempty storage')
    else:counts['empty_relations']+=1
  errors=public.recipes(sample);need(len(row['errors'])==len(errors),'all ordinary argument observations');unchanged=cases.digest(row['observations'][3]['snapshots'])
  for observed,wanted in zip(row['errors'],errors):
   need(observed['input']==wanted and observed['live_tensors_unchanged']is True and observed['live_before_sha256']==observed['live_after_sha256']==unchanged,'literal argument and unchanged live tensors')
   if wanted['relation']==public.SHARED:
    need(observed['status']=='error'and observed['exception_type']==wanted['expected_exception']and isinstance(observed['message'],str),'shared exception type/text')
    counts['shared_errors']+=1;exceptions[observed['exception_type']]+=1
   else:domains[wanted['relation']]+=1
   all_errors.append(observed)
  need(row['first_public_object_released']is True and row['all_public_objects_released']is True,'both complete release orders')
 coverage=public.coverage(samples)
 need((counts['snapshots'],counts['fields'],counts['shared_errors'])==(8*lives,136*lives,shared)and coverage['shared_error_observations']==shared and coverage['public_argument_observations']==len(all_errors),'all independent raw counts')
 strict=doc(body(root,m,strict_name))
 need(strict['actual_reference_report']==report and strict['status']=='PASS_FINITE_STRICT17_NUMERIC_PUBLIC_REFERENCE_COMPARISON'and strict['differences']==[]and strict['recipes']==count and strict['lifecycles']==lives and strict['snapshots']==counts['snapshots']and strict['fields']==strict['expected_fields']==counts['fields']and strict['shared_public_error_comparisons']==shared and strict['public_argument_coverage']==coverage and strict['public_object_relations']==counts['relations']and strict['empty_storage_relations_observed_without_pointer_claim']==counts['empty_relations'],'strict original report binds full raw observations')
 need(strict['Version_exceptions']==0 and strict['byte_normalization']is False and strict['numeric_tolerance']==0 and all(strict[k]is False for k in('native_executed','Torch_executed','original_process_rerun','derivative_implemented','automatic_AD_qualified','whole_declaration_qualified')),'unchanged strict comparison/scope')
 out=dict(recipes=count,lifecycles=lives,counts=dict(counts),domains=dict(domains),exception_types=dict(exceptions),complete_raw_jsonl=fact(raw),compressed_observations=fact(compressed),report=fact(report_raw),strict_original_report=fact(body(root,m,strict_name)),versions={k:dict(v)for k,v in sorted(versions.items())},Version_exceptions=0,byte_normalization=False,numeric_tolerance=0,original_coverage=coverage,comparison_originally_reported_numeric=strict['numeric_comparison'],full_cross_native_comparison_replayed=False)
 return out,rows,strict,report,cases,public
