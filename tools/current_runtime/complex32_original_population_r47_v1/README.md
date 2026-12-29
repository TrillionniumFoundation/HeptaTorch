# Complete original Complex32 population runner

`RUN.py` selects every original case whose source, target, or either dtype is
Complex32. The pinned 3043-case plan gives 257, 257 or 478 cases respectively.
The request must list the exact complete ordered selection. It supplies pinned
source110, image/build, reference, original observation/comparison controller
and Owner observer inputs. Each client executes separately.

The original numerical observation, strict diff and Owner/replay functions are
extracted and executed in full. The original 128-case reference batch boundaries
are retained. Short batch labels avoid filesystem limits for large selections.
The process requires the original native 1200-second / 4-GiB aggregate cgroup
envelope and forbids numerical fallback or extra native children.

`PARENT_RUN.py` is the unchanged selected-case controller. `DERIVATION.json`
contains complete reversible edits and exact before/after identities. The
extended population uses the original full-native resource budget; the parent
selected-case diagnostic used its separate 180-second / 2-GiB budget.

```sh
python3 -I -S -B RUN.py --request /absolute/path/request.json
```

The caller must run inside the declared cgroup with its outer timeout. Exit zero
requires every selected case to match and every capture/replay batch to finish.
Partial dtype populations do not qualify complete original3043 or full SOURCE.
