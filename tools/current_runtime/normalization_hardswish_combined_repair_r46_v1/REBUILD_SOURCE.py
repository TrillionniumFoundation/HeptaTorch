"""Rebuild the complete HIA source from the source files packaged alongside this script."""
import argparse,hashlib,json,pathlib,subprocess,sys
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True);p.add_argument("--build-native",action="store_true");a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parent;index=json.loads((root/"BUNDLE_FILES.json").read_bytes())
 assert {x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file()}==set(index)|{"BUNDLE_FILES.json"}
 for name,expected in index.items():
  path=root/name;assert not any(x.is_symlink()for x in(path,*path.parents));raw=path.read_bytes();assert len(raw)==expected["bytes"]and hashlib.sha256(raw).hexdigest()==expected["sha256"],name
 out=pathlib.Path(a.output).absolute();assert not out.exists()
 subprocess.run([sys.executable,"-I","-B","-S",str(root/"increment"/"RECONSTRUCT.py"),"--base",str(root/"base"/"source"),"--client",str(root/"base"/"client14"),"--output",str(out)],check=True)
 if a.build_native:
  source=out/"candidate"/"tools"/"current_runtime"/"source"
  subprocess.run([sys.executable,"-I","-B","-S",str(source.parent/"build.py"),"--manifest",str(source/"manifest.json"),"--source-root",str(source),"--compiler",str(root/"toolchain"/"stack-module-compiler"),"--linker",str(root/"toolchain"/"stack-linker-session"),"--output",str(out/"cold")],check=True,env={"PATH":""})
if __name__=="__main__":main()
