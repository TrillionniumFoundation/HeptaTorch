# Complete F64 training source union

This package composes the exact 3152 retained/empty-gradient optimizer source, the original 3151 nonoverlapping SGD layout extension, and the original 3161 two-direct-leaf F64 add/multiply extension. Each donor is regenerated through its complete frozen producer before its whole source is compared with the corresponding actual source. Existing numerical qualifications are not transferred.

The union replaces exactly six complete functions: `f64sgd2971_step`, `binary`, `f64ad_node_valid`, `f64ad_backward`, `tensor_row_release`, and `dtype_original_graph_node_release`. Fifteen whole donor functions are added. Every other 3152 function remains byte-identical, including retained/empty SGD dispatch, zero-gradient operations, partial backward, matrix operations, and typed release layers. Each of the five binary wrappers must first match its entire original 3147 body within 3152. Its complete previous-body alias is preserved.

The new producer retains the original strict parser, every-function SSA validation, complete call ABI/DAG checks, and original structural validation. It separately rechecks every inherited read-only closure, including retained and empty-gradient optimizer selectors whose node-validation dependencies now include the binary AD validator. All layout and binary selector closures must match their complete original donor bodies. Eight real source corruptions must be rejected. The complete 3152 source is restored byte for byte by the union inverse.

`freeze_lock.py` reads all physical inherited files and the five new producer/document files before writing the exact input lock. `compose.py` requires all thirteen actual source paths explicitly. Source admission, fresh paired compilation, and each numerical/Owner/raw-replay population remain distinct gates.

Current status: authored source only. No cold-build or numerical qualification is claimed for this union.
