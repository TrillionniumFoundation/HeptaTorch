import hashlib,json,pathlib,subprocess,sys,time
R=pathlib.Path('/var/tmp/HeptaTorch-e822-f64-binary-v2')
C=R/'final-current-client-v1-controller';C.mkdir(exist_ok=False)
req=json.load(sys.stdin)
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
driver=R/'final_current_client_driver_v1.py'
assert pin(driver)=={'bytes':5746,'sha256':'820e1947f55ce8a93bd6b2cadd33dc2f02743cb60138d8f3e47a507cc13f0e76'}
manifest=pathlib.Path('/var/tmp/HeptaTorch-e822-frontend-union-v1/complete13-buffer-owned-v1/manifest.json')
assert pin(manifest)=={'bytes':4735,'sha256':'c6913ec5f49a0917f3b48c131d67330bfb49f6c3e1e0ae4418eeb80f1168eb82'}
assert req['client_pins']==json.loads(manifest.read_text())['modules'] and len(req['client_pins'])==13
cold=pathlib.Path(req['binary']).parent
expected={'heptatorch':req['binary_sha256'],'runtime.hepta':'60d443f75fcf73f1dae0f09a9a3e6cd2f8de24dbcd76e571141d22932c8ae70e','manifest.json':'94f428219e6c5ded4a913f4f44c9fefcfb59e0d1c65d50ad86d2e721328bb37b','build.json':'4d21b4333210a2c06d9ac99f3cc013955339329b710e78ce42909d2fa24b7e08'}
before={n:pin(cold/n) for n in expected}
assert all(before[n]['sha256']==h for n,h in expected.items())
argv=['/usr/bin/python3','-I','-S','-B',str(driver)]
write(C/'request.json',{'argv':argv,'driver':pin(driver),'stdin':req,'manifest':pin(manifest),'native_products':before,'variant':'complete13-buffer-owned-v1','error12_native_path_qualified':False})
begin=time.monotonic()
with (C/'stdout').open('wb') as out,(C/'stderr').open('wb') as err:
 try:p=subprocess.run(argv,input=json.dumps(req).encode(),stdout=out,stderr=err,timeout=1800);status=p.returncode;timed_out=False
 except subprocess.TimeoutExpired:status=124;timed_out=True
after={n:pin(cold/n) for n in expected}
assert before==after
terminal={'exit_code':status,'timed_out':timed_out,'seconds':time.monotonic()-begin,'stdout':pin(C/'stdout'),'stderr':pin(C/'stderr'),'native_products_unchanged':before==after,'driver':pin(driver),'manifest':pin(manifest)}
write(C/'terminal.json',terminal);print(json.dumps(terminal),flush=True)
raise SystemExit(status)
