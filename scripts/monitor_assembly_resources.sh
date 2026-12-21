#!/usr/bin/env bash
# Linux resource monitor. Alerts only; never stops jobs or deletes files.
set -u
export LC_ALL=C
EMAIL=${1:-${MONITOR_EMAIL:-}}
INTERVAL=${INTERVAL:-60}
REPEAT=${REPEAT:-1800}
DATA_WARN=${DATA_WARN:-150}; DATA_CRIT=${DATA_CRIT:-100}
ROOT_WARN=${ROOT_WARN:-20}; ROOT_CRIT=${ROOT_CRIT:-10}
RAM_WARN=${RAM_WARN:-12}; RAM_CRIT=${RAM_CRIT:-6}
LOG=${MONITOR_LOG:-$HOME/assembly-resource-monitor.log}
[[ -n "$EMAIL" && "$EMAIL" != -* ]] || { echo 'Usage: monitor_assembly_resources.sh EMAIL' >&2; exit 2; }
for n in INTERVAL REPEAT DATA_WARN DATA_CRIT ROOT_WARN ROOT_CRIT RAM_WARN RAM_CRIT; do
 [[ ${!n} =~ ^[1-9][0-9]*$ ]] || { echo "Invalid $n" >&2; exit 2; }
done
(( DATA_WARN > DATA_CRIT && ROOT_WARN > ROOT_CRIT && RAM_WARN > RAM_CRIT )) || exit 2
for cmd in mail df awk flock timeout pgrep ps; do command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 2; }; done
exec 9>"$HOME/.assembly-resource-monitor.lock"
flock -n 9 || { echo 'Monitor already running' >&2; exit 1; }
touch "$LOG" || exit 1
host=$(hostname)
log(){ printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$LOG"; }
snapshot(){
 date -Is; uptime; df -h /data / /tmp; df -ih /data / /tmp; free -h
 echo 'Hybracter processes:'
 while read -r pid rest; do
   [[ -n "$pid" ]] || continue
   printf '%s %s\n  cwd: %s\n' "$pid" "$rest" "$(readlink "/proc/$pid/cwd" 2>/dev/null || echo unavailable)"
 done < <(pgrep -af '[h]ybracter hybrid' || true)
}
notify(){
 local subject=$1 body=$2
 if { printf '%s\n\n' "$body"; snapshot; } | timeout 60 mail -s "[$host] $subject" "$EMAIL"; then
   log "Mail submitted: $subject"; return 0
 else log "ERROR: mail submission failed: $subject"; return 1; fi
}
declare -A previous last
check(){
 local key=$1 value=$2 warn=$3 crit=$4 direction=$5 unit=$6 state=OK now old
 now=$(date +%s); old=${previous[$key]:-OK}
 if [[ ! $value =~ ^[0-9]+$ ]]; then state=UNKNOWN
 elif [[ $direction == low ]]; then
   if (( value <= crit )); then state=CRITICAL; elif (( value <= warn )); then state=WARNING; fi
 else
   if (( value >= crit )); then state=CRITICAL; elif (( value >= warn )); then state=WARNING; fi
 fi
 if [[ $state != "$old" ]] || { [[ $state == CRITICAL || $state == UNKNOWN ]] && (( now - ${last[$key]:-0} >= REPEAT )); }; then
   if notify "$state: $key" "$key: ${value:-unavailable} $unit (previous: $old)"; then previous[$key]=$state; last[$key]=$now; fi
 fi
}
disk(){
 local path=$1 warn=$2 crit=$3 avail inode
 avail=$(df -B1 --output=avail "$path" | awk 'NR==2 {printf "%d", $1/1073741824}')
 inode=$(df --output=ipcent "$path" | awk 'NR==2 {gsub(/%/,"",$1); print $1}')
 check "$path space" "$avail" "$warn" "$crit" low GiB
 check "$path inodes" "$inode" 85 95 high percent
}
trap 'log "Monitor stopped"; exit 0' INT TERM
log "Monitor started (interval ${INTERVAL}s)"
notify 'Assembly monitor started' 'Resource monitoring is active.' || true
while true; do
 disk /data "$DATA_WARN" "$DATA_CRIT"
 disk / "$ROOT_WARN" "$ROOT_CRIT"
 if [[ $(stat -c %d /tmp) != $(stat -c %d /) ]]; then disk /tmp "$ROOT_WARN" "$ROOT_CRIT"; fi
 ram=$(awk '/^MemAvailable:/ {printf "%d",$2/1048576}' /proc/meminfo)
 check 'Available RAM' "$ram" "$RAM_WARN" "$RAM_CRIT" low GiB
 swap=$(awk '/^SwapTotal:/ {t=$2} /^SwapFree:/ {f=$2} END {if(t>0) printf "%d",100*(t-f)/t}' /proc/meminfo)
 if [[ -n $swap ]]; then check 'Swap used' "$swap" 50 80 high percent; fi
 sleep "$INTERVAL"
done
