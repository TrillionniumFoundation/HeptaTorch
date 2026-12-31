#!/usr/bin/env python3
"""Observe the complete Scalar type classes using the exact R46 input closure.

The exhaustive class matrix is separate from finite payload witnesses. Neither
the Python observations nor the C++ observer computes HIA expected results.
All observations remain unqualified until native/Owner/source gates complete.
"""
import hashlib,json,os,signal,stat,struct,subprocess,sys,time,traceback,warnings
from pathlib import Path,PurePosixPath

ENVROOT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-restored-r46-v2')
PREFIX=ENVROOT/'prefix'
SITE=PREFIX/'lib/python3.12/site-packages'
OUT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/scalar-reference-observation-v3')
COMPILER=Path('/usr/bin/x86_64-linux-gnu-g++-15')
EXPECTED_COMPILER={'bytes':1305304,'sha256':'e6718f7e0c7d057c3ff77b550c603da9bc4030e3ede3c053705acce1293dbe4d'}
MANIFEST_PIN={'bytes':8005408,'sha256':'634905aec049b75a52d41b3ad0e848167a4bff2b90c1e51f2dcf5a09f4e64daa'}
RESTORATION_PIN={'bytes':9464,'sha256':'7cb4be01c38b2309642af298269729a6151836bb775dfb8e5b33530f9eaea489'}
SOURCE_COMMIT='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457'
WHEEL_COMMIT='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
HEADERS={
 'ATen/native/TypeProperties.h':(658,'dfb3f7847231d92a41c9041f3ac7b9453c89947df5b89366cb3feb40705778d0'),
 'c10/core/DefaultDtype.h':(394,'8c0f1d9d12dd9f8682e1e9d879bd5888e5ee402ce042d40715f1de805b265ad3'),
 'c10/core/Scalar.h':(14631,'1ab16ed2a30b88bd14f6338349b15b99927d78fc2e7b40f447984fdd83e57f81'),
 'c10/core/ScalarType.h':(9475,'0328f8ad7e04afa056df5959fb4337ff16a9e082b3d68b4902d93e2ab12f8379'),
 'c10/core/ScalarTypeToTypeMeta.h':(1357,'f32b81ae29e2311736a394dc42b3f6c590c4dbbdee25771ff2f92153b4fa3ac6'),
 'c10/core/SymNodeImpl.h':(7430,'b2490aa25f7276fddde078247b9359d5e916abd05d774bd8d19d10d0d2cef756'),
 'c10/util/typeid.h':(23330,'2142c1fc4085704f87f786000f42beb9fec749ce47040f16e721e18563cf32e6'),
 'torch/headeronly/core/ScalarType.h':(17843,'0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2')}
HEADER_BINDINGS={'ATen/native/TypeProperties.h': {'upstream': {'bytes': 658, 'sha256': 'dfb3f7847231d92a41c9041f3ac7b9453c89947df5b89366cb3feb40705778d0'}, 'wheel': {'bytes': 912, 'sha256': '3090132babc78ee082812f0ddb075ed90c4362c1b461033f56a37c9d778c54ee'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'c10/core/DefaultDtype.h': {'upstream': {'bytes': 394, 'sha256': '8c0f1d9d12dd9f8682e1e9d879bd5888e5ee402ce042d40715f1de805b265ad3'}, 'wheel': {'bytes': 648, 'sha256': '2992afed45318bcbfcd8efd193880b6bcc90ed0be462ad876149b18a7c1c8772'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'c10/core/Scalar.h': {'upstream': {'bytes': 14631, 'sha256': '1ab16ed2a30b88bd14f6338349b15b99927d78fc2e7b40f447984fdd83e57f81'}, 'wheel': {'bytes': 14885, 'sha256': '5dc5f954c693542a0c8990e14bdd285b16e540a9f34ba62d93b18bfcab68d714'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'c10/core/ScalarType.h': {'upstream': {'bytes': 9475, 'sha256': '0328f8ad7e04afa056df5959fb4337ff16a9e082b3d68b4902d93e2ab12f8379'}, 'wheel': {'bytes': 9729, 'sha256': 'ef9b56f0ef878f8fb4cd140fd5587a58f941157a298ead98eaa4d698c9c7538a'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'c10/core/ScalarTypeToTypeMeta.h': {'upstream': {'bytes': 1357, 'sha256': 'f32b81ae29e2311736a394dc42b3f6c590c4dbbdee25771ff2f92153b4fa3ac6'}, 'wheel': {'bytes': 1611, 'sha256': 'd9900f2999318841abd69c2a1a99f18ea17e2127e4e5be2393acdfd7c216fdbc'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'c10/core/SymNodeImpl.h': {'upstream': {'bytes': 7430, 'sha256': 'b2490aa25f7276fddde078247b9359d5e916abd05d774bd8d19d10d0d2cef756'}, 'wheel': {'bytes': 7684, 'sha256': '51f473382853c646ed7aac4749e4f6fe898a88ebfa28952e9a90b104b48945c3'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'c10/util/typeid.h': {'upstream': {'bytes': 23330, 'sha256': '2142c1fc4085704f87f786000f42beb9fec749ce47040f16e721e18563cf32e6'}, 'wheel': {'bytes': 23584, 'sha256': '7f8025500da666841455aac594382d0a41d6ddf8397e171a05141975bc318f8f'}, 'prefix': '#if !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n', 'suffix': '\n#else\n#error "This file should not be included when either TORCH_STABLE_ONLY or TORCH_TARGET_VERSION is defined."\n#endif  // !defined(TORCH_STABLE_ONLY) && !defined(TORCH_TARGET_VERSION)\n'}, 'torch/headeronly/core/ScalarType.h': {'upstream': {'bytes': 17843, 'sha256': '0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2'}, 'wheel': {'bytes': 17843, 'sha256': '0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2'}, 'prefix': '', 'suffix': ''}}
INNER_SECONDS=1500
OUTER_SECONDS=1800
MEMORY_MAX=4294967296
MAX_WRITTEN=128*1024**2
RESERVE=256*1024**2
START=time.monotonic()
DEADLINE=START+INNER_SECONDS
written=0
torch_executed=False
process_rows=[]
CPP_SOURCE='#if defined(TORCH_STABLE_ONLY) || defined(TORCH_TARGET_VERSION)\n#error "Observer requires the exact complete upstream header bodies"\n#endif\n// Exact C10/ATen Scalar_Scalar observation against the fixed original wheel.\n// No tensor values or model output stand in for the scalar contract.\n#include <ATen/ops/result_type_native.h>\n#include <c10/core/DefaultDtype.h>\n#include <c10/core/Scalar.h>\n#include <c10/core/ScalarTypeToTypeMeta.h>\n#include <c10/core/SymNodeImpl.h>\n#include <c10/util/Exception.h>\n#include <c10/util/complex.h>\n#include <cstdint>\n#include <cstring>\n#include <fstream>\n#include <iomanip>\n#include <iostream>\n#include <stdexcept>\n#include <string>\n\nstatic std::uint64_t guarded_values = 0;\nclass TypeOnlyNode final : public c10::SymNodeImpl {\n public:\n  explicit TypeOnlyNode(int tag) : tag_(tag) {}\n  bool is_int() override { return tag_ == 6; }\n  bool is_float() override { return tag_ == 5; }\n  bool is_bool() override { return tag_ == 7; }\n  bool has_hint() override { return false; }\n  std::string str() override { return "scalar_result_type_only_symbol"; }\n  std::int64_t guard_int(const char*, std::int64_t) override {\n    ++guarded_values; throw std::runtime_error("unexpected symbolic int value evaluation");\n  }\n  double guard_float(const char*, std::int64_t) override {\n    ++guarded_values; throw std::runtime_error("unexpected symbolic float value evaluation");\n  }\n  bool guard_bool(const char*, std::int64_t) override {\n    ++guarded_values; throw std::runtime_error("unexpected symbolic bool value evaluation");\n  }\n  std::int64_t int_() override {\n    ++guarded_values; throw std::runtime_error("unexpected symbolic int conversion");\n  }\n  bool bool_() override {\n    ++guarded_values; throw std::runtime_error("unexpected symbolic bool conversion");\n  }\n private:\n  int tag_;\n};\n\nstatic double double_bits(std::uint64_t bits) {\n  double value; static_assert(sizeof(value) == sizeof(bits));\n  std::memcpy(&value, &bits, sizeof(value)); return value;\n}\nstatic std::int64_t int_bits(std::uint64_t bits) {\n  std::int64_t value; static_assert(sizeof(value) == sizeof(bits));\n  std::memcpy(&value, &bits, sizeof(value)); return value;\n}\nstatic c10::Scalar scalar(int tag, std::uint64_t low, std::uint64_t high) {\n  switch (tag) {\n    case 0: return c10::Scalar(double_bits(low));\n    case 1: return c10::Scalar(int_bits(low));\n    case 2: return c10::Scalar(low);\n    case 3: return c10::Scalar(c10::complex<double>(double_bits(low), double_bits(high)));\n    case 4: return c10::Scalar(low != 0);\n    case 5: return c10::Scalar(c10::SymFloat(c10::SymNode(c10::make_intrusive<TypeOnlyNode>(5))));\n    case 6: return c10::Scalar(c10::SymInt(c10::SymNode(c10::make_intrusive<TypeOnlyNode>(6))));\n    case 7: return c10::Scalar(c10::SymBool(c10::SymNode(c10::make_intrusive<TypeOnlyNode>(7))));\n    default: throw std::invalid_argument("observer only constructs the eight valid Scalar kinds");\n  }\n}\nstatic std::string hex(const std::string& value) {\n  constexpr char alphabet[] = "0123456789abcdef";\n  std::string result; result.reserve(value.size() * 2);\n  for (unsigned char byte : value) { result.push_back(alphabet[byte >> 4]); result.push_back(alphabet[byte & 15]); }\n  return result;\n}\nstatic int current_default() {\n  return static_cast<int>(c10::typeMetaToScalarType(c10::get_default_dtype()));\n}\nstatic int current_complex() {\n  return static_cast<int>(c10::typeMetaToScalarType(c10::get_default_complex_dtype()));\n}\n\n// Input rows are explicit frozen requests, not generated expected results.\n// Q id default tagA lowA highA tagB lowB highB\nint main(int argc, char** argv) {\n  if (argc != 2) return 7;\n  static_assert(static_cast<int>(c10::ScalarType::NumOptions) == 48);\n  std::cout << "HEADER\\t48\\t" << current_default() << \'\\t\' << current_complex() << \'\\n\';\n  char operation; std::uint64_t id, a_low, a_high, b_low, b_high;\n  int dtype, a_tag, b_tag; std::uint64_t count = 0;\n  while (std::cin >> operation >> id >> dtype >> a_tag >> a_low >> a_high >> b_tag >> b_low >> b_high) {\n    if (operation != \'Q\' || dtype < 0 || dtype >= 48 || a_tag < 0 || a_tag >= 8 || b_tag < 0 || b_tag >= 8) return 2;\n    if ((a_tag != 3 && a_high != 0) || (b_tag != 3 && b_high != 0)\n        || (a_tag == 4 && a_low > 1) || (b_tag == 4 && b_low > 1)) return 3;\n    const auto old_guards = guarded_values;\n    c10::set_default_dtype(c10::scalarTypeToTypeMeta(static_cast<c10::ScalarType>(dtype)));\n    auto a = scalar(a_tag, a_low, a_high); auto b = scalar(b_tag, b_low, b_high);\n    const int a_type = static_cast<int>(a.type()), b_type = static_cast<int>(b.type());\n    int result = -1; std::string error; std::string error_type;\n    try { result = static_cast<int>(at::native::result_type(a, b)); }\n    catch (const c10::Error& e) { error_type = "c10::Error"; error = e.what_without_backtrace(); }\n    catch (const std::exception& e) { error_type = "std::exception"; error = e.what(); }\n    if (guarded_values != old_guards) return 4;\n    std::cout << "Q\\t" << id << \'\\t\' << dtype << \'\\t\' << a_type << \'\\t\' << b_type\n              << \'\\t\' << result << \'\\t\' << current_default() << \'\\t\' << current_complex()\n              << \'\\t\' << guarded_values << \'\\t\' << error_type << \'\\t\' << hex(error) << \'\\n\';\n    ++count;\n  }\n  if (!std::cin.eof()) return 5;\n  c10::set_default_dtype(c10::scalarTypeToTypeMeta(c10::ScalarType::Float));\n  std::cout << "EOF\\t" << count << \'\\t\' << guarded_values << \'\\t\' << current_default() << \'\\n\';\n  std::ifstream maps("/proc/self/maps", std::ios::binary);\n  std::ofstream saved_maps(argv[1], std::ios::binary | std::ios::trunc);\n  saved_maps << maps.rdbuf();\n  if (!maps.good() || !saved_maps.good()) return 8;\n  return std::cout.good() ? 0 : 6;\n}\n'
CPP_PIN={'bytes': 5699, 'sha256': '479cc8ac04c89360bc6286c1228cf377c4fc219207d95ef90386a4e2b80ce572'}

def need(c,m):
 if not c:raise ValueError(m)
def deadline():need(time.monotonic()<DEADLINE,'original1500 inner deadline')
def identity(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(path):
 deadline();before=path.lstat();need(stat.S_ISREG(before.st_mode),'regular fixed input '+str(path));h=hashlib.sha256();n=0
 with path.open('rb') as f:
  while b:=f.read(1048576):deadline();h.update(b);n+=len(b)
 need(version(before)==version(path.lstat()),'unchanged entire input '+str(path));return {'bytes':n,'sha256':h.hexdigest()}
def bound_read(path,wanted):
 need(pin(path)==wanted,'exact whole input '+str(path));raw=path.read_bytes();need(identity(raw)==wanted,'same readback '+str(path));return raw
def fresh(path,raw):
 global written
 deadline();need(written+len(raw)<=MAX_WRITTEN,'bounded128MiB observer outputs');v=os.statvfs(OUT.parent);need(v.f_bavail*v.f_frsize>=len(raw)+RESERVE,'observer disk reserve')
 written+=len(raw);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:need(f.write(raw)==len(raw),'complete fresh write')
 return identity(raw)
def dump(path,value):return fresh(path,(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def resources():
 out={'nice':os.getpriority(os.PRIO_PROCESS,0),'proc_cgroup':Path('/proc/self/cgroup').read_text()}
 for line in out['proc_cgroup'].splitlines():
  if line.startswith('0::'):
   root=Path('/sys/fs/cgroup')/line[3:].lstrip('/')
   for key in ('memory.max','memory.current','memory.peak','memory.events','pids.current','cpu.max'):
    try:out[key]=(root/key).read_text().strip()
    except OSError as error:out[key]={'unavailable':type(error).__name__}
 return out
def admit_prefix(manifest,phase):
 expected={r['path']:r for r in manifest['rows']};need(len(expected)==20611,'all20611 complete unique fixed prefix rows');seen=set();nbytes=0;regular=0;symlinks=0
 for directory,dirs,names in os.walk(PREFIX,followlinks=False):
  dirs.sort();names.sort()
  for name in list(dirs)+names:
   deadline();p=Path(directory)/name;s=p.lstat()
   if stat.S_ISDIR(s.st_mode):continue
   rel=p.relative_to(PREFIX).as_posix();need(rel in expected and rel not in seen,'whole prefix membership '+rel);r=expected[rel];seen.add(rel)
   need(version(s)==r['physical_version'],'fixed physical prefix version '+rel)
   if r['kind']=='symlink':
    need(stat.S_ISLNK(s.st_mode) and os.readlink(p)==r['target'] and p.resolve().is_relative_to(PREFIX),'whole internal prefix symlink '+rel);symlinks+=1
   else:
    need(r['kind']=='regular' and pin(p)=={'bytes':r['bytes'],'sha256':r['sha256']},'whole exact prefix member '+rel);regular+=1;nbytes+=r['bytes']
 need(seen==set(expected),'complete same prefix membership');need(nbytes==948363864 and regular==19562 and symlinks==1049,'all original restored prefix totals')
 return {'phase':phase,'members':len(seen),'regular_files':regular,'symlinks':symlinks,'regular_bytes':nbytes,'all_SHA256_and_physical_versions_equal':True}
def observe_call(function):
 with warnings.catch_warnings(record=True) as records:
  warnings.simplefilter('always')
  try:
   result=function();out={'status':'success','result':repr(result)}
  except Exception as error:out={'status':'error','error_type':type(error).__module__+'.'+type(error).__qualname__,'error':str(error),'repr':repr(error)}
 return {**out,'warnings':[{'category':x.category.__module__+'.'+x.category.__qualname__,'message':str(x.message)} for x in records]}
def mapped_files(raw):
 paths=set();rows=[]
 for line in raw.decode('utf-8').splitlines():
  columns=line.split(None,5)
  if len(columns)==6 and columns[5].startswith('/'):
   need(not columns[5].endswith(' (deleted)'),'no deleted mapped image');paths.add(columns[5])
 for name in sorted(paths):
  p=Path(name);s=p.lstat();rows.append({'path':name,'physical_version':version(s),**pin(p)})
 return rows
def process(name,argv,env,stdin=b'',seconds=300):
 deadline();before=time.monotonic();timeout=min(seconds,DEADLINE-before);need(timeout>0,'remaining process time')
 child=subprocess.Popen(argv,cwd=OUT,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 timed_out=False
 try:stdout,stderr=child.communicate(stdin,timeout=timeout)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=10)
 need(len(stdout)+len(stderr)<=32*1024**2,'bounded complete child streams')
 outpin=fresh(OUT/(name+'.stdout'),stdout);errpin=fresh(OUT/(name+'.stderr'),stderr)
 row={'name':name,'argv':argv,'environment':env,'exit_code':child.returncode,'timeout_seconds':timeout,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-before,'stdout':outpin,'stderr':errpin,'stdout_EOF':True,'stderr_EOF':True,'process_reaped':True}
 process_rows.append(row);dump(OUT/(name+'.process.json'),row)
 need(not timed_out and child.returncode==0,'real child complete zero exit '+name)
 return stdout,stderr
def cpp_cases():
 mask=(1<<64)-1
 def bits(x):return struct.unpack('<Q',struct.pack('<d',x))[0]
 base=[{'class':'Double','tag':0,'low':bits(1.25),'high':0},{'class':'Int64','tag':1,'low':mask-2,'high':0},{'class':'UInt64_normalized_Long','tag':2,'low':(1<<63)-1,'high':0},{'class':'UInt64_high','tag':2,'low':1<<63,'high':0},{'class':'ComplexDouble','tag':3,'low':bits(1.5),'high':bits(-2.5)},{'class':'Bool','tag':4,'low':1,'high':0},{'class':'SymFloat','tag':5,'low':17,'high':0},{'class':'SymInt','tag':6,'low':23,'high':0},{'class':'SymBool','tag':7,'low':41,'high':0}]
 rows=[]
 def add(family,dtype,a,b):rows.append({'id':len(rows),'family':family,'default':dtype,'a':a,'b':b})
 for dtype in range(48):
  for a in base:
   for b in base:add('complete_type_class_matrix',dtype,a,b)
 float_bits=[0,1,0x000fffffffffffff,0x0010000000000000,0x3ff0000000000000,0x7fefffffffffffff,0x7ff0000000000000,0x7ff0000000000001,0x7ff8000000000000,0x7fffffffffffffff,0x8000000000000000,0x8000000000000001,0xffefffffffffffff,0xfff0000000000000,0xfff8000000000001]
 witnesses=[]
 def witness(tag,lo,hi,label):witnesses.append({'class':label,'tag':tag,'low':lo,'high':hi})
 for i,x in enumerate(float_bits):
  witness(0,x,0,'double_bits_%02d'%i);witness(3,x,bits(-2.5),'complex_real_bits_%02d'%i);witness(3,bits(1.5),x,'complex_imag_bits_%02d'%i)
 for tag in (1,2):
  for i,x in enumerate((0,1,(1<<63)-1,1<<63,(1<<63)+1,mask)):witness(tag,x,0,'integer_tag%d_bits_%d'%(tag,i))
 for x in (0,1):witness(4,x,0,'bool_%d'%x)
 for tag in (5,6,7):
  for x in (0,mask):witness(tag,x,0,'symbolic_tag%d_opaque_%d'%(tag,x))
 for dtype in (5,6,7):
  for a in witnesses:
   for b in base:add('payload_boundary_witness',dtype,a,b);add('payload_boundary_witness',dtype,b,a)
 raw=''.join('Q {id} {default} {at} {al} {ah} {bt} {bl} {bh}\n'.format(id=r['id'],default=r['default'],at=r['a']['tag'],al=r['a']['low'],ah=r['a']['high'],bt=r['b']['tag'],bl=r['b']['low'],bh=r['b']['high']) for r in rows).encode()
 need(sum(r['family']=='complete_type_class_matrix' for r in rows)==3888,'48x9x9 exhaustive type classes')
 return {'schema':'heptatorch.scalar-result.fixed-reference-explicit-requests.v1','type_class_rows':3888,'payload_boundary_rows':len(rows)-3888,'all48_native_defaults':True,'all8_Scalar_tags_with_both_UInt64_constructor_branches':True,'finite_payload_witnesses_are_not_universal_proof':True,'rows':rows},raw
def python_observe(torch):
 aliases={}
 for name,value in sorted(vars(torch).items()):
  if isinstance(value,torch.dtype):aliases.setdefault(value,[]).append(name)
 dtypes=sorted(aliases,key=lambda x:repr(x));defaults=[];valid=[]
 for dtype in dtypes:
  torch.set_default_dtype(torch.float32);before=repr(torch.get_default_dtype());row=observe_call(lambda:torch.set_default_dtype(dtype));after=repr(torch.get_default_dtype())
  if row['status']=='success':valid.append(dtype)
  defaults.append({'dtype':repr(dtype),'aliases':aliases[dtype],'before':before,'observation':row,'after':after});torch.set_default_dtype(torch.float32)
 invalid=[('None',None),('int0',0),('int1',1),('bool',True),('string_float32','float32'),('type_float',float),('object',object())]
 for label,value in invalid:
  torch.set_default_dtype(torch.float32);row=observe_call(lambda:torch.set_default_dtype(value));defaults.append({'invalid_kind':label,'before':repr(torch.float32),'observation':row,'after':repr(torch.get_default_dtype())});torch.set_default_dtype(torch.float32)
 values=[('bool_false',False),('bool_true',True),('int_negative',-3),('int_zero',0),('int64_min',-(1<<63)),('int64_max',(1<<63)-1),('uint64_threshold',1<<63),('uint64_max',(1<<64)-1),('below_int64',-(1<<63)-1),('above_uint64',1<<64),('float',1.25),('complex',complex(1.5,-2.5))]
 for bits in (0,1,0x7ff0000000000000,0xfff0000000000000,0x7ff8000000000001,0x8000000000000000):values.append(('float_bits_%016x'%bits,struct.unpack('<d',struct.pack('<Q',bits))[0]))
 public=[]
 for dtype in valid:
  torch.set_default_dtype(dtype)
  for an,a in values:
   for bn,b in values:
    for method in ('torch.result_type','aten.result_type.Scalar_Scalar'):
     function=torch.result_type if method=='torch.result_type' else torch.ops.aten.result_type.Scalar_Scalar
     result=observe_call(lambda:function(a,b));public.append({'default':repr(dtype),'a':an,'b':bn,'method':method,'observation':result,'default_after':repr(torch.get_default_dtype())})
 torch.set_default_dtype(torch.float32)
 return {'schema':'heptatorch.scalar-result.python-default-and-binding-observations.v1','unique_dtype_objects':len(dtypes),'default_attempts':defaults,'successful_default_dtypes':[repr(x) for x in valid],'values':[{'label':n,'python_type':type(v).__name__,'repr':repr(v),'float_bytes_hex':struct.pack('<d',v).hex() if isinstance(v,float) else None,'complex_bytes_hex':struct.pack('<dd',v.real,v.imag).hex() if isinstance(v,complex) else None} for n,v in values],'pair_observations':public,'final_default':repr(torch.get_default_dtype()),'all_tensor_free':True,'source_contract_complete_claimed':False}
def main():
 global torch_executed
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated fixed Python flags');need(Path(sys.executable)==PREFIX/'bin/python3.12' and sys.prefix==str(PREFIX) and sys.base_prefix==str(PREFIX),'actual complete fixed interpreter prefix')
 need(not OUT.exists(),'fresh observation output');OUT.mkdir();(OUT/'tmp').mkdir()
 start_limits=resources();need(start_limits['nice']==19 and start_limits['memory.max']==str(MEMORY_MAX),'actual aggregate4GiB nice19 observer');dump(OUT/'OBSERVED_START_LIMITS.json',start_limits)
 restoration=json.loads(bound_read(ENVROOT/'REPORT.json',RESTORATION_PIN));need(restoration['status']=='PASS_COMPLETE_FROZEN_INPUT_RESTORATION_ONLY' and restoration['old_physical_environment_identity_claimed'] is False,'new exact fixed-input environment identity')
 manifest=json.loads(bound_read(ENVROOT/'COMPLETE_PREFIX_MANIFEST.json',MANIFEST_PIN));need(manifest['prefix']==str(PREFIX) and manifest['complete_readback_equal'] is True,'whole fixed manifest binding')
 before=admit_prefix(manifest,'before_actual_import');dump(OUT/'PREFIX_BEFORE.json',before)
 include=SITE/'torch/include';headers=[]
 for name,(size,sha) in HEADERS.items():
  binding=HEADER_BINDINGS[name];raw=bound_read(include/name,binding['wheel']);prefix=binding['prefix'].encode();suffix=binding['suffix'].encode()
  need(raw.startswith(prefix) and raw.endswith(suffix),'exact stable-ABI wheel wrapper')
  body=raw[len(prefix):len(raw)-len(suffix) if suffix else len(raw)];need(identity(body)=={'bytes':size,'sha256':sha}==binding['upstream'],'complete unchanged upstream header body')
  headers.append({'path':name,'wheel':identity(raw),'upstream_body':identity(body),'prefix':binding['prefix'],'suffix':binding['suffix'],'entire_body_inverse_equal':prefix+body+suffix==raw})
 need(pin(COMPILER)==EXPECTED_COMPILER,'exact observed compiler executable')
 source=CPP_SOURCE.encode();need(identity(source)==CPP_PIN,'frozen C++ observer whole identity');fresh(OUT/'SCALAR_CLASS_ORACLE.cpp',source)
 prior=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/scalar-reference-observation-v2')
 reuse_pins={'ACTUAL_IMPORT.json':{'bytes':6476,'sha256':'29090691aa15b81bb37edfe1273d576fd8b1e4a30472ebffdf8feb2f55b14e47'},'PYTHON_DEFAULT_OBSERVATIONS.json':{'bytes':950183,'sha256':'7436647935c75477fa9b49b0a0d8975ee225c1494c7bad07659c915b0df72b45'},'PYTHON_MAPS.txt':{'bytes':20878,'sha256':'806ca5bf0ddc464daef60e731340d41046969bdfa4286e91f588a1dd7da90960'},'PYTHON_MAPPED_IMAGES.json':{'bytes':9708,'sha256':'c3111eaf340ee780bf03127183923db78743d335620fb16ad8cfdcd43c0a9d08'}}
 reused={}
 for name,wanted in reuse_pins.items():
  raw=bound_read(prior/name,wanted);fresh(OUT/name,raw);reused[name]=raw
 imported=json.loads(reused['ACTUAL_IMPORT.json'])
 need(imported['Torch_executed'] is True and imported['torch_version']=='2.15.0+cpu' and imported['torch_git']==WHEEL_COMMIT and imported['inventory_source_commit']==SOURCE_COMMIT and imported['commits_are_distinct'] is True,'complete original actual import identities')
 need(imported['operator_schema']=='aten::result_type.Scalar_Scalar(Scalar scalar1, Scalar scalar2) -> ScalarType' and imported['CXX11_ABI'] is True and imported['headers']==headers,'same actual full headers and C++ ABI')
 py=json.loads(reused['PYTHON_DEFAULT_OBSERVATIONS.json']);need(py['unique_dtype_objects']==47 and len(py['default_attempts'])==54 and len(py['pair_observations'])==2592 and py['all_tensor_free'] is True,'complete earlier actual Python observation population')
 pypin=reuse_pins['PYTHON_DEFAULT_OBSERVATIONS.json'];py_maps=reused['PYTHON_MAPS.txt'];py_mapped=mapped_files(py_maps)
 need(py_mapped==json.loads(reused['PYTHON_MAPPED_IMAGES.json']),'exact unchanged previously mapped image set, full bytes and physical versions')
 dump(OUT/'REUSED_PYTHON_OBSERVATION_BINDING.json',{'source_directory':str(prior),'source_job':'1a2cc1900a6-13a23-46f9','files':reuse_pins,'complete_original_Python_observations_reused':True,'Python_Torch_reexecuted':False,'same_complete_prefix_before':before})
 print(json.dumps({'phase':'reuse_complete_actual_python_observations','unique_dtype_objects':47,'default_attempts':54,'pairs':2592,'original_report':pypin}),flush=True)
 env={'PATH':'/usr/bin:/bin','LC_ALL':'C','TMPDIR':str(OUT/'tmp'),'ATEN_CPU_CAPABILITY':'avx2','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'}
 tools=[]
 for name,flag in [('version','-dumpfullversion'),('cc1plus','-print-prog-name=cc1plus'),('collect2','-print-prog-name=collect2'),('assembler','-print-prog-name=as'),('linker','-print-prog-name=ld'),('libstdcxx','-print-file-name=libstdc++.so'),('libgcc','-print-file-name=libgcc.a'),('libgcc_s','-print-file-name=libgcc_s.so.1'),('crtbegin','-print-file-name=crtbeginS.o'),('crtend','-print-file-name=crtendS.o')]:
  stdout,stderr=process('compiler-discover-'+name,[str(COMPILER),flag],env,seconds=30);need(not stderr,'compiler discovery empty stderr');value=stdout.decode().strip();row={'name':name,'reported':value}
  if name!='version':
   p=Path(value) if '/' in value else Path('/usr/bin')/value;p=p.resolve(strict=True);row.update({'resolved_path':str(p),'physical_version':version(p.lstat()),**pin(p)})
  tools.append(row)
 dump(OUT/'COMPILER_INPUTS.json',{'driver':{'path':str(COMPILER),**EXPECTED_COMPILER},'discovered':tools})
 command=[str(COMPILER),'-std=c++20','-O0','-g0','-pipe','-D_GLIBCXX_USE_CXX11_ABI='+str(int(imported['CXX11_ABI'])),'-I'+str(include),'-I'+str(include/'torch/csrc/api/include'),str(OUT/'SCALAR_CLASS_ORACLE.cpp'),'-L'+str(SITE/'torch/lib'),'-Wl,-rpath,'+str(SITE/'torch/lib'),'-Wl,--trace','-ltorch_cpu','-lc10','-o',str(OUT/'scalar-class-oracle')]
 process('compile',command,env,seconds=300);binarypin=pin(OUT/'scalar-class-oracle');need(binarypin['bytes']<=16*1024**2,'bounded observer ELF');dump(OUT/'OBSERVER_ELF.json',binarypin)
 cases,request=cpp_cases();casepin=dump(OUT/'EXPLICIT_CPP_CASES.json',cases);requestpin=fresh(OUT/'CPP_REQUEST.txt',request)
 stdout,stderr=process('cpp-observe',[str(OUT/'scalar-class-oracle'),str(OUT/'CPP_MAPS.txt')],env,request,seconds=600)
 torch_executed=True
 lines=stdout.decode('utf-8').splitlines();need(len(lines)==len(cases['rows'])+2 and lines[0]=='HEADER\t48\t6\t9','whole C++ initial header and exact record count')
 observed=[]
 for expected,line in zip(cases['rows'],lines[1:-1]):
  fields=line.split('\t');need(len(fields)==11 and fields[0]=='Q' and int(fields[1])==expected['id'] and int(fields[2])==expected['default'],'complete explicit request identity')
  need(int(fields[6])==expected['default'] and int(fields[8])==0,'default retained and no symbolic value evaluation')
  error=bytes.fromhex(fields[10]).decode('utf-8');result=int(fields[5]);need((not fields[9] and not error and 0<=result<48) or (bool(fields[9]) and bool(error) and result==-1),'full actual result or full native error')
  observed.append({'id':int(fields[1]),'default':int(fields[2]),'actual_a_type':int(fields[3]),'actual_b_type':int(fields[4]),'result':result,'default_after':int(fields[6]),'complex_default_after':int(fields[7]),'symbolic_value_evaluations':int(fields[8]),'error_type':fields[9],'error':error})
 need(lines[-1]=='EOF\t%d\t0\t6'%len(observed),'complete C++ record EOF/default reset');obspin=dump(OUT/'CPP_OBSERVATIONS.json',{'rows':observed,'complete_type_class_rows':cases['type_class_rows'],'payload_boundary_rows':cases['payload_boundary_rows'],'complete_EOF':True,'symbolic_value_evaluations':0,'stderr':identity(stderr)})
 cpp_maps=(OUT/'CPP_MAPS.txt').read_bytes();need(len(cpp_maps)<=1048576,'bounded complete C++ maps');cpp_mapped=mapped_files(cpp_maps);dump(OUT/'CPP_MAPPED_IMAGES.json',cpp_mapped)
 after=admit_prefix(manifest,'after_all_actual_observations');dump(OUT/'PREFIX_AFTER.json',after)
 need(pin(COMPILER)==EXPECTED_COMPILER,'compiler unchanged')
 for row in tools:
  if 'resolved_path' in row:need(pin(Path(row['resolved_path']))=={'bytes':row['bytes'],'sha256':row['sha256']} and version(Path(row['resolved_path']).lstat())==row['physical_version'],'compiler input unchanged')
 for row in py_mapped+cpp_mapped:need(pin(Path(row['path']))=={'bytes':row['bytes'],'sha256':row['sha256']} and version(Path(row['path']).lstat())==row['physical_version'],'actual mapped image unchanged')
 end_limits=resources();need(end_limits['nice']==19 and end_limits['memory.max']==str(MEMORY_MAX),'unchanged original aggregate limits')
 report={'schema':'heptatorch.scalar-result.complete-fixed-reference-observation.v1','status':'PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION_ONLY','elapsed_seconds':time.monotonic()-START,'restoration':RESTORATION_PIN,'prefix_manifest':MANIFEST_PIN,'prefix_before':before,'prefix_after':after,'actual_import':imported,'python_observations':pypin,'cpp_source':CPP_PIN,'cpp_binary':binarypin,'cpp_cases':casepin,'cpp_request':requestpin,'cpp_observations':obspin,'type_class_rows':cases['type_class_rows'],'payload_boundary_rows':cases['payload_boundary_rows'],'actual_cpp_rows':len(observed),'actual_cpp_errors':sum(r['result']==-1 for r in observed),'symbolic_value_evaluations':0,'processes':process_rows,'resource_start':start_limits,'resource_end':end_limits,'limits':{'child_seconds':INNER_SECONDS,'outer_seconds':OUTER_SECONDS,'MemoryMax':MEMORY_MAX,'nice':19},'total_controller_written_bytes_before_report':written,'Torch_executed':True,'old_physical_environment_identity_claimed':False,'source_contract_complete_claimed':False,'native_HIA_observed':False,'runtime_qualified':False}
 result=dump(OUT/'REPORT.json',report);print(json.dumps({'phase':'complete','report':result,'actual_cpp_rows':len(observed),'errors':report['actual_cpp_errors'],'runtime_qualified':False}),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException as error:
  failure={'schema':'heptatorch.scalar-result.actual-reference-failure.v1','error_type':type(error).__name__,'error':str(error),'traceback':traceback.format_exc(),'Torch_executed':torch_executed,'complete_processes':process_rows,'elapsed_seconds':time.monotonic()-START,'runtime_qualified':False}
  if OUT.is_dir() and not (OUT/'FAILURE.json').exists():dump(OUT/'FAILURE.json',failure)
  print(json.dumps(failure),file=sys.stderr,flush=True);raise
