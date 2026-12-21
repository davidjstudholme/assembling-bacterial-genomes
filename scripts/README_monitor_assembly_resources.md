# Assembly resource monitor

Linux Bash utility for email alerts during concurrent genome assembly runs. It never deletes files or stops workflows. Requires GNU coreutils, Bash, procps, util-linux flock and a configured `mail` command. Tested mail delivery on bio-xanthomonas; script syntax checked, live alert behavior not yet tested.

## Start

From the repository root, start a screen session (`screen -S assembly-alerts`), then run:

```bash
bash scripts/monitor_assembly_resources.sh YOUR_EMAIL_ADDRESS
```

Check the startup email, then detach with Ctrl+A, D. Reattach with `screen -r assembly-alerts`; stop with Ctrl+C. A per-user lock prevents duplicate instances of this script. Stop any older disk-alert monitor separately to avoid duplicate warnings.

## Defaults

Checks every 60 seconds; repeats critical or unavailable-reading alerts every 1800 seconds. Sends email on state changes, including recovery. Logs to `~/assembly-resource-monitor.log`. `/data`: 150/100 GiB warning/critical; root and separate `/tmp`: 20/10 GiB; available RAM: 12/6 GiB; inodes: 85/95%; swap (if configured): 50/80%. GiB readings are rounded down. CPU load is included in email snapshots, not used as an alert trigger.

Override settings using environment variables, e.g.:

```bash
DATA_WARN=200 DATA_CRIT=120 INTERVAL=30 bash scripts/monitor_assembly_resources.sh YOUR_EMAIL_ADDRESS
```

Other settings: ROOT_WARN, ROOT_CRIT, RAM_WARN, RAM_CRIT, REPEAT, MONITOR_LOG, MONITOR_EMAIL. Email addresses are not embedded in source code. Mail submission success does not guarantee delivery. A failed submission is retried on the next check. Multiple resource transitions may produce separate emails. Monitoring stops if the server or screen session stops; this is not an external uptime monitor.

## Responding to alerts

Inspect `df -h /data / /tmp`, `free -h` and active workflows. Use `cleanup_hybracter_ale_sams.py` in dry-run mode to identify potential savings. Before applying cleanup, gracefully stop all Hybracter/Snakemake workflows and associated workers, review candidates, then apply cleanup and verify resumption with a workflow dry-run. Never rely on alerts as a guarantee against rapid disk exhaustion.
