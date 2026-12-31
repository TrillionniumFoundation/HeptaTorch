import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
import zlib
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

K=json.loads('{\n  "endpoints": {\n    "current": {\n      "cold": {\n        "build_report": {\n          "bytes": 109235,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/cold/build.json",\n          "sha256": "e2845b376112cadf632498771cdff311746f2e77f0445eb9b0523e8a71186275"\n        },\n        "candidate": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/candidate",\n        "native": {\n          "bytes": 16773120,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/cold/heptatorch",\n          "sha256": "da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d"\n        },\n        "source_index": {\n          "bytes": 20719,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/COMPOSITION_INDEX.json",\n          "sha256": "7bf71a71aa30d82d1ecc296f27daf1c2e5c5ef47c6803e5d3e5a229c9b44ba24"\n        },\n        "supervised_report": {\n          "bytes": 193769,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/REPORT.json",\n          "sha256": "53c5059066078c23653e8aa8ec7169dc2f2d1eb82ecf077c62a41bce1f6c57a2"\n        }\n      },\n      "machine": {\n        "bytes": 284891,\n        "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-machine-readback-actual-v1/REPORT.json",\n        "sha256": "0b97c3f0368681810d6281805a48d380b333ff80db72c7fb0c707bef28d1dbf1"\n      },\n      "source_index": {\n        "bytes": 42021,\n        "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json",\n        "sha256": "7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"\n      }\n    },\n    "legacy": {\n      "cold": {\n        "build_report": {\n          "bytes": 108947,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1/cold/build.json",\n          "sha256": "ca0aec1e3879e3213d09be29007bcd3cf1039168942c9d27f6a7abc0da69c35a"\n        },\n        "candidate": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/candidate",\n        "native": {\n          "bytes": 16777216,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1/cold/heptatorch",\n          "sha256": "91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a"\n        },\n        "source_index": {\n          "bytes": 20715,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/COMPOSITION_INDEX.json",\n          "sha256": "babe9c813d71a1b881139d21f35cef39872f447ce6cf5574a320fbc1b318f849"\n        },\n        "supervised_report": {\n          "bytes": 158690,\n          "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1/REPORT.json",\n          "sha256": "6b609cada815f7e3414d382fe0fd92dd05422ddf7a6989144c19e033e423b723"\n        }\n      }\n    }\n  },\n  "installation_reader": {\n    "bytes": 7229,\n    "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-comparison-controls-v1/repository/tests/r54_smallint_classify_v1/installation_readback.py",\n    "sha256": "b52522bffb5aa6b80fd320b00ea0ff0cd32c7411100630fd7c754308e0f8558b"\n  },\n  "matching_client14": {\n    "heptatorch/__init__.py": {\n      "bytes": 3133,\n      "sha256": "c6ce783c5682a95c8242123d61b943da3fd5523e564659b5808995088ba1dbb6"\n    },\n    "heptatorch/_functional.py": {\n      "bytes": 57526,\n      "sha256": "b83dd0fcb255823fda965a8c9a579928b2b9cb0dfb30e42371944c89fcc8024e"\n    },\n    "heptatorch/_functional_binary.py": {\n      "bytes": 7180,\n      "sha256": "4305fa3d933ccbde247557fc9891ecf5effdda21144f94c3b33068d86b8053ed"\n    },\n    "heptatorch/_functional_complex.py": {\n      "bytes": 268,\n      "sha256": "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"\n    },\n    "heptatorch/_functional_ops.py": {\n      "bytes": 2411,\n      "sha256": "4da20906dc5e7319d63844799efb47ac5c00e677bb90b24c4637e61f484787c1"\n    },\n    "heptatorch/_functional_partition.py": {\n      "bytes": 9086,\n      "sha256": "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"\n    },\n    "heptatorch/_functional_selection.py": {\n      "bytes": 733,\n      "sha256": "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"\n    },\n    "heptatorch/_grad_mode.py": {\n      "bytes": 3980,\n      "sha256": "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"\n    },\n    "heptatorch/_hooks.py": {\n      "bytes": 1834,\n      "sha256": "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"\n    },\n    "heptatorch/_native.py": {\n      "bytes": 18709,\n      "sha256": "4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026"\n    },\n    "heptatorch/_rankn.py": {\n      "bytes": 6812,\n      "sha256": "8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919"\n    },\n    "heptatorch/_tensor.py": {\n      "bytes": 199374,\n      "sha256": "05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"\n    },\n    "heptatorch/nn.py": {\n      "bytes": 90407,\n      "sha256": "6a285a974788b705847b8ef38465a5194a38e4195b3d07617ee69f9f337a4777"\n    },\n    "heptatorch/optim.py": {\n      "bytes": 40904,\n      "sha256": "9a2dcc67e973fbf9e4da252f8ba987931b68f0c7a98f350aaa796b9b379f18ca"\n    }\n  },\n  "original_fixed208_plan": {\n    "bytes": 116999,\n    "sha256": "73844d89688747d81ab054271bfbe500e7b0c2cdf3e09207a8a7f43a6df109ce"\n  },\n  "original_repository": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-comparison-controls-v1/repository",\n  "pip_install": {\n    "bytes": 158892,\n    "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/fresh-pip-install.json",\n    "sha256": "a421befe11b9021fab813e9b668f3796abcafbb193bce1809f45419b209bdd96"\n  },\n  "populations": {\n    "copy112": 112,\n    "fixed208": 208\n  },\n  "python": {\n    "bytes": 31062600,\n    "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/prefix/bin/python3.12",\n    "sha256": "4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"\n  },\n  "roles": {\n    "copy112-current": {\n      "backend": "native",\n      "client": "source",\n      "endpoint": "current",\n      "entry_policy": "current",\n      "family": "copy112",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-copy112-current-v1",\n      "reference_role": "copy112-torch"\n    },\n    "copy112-legacy": {\n      "backend": "native",\n      "client": "source",\n      "endpoint": "legacy",\n      "entry_policy": "legacy",\n      "family": "copy112",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-copy112-legacy-v1",\n      "reference_role": "copy112-torch"\n    },\n    "copy112-matching": {\n      "backend": "native",\n      "client": "matching-copy",\n      "endpoint": "current",\n      "entry_policy": "current",\n      "family": "copy112",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-copy112-matching-v1",\n      "reference_role": "copy112-torch"\n    },\n    "copy112-torch": {\n      "backend": "torch",\n      "client": "source",\n      "endpoint": "current",\n      "entry_policy": "reference",\n      "family": "copy112",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-copy112-torch-v1",\n      "reference_role": null\n    },\n    "fixed208-current": {\n      "backend": "native",\n      "client": "source",\n      "endpoint": "current",\n      "entry_policy": "current",\n      "family": "fixed208",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-fixed208-current-v1",\n      "reference_role": "fixed208-torch"\n    },\n    "fixed208-legacy": {\n      "backend": "native",\n      "client": "source",\n      "endpoint": "legacy",\n      "entry_policy": "legacy",\n      "family": "fixed208",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-fixed208-legacy-v1",\n      "reference_role": "fixed208-torch"\n    },\n    "fixed208-torch": {\n      "backend": "torch",\n      "client": "source",\n      "endpoint": "current",\n      "entry_policy": "reference",\n      "family": "fixed208",\n      "output": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-fixed208-torch-v1",\n      "reference_role": null\n    }\n  },\n  "root": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-probe-controls-v1",\n  "wheel": {\n    "bytes": 209530490,\n    "path": "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-reference-environment-v3/archives/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl",\n    "sha256": "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"\n  }\n}\n')
def need(ok, message):
 if not ok:raise ValueError(message)

def module(path, name, expected=None):
 raw=read(path,expected);value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),'exec'),value.__dict__);return value

def exact_request(q, manifest):
 need(type(q)is dict and set(q)=={'schema','role','ready','controls','reference'},'closed probe request')
 need(q['schema']=='r54.copy-phase64.explicit-probe-request.v1'and q['role']in K['roles'],'fixed probe role')
 need(q['ready']is True,'genuine reference result is still unbound')
 need(q['controls']['path']==K['root']+'/CONTROLS.json','exact installed control manifest')
 role=K['roles'][q['role']]
 need(manifest['schema']=='r54.copy-phase64.explicit-probe-controls.v1'and manifest['root']==K['root']+'/payload','complete probe manifest')
 need(manifest['families']=={'copy112':112,'fixed208':208}and manifest['original_fixed208_plan']==K['original_fixed208_plan'],'unchanged original208 population')
 if role['backend']=='torch':need(q['reference']is None,'fresh Torch reference has no inherited reference')
 else:
  need(type(q['reference'])is dict and set(q['reference'])=={'path','bytes','sha256'},'complete genuine reference result')
  need(q['reference']['path']==K['roles'][role['reference_role']]['output']+'/REPORT.json','same-family actual reference only')
 return role

def validate_environment(payload):
 factory=module(payload/'environment/BIND_GENUINE_REFERENCE_ENVIRONMENT.py','probe_original_environment_factory')
 original=json.loads(read(payload/'environment/BINDING_REQUEST.ready.json'))
 def whole(row):return read(row['path'],row)
 output=factory.derive(whole,original)
 need(len(output)==8,'all eight unchanged genuine environment binding products')
 reproduced={}
 for name,raw in output.items():
  path=factory.K['output']+'/'+name
  need(read(path,pin(raw))==raw,'whole original actual environment binding product: '+path)
  reproduced[path]=pin(raw)
 return dict(factory=pin(read(payload/'environment/BIND_GENUINE_REFERENCE_ENVIRONMENT.py')),
  original_request=pin(read(payload/'environment/BINDING_REQUEST.ready.json')),
  all_eight_products_equal=reproduced,complete_original_derive_executed=True,
  Torch_executed_by_binding=False,probe_qualification=None)

def validate_endpoint(payload, role):
 endpoint=role['endpoint'];cold=K['endpoints'][endpoint]['cold']
 helper='helpers/page_stack_current_build.py'if endpoint=='current'else'helpers/current_build.py'
 build=module(payload/helper,'probe_complete_original_build_adapter')
 strict=types.SimpleNamespace(need=need,read=read,pin=pin,module=module)
 bound=build.prepare(K['original_repository'],payload/'endpoints'/endpoint,cold,strict)
 result=bound.bind(cold['build_report']['path'],cold['native']['path'],bound.SOURCE_SHA256,
  str(Path(cold['candidate'])/'source82/tools/current_runtime/source/runtime.hepta'))
 need(result['complete_cold_build_bound']is True,'complete original fourteen-bound sixty-five-child cold gate')
 for path,row in {**result['bound_inputs'],**result['build_artifacts']}.items():read(path,row)
 machine=None
 if endpoint=='current':
  mrow=K['endpoints'][endpoint]['machine'];machine=json.loads(read(mrow['path'],mrow))
  need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['units_decoded']==64
   and machine['source_index']==K['endpoints'][endpoint]['source_index']and machine['native']==cold['native']
   and machine['original65']==cold['build_report']and machine['all14_limits_unchanged']is True
   and machine['whole_stack_longest_path_recomputed']is True,'complete actual current machine and stack endpoint')
  r=machine['complete_machine_proof'];compressed=read(r['compressed']['path'],r['compressed'])
  z=zlib.decompressobj();decoded=z.decompress(compressed,16<<20)+z.flush()
  need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==r['decoded'],'whole current machine proof, exact single stream')
  need(decoded.decode('utf-8').encode('utf-8')==decoded,'complete machine proof UTF8')
  json.loads(decoded);del compressed,decoded
 source_clients={name[len('client14/'):]:row for name,row in result['files'].items()if name.startswith('client14/')}
 need(len(source_clients)==14,'complete fourteen source client modules')
 if role['client']=='source':
  client=str(Path(cold['candidate'])/'client14');tree(client,source_clients)
 elif role['client']=='matching-copy':
  need(endpoint=='current','matching client uses the actual current image')
  client=str(payload/'matching-client14');tree(client,K['matching_client14'])
  relation=json.loads(read(payload/'MATCHING_CLIENT_RELATION.json'))
  need(relation['ordinary_client14']==source_clients and relation['matching_client14']==K['matching_client14'],'explicit complete two-client relation')
  current_tensor=read(Path(cold['candidate'])/'client14/heptatorch/_tensor.py',source_clients['heptatorch/_tensor.py'])
  matching_tensor=read(payload/'matching-client14/heptatorch/_tensor.py',K['matching_client14']['heptatorch/_tensor.py'])
  def tensor_to(raw):
   text=raw.decode();lines=text.splitlines(keepends=True);node=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef)and n.name=='Tensor')
   method=next(n for n in node.body if isinstance(n,ast.FunctionDef)and n.name=='to')
   return ''.join(lines[method.lineno-1:method.end_lineno]).encode()
  need(tensor_to(current_tensor)==tensor_to(matching_tensor),'whole public Tensor.to is identical for both current clients')
  need(all(source_clients[n]==K['matching_client14'][n]for n in source_clients if n!='heptatorch/_tensor.py'),'other thirteen modules identical')
 else:raise ValueError('unknown client endpoint')
 return cold,client,dict(endpoint=endpoint,source_index=cold['source_index'],supervised_report=cold['supervised_report'],
  native=cold['native'],all_original_build_predicates=True,complete_client14=source_clients,
  active_client14=client,active_matching_client14=K['matching_client14']if role['client']=='matching-copy'else None,
  current_machine=K['endpoints'][endpoint].get('machine'),
  complete_executed_toolchain_relation=result.get('complete_executed_toolchain_relation'),
  native_executed=False,probe_qualification=None)

def read_installation(payload, actual, report):
 reader=module(K['installation_reader']['path'],'probe_original_installation_readback',K['installation_reader'])
 projection={'complete_immutable_installation':report['immutable_installation'],'full_wheel_and_installation_custody':False}
 value=reader.read(actual,projection)
 need(value['status']=='PASS_COMPLETE_IMMUTABLE_INSTALLATION_READBACK'and value['immutable_files']==12567,'entire original installation readback')
 for name,row in value['all_captured_members'].items():
  raw=read(Path(actual)/name,row)
  if name.endswith('.gz'):
   z=zlib.decompressobj(31);decoded=z.decompress(raw)+z.flush()
   need(z.eof and not z.unused_data and not z.unconsumed_tail,'one complete original gzip member without trailing data')
   del decoded
 return dict(original_reader=K['installation_reader'],explicit_field_projection=projection,
  complete_original_predicates=value,strict_single_gzip_EOF=True)

def validate_reference(payload, row, role):
 raw=read(row['path'],row);record=json.loads(raw)
 reference_role=K['roles'][role['reference_role']];base=Path(reference_role['output'])
 need(record['status']=='PASS_GENUINE_REFERENCE_OBSERVATION'and record['role']==role['reference_role']
  and record['case_count']==K['populations'][role['family']]and record['backend']=='torch'
  and record['controls']==q['controls']and record['original_worker_timeout_seconds']==330,'same exact complete genuine reference role')
 process_raw=read(record['process']['path'],record['process']);process=json.loads(process_raw)
 expected=worker_argv(payload,reference_role,base,K['endpoints']['current']['cold'],K['endpoints']['current']['cold']['candidate']+'/client14')
 need(process['argv']==expected and process['env']==CHILD_ENV and process['exit_code']==0
  and process['stdout_EOF']is True and process['stderr_EOF']is True and process['timed_out']is False,'actual isolated reference argv, executable, CPU environment and full terminal')
 read(process['stdout']['path'],process['stdout']);need(read(process['stderr']['path'],process['stderr'])==b'','actual clean reference stderr')
 need(record['actual']['path']==str(base/'actual/REPORT.json'),'exact reference actual report path')
 actual_raw=read(record['actual']['path'],record['actual']);actual=json.loads(actual_raw)
 need(actual['backend']=='torch'and actual['torch_version']=='2.15.0+cpu'
  and actual['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'and actual['torch_cpu']=='AVX512'
  and actual['threads']==1 and actual['observed']==len(actual['cases'])==K['populations'][role['family']],'complete genuine reference observations and unchanged CPU profile')
 need(all(x['status']=='PASS_OBSERVATION'and x['outcome']['kind']=='observed'for x in actual['cases']),'every genuine reference reaches the public operation')
 inputs=json.loads(read(record['inputs']['path'],record['inputs']))
 for path,wanted in inputs.items():
  read(path,wanted);need(watch[path]['physical']==wanted['physical'],'all reference source/input physical identities retained')
 output_rows=json.loads(read(record['output_inventory']['path'],record['output_inventory']))
 for path,wanted in output_rows.items():read(path,wanted)
 install=read_installation(payload,base/'actual',actual)
 return record,actual,install

def worker_argv(payload, role, output, cold, client):
 backend=role['backend'];argv=[K['python']['path'],'-I','-B']
 if backend=='native':argv.append('-S')
 argv +=[str(payload/(role['family'].upper()+'_WORKER.py')),'--backend',backend,'--output',str(output/'actual'),
  '--image',cold['native']['path'],'--client',client,'--expected',cold['native']['sha256'],
  '--repository',K['original_repository'],'--installation',str(payload/'installation.py'),
  '--wheel',K['wheel']['path'],'--pip_install',K['pip_install']['path']]
 if role['family']=='copy112':argv+=['--entry-policy',role['entry_policy']]
 return argv

def output_inventory(output):
 values={}
 for path in sorted(output.rglob('*')):
  if path.is_file():values[str(path)]=dict(**pin(read(path)),physical=watch[str(path)]['physical'])
  else:need(path.is_dir()and not path.is_symlink(),'ordinary complete probe output tree')
 return values

CHILD_ENV={'PATH':'','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
q=json.load(sys.stdin);manifest_raw=read(q['controls']['path'],q['controls']);manifest=json.loads(manifest_raw)
role=exact_request(q,manifest);payload=Path(K['root'])/'payload'
tree(payload,manifest['files']);read(K['python']['path'],K['python'])
O=Path(role['output']);O.mkdir(parents=True,exist_ok=False)
put(O/'REQUEST.json',enc(q));put(O/'CONTROLLER.py',read(__file__,manifest['files']['RUN_PROBE.py']))
started=time.monotonic();processes=[]
try:
 environment=validate_environment(payload)
 cold,client,endpoint=validate_endpoint(payload,role)
 plan_row=manifest['files'][role['family'].upper()+'_PLAN.json'];plan_path=payload/(role['family'].upper()+'_PLAN.json')
 inputs=read(plan_path,plan_row);plan=json.loads(inputs);count=K['populations'][role['family']]
 need(len(plan['cases'])==count and len({x['id']for x in plan['cases']})==count,'complete fixed population and ordering')
 reference=None;reference_actual=None;reference_installation=None
 if role['backend']=='native':reference,reference_actual,reference_installation=validate_reference(payload,q['reference'],role)
 argv=worker_argv(payload,role,O,cold,client)
 child_started=time.monotonic();p=subprocess.run(argv,input=inputs,capture_output=True,env=CHILD_ENV,timeout=330)
 proc=put(O/'PROCESS.json',enc(dict(argv=argv,env=CHILD_ENV,exit_code=p.returncode,elapsed_seconds=time.monotonic()-child_started,
  stdout=put(O/'stdout.bin',p.stdout),stderr=put(O/'stderr.bin',p.stderr),stdout_EOF=True,stderr_EOF=True,timed_out=False)))
 processes.append(proc)
 actual=O/'actual/REPORT.json';b=read(actual);R=json.loads(b)
 need(p.returncode==0 and not p.stderr and len(R['cases'])==R['observed']==count,'complete worker success: '+p.stderr.decode(errors='replace'))
 need([x['id']for x in R['cases']]==[x['id']for x in plan['cases']],'actual complete fixed order')
 installation=None;comparison=None
 if role['backend']=='torch':
  need(R['torch_version']=='2.15.0+cpu'and R['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
   and R['threads']==1 and R['torch_cpu']=='AVX512','same original Torch and CPU profile')
  need(all(x['status']=='PASS_OBSERVATION'and x['outcome']['kind']=='observed'for x in R['cases']),'every genuine reference reaches public operation')
  installation=read_installation(payload,O/'actual',R)
 else:
  need(R['native_sessions']==count and all(x['ownership']['only_descriptor_pages_remain']and x['replay']['all_wire_bytes_equal']for x in R['cases']),'all complete Owner cleanups and exact fresh wire/Owner replays')
  if role['family']=='copy112':need(R['raw_refusals']==(448 if role['entry_policy']=='current'else 0),'all declared raw version refusals')
  comp=payload/(role['family'].upper()+'_COMPARE.py')
  ca=[K['python']['path'],'-I','-B','-S',str(comp),'--reference',reference['actual']['path'],'--actual',str(actual),
   '--plan',str(plan_path),'--output',str(O/'COMPARISON.json')]
  cp=subprocess.run(ca,capture_output=True,env={'PATH':''},timeout=30)
  cp_row=put(O/'COMPARISON_PROCESS.json',enc(dict(argv=ca,env={'PATH':''},exit_code=cp.returncode,
   stdout=put(O/'comparison.stdout.bin',cp.stdout),stderr=put(O/'comparison.stderr.bin',cp.stderr),stdout_EOF=True,stderr_EOF=True,timed_out=False)))
  processes.append(cp_row);cb=read(O/'COMPARISON.json');cr=json.loads(cb)
  need(cp.returncode in(0,1)and not cp.stderr and cr['count']==count,'complete original integer-word comparison terminal')
  comparison=dict(path=str(O/'COMPARISON.json'),**pin(cb),passed=cr['passed'],count=count,status=cr['status'])
 tree(payload,manifest['files']);finish_watch()
 outcome='PASS_GENUINE_REFERENCE_OBSERVATION'if role['backend']=='torch'else'PASS_COMPLETE_NATIVE_PROBE'if comparison['status']=='PASS'and comparison['passed']==count else'FAIL_COMPLETE_NATIVE_COMPARISON'
 inventory=put(O/'COMPLETE_OUTPUT_INVENTORY.json',enc(output_inventory(O)))
 rep=dict(schema='r54.copy-phase64.explicit-probe-actual.v1',status=outcome,role=q['role'],backend=role['backend'],
  controls=q['controls'],request=q,case_count=count,actual=dict(path=str(actual),**pin(b)),comparison=comparison,
  process=proc,processes=processes,environment=environment,endpoint=endpoint,installation=installation,
  reference=q['reference'],complete_reference_installation=reference_installation,
  inputs=put(O/'ALL_INPUTS.json',enc(watch)),output_inventory=inventory,original_worker_timeout_seconds=330,
  original_comparator_timeout_seconds=30,original_native_and_replay_timeout_seconds=10,
  new_outer_timeout_seconds=420,new_outer_memory_bytes=4294967296,new_outer_nice=19,
  exact_all_integer_words=True,original_fixed208_population_unchanged=True,elapsed_seconds=time.monotonic()-started,
  SOURCE_qualification=None,full_runtime_qualification=None)
 rp=put(O/'REPORT.json',enc(rep));print(json.dumps(dict(report=rp,status=outcome,cases=count,actual=rep['actual'],comparison=comparison),sort_keys=True),flush=True)
 sys.exit(0 if outcome.startswith('PASS_')else 1)
except BaseException as e:
 if isinstance(e,SystemExit):raise
 failure=dict(status='FAIL_EXPLICIT_PROBE',role=q.get('role'),error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),processes=processes,complete_inputs=watch,
  elapsed_seconds=time.monotonic()-started,qualification=None)
 put(O/'FAILURE.json',enc(failure));raise
