import subprocess,sys
for _ in range(24):
 p=subprocess.Popen([sys.executable,'-I','-S','-c','pass'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);assert p.wait(timeout=1)==0
sys.stdout.write('all24-fast-exits\n');sys.stderr.write('exact-stderr\n')
