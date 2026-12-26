# Item 1 - SI S5 single-seed cross-machine run (seed 14154651, m_z,Fe=-0.4427, m_z,Gd=0.1932, switched=0)

## Search (original source NOT found)
- Local repo (all text files incl. ledgers, logs, CSVs; the 8 _archives/*.tar.gz streamed through grep: 0 hits), git history
  (`git log --all -S'14154651'`: no commit; `-S'0.4427'` only unrelated numbers), Claude transcripts of
  this project (only Dec 2026 sessions survive; they only quote the manuscript): the seed and the two
  values occur only in the manuscripts. Earliest copy: `paper/old/supplementary_revtex_backup_2026-08-20.tex`.
- No phase-2/other ledger row has seed 14154651 or the pair (-0.4427, 0.1932).
- ubuntu94, ubuntu98 (`~/work`, `~/repos`, `~/*.log|txt`, /tmp): no file contains 14154651.
- iREMB (`/home/cyyou68/repos/lammps-ultrafast-demag`, `/scratch/cyyou68/ultrafast`): no match
  (grep capped at 560 s on the login node, so this search may be incomplete).
- The seed lies in the 10^7-2*10^7 range of seed = abs(hash(key)) % 10^7 + 10^7 (phase2_campaign.py and later
  drivers). `find_seed.py` enumerates all 6980 phase-2 job keys with PYTHONHASHSEED=0: none gives 14154651.
  (The phase-2 ledgers were themselves produced without PYTHONHASHSEED=0: e.g. key quick,R,0.05,2600,1.25,13,7
  gives 12344091 under hash seed 0 but 16868960 in the ledger.)
- `scan_*`: all 32 phase-2 'quick' cells rerun with seed_base 14154651 (alloy seed +7): none reproduces
  (-0.4427, 0.1932) (`scan_summary.out`). The original cell/driver is therefore unknown.

## Regenerated evidence (new run, different values)
`make_inputs.py` writes one input with explicit seed 14154651 via the phase-2 code path (set R, alpha=0.05,
Te0=2600 K, d=1.25, N=8788, T=0 start, 5000 steps); `run_on_hosts.sh` runs the identical
`inputs/repro.{in,data}` with the patched LAMMPS (`~/repos/lammps/build/lmp`, patch_30Mar2026-1209-g91d4111a94-modified;
identical md5 of fix_langevin_spin.cpp and fix_ttm.cpp on both hosts) on ubuntu94 (i7-11700K) and
ubuntu98 (i7-12700KF), 1 rank, 1 thread. `compare.py` -> `compare.out`:
- all 130 thermo lines identical to the printed precision (10 significant digits) on the two machines;
- final m_z,Fe = -0.0128, m_z,Gd = +0.0024, switched = 0 on both.
- The same cell from the scan (R_T2600_d1.25, ubuntu98, 8 concurrent jobs) again gives -0.0128 / +0.0024.
Raw logs: out_ubuntu94/, out_ubuntu98/, scan_out/. Remote copies (~/work/srchunt_repro_2026-12-26 on both hosts) were deleted 2026-12-26; the files here are the only copy.
