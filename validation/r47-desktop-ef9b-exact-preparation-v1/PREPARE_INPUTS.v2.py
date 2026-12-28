"""Exact desktop input materialization only. Models and SOURCE are not executed."""
import ast,base64,concurrent.futures,hashlib,json,os,pathlib,socket,stat,subprocess,sys,time,traceback,zlib
P=pathlib.Path
CFG=json.loads("{\"schema\":\"r47.highcomplex196.desktop-preparation-inputs.v1\",\"base\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1\",\"package_transport\":{\"bytes\":4570225,\"sha256\":\"268905cb90816819f3cb6d1d10ec16924cd96ead0e311aa72236ca32610b4c07\",\"parts\":[{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/ef9b-package-small.part-000\",\"bytes\":850000,\"sha256\":\"4a8ac0b714b8f8a6d9c5f58e336f42d7e8811b1f14065a974221694f2ab13814\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/ef9b-package-small.part-001\",\"bytes\":850000,\"sha256\":\"b6fd693eb8fb4b14b67df3cc3ac3340282f3098c7cb93fdbd374e18d38b4ba08\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/ef9b-package-small.part-002\",\"bytes\":850000,\"sha256\":\"8e0c940ee5fbe65054c65d7ce44a72b59c50fb621d9120ebe8f395e619790aeb\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/ef9b-package-small.part-003\",\"bytes\":850000,\"sha256\":\"d6b914010f400d761709d0d8b0208b238165c7451e20369b7988121223f27c19\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/ef9b-package-small.part-004\",\"bytes\":850000,\"sha256\":\"3f9c5fa9dcd4e78ea113da3be5ae7fe0d911e4770dce01a55c7d7076132ee549\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/ef9b-package-small.part-005\",\"bytes\":320225,\"sha256\":\"d297d067f0e60b052d1e38996ed8103621b9d157a021e9ce6d44665925f6eb10\"}]},\"model_transport\":{\"bytes\":2277804,\"sha256\":\"bdcedc2c9c372d13050aa6cfa072925aa39eef3319cf60d5462b16bbd7d3b31e\",\"parts\":[{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/model-controls.part-000\",\"bytes\":850000,\"sha256\":\"baaec0920cee2fa23e879eaf3092bc9a236cfab2143d655924fbce360a60aca4\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/model-controls.part-001\",\"bytes\":850000,\"sha256\":\"6dd9ed6ebed3219b22e88b4a8f2577e78995760c03b4a6ee3e19c63e6e253574\"},{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/transport/model-controls.part-002\",\"bytes\":577804,\"sha256\":\"4f9b42428a90c2723d5992849e810703b5b9a23a7c80fa78001fbf3fbdcf2fe2\"}]},\"package_manifest\":{\"bytes\":20418,\"sha256\":\"f75c910426eeb6eb7ae54420bc1bae1fa20f51aea6cba02407abdf6efcf455f0\"},\"materializer\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/MATERIALIZE_EF9B.py\",\"bytes\":12042,\"sha256\":\"7088933b34052f4fff8df7a9b8c4c9a91c70102a856ab43cc948732c4a4e0562\"},\"records_compressed\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/original-inputs/SELECTED_ORIGINAL_RECORDS.json.zlib\",\"bytes\":897033,\"sha256\":\"5235e082847ce8851ec13493d9249bd310e3d33fa6143f00c760ac724d3627a9\"},\"records_decoded\":{\"bytes\":25802326,\"sha256\":\"40ebfc4c216e9f0432ed6872fb02413fbfdddd730d1a8ffd8e2fe2e9d67a343c\"},\"model_manifest\":{\"bytes\":4894,\"sha256\":\"faeb6070f06eb6b2ace9b47dc58f50f56413f1de94eae195fe3903cda8bffe47\"},\"original_ef9b_index\":{\"bytes\":38888,\"sha256\":\"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243\"},\"original_ef9b_runtime\":{\"bytes\":15647368,\"sha256\":\"bf6be1bf0acfd26708fc56c932653fb370f060433830b2c1747cdf60d8c639ff\"},\"case_ids\":[1002,1003,1004,1005,1006,1007,1020,1021,1022,1023,1024,1025,1038,1039,1040,1041,1042,1043,1056,1057,1058,1059,1060,1061,1074,1075,1076,1077,1078,1079,1092,1093,1094,1095,1096,1097,1110,1111,1112,1113,1114,1115,1128,1129,1130,1131,1132,1133,1146,1147,1148,1149,1150,1151,1164,1165,1166,1167,1168,1169,1182,1183,1184,1185,1186,1187,1200,1201,1202,1203,1204,1205,1218,1219,1220,1221,1222,1223,1236,1237,1238,1239,1240,1241,1254,1255,1256,1257,1258,1259,1272,1273,1274,1275,1276,1277,1290,1291,1292,1293,1294,1295,1308,1309,1310,1311,1312,1313,1326,1327,1328,1329,1330,1331,1344,1345,1346,1347,1348,1349,1362,1363,1364,1365,1366,1367,1380,1381,1382,1383,1384,1385,2280,2281,2282,2283,2284,2285,2298,2299,2300,2301,2302,2303,2467,2468,2470,2471,2473,2474,2476,2477,2479,2480,2482,2483,2485,2486,2488,2489,2491,2492,2494,2495,2497,2498,2500,2501,2891,2892,2893,2894,2897,2898,2899,2900,2903,2904,2905,2906,2908,2909,2914,2915,2916,2917,2920,2921,2922,2923,2926,2927,2928,2929,2931,2932],\"host_alias\":\"desktop\",\"account\":\"qian-qi\",\"uid\":1000}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=P(path);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute nonsymbolic input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)==ident(e),"whole input "+str(p))
 return b
def put(path,data):
 p=P(path);b=data if isinstance(data,bytes)else enc(data)
 need(not any(q.is_symlink()for q in(p,*p.parents)),"nonsymbolic output");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback");return dict(path=str(p),**pin(b))
def rel(n):
 p=P(n);need(type(n)is str and n and not p.is_absolute()and ".."not in p.parts and "\\"not in n and p.as_posix()==n,"normalized member path");return p
def transport(e):
 b=b"".join(read(q["path"],q)for q in e["parts"]);need(pin(b)==ident(e),"complete transport");return json.loads(b)
def members(p):return {x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file()}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python -I -S -B")
 base=P(CFG["base"]);out=base/"preparation-v2";need(not out.exists(),"fresh preparation")
 out.mkdir();start=time.monotonic();R=dict(schema="r47.highcomplex196.desktop-preparation.actual.v1",status="STARTING",host_alias="desktop",hostname=socket.gethostname(),uid=os.getuid(),pid=os.getpid(),SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,old_host_qualification_transferred=False)
 try:
  need(os.getuid()==CFG["uid"],"declared target account")
  source_package=base/"ef9b-package";package=base/"ef9b-package-v2";need(not package.exists(),"fresh complete package");package.mkdir();payload=transport(CFG["package_transport"])
  need(payload["schema"]=="r47.exact-ef9b-small-package-transport.v1"and len(payload["files"])==116,"complete small package")
  data={}
  for n,e in payload["files"].items():
   rel(n);need(("whole_utf8"in e)!=("data_base64"in e),"one transport encoding")
   b=e["whole_utf8"].encode()if"whole_utf8"in e else base64.b64decode(e["data_base64"],validate=True)
   need(pin(b)==ident(e),"whole package member");data[n]=b
  manifest=json.loads(data["PACKAGE_MANIFEST.json"]);need(pin(data["PACKAGE_MANIFEST.json"])==CFG["package_manifest"],"original package manifest")
  expected=set(manifest["files"])|{"PACKAGE_MANIFEST.json"};need(len(expected)==125 and set(data)<=expected,"all125 package closure")
  retained=expected-set(data);sidecars=json.loads("[\"portable-parent/data/.hepta-lock-0f799102b7a7e7fda71b1815\",\"portable-parent/data/.hepta-lock-35b847bb2024d847d545282f\",\"portable-parent/data/.hepta-lock-5e275d7b6ddadfc7d4133cc8\",\"portable-parent/data/.hepta-lock-742ee1933c40a822c0b38789\",\"portable-parent/data/.hepta-lock-769f10a9c3247847ee334d95\",\"portable-parent/data/.hepta-lock-7a3282e0cdda3824c6d7c2ed\",\"portable-parent/data/.hepta-lock-82b6075fc6252189b80fedcc\",\"portable-parent/data/.hepta-lock-cc6fc1c2421886b118aa25c9\",\"portable-parent/data/.hepta-lock-d3bc96d97d745d3cf2cc1a02\"]")
  need(len(retained)==9 and members(source_package)==retained|set(sidecars),"exact original nine parts and observed transport locks")
  for n in sidecars:need(read(source_package/rel(n))==b"","unchanged zero-byte transport lock")
  originals={n:read(source_package/rel(n),manifest["files"][n])for n in retained}
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,package/rel(n),b)for n,b in originals.items()];copied=[f.result()for f in futures]
  need(members(package)==retained,"fresh package contains exactly nine immutable parts")
  R["original_transport_parts"]={n:dict(path=str(source_package/rel(n)),**pin(b))for n,b in originals.items()}
  R["original_transport_sidecars_retained"]=sidecars
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,package/rel(n),b)for n,b in data.items()];written=[f.result()for f in futures]
  need(members(package)==expected,"exact complete125 package membership")
  package_rows={n:dict(path=str(package/rel(n)),**pin(read(package/rel(n),manifest["files"].get(n,CFG["package_manifest"]))))for n in sorted(expected)}
  syntax={}
  for n in sorted(expected):
   if n.endswith(".py"):
    b=read(package/rel(n));ast.parse(b,n);compile(b,n,"exec");syntax[n]=pin(b)
  mat=read(CFG["materializer"]["path"],CFG["materializer"]);ast.parse(mat);compile(mat,CFG["materializer"]["path"],"exec");syntax["MATERIALIZE_EF9B.py"]=pin(mat)
  R["package_files"]=package_rows;R["syntax"]=syntax;R["subprocesses"]=[]
  commands=[("original-reader",["/usr/bin/python3","-I","-S","-B",str(package/"READ_PACKAGE.py"),"--materialize",str(base/"inputs")],"PASS_COMPLETE_PORTABLE_PARENT110_AND_RECORDED_SOURCE"),("exact-ef9b",["/usr/bin/python3","-I","-S","-B",CFG["materializer"]["path"],"--source-package",str(package),"--inputs",str(base/"inputs"),"--output",str(base/"ef9b")],"PASS_EXACT_EF9B_BYTES_MATERIALIZATION_ONLY")]
  for name,argv,status in commands:
   so=out/(name+".stdout");se=out/(name+".stderr");started=time.monotonic()
   with so.open("xb")as f,se.open("xb")as g:
    process=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=f,stderr=g,cwd=base,timeout=165)
    f.flush();g.flush();os.fsync(f.fileno());os.fsync(g.fileno())
   stdout=read(so);stderr=read(se);row=dict(name=name,argv=argv,cwd=str(base),exit_code=process.returncode,elapsed_seconds=time.monotonic()-started,stdout=dict(path=str(so),**pin(stdout)),stderr=dict(path=str(se),**pin(stderr)))
   R["subprocesses"].append(row);need(process.returncode==0,"complete materialization process "+name);value=json.loads(stdout);need(value["status"]==status,"materialization terminal "+name);row["terminal"]=value
  physical=json.loads(read(base/"ef9b/MATERIALIZED_FILES.json"));index_raw=read(base/"ef9b/STATIC_SOURCE_INDEX.original.json",CFG["original_ef9b_index"]);index=json.loads(index_raw)
  need(physical["source_executed"]is False and physical["native_executed"]is False,"materialization scope")
  for group in("source82","client14","canonical_client14"):
   need(set(physical["files"][group])==set(index[group]),"all original members")
   for n,e in physical["files"][group].items():read(e["path"],index[group][n])
  read(base/"ef9b/candidate/source82/tools/current_runtime/source/runtime.hepta",CFG["original_ef9b_runtime"])
  packed=read(CFG["records_compressed"]["path"],CFG["records_compressed"]);z=zlib.decompressobj()
  records=z.decompress(packed,CFG["records_decoded"]["bytes"]+1);need(not z.unconsumed_tail and z.eof and not z.unused_data,"complete original196 stream");records+=z.flush()
  need(pin(records)==CFG["records_decoded"],"whole original196 bytes");v=json.loads(records)
  need(v["schema"]=="r47.highcomplex196.original3043.selected-whole-records.v1"and v["selected_ids"]==CFG["case_ids"]and len(v["rows"])==196,"exact original population")
  rp=put(base/"original-inputs/SELECTED_ORIGINAL_RECORDS.json",records)
  model_payload=transport(CFG["model_transport"]);code=P(model_payload["control_directory"])
  need(code==base/"controls-v1"and code.is_dir()and not members(code),"fresh model control directory")
  files={}
  for n,e in model_payload["files"].items():
   need(len(rel(n).parts)==1,"flat model controls");b=e["whole_utf8"].encode();need(pin(b)==ident(e),"complete model control")
   files[n]=b
  need(len(files)==32 and pin(files["CONTROL_MANIFEST.json"])==CFG["model_manifest"],"complete32 model controls")
  cm=json.loads(files["CONTROL_MANIFEST.json"]);need(set(cm["files"])|{"CONTROL_MANIFEST.json"}==set(files),"all declared model controls")
  for n,e in cm["files"].items():need(pin(files[n])==e,"model manifest identity")
  projection=json.loads(files["DESKTOP_LOCATOR_PROJECTION.json"])
  for row in projection["changes"]:
   before=row["before"]["whole_utf8"].encode();after=row["after"]["whole_utf8"].encode()
   need(pin(before)==ident(row["before"])and pin(after)==ident(row["after"])and after==files[row["file"]],"whole locator projection")
   a=json.loads(before)
   for edit in row["edits"]:
    if not edit["path"]:need(a==edit["before"],"whole metadata preimage");a=edit["after"];continue
    t=a
    for key in edit["path"][:-1]:t=t[key]
    need(t[edit["path"][-1]]==edit["before"],"exact locator preimage");t[edit["path"][-1]]=edit["after"]
   need(a==json.loads(after),"complete locator result")
   for edit in reversed(row["edits"]):
    if not edit["path"]:need(a==edit["after"],"whole metadata postimage");a=edit["before"];continue
    t=a
    for key in edit["path"][:-1]:t=t[key]
    need(t[edit["path"][-1]]==edit["after"],"exact locator postimage");t[edit["path"][-1]]=edit["before"]
   need(a==json.loads(before),"complete locator inverse")
  old_manifest=json.loads(projection["original_control_manifest"]["whole_utf8"])
  for n in projection["model_bodies_unchanged"]:need(pin(files[n])==old_manifest["files"][n],"original complete model/supervisor body")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,code/n,b)for n,b in files.items()];model_written=[f.result()for f in futures]
  model_inputs={}
  for n,b in files.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
  for role in("NUMERICAL","OWNER"):
   q=json.loads(files["REQUEST_"+role+".json"]);need(q["timeout_seconds"]==180 and q["memory_max_bytes"]==2147483648,"original model resources")
   for k,e in q["inputs"].items():read(e["path"],e);model_inputs[e["path"]]=ident(e)
  for n,e in package_rows.items():read(e["path"],e)
  for n,b in files.items():need(read(code/n)==b,"terminal model control readback")
  R.update(status="PASS_EXACT_DESKTOP_EF9B_AND_MODEL_INPUT_MATERIALIZATION_ONLY",ef9b_assembly=str(base/"ef9b/candidate"),ef9b_index=dict(path=str(base/"ef9b/STATIC_SOURCE_INDEX.original.json"),**CFG["original_ef9b_index"]),ef9b_physical_map=dict(path=str(base/"ef9b/MATERIALIZED_FILES.json"),**pin(read(base/"ef9b/MATERIALIZED_FILES.json"))),records=rp,model_controls=model_written,model_inputs=model_inputs,all125_package_files_exact=True,all110_ef9b_files_exact=True,all32_model_controls_exact=True,all_original_model_bodies_unchanged=True)
 except BaseException as e:R.update(status="FAIL_DESKTOP_INPUT_MATERIALIZATION_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["elapsed_seconds"]=time.monotonic()-start;report=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=report,ef9b_assembly=R.get("ef9b_assembly"),ef9b_index=R.get("ef9b_index"),ef9b_physical_map=R.get("ef9b_physical_map"),SOURCE_executed=False,model_executed=False,native_executed=False))
  print(json.dumps(dict(status=R["status"],report=report,handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
