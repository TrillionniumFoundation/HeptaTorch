"""Execute the byte-unchanged strict 66-product reader with explicit path remapping."""
import argparse, importlib.util, json, sys
from pathlib import Path


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ['reader','input-map','restored','native','output']:p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();root=a.restored.resolve(strict=True);mapping=json.loads(a.input_map.read_bytes())
    spec=importlib.util.spec_from_file_location('complete_original_product_reader',a.reader)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    def mapped(value):
        q=Path(value);q=Path(mapping.get(str(q),str(q)))
        # Original input paths must map into this full restoration; output is new.
        if q.resolve()==a.output.resolve():return q
        q.resolve().relative_to(root)
        return q
    module.Path=mapped
    sys.argv=[str(a.reader),'--native',str(a.native),'--output',str(a.output)]
    module.main()


if __name__=='__main__':main()
