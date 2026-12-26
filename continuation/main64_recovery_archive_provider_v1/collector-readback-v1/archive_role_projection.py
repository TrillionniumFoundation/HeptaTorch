"""Pure exact role projection for the archive-custody collector successor.

This function reads no files and starts no process. The caller retains its
whole-input, source, report, and transport gates. Embed these complete bytes
in both explicit Outer/PF successors, or bind this exact module as a runtime
input; do not replace a current workflow input without its new authorities.
"""
ARCHIVE_ROLE_REPLACEMENTS = [
  {
    "before": {
      "path": "build/recovery/driver/runner.json",
      "role": "retained-driver-runner-json"
    },
    "after": {
      "path": "build/recovery/driver/runner.json",
      "role": "archive-selected-worker-runner-json"
    }
  },
  {
    "before": {
      "path": "build/recovery/driver/runner.stdout",
      "role": "retained-driver-runner-stdout"
    },
    "after": {
      "path": "build/recovery/driver/runner.stdout",
      "role": "archive-selected-worker-runner-stdout"
    }
  },
  {
    "before": {
      "path": "build/recovery/driver/runner.stderr",
      "role": "retained-driver-runner-stderr"
    },
    "after": {
      "path": "build/recovery/driver/runner.stderr",
      "role": "archive-selected-worker-runner-stderr"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/restore-process/runner.json",
      "role": "retained-restore-runner-json"
    },
    "after": {
      "path": "build/recovery/recovered/custody-process/runner.json",
      "role": "archive-custody-runner-json"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/restore-process/runner.stdout",
      "role": "retained-restore-runner-stdout"
    },
    "after": {
      "path": "build/recovery/recovered/custody-process/runner.stdout",
      "role": "archive-custody-runner-stdout"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/restore-process/runner.stderr",
      "role": "retained-restore-runner-stderr"
    },
    "after": {
      "path": "build/recovery/recovered/custody-process/runner.stderr",
      "role": "archive-custody-runner-stderr"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/report.json",
      "role": "original-retained-report"
    },
    "after": {
      "path": "build/recovery/recovered/report.json",
      "role": "archive-selected-report"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/summary.json",
      "role": "original-retained-summary"
    },
    "after": {
      "path": "build/recovery/recovered/summary.json",
      "role": "archive-selected-summary"
    }
  },
  {
    "before": {
      "path": "build/recovery/driver-readback.json",
      "role": "original-driver-readback"
    },
    "after": {
      "path": "build/recovery/driver-readback.json",
      "role": "archive-selected-driver-readback"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/complete-current-readback.json",
      "role": "original-complete-current-readback"
    },
    "after": {
      "path": "build/recovery/recovered/complete-current-readback.json",
      "role": "archive-selected-current-readback"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/original-restore/REPORT.json",
      "role": "original-restore-report"
    },
    "after": {
      "path": "build/recovery/recovered/original-restore/REPORT.json",
      "role": "archive-custody-report"
    }
  }
]

def project_archive_recovery_roles(emission, priorities, required):
    if type(emission) is not list or type(priorities) is not list or type(required) is not list:
        raise ValueError("exact original role-list types")
    if len(emission) != 536 or len(priorities) != 209 or len(required) != 25:
        raise ValueError("original536/209/25 role population")
    if any(type(row) is not dict or set(row) != {"path", "role"}
           or type(row["path"]) is not str or type(row["role"]) is not str
           for row in emission):
        raise ValueError("complete original role/path records")
    if any(type(name) is not str for name in priorities + required):
        raise ValueError("complete original role names")
    names = [row["role"] for row in emission]
    if len(set(names)) != 536 or len(set(priorities)) != 209 or len(set(required)) != 25:
        raise ValueError("unique original role domains")
    if not set(priorities) <= set(names) or not set(required) <= set(names):
        raise ValueError("priority/required membership")
    by_name = {change["before"]["role"]: change for change in ARCHIVE_ROLE_REPLACEMENTS}
    if len(by_name) != 11 or not set(by_name) <= set(names):
        raise ValueError("all eleven explicit prior roles")
    seen = set()
    result = []
    for row in emission:
        change = by_name.get(row["role"])
        if change is None:
            result.append(dict(row))
        else:
            if row != change["before"]:
                raise ValueError("exact complete old role/path before-image")
            seen.add(row["role"])
            result.append(dict(change["after"]))
    if seen != set(by_name) or len({row["role"] for row in result}) != 536:
        raise ValueError("complete collision-free role succession")
    renamed = {old: change["after"]["role"] for old, change in by_name.items()}
    new_priority = [renamed.get(name, name) for name in priorities]
    new_required = [renamed.get(name, name) for name in required]
    if sum(a != b for a, b in zip(priorities, new_priority)) != 2 or new_required != required:
        raise ValueError("only two priority renames and all25 required roles unchanged")
    return result, new_priority, new_required
