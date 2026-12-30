import argparse,hashlib,importlib,importlib.metadata,json,os,pathlib,sys
ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--site-packages",required=True);args=ap.parse_args()
out=pathlib.Path(args.output);out.mkdir(parents=True,exist_ok=False)
def pin(p):
 p=pathlib.Path(p);b=p.read_bytes();s=p.stat();return {"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"mode":oct(s.st_mode&4095),"device":s.st_dev,"inode":s.st_ino}
def put(n,v):
 p=out/n;b=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode() if not isinstance(v,bytes) else v;p.write_bytes(b);return pin(p)
def audit(event,a):
 if event=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("Torch import prohibited in stdlib-only prefix smoke")
 if event=="subprocess.Popen" or event=="os.system" or event.startswith("os.exec") or event.startswith("socket.connect"):raise RuntimeError("process/network prohibited in prefix smoke")
sys.addaudithook(audit)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert sys.version_info[:3]==(3,12,16)
names=("unicodedata","_decimal","termios","_asyncio","_statistics","_lsprof","_posixshmem","_ssl","cmath","_queue","mmap","_multiprocessing","grp","_heapq","_pickle","_contextvars","_ctypes","_posixsubprocess","_datetime","array","select","_socket","_sha2","_random","_csv","binascii","_bisect","_lzma","_bz2","zlib","_struct","_json","_blake2","_hashlib","fcntl","math","_opcode")
mods={}
for n in names:
 m=importlib.import_module(n);p=getattr(m,"__file__",None);mods[n]={"origin":getattr(m.__spec__,"origin",None),"file":pin(p) if p else None}
site=pathlib.Path(args.site_packages)
distributions=[{"name":d.metadata.get("Name"),"version":d.version,"metadata":pin(pathlib.Path(d._path)/"METADATA")} for d in importlib.metadata.distributions(path=[str(site)])]
assert len(distributions)==12 and {x["name"].lower().replace("_","-").replace(".","-"):x["version"] for x in distributions}=={"torch":"2.15.0+cpu","numpy":"2.3.5","fsspec":"2026.9.0","networkx":"3.7","setuptools":"78.1.0","sympy":"1.14.0","mpmath":"1.3.0","typing-extensions":"4.16.0","filelock":"4.2.4","jinja2":"3.1.6","markupsafe":"3.0.3","pip":"26.3"}
loaded={n:pin(m.__file__) for n,m in sorted(sys.modules.items()) if getattr(m,"__file__",None) and pathlib.Path(m.__file__).is_file()}
raw=pathlib.Path("/proc/self/maps").read_bytes();maps={}
for line in raw.decode().splitlines():
 parts=line.split(maxsplit=5)
 if len(parts)==6 and parts[5].startswith("/") and pathlib.Path(parts[5]).is_file():maps[parts[5]]=pin(parts[5])
assert "torch" not in sys.modules
r={"status":"PASS_RELOCATED_UV_STDLIB_ONLY","python":pin(sys.executable),"python_version":sys.version,"prefix":sys.prefix,"base_prefix":sys.base_prefix,"sys_path":sys.path,"flags":str(sys.flags),"imported_original37_module_names":mods,"installed_distribution_metadata":distributions,"loaded_module_files":put("LOADED_MODULE_FILES.json",loaded),"mapped_files":put("MAPPED_FILES.json",maps),"raw_maps":put("process.maps",raw),"Torch_imported":False,"Hepta_native_executed":False,"qualification":False,"reference_ready":False}
rp=put("REPORT.json",r);print(json.dumps({"report":rp,"stdlib_modules":len(mods),"Torch_imported":False}),flush=True)
