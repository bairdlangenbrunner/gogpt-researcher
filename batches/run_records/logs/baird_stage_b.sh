#!/bin/zsh
# Stage B for one state in Baird's run: batch-start scripts, then harvests, then the
# steps that read the harvests. Usage: baird_stage_b.sh "<State>" <ST> <tag>
# Run from anywhere; logs go to batches/run_records/logs/stage_b_<tag>.log
N="$1"; P="$2"; T="$3"
REPO=.
cd $REPO/scripts || exit 1
step() { echo "### $(date +%H:%M:%S) $*"; "$@" 2>&1 | tail -6; echo "### exit $? $(date +%H:%M:%S)"; }

step python worklist.py --state "$N" --all
step python validation_report.py --state "$N"
step python no_tracker.py --state "$N"
step python assigned_comments.py --state "$N"
step python match_ids.py --state "$N"
step python irp_sheet.py --state "$N" --save-json ../work/irp_tab.json || step python irp_sheet.py --state "$N" --from-json ../work/irp_tab.json
step python captive_lng.py --state "$N"
step python location_candidates.py --state "$N"

# harvests side by side (different hosts)
for h in harvest_permits harvest_psc harvest_local; do
  if [ -f ../scopes/$T/$h.py ]; then
    ( echo "### $(date +%H:%M:%S) $h start"; a="HARGS_$h"; python -u ../scopes/$T/$h.py ${=${(P)a}} 2>&1 | tail -15; echo "### $(date +%H:%M:%S) $h exit ${pipestatus[1]}" ) > ../batches/run_records/logs/stage_b_${T}_$h.log 2>&1 &
  fi
done
step python pull_queues.py --state $P
step python irp_plans.py --state $P
step python check_existing_links.py --state "$N"
wait
for h in harvest_permits harvest_psc harvest_local; do tail -8 ../batches/run_records/logs/stage_b_${T}_$h.log 2>/dev/null; done
step python data_center_fleets.py --state "$N"
step python access_check.py --scope $T
echo "### STAGE B DONE $(date +%H:%M:%S)"
