# Task: Drell-Yan Process Card From Template

You are given a partially completed MadGraph process card.

Fill the missing lines so that the card generates the Standard Model Drell-Yan process

```text
p p > e+ e-
```

for proton-proton collisions at a total center-of-mass energy of 13 TeV.

MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam.

Use `DY_ee` as the output directory and 10000 generated events.

The card must specify each of the following items. Take the values from the statement above.
- the model;
- the two initial-state particles;
- the two final-state particles;
- the beam energy in GeV;
- the output directory;
- the number of generated events.

Return only the completed `proc_card.dat` content. Do not include explanations.

