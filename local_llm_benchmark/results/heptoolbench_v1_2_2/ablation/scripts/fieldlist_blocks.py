"""The five field-list blocks, verbatim from the task specification (ablation, Step 1).

Each block is inserted, followed by one blank line, immediately before the first line of the
native prompt.md that starts with "Return only". Nothing else in the prompt is changed.
"""

TASK_PROMPT_DIRS = {
    "mg_basic_001": "mg_basic/task_001_drell_yan_template",
    "mg_basic_002": "mg_basic/task_002_top_pair_freeform",
    "mg_basic_003": "mg_basic/task_003_higgs_jet_freeform",
    "mg_runcard_004": "mg_runcard/task_004_drell_yan_cuts_direct",
    "mg_workflow_005": "mg_workflow/task_005_ttbar_pythia_delphes_direct",
}

_CARD_ITEMS = (
    "The card must specify each of the following items. Take the values from the statement above.\n"
    "- the model;\n"
    "- the two initial-state particles;\n"
    "- the two final-state particles;\n"
    "- the beam energy in GeV;\n"
    "- the output directory;\n"
    "- the number of generated events.\n"
)

BLOCKS = {
    "mg_basic_001": "Use `DY_ee` as the output directory and 10000 generated events.\n\n" + _CARD_ITEMS,
    "mg_basic_002": "Use `TTbar` as the output directory and 10000 generated events.\n\n" + _CARD_ITEMS,
    "mg_basic_003": "Use 10000 generated events.\n\n" + _CARD_ITEMS,
    "mg_runcard_004": (
        "The six lines must set each of the following items. Take the values from the statement above.\n"
        "- the number of events;\n"
        "- the random seed;\n"
        "- the energy of beam 1 in GeV;\n"
        "- the energy of beam 2 in GeV;\n"
        "- the minimum charged-lepton transverse momentum in GeV;\n"
        "- the maximum charged-lepton pseudorapidity.\n"
    ),
    "mg_workflow_005": (
        "The script must specify each of the following items. Take the values from the statement above.\n"
        "- the model;\n"
        "- the two initial-state particles;\n"
        "- the two final-state particles;\n"
        "- the beam energy per proton beam in GeV;\n"
        "- the output directory;\n"
        "- the number of events;\n"
        "- the random seed;\n"
        "- the shower program;\n"
        "- the detector simulation;\n"
        "- the MadSpin setting.\n"
    ),
}


def insert_block(original: str, block: str) -> tuple[str, int]:
    """Insert block + one blank line before the first line starting with "Return only".

    Returns (new_text, byte_offset_of_insertion). Raises if no such line exists.
    """
    lines = original.splitlines(keepends=True)
    offset = 0
    for line in lines:
        if line.startswith("Return only"):
            inserted = block + "\n"
            return original[:offset] + inserted + original[offset:], offset
        offset += len(line)
    raise ValueError("no line starts with 'Return only'")
