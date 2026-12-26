#!/bin/bash
# Run the identical inputs/repro.{in,data} with the patched LAMMPS (pinned commit 91d4111)
# on ubuntu94 (i7-11700K) and ubuntu98 (i7-12700KF), 1 MPI rank, 1 OpenMP thread.
cd "$(dirname "$0")"
for h in ubuntu94 ubuntu98; do
  ssh $h 'mkdir -p ~/work/srchunt_repro_2026-12-26' && scp -q inputs/repro.in inputs/repro.data $h:~/work/srchunt_repro_2026-12-26/
  ssh $h 'cd ~/work/srchunt_repro_2026-12-26 && OMP_NUM_THREADS=1 ~/repos/lammps/build/lmp -in repro.in -log log.lammps > stdout.txt 2>&1; echo exit=$?' > run_$h.status &
done
wait
for h in ubuntu94 ubuntu98; do mkdir -p out_$h; scp -q $h:~/work/srchunt_repro_2026-12-26/{log.lammps,stdout.txt} out_$h/; done
