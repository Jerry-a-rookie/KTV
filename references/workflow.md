# Industrial knowledge discovery workflow

## One-input, complete-delivery contract

Treat a request as one complete research job. Internally conduct as many targeted searches and source-following steps as needed to cover the actual equipment and signals; do not stop after finding a handful of examples or require the user to request another round. Deliver every distinct source-supported result found in this job, including dataset-specific facts and applicable industrial background, each with operating context and exact source location. A run cannot guarantee that all possible knowledge has been found: report search scope, coverage and any remaining evidence gaps. A lack of direct access is a gap, not permission to invent details.

Construct the bank independently by default. If a previous bank is provided as a baseline, record its identity and compare coverage, overlap and additions, but produce the full new bank rather than a delta-only list. Do not copy old entries by default. If the user explicitly requests retention or merging, carry forward entries with their original provenance and verification status and separately identify new material. Expose unresolved or inaccessible claims in pending candidates; do not suppress them or present them as verified.

The readable `knowledge_report.md` must contain the full text of every source-checked entry, grouped by equipment and theme, and a source reference and relevance/condition for each. Include counts for verified, pending, rejected and unique sources; present coverage map, high-value evidence gaps and input assumptions. Provide machine-readable `knowledge_verified.jsonl` and `knowledge_candidates.jsonl` with stable unique IDs. Treat this as one deliverable; optional embedding or future research is a separate action only when requested.

## Profile and explore

Inspect training data, documentation, loaders and transformations. Report source and shape, equipment and components, measured channels and units, operating regimes, sampling and windowing, transformations, representation, and provenance. Distinguish documentation, code, observations and user descriptions. Trace raw channels to actual arrays where possible. Inspect the model interface and knowledge integration when available.

Explore a bounded, reproducible training sample. Select analyses appropriate to the signal: completeness, channel distributions and variation, local trends, impulses, periodic or frequency structure when sampling supports it, channel relationships and known-condition differences. Record sampling scheme, seed, sample count, grouping and coverage; represent rare conditions where identifiable. Distinguish window statistics from equipment-level trends, and raw values from normalized values. Observations guide research questions, not automatic diagnosis. Do not inspect test labels, future endpoints or use test-derived fitting or test outcomes for knowledge selection.

## Research actual operating conditions

Build an equipment-specific coverage matrix: system and components; working principle and measurement; actual speed, load, environment, controls, lubrication or duty cycles as relevant; degradation mechanisms; signal responses and competing causes; time scales; industrial monitoring and maintenance; representation effects. State relevant, unknown and uncovered topics. For unknown equipment, derive categories from its operation.

Search iteratively using equipment synonyms, components, actual measurements, operating regimes, failures, observable responses and industrial application terms. Search data providers, manufacturer guidance, industrial field studies, engineering handbooks and standards, original experiments and reviews. Follow useful references. Prioritize evidence from similar equipment and conditions; distinguish industrial field, laboratory and simulation evidence. Record queries, dates, titles, URLs, exact sections or pages, evidence and access. Read the source itself; snippets are leads only. Record conflicts and gaps, and seek alternatives when sources are inaccessible.

## Synthesize and select

Write clear self-contained English engineering statements. Include essential conditions in knowledge_text because the encoder does not encode metadata. Link sources to individual claims, and describe operating conditions, relevant inputs, time scale and representation where known. Retain useful industrial background without a direct channel match. Separate dataset facts, industrial mechanisms, signal observations and testable hypotheses. User descriptions inform research but are not independent source verification.

Assess industrial relevance, similarity of operating conditions, connection to actual inputs and transformations, evidence and contribution beyond existing entries. Record a short rationale instead of a mechanical threshold. Merge duplicates, preserve complementary perspectives and identify gaps. Favor substantive engineering explanations alongside useful variable definitions. Record hypotheses with practical validation ideas; do not encode them as verified facts.

## Outputs

Write all artifacts in English: dataset/model profile, exploration summary, coverage map, search log, evidence library, full readable knowledge report, all candidates and complete verified-only JSONL, hypotheses and gaps. Each selected row has a unique ID, dataset, category, English knowledge_text, source evidence, conditions and verification status. Verified means direct source review, not expert certification. Use pending for unsupported or inaccessible claims and rejected for contradicted claims. The existing encoder requires source title, URL, location and evidence, one dataset per file, and verified entries only. Version outputs, preserve existing experiments, and freeze knowledge before formal testing. Report validation only when actually performed.
