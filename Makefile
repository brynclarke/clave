.PHONY: test check white sengu amalgamate harbors lanes crucible scars burn referee exports

test:
	python3 -I -B -m unittest discover -s tests -v

white:
	python3 -I -B referee/verify_white.py

check:
	sh ci/sengu_clean_lot.sh

sengu: check

amalgamate:
	python3 -I -B ci/build_amalgamation.py --verify-tmp

harbors:
	python3 -I -B harbors/verify_harbors.py

lanes:
	python3 -I -B lanes/wheel.py --selftest
	python3 -I -B lanes/dial.py --selftest
	python3 -I -B lanes/field.py --selftest
	python3 -I -B lanes/mirror.py --selftest
	python3 -I -B lanes/seams.py --selftest

crucible:
	python3 -I -B crucible/crucible.py --selftest
	python3 -I -B crucible/canons_quartet.py

scars:
	python3 -I -B scars/run_scars.py
	python3 -I -B scars/eleusis_prober.py --selftest
	python3 -I -B scars/orbit_swap.py --selftest

burn:
	python3 -I -B scars/prescribed_burn.py --selftest

referee:
	python3 -I -B referee/clave_referee.py --selftest
	python3 -I -B referee/compare_runs.py --selftest
	python3 -I -B referee/spot_audit.py --selftest

exports:
	python3 -I -B exports/dds_spur_probe.py --selftest
	python3 -I -B exports/pesp_timetable_eval.py --selftest
	python3 -I -B exports/crystal_horizon_probe.py --selftest
	python3 -I -B exports/operators_onefile.py --selftest
