"""Restore every public-run evidence file with complete byte/mode validation."""
import argparse,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from capsule import restore
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True,type=pathlib.Path);a=p.parse_args()
 r=restore(pathlib.Path(__file__).resolve().parent,a.output,"PUBLIC_ARCHIVES.json","PUBLIC_FILES.json")
 import json
 print(json.dumps(r,sort_keys=True))
