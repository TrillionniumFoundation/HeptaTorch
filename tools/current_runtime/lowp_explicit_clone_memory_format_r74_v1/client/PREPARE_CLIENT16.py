#!/usr/bin/env python3
"""Materialize the isolated clone-only client and read complete native dispatch bodies."""
import ast,hashlib,json,os,re,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
cpu=time.process_time();wall=time.monotonic()
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.stat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'regular input');return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
inputs={}
def read(p,w):
 v=physical(p);b=p.read_bytes();need(physical(p)==v,'stable input');q=pin(b);need(all(q[k]==w[k]for k in('bytes','sha256')),'exact content '+str(p));inputs[str(p)]=(v,q);return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete write')
 need(p.read_bytes()==b,'complete output readback');return pin(b)
def doc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
P=Path('/home/qq/HeptaTorch-work/source-f32-rankn-mean-on5af9-r72-v1/result-v1')
O=Path('/home/qq/HeptaTorch-work/owner-lowp-clone-memory-format-r74-v1/client-source-v1')
M=json.loads("{\n  \"files\": {\n    \"heptatorch/__init__.py\": {\n      \"bytes\": 3244,\n      \"git_blob_sha\": \"fdb0d5dc9a5d73e6186ca7a1c0f27e4a4e054eb4\",\n      \"sha256\": \"f49d2cb4386be2d3a80444bc84199b29440d28d6ee987aae49151326c46f5e70\"\n    },\n    \"heptatorch/_activation_rrelu.py\": {\n      \"bytes\": 2005,\n      \"git_blob_sha\": \"bbce4bd834be99fed5ec56c3f562f0e5bb5c96dd\",\n      \"sha256\": \"4d0d8393344d16d063b39e93693c1cd6e894f8891a17e0486a1055dd2ebf2aad\"\n    },\n    \"heptatorch/_functional.py\": {\n      \"bytes\": 59738,\n      \"git_blob_sha\": \"e131565c4b7439335355021b740affc3272996e2\",\n      \"sha256\": \"490027be4d4bc59b99454ce5e395afba60e271972d62476c5e63f3b3f595d3c4\"\n    },\n    \"heptatorch/_functional_binary.py\": {\n      \"bytes\": 7180,\n      \"git_blob_sha\": \"7e650fc9cf59f8c2d4a67190d5cc6dc9c30311de\",\n      \"sha256\": \"4305fa3d933ccbde247557fc9891ecf5effdda21144f94c3b33068d86b8053ed\"\n    },\n    \"heptatorch/_functional_complex.py\": {\n      \"bytes\": 268,\n      \"git_blob_sha\": \"42bd25fe42a686ba0227b9e52d700283e67512b7\",\n      \"sha256\": \"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f\"\n    },\n    \"heptatorch/_functional_ops.py\": {\n      \"bytes\": 2411,\n      \"git_blob_sha\": \"1c7054da72e788e47ad4d138409ea61278f81737\",\n      \"sha256\": \"4da20906dc5e7319d63844799efb47ac5c00e677bb90b24c4637e61f484787c1\"\n    },\n    \"heptatorch/_functional_partition.py\": {\n      \"bytes\": 9086,\n      \"git_blob_sha\": \"11bb36134d9affab334c7e3965add88bfba4702d\",\n      \"sha256\": \"82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688\"\n    },\n    \"heptatorch/_functional_selection.py\": {\n      \"bytes\": 733,\n      \"git_blob_sha\": \"ea4df2b900530e54069ed24039d9c033a3487f68\",\n      \"sha256\": \"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa\"\n    },\n    \"heptatorch/_grad_mode.py\": {\n      \"bytes\": 3980,\n      \"git_blob_sha\": \"a6002b6d68be32c868acb140fa27bcf0741aa4a4\",\n      \"sha256\": \"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc\"\n    },\n    \"heptatorch/_hooks.py\": {\n      \"bytes\": 1834,\n      \"git_blob_sha\": \"8dfe4a180fe653e78dff0f0116c9e2231dbb0f64\",\n      \"sha256\": \"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4\"\n    },\n    \"heptatorch/_native.py\": {\n      \"bytes\": 18709,\n      \"git_blob_sha\": \"a4927ba9838ef325993c07aa210ad67b6b4505ce\",\n      \"sha256\": \"4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026\"\n    },\n    \"heptatorch/_rankn.py\": {\n      \"bytes\": 6812,\n      \"git_blob_sha\": \"d6431db38d62ee9cd841c9787999f1d458302ac2\",\n      \"sha256\": \"8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919\"\n    },\n    \"heptatorch/_tensor.py\": {\n      \"bytes\": 205087,\n      \"git_blob_sha\": \"c087573919b07ef9bd54b1abf82d73c51b187f0e\",\n      \"sha256\": \"975abadfc9128d5b06893e9a84f12afed0b3bc6ed4c81a669c74611ceb26a11c\"\n    },\n    \"heptatorch/nn.py\": {\n      \"bytes\": 91228,\n      \"git_blob_sha\": \"19ee449e4899a9c55363adb8373c9861fe3889a6\",\n      \"sha256\": \"2265c747c8ff7f396c7a2bdf26ed196126530fd10ccc31bbb4351c7e1915c0b1\"\n    },\n    \"heptatorch/optim/__init__.py\": {\n      \"bytes\": 78808,\n      \"git_blob_sha\": \"9d65c06405c6873def8da456daee5716ffdc7195\",\n      \"sha256\": \"b5700f4aa3cf3890d9066a3b7ae79a00070b7fc76d33793349c8b03814d89226\"\n    },\n    \"heptatorch/optim/lr_scheduler.py\": {\n      \"bytes\": 23661,\n      \"git_blob_sha\": \"c881c082c148a13b2e3122213bac3018ad01d320\",\n      \"sha256\": \"2e132b313f5c8f1e7f3351481c2c25b7c4b79b6cc6b12583e249cc312c507d73\"\n    }\n  },\n  \"schema\": \"heptatorch.client16.frozen-mean-candidate.v1\"\n}\n")
relation=json.loads("{\n  \"schema\": \"heptatorch.lowp-clone-explicit-memory-format.client-source.v1\",\n  \"status\": \"PREPARED_NOT_EXECUTED\",\n  \"parent\": {\n    \"runtime\": {\n      \"bytes\": 16481275,\n      \"sha256\": \"4dcfd0d79523bca6759272e183e1549c72e8260e35f8f8714bbd5696e27b729a\"\n    },\n    \"profile\": {\n      \"sha\": \"f3d77de28512969cc5dffe72fbcf2e122e082917\",\n      \"bytes\": 68093,\n      \"sha256\": \"4c8679b556fe4ae32b803662438698739b77e24dd21ec6c467a4dff97a1240fd\"\n    },\n    \"entry\": {\n      \"sha\": \"d0817d5d5a472d882cacd452caf5b135fe61743e\",\n      \"bytes\": 11421,\n      \"sha256\": \"606bc5b350851a67dd17941c7fc6a5b2d7391bfa2d938b25707bcfe308bcc4c2\"\n    },\n    \"client_manifest\": {\n      \"sha\": \"4deae9eefb85a4c58d6509db32ce0ab116fc2c6e\",\n      \"bytes\": 3501,\n      \"sha256\": \"4c1ded7c4938fc672ceb6f0b6d8ce25f29651a6af17cf257afce358deb9a29be\"\n    },\n    \"tensor\": {\n      \"sha\": \"c087573919b07ef9bd54b1abf82d73c51b187f0e\",\n      \"bytes\": 205087,\n      \"sha256\": \"975abadfc9128d5b06893e9a84f12afed0b3bc6ed4c81a669c74611ceb26a11c\"\n    }\n  },\n  \"candidate_tensor\": {\n    \"bytes\": 205111,\n    \"sha256\": \"257f6509726f8c4d731c463a585e4e12213ab1183d7ebf4c234cb803cec62528\",\n    \"git_blob_sha\": \"22e241e9a27e7693b3ef6b071c2a5a7ffa6e1e62\"\n  },\n  \"edits\": [\n    {\n      \"method\": \"Tensor.clone\",\n      \"before\": \"    def clone(self, *args, **kwargs):\\n        \\\"\\\"\\\"Copy in HIA, optionally choosing the destination memory format.\\\"\\\"\\\"\\n        if not args and not kwargs:\\n            with self._session._gate:\\n                metadata = self.metadata()\\n                if (len(metadata.shape) <= 4\\n                        and metadata.dtype in (float32, float64, int64, bool_dtype)\\n                        and (metadata.dtype is not float64 or not metadata.requires_grad)):\\n                    return self._memory_format_copy(143, preserve_format, metadata)\\n                return self._session._wrap(self._session.native.command(18, self._session._handle(self)))\\n        format = _memory_format_args(\\n            \\\"clone\\\", args, kwargs, default=preserve_format, allow_none=True)\\n        with self._session._gate:\\n            metadata = self._memory_format_metadata()\\n            return self._memory_format_copy(143, format, metadata)\\n\",\n      \"after\": \"    def clone(self, *args, **kwargs):\\n        \\\"\\\"\\\"Copy in HIA, optionally choosing the destination memory format.\\\"\\\"\\\"\\n        if not args and not kwargs:\\n            with self._session._gate:\\n                metadata = self.metadata()\\n                if (len(metadata.shape) <= 4\\n                        and metadata.dtype in (float32, float64, int64, bool_dtype)\\n                        and (metadata.dtype is not float64 or not metadata.requires_grad)):\\n                    return self._memory_format_copy(143, preserve_format, metadata)\\n                return self._session._wrap(self._session.native.command(18, self._session._handle(self)))\\n        format = _memory_format_args(\\n            \\\"clone\\\", args, kwargs, default=preserve_format, allow_none=True)\\n        with self._session._gate:\\n            metadata = self._memory_format_metadata(allow_low_precision=True)\\n            return self._memory_format_copy(143, format, metadata)\\n\"\n    }\n  ],\n  \"preserved\": {\n    \"complete_no_argument_branch\": true,\n    \"other_methods_and_module_text\": true,\n    \"other15_files\": true,\n    \"mean_reduce_increment\": true,\n    \"argument_parser\": true,\n    \"metadata_and_copy_helpers\": true,\n    \"old_success_domains\": true\n  },\n  \"new_scope\": {\n    \"dtypes\": [\n      \"float16\",\n      \"bfloat16\"\n    ],\n    \"ranks\": [\n      0,\n      4\n    ],\n    \"explicit_memory_formats\": [\n      \"None\",\n      \"preserve_format\",\n      \"contiguous_format\",\n      \"channels_last\",\n      \"channels_last_3d follows original rank/error route\"\n    ],\n    \"native_opcode\": 143\n  },\n  \"HIA_source_changed\": false,\n  \"reference_executed\": false,\n  \"native_executed\": false,\n  \"pending\": [\n    \"whole actual HIA typed-copy/graph/lease review\",\n    \"lawful fixed reference\",\n    \"root-only actual native cohort\"\n  ]\n}\n")
O.mkdir(parents=True,exist_ok=False)
source={}
for n,w in sorted(M['files'].items()):source[n]=read(P/'client'/n,w);ast.parse(source[n],filename=n)
need(len(source)==16,'complete client16')
tensor=source['heptatorch/_tensor.py'].decode();e=relation['edits'][0]
need(tensor.count(e['before'])==1,'whole original clone once')
candidate=tensor.replace(e['before'],e['after'],1)
need(candidate.count(e['after'])==1 and candidate.replace(e['after'],e['before'],1)==tensor,'whole forward/inverse')
need(pin(candidate.encode())==relation['candidate_tensor'],'candidate entire bytes')
before=ast.parse(tensor);after=ast.parse(candidate)
oldclass=next(n for n in before.body if isinstance(n,ast.ClassDef)and n.name=='Tensor')
newclass=next(n for n in after.body if isinstance(n,ast.ClassDef)and n.name=='Tensor')
oldmethod=next(n for n in oldclass.body if isinstance(n,ast.FunctionDef)and n.name=='clone')
newmethod=next(n for n in newclass.body if isinstance(n,ast.FunctionDef)and n.name=='clone')
need(ast.dump(oldmethod.args)==ast.dump(newmethod.args),'unchanged signature')
need(ast.dump(oldmethod.body[1])==ast.dump(newmethod.body[1]),'complete no-argument branch unchanged')
newclass.body[newclass.body.index(newmethod)]=oldmethod
need(ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False),'all AST except clone unchanged')
newfiles={}
for n,b in sorted(source.items()):
 b=candidate.encode()if n=='heptatorch/_tensor.py'else b
 newfiles[n]=write(O/'client'/n,b)
 if n!='heptatorch/_tensor.py':need(newfiles[n]==M['files'][n],'other15 files unchanged')
mp=write(O/'CLIENT16_MANIFEST.json',doc(dict(schema='heptatorch.client16.lowp-clone-explicit-format.v1',files=newfiles)))
rp=write(O/'COMPLETE_CLIENT_INVERSE.json',doc(relation))
profile=read(P/'package/PROFILE.json',dict(bytes=68093,sha256='4c8679b556fe4ae32b803662438698739b77e24dd21ec6c467a4dff97a1240fd'))
pr=json.loads(profile);relative='source82/tools/current_runtime/source/runtime.hepta'
runtime=read(P/'package'/relative,pr['files'][relative]);text=runtime.decode()
pattern=r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n'
bodies={m[1]:m[0]for m in re.finditer(pattern,text,re.M)}
need(len(bodies)==4740,'fixed runtime population')
calls={n:[json.loads(line[line.index('{'):])['function']for line in b.splitlines()if re.match(r'\s+[A-Za-z_][A-Za-z0-9_]*:[^=]+ = call\(',line)]for n,b in bodies.items()}
incoming={}
for n,cs in calls.items():
 for c in cs:incoming.setdefault(c,set()).add(n)
ancestors={'native_memory_format_clone_command'};todo=list(ancestors)
while todo:
 n=todo.pop()
 for c in incoming.get(n,()):
  if c not in ancestors:ancestors.add(c);todo.append(c)
extra=[n for n in bodies if re.search(r'halfclone.*(?:chain|admit)|graph.*(?:lease|owned)|owned.*graph|half_dtype_audit|to_view_audit',n)]
literal={str(v):[n for n,b in bodies.items()if 'command'in n and ('{"value":'+str(v)+'}')in b]for v in(143,144,145)}
selected=sorted(ancestors|set(extra)|set(n for ns in literal.values()for n in ns))
unit_matches={n:[]for n in selected}
for relative,w in sorted(pr['files'].items()):
 if relative.startswith('source82/tools/current_runtime/source/units/')and relative.endswith('.hepta'):
  u=read(P/'package'/relative,w).decode()
  for n in selected:
   if bodies[n]in u:unit_matches[n].append(relative)
need(all(len(v)==1 for v in unit_matches.values()),'all selected whole runtime bodies match one actual unit')
context=dict(schema='heptatorch.clone-dispatch-and-graph-source-context.v1',runtime=pin(runtime),profile=pin(profile),complete_runtime_definitions=len(bodies),clone_command_ancestors=sorted(ancestors),opcode_literal_command_candidates=literal,bodies={n:bodies[n]for n in selected},providers={n:unit_matches[n][0]for n in selected},calls={n:calls[n]for n in selected})
cb=doc(context);cp=write(O/'DISPATCH_GRAPH_CONTEXT.json',cb);zp=write(O/'DISPATCH_GRAPH_CONTEXT.json.zlib',zlib.compress(cb,9))
for p,(v,w)in inputs.items():need(physical(Path(p))==v and pin(Path(p).read_bytes())==w,'all complete inputs unchanged')
report=dict(schema='heptatorch.lowp-clone-client-and-dispatch.actual-report.v1',status='PASS_CLIENT16_ONE_CLONE_CALL_AND_COMPLETE_DISPATCH_READ',client_manifest=mp,inverse=rp,old_tensor=M['files']['heptatorch/_tensor.py'],new_tensor=newfiles['heptatorch/_tensor.py'],changed_files=['heptatorch/_tensor.py'],changed_methods=['Tensor.clone'],other15_files_identical=True,all_other_AST_identical=True,no_argument_clone_branch_identical=True,mean_reduce_preserved=True,source_unchanged=True,context=cp,compressed_context=zp,selected_source_functions=len(selected),clone_command_ancestors=sorted(ancestors),opcode_literal_command_candidates=literal,input_bindings_before_after_equal=[dict(path=p,content=w,physical_decimal_strings=v)for p,(v,w)in inputs.items()],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),HIA_VM_execution=False,native_execution=False,Torch_execution=False)
r=write(O/'REPORT.json',doc(report));print(json.dumps(dict(status=report['status'],manifest=mp,inverse=rp,context=cp,compressed_context=zp,report=r,functions=len(selected),ancestors=sorted(ancestors),opcodes=literal)))
