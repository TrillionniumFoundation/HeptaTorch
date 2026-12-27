import runpy,sys
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","socket.__new__","socket.connect"):raise RuntimeError("prepare validation forbids external execution and network: "+event)
sys.addaudithook(audit)
p=sys.argv[1];sys.argv=sys.argv[1:];runpy.run_path(p,run_name="__main__")
