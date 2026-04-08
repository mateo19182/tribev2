# MRI Feature Trustworthiness Report

## Purpose

This report evaluates which derived cognitive features are most trustworthy from TRIBE v2 predictions, what each feature represents, and what to implement first.

## Important modeling constraint

TRIBE v2 inference outputs cortical surface predictions (fsaverage5-style cortical vertices).  
Subcortical structures (for example, amygdala) are not directly predicted. Any such feature must be an explicit cortical proxy, not a direct measurement.

## Evidence framework used

Each feature is evaluated on two axes:

1. **Measurement reliability**: how stable/replicable the underlying signal tends to be.
2. **Construct validity**: how specifically that signal supports the target concept.

Interpretation is bounded by reverse-inference limits:

- Poldrack 2006: activation does not uniquely imply a cognitive process.
- Poldrack 2011 (Neuron perspective): base-rate activation and ontology issues strongly limit strong claims.

## Trustworthiness summary


| Feature              | Main cortical ROIs                                                             | Direct vs proxy        | Trust tier     | Why                                                                                        |
| -------------------- | ------------------------------------------------------------------------------ | ---------------------- | -------------- | ------------------------------------------------------------------------------------------ |
| Visual richness      | V1-V4, ventral visual cortex (incl. face/place-selective areas when available) | Direct                 | **High**       | Strong sensory topography + robust naturalistic visual decoding literature                 |
| Auditory engagement  | A1/core auditory cortex, belt/superior temporal auditory fields                | Direct                 | **High**       | Well-supported hierarchical auditory organization and latency gradients                    |
| Language processing  | Left temporal + left inferior frontal language-selective cortex                | Direct (network-level) | **Medium**     | Good evidence for language-selective core, but overlap with domain-general control remains |
| Attentional load     | IPS + FEF (dorsal attention network)                                           | Direct (network-level) | **Medium**     | Strong DAN evidence for top-down attention; less specific to "load" as a single construct  |
| Cognitive complexity | Frontoparietal control network + TPJ                                           | Proxy-leaning          | **Low-Medium** | Highly overlapping with many executive/attentional processes                               |
| Emotional arousal    | Insula + dACC + medial frontal/salience cortex (amygdala unavailable)          | **Proxy only**         | **Low**        | Subcortical target missing; cortical salience signals are broad and weakly specific        |


## What each feature represents

## 1) Visual richness (High)

- **Represents**: richness/complexity of visual scene representation over time.
- **Rationale**: early and ventral visual systems robustly encode naturalistic visual properties; natural movie decoding from visual cortex is strong.
- **Interpretation**: strongest when stimulus is visual/video; weak expectation for audio-only.

## 2) Auditory engagement (High)

- **Represents**: strength of auditory-cortical engagement by sound/speech.
- **Rationale**: human auditory cortex has a core-belt-parabelt organization with progressive representational complexity and latency.
- **Interpretation**: strongest for audio/video with speech/sound; low for silent text-only.

## 3) Language processing (Medium)

- **Represents**: engagement of language-selective cortical network (not just one "Broca" or "Wernicke" spot).
- **Rationale**: modern network framing supports a language-selective core with a domain-general periphery.
- **Interpretation**: should increase for speech/text; avoid over-claiming specific linguistic subcomponents unless separately modeled.

## 4) Attentional load (Medium)

- **Represents**: top-down attentional control demand.
- **Rationale**: IPS/FEF dorsal attention network is consistently implicated in goal-directed attention and top-down biasing.
- **Interpretation**: this is not a pure "load meter"; it co-varies with task goals, salience, and control settings.

## 5) Cognitive complexity (Low-Medium)

- **Represents**: broad executive/integration demand.
- **Rationale**: frontoparietal/MD-like systems track harder tasks, but construct overlap is high.
- **Interpretation**: useful as a coarse "control demand proxy", not a specific complexity ground truth.

## 6) Emotional arousal (Low, proxy only)

- **Represents**: cortical proxy for salience/arousal.
- **Rationale**: your requested amygdala component is not directly available from cortical outputs; insula/dACC can proxy salience-like engagement.
- **Interpretation**: should be labeled clearly as proxy; avoid framing as direct "amygdala arousal".

## Proposed formulas (implementation-ready)

Assume:

- `P[t, v]`: TRIBE prediction at time `t` and cortical vertex `v`
- `R_k`: set of vertices for ROI `k`
- `roiMean(k, t) = mean_{v in R_k}(P[t, v])`
- `z(x_t)`: robust z-score over time per run (median/MAD preferred)

Define each feature at time `t` as weighted normalized ROI means:

- `VisualRichness[t] = z(0.35*V1V2 + 0.25*V3V4 + 0.20*VentralFace + 0.20*VentralPlace)`
- `AuditoryEngagement[t] = z(0.50*A1Core + 0.30*AuditoryBelt + 0.20*PosteriorSTG)`
- `LanguageProcessing[t] = z(0.45*LeftTemporalLang + 0.35*LeftIFGLang + 0.20*pSTS_TPJLang)`
- `AttentionalLoad[t] = z(0.55*IPS + 0.45*FEF)`
- `CognitiveComplexity[t] = z(0.40*dlPFC + 0.35*IPS + 0.25*TPJ)`
- `EmotionalArousalProxy[t] = z(0.45*AnteriorInsula + 0.35*dACC + 0.20*mPFC)`

Recommended output schema per feature:

- `value_time_series`
- `summary_mean`, `summary_peak`
- `confidence_tier` (`high` | `medium` | `low`)
- `proxy_used` (`true`/`false`)
- `caveat`

## ROI atlas/mapping assumptions

- You need a vertex-to-ROI mapping from TRIBE output space (fsaverage5 cortical vertices) to cortical parcels.
- Start with a reproducible cortical parcellation and keep mapping fixed per release.
- If a requested ROI does not exist in atlas space, fail explicitly (no silent fallback).

## What to implement first

### Phase 1 (implement now)

1. `VisualRichness`
2. `AuditoryEngagement`
3. `LanguageProcessing`

Reason: highest signal-to-interpretation ratio for cortical TRIBE outputs.

### Phase 2

1. `AttentionalLoad`
2. `CognitiveComplexity`

Reason: useful but less specific constructs.

### Phase 3 (explicit proxy label required)

1. `EmotionalArousalProxy`

Reason: subcortical target unavailable; proxy only.

## Validation and robustness checks

## Internal consistency

- **Modality sensitivity**:
  - visual > audio for `VisualRichness`
  - audio > text-silent for `AuditoryEngagement`
  - speech/text > non-linguistic audio for `LanguageProcessing`
- **Temporal plausibility**:
  - feature peaks should align with stimulus-relevant segments.

## Robustness

- **Split-half reliability**: compare feature summaries across two halves of the same run.
- **ROI perturbation**: jitter ROI weights (for example +/-10%) and measure rank stability.
- **Across-input repeatability**: same clip/text should produce similar feature profile.

## Reporting safeguards

- Every feature must include confidence tier and caveat text.
- Any proxy feature must include `proxy_used=true`.
- Do not report single-region activation as proof of a mental state.

## Recommended initial implementation subset

Implement only:

- `VisualRichness`
- `AuditoryEngagement`
- `LanguageProcessing`

Then add later phases after basic validation passes.

## Key sources

- TRIBE v2 model/output context:
  - [TRIBE v2 README](https://github.com/facebookresearch/tribev2)
- Reverse inference limitations:
  - [Poldrack 2006 (PMID: 16406760)](https://pubmed.ncbi.nlm.nih.gov/16406760/)
  - [Poldrack 2011 perspective (PMCID: PMC3240863)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3240863/)
- Attention networks (IPS/FEF, DAN/VAN):
  - [Vossel et al., 2014 review (PMCID: PMC4107817)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4107817/)
- Language network framing:
  - [Fedorenko & Thompson-Schill, 2014 (PMCID: PMC4091770)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4091770/)
- Visual naturalistic decoding:
  - [Nishimoto et al., 2011 (PMID: 21945275)](https://pubmed.ncbi.nlm.nih.gov/21945275/)
- Auditory cortical hierarchy:
  - [Nourski et al., 2015 (PMCID: PMC4430832)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4430832/)
- Emotional capture caveats (amygdala/insula interpretation):
  - [Koban et al., 2021 (PMCID: PMC7927307)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7927307/)

