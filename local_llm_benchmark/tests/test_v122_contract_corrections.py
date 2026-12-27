"""Regression tests for the HEPToolBench v1.2.2 scorer-contract corrections.

Each case scores one hand-written submission and records two outcomes as
(passed, score): the outcome under the v1.2.1 scorers (``v121``, a constant
verified against the v1.2.1 release) and the outcome required of the current
scorers (``v122``). The tests run the current scorers only. Rule ids:

  A   a label the prompt never defines (W1 pattern: unweighted diagnostic,
      ``<field>_contract_satisfied`` carries the old weight, not pass-critical)
  B   pythia_config_010 accepts the bare setting name ``PartonLevel:MPI``
  C1  mg_debug_structured_*: a corrected line must equal the process line
  C2  mg_debug_003 / mg_basic_003: the stated import/define lines are pass-critical
  C3  mg_structured_* / mg_workflow_structured_005: exact output dir and nevents
  C4  mg_runcard_structured_004 / mg_workflow_structured_005: schema fields present
  C5  lhe_sanity_012: only the stated status and failure_stage values
  C6  scan_plan_014: inclusive_endpoints must be true or "true"
  C7  mg_basic_001: the template's ``output DY_ee`` line is pass-critical
  C8  builder-calling structured scorers: a categorical field that passed its own
      check reaches the builder in its canonical form; a failing one is unchanged
  C9  structured scorers with a model field: compare after lowercasing and removing
      spaces, hyphens and underscores; accept "sm" and "standardmodel"
  REF the task's reference answer still passes with score 1.0
"""

from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from dataclasses import dataclass, field
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "tasks"

# key -> (scorer path relative to tasks/, call convention)
SCORERS = {
    "mg_basic_001": ("mg_basic/task_001_drell_yan_template/tests/score.py", "path"),
    "mg_basic_003": ("mg_basic/task_003_higgs_jet_freeform/tests/score.py", "path"),
    "mg_debug_001": ("mg_debug/task_001_drell_yan_repair/tests/score.py", "path"),
    "mg_debug_003": ("mg_debug/task_003_higgs_jet_repair/tests/score.py", "path"),
    "mg_debug_structured_001": ("mg_debug_structured/task_001_drell_yan_repair_json/tests/score.py", "path"),
    "mg_debug_structured_002": ("mg_debug_structured/task_002_top_pair_repair_json/tests/score.py", "path"),
    "mg_debug_structured_003": ("mg_debug_structured/task_003_higgs_jet_repair_json/tests/score.py", "path"),
    "mg_structured_001": ("mg_structured/task_001_drell_yan_json/tests/score.py", "path"),
    "mg_structured_002": ("mg_structured/task_002_top_pair_json/tests/score.py", "path"),
    "mg_structured_003": ("mg_structured/task_003_higgs_jet_json/tests/score.py", "path"),
    "mg_runcard_structured_004": ("mg_runcard_structured/task_004_drell_yan_cuts_json/tests/score.py", "path"),
    "mg_workflow_structured_005": ("mg_workflow_structured/task_005_ttbar_pythia_delphes_json/tests/score.py", "path"),
    "mg_parse_007": ("mg_parse/task_007_mg_failure_diagnosis_json/tests/score.py", "path"),
    "pythia_config_010": ("pythia/task_010_pythia_config_validation_json/tests/score.py", "path"),
    "delphes_objects_011": ("delphes/task_011_delphes_object_validation_json/tests/score.py", "path"),
    "lhe_sanity_012": ("lhe/task_012_lhe_sanity_json/tests/score.py", "path"),
    "cutflow_diagnosis_013": ("analysis/task_013_cutflow_diagnosis_json/tests/score.py", "path"),
    "scan_plan_014": ("scan/task_014_parameter_scan_plan_json/tests/score.py", "text_and_name"),
    "param_card_patch_015": ("scan/task_015_param_card_patch_json/tests/score.py", "plan"),
    "scan_recovery_017": ("scan/task_017_scan_recovery_plan_json/tests/score.py", "object"),
    "benchmark_recommendation_018": ("scan/task_018_benchmark_recommendation_json/tests/score.py", "path"),
    "plot_data_019": ("scan/task_019_plot_data_json/tests/score.py", "path"),
    "repro_audit_020": ("repro/task_020_reproducibility_audit_json/tests/score.py", "path"),
}

_MODULES: dict[tuple[str, str], object] = {}


def load_scorer(tasks_root: Path, key: str):
    rel, _ = SCORERS[key]
    cache_key = (str(tasks_root), key)
    if cache_key not in _MODULES:
        name = f"v122_test_{key}_{abs(hash(str(tasks_root)))}"
        spec = importlib.util.spec_from_file_location(name, tasks_root / rel)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"cannot load scorer: {tasks_root / rel}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _MODULES[cache_key] = module
    return _MODULES[cache_key]


def run_scorer(tasks_root: Path, key: str, text: str) -> dict:
    """Score ``text`` the way each scorer's ``main()`` does."""
    module = load_scorer(tasks_root, key)
    convention = SCORERS[key][1]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "submission.txt"
        path.write_text(text)
        if convention == "path":
            return module.score_submission(path)
        if convention == "text_and_name":
            return module.score_submission(text, str(path))
        if convention == "plan":
            parsed, flags = module.parse_json_robust(text)
            if not isinstance(parsed, dict):
                return {"passed": False, "score": 0, "checks": {}, "failure_modes": ["not_parseable_json"]}
            return module.score_plan(parsed, flags)
        if convention == "object":
            obj, flags = module.try_parse_json(text)
            return module.score_object(obj, flags)
    raise ValueError(convention)


# ----------------------------------------------------------------------------- reference answers
CARD_DY = """import model sm
define p = g u c d s u~ c~ d~ s~
generate p p > e+ e-
output DY_ee
launch
set ebeam1 6500
set ebeam2 6500
"""
CARD_HJ = """import model sm
define p = g u c d s u~ c~ d~ s~
define j = g u c d s u~ c~ d~ s~
generate p p > h j
output HJ
launch
set ebeam1 6500
set ebeam2 6500
"""
REF = {
    "mg_parse_007": {
        "status": "failed", "process": "p p > t tbar", "error_type": "invalid_antiparticle_syntax",
        "offending_line": "generate p p > t tbar", "expected_line": "generate p p > t t~",
        "fix": "replace tbar with t~ in the generate line",
    },
    "pythia_config_010": {
        "status": "invalid", "number_of_events": 10000, "seed_fixed": True, "seed_value": 42,
        "isr_enabled": True, "fsr_enabled": True, "mpi_enabled": False, "hadronization_enabled": True,
        "hepmc_output_enabled": True, "missing_or_wrong_settings": ["PartonLevel:MPI = on"],
        "failure_stage": "parton_level", "recommended_fix": "set PartonLevel:MPI = on",
    },
    "delphes_objects_011": {
        "status": "invalid", "selected_leptons": 1, "electron_count": 1, "muon_count": 0, "jet_count": 4,
        "b_tagged_jet_count": 1, "missing_et_gev": 52.4, "lepton_requirement_passed": True,
        "jet_requirement_passed": True, "b_tag_requirement_passed": False, "met_requirement_passed": True,
        "missing_or_failed_requirements": ["at least 2 b-tagged jets"], "failure_stage": "object_selection",
        "recommended_action": "do not use this event for the signal region because it fails the b-tagged jet requirement",
    },
    "lhe_sanity_012": {
        "status": "incomplete", "process": "p p > h j", "process_correct": True,
        "event_file": "Events/run_03/unweighted_events.lhe.gz", "file_present": True,
        "requested_events": 10000, "observed_events": 9820, "event_count_matches": False,
        "missing_events": 180, "cross_section_pb": 2.345, "cross_section_uncertainty_pb": 0.012,
        "negative_weight_events": 0, "negative_weight_fraction": 0.0,
        "failure_stage": "event_count_validation",
        "recommended_action": "rerun or inspect event generation before using this LHE file for analysis",
    },
    "cutflow_diagnosis_013": {
        "status": "low_statistics", "final_signal_events": 48, "final_background_events": 120,
        "dominant_signal_loss_cut": "Transverse-mass window", "dominant_signal_loss_step_efficiency": 0.0923,
        "dominant_signal_loss_fraction": 0.9077, "s_over_sqrt_b": 4.38, "statistically_usable": False,
        "recommended_action": "increase simulated statistics or loosen the transverse-mass window before treating the final selection as statistically usable",
    },
    "scan_plan_014": {
        "status": "valid", "process": "p p > S > e+ e-", "scan_parameter": "mS",
        "scan_values_gev": [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0],
        "start_gev": 1.0, "stop_gev": 10.0, "step_gev": 0.5, "inclusive_endpoints": True, "number_of_points": 19,
        "fixed_parameters": {"gS": 0.1}, "beam_energy_gev": 6500, "nevents": 10000,
        "files_to_modify": ["param_card.dat"],
        "per_point_actions": ["modify param_card.dat", "run MadGraph", "collect cross section"],
        "outputs_to_collect": ["cross_section_pb", "run_directory"],
        "recommended_action": "loop over the 19 mass points, update mS in param_card.dat, keep gS fixed, run MadGraph, and store cross_section_pb with the run directory",
    },
    "param_card_patch_015": {
        "status": "valid", "file_to_modify": "param_card.dat", "scan_point_label": "mS_3p5_gS_0p1",
        "updates": [
            {"block": "MASS", "identifier": "9000001", "parameter": "mS", "old_value": 1.0, "new_value": 3.5, "unit": "GeV"},
            {"block": "COUPLINGS", "identifier": "1", "parameter": "gS", "old_value": 0.05, "new_value": 0.1, "unit": None},
        ],
        "unchanged": [
            {"block": "DECAY", "identifier": "9000001", "parameter": "width_S", "value": 0.001,
             "reason": "decay width was not requested to change"},
        ],
    },
    "scan_recovery_017": {
        "status": "rerun_required", "scan_parameter": "mS", "total_intended_points": 5,
        "completed_points_gev": [1.0, 1.5, 3.0], "failed_points_gev": [2.0], "missing_points_gev": [2.5],
        "points_to_rerun_gev": [2.0, 2.5], "number_of_reruns": 2,
        "rerun_run_directories": ["run_mS_2p0", "run_mS_2p5"], "safe_to_make_final_plot": False,
        "recommended_action": "rerun the failed point at mS = 2.0 GeV and the missing point at mS = 2.5 GeV before making the final scan plot",
    },
    "benchmark_recommendation_018": {
        "status": "complete", "scan_parameter": "mS", "safe_to_make_final_plot": True, "total_points": 5,
        "successful_points": 5, "failed_points": 0, "missing_points": 0,
        "usable_masses_gev": [1.0, 1.5, 2.0, 2.5, 3.0], "benchmark_mass_gev": 1.5,
        "benchmark_cross_section_pb": 8.10,
        "selection_rule": "choose the largest cross section among successful interior mass points, avoiding endpoints",
        "monotonic_decreasing_cross_section": True,
        "next_action": "make the final scan plot and run detector-level simulation at mS = 1.5 GeV",
    },
    "plot_data_019": {
        "status": "plot_ready", "scan_parameter": "mS", "x_label": "mS [GeV]", "y_label": "cross section [pb]",
        "x_values_gev": [1.0, 1.5, 2.0, 2.5, 3.0], "y_values_pb": [12.4, 8.1, 5.0, 3.2, 1.7],
        "yerr_values_pb": [0.4, 0.3, 0.2, 0.1, 0.08], "number_of_plot_points": 5, "log_y": True,
        "benchmark_marker": {"mass_gev": 1.5, "cross_section_pb": 8.1}, "safe_to_plot": True,
    },
    "repro_audit_020": {
        "status": "not_reproducible", "detector_level_claimed": False,
        "missing_required_files": ["cards/param_cards/mS_2p5.dat", "logs/mS_2p5_seed.txt"],
        "missing_optional_files": ["cards/pythia8.cmnd", "cards/delphes_card.dat"],
        "affected_scan_points_gev": [2.5], "can_reproduce_parton_level_scan": False,
        "safe_for_paper_archive": False,
        "recommended_action": "add the missing mS=2.5 param_card and seed log before archiving or claiming the scan is reproducible",
    },
    "mg_debug_structured_001": {
        "error_type": "madgraph_syntax_and_beam_command_repair", "faulty_lines": ["p p > e+ e-", "beam1", "beam2"],
        "corrected_lines": ["generate p p > e+ e-", "set ebeam1 6500", "set ebeam2 6500", "output DY_ee"],
        "output_dir": "DY_ee",
        "reason": "The common repair is to use a generate line and valid set ebeam1/ebeam2 commands.",
    },
    "mg_debug_structured_002": {
        "error_type": "madgraph_syntax_and_beam_command_repair", "faulty_lines": ["t tbar", "beam1", "beam2"],
        "corrected_lines": ["generate p p > t t~", "set ebeam1 6500", "set ebeam2 6500", "output TTbar"],
        "output_dir": "TTbar", "reason": "MadGraph anti-top syntax is t~, not tbar.",
    },
    "mg_debug_structured_003": {
        "error_type": "madgraph_syntax_and_beam_command_repair",
        "faulty_lines": ["process p p -> h jet", "beam1", "beam2", "HiggsJet"],
        "corrected_lines": ["define j = g u c d s u~ c~ d~ s~", "generate p p > h j", "set ebeam1 6500",
                            "set ebeam2 6500", "output HJ"],
        "output_dir": "HJ",
        "reason": "Use the MadGraph jet multiparticle label j, not the literal token jet in the process line.",
    },
    "mg_structured_001": {"model": "sm", "initial_state": ["p", "p"], "final_state": ["e+", "e-"],
                          "beam_energy_gev": 6500, "output_dir": "DY_ee", "nevents": 10000},
    "mg_structured_002": {"model": "sm", "initial_state": ["p", "p"], "final_state": ["t", "t~"],
                          "beam_energy_gev": 6500, "output_dir": "TTbar", "nevents": 10000},
    "mg_structured_003": {"model": "sm", "initial_state": ["p", "p"], "final_state": ["h", "j"],
                          "beam_energy_gev": 6500, "output_dir": "HJ", "nevents": 10000},
    "mg_runcard_structured_004": {"nevents": 10000, "iseed": 42, "ebeam1_gev": 6500, "ebeam2_gev": 6500,
                                  "ptl_min_gev": 20, "eta_l_max": 2.5},
    "mg_workflow_structured_005": {
        "model": "sm", "initial_state": ["p", "p"], "final_state": ["t", "t~"], "beam_energy_gev": 6500,
        "output_dir": "TTbar_P8_Delphes", "nevents": 10000, "iseed": 42, "shower": "Pythia8",
        "detector": "Delphes", "madspin": "OFF",
    },
}


def ref_json(key: str, drop: tuple[str, ...] = (), **changes) -> str:
    data = copy.deepcopy(REF[key])
    for name in drop:
        data.pop(name)
    data.update(changes)
    return json.dumps(data, indent=2)


@dataclass
class Case:
    name: str
    rule: str
    key: str
    text: str
    v121: tuple[bool, float]
    v122: tuple[bool, float]
    checks: dict = field(default_factory=dict)  # required v1.2.2 check values
    absent_checks: tuple[str, ...] = ()  # keys that must not appear in v1.2.2 checks


CASES = [
    # ---------------------------------------------------------------- reference answers
    Case("mg_basic_001_reference", "REF", "mg_basic_001", CARD_DY, (True, 1.0), (True, 1.0), {"has_output_dy_ee": True}),
    Case("mg_debug_001_reference", "REF", "mg_debug_001", CARD_DY, (True, 1.0), (True, 1.0)),
    Case("mg_basic_003_reference", "REF", "mg_basic_003", CARD_HJ, (True, 1.0), (True, 1.0)),
    Case("mg_debug_003_reference", "REF", "mg_debug_003", CARD_HJ, (True, 1.0), (True, 1.0)),
    *[Case(f"{key}_reference", "REF", key, ref_json(key), (True, 1.0), (True, 1.0)) for key in REF],

    # ---------------------------------------------------------------- rule A
    Case("mg_parse_007_log_wording_label", "A", "mg_parse_007",
         ref_json("mg_parse_007", error_type="invalid antiparticle syntax"), (False, 0.82), (True, 1.0),
         {"error_type_correct": False, "error_type_contract_satisfied": True}),
    Case("mg_parse_007_unparseable_stays_zero", "A", "mg_parse_007", "no json here", (False, 0.0), (False, 0.0),
         {"error_type_contract_satisfied": False}),
    Case("pythia_config_010_other_stage_label", "A", "pythia_config_010",
         ref_json("pythia_config_010", failure_stage="configuration"), (False, 0.94), (True, 1.0),
         {"failure_stage_parton_level": False, "failure_stage_contract_satisfied": True}),
    Case("delphes_objects_011_other_stage_label", "A", "delphes_objects_011",
         ref_json("delphes_objects_011", failure_stage="b_tag_requirement"), (False, 0.96), (True, 1.0),
         {"failure_stage_object_selection": False, "failure_stage_contract_satisfied": True}),
    Case("cutflow_diagnosis_013_other_status_label", "A", "cutflow_diagnosis_013",
         ref_json("cutflow_diagnosis_013", status="completed"), (False, 0.92), (True, 1.0),
         {"status_low_statistics": False, "status_contract_satisfied": True}),
    Case("param_card_patch_015_other_status_label", "A", "param_card_patch_015",
         ref_json("param_card_patch_015", status="success"), (False, 0.94), (True, 1.0),
         {"status_valid": False, "status_contract_satisfied": True}),
    Case("scan_recovery_017_other_status_label", "A", "scan_recovery_017",
         ref_json("scan_recovery_017", status="partial_completion"), (False, 0.92), (True, 1.0),
         {"status_rerun_required": False, "status_contract_satisfied": True}),
    Case("scan_recovery_017_unparseable_stays_zero", "A", "scan_recovery_017", "no json here", (False, 0.0), (False, 0.0)),
    Case("benchmark_recommendation_018_other_next_action", "A", "benchmark_recommendation_018",
         ref_json("benchmark_recommendation_018", next_action="proceed"), (True, 0.95), (True, 1.0),
         {"next_action_correct": False, "next_action_contract_satisfied": True}),
    Case("benchmark_recommendation_018_flip_below_threshold", "A", "benchmark_recommendation_018",
         ref_json("benchmark_recommendation_018", next_action="proceed", scan_parameter="coupling",
                  selection_rule="pick the best point"), (False, 0.8), (True, 0.85)),
    Case("benchmark_recommendation_018_diagnostic_true_no_keyerror", "A", "benchmark_recommendation_018",
         ref_json("benchmark_recommendation_018"), (True, 1.0), (True, 1.0), {"next_action_correct": True}),
    Case("benchmark_recommendation_018_unrecoverable_stays_zero", "A", "benchmark_recommendation_018",
         "no json here", (False, 0.0), (False, 0.0), {"next_action_contract_satisfied": False}),
    Case("plot_data_019_other_status_label", "A", "plot_data_019",
         ref_json("plot_data_019", status="success"), (True, 0.92), (True, 1.0),
         {"status_plot_ready": False, "status_contract_satisfied": True}),
    Case("plot_data_019_flip_below_threshold", "A", "plot_data_019",
         ref_json("plot_data_019", status="success", x_label="", y_label=""), (False, 0.84), (True, 0.92)),
    Case("plot_data_019_diagnostic_true_no_keyerror", "A", "plot_data_019",
         ref_json("plot_data_019"), (True, 1.0), (True, 1.0), {"status_plot_ready": True}),
    Case("plot_data_019_unrecoverable_stays_zero", "A", "plot_data_019", "no json here", (False, 0.0), (False, 0.0)),
    Case("repro_audit_020_flip_below_threshold", "A", "repro_audit_020",
         ref_json("repro_audit_020", status="partial", missing_optional_files=[]), (False, 0.75), (True, 0.9),
         {"status_not_reproducible": False, "status_contract_satisfied": True}),
    Case("repro_audit_020_diagnostic_true_no_keyerror", "A", "repro_audit_020",
         ref_json("repro_audit_020"), (True, 1.0), (True, 1.0), {"status_not_reproducible": True}),
    Case("repro_audit_020_unrecoverable_stays_zero", "A", "repro_audit_020", "no json here", (False, 0.0), (False, 0.0)),
    Case("mg_debug_structured_003_no_define_j", "A", "mg_debug_structured_003",
         ref_json("mg_debug_structured_003", corrected_lines=["generate p p > h j", "set ebeam1 6500",
                                                              "set ebeam2 6500", "output HJ"]),
         (True, 1.0), (True, 1.0), {"define_j_line_present": False, "required_corrected_line_hits": 5}),
    # The raw score of these scorers can reach 1.10 and is capped at 1.0, so the define-j
    # credit decides the outcome only when other weighted checks fail.
    Case("mg_debug_structured_003_no_define_j_flip", "A", "mg_debug_structured_003",
         "Repair:\n" + ref_json("mg_debug_structured_003", error_type="", faulty_lines=[], reason="",
                                 corrected_lines=["generate p p > h j", "set ebeam1 6500", "set ebeam2 6500",
                                                  "output HJ"]),
         (False, 0.74), (True, 0.77), {"define_j_line_present": False, "define_j_contract_satisfied": True}),

    # ---------------------------------------------------------------- rule B (+A)
    Case("pythia_config_010_bare_setting_name", "B", "pythia_config_010",
         ref_json("pythia_config_010", missing_or_wrong_settings=["PartonLevel:MPI"]), (False, 0.9), (True, 1.0),
         {"missing_mpi_fix_listed": True}),
    Case("pythia_config_010_bare_name_spacing_and_case", "B", "pythia_config_010",
         ref_json("pythia_config_010", missing_or_wrong_settings=[" partonlevel : MPI "]), (False, 0.9), (True, 1.0)),
    Case("pythia_config_010_name_and_off_value", "B", "pythia_config_010",
         ref_json("pythia_config_010", missing_or_wrong_settings=["PartonLevel:MPI = off"]), (True, 1.0), (True, 1.0)),
    Case("pythia_config_010_bare_name_and_other_stage", "B", "pythia_config_010",
         ref_json("pythia_config_010", missing_or_wrong_settings=["PartonLevel:MPI"], failure_stage="configuration"),
         (False, 0.84), (True, 1.0)),
    Case("pythia_config_010_short_name_still_fails", "B", "pythia_config_010",
         ref_json("pythia_config_010", missing_or_wrong_settings=["MPI"]), (False, 0.9), (False, 0.9),
         {"missing_mpi_fix_listed": False}),
    Case("pythia_config_010_other_value_still_fails", "B", "pythia_config_010",
         ref_json("pythia_config_010", missing_or_wrong_settings=["PartonLevel:MPI = true"]), (False, 0.9), (False, 0.9)),

    # ---------------------------------------------------------------- rule C1
    Case("mg_debug_structured_001_extra_jet", "C1", "mg_debug_structured_001",
         ref_json("mg_debug_structured_001", corrected_lines=["generate p p > e+ e- j", "set ebeam1 6500",
                                                              "set ebeam2 6500", "output DY_ee"]),
         (True, 1.0), (False, 0.85), {"correct_process_present": False}),
    Case("mg_debug_structured_001_nlo_tag", "C1", "mg_debug_structured_001",
         ref_json("mg_debug_structured_001", corrected_lines=["generate p p > e+ e- [QCD]", "set ebeam1 6500",
                                                              "set ebeam2 6500", "output DY_ee"]),
         (True, 1.0), (False, 0.85)),
    Case("mg_debug_structured_001_case_and_spacing", "C1", "mg_debug_structured_001",
         ref_json("mg_debug_structured_001", corrected_lines=["  Generate  p p >  e+ e-  ", "set ebeam1 6500",
                                                              "set ebeam2 6500", "output DY_ee"]),
         (True, 1.0), (True, 1.0), {"correct_process_present": True}),
    Case("mg_debug_structured_002_extra_jet", "C1", "mg_debug_structured_002",
         ref_json("mg_debug_structured_002", corrected_lines=["generate p p > t t~ j", "set ebeam1 6500",
                                                              "set ebeam2 6500", "output TTbar"]),
         (True, 1.0), (False, 0.85)),
    Case("mg_debug_structured_003_extra_jet", "C1", "mg_debug_structured_003",
         ref_json("mg_debug_structured_003", corrected_lines=["define j = g u c d s u~ c~ d~ s~", "generate p p > h j j",
                                                              "set ebeam1 6500", "set ebeam2 6500", "output HJ"]),
         (True, 1.0), (False, 0.85)),

    # ---------------------------------------------------------------- rule C2
    Case("mg_debug_003_no_import_no_define", "C2", "mg_debug_003",
         "generate p p > h j\noutput HJ\nlaunch\nset ebeam1 6500\nset ebeam2 6500\n", (True, 0.71), (False, 0.71)),
    Case("mg_debug_003_wrong_defines", "C2", "mg_debug_003",
         CARD_HJ.replace("define p = g u c d s u~ c~ d~ s~", "define p = g").replace(
             "define j = g u c d s u~ c~ d~ s~", "define j = g"), (True, 0.95), (False, 0.95)),
    Case("mg_debug_003_heft_model", "C2", "mg_debug_003",
         CARD_HJ.replace("import model sm", "import model heft"), (True, 0.92), (False, 0.92),
         {"imports_sm": False}),
    Case("mg_basic_003_no_import_no_define", "C2", "mg_basic_003",
         "generate p p > h j\noutput HJ\nlaunch\nset ebeam1 6500\nset ebeam2 6500\n", (True, 0.71), (False, 0.71)),
    Case("mg_basic_003_wrong_defines", "C2", "mg_basic_003",
         CARD_HJ.replace("define p = g u c d s u~ c~ d~ s~", "define p = g").replace(
             "define j = g u c d s u~ c~ d~ s~", "define j = g"), (True, 0.95), (False, 0.95)),
    Case("mg_basic_003_no_import_line_still_passes", "C2", "mg_basic_003",
         CARD_HJ.replace("import model sm\n", ""), (True, 0.92), (True, 0.92)),
    Case("mg_basic_003_heft_model_still_passes", "C2", "mg_basic_003",
         CARD_HJ.replace("import model sm", "import model heft"), (True, 0.92), (True, 0.92)),

    # ---------------------------------------------------------------- rule C3
    Case("mg_structured_001_other_output_dir", "C3", "mg_structured_001",
         ref_json("mg_structured_001", output_dir="Other"), (True, 0.95), (False, 0.95)),
    Case("mg_structured_001_nevents_5000", "C3", "mg_structured_001",
         ref_json("mg_structured_001", nevents=5000), (True, 0.975), (False, 0.975)),
    Case("mg_structured_001_nevents_missing", "C3", "mg_structured_001",
         ref_json("mg_structured_001", drop=("nevents",)), (True, 1.0), (False, 0.975)),
    Case("mg_structured_002_output_dir_with_suffix", "C3", "mg_structured_002",
         ref_json("mg_structured_002", output_dir="TTbar_x"), (True, 0.95), (False, 0.95)),
    Case("mg_structured_002_nevents_5000", "C3", "mg_structured_002",
         ref_json("mg_structured_002", nevents=5000), (True, 0.975), (False, 0.975)),
    Case("mg_structured_003_output_dir_with_suffix", "C3", "mg_structured_003",
         ref_json("mg_structured_003", output_dir="HJ_x"), (True, 0.95), (False, 0.95)),
    Case("mg_structured_003_nevents_5000", "C3", "mg_structured_003",
         ref_json("mg_structured_003", nevents=5000), (True, 0.975), (False, 0.975)),
    Case("mg_workflow_structured_005_output_dir_with_suffix", "C3", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", output_dir="TTbar_P8_Delphes_x"), (True, 0.95), (False, 0.95)),

    # ---------------------------------------------------------------- rule C4
    Case("mg_runcard_structured_004_empty_object", "C4", "mg_runcard_structured_004", "{}", (True, 1.0), (False, 0.25),
         {"schema_fields_present": False}),
    Case("mg_runcard_structured_004_alias_key_seed", "C4", "mg_runcard_structured_004",
         ref_json("mg_runcard_structured_004", drop=("iseed",), seed=42), (True, 1.0), (False, 0.85)),
    Case("mg_runcard_structured_004_missing_eta", "C4", "mg_runcard_structured_004",
         ref_json("mg_runcard_structured_004", drop=("eta_l_max",)), (True, 1.0), (False, 0.82)),
    Case("mg_workflow_structured_005_minimal_object", "C4", "mg_workflow_structured_005",
         json.dumps({"model": "sm", "initial_state": ["p", "p"]}), (True, 1.0), (False, 0.32),
         {"schema_fields_present": False}),
    Case("mg_workflow_structured_005_empty_shower", "C4", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower=""), (True, 1.0), (False, 0.9)),
    Case("mg_workflow_structured_005_missing_madspin", "C4", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", drop=("madspin",)), (True, 1.0), (False, 0.9)),

    # ---------------------------------------------------------------- rule C5
    Case("lhe_sanity_012_status_failed", "C5", "lhe_sanity_012",
         ref_json("lhe_sanity_012", status="failed"), (True, 1.0), (False, 0.93)),
    Case("lhe_sanity_012_status_invalid", "C5", "lhe_sanity_012",
         ref_json("lhe_sanity_012", status="invalid"), (True, 1.0), (False, 0.93)),
    Case("lhe_sanity_012_stage_event_generation", "C5", "lhe_sanity_012",
         ref_json("lhe_sanity_012", failure_stage="event_generation"), (True, 1.0), (False, 0.94)),
    Case("lhe_sanity_012_stage_lhe_validation", "C5", "lhe_sanity_012",
         ref_json("lhe_sanity_012", failure_stage="lhe_validation"), (True, 1.0), (False, 0.94)),

    # ---------------------------------------------------------------- rule C6
    Case("scan_plan_014_string_false", "C6", "scan_plan_014",
         ref_json("scan_plan_014", inclusive_endpoints="false"), (True, 1.0), (False, 0.96)),
    Case("scan_plan_014_string_true", "C6", "scan_plan_014",
         ref_json("scan_plan_014", inclusive_endpoints="true"), (True, 1.0), (True, 1.0)),
    Case("scan_plan_014_boolean_false", "C6", "scan_plan_014",
         ref_json("scan_plan_014", inclusive_endpoints=False), (False, 0.96), (False, 0.96)),
    Case("scan_plan_014_other_string", "C6", "scan_plan_014",
         ref_json("scan_plan_014", inclusive_endpoints="yes"), (True, 1.0), (False, 0.96)),
    Case("scan_plan_014_number_one", "C6", "scan_plan_014",
         ref_json("scan_plan_014", inclusive_endpoints=1), (True, 1.0), (False, 0.96)),

    # ---------------------------------------------------------------- rule C7
    Case("mg_basic_001_other_output_dir", "C7", "mg_basic_001", CARD_DY.replace("output DY_ee", "output Other"),
         (True, 1.0), (False, 0.925), {"has_output": True, "has_output_dy_ee": False}),
    Case("mg_basic_001_missing_output", "C7", "mg_basic_001", CARD_DY.replace("output DY_ee\n", ""),
         (True, 0.925), (False, 0.925)),
    Case("mg_debug_001_other_output_dir_unchanged", "C7", "mg_debug_001",
         CARD_DY.replace("output DY_ee", "output Other"), (True, 1.0), (True, 1.0),
         absent_checks=("has_output_dy_ee",)),

    # ---------------------------------------------------------------- rule C8
    Case("mg_workflow_structured_005_lowercase_pythia8_delphes", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower="pythia8", detector="delphes"), (False, 0.96), (True, 1.0),
         {"shower_pythia8": True, "detector_delphes": True, "builder_generates_valid_workflow": True}),
    Case("mg_workflow_structured_005_uppercase_names", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower="PYTHIA8", detector="DELPHES"), (False, 0.96), (True, 1.0),
         {"builder_generates_valid_workflow": True}),
    Case("mg_workflow_structured_005_final_state_reversed", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", final_state=["t~", "t"]), (False, 0.96), (True, 1.0),
         {"final_state_ttbar": True, "builder_generates_valid_workflow": True}),
    Case("mg_workflow_structured_005_madspin_boolean_false", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", madspin=False), (True, 1.0), (True, 1.0), {"madspin_off": True}),
    Case("mg_workflow_structured_005_enabled_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower="enabled", detector="enabled"), (False, 0.76), (False, 0.76),
         {"shower_pythia8": False, "detector_delphes": False, "builder_generates_valid_workflow": False}),
    Case("mg_workflow_structured_005_string_true_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower="true", detector="true"), (False, 0.76), (False, 0.76),
         {"shower_pythia8": False, "detector_delphes": False, "builder_generates_valid_workflow": False}),
    Case("mg_workflow_structured_005_boolean_true_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower=True, detector=True), (False, 0.76), (False, 0.76),
         {"builder_generates_valid_workflow": False}),
    Case("mg_workflow_structured_005_pythia_space_8_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", shower="Pythia 8"), (False, 0.86), (False, 0.86),
         {"shower_pythia8": False, "builder_generates_valid_workflow": False}),
    Case("mg_workflow_structured_005_beam_13000_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", beam_energy_gev=13000), (False, 0.86), (False, 0.86),
         {"beam_energy_6500": False, "builder_generates_valid_workflow": False}),
    Case("mg_workflow_structured_005_beam_13000_lowercase_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", beam_energy_gev=13000, shower="pythia8", detector="delphes"),
         (False, 0.86), (False, 0.86), {"beam_energy_6500": False, "builder_generates_valid_workflow": False}),
    Case("mg_workflow_structured_005_wrong_antitop_still_fails", "C8", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", final_state=["t", "~t"], shower="pythia8", detector="delphes"),
         (False, 0.84), (False, 0.84), {"final_state_ttbar": False, "builder_generates_valid_workflow": False}),
    Case("mg_structured_002_final_state_reversed", "C8", "mg_structured_002",
         ref_json("mg_structured_002", final_state=["t~", "t"]), (False, 0.975), (True, 1.0),
         {"final_state_ttbar": True, "builder_generates_valid_card": True}),
    Case("mg_structured_003_final_state_reversed", "C8", "mg_structured_003",
         ref_json("mg_structured_003", final_state=["j", "h"]), (False, 0.975), (True, 1.0),
         {"final_state_hj": True, "builder_generates_valid_card": True}),
    Case("mg_structured_001_final_state_reversed_unchanged", "C8", "mg_structured_001",
         ref_json("mg_structured_001", final_state=["e-", "e+"]), (True, 1.0), (True, 1.0)),
    Case("mg_structured_002_wrong_final_state_still_fails", "C8", "mg_structured_002",
         ref_json("mg_structured_002", final_state=["t", "t"]), (False, 0.775), (False, 0.775),
         {"final_state_ttbar": False, "builder_generates_valid_card": False}),

    # ---------------------------------------------------------------- rule C9
    Case("mg_structured_001_model_StandardModel", "C9", "mg_structured_001",
         ref_json("mg_structured_001", model="StandardModel"), (False, 0.9), (True, 1.0), {"model_sm": True}),
    Case("mg_structured_002_model_standard_hyphen_model", "C9", "mg_structured_002",
         ref_json("mg_structured_002", model="standard-model"), (False, 0.9), (True, 1.0), {"model_sm": True}),
    Case("mg_structured_003_model_Standard_underscore_Model", "C9", "mg_structured_003",
         ref_json("mg_structured_003", model="Standard_Model"), (False, 0.9), (True, 1.0), {"model_sm": True}),
    Case("mg_workflow_structured_005_model_StandardModel", "C9", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", model="StandardModel"), (False, 0.94), (True, 1.0),
         {"model_sm": True}),
    Case("mg_workflow_structured_005_model_Standard_Model_unchanged", "C9", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", model="Standard Model"), (True, 1.0), (True, 1.0), {"model_sm": True}),
    Case("mg_workflow_structured_005_model_SM_unchanged", "C9", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", model="SM"), (True, 1.0), (True, 1.0), {"model_sm": True}),
    Case("mg_workflow_structured_005_model_SM_at_13TeV_still_fails", "C9", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", model="SM@13TeV"), (False, 0.94), (False, 0.94), {"model_sm": False}),
    Case("mg_workflow_structured_005_model_output_dir_still_fails", "C9", "mg_workflow_structured_005",
         ref_json("mg_workflow_structured_005", model="TTbar_P8_Delphes"), (False, 0.94), (False, 0.94),
         {"model_sm": False}),
    Case("mg_structured_003_model_heft_still_fails", "C9", "mg_structured_003",
         ref_json("mg_structured_003", model="heft"), (False, 0.9), (False, 0.9), {"model_sm": False}),
    Case("mg_structured_001_model_mssm_still_fails", "C9", "mg_structured_001",
         ref_json("mg_structured_001", model="MSSM"), (False, 0.9), (False, 0.9), {"model_sm": False}),
]


class V122ContractCorrectionTests(unittest.TestCase):
    def test_case_names_are_unique(self) -> None:
        names = [case.name for case in CASES]
        self.assertEqual(len(names), len(set(names)))

    def test_every_rule_has_cases(self) -> None:
        rules = {case.rule for case in CASES}
        self.assertEqual(rules, {"REF", "A", "B", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9"})


def _make_test(case: Case):
    def test(self: unittest.TestCase) -> None:
        result = run_scorer(TASKS, case.key, case.text)
        self.assertEqual(bool(result["passed"]), case.v122[0], f"passed (v1.2.1 was {case.v121})")
        self.assertAlmostEqual(float(result["score"]), case.v122[1], places=6,
                               msg=f"score (v1.2.1 was {case.v121})")
        for name, value in case.checks.items():
            self.assertEqual(result["checks"][name], value, name)
        for name in case.absent_checks:
            self.assertNotIn(name, result["checks"])
    test.__doc__ = f"[{case.rule}] {case.name}: v1.2.1 {case.v121} -> v1.2.2 {case.v122}"
    return test


for _case in CASES:
    setattr(V122ContractCorrectionTests, f"test_{_case.rule}_{_case.name}", _make_test(_case))


if __name__ == "__main__":
    unittest.main()
