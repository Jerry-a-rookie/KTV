# C-MAPSS engineering knowledge for KTV

These 41 entries follow the row order of the knowledge query heatmap. The three digits in each ID match the figure. Only the first paragraph under each entry was encoded. To reconstruct the embedding order, sort by ID.

The context and source notes follow the compiled knowledge bank. The experiment used the expanded knowledge set (seed 10001).

| Topic | Heatmap rows | Entries |
|---|---:|---:|
| Equipment & Function | 1–19 | 19 |
| Operating Conditions | 20–22 | 3 |
| Failure Mechanisms | 23–29 | 7 |
| Signal Responses | 30–33 | 4 |
| Confounding Factors | 34–36 | 3 |
| Monitoring Practices | 37–39 | 3 |
| Maintenance Context | 40–41 | 2 |

## Equipment & Function

### ENG_001 — T24 · LPC outlet temperature

In the documented C-MAPSS sensor list, T24 denotes total temperature at the low-pressure compressor outlet; its correspondence to s_2 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_002 — T30 · HPC outlet temperature

In the documented C-MAPSS sensor list, T30 denotes total temperature at the high-pressure compressor outlet; its correspondence to s_3 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_003 — T50 · LPT outlet temperature

In the documented C-MAPSS sensor list, T50 denotes total temperature at the low-pressure turbine outlet; its correspondence to s_4 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_004 — P30 · HPC outlet pressure

In the documented C-MAPSS sensor list, P30 denotes total pressure at the high-pressure compressor outlet; its correspondence to s_7 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_005 — Nf · Fan speed

In the documented C-MAPSS sensor list, Nf denotes physical fan speed; its correspondence to s_8 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_006 — Nc · Core speed

In the documented C-MAPSS sensor list, Nc denotes physical core speed; its correspondence to s_9 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_007 — Ps30 · HPC static pressure

In the documented C-MAPSS sensor list, Ps30 denotes static pressure at the high-pressure compressor outlet; its correspondence to s_11 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_008 — Fuel flow / static pressure

In the documented C-MAPSS sensor list, phi denotes fuel flow divided by high-pressure compressor outlet static pressure; its correspondence to s_12 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_009 — NRf · Corrected fan speed

In the documented C-MAPSS sensor list, NRf denotes corrected fan speed; its correspondence to s_13 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_010 — NRc · Corrected core speed

In the documented C-MAPSS sensor list, NRc denotes corrected core speed; its correspondence to s_14 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_011 — Bypass ratio

In the documented C-MAPSS sensor list, BPR denotes bypass ratio; its correspondence to s_15 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_012 — Bleed enthalpy

In the documented C-MAPSS sensor list, htBleed denotes bleed enthalpy; its correspondence to s_17 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_013 — W31 · HPT coolant bleed

In the documented C-MAPSS sensor list, W31 denotes high-pressure turbine coolant bleed; its correspondence to s_20 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_014 — W32 · LPT coolant bleed

In the documented C-MAPSS sensor list, W32 denotes low-pressure turbine coolant bleed; its correspondence to s_21 in the supplied arrays depends on their generation provenance.

*Context:* Simulation sensor definition; input column mapping conditional on generator provenance.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces); PEFT-MuTS, `datasets/cmapss.py` (DEFAULT_SENSORS and generate_window_sample).

### ENG_030 — Power management

The C-MAPSS engine model includes a power-management controller that translates a throttle resolver angle command into fan-speed control.

*Context:* Simulation documentation.

*Sources:* [NASA C-MAPSS user guide](<https://ntrs.nasa.gov/api/citations/20070034949/downloads/20070034949.pdf>) (Section 1.1 and fan-speed controller design steps).

### ENG_031 — Engine operating limits

C-MAPSS limits engine operation when core speed, engine pressure ratio, or high-pressure turbine exit temperature approaches its upper design limit.

*Context:* Simulation documentation.

*Sources:* [NASA C-MAPSS user guide](<https://ntrs.nasa.gov/api/citations/20070034949/downloads/20070034949.pdf>) (Section 1.1 and fan-speed controller design steps).

### ENG_032 — HPC pressure floor

The C-MAPSS controller also maintains a lower limit on static pressure at the high-pressure compressor outlet.

*Context:* Simulation documentation.

*Sources:* [NASA C-MAPSS user guide](<https://ntrs.nasa.gov/api/citations/20070034949/downloads/20070034949.pdf>) (Section 1.1 and fan-speed controller design steps).

### ENG_034 — Fan speed control

The original C-MAPSS fan-speed controller design uses percent corrected fan speed and fan-inlet pressure when scheduling controller gains across operating points.

*Context:* Simulation documentation.

*Sources:* [NASA C-MAPSS user guide](<https://ntrs.nasa.gov/api/citations/20070034949/downloads/20070034949.pdf>) (Section 1.1 and fan-speed controller design steps).

### ENG_041 — Turbine case cooling

Some large commercial turbofans use fan bypass air to cool the turbine case during cruise. Case contraction reduces blade tip clearance, while the thermal response limits how quickly the system can act during transients.

*Context:* Aircraft engine engineering.

*Sources:* [NASA Turbine Science and Technology](<https://ntrs.nasa.gov/api/citations/20070005016/downloads/20070005016.pdf#page=59>) (Page 59, case clearance control).

## Operating Conditions

### ENG_022 — FD002 fault conditions

The FD002 subset covers six operating conditions and includes high-pressure compressor degradation as its documented fault mode.

*Context:* Dataset documentation.

*Sources:* [NASA C-MAPSS data catalog](<https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data>) (FD002 and FD004 entries).

### ENG_023 — FD004 fault conditions

The FD004 subset also covers six operating conditions, with high-pressure compressor degradation and fan degradation listed as its two fault modes.

*Context:* Dataset documentation.

*Sources:* [NASA C-MAPSS data catalog](<https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data>) (FD002 and FD004 entries).

### ENG_024 — Simulated flight conditions

The PHM08 challenge generated six flight conditions by varying altitude, Mach number, and throttle resolver angle.

*Context:* Simulation.

*Sources:* [NASA PHM08 damage propagation](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (Abstract, Figures 6–8 and Section VI).

## Failure Mechanisms

### ENG_015 — HPC degradation model

In the PHM08 challenge simulation, high-pressure compressor degradation was represented using compressor flow and efficiency modifiers.

*Context:* Specific PHM08 simulation, not a fault label for an individual window.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces).

### ENG_018 — LPT fault simulation

In a separate C-MAPSS diagnostic simulation, an LPT fault was represented by lower turbine efficiency and higher flow capacity.

*Context:* Study-specific simulation; do not assign this fault to every FD004 sample.

*Sources:* [NASA gas path diagnostic metric](<https://ntrs.nasa.gov/api/citations/20110014208/downloads/20110014208.pdf>) (PDF page 10, gas-path diagnostic problem).

### ENG_021 — Compressor blade roughness

Compressor blade roughness may result from debris ingestion or deposits and has been investigated as a source of gas-turbine performance loss.

*Context:* Numerical compressor study; not evidence of fouling in C-MAPSS.

*Sources:* [Compressor surface roughness study](<https://arxiv.org/abs/2409.07344>) (Abstract).

### ENG_026 — Initial engine health

The PHM08 damage model starts each simulated trajectory from a randomly selected initial deterioration state.

*Context:* Simulation.

*Sources:* [NASA PHM08 damage propagation](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (Abstract, Figures 6–8 and Section VI).

### ENG_027 — Exponential deterioration

After deterioration begins, the PHM08 damage model uses an exponential progression of module flow and efficiency losses, with progression rates selected subject to an upper bound.

*Context:* Simulation.

*Sources:* [NASA PHM08 damage propagation](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (Abstract, Figures 6–8 and Section VI).

### ENG_035 — Particle erosion

Hard particles ingested by an aircraft engine can damage compressor blades, erode their coatings, and degrade seals as the particles pass through the compressor.

*Context:* Engine component experiment.

*Sources:* [Performance deterioration due to blade defects](<https://ntrs.nasa.gov/citations/19950013249>) (Abstract).

### ENG_038 — Blade tip clearance

Blade rubbing and seal erosion can enlarge the gap between a turbine blade tip and its shroud during service.

*Context:* Aircraft engine engineering.

*Sources:* [NASA turbine engine clearance control report](<https://ntrs.nasa.gov/api/citations/20030003697/downloads/20030003697.pdf>) (Introduction, blade tip clearance, and service life discussions).

## Signal Responses

### ENG_016 — Sensor response surfaces

The PHM08 simulator generated sensor response surfaces as functions of module flow and efficiency changes.

*Context:* Simulation-level relation, rather than a fixed measured trend.

*Sources:* [NASA PHM08 Damage Propagation Modeling](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (PDF page 3, Tables 1–2 and response surfaces).

### ENG_029 — Flow and efficiency losses

Different combinations of compressor flow loss and efficiency loss can bring different operating margins to their limits first, allowing the limiting margin to vary across simulated degradation trajectories.

*Context:* Simulation.

*Sources:* [NASA PHM08 damage propagation](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (Abstract, Figures 6–8 and Section VI).

### ENG_036 — T700 sand ingestion

Sand-ingestion tests on a T700 turboshaft engine provided test-stand data for estimating compressor efficiency loss associated with erosion and declining power capability.

*Context:* Engine test and monitoring demonstration.

*Sources:* [NASA T700 compressor erosion monitoring](<https://ntrs.nasa.gov/citations/20070028828>) (Abstract).

### ENG_039 — HPT clearance effects

As high-pressure turbine tip clearance increases, a turbofan can require a higher operating temperature to produce the same thrust, reducing its exhaust gas temperature margin.

*Context:* Aircraft engine engineering.

*Sources:* [NASA turbine engine clearance control report](<https://ntrs.nasa.gov/api/citations/20030003697/downloads/20030003697.pdf>) (Introduction, blade tip clearance, and service life discussions).

## Confounding Factors

### ENG_020 — Seeded fault detection

The tested aircraft engine diagnostic approach identified seeded faults in steady operation but made some fault misclassifications during transients.

*Context:* One test system; no evidence that a given input window is transient.

*Sources:* [NASA aircraft engine test results](<https://ntrs.nasa.gov/citations/20150000899>) (Abstract).

### ENG_025 — Throttle and stall margin

In the PHM08 simulation, changing throttle resolver angle changes the stall margins of the fan, low-pressure compressor, and high-pressure compressor, as well as the exhaust gas temperature.

*Context:* Simulation.

*Sources:* [NASA PHM08 damage propagation](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (Abstract, Figures 6–8 and Section VI).

### ENG_033 — Core acceleration limits

Core-speed acceleration and deceleration limiters constrain how quickly the C-MAPSS engine responds to changes in commanded power.

*Context:* Simulation documentation.

*Sources:* [NASA C-MAPSS user guide](<https://ntrs.nasa.gov/api/citations/20070034949/downloads/20070034949.pdf>) (Section 1.1 and fan-speed controller design steps).

## Monitoring Practices

### ENG_017 — Operating-point correction

In one C-MAPSS diagnostic study, measured engine snapshots were corrected for operating condition and compared with nominal model predictions.

*Context:* Separate simulation study; operating settings are not separate inputs here.

*Sources:* [NASA gas path diagnostic metric](<https://ntrs.nasa.gov/api/citations/20110014208/downloads/20110014208.pdf>) (PDF page 10, gas-path diagnostic problem).

### ENG_019 — Sensor residuals

An aircraft turbofan test used differences between sensor measurements and model predictions for gas-path fault detection and isolation.

*Context:* Aircraft test; the current model does not explicitly calculate these residuals.

*Sources:* [NASA aircraft engine test results](<https://ntrs.nasa.gov/citations/20150000899>) (Abstract).

### ENG_037 — Kalman filter monitoring

In a T700 helicopter-engine monitoring demonstration, a Kalman filter used existing engine sensor measurements to track compressor efficiency online.

*Context:* Engine test and monitoring demonstration.

*Sources:* [NASA T700 compressor erosion monitoring](<https://ntrs.nasa.gov/citations/20070028828>) (Abstract).

## Maintenance Context

### ENG_028 — Engine health criterion

The PHM08 run-to-failure simulator defines engine health using the smallest remaining margin among the fan, compressor, and exhaust-temperature limits. The simulation reaches its failure criterion when this minimum margin falls to zero.

*Context:* Simulation.

*Sources:* [NASA PHM08 damage propagation](<https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf>) (Abstract, Figures 6–8 and Section VI).

### ENG_040 — Engine maintenance trigger

Aircraft engine maintenance can be triggered when the engine reaches its certified exhaust gas temperature limit. The remaining temperature margin therefore provides a measure of usable service capability.

*Context:* Aircraft engine engineering.

*Sources:* [NASA turbine engine clearance control report](<https://ntrs.nasa.gov/api/citations/20030003697/downloads/20030003697.pdf>) (Introduction, blade tip clearance, and service life discussions).
