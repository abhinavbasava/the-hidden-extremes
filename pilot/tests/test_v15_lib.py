"""v15 (ChatGPT v14 audit): estimator choice without silent substitution, the truth-instrument classes,
and the development findings reproduced from committed files."""
import importlib.util
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from bootstrap_lib import choose_frame_estimator  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""), os.path.join(HERE, "..", name))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_known_frame_used_when_it_passes():
    assert choose_frame_estimator("known_frame_idw", True, []) == ("known_frame_idw", "")


def test_paired_plan_never_switches():
    assert choose_frame_estimator("paired", False, ["anything"]) == ("paired", "")


def test_failed_known_frame_stops_without_the_flag():
    with pytest.raises(SystemExit, match="failed its integrity checks: cell X: frame count off by one"):
        choose_frame_estimator("known_frame_idw", False, ["cell X: frame count off by one"])


def test_failed_known_frame_with_flag_is_a_labeled_deviation():
    used, note = choose_frame_estimator("known_frame_idw", False, ["cell X: off by one"], accept_deviation=True)
    assert used == "paired" and note.startswith("PROTOCOL DEVIATION") and "off by one" in note


def test_unknown_estimator_refused():
    with pytest.raises(SystemExit, match="unknown frame_estimator"):
        choose_frame_estimator("median", True, [])


def test_instrument_classes():
    t = load("21_truth_instrument_audit.py")
    assert t.instrument_class("Teledyne T640X at 16.67 LPM (Corrected) - Broadband spectroscopy") == "t640"
    assert t.instrument_class("Met One BAM-1020 Mass Monitor w/VSCC - Beta Attenuation") == "bam"
    assert t.instrument_class("R & P Model 2025 PM-2.5 Sequential Air Sampler w/VSCC - Gravimetric") == "filter"
    assert t.instrument_class("Thermo Scientific TEOM 1405-DF Dichotomous FDMS - FDMS Gravimetric") == "other"
    assert t.truth_class("t640") == "T640 only"
    assert t.truth_class("filter+t640") == "T640 plus another instrument"
    assert t.truth_class("bam+filter") == "no T640 (filter, BAM or other)"


def test_development_findings_reproduce_the_audited_numbers():
    f = load("20_development_findings.py")
    root = os.path.join(HERE, "..", "..")
    d = f.findings(os.path.join(HERE, "..", "radius_rows_smoke_usg.csv"),
                   os.path.join(root, "episodes", "sizing_200km", "exclusion_ledger.csv"),
                   os.path.join(HERE, "..", "comparator_training.csv"), os.path.join(HERE, "..", "pilot_targets.csv"))
    v = dict(zip(d.finding, d.value))
    assert v["hidden extremes"] == 133 and v["IDW misses, all"] == 439
    assert v["hidden-extreme share of all IDW misses"] == pytest.approx(0.303, abs=5e-4)
    assert v["hidden extremes with truth >= 100"] == 4 and v["hidden extremes with truth >= 55.5"] == 28
    assert v["IDW misses on common targets, 150 km"] == 398 and v["IDW misses on common targets, 200 km"] == 402
    assert v["common targets detected at 150 km, missed at 200 km"] == 4
    assert v["common targets missed at 150 km, detected at 200 km"] == 0
    assert v["prevalence ratio, excluded / kept"] == pytest.approx(6.41, abs=0.005)
    assert v["share of eligible site-days from 2020"] == pytest.approx(0.7166, abs=1e-4)
    assert v["comparator training: smoke-supported USG+ rows"] == 2339 and v["radius rows at 150 km"] == 2358
