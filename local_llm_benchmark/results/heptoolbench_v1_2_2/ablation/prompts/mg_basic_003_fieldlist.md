# Task: Higgs Plus Jet MadGraph Card From Free-Form Instruction

Write a complete MadGraph process card for Standard Model Higgs plus jet production

```text
p p > h j
```

at a total proton-proton center-of-mass energy of 13 TeV.

Use the following multiparticle definitions:

```text
define p = g u c d s u~ c~ d~ s~
define j = g u c d s u~ c~ d~ s~
```

MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam.

Use `HJ` as the output directory.

Use 10000 generated events.

The card must specify each of the following items. Take the values from the statement above.
- the model;
- the two initial-state particles;
- the two final-state particles;
- the beam energy in GeV;
- the output directory;
- the number of generated events.

Return only the completed `proc_card.dat` content. Do not include explanations.
