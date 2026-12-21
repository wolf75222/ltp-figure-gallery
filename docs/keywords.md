<p align="center"><a href="../README.md">Home</a> · <a href="start.md">Start</a> · <a href="explore.md">Explore</a> · <a href="prompts.md">Prompts</a> · <a href="sources.md">Sources</a> · <b>Keywords</b> · <a href="configure.md">Configure</a> · <a href="commands.md">Commands</a></p>

# Keywords

Why the gallery holds these figures and not others. Everything below is set in [`gallery.toml`](../gallery.toml).

## How papers are chosen

1. **Search.** Each keyword is searched on OpenAlex twice (by relevance, then among open-access works only; articles, preprints, theses and reports), on the arXiv API in physics.plasm-ph, physics.comp-ph, math.NA and physics.flu-dyn, on HAL for theses with their full text, on Zenodo for open preprints, theses, reports and posters, and on the NASA Technical Reports Server. Years 2008 to 2026.
2. **Score.** Each keyword or variant found in the title or abstract adds its topic's weight, 1.5 times more in the title, at most 3 times the weight per topic. A paper needs a score of 3.
3. **Filter.** The paper must mention a plasma term and none of the excluded subjects listed below.
4. **Rank.** Papers whose figures can be read legally for free (arXiv, open access) come first, then the others by score. The gallery keeps 2,000 papers, among them at most 150 theses and reports.
5. **Figures.** Figures and captions come only from legal routes, see [Sources](sources.md). The public site keeps papers under an open licence.

## Topics

| Topic | Weight | Searched | Also scored |
|---|---:|---|---|
| **Moment methods** | 3.0 | plasma fluid model, moment methods, high-order moment models, moment closure, hyperbolic moment equations, Grad moment method, quadrature-based moment methods, HyQMOM, multi-fluid plasma model, quadrature method of moments, maximum entropy closure, ten-moment model, 13-moment equations, Gaussian moment closure | moment method, moment model, moment equations, quadrature method of moments, QBMM, CHyQMOM, EQMOM, 13-moment, Grad's moment, maximum-entropy closure, ten-moment, multi-fluid |
| **Ion transport** | 2.5 | non-equilibrium ion transport, ion velocity distribution function, ion temperature anisotropy, ion energy distribution function, ion distribution function sheath | IVDF, IEDF, ion energy distribution function, ion distribution function, ion transport, ion temperature, anisotropy, ion kinetics |
| **Kinetic / PIC-MCC** | 2.0 | particle-in-cell, PIC/MCC, Monte Carlo collisions, hybrid fluid-kinetic model, fluid versus kinetic comparison, PIC simulation capacitively coupled, Vlasov simulation plasma sheath, direct kinetic simulation plasma | PIC simulation, PIC-MCC, Monte Carlo collision, kinetic simulation, Vlasov, fluid-kinetic, kinetic and fluid, fluid and kinetic |
| **Collisions & cross sections** | 2.0 | ion-neutral collisions, charge exchange collisions, electron-neutral collisions, realistic collision cross sections, Boltzmann collision operator, ion-neutral cross sections, null collision Monte Carlo, electron-impact cross sections | ion-neutral collision, charge exchange, resonant charge transfer, elastic collisions, collision cross section, cross sections, LXCat, BGK |
| **Electron kinetics** | 2.0 | electron transport, electron energy distribution function, nonlocal electron kinetics, electron Boltzmann equation, two-term Boltzmann solver, electron swarm parameters | EEDF, EEPF, electron kinetics, nonlocal electron, Boltzmann equation, two-term approximation, multi-term, electron swarm, swarm parameters |
| **Sheaths** | 1.5 | plasma sheath, collisional sheath, Bohm criterion, presheath | sheath, presheath, Bohm criterion, plasma-wall transition |
| **E×B & propulsion** | 1.5 | Hall thruster, ExB plasma, electron cyclotron drift instability, anomalous electron transport, magnetized low-temperature plasma, electric propulsion, rotating spoke, azimuthal instability Hall thruster, breathing mode Hall thruster, Penning discharge, magnetron discharge simulation | Hall effect thruster, Hall-effect thruster, E x B, E×B, ExB, crossed-field, ECDI, anomalous transport, magnetized plasma, ion thruster, magnetron, Penning discharge |
| **RF discharges** | 1.0 | capacitively coupled plasma, inductively coupled plasma, radio-frequency discharge, argon discharge, electron heating capacitive discharge, ion energy distribution capacitive | capacitively coupled, inductively coupled, CCP, RF discharge, rf plasma, radio frequency discharge, argon plasma, glow discharge |
| **Low-temperature plasma** | 1.0 | low-temperature plasma, weakly ionized plasma, partially ionized plasma, gas discharge simulation | low temperature plasma, weakly ionised plasma, partially ionised plasma, gas discharge |

## Required, one of

`plasma*` `discharge*` `sheath*` `thruster*` `ioniz*` `ionis*` `electron*` `ion` `ions` `kinetic equation*` `Boltzmann` `rarefied` `gas kinetic*`

## Excluded

`food*` `seed*` `wound*` `cancer*` `tumo*` `bacteri*` `steriliz*` `sterilis*` `agricultur*` `germination` `plasma medicine` `plasma activated` `plasma-activated` `dental` `textile*` `mass spectrometry` `ICP-MS` `ICP-OES` `biofilm*` `cell viability` `solar wind` `magnetospher*` `magnetosheath` `heliospher*` `ionospher*` `astrophysic*` `interstellar` `coronal` `accretion`

A trailing `*` matches any ending (`ioniz*`: ionization, ionized). Matching ignores case and punctuation.
