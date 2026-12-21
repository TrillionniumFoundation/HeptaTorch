import base64,gzip,hashlib,importlib.util,json,os,stat,subprocess,sys
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode)
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def semantic(x):return {k:v for k,v in x.items() if k not in ('inputs_before','inputs_after')}
def python(script,*args):return [sys.executable,'-I','-S','-B',str(script),*map(str,args)]
def checkpoint(path,output):
    outer=json.loads(path.read_bytes());z=base64.b64decode(outer['payload'],validate=True)
    assert hashlib.sha256(z).hexdigest()==outer['compressed_sha256']
    raw=gzip.decompress(z);assert pin(raw)=={'bytes':outer['payload_bytes'],'sha256':outer['payload_sha256']}
    data=json.loads(raw);seen=set();output.mkdir(parents=True,exist_ok=False)
    for row in data['rows']:
        original=PurePosixPath(row['path']);assert original.is_absolute() and '..' not in original.parts
        name=PurePosixPath(*original.parts[1:]);assert name.as_posix() not in seen;seen.add(name.as_posix())
        b=base64.b64decode(row['base64'],validate=True);assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
        assert row['mode']&~0o777==0;put(output/name,b,row['mode']);assert (output/name).read_bytes()==b
    return data
class Runner:
    def __init__(self,originals,output):self.originals=originals;self.output=output;self.commands=[]
    def execute(self,label,argv,expected=0,timeout=300):
        out=self.output;control=out/'processes'/label
        invocation=python(self.originals/'f32-inputs/source/supervise.py','--control',control,'--timeout',str(timeout),'--',*argv)
        process=subprocess.run(invocation,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        put(out/'driver-streams'/(label+'.stdout.bin'),process.stdout);put(out/'driver-streams'/(label+'.stderr.bin'),process.stderr)
        terminal=json.loads((control/'terminal.json').read_bytes())
        assert process.returncode==terminal['exit_code']==expected,(label,terminal,process.stderr)
        assert terminal['process_stopped'] and not terminal['timed_out'] and terminal['stdout_eof'] and terminal['stderr_eof']
        assert terminal['stderr']['bytes']==0 and not process.stderr
        assert pin((control/'stdout.bin').read_bytes())==terminal['stdout'] and pin((control/'stderr.bin').read_bytes())==terminal['stderr']
        self.commands.append({'label':label,'argv':invocation,'expected_exit':expected,'terminal':terminal})
        put(out/('commands-through-'+label+'.json'),encode(self.commands))
