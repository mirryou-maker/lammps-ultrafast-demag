#!/bin/bash
# Run the 32 scan inputs: set O on ubuntu94, set R on ubuntu98 (8 concurrent single-rank runs per host).
cd "$(dirname "$0")"
D='~/work/srchunt_repro_2026-12-26/scan'
run() { h=$1; s=$2
  ssh $h "mkdir -p $D" && scp -q scan_inputs/alloy_$s.data scan_inputs/${s}_*.in $h:$D/
  ssh $h "cd $D && ls ${s}_*.in | xargs -P 8 -I{} sh -c 'OMP_NUM_THREADS=1 ~/repos/lammps/build/lmp -in {} -log {}.log > /dev/null 2>&1'"
  mkdir -p scan_out; scp -q "$h:$D/${s}_*.in.log" scan_out/
}
run ubuntu94 O & run ubuntu98 R & wait
