"""Read-mode inference from original assembly command logs."""
import shlex
from pathlib import Path


def read_mode(root, row):
    """Return mode only when supported by a recognised logged invocation."""
    if row["assembly_method"] != "Unicycler" or not row.get("source_log"):
        return "unknown"
    modes = set()
    with (root / row["source_log"]).open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.lstrip().startswith("Command:"):
                continue
            try:
                args = shlex.split(line.lstrip()[len("Command:"):].strip())
            except ValueError:
                continue
            if not args:
                continue
            names = {"unicycler", "unicycler-runner.py"}
            if Path(args[0]).name in names:
                options = args[1:]
            elif (len(args) > 1 and Path(args[0]).name.startswith("python")
                  and Path(args[1]).name in names):
                options = args[2:]
            else:
                continue
            short = any(a in {"-1", "-2", "-s", "--short1", "--short2", "--unpaired"}
                        or a.startswith(("--short1=", "--short2=", "--unpaired="))
                        for a in options)
            long = any(a in {"-l", "--long"} or a.startswith("--long=")
                       for a in options)
            if short or long:
                modes.add("hybrid" if short and long else "short_only" if short else "long_only")
    # Conflicting invocations in an appended log need manual review.
    return next(iter(modes)) if len(modes) == 1 else "unknown"
