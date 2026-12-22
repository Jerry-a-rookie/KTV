# XJTU-SY engineering knowledge for KTV

These 39 entries follow the row order of the knowledge query heatmap. The three digits in each ID match the figure. Only the first paragraph under each entry was encoded. To reconstruct the embedding order, sort by ID.

The context and source notes follow the compiled knowledge bank. The experiment used the expanded knowledge set (seed 10001).

| Topic | Heatmap rows | Entries |
|---|---:|---:|
| Equipment & Function | 1–3 | 3 |
| Operating Conditions | 4–5 | 2 |
| Failure Mechanisms | 6–14 | 9 |
| Signal Responses | 15–24 | 10 |
| Confounding Factors | 25–28 | 4 |
| Monitoring Practices | 29–37 | 9 |
| Maintenance Context | 38–39 | 2 |

## Equipment & Function

### BRG_001 — Test rig and loading

The XJTU-SY accelerated life-test rig uses a motor-driven shaft and a hydraulic system that applies radial force to the test-bearing housing.

*Context:* Dataset test rig.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed, Operating Condition & Sampling Setting, Dataset details).

### BRG_003 — Accelerometer placement

Two accelerometers measure horizontal and vertical vibration of the XJTU-SY bearing housing at perpendicular mounting positions.

*Context:* Original sensor placement; released-array direction mapping unconfirmed.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed, Operating Condition & Sampling Setting, Dataset details).

### BRG_016 — UER204 test bearings

The XJTU-SY accelerated life tests use LDK UER204 bearings, with five bearings assigned to each of the three operating conditions.

*Context:* Dataset documentation.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed and Operating Condition & Sampling Setting).

## Operating Conditions

### BRG_002 — Speed and load settings

The XJTU-SY rig uses three speed and radial-load pairs: 35 Hz and 12 kN, 37.5 Hz and 11 kN, and 40 Hz and 10 kN.

*Context:* Dataset-level conditions, not independent input channels.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed, Operating Condition & Sampling Setting, Dataset details).

### BRG_017 — Speed and load coupling

The XJTU-SY operating conditions pair higher rotational speeds with lower radial loads across the three groups, so differences between groups can reflect both changes.

*Context:* Dataset documentation.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed and Operating Condition & Sampling Setting).

## Failure Mechanisms

### BRG_006 — Contact force changes

Localized rolling-bearing defects can create sudden changes in contact force as rolling elements pass the damaged surface.

*Context:* General bearing mechanism informed by a laboratory and modeling study.

*Sources:* [Rolling bearing localized defects study](<https://link.springer.com/article/10.1007/s11668-022-01466-x>) (Introduction and experimental verification).

### BRG_010 — Excessive load or preload

Bearing damage associated with excessive load or preload can include fatigue and surface spalling.

*Context:* Manufacturer guidance; actual XJTU-SY damage cause is not established.

*Sources:* [Timken bearing damage analysis](<https://www.timken.com/wp-content/uploads/2019/09/Timken-Bearing-Damage-Analysis-Poster_23x52_7352.pdf>) (Page 1, damage modes 1, 3–5).

### BRG_011 — Insufficient lubrication

Insufficient bearing lubrication can be associated with incorrect viscosity, inadequate lubricant flow, or thin lubricant films under high load and low speed.

*Context:* General manufacturer guidance; lubrication is not a current model input.

*Sources:* [Timken bearing damage analysis](<https://www.timken.com/wp-content/uploads/2019/09/Timken-Bearing-Damage-Analysis-Poster_23x52_7352.pdf>) (Page 1, damage modes 1, 3–5).

### BRG_012 — Particle contamination

Solid-particle contamination can dent rolling surfaces and may increase bearing vibration and noise.

*Context:* Manufacturer guidance; contamination is not established in this dataset.

*Sources:* [SKF bearing installation and maintenance guide](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024f02a/pdf_preview_medium/0901d1968024f02a_pdf_preview_medium.pdf>) (PDF page 118, trouble conditions 27–29).

### BRG_013 — Bearing misalignment

Bearing misalignment may result from shaft or housing deflection and can produce localized stress and spalling.

*Context:* General manufacturer guidance; no claim of misalignment in this rig.

*Sources:* [Timken bearing damage analysis](<https://www.timken.com/wp-content/uploads/2019/09/Timken-Bearing-Damage-Analysis-Poster_23x52_7352.pdf>) (Page 1, damage modes 1, 3–5).

### BRG_015 — Failed components

XJTU-SY provider reports diverse failure elements across test bearings, including inner-race wear, cage fracture and outer-race damage.

*Context:* Dataset-level information; not a window-level fault label.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed, Operating Condition & Sampling Setting, Dataset details).

### BRG_036 — Moisture corrosion

Moisture can corrode rolling surfaces, and corrosion pits can become sites where further surface damage develops.

*Context:* Manufacturer guidance.

*Sources:* [Timken Bearing Damage Analysis Reference Guide](<https://engineering.timken.com/wp-content/uploads/2023/08/Timken-Bearing-Damage-Analysis-Reference-Guide.pdf>) (Pages 8 and 19–21).

### BRG_037 — Standstill vibration

External vibration acting on a stationary bearing can cause small relative movements at rolling contacts, producing fretting wear known as false brinelling.

*Context:* Manufacturer guidance.

*Sources:* [Timken Bearing Damage Analysis Reference Guide](<https://engineering.timken.com/wp-content/uploads/2023/08/Timken-Bearing-Damage-Analysis-Reference-Guide.pdf>) (Pages 8 and 19–21).

### BRG_038 — Electrical pitting

Electrical current passing through a bearing can produce arc pits at rolling contacts. Repeated damage can develop into fluting that increases vibration and noise.

*Context:* Manufacturer guidance.

*Sources:* [Timken Bearing Damage Analysis Reference Guide](<https://engineering.timken.com/wp-content/uploads/2023/08/Timken-Bearing-Damage-Analysis-Reference-Guide.pdf>) (Pages 8 and 19–21).

## Signal Responses

### BRG_007 — Impact excitation

Repeated impacts associated with a localized bearing defect can excite bearing resonances; their ideal repetition period depends on defect location.

*Context:* General mechanism; repeated impulses need not be visible in a short window.

*Sources:* [Rolling bearing localized defects study](<https://link.springer.com/article/10.1007/s11668-022-01466-x>) (Introduction and experimental verification).

### BRG_008 — Speed and defect geometry

In the studied bearing system, speed and defect geometry influence vibration response.

*Context:* System-specific laboratory and simulation study; no quantitative transfer assumed.

*Sources:* [Rolling bearing localized defects study](<https://link.springer.com/article/10.1007/s11668-022-01466-x>) (Introduction and experimental verification).

### BRG_019 — Outer race frequency

Ball pass frequency of the outer race, or BPFO, describes how often rolling elements pass a localized defect on the outer raceway.

*Context:* Manufacturer guidance.

*Sources:* [SKF Spectrum Analysis](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024acef/pdf_preview_medium/0901d1968024acef_pdf_preview_medium.pdf>) (Page 18 and sensor orientation in the acquisition checklist).

### BRG_020 — Inner race frequency

Ball pass frequency of the inner race, or BPFI, describes how often rolling elements pass a localized defect on the inner raceway.

*Context:* Manufacturer guidance.

*Sources:* [SKF Spectrum Analysis](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024acef/pdf_preview_medium/0901d1968024acef_pdf_preview_medium.pdf>) (Page 18 and sensor orientation in the acquisition checklist).

### BRG_021 — Ball spin frequency

Ball spin frequency, or BSF, describes the rotation of an individual rolling element. A localized ball defect can produce contact events at twice the spin frequency when it encounters both raceways during one revolution.

*Context:* Manufacturer guidance.

*Sources:* [SKF Spectrum Analysis](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024acef/pdf_preview_medium/0901d1968024acef_pdf_preview_medium.pdf>) (Page 18 and sensor orientation in the acquisition checklist).

### BRG_022 — Cage frequency

Fundamental train frequency, or FTF, represents the rotation rate of the cage that carries and separates the rolling elements.

*Context:* Manufacturer guidance.

*Sources:* [SKF Spectrum Analysis](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024acef/pdf_preview_medium/0901d1968024acef_pdf_preview_medium.pdf>) (Page 18 and sensor orientation in the acquisition checklist).

### BRG_023 — Speed and fault frequencies

For a fixed bearing geometry under ideal rolling, the characteristic defect frequencies scale with shaft speed. The ratios between these frequencies and shaft speed depend on rolling-element count, element diameter, pitch diameter, and contact angle.

*Context:* Manufacturer guidance.

*Sources:* [SKF Spectrum Analysis](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024acef/pdf_preview_medium/0901d1968024acef_pdf_preview_medium.pdf>) (Page 18 and sensor orientation in the acquisition checklist).

### BRG_024 — Impact harmonics

Periodic bearing impacts can produce peaks at integer multiples of a defect frequency, allowing a defect-related pattern to span several harmonics.

*Context:* Manufacturer guidance.

*Sources:* [SKF vibration diagnostics](<https://evolution.skf.com/us/vibrations-help-find-faulty-components-3/>) (Bearing frequencies, harmonics and enveloped acceleration).

### BRG_027 — Weak defect signatures

In controlled roller-bearing experiments, some localized defects produced weak impact signatures because the rollers maintained contact while traversing the damaged region.

*Context:* Laboratory study.

*Sources:* [Roller-bearing defect size and location experiment](<https://pmc.ncbi.nlm.nih.gov/articles/PMC12389936/>) (Sections 5–8 and Figures 19–21).

### BRG_028 — Inner race defect length

In controlled roller-bearing experiments, a longer inner-race defect interrupted roller-raceway contact and produced clear impact responses and inner-race frequency peaks in both horizontal and vertical accelerometer signals.

*Context:* Laboratory study.

*Sources:* [Roller-bearing defect size and location experiment](<https://pmc.ncbi.nlm.nih.gov/articles/PMC12389936/>) (Sections 5–8 and Figures 19–21).

## Confounding Factors

### BRG_009 — Defect impulses

The studied defective bearing exhibited defect-related impulses that were difficult to distinguish in the time waveform in the presence of background noise.

*Context:* Study-specific observation, not a diagnosis of any current window.

*Sources:* [Rolling bearing localized defects study](<https://link.springer.com/article/10.1007/s11668-022-01466-x>) (Introduction and experimental verification).

### BRG_025 — Slip and speed fluctuations

Bearing slip and shaft-speed fluctuations can shift observed spectral peaks away from the frequencies predicted by ideal rolling kinematics.

*Context:* Laboratory study.

*Sources:* [Bearing vibration and cepstrum pre-whitening experiment](<https://pmc.ncbi.nlm.nih.gov/articles/PMC10674700/>) (Characteristic order tolerance for slip and shaft-speed fluctuations).

### BRG_029 — Sensor orientation

The orientation of a vibration sensor affects its response. Horizontal, vertical, and axial measurements can therefore capture different projections of the motion produced by the same machine condition.

*Context:* Manufacturer guidance.

*Sources:* [SKF Spectrum Analysis](<https://cdn.skfmediahub.skf.com/api/public/0901d1968024acef/pdf_preview_medium/0901d1968024acef_pdf_preview_medium.pdf>) (Page 18 and sensor orientation in the acquisition checklist).

### BRG_030 — Rotor imbalance

Rotor imbalance can produce a dominant vibration component at shaft rotation frequency, whereas bearing defect repetition frequencies are governed by bearing kinematics.

*Context:* Manufacturer guidance.

*Sources:* [SKF vibration diagnostics](<https://evolution.skf.com/us/vibrations-help-find-faulty-components-3/>) (Bearing frequencies, harmonics and enveloped acceleration).

## Monitoring Practices

### BRG_004 — Sampling rate and length

Each original XJTU-SY acquisition contains 32768 samples measured at 25.6 kHz, and acquisitions are separated by one minute.

*Context:* Raw data acquisition; processed-array sampling provenance remains unresolved.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed, Operating Condition & Sampling Setting, Dataset details).

### BRG_005 — Channel order

The original XJTU-SY CSV files place horizontal vibration first and vertical vibration second.

*Context:* Raw files; independent reconstruction of supplied arrays is pending.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed, Operating Condition & Sampling Setting, Dataset details).

### BRG_014 — Comparable measurements

Motor-bearing vibration trends are more comparable when measurements are taken consistently at the same locations on the housing.

*Context:* Industrial monitoring practice; single windows do not supply long-term history.

*Sources:* [SKF bearing contamination](<https://evolution.skf.com/us/bearing-contamination/>) (Perform basic monitoring of motor bearings).

### BRG_018 — Record duration and interval

Each original XJTU-SY vibration record captures 1.28 seconds of motion, and successive records start one minute apart. The data therefore describe both vibration within a short acquisition and changes across successive acquisitions.

*Context:* Dataset documentation.

*Sources:* [XJTU-SY dataset provider](<https://biaowang.tech/xjtu-sy-bearing-datasets/>) (Testbed and Operating Condition & Sampling Setting).

### BRG_026 — Envelope analysis

Envelope analysis can recover the repetition rate of weak bearing impacts by demodulating high-frequency acceleration associated with the response to those impacts.

*Context:* Manufacturer guidance.

*Sources:* [SKF vibration diagnostics](<https://evolution.skf.com/us/vibrations-help-find-faulty-components-3/>) (Bearing frequencies, harmonics and enveloped acceleration).

### BRG_031 — Vibration velocity

Industrial vibration monitoring can use velocity to highlight lower-frequency machine motion and enveloped acceleration to reveal weak repetitive bearing signals at higher frequencies.

*Context:* Manufacturer guidance.

*Sources:* [SKF vibration diagnostics](<https://evolution.skf.com/us/vibrations-help-find-faulty-components-3/>) (Bearing frequencies, harmonics and enveloped acceleration).

### BRG_032 — Condition-specific baselines

In wind turbine drivetrain monitoring, condition-specific vibration baselines help distinguish temporary operating stress from sustained changes associated with developing defects.

*Context:* Industrial field case.

*Sources:* [SKF wind turbine monitoring case](<https://evolution.skf.com/improving-wind-turbine-monitoring-accuracy/>) (Indicator rules and Figures 5–6).

### BRG_033 — Repeated threshold crossings

A wind turbine condition-monitoring system can require threshold exceedances in multiple recent readings before issuing an alarm, reducing the influence of isolated vibration spikes.

*Context:* Industrial field case.

*Sources:* [SKF wind turbine monitoring case](<https://evolution.skf.com/improving-wind-turbine-monitoring-accuracy/>) (Indicator rules and Figures 5–6).

### BRG_035 — Remote fleet monitoring

An offshore fleet used remote vibration monitoring of propulsion motors and alternators to detect changes during service between scheduled inspections.

*Context:* Industrial field case.

*Sources:* [Bourbon marine vibration monitoring case](<https://evolution.skf.com/en/remote-vibration-analysis-brings-benefits-to-bourbons-ships/>) (Using vibration analysis to spot common issues).

## Maintenance Context

### BRG_034 — Gearbox bearing case

In a reported wind turbine gearbox case, a high-speed shaft bearing showed recurring increases and decreases in a vibration indicator during defect progression, followed by a marked drop after bearing replacement.

*Context:* Industrial field case.

*Sources:* [SKF wind turbine monitoring case](<https://evolution.skf.com/improving-wind-turbine-monitoring-accuracy/>) (Indicator rules and Figures 5–6).

### BRG_039 — Serviceability criteria

Bearing serviceability depends on application requirements. Small amounts of wear can end the useful service of a precision spindle bearing when they compromise rotational accuracy.

*Context:* Manufacturer guidance.

*Sources:* [Timken Bearing Damage Analysis Reference Guide](<https://engineering.timken.com/wp-content/uploads/2023/08/Timken-Bearing-Damage-Analysis-Reference-Guide.pdf>) (Pages 8 and 19–21).
