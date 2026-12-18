"""All original source/Model/numeric gates plus original lifetime-scope checks."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.numeric()
ORIGINAL=adapter.BASE/"native_preflight.py"
raw=binding.read(ORIGINAL)
contract=json.loads(binding.read(HERE/"source-gate-derivation.json"))
binding.need(binding.derive.pin(raw)==contract["original"],"whole original retained96 source gate")
source,inverse=binding.derive.apply(raw,[(x["before"],x["after"],x["count"]) for x in contract["edits"]],contract["label"])
binding.need(binding.derive.pin(source.encode())==contract["effective"],"whole original source gate with explicit new paths")
scope=dict(__name__="retained96_entire_original_source_gate",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)
exec(compile(source,str(ORIGINAL)+":explicit3397-consumer","exec",dont_inherit=True,optimize=0),scope)
dependency=binding.load(HERE/"dependency_admission.py","retained96_actual_execution_dependency_admission")
DERIVATION=dict(whole_original_source_gate_inverse=inverse,original96_and_Model_numeric_predicates_unchanged=True)
def main():
 proof=dependency.check(binding,sys.modules["engine"])
 result=scope["main"]()
 output=Path(sys.argv[sys.argv.index("--output")+1])
 binding.save(output/"execution-dependencies.json",proof)
 return result
if __name__=="__main__":main()
