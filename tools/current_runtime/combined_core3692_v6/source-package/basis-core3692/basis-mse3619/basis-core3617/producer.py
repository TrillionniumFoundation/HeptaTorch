from pathlib import Path
HERE=Path(__file__).resolve().parent
def generate(parent,out):
    namespace={"__file__":str(HERE/"producer-source.py"),"HERE":HERE,"parent":parent,"out":out}
    exec(compile((HERE/"producer-source.py").read_bytes(),str(HERE/"producer-source.py"),"exec"),namespace,namespace)
    return namespace["source"].encode(),namespace["proof"]
