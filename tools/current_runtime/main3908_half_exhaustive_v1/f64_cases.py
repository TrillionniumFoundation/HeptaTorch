"""Explicit current51 positive obligations; never replaces the original AD597 population."""
import math
import common as C

NAMES={12:"exp",14:"sigmoid",15:"tanh"}
def read(env):
    data=env["inputs"].bind(C.HERE/"f64-cases.json",env["config"]["local_inputs"]["f64-cases.json"])
    value=C.decode(data)
    C.need(value["schema"]=="heptatorch.main3908.current-f64-independent-literal51.v1"
           and value["source"]==C.SOURCE and value["complete_old597_population_replaced"] is False,
           "fixed current-only literal population")
    rows=[]
    def words(values):
        C.need(all(type(v) is str and len(v)==16 and format(int(v,16),"016x")==v for v in values),
               "canonical exact binary64 literal word")
        return [int(v,16) for v in values]
    for index,row in enumerate(value["cases"]):
        C.need(row["index"]==index and row["kind"] in ("AD","noAD")
               and len(row["shape"])<=4 and all(type(n) is int and n>=0 for n in row["shape"])
               and math.prod(row["shape"])==len(row["logical_words_hex"])
               and row["operations"] and all(op in NAMES for op in row["operations"]),"whole ordered literal case")
        item=dict(index=index,name=row["name"],kind=row["kind"],shape=row["shape"],
                  logical_words=words(row["logical_words_hex"]),operations=row["operations"],
                  gradient_seeds=[words(v) for v in row["gradient_seeds_hex"]],retain_graph=row["retain_graph"])
        if row["kind"]=="AD":
            C.need(len(item["gradient_seeds"])==3 and all(len(x)==len(item["logical_words"]) for x in item["gradient_seeds"])
                   and item["retain_graph"]==[True,True,False],"three explicit original repeat-backward/retention steps")
        else:
            C.need(len(item["operations"])==1 and not item["gradient_seeds"] and not item["retain_graph"],"complete independent noAD branch")
            item.update(storage_words=item["logical_words"],strides=None,offset=0,
                        unary_operation=item["operations"][0],operation=NAMES[item["operations"][0]])
        rows.append(item)
    C.need(len(rows)==51 and sum(r["kind"]=="AD" for r in rows)==27
           and sum(r["kind"]=="noAD" for r in rows)==24
           and {r["operations"][0] for r in rows}=={12,14,15},"whole current-positive obligation population")
    return rows,C.identity(data)
