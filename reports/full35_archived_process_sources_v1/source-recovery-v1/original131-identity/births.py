"""Record the original Popen child identity without changing any original I/O."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:raise ValueError(message)
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')

class Births:
    def __init__(self,output,allowed):
        self.output=Path(output);self.output.mkdir(parents=True,exist_ok=False)
        (self.output/'executables').mkdir()
        self.allowed=set(allowed);self.rows=[];self.processes=[]
    def __getattr__(self,name):return getattr(subprocess,name)
    def Popen(self,argv,*args,**kwargs):
        need(type(argv)is list and len(argv)==1 and not args,'one original native executable')
        path=Path(argv[0]).resolve(strict=True);raw=path.read_bytes();pin=identity(raw)
        need(pin['sha256'] in self.allowed and kwargs.get('env')=={'PATH':''},'fixed original native image/environment')
        directory=self.output/('child-%04d'%len(self.rows));directory.mkdir()
        row=dict(index=len(self.rows),argv=list(argv),executable=pin,started=False,exit_code=None,
                 directory=str(directory),identity_source='original Popen and independent /proc reads')
        self.rows.append(row);self.processes.append(None);save(directory/'birth.json',row)
        process=None
        try:
            process=subprocess.Popen(argv,**kwargs)
            self.processes[row['index']]=process;row.update(started=True,pid=process.pid)
            birth=Path('/proc/%d/stat'%process.pid).read_bytes();fields=birth[birth.rfind(b')')+2:].split()
            need(int(birth.split(b' ',1)[0])==process.pid and int(fields[1])==os.getpid(),
                 'actual original process birth and parent')
            (directory/'birth.proc-stat.bin').write_bytes(birth)
            actual=Path('/proc/%d/exe'%process.pid).read_bytes();need(actual==raw,'whole original /proc executable')
            artifact=self.output/'executables'/(pin['sha256']+'.bin')
            if artifact.exists():need(artifact.read_bytes()==actual,'whole repeated actual executable content')
            else:artifact.write_bytes(actual)
            row.update(start_ticks=int(fields[19]),parent_pid=int(fields[1]),birth=identity(birth),
                       actual_proc_exe=identity(actual),actual_exe_artifact=str(artifact.relative_to(self.output)),
                       complete_actual_proc_exe_read=True)
            save(directory/'birth.json',row)
            return process
        except BaseException:
            row['capture_failed']=True
            if process is not None:
                if process.poll() is None:process.kill()
                process.communicate(timeout=30);row['exit_code']=process.returncode;row['forced_cleanup']=True
            save(directory/'birth.json',row)
            raise
    def finish(self,success):
        for row,process in zip(self.rows,self.processes):
            if process is None:
                need(not success,'original Popen did not create a child')
                save(Path(row['directory'])/'terminal.json',row)
                continue
            if process.poll() is None:
                need(not success,'original process still alive at claimed completion')
                process.kill();process.communicate(timeout=30);row['forced_cleanup']=True
            row['exit_code']=process.returncode
            need(type(row['exit_code'])is int,'actual original terminal exit')
            if success:need(not row.get('forced_cleanup') and not row.get('capture_failed'),'original normal execution')
            save(Path(row['directory'])/'terminal.json',row)
        need(len(self.rows)==len(self.processes),'no uncaptured actual Popen child')
        save(self.output/'population.json',self.rows)
        return self.rows
