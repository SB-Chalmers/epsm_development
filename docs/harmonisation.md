# EPSM harmonisation

**Development update, 15 October 2026.**
This page combines the existing released platform with the archetype development
route. The [archetype register](../records/archetype-verification.md) records exact tested
revisions; these changes do not create a release or establish scientific validity.
See the [file map](harmonisation-file-map.md) for ownership
changes and remaining migration work. The [review register](../records/harmonisation-review.md) records per-repository findings and verification.

## Decisions to discuss

The architecture decisions from the earlier review are now accepted: one physical
Building implementation, one Stock implementation, Data-owned construction
classes, direct `building.simulate(...)`, undated renovation trees and one current
catalogue. Remaining questions concern scientific inputs and the next supported
geometry/assessment cases. They do not reopen these package boundaries.

## Package responsibilities

| Package | Owns |
| --- | --- |
| `epsm_data` | Lightweight shared construction classes, current catalogue, sourced operation/HVAC templates, factors and renovation descriptions |
| `epsm_core` | Physical Building and elements, geometry, quantities, physical transformations, readiness, Weather and EnergyPlus calculation |
| `epsm_db` | Database, Stock, BuildingRecord, source evidence, observations, queries and evidence completeness |
| `epsm_rc` | Reduction of the same physical Building to the existing 5R1C calculation |
| `epsm_lca` | Application of material-flow and operational environmental factors under an explicit boundary |
| `epsm` | Researcher-facing Building subclass, record/catalogue adapters, engine dispatch, automatic LCA and Results |
| `epsm_workflows` | Reusable experiment designs, renovation search, prepared local/Vera execution and resume |
| `epsm_studies` | Generic PaperStudy protocol support and preservation of archived research implementations, analyses and paper outputs |
| `smhi2epw` | Independent weather acquisition, preparation, EPW export and quality reporting |
| `epsm_development` | This handbook, contracts, migration map and development guidance |

Core depends on Data. Data construction imports perform no catalogue loading and
do not depend on Core. EPSM extends Core's Building without copying its physical
schema. Studio replacement is outside this implementation.

## Construction and physical data

The shared graph is `Material → Layer → Component → Element → ConstructionSet`.
An Archetype composes optional constructions, operating profiles, system templates
and envelope assumptions with classification and sources. `Catalogue.get()` and
`for_year()` return the same `Archetype` type used for custom authoring. Layers
preserve parallel fractions and constituent thicknesses; components preserve
explicit order. Immutable `with_changes()` edits isolate shared definitions.
A Building owns independent assignments.

The [archetype authoring guide](archetype-authoring.md) describes complete format-4
exchange, older saved-format readers and application. Data selects definitions;
Core converts operating profiles, expands schedules and commits validated physical
assignments atomically. EPSM applies the composition and retains its report.
Construction loading does not require a successful calibration target match;
`Catalogue.assess()` exposes that separate reference assessment.

Data's Element is a construction recipe. Core's BuildingElement is an actual
physical wall, roof, floor or window with geometry and an assignment. Material
inventory traverses those physical elements. It does not count thermal zones as
physical material. Window area and equipment counts can be known while mass is
unknown. Thermal equivalents never replace the physical inventory.

Physical snapshots are independent of weather and evaluation services. Core Weather
infers the simulation year from supported AMY headers and retains supplied
weather provenance and generation receipts with evaluations. Core
serializes renovation lineage separately; EPSM's portable Building envelope
retains both the physical state and lineage, assessment settings and source
evidence. Portable DB records omit the live database connection and credentials.

## Current catalogue

The active catalogue stores resolved current values and complete recipes. It does
not keep a runtime chain of prior catalogue releases and overrides. Source
identifiers and derivation notes remain; study-specific validation artifacts are
preserved with Studies. Git history remains intact.

SE.01–SE.05 keep their periods. SE.06 covers **2006–2021 inclusive**. SE.07 covers
**2022 onward**, initialized from independent copies of all SE.06 Advanced
configurations and recipes. SE.07 has no renovation states; an explicit
Existing/Standard/Advanced request is rejected. Copying was a migration check,
not a permanent equality constraint. These copied assumptions are not new
measurement evidence for post-2021 buildings.

## Working with a Building

```python
from epsm import Building

building = Building(preset="illustrative-reference")  # Explicit teaching inputs.
blank = Building.empty()
inventory = building.quantities().by_material()
readiness = building.readiness(engine="energyplus")

```

With an inspected EPW and EnergyPlus installed:

```python
from epsm import Building
from epsm_core import Weather

building = Building(preset="illustrative-reference")
weather = Weather.from_epw("weather.epw")
result = building.simulate(engine="energyplus", weather=weather)
print(result.energy.scalars)
print(result.lca.status, result.lca.requirements)
print(building.results.latest)
```

The example requires an EPW and EnergyPlus installation. `engine="epsm_rc"` uses
the reduced-order adapter and requires explicit energy settings:

```python
from epsm_rc import RCSettings

rc = RCSettings.from_policy(
    "epsm_rc_5r1c_v1",
    airflow_policy="sensible_only_unlimited_supply",
    ground_policy="conductance_multiplier",
)
# Requires the Building and Weather above.
result = building.simulate(engine="epsm_rc", weather=weather, settings=rc)
```

These settings explicitly omit latent recovery and supply-temperature limits and
approximate ground transfer. They are energy-model assumptions, separate from
LCA assessment settings. `Building.from_footprint(...)` and
`Building.from_record(record, ...)` author known inputs and expose missing ones.
The named reference preset is illustrative, not a measured or calibrated building.
`Building()` and `Building.empty()` both start empty.

`building.results` is always a collection. Each evaluation freezes its inputs,
retains weather and settings, and contains energy, LCA, quantities and diagnostics.
Editing the Building preserves earlier results. `for_current_state(building)`
filters matching evaluations. Energy and LCA cache identities are separate.

## Apply a reusable archetype

```python
from epsm import Building
from epsm_core import Footprint
from epsm_data import Catalogue

building = Building.from_footprint(
    Footprint.rectangle(12, 8), storeys=2, storey_height_m=2.8
)
geometry = building.geometry
archetype = Catalogue.load().for_year("multi_family", 1970)
report = building.apply_archetype(archetype, calendar={"calendar_year": 2023})
assert building.geometry == geometry
assert Building.from_dict(building.to_dict()).archetype_applications
print(report.archetype_id, report.requirements)
```

This intentionally partial example supplies no installed HVAC, site ground or
verified Atemp. The report exposes those requirements. `replace` updates supplied
roles and sections; omitted sections stay unchanged. `fill_missing` fills only
unassigned elements and absent choices. Invalid supplied values leave the Building
unchanged. Existing opening placement, window ratios and historical evaluations
remain intact. A geometry policy alone does not establish an Atemp reference.

## Renovation and assessment

`child = baseline.renovate(*measures)` applies one bundle transactionally. The
parent stays unchanged. The child retains its parent and path and begins with no
results. Bundles select actual physical elements; component replacements preserve
unaffected occurrences. Like-for-like replacement records removal and installation.
There are no required dates or predefined stage slots.

Assessment settings explicitly choose the reference period, energy boundary,
baseline treatment, modules and sourced factors. Missing factors or quantities
produce incomplete totals. Assessment failure preserves successful energy.
Operational impact uses the reached building over the chosen period; ancestor
buildings receive no inferred operating years. Installed and removed occurrences
are counted along the path, without repeatedly counting retained inventory.

The first common energy objective is **space heating plus ventilation fans**.
Both engines distinguish demand from carrier input. DHW and cooling remain
separate outputs; their delivered-energy boundary is not silently invented.
Supported LCA modules cover declared installation/removal factors and operational
B6. Future replacements and end-of-period demolition need explicit further
methods. A result is not automatically a complete standardized whole-building LCA.

## Workflows and preservation

Workflows provides parametric designs, sensitivity analysis and bounded renovation
tree search. Intermediate alternatives remain candidates; dominated prefixes are
still explored. Incomplete carbon or energy excludes a candidate from the feasible
Pareto set. Search checkpoints retain results and validate configuration identity.

Prepared JSON cases, weather assets and result artifacts support local execution
and SSH/rsync/Slurm staging on Vera. Transport and resume have offline tests; a
live Vera job is a separate deployment verification. Workers verify the observed
package, handler and selected built-in EPSM engine identity before execution and
resume, retaining the runtime hash per attempt. Custom handlers must identify
external engines in their declared environment.

Studies retains generic `PaperStudy` protocol setup and persistence. Outdated named
studies, old fixed campaigns and their specific scripts are archived under
`archive/2026-10-14/` in their owning repositories. The previous Studies preservation
snapshot and Data transfer remain unchanged. Historical study imports are retired;
there is no obligation to repair, reproduce or port those studies. See the
[study archive decision](study-archive-policy.md) for the scope and locations.

## Verification and present limits

The implementation checks graph roundtrips, isolated assignment, physical quantity
identity, targeted and like-for-like changes, lineage serialization, independent
energy/LCA caching, missing-factor handling, catalogue boundaries and resumability.
Real local EnergyPlus and RC runs exercise the public Building interface.

The new physical authoring bridge currently supports detached flat-roof geometry
and explicitly supported basement cases. Existing complex Core geometry remains
available through the legacy API; unsupported new-model cases report limitations.
The RC adapter has one conditioned thermal domain and rejects unsupported explicit
shading and boundary configurations. These limits are distinct from scientific
prediction accuracy, which requires its own measured-data study.

Private cross-repository CI requires authenticated dependency access. A local
passing test run is not a claim that hosted CI or a Vera job has run. Intermediate
commits preserve independently reviewable changes; stable branches are not
silently promoted during the development refactor.
