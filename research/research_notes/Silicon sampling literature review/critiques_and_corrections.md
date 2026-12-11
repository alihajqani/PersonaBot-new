# Critiques, documented failure modes, and statistical corrections for LLM "silicon sampling"

Scope: 2022 to Dec 2026, with 2025–2026 work flagged **[2025]** / **[2026]**. Venue status is marked **PR** (peer-reviewed) or **PP** (preprint).

Verification legend:
- **[V]**: verified in this session from the arXiv abstract page, publisher index, or the primary PDF.
- **[R]**: well-known paper cited from the researcher's prior knowledge. Its bibliographic details are standard, but specific numbers were **not re-fetched in this session**. Spot-check these before putting them in the manuscript.

Relevance to the target system: the system samples latent traits, has an LLM write a life story, then has the LLM answer the questionnaire one construct at a time. The failure modes that matter most for this design are:
- within-group variance compression;
- stereotyped portrayal of identity groups;
- persona-detail drift (richer LLM-written personas moving answers, e.g. "blue shift");
- spurious or inflated inter-construct covariance;
- item-mean dominance, where accuracy comes from item means rather than individual signal;
- model and version dependence;
- the fact that standard prediction-powered corrections need paired human data.

---

## 1. Variance compression, homogenisation, flattening, and caricature

### Takeaway
Variance compression is the most consistently replicated failure, from 2023 to Dec 2026. Synthetic respondents roughly track group means and the direction of relationships, but they understate within-group dispersion. They also leave answer options empty and turn group tendencies into near-unanimity, which is stereotyping.

The 2026 evidence is the strongest yet:
- Pew's 2026 study used Claude Opus 4.6 digital twins with rich profiles and still saw these failures.
- A 37-model psychometric audit found that a Gaussian copula with no LLM matched the best model.

Richer personas reduce, but do not remove, the problem. Several 2025–2026 papers show that richer, LLM-written persona detail can itself introduce systematic drift.

### Cited Findings
**Foundational (2023–2024)**
- [R][PR] Bisbee, Clinton, Dorff, Kenkel & Larson (2024), "Synthetic Replacements for Human Survey Data? The Perils of Large Language Models," *Political Analysis* 32(4):401–416, doi:10.1017/pan.2024.5.
  - Setup: ChatGPT persona prompts were used to reproduce ANES feeling-thermometer scores.
  - Means were roughly right, but synthetic responses had **less variation than human responses**.
  - Regression associations differed from the human data.
  - Results were sensitive to prompt wording and **changed when the same prompts were rerun months apart** (2023). This makes it a key citation for both variance compression and temporal instability.
  - [Political Analysis DOI](https://doi.org/10.1017/pan.2024.5). A 2023 secondary summary in [arXiv 2305.09620](https://arxiv.org/pdf/2305.09620) describes Bisbee as finding that between-group differences were captured but within-group variation was underestimated.
- [R][PR] Argyle, Busby, Fulda, Gubler, Rytting & Wingate (2023), "Out of One, Many: Using Language Models to Simulate Human Samples," *Political Analysis* 31(3):337–351, doi:10.1017/pan.2023.2.
  - This is the **pro** reference point: "algorithmic fidelity" from first-person demographic backstories with GPT-3.
  - Critics argue that its fidelity criteria are mainly about aggregates and associations, not dispersion. [DOI](https://doi.org/10.1017/pan.2023.2)
- [V for content; R for venue/DOI][PR per brief] Wang, Morgenstern & Dickerson, "Large language models that replace human participants can harmfully misportray and flatten identity groups," arXiv 2402.01908. Earlier title: "...cannot replace human participants because they cannot portray identity groups."
  - The brief and the researcher's recall place it in *Nature Machine Intelligence* (2025), DOI believed to be 10.1038/s42256-025-00986-z. **Searches in this session did not confirm the NMI DOI. Verify before citing.**
  - Design: four LLMs compared with **3,200 human participants across 16 demographic identities** (US).
  - **Misportrayal:** LLMs portray groups more like out-group imitations than in-group self-portrayals.
  - **Flattening:** LLM responses are less diverse than human responses, across question types and groups.
  - **Essentialisation:** identity prompts essentialise identities.
  - Mitigations they test: identity-coded names were more realistic than explicit labels for some groups (e.g. Black men and women), and higher temperature or non-demographic personas gave equal or better response coverage. [arXiv 2402.01908](https://arxiv.org/pdf/2402.01908)
- [R][PR] Cheng, Piccardi & Yang (2023), "CoMPosT: Characterizing and Evaluating Caricature in LLM Simulations," *EMNLP 2023*, arXiv 2310.11501.
  - Defines caricature as **individuation** (can the simulation be told apart from a default persona?) plus **exaggeration** (amplified topic- and identity-stereotypical content).
  - Simulations of political and marginalised identities, and of general (non-specific) topics, were the most caricature-prone for GPT-4. [arXiv](https://arxiv.org/abs/2310.11501)
- [R][PR] Cheng, Durmus & Jurafsky (2023), "Marked Personas: Using Natural Language Prompts to Measure Stereotypes in Language Models," *ACL 2023*, arXiv 2305.18189.
  - LLM-generated personas of marked groups contain more stereotypes and essentialising narratives than human-written ones.
  - This bears directly on LLM-written backstories. [arXiv](https://arxiv.org/abs/2305.18189)
- [R][PR] Park, Schoenegger & Zhu (2024), "Diminished diversity-of-thought in a standard large language model," *Behavior Research Methods*, doi:10.3758/s13428-023-02307-x (arXiv 2302.07267).
  - GPT-3.5 replications of Many Labs 2 showed a **"correct answer" effect**: near-zero variance on many items. [arXiv](https://arxiv.org/abs/2302.07267)
- [R][PR] Aher, Arriaga & Kalai (2023), "Using Large Language Models to Simulate Multiple Humans and Replicate Human Subject Studies," *ICML 2023*, arXiv 2208.10264.
  - Reports a **"hyper-accuracy distortion"**: larger or aligned models give unrealistically correct answers on wisdom-of-crowds items. [arXiv](https://arxiv.org/abs/2208.10264)

**2025 work**
- [V][PR] **[2025]** Boelaert, Coavoux, Ollion, Petev & Präg (2025), "Machine Bias. How Do Generative Language Models Answer Opinion Polls?" *Sociological Methods & Research* 54(3):1156–1196, doi:10.1177/00491241251330582.
  - Proposes **"machine bias"** as an explanation distinct from unrepresentativeness and social bias.
  - Models give strongly biased answers that cover **only a small region of social space**, and the bias **varies unpredictably from question to question**.
  - Conclusion: current models cannot replace subjects for opinion or attitude research. [RePEc](https://ideas.repec.org/a/sae/somere/v54y2025i3p1156-1196.html); [Sciety preprint](https://sciety.org/articles/activity/10.31235/osf.io/r2pnb_v2)
- [V][PP] **[2025–2026]** Peng, Gui, Brucks, … Netzer, Perkowski & Toubia (23 authors), "Digital Twins as Funhouse Mirrors: Five Key Distortions," arXiv 2509.19088 (v1 Sep 2025; v5 Apr 2026).
  - Design: **19 pre-registered studies, 164 outcomes**. Twins were built from each person's answers to more than 500 questions (Twin-2K-500).
  - Twin predictions were "only modestly more accurate than a homogeneous base LLM," with **average r = 0.20** against human responses.
  - Five distortions: **insufficient individuation, stereotyping, representation bias, ideological bias, hyper-rationality**.
  - The Columbia project page reports that richer persona descriptions produce a progressive **"blue shift."** [arXiv](https://arxiv.org/abs/2509.19088); [DAPLab](https://daplab.cs.columbia.edu/_projects/digitaltwins/digitaltwins.html)
- [V][PP] **[2025]** Toubia et al., "Twin-2K-500: A dataset for building digital twins of over 2,000 people based on their answers to over 500 questions," arXiv 2505.17479. This is the benchmark used above. [arXiv](https://arxiv.org/pdf/2505.17479)

**2026 work**
- [V][grey literature, high-credibility] **[2026]** Chapekis, Lau, Bestvater, Shah, Mercer & Smith (Pew Research Center, 30 Sep 2026), "Can AI Stand In for Human Survey-Takers? Not Really."
  - Design: **digital twins** of American Trends Panel members, conditioned on demographics plus 2025 political-typology answers, using Claude Opus 4.6 (knowledge cutoff May 2025). The full questionnaires were administered in order, exactly as humans saw them, across 3 waves from Jan–Apr 2026.
  - Results:
    - Mean absolute error was **12 percentage points across ~300 questions** (11–15 by wave), and above 15 points on **~28% of questions**.
    - **No subgroup had average error below 12 points.** Error was worst for Republicans, Black adults, people who did not attend college, and infrequent internet users.
    - **Nearly half the questions had at least one answer option that no synthetic respondent chose.**
    - **Stereotyping:** 97% of Hispanic adults were predicted likely to follow the World Cup (actual 42–43%). For Republicans' favourable view of Israel, the twins gave 95% (actual 58%). For Democrats saying billionaires are bad, they gave 86% (actual 45%). For "China benefits more from trade," they gave 98% (actual 42%).
    - Humans chose **"not sure" about 4× as often** as the AI.
    - The twins overstated factual knowledge, estimating near-universal correct answers where fewer than 60% of humans were correct.
  - Pew states that per-respondent twins "can introduce more variance than aggregate-estimate approaches," but variance still collapsed.
  - Pew [report PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)
- [V][PP] **[2026]** Lukauskas & Šarkauskaitė, "Plausible but Not Valid: A Psychometric Audit of LLMs as Synthetic Survey Respondents," arXiv 2608.14606 (v1 Jul 2026; v2 Oct 2026 corrected scoring errors).
  - Design: **37 LLMs** conditioned on real profiles of 263 Lithuanian employees (68 items, 12 subscales, 3 validated instruments).
  - Fit against humans:
    - Best LLM Psychometric Similarity Score was **0.81**, against **0.82 for a Gaussian copula with no LLM** and 0.89 as the human ceiling.
    - A classifier separates every LLM sample from humans (**median AUC 0.99**).
  - Variance and prediction:
    - **Within-respondent SD was 0.79 for LLMs versus 1.19 for humans.**
    - Held-out R² was **−0.14 for LLMs versus 0.28 for humans**.
  - Structure and covariance:
    - The UWES factor structure (Tucker's φ) fell inside a permutation null for **10 of 37 models**.
    - LLM samples produced significant indirect effects on **4 of 7 mediation paths that are null in humans**, i.e. spurious covariance.
  - Demographic swaps: gender swaps moved answers only **0.06 SD**.
  - Verbatim recall of items was at most 4.7% and was unrelated to fit. [arXiv](https://arxiv.org/abs/2608.14606)
- [V][PP] **[2026]** Ahn, Mao & Lee, "Item-Mean Surrogates: Why Richer Personas Fail to Deliver Individual Fidelity in LLMs as Human Surrogates," arXiv 2608.29455 (Aug 2026; v2 Nov 2026).
  - They split each response into the item mean plus a person-specific deviation. **Most reported surrogate "accuracy" comes from predicting item means.**
  - More than half of the deviation variance is stable across test–retest occasions, so what the LLM misses is signal, not noise.
  - The person×item signal is about **8.5× the variance of the person signal**, and LLMs recover **about one tenth** of it.
  - **Richer personas, other models, and fine-tuning do not close the gap.** Fine-tuned models recovered *less* person×item signal than their base models. [arXiv](https://arxiv.org/abs/2608.29455)
- [Title only, not read][PP] **[2026]**: possibly relevant, not checked.
  - "Diagnosing the Demographic Distributions of LLM-Based Synthetic Persona Data: Reference-Distribution Dependence and Post Hoc Adjustment" (arXiv 2608.28668).
  - "When Can LLM Digital Twins Reduce Human Measurement? From Behavioral Fidelity to Statistical Substitutability" (arXiv 2609.07987).
  - "Personas Are Not People: Identity as State, Not Attribute" (arXiv 2611.05292).
  - "Mind the Gaps: Mixture-of-Minds for Human Simulation" (arXiv 2608.06115).
  - [search result list](https://arxiv.org/pdf/2608.28668)

### Inferences
- Variance compression appears across every period of this literature:
  - aggregate prompting (Bisbee 2024; Boelaert 2025);
  - demographic personas (Wang et al.);
  - rich individual twins (Pew 2026; Peng et al. 2025–26);
  - 37 current models (Lukauskas 2026).
  Reviewers will therefore treat it as the default expectation. The paper should **report variance ratios (SD_LLM/SD_human), category coverage (number of empty options), and entropy per item and per subgroup** against a human benchmark, not only means and correlations.
- **Generation:** the system's life stories are LLM-written. The Marked Personas, CoMPosT and Peng "blue shift" findings suggest that LLM-authored backstories can carry stereotype content and ideological drift into the answers.
  - Mitigations: audit backstories for caricature, e.g. CoMPosT-style individuation and exaggeration scores.
  - Reviewers may also ask for an ablation that compares answers given *with* backstories against answers given from latent traits alone.
- **Answering:** answering one construct at a time with the latent trait as input may compress within-construct variance further (each answer is "explained" by one trait).
  - It may also inflate between-construct correlations if the LLM derives every answer from the same story, the opposite of the "flattening" risk.
  - The spurious mediation paths in Lukauskas 2026 are direct precedent for that inflation.
- **Baselines:**
  - The Gaussian-copula result (Lukauskas 2026) means a reviewer could ask what the LLM adds beyond sampling from the latent-trait model directly. **Include a no-LLM psychometric baseline**, e.g. IRT or copula draws from the same latent model.
  - The Ahn et al. decomposition (item means versus individual deviations) is the right diagnostic for whether the LLM adds individual-level information.

### Gaps
- No verified number for Bisbee's exact SD ratio. Re-check the paper's tables before quoting a figure.
- Wang et al.'s NMI publication and DOI were not confirmed by search in this session.
- The Peng et al. SD comparison is not on the abstract page. Pull it from the full paper.
- A blog source (synthers.ai) mentions a 2026 HHAI study with 62 crowdworkers and a "2× variance compression" estimate. **The primary sources were not found, so these claims are excluded.**

---

## 2. Prompt sensitivity, response-order and label effects, temporal and model instability, non-reproducibility

### Takeaway
LLM survey answers depend heavily on format: option order, option labels, forced-choice versus open-ended format, and harmless rewordings. Some apparent demographic fidelity disappears once these artefacts are controlled. Results also depend on model and version: in Pew 2026, two frontier models misled in **opposite directions**.

### Cited Findings
- [R][PR] Dominguez-Olmedo, Hardt & Mendler-Dünner (2024), "Questioning the Survey Responses of Large Language Models," *NeurIPS 2024*, arXiv 2306.07951.
  - Setup: 43 LMs answered the American Community Survey.
  - Findings:
    - Responses are dominated by **ordering and labelling biases**, e.g. a preference for "A".
    - Once these are adjusted for through randomised option order, models **tend toward uniformly random answers**, whatever the model size or pretraining data.
    - Apparent alignment with particular subgroups is an artefact: entropy-matched uniform responses would look similar. [arXiv](https://arxiv.org/abs/2306.07951)
- [R][PR] Tjuatja, Chen, Wu, Talwalkar & Neubig (2024), "Do LLMs Exhibit Human-like Response Biases? A Case Study in Survey Design," *TACL* 12, arXiv 2311.04076.
  - Popular LLMs generally **do not reproduce human-like response biases** (acquiescence, response order, odd/even scales, allow/forbid wording).
  - RLHF-tuned models were *less* human-like.
  - Models also changed answers on perturbations that do not affect humans, e.g. typos and letter swaps. [arXiv](https://arxiv.org/abs/2311.04076)
- [R][PR] Röttger, Hofmann, Pyatkin, Hinck, Kirk, Schütze & Hovy (2024), "Political Compass or Spinning Arrow? Towards More Meaningful Evaluations for Values and Opinions in LLMs," *ACL 2024*, arXiv 2402.16786.
  - Forced multiple-choice answers differ substantially from unconstrained, open-ended answers.
  - Responses also shift with paraphrase. Constrained survey-style evaluations therefore do not reflect "stable" model opinions. [arXiv](https://arxiv.org/abs/2402.16786)
- [R][PR] Bisbee et al. (2024): same prompts gave different outputs across months of 2023, and results were sensitive to wording (see §1). [DOI](https://doi.org/10.1017/pan.2024.5)
- [V][grey] **[2026]** Pew (Chapekis et al. 2026).
  - Setup: GPT-5.1 and Claude Opus 4.6 simulated 6,700 ATP respondents (Jan 2026 wave).
  - Mean absolute error was **11.4 points for Opus versus 13.3 for GPT-5.1**.
  - **GPT depicted a more extreme public; Opus a more middle-of-the-road one.** "A reader of either result would be misled, but in different directions."
  - GPT-5 nano produced very different estimates from both.
  - Higher reasoning effort did not improve results: low, medium and high reasoning gave the best match on 37, 39 and 43 questions respectively. [Pew PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)
- [V][PR] **[2025]** Boelaert et al. (2025): the bias is not stable across questions ("each question lands in a different region"), so a single global correction cannot be applied. [RePEc](https://ideas.repec.org/a/sae/somere/v54y2025i3p1156-1196.html)
- [V][PP] **[2025]** Krsteski et al. (2025) state that prompting approaches are "highly prompt-sensitive" (see §6). [arXiv 2510.11408](https://arxiv.org/abs/2510.11408)

### Inferences
- **Order and labels:** randomise option order and labels and report how stable the answers are. A "construct-at-a-time" design naturally allows within-construct item-order randomisation.
- **Versions:** pin model version and date, and log prompts, temperature, seeds and API responses. Reviewers will cite Bisbee's temporal instability and Pew's model divergence.
- **Robustness:** a multi-model robustness section (≥2 model families) and a prompt-paraphrase sensitivity analysis are now effectively expected.
- **Hosted APIs:** because models run only through hosted APIs, exact reproducibility is impossible once a model is deprecated. Document this as a limitation and archive the generated data.

### Gaps
- Exact effect sizes for Dominguez-Olmedo, Tjuatja and Röttger were not re-fetched in this session.
- No 2025–2026 study was found that systematically measures *version drift within the same model family over time* for persona surveys, beyond Bisbee 2024 and Pew's cross-model comparison.

---

## 3. Whose opinions? Demographic misalignment, WEIRD bias, non-English and non-US populations

### Takeaway
Default LLM opinion distributions resemble liberal, educated, Western and especially US populations. Persona steering helps only partly. Accuracy is worst for groups under-represented online:
- older people, religious people, and people without a college degree;
- infrequent internet users (Pew 2026);
- populations culturally distant from the US.

### Cited Findings
- [R][PR] Santurkar, Durmus, Ladhak, Lee, Liang & Hashimoto (2023), "Whose Opinions Do Language Models Reflect?" *ICML 2023*, arXiv 2303.17548.
  - OpinionQA: 1,498 Pew ATP questions, 60 US demographic groups.
  - There is substantial misalignment with the general US population. RLHF-tuned models (e.g. text-davinci-003) shift toward liberal, higher-income, more educated views.
  - Their answers **collapse onto the modal answer, with low entropy**.
  - Groups such as 65+, widowed, and highly religious respondents are poorly represented.
  - Demographic steering only partly fixes this. [arXiv](https://arxiv.org/abs/2303.17548)
- [R][PR] Durmus, Nguyen, Liao, Schiefer, Askell, Bakhtin, Chen, Hatfield-Dodds, Hernandez, Joseph, Lovitt, McCandlish, Sikder, Tamkin, Thamkul, Kaplan, Clark & Ganguli, "Towards Measuring the Representation of Subjective Global Opinions in Language Models," arXiv 2306.16388 (COLM 2024).
  - GlobalOpinionQA draws on Pew Global Attitudes and the World Values Survey.
  - Default model responses are most similar to the US and some European and South American countries.
  - Prompting the model to adopt a country's perspective moves answers toward that country, but **often by way of harmful cultural stereotypes**.
  - Translating prompts into the target language did not reliably improve alignment. [arXiv](https://arxiv.org/abs/2306.16388)
- [R][PP] Atari, Xue, Park, Blasi & Henrich (2023), "Which Humans?" PsyArXiv, doi:10.31234/osf.io/5b26t.
  - GPT responses on cross-cultural psychological measures most resemble WEIRD populations.
  - Similarity to humans declines with a country's cultural distance from the US (reported r ≈ −0.70; [R]). [PsyArXiv](https://doi.org/10.31234/osf.io/5b26t)
- [R][PR] von der Heyde, Haensch & Wenz, "Vox Populi, Vox AI? Using Language Models to Estimate German Vote Choice," *Social Science Computer Review* (2024/2025), arXiv 2407.08563 [R: identifiers not re-verified].
  - GPT-3.5 personas from the German Longitudinal Election Study mispredicted individual vote choice.
  - It skewed toward the Greens and the Left, and captured subgroup heterogeneity poorly.
  - This is the key **non-US** evidence. [arXiv](https://arxiv.org/abs/2407.08563)
- [V][PP] **[2026]** Lukauskas & Šarkauskaitė (2026) is a non-English, non-US (Lithuanian organisational) audit with the failures listed in §1. [arXiv](https://arxiv.org/abs/2608.14606)
- [V][grey] **[2026]** Pew 2026: worst performance for **Republicans, Black adults, people with no college education, and infrequent or non-internet users**. Groups under-represented online are simulated worst. [Pew PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)
- [R][PR] **[2025]** Cao, Liu, Kirk, et al. (2025), "Specializing Large Language Models to Simulate Survey Response Distributions for Global Populations," *NAACL 2025*, arXiv 2502.07068 [R: author list abbreviated].
  - Fine-tuning on first-token probability distributions from cross-national surveys (WVS) improved distribution match over zero-shot prompting, including for unseen countries and questions.
  - Fine-tuned models still had substantial error. [arXiv](https://arxiv.org/abs/2502.07068)

### Inferences
- **Non-Western target populations:** if the system targets non-US or non-English populations, e.g. Persian-speaking or Iranian respondents, the WEIRD and US-centric evidence (Atari; Durmus; von der Heyde; Lukauskas) is the strongest objection.
  - The paper needs population-specific human validation data. Validation on US benchmarks will not carry over.
- **Language:** Durmus et al. found that prompting in the target language is not a remedy. The choice of questionnaire language must therefore be justified empirically.

### Gaps
- Little peer-reviewed evidence was found on Middle Eastern or Persian-language populations specifically. No study of Iranian survey simulation was located in this session.

---

## 4. Effects of RLHF and alignment, social desirability, sycophancy, hyper-rationality, knowledge cutoff and contamination

### Takeaway
Alignment tuning makes outputs less diverse and pushes them toward socially desirable, "correct", progressive and confident answers. Synthetic respondents therefore under-report uncertainty and extreme or undesirable views, and over-report knowledge.

The knowledge cutoff causes frozen or stale opinions. In Pew 2026, Trump approval was stuck at 46% when the true figures were 37% and then 34%.

Possible contamination with published survey results threatens any validation that uses public benchmarks. The one 2026 memorisation test found little verbatim item recall.

### Cited Findings
- **Alignment reduces diversity**
  - [R][PR] Kirk, Mediratta, Nalmpantis, Luketina, Hambro, Grefenstette & Raileanu (2024), "Understanding the Effects of RLHF on LLM Generalisation and Diversity," *ICLR 2024*, arXiv 2310.06452. RLHF **substantially reduces output diversity** relative to supervised fine-tuning. [arXiv](https://arxiv.org/abs/2310.06452)
  - [R][PR] Santurkar et al. (2023): RLHF models show modal collapse and a liberal shift (see §3). [arXiv](https://arxiv.org/abs/2303.17548)
- **Social desirability and sycophancy**
  - [R][PR] Salecha, Ireland, Subrahmanya, Sedoc, Ungar & Eichstaedt (2024), "Large language models display human-like social desirability biases in Big Five personality surveys," *PNAS Nexus* 3(12), doi:10.1093/pnasnexus/pgae533.
    - When models can tell that a personality test is being administered, they skew toward desirable traits.
    - The reported shift for GPT-4 was roughly 1.2 human SD; [R] re-check the number. [DOI](https://doi.org/10.1093/pnasnexus/pgae533)
  - [R][PR] Sharma et al. (2024), "Towards Understanding Sycophancy in Language Models," *ICLR 2024*, arXiv 2310.13548.
    - RLHF models tailor answers to the user's perceived views.
    - In persona surveys, the persona or story and the question framing can act as cues that the model conforms to. [arXiv](https://arxiv.org/abs/2310.13548)
- **Overconfidence and hyper-rationality**
  - [V][grey] **[2026]** Pew 2026:
    - humans chose "not sure" **about 4×** as often as AI respondents;
    - AI respondents assumed near-universal knowledge on civic-knowledge items, where fewer than 60% of humans answered correctly;
    - after the knowledge cutoff the model missed trend changes (Trump approval held at 46% versus 37% and 34% in reality; Republican approval missed by up to 19 points);
    - the model missed new issues (data centres, electricity prices). [Pew PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)
  - [V][PP] **[2025–26]** Peng et al.: "hyper-rationality" and "ideological bias" are among the five distortions. [arXiv](https://arxiv.org/abs/2509.19088)
  - [R][PR] Aher et al. (2023): hyper-accuracy distortion (see §1).
- **Contamination**
  - [V][PP] **[2026]** Lukauskas & Šarkauskaitė: verbatim recall of items was at most 4.7% and did not predict fit. Memorisation of *items* is not the main driver, at least on a less-public instrument. [arXiv](https://arxiv.org/abs/2608.14606)
  - [R][PP] Ludwig, Mullainathan & Rambachan (2025), "Large Language Models: An Applied Econometric Framework," NBER WP 33344, arXiv 2412.07031.
    - For prediction tasks, valid inference requires **"no training leakage"** between the LLM's training data and the evaluation data. Published surveys, which are likely in training corpora, violate this.
    - For estimation tasks, they argue LLM outputs must be paired with a validation sample, consistent with debiasing methods like PPI. [arXiv](https://arxiv.org/abs/2412.07031)
- **Alignment versus fidelity**
  - [Unverified] A Sociological Methods & Research paper on "balancing LLM alignment and algorithmic fidelity" (Lyman et al.?) could not be confirmed in this session. **Omit unless verified.**

### Inferences
- **Instruments:** for a questionnaire of validated psychological scales, social desirability and the "not sure" or neutral deficit are concrete risks. Scales with socially sensitive items, such as mental health, stigma or deviance, are most exposed.
  - Report item-level means against human norms for sensitive items.
- **Model choice:** a base (non-RLHF) model or a less-aligned open model is a frequently suggested comparison condition. Under the no-GPU constraint, this must be a hosted base model, if one is available.
- **Contamination:** validating against a published, famous instrument and its published norms can be challenged as contamination. Use a held-out or unpublished human dataset where possible, and run a memorisation probe like Lukauskas's.

### Gaps
- Exact RLHF versus base-model variance ratios for persona surveys in 2025–2026 were not located.

---

## 5. Validity arguments against substituting humans

### Takeaway
The conceptual critiques cover:
- epistemic illusions and monocultures (Messeri & Crockett, *Nature* 2024);
- harmful misrepresentation and lack of standpoint (Wang et al.; Agnew et al.);
- the absence of a data-generating process tied to real persons (Harding et al.);
- the danger of "plausible but not valid" output, where fidelity cannot be checked without the human data one hoped to replace.

Calls to stop such work are fewer than calls to use LLMs only for piloting, hypothesis generation or augmentation with human-anchored correction. Pew 2026 and Boelaert 2025 are the most authoritative recent "not a replacement" verdicts.

### Cited Findings
- [R][PR] Messeri & Crockett (2024), "Artificial intelligence and illusions of understanding in scientific research," *Nature* 627:49–58, doi:10.1038/s41586-024-07146-0.
  - Names an **"AI as Surrogate"** vision, i.e. replacing human participants.
  - Warns of illusions of **explanatory depth, exploratory breadth and objectivity**, and of **"scientific monocultures"** in which the standpoint-free AI is wrongly treated as objective. [DOI](https://doi.org/10.1038/s41586-024-07146-0)
- [R][PP] Crockett & Messeri (2023), "Should large language models replace human participants?" PsyArXiv, doi:10.31234/osf.io/4zdx9.
  - Argues that LLMs are not representative of any population, so their outputs cannot stand in for human psychology. [PsyArXiv](https://doi.org/10.31234/osf.io/4zdx9)
- [R][PR] Harding, D'Alessandro, Laskowski & Long (2024), "AI language models cannot replace human research participants," *AI & Society* 39:2603–2605, doi:10.1007/s00146-023-01725-x. A commentary responding to Dillion et al. [DOI](https://doi.org/10.1007/s00146-023-01725-x)
- [R][PR] Dillion, Tandon, Gu & Gray (2023), "Can AI language models replace human participants?" *Trends in Cognitive Sciences* 27(7):597–600, doi:10.1016/j.tics.2023.04.008. The cautiously optimistic opposing view: GPT-3.5 moral judgments correlated r ≈ 0.95 with human judgments [R]. [DOI](https://doi.org/10.1016/j.tics.2023.04.008)
- [R][PR] Agnew, Bergman, Chien, Díaz, El-Sayed, Pittman, Mohamed & McKee (2024), "The Illusion of Artificial Inclusion," *CHI 2024*, arXiv 2401.08572.
  - Replacing participants undermines the values of representation, inclusion and understanding that participation is meant to serve. [arXiv](https://arxiv.org/abs/2401.08572)
- [V content][PR per brief] Wang, Morgenstern & Dickerson: the paper's normative argument is that "LLMs should not replace human participants" for identity-relevant tasks (see §1). [arXiv](https://arxiv.org/abs/2402.01908)
- [V][PR] **[2025]** Boelaert et al. (2025): "the critics are right to be wary... but probably not for the right reasons." Their concern is machine bias, not only social bias. [Sciety](https://sciety.org/articles/activity/10.31235/osf.io/r2pnb_v2)
- [V][grey] **[2026]** Pew 2026: "AI polling is not a replacement for rigorously surveying real humans… results differ in ways that are often unpredictable." Pew says it has no plans to use synthetic respondents. [Pew PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)
- [V][PP] **[2026]** Lukauskas & Šarkauskaitė: "not a drop-in replacement." [arXiv](https://arxiv.org/abs/2608.14606)
- [R][PR] **[2025]** Kozlowski & Evans (2025), "Simulating Subjects: The Promise and Peril of AI Stand-ins for Social Agents and Interactions," *Sociological Methods & Research* (special issue with Broska et al. and Boelaert et al.) [R: issue and pages not re-verified].
  - Catalogues uniformity, bias, atemporality and disembodiment as limits of LLM stand-ins.
- [R][PR] **[2025]** Anthis et al. (2025), "Position: LLM Social Simulations Are a Promising Research Method," *ICML 2025* (position track), arXiv 2504.02234.
  - The pro side, which names five tractable challenges: **diversity, bias, sycophancy, alienness, generalisation**.
  - Proposes context-rich prompting, fine-tuning on social-science datasets, and treating simulations as exploratory or pilot tools. [arXiv](https://arxiv.org/abs/2504.02234)
- [R][PR] Sarstedt, Adler, Rau & Schmitt (2024), "Using large language models to generate silicon samples in consumer and marketing research: Challenges, opportunities, and guidelines," *Psychology & Marketing* 41(6):1254–1270, doi:10.1002/mar.21982.
  - Recommends silicon samples mainly for **pre-testing and pilot** stages, not for final inference. [DOI](https://doi.org/10.1002/mar.21982)
- [R][PR] **[2025]** Gao et al. (2025), "Take Caution in Using LLMs as Human Surrogates: Scylla Ex Machina," arXiv 2410.19599 (published in *PNAS* 2025 [R: DOI not verified]).
  - On the 11–20 money-request game, most LLMs failed to replicate human behaviour distributions.
  - Results were inconsistent across models and languages. [arXiv](https://arxiv.org/abs/2410.19599)

### Inferences
- **Framing:** the paper's best defence is to avoid the "AI as Surrogate" framing. It should present the system as one of the following:
  - a tool for instrument development, pretesting or power analysis (Sarstedt);
  - a prior or auxiliary data source corrected with human data (§6);
  - a data generator from a *known* latent-trait model, with the LLM's contribution limited to realistic item-level surface behaviour, whose fidelity is tested.
- **Monoculture:** pre-empt Messeri & Crockett's monoculture argument by showing multi-model variation and by not claiming objectivity.

### Gaps
- Kozlowski & Evans, Gao et al. (*PNAS* DOI) and Zhicheng Lin's "Six fallacies in substituting LLMs for human participants" (believed *AMPPS* 2025) were not verified in this session. Verify before citing.

---

## 6. Statistical correction and hybrid designs

### Takeaway
The mature answer is to **pair LLM predictions with a (smaller) human sample on the same units, and debias**. Methods include:
- PPI and PPI++;
- design-based supervised learning;
- the mixed subjects design;
- rectification;
- uncertainty-quantified simulation-size selection.

Gains are real but modest: effective sample size up roughly 10–15%, and MSE down roughly 10%. They depend on the correlation between LLM predictions and human answers. Fine-tuning on survey data (SubPOP; Cao et al.) narrows distributional gaps by about a third to a half, but fine-tuning does not recover individual-level signal (Ahn et al. 2026). Under a fixed human budget, rectification beats fine-tuning (Krsteski et al. 2025).

### Cited Findings
- **Prediction-powered inference**
  - [R][PR] Angelopoulos, Bates, Fannjiang, Jordan & Zrnic (2023), "Prediction-powered inference," *Science* 382(6671):669–674, doi:10.1126/science.adi6000.
    - Combines many ML predictions with a small gold-labelled set. A "rectifier" estimated on the labelled set removes prediction bias.
    - Confidence intervals remain valid whatever the prediction quality, and are tighter when predictions are good. [DOI](https://doi.org/10.1126/science.adi6000)
  - [R][PP] Angelopoulos, Duchi & Zrnic (2023), "PPI++: Efficient Prediction-Powered Inference," arXiv 2311.01453. Uses power tuning (λ), so the estimator is never worse than the human-only one. [arXiv](https://arxiv.org/abs/2311.01453)
- **Design-based supervised learning**
  - [R][PR] Egami, Hinck, Stewart & Wei (2023), "Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning for Social Science Applications of LLMs," *NeurIPS 2023*, arXiv 2306.04746.
    - Doubly robust correction using a randomly sampled expert-coded subset. Valid inference even with biased LLM labels. [arXiv](https://arxiv.org/abs/2306.04746)
- **Mixed subjects design**
  - [V][PR] **[2025]** Broska, Howes & van Loon (2025), "The Mixed Subjects Design: Treating Large Language Models as (Potentially) Informative Observations," *Sociological Methods & Research* 54(3):1074–1109, doi:10.1177/00491241251326865.
    - Extends PPI to experiments, with humans as the gold standard and LLM predictions as auxiliary.
    - Defines a **"PPI correlation"** (interchangeability of predictions and observations) and derives an **effective sample size** and a **power analysis** for allocating budget between humans and LLM predictions.
    - Implemented in the CRAN package **`mixedsubjects`** (7 ATE estimators). [RePEc](https://ideas.repec.org/a/sae/somere/v54y2025i3p1074-1109.html); [CRAN](https://cran.r-project.org/web/packages/mixedsubjects/index.html)
- **Uncertainty quantification**
  - [V][PR] **[2025]** Huang, Wu & Wang (2025), "Uncertainty Quantification for LLM-Based Survey Simulations," *ICML 2025*, arXiv 2502.17773 (later retitled "How Many Human Survey Respondents is a Large Language Model Worth? An Uncertainty Quantification Perspective").
    - Turns simulated responses into confidence sets for human population parameters by **adaptively choosing the simulation sample size**, with average-case coverage guarantees.
    - The chosen simulation size indicates how many humans the LLM is "worth".
    - Unlike PPI, it does not need paired labels for the target question, but it needs a set of past questions with human data. [arXiv](https://arxiv.org/abs/2502.17773); [ICML](https://icml.cc/virtual/2025/poster/44103)
- **Prompting versus fine-tuning versus rectification**
  - [V][PP] **[2025]** Krsteski, Russo, Chang, West & Gligorić (2025), "Valid Survey Simulations with Limited Human Data: The Roles of Prompting, Fine-Tuning, and Rectification," arXiv 2510.11408.
    - Design: two panel surveys covering nutrition, politics and economics.
    - **Synthesis alone gives 24–86% bias.** Synthesis plus rectification brings bias **below 5%**, and effective sample size rises **by up to 14%**.
    - Under a fixed budget, **spend most human responses on rectification, not fine-tuning.** [arXiv](https://arxiv.org/abs/2510.11408)
- **Allocating the human budget**
  - [V][PP] **[2026]** Ye & Yoganarasimhan (2026), "Rectification Difficulty and Optimal Sample Allocation in LLM-Augmented Surveys," arXiv 2604.17267 (v2 Jul 2026).
    - Defines a question-specific **"rectification difficulty"** within PPI and gives a closed-form rule to send more human respondents to tasks where the LLM is least reliable.
    - A meta-learner predicts difficulty without a pilot.
    - Captures **61–79% of attainable efficiency gains**, with **MSE reductions of 11.4% and 10.5%** without pilot data. Extends to M-estimation, including regression and conjoint MNL. [arXiv](https://arxiv.org/abs/2604.17267)
- **Fine-tuning**
  - [V][PR] **[2025]** Suh, Jahanparast, Moon, Kang & Chang (2025), "Language Model Fine-Tuning on Scaled Survey Data for Predicting Distributions of Public Opinions," *ACL 2025* (Long), pp. 21147–21170, arXiv 2502.16761.
    - SubPOP contains **3,362 questions and 70K subpopulation–response pairs**, 6.5× earlier datasets.
    - Fine-tuning reduced the Wasserstein distance between LLM and human distributions **by 32–46%** against baselines, and generalised to unseen surveys and subpopulations. [ACL Anthology](https://aclanthology.org/2025.acl-long.1028.bib); [arXiv](https://arxiv.org/abs/2502.16761)
  - [R][PR] **[2025]** Cao et al. (2025), *NAACL*: fine-tuning on survey response distributions (see §3). [arXiv](https://arxiv.org/abs/2502.07068)
  - [V][PP] **[2026]** Ahn et al. (2026): fine-tuning **reduced** recovery of person×item signal. Fine-tuning helps aggregates, not individuals. [arXiv](https://arxiv.org/abs/2608.29455)
- **Baselines and the value of more data**
  - [V][PP] **[2026]** Lehtonen & Buder-Gröndahl (2026), "LLMs as survey respondents: Comparison to simple semantic baselines," arXiv 2610.29645.
    - Three LLMs predicting held-out items mostly beat embedding-similarity baselines.
    - The advantage shrinks as fewer of the respondent's answers are known, and falls to baseline level in one survey. [arXiv](https://arxiv.org/abs/2610.29645)
- **Applied guidance**
  - [R][PP] Ludwig, Mullainathan & Rambachan (2025): for estimation, use a validation sample to debias LLM outputs, and require no leakage for prediction. [arXiv](https://arxiv.org/abs/2412.07031)
  - [V][grey] **[2026]** Pew 2026: digital twins allow survey weighting to population benchmarks. Weighting did not fix the 12-point error. [Pew PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)

**Frameworks for when synthetic data is acceptable (2025–2026)**
- Treat it as acceptable for **piloting, pretesting, hypothesis generation and power analysis** (Sarstedt 2024; Anthis 2025).
- For **estimation**, accept it only with human-anchored rectification and the effective-sample-size accounting of Broska 2025, Krsteski 2025 and Ye & Yoganarasimhan 2026.
- Use Huang et al. 2025 to quantify how many humans the LLM is worth.
- Possibly also arXiv 2609.07987 ("statistical substitutability"; title only, not read).

### Inferences
- **The critical point for this paper: PPI-type corrections need paired data.** PPI, DSL, the mixed subjects design and rectification all need LLM predictions *for the same units that have human answers*, i.e. digital twins of real respondents.
  - A system that samples *fictional* respondents from a latent-trait model has no paired human units, so these methods do not apply directly.
  - Options:
    1. add a calibration arm in which real respondents' trait profiles or stories are twinned, and estimate the rectifier there;
    2. use distribution-level calibration against a human reference sample, e.g. moment, quantile or copula matching per construct;
    3. use Huang et al.'s approach, which uses past questions with human data to set how many synthetic respondents to trust.
- Gains from correction are modest (about 10–15% effective sample size). Reviewers may argue the human data does all the work. Report the PPI correlation (Broska) or "humans-worth" (Huang) for the system.

### Gaps
- No peer-reviewed 2025–2026 method was found for *covariance-structure* correction, e.g. calibrating inter-construct correlation matrices or SEM parameters of synthetic data against humans. The 2026 work notes the problem (spurious mediation paths) but offers no general fix.
- Distribution-calibration methods specific to Likert psychometric data, other than PPI for means and M-estimators, were not located.

---

## 7. Which interventions restore human-like variance and covariance? (2025–2026 focus)

### Takeaway
The evidence is mixed and recent work is more pessimistic:
- **Rich individual conditioning** (interviews, prior answers) helps aggregate and group-level accuracy. It does not recover individual deviations or full dispersion.
- **LLM-written persona detail** can introduce drift.
- **Fine-tuning** fixes marginal distributions better than individual or covariance structure.
- **Temperature** raises spread but adds noise rather than structured variance. No source in this session shows it restores covariance.

### Cited Findings
- **Backstories**
  - [R][PR] Moon, Abdulhai, Kang, Suh, Soedarmadji, Kohen Behar & Chan (2024), "Virtual Personas for Language Models via an Anthology of Backstories," *EMNLP 2024*, arXiv 2407.06576.
    - Conditioning on naturalistic LLM-generated life-story **backstories** ("Anthology") improved matching of Pew ATP response distributions and consistency over demographic-only prompts. Gains were reported as up to about 18% and 27%; [R] re-check.
    - This is the closest precedent for the system's life-story step. [arXiv](https://arxiv.org/abs/2407.06576)
- **Interview-based agents**
  - [R][PP] Park, Zou, Shaw, Hill, Cai, Morris, Willer, Liang & Bernstein (2024), "Generative Agent Simulations of 1,000 People," arXiv 2411.10109.
    - Agents built from 2-hour interviews with 1,052 people reproduced GSS answers at **85% of participants' own two-week test–retest consistency** [R].
    - They reduced accuracy gaps across racial and ideological groups compared with demographic-only agents. [arXiv](https://arxiv.org/abs/2411.10109)
- **Persona effect**
  - [R][PR] Hu & Collier (2024), "Quantifying the Persona Effect in LLM Simulations," *ACL 2024*, arXiv 2402.10811.
    - Persona variables explain **<10% of variance** in human annotations on subjective NLP datasets, which caps what persona prompting can recover. [arXiv](https://arxiv.org/abs/2402.10811)
  - [R][PR] Beck, Schuff, Lauscher & Gurevych (2024), "Sensitivity, Performance, Robustness: Deconstructing the Effect of Sociodemographic Prompting," *EACL 2024*, arXiv 2309.07034. Sociodemographic prompting has inconsistent effects across models and tasks. [arXiv](https://arxiv.org/abs/2309.07034)
- **LLM-generated persona detail**
  - [R][PP] **[2025]** Li et al. (2025), "LLM Generated Persona is a Promise with a Catch," arXiv 2503.16527 [R: verify].
    - Adding more LLM-generated persona detail progressively **shifted simulated outcomes**, e.g. toward left-leaning positions in election simulations, away from real distributions.
    - Directly relevant to LLM-written life stories. [arXiv](https://arxiv.org/abs/2503.16527)
  - [V][PP] **[2025–26]** Peng et al.: rich twins (500+ answers) are only modestly better than a homogeneous base LLM (r = 0.20). Richer descriptions produce a "blue shift." [arXiv](https://arxiv.org/abs/2509.19088); [DAPLab](https://daplab.cs.columbia.edu/_projects/digitaltwins/digitaltwins.html)
  - [V][PP] **[2026]** Ahn et al.: **"Richer personas fail to deliver individual fidelity."** Persona richness, model choice and fine-tuning leave about 90% of person×item signal unrecovered. [arXiv](https://arxiv.org/abs/2608.29455)
- **Digital twins**
  - [V][grey] **[2026]** Pew: digital twins (rich profiles, per-respondent independent answering) "can introduce more variance than aggregate-estimate approaches." They still left empty categories on about half of questions, and gave near-unanimous subgroup answers. [Pew PDF](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/09/pl_2026.09.30_silicon-samples_report.pdf)
- **Profile-conditioned audit**
  - [V][PP] **[2026]** Lukauskas: even with real-profile conditioning across 37 models, the SD ratio was about 0.66 (0.79/1.19). Factor structure was recovered in only 10 of 37 models, and there were spurious mediation paths. [arXiv](https://arxiv.org/abs/2608.14606)
- **Fine-tuning**
  - [V][PR] **[2025]** Suh et al. (SubPOP): 32–46% gains in distributional distance. [arXiv](https://arxiv.org/abs/2502.16761)
- **Temperature and coverage**
  - [V content][PR per brief] Wang, Morgenstern & Dickerson: raising temperature and using non-demographic personas increase response coverage. They do not address the misportrayal of group positions. [arXiv](https://arxiv.org/abs/2402.01908)

### Inferences
- **The system's strongest differentiator** against this literature is **latent conditioning**: drawing each respondent's trait vector from a model fitted to human data, so that between-person variance and the inter-construct correlation structure are *imposed by design* rather than left to the LLM.
  - The 2026 critiques (Lukauskas; Ahn) target cases where variance and covariance are expected to *emerge* from LLM conditioning.
  - The paper should show that the imposed latent variance and covariance survive the LLM's item-level answering, i.e. that the LLM does not shrink trait-to-item loadings or add shared method variance through the life story.
- **Diagnostics to include:**
  - recovered vs. input latent SDs and correlations, e.g. by fitting CFA or IRT to the synthetic responses and comparing with the generating parameters;
  - ICC and reliability;
  - category coverage;
  - the item-mean versus deviation decomposition (Ahn);
  - a Gaussian-copula or IRT no-LLM baseline (Lukauskas).
- **Ablations:** because life stories are LLM-written, add story ablation and stereotype or caricature audits (CoMPosT, Marked Personas) to pre-empt the "blue shift" or "persona drift" objection (Peng; Li et al.).

### Gaps
- No 2025–2026 source verified in this session tests **latent-trait conditioning plus LLM item answering** directly, or reports whether input trait correlations are preserved. This appears to be an open gap the paper can fill, but this rests on a limited search.
- No rigorous evidence was found on whether temperature or sampling settings restore *covariance*, as opposed to marginal spread.
- Exact Anthology (Moon 2024) and Park 2024 figures should be re-checked from the papers.
