# Scientific verification

**First check: sources.** `npm run citations` compares each outside paper with Crossref (DOI, title, year, first author, journal, number of authors) and lists corrections and retractions. `scripts.validation.links` follows every outside link.

**Second check: numbers.** `npm run science` recalculates the claims in `data/approved/evidence.json`. There are two kinds:

- *recomputed*: worked out again from raw data or from every row of a simulation table, by code written for this site
- *consistency*: our sentence matches the study's own result file

Each claim stores the computed value, the stated value, a tolerance and the source file. A unit test also compares the numbers in each study's summary with its claims.

**When something fails** nothing is written, the last approved data stays online, the run fails and its summary names the claim.

**What this is not.** It shows that numbers follow from files. It does not judge data, design or conclusions, and it is not peer review. The studies were not reviewed by outside experts.
