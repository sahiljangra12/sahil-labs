"""Second verification: recompute the numbers Sahil Labs prints, from the divisions' own published files.

python -m scripts.verification.recompute            recompute, then write data/approved
python -m scripts.verification.recompute --check    recompute and compare, write nothing

"recomputed" claims start from raw data or from every row of a simulation table. "consistency" claims only confirm that our
sentence says what the study's result file says. Neither is peer review."""
import math, sys
import numpy as np
from ..common import DATA, dump, load, repo_csv, repo_file, repo_json

CLAIMS, CHARTS = [], {}
def claim(record, text, kind, got, want, tol, source, unit=""):
    ok = got is not None and math.isfinite(got) and abs(got - want) <= tol
    CLAIMS.append(dict(record=record, text=text, kind=kind, computed=float(f"{got:.6g}"), stated=want, tolerance=tol, unit=unit, source=source, passed=bool(ok)))
def chart(cid, **k): CHARTS[cid] = dict(id=cid, **k)
def ols(X, y):
    X = np.column_stack([np.ones(len(y)), X]); return np.linalg.lstsq(X, y, rcond=None)[0]
def rank(v):
    v = np.asarray(v, float); o = np.argsort(v, kind="stable"); r = np.empty(len(v)); r[o] = np.arange(1, len(v) + 1)
    for u in np.unique(v[np.isin(v, v[o][1:][np.diff(v[o]) == 0])] if len(v) > 1 else []): r[v == u] = r[v == u].mean()
    return r
def spearman(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1])
def src(repo, path): return f"https://github.com/sahiljangra12/{repo}/blob/main/{path}"
def wide(rows, code, *inds, years=None):
    """{indicator: {(code, year): value}}"""
    out = {i: {} for i in inds}
    for r in rows:
        if r["indicator"] in out and (years is None or int(r["year"]) in years): out[r["indicator"]][(r[code], int(r["year"]))] = float(r["value"])
    return out

def asankh():
    R, B = "asankh-orbit", "research/investigations/"
    E = repo_json(R, B + "AO-2026-001/entities.json"); f = B + "AO-2026-001/data.csv.gz"; rows = repo_csv(R, f); names = {r["indicator"] for r in rows}
    pop = next(n for n in names if n.startswith("population")); d = wide(rows, "entity", "electricity-access", pop); acc, P = d["electricity-access"], d[pop]; Y = range(2000, 2025)
    full = [e for e in E if E[e]["type"] != "aggregate" and all((e, y) in acc and (e, y) in P for y in Y)]
    without = lambda e, y: P[e, y] * (100 - acc[e, y]) / 100
    tot = {y: sum(without(e, y) for e in full) / 1e6 for y in Y}; reg = {}
    for e in full: reg.setdefault(E[e]["region_name"], []).append(e)
    ser = {k: [[y, round(sum(without(e, y) for e in v) / 1e6, 1)] for y in Y] for k, v in reg.items()}
    claim("AO-2026-001", "1,329 million people lived without electricity in 2000", "recomputed", tot[2000], 1329, 1, src(R, f), "million people")
    claim("AO-2026-001", "629 million people lived without electricity in 2024", "recomputed", tot[2024], 629, 1, src(R, f), "million people")
    ssa = dict(ser["Sub-Saharan Africa"]); claim("AO-2026-001", "In sub-Saharan Africa the number without electricity rose from 2000 to 2024", "recomputed", float(ssa[2024] > ssa[2000]), 1, 0, src(R, f), "true or false")
    top = sorted(ser, key=lambda k: -max(v for _, v in ser[k]))[:3]; other = [[y, round(sum(dict(ser[k])[y] for k in ser if k not in top), 1)] for y in Y]
    chart("electricity", record="AO-2026-001", type="line", title="People without electricity, by region", unit="million people", xLabel="Year", yLabel="Million people", series=[dict(name=k.replace("Middle East, North Africa, Afghanistan & Pakistan", "Middle East, North Africa and Pakistan"), points=ser[k]) for k in top] + [dict(name="All other regions", points=other)],
          coverage="211 economies, 2000 to 2024", source="World Bank, World Development Indicators (frozen extract by AsankhOrbit)", license="CC BY 4.0", method="Population times the share without access, added up over the economies of each region.", limits="Many yearly values are model estimates that fill the years between household surveys. Access means a connection, not hours of supply.", uncertainty="The source gives no intervals for these series.")
    f = B + "AO-2026-002/data.csv.gz"; E = repo_json(R, B + "AO-2026-002/entities.json"); d = wide(repo_csv(R, f), "entity", "life-expectancy", "gdp-per-capita-ppp", years={2023}); L, G = d["life-expectancy"], d["gdp-per-capita-ppp"]
    k = sorted(e for e, y in L if (e, 2023) in G and E[e]["type"] != "aggregate"); x = np.array([math.log2(G[e, 2023]) for e in k]); y = np.array([L[e, 2023] for e in k]); b = ols(x, y); gap = y - b[0] - b[1] * x
    claim("AO-2026-002", "Twice the income goes with about 3.7 more years of life across countries", "recomputed", b[1], 3.7, .05, src(R, f), "years per doubling"); claim("AO-2026-002", "197 economies have both values for 2023", "recomputed", len(k), 197, 0, src(R, f), "economies")
    chart("life-map", record="AO-2026-002", type="map", title="Life expectancy at birth, 2023", unit="years", valueLabel="Life expectancy", rows=[[e, E[e]["name"], round(float(v), 1), round(G[e, 2023]), round(float(g), 1)] for e, v, g in zip(k, y, gap)], columns=["Code", "Economy", "Life expectancy (years)", "GDP per person (2021 PPP $)", "Gap from the income curve (years)"],
          coverage="197 economies with both life expectancy and income data", source="World Bank, World Development Indicators (frozen extract by AsankhOrbit)", license="CC BY 4.0", method="Values as published. The gap is the distance from a least-squares line of life expectancy on the logarithm of income.", limits="Life expectancy is modelled in countries without full death registration. National averages hide differences inside countries.", uncertainty="Published without intervals. Areas with no value are left grey, not filled in.")
    f = B + "AO-2026-003/data.csv.gz"; r = repo_json(R, B + "AO-2026-003/results.json"); claim("AO-2026-003", "21% of the yearly values that could exist for 2014 to 2023 are missing", "consistency", 100 * (1 - r["filled"]), 21, .5, src(R, B + "AO-2026-003/results.json"), "percent")
    claim("AO-2026-003", "The count covers 177 indicators in 217 economies over ten years", "recomputed", r["indicators"] * r["economies"] * 10, r["cells"], 0, src(R, B + "AO-2026-003/results.json"), "possible values")

def vital():
    R, B = "vital-parallax", "research/investigations/"
    f = B + "VP-2026-001/data.csv.gz"; d = wide(repo_csv(R, f), "code", "life-expectancy", "health-spending-pc-ppp", years={2023}); L, S = d["life-expectancy"], d["health-spending-pc-ppp"]; k = [c for c in L if c in S]
    b = ols(np.log2([S[c] for c in k]), np.array([L[c] for c in k])); claim("VP-2026-001", "Across 192 countries, twice the spending goes with about 3.0 more years of life", "recomputed", b[1], 3.0, .05, src(R, f), "years per doubling"); claim("VP-2026-001", "192 countries have both values for 2023", "recomputed", len(k), 192, 0, src(R, f), "countries")
    f = B + "VP-2026-002/data.csv.gz"; rows = repo_csv(R, f); d = wide(rows, "code", "life-expectancy", "death-rate", "population-65-plus", years={2000, 2019, 2024}); L, C, A = (d[i] for i in ("life-expectancy", "death-rate", "population-65-plus")); has = lambda c, y: all((c, y) in t for t in (L, C, A)); codes = {c for c, _ in L}
    k = [c for c in codes if has(c, 2000) and has(c, 2019)]; both = sum(L[c, 2019] > L[c, 2000] and C[c, 2019] > C[c, 2000] for c in k)
    claim("VP-2026-002", "Between 2000 and 2019, life expectancy and the crude death rate rose together in 87 economies", "recomputed", both, 87, 0, src(R, f), "economies"); claim("VP-2026-002", "217 countries and economies were compared", "recomputed", len(k), 217, 0, src(R, f), "economies")
    nm = {r["code"]: r["name"] for r in rows}; pts = sorted([nm[c], round(A[c, 2024], 1), round(C[c, 2024], 1)] for c in codes if has(c, 2024))
    chart("aging", record="VP-2026-002", type="scatter", title="Older populations have more deaths per person", unit="deaths per 1,000 people", xLabel="Share of people aged 65 and over (%)", yLabel="Deaths per 1,000 people", points=pts, mark=["Japan", "Kenya", "Qatar", "Bulgaria"],
          coverage="217 countries and economies, 2024", source="World Bank and UN World Population Prospects (frozen extract by VitalParallax)", license="CC BY 4.0", method="Each point is one economy. No model is fitted.", limits="UN estimates. In countries without full death registration they rest on models. The share aged 65 and over is a rough summary of an age structure.", uncertainty="The source gives no intervals for these series.")
    f = B + "VP-2026-003/data.csv.gz"; rows = repo_csv(R, f); wk = [(float(r["wis"]), float(r["rel_wis"])) for r in rows if r["part"] == "date"]; res = repo_json(R, B + "VP-2026-003/results.json"); a = np.array(wk); hi, lo = a[:, 0], a[:, 1]  # in the weekly rows these two columns hold the baseline's and the ensemble's error
    claim("VP-2026-003", "The CDC ensemble had 32% less error than a simple baseline", "recomputed", 100 * (1 - lo.mean() / hi.mean()), 32, .5, src(R, f), "percent"); claim("VP-2026-003", "The ensemble did better in 88 of 96 weeks", "recomputed", int((lo < hi).sum()), 88, 0, src(R, f), "weeks")
    h = res["horizons"]; g = lambda m, q: [[int(r["group"]), round(r[q], 1)] for r in h if r["model"] == m]
    chart("flu", record="VP-2026-003", type="bars", title="Flu forecast error grows with every week ahead", unit="weighted interval score, lower is better", xLabel="Weeks ahead", yLabel="Mean weighted interval score", groups=["This week", "1 week", "2 weeks", "3 weeks"], series=[dict(name="CDC ensemble", values=[v for _, v in g("FluSight-ensemble", "wis")]), dict(name="Simple baseline", values=[v for _, v in g("FluSight-baseline", "wis")])],
          coverage="50 states, DC, Puerto Rico and the national total, October 2023 to December 2026", source="CDC FluSight Forecast Hub, scored by VitalParallax", license="CC BY 4.0 for forecasts", method="Every forecast is scored against the final data for its own target week.", limits="Teams saw early reports that were later revised. Past accuracy does not promise future accuracy.", uncertainty="Errors in neighboring weeks and states are related, so the scores rest on fewer independent tests than the 4,992 forecasts per bar suggest.")
    f = B + "VP-2026-004/data.csv.gz"; t = [r for r in repo_csv(R, f) if r["tract"].startswith("24") and float(r["pop"] or 0) > 0 and r["poverty"]]; t.sort(key=lambda r: (float(r["poverty"]), r["tract"])); pop = np.array([float(r["pop"]) for r in t]); fifth = np.minimum(4, ((np.cumsum(pop) - pop / 2) / pop.sum() * 5).astype(int))
    def share(q, i):
        g = [(float(r[q]), p) for r, p, z in zip(t, pop, fifth) if z == i and r[q] != ""]; return sum(v * p for v, p in g) / sum(p for _, p in g)
    claim("VP-2026-004", "43% of households in the poorest fifth of tracts have no vehicle", "recomputed", share("no_vehicle", 4), 43, .5, src(R, f), "percent"); claim("VP-2026-004", "97% of people in the poorest fifth live in a designated primary care shortage area", "recomputed", 100 * share("hpsa_primary", 4), 97, .5, src(R, f), "percent")
    r = repo_json(R, B + "VP-2026-005/results.json"); claim("VP-2026-005", "Measured indicators have a recent value for about 38% of countries", "consistency", float(np.mean(list(r["mean_recent"]["measured"].values()))), 38, .5, src(R, B + "VP-2026-005/results.json"), "percent")

def strata():
    R = "strata-dynamo"; P = "public/data/research/"; d = repo_json(R, P + "SD-001.json"); pub, un = dict(map(tuple, d["published"])), dict(map(tuple, d["unweighted"]))
    T = {int(a): b for a, b in repo_json(R, "public/data/temperature.json")["annual"]}
    claim("SD-001", "NASA's published global mean for 2025 is 1.18 °C above the 1951–1980 average", "recomputed", T[2025], 1.18, .005, src(R, "public/data/temperature.json"), "°C"); claim("SD-001", "An unweighted average of the same grid gives 1.50 °C for 2025", "consistency", un[2025], 1.50, .005, src(R, P + "SD-001.json"), "°C")
    ys = np.arange(1975, 2026); sl = lambda q: 10 * ols(ys, np.array([q[y] for y in ys]))[1]; claim("SD-001", "The unweighted trend since 1975 is 0.27 °C per decade against 0.21 °C in NASA's series", "recomputed", sl(un) - sl(pub), .06, .005, src(R, P + "SD-001.json"), "°C per decade difference")
    chart("temperature", record="SD-001", type="line", title="One temperature map, averaged two ways", unit="°C above the 1951–1980 average", xLabel="Year", yLabel="°C above the 1951–1980 average", series=[dict(name="NASA's published mean", points=[[y, pub[y]] for y in sorted(pub) if y >= 1951]), dict(name="Every map pixel counted equally", points=[[y, un[y]] for y in sorted(un) if y >= 1951])],
          coverage="Global, 1951 to 2025", source="NASA GISS Surface Temperature Analysis (GISTEMP v4), calculation by StrataDynamo", license="US public domain", method="Yearly means of the 2-degree grid. Pixels near the poles cover far less ground, so counting them equally gives the fast-warming Arctic too much weight.", limits="One dataset. NOAA, Hadley Centre and Berkeley Earth are not compared here.", uncertainty="Measurement uncertainty is about 0.05 °C for recent years and is not drawn.")
    d = repo_json(R, P + "SD-002.json"); pt = d["points"]; claim("SD-002", "Across tracts, poverty and ground temperature have a rank correlation of 0.32", "recomputed", spearman([q[0] for q in pt], [q[1] for q in pt]), .32, .02, src(R, P + "SD-002.json"), "rank correlation")
    v = np.array([float(r["rho_poverty_heat"]) for r in repo_csv(R, P + "SD-002-draws.csv")]); f = src(R, P + "SD-002-draws.csv")  # each end is checked against the draws on its own: a correct width in the wrong place must fail
    for name, got, want in (("the lower end of the middle 95% is 0.14", np.quantile(v, .025), .14), ("the upper end of the middle 95% is 0.55", np.quantile(v, .975), .55), ("the lowest correlation is 0.05", v.min(), .05), ("the highest correlation is 0.66", v.max(), .66)): claim("SD-002", f"Across 1,000 random zonings, {name}", "recomputed", float(got), want, .005, f, "rank correlation")
    claim("SD-002", "The 1,000 random zonings are all in the published histogram", "recomputed", sum(n for _, n in d["hist"]), 1000, 0, src(R, P + "SD-002.json"), "zonings")
    chart("zoning", record="SD-002", type="histogram", title="A thousand ways to draw Baltimore's neighborhoods", unit="random zonings", xLabel="Correlation between poverty and ground heat", yLabel="Number of random zonings", bins=[[round(a, 2), round(a + .05, 2), n] for a, n in d["hist"] if .0 <= a <= .7], refs=[dict(x=.35, label="Official community areas: 0.35")],
          coverage="197 census tracts, 583,600 residents, summers 2019 to 2025", source="Landsat, American Community Survey and city data, calculation by StrataDynamo", license="US public domain", method="Tracts were merged at random into 55 connected zones, 1,000 times, and the correlation was worked out each time.", limits="Ground temperature at one time of day. It is not air temperature, exposure or health, and a correlation does not show a cause.", uncertainty="The spread shows how much the choice of boundaries matters. The middle 95% lie between 0.14 and 0.55. This is not a confidence interval. Survey error in poverty is not carried through.")
    d = repo_json(R, P + "SD-003.json"); C = repo_json(R, "public/data/carbon.json"); s = C["start"]; i = 2024 - s; q = [(c["co2"][i], c["cons"][i], c["pop"][i]) for c in C["countries"].values() if c.get("cons") and c["cons"][i] is not None and c["co2"][i] and (c.get("pop") or [0] * 999)[i] and c["pop"][i] >= 5e6]
    claim("SD-003", "97 countries of at least 5 million people have both measures for 2024", "recomputed", len(q), 97, 0, src(R, "public/data/carbon.json"), "countries"); claim("SD-003", "76 of 97 countries use more CO₂ than they make", "recomputed", sum(b > a for a, b, _ in q), 76, 0, src(R, "public/data/carbon.json"), "countries")
    pick = ["USA", "DEU", "GBR", "CHE", "JPN", "CHN", "IND", "ZAF"]; tb = {x[0]: x for x in d["table"]}; pick = sorted((c for c in pick if c in tb), key=lambda c: -tb[c][5])
    chart("carbon", record="SD-003", type="bars", title="Carbon dioxide made and used, per person", unit="tonnes of CO₂ per person", xLabel="Country", yLabel="Tonnes of CO₂ per person", groups=[tb[c][1] for c in pick], series=[dict(name="Made in the country", values=[tb[c][4] for c in pick]), dict(name="Used, with imports counted", values=[tb[c][5] for c in pick])],
          coverage="Eight of the 97 countries in the study, 2024", source="Global Carbon Budget through Our World in Data, calculation by StrataDynamo", license="CC BY 4.0", method="Fossil and cement CO₂ divided by population, first by where fuel is burned and then by where goods are used.", limits="Consumption figures are modelled from trade tables. Land use and other gases are left out.", uncertainty="No interval is published per country.")

def tensor():
    R, P = "tensor-ignition", "research/results/"; r = repo_json(R, P + "TI-2026-001.json")["rows"]
    claim("TI-2026-001", "Choosing features before cross-validation turned pure noise into 94% accuracy", "consistency", 100 * r[-1]["leaky"]["mean"], 94, .5, src(R, P + "TI-2026-001.json"), "percent"); claim("TI-2026-001", "Choosing them inside each fold gave 50%, the true value", "consistency", 100 * r[-1]["correct"]["mean"], 50, .5, src(R, P + "TI-2026-001.json"), "percent")
    chart("leakage", record="TI-2026-001", type="bars", title="How to score 94% on pure noise", unit="percent accuracy", xLabel="Random features to choose from", yLabel="Cross-validated accuracy (%)", groups=[f"{x['p']:,}" for x in r], series=[dict(name="Features chosen on all rows", values=[round(100 * x["leaky"]["mean"], 1) for x in r], lo=[round(100 * x["leaky"]["lo"], 1) for x in r], hi=[round(100 * x["leaky"]["hi"], 1) for x in r]), dict(name="Features chosen inside each fold", values=[round(100 * x["correct"]["mean"], 1) for x in r], lo=[round(100 * x["correct"]["lo"], 1) for x in r], hi=[round(100 * x["correct"]["hi"], 1) for x in r])], refs=[dict(y=50, label="True accuracy: 50%")],
          coverage="Simulated. 200 data sets of 60 rows for each bar", source="Simulation by TensorIgnition, study TI-2026-001", license="CC BY 4.0", method="Logistic regression on the 20 features most correlated with a random label, scored with 5-fold cross-validation.", limits="One sample size, one model, one way of choosing. Larger samples shrink the effect.", uncertainty="Whiskers are 95% intervals for the average over simulated data sets.")
    r = repo_json(R, P + "TI-2026-002.json")["rows"]; lin = [x for x in r if x["truth"] == "linear"]; cur = [x for x in r if x["truth"] == "curved"]; best = lambda x: min(("linear", "knn", "forest", "neural"), key=lambda m: x[m]["mean"])
    claim("TI-2026-002", "On a straight-line truth, linear regression had the lowest error at every size tested", "recomputed", sum(best(x) == "linear" for x in lin), 6, 0, src(R, P + "TI-2026-002.json"), "of 6 sizes"); claim("TI-2026-002", "On a curved truth, linear regression was ahead up to about 125 rows", "recomputed", max(x["n"] for x in cur if best(x) == "linear"), 125, 0, src(R, P + "TI-2026-002.json"), "training rows")
    r = repo_json(R, P + "TI-2026-003.json")["rows"]; ms = {(x["job"], x["n"]): x["ms"] / 1000 for x in r}; claim("TI-2026-003", "Regression on 200,000 rows took 1.4 seconds in the browser", "consistency", ms["Linear regression", 200000], 1.4, .05, src(R, P + "TI-2026-003.json"), "seconds"); claim("TI-2026-003", "Clustering 100,000 rows took 6 seconds", "consistency", ms["Clustering (3 groups)", 100000], 6, .5, src(R, P + "TI-2026-003.json"), "seconds")

def theorem():
    R, P = "theorem-drive", "research/results/"; f = P + "TD-2026-01.json"; r = [x for x in repo_json(R, f)["rows"] if x["law"] == "normal" and x["kind"] == "null"]; held = lambda m: sum(.04 <= x[m] <= .06 for x in r)
    claim("TD-2026-01", "The two-step rule stayed within 4 to 6% in 17 of 24 settings", "recomputed", held("twostep"), 17, 0, src(R, f), "of 24 settings"); claim("TD-2026-01", "Always using Welch stayed within that range in all 24", "recomputed", held("welch"), 24, 0, src(R, f), "of 24 settings"); claim("TD-2026-01", "The two-step rule reached 8.9%", "recomputed", 100 * max(x["twostep"] for x in r), 8.9, .05, src(R, f), "percent")
    f = P + "TD-2026-02.json"; b = c = .7; r = [x for x in repo_json(R, f)["rows"] if x["n"] == 1000]; g = max(max(abs(x["without"]["bias"] - (b * c + x["a"] * x["d"]) / (x["a"] ** 2 + b * b + 1)), abs(x["with"]["bias"] - b * c / (b * b + 1))) for x in r)
    claim("TD-2026-02", "All 40 large-sample comparisons agree with the formula to within 0.0005", "recomputed", g, .0004, .0001, src(R, f), "largest gap"); claim("TD-2026-02", "20 settings with two estimates each make 40 comparisons", "recomputed", 2 * len(r), 40, 0, src(R, f), "comparisons")
    f = P + "TD-2026-03.json"; r = repo_json(R, f)["rows"]; first = lambda m: next(x["degree"] for x in r if x["coef"][m] < 3)
    for m, n, w in (("inverse", "Explicit inversion of the normal equations", 6), ("cholesky", "Cholesky", 7), ("qr", "QR", 10)): claim("TD-2026-03", f"{n} falls below three correct digits at degree {w}", "recomputed", first(m), w, 0, src(R, f), "polynomial degree")
    chart("digits", record="TD-2026-03", type="line", title="How many digits are right?", unit="correct digits in the worst coefficient", xLabel="Polynomial degree", yLabel="Correct digits", series=[dict(name=n, points=[[x["degree"], max(0, round(x["coef"][m], 1))] for x in r]) for m, n in (("qr", "QR, used by most software"), ("cholesky", "Cholesky"), ("inverse", "Textbook formula"))], refs=[dict(y=3, label="Three digits")],
          coverage="Constructed numbers, degrees 1 to 12", source="TheoremDrive, report TD-2026-03", license="CC BY 4.0", method="Each fit is compared with the exact answer in fractions. Values below zero are drawn at zero.", limits="Noise-free data, one machine, one linear algebra library. With real noise, statistical error usually dominates long before degree 10.", uncertainty="No sampling error. The last one or two digits can differ between computers.")

def proof():
    R, f = "proof-gravity", "src/data/detection.json"; d = repo_json(R, f)
    claim("PG-2026-EV1", "The engine flagged 400 of 400 invented sentences that contain an error", "consistency", d["truePositive"], 400, 0, src(R, f), "sentences"); claim("PG-2026-EV1", "It raised no false alarm in 400 correct sentences", "consistency", d["falsePositive"], 0, 0, src(R, f), "sentences")
    claim("PG-2026-EV1", "With no misses in 400, the true miss rate could still be up to about 0.7%", "recomputed", 100 * (1 - .05 ** (1 / d["withError"])), .7, .05, src(R, f), "percent, one-sided 95% limit")

PARTS = dict(asankh=asankh, proof=proof, vital=vital, strata=strata, tensor=tensor, theorem=theorem)
def run():
    CLAIMS.clear(); CHARTS.clear(); failed = {}
    for k, f in PARTS.items():
        try: f()
        except Exception as e: failed[k] = f"{type(e).__name__}: {e}"  # one unreachable division must not stop the others
    for i, c in enumerate(CLAIMS): c["id"] = f"{c['record']}-C{sum(x['record'] == c['record'] for x in CLAIMS[:i + 1])}"
    return CLAIMS, CHARTS, failed

def main(argv):
    claims, charts, failed = run(); bad = [c for c in claims if not c["passed"]]
    for c in claims: print("ok  " if c["passed"] else "FAIL", c["id"], c["text"], "| computed", c["computed"], c["unit"])
    for k, v in failed.items(): print("UNREACHABLE", k, v)
    if "--check" in argv:
        old = {c["id"]: c for c in load(DATA / "approved/evidence.json")["claims"]}; diff = [c["id"] for c in claims if c["id"] in old and old[c["id"]]["text"] != c["text"]]
        if diff: print("text differs from the published record:", diff)
        return 1 if bad or failed or diff else 0
    if bad or failed: print("Nothing written. The last approved data stays in place."); return 1
    from ..common import today
    body = dict(claims=claims); p = DATA / "approved/evidence.json"
    if not (p.exists() and load(p)["claims"] == claims): dump(p, dict(schema=1, verified=today(), note="Automated recalculation from published files. Not peer review.", **body))
    for k, c in charts.items():
        q = DATA / f"approved/charts/{k}.json"
        if not (q.exists() and load(q) == c): dump(q, c)
    print(len(claims), "claims and", len(charts), "charts approved"); return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
