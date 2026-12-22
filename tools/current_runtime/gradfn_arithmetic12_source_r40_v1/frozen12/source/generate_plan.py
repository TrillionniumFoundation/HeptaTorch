"""Fixed input population; no expected Node names or derivative calculation."""
import json
def generate():
    operations=("add","mul","sum","neg","relu","sigmoid")
    return [{"id":"node12-"+dtype+"-"+str(i+1).zfill(2),"dtype":dtype,
             "scenario":{"name":op},"values":[[1,2],[3,4]]}
            for dtype in ("float32","float64") for i,op in enumerate(operations)]
if __name__=="__main__":print(json.dumps(generate(),indent=2,sort_keys=True))
