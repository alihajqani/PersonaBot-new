# Empirical validation of LLM synthetic survey respondents (silicon sampling), 2022 to Dec 2026

Status legend: [PR] = peer-reviewed; [PP] = preprint or working paper; [REP] = institutional report. **2025–2026** = recent work, flagged on purpose.
Verification legend: [V] = checked against the primary page in this session; [K] = taken from my prior knowledge of the paper and cited to its DOI or arXiv page, but numbers not re-checked in this session. Re-check every [K] number before it goes into the paper.

## 1. Foundational studies (2022–2024): exact findings and metrics

### Takeaway
The founding papers show that LLMs reproduce the *direction* and *aggregate subgroup patterns* of human opinion and classic experimental effects. Argyle et al. call this "algorithmic fidelity". They tested it mainly on marginals, vote choice and bivariate associations, not on item covariance or latent structure. Park et al. (2024) is the strongest individual-level result, but it relied on 2-hour interviews, not on sampled traits.

### Cited Findings
- **Argyle, Busby, Fulda, Gubler, Rytting & Wingate (2023), "Out of One, Many: Using Language Models to Simulate Human Samples," *Political Analysis* 31(3):337–351, doi:10.1017/pan.2023.2 [PR][K].**
  - Method: GPT-3 was conditioned on first-person demographic "backstories" built from real ANES respondents.
  - The paper defines four "algorithmic fidelity" criteria: (1) Social Science Turing Test, (2) backward continuity, (3) forward continuity, (4) pattern correspondence.
  - Study 1: free-text partisan descriptions were hard for humans to tell apart from human-written ones.
  - Study 2: vote choice was reproduced for the 2012, 2016 and 2020 ANES. Tetrachoric correlations are roughly 0.90–0.94 (number from memory; verify).
  - Study 3: Cramér's V patterns among ANES variables were reproduced.
  - Source: [doi](https://doi.org/10.1017/pan.2023.2). The same criteria are summarised as "GPT-3 conditioned on demographic backstories reproduces aggregate subgroup response patterns" in [Milano & Marocco 2026](https://arxiv.org/html/2611.35882).
- **Aher, Arriaga & Kalai (2023), "Using Large Language Models to Simulate Multiple Humans and Replicate Human Subject Studies," ICML 2023 (PMLR 202), arXiv:2208.10264 [PR][K].**
  - Introduces "Turing Experiments": Ultimatum Game, garden-path sentences, Milgram shock, Wisdom of Crowds.
  - The first three replicated qualitatively.
  - Larger aligned models showed a "hyper-accuracy distortion" on Wisdom-of-Crowds questions, giving unrealistically correct answers. This is an early "too clean" signal.
  - Sources: [arXiv](https://arxiv.org/abs/2208.10264); summarised in [Lukauskas & Šarkauskaitė 2026](https://arxiv.org/html/2608.14606).
- **Horton (2023), "Large Language Models as Simulated Economic Agents: What Can We Learn from Homo Silicus?" NBER WP 31122, arXiv:2301.07543 [PP][K].** GPT-3 agents endowed with preferences qualitatively reproduce classic behavioural-economics results: Charness–Rabin social preferences, Kahneman–Knetsch–Thaler fairness, and status-quo bias. [arXiv](https://arxiv.org/abs/2301.07543)
- **Dillion, Tandon, Gu & Gray (2023), "Can AI language models replace human participants?" *Trends in Cognitive Sciences* 27(7):597–600, doi:10.1016/j.tics.2023.04.008 [PR][K].** GPT-3.5 moral judgments correlated r ≈ 0.95 with mean human judgments across 464 moral scenarios. This is an item-mean correlation, not individual-level or structural validation. [doi](https://doi.org/10.1016/j.tics.2023.04.008)
- **Hämäläinen, Tavast & Kunnari (2023), "Evaluating Large Language Models in Generating Synthetic HCI Research Data: a Case Study," CHI '23, doi:10.1145/3544548.3580688 [PR][K].**
  - GPT-3 generated open-ended questionnaire answers about experiencing video games as art.
  - Human raters could not reliably tell synthetic answers from real ones.
  - The authors caution that the data suit piloting and idea generation, not substitution.
  - [doi](https://doi.org/10.1145/3544548.3580688)
- **Santurkar, Durmus, Ladhak, Lee, Liang & Hashimoto (2023), "Whose Opinions Do Language Models Reflect?" ICML 2023, arXiv:2303.17548 [PR][K].**
  - The OpinionQA dataset has 1,498 Pew American Trends Panel questions.
  - The representativeness metric is based on 1-Wasserstein distance between response distributions.
  - RLHF-tuned models are misaligned with US demographic groups and skew liberal and college-educated, closest to "moderate Democrat".
  - Steering by demographic prompting only partly closes the gap.
  - Sources: [arXiv](https://arxiv.org/abs/2303.17548); summary in [Lukauskas & Šarkauskaitė 2026](https://arxiv.org/html/2608.14606).
- **Durmus et al. (2023), "Towards Measuring the Representation of Subjective Global Opinions in Language Models," arXiv:2306.16388 [PP][K].** The GlobalOpinionQA dataset draws on Pew Global Attitudes and WVS. Model opinions skew toward the US and Western Europe, and similarity is measured by Jensen–Shannon distance. [arXiv](https://arxiv.org/abs/2306.16388); [Lukauskas & Šarkauskaitė 2026](https://arxiv.org/html/2608.14606)
- **Park, Zou, Shaw, Hill, Cai, Morris, Willer, Liang & Bernstein (2024), "Generative Agent Simulations of 1,000 People," arXiv:2411.10109 [PP, v1 15 Nov 2024][V].**
  - Agents were built from about 2-hour qualitative interview transcripts of 1,052 US adults.
  - Benchmarks: GSS core, the 44-item BFI, five economic games, and five experiments.
  - GSS normalised accuracy is 0.85 (SD 0.11). This is agent accuracy (~68.85%) divided by participants' own 2-week test–retest consistency (~81.25%), not a raw 85% match.
  - Big Five and the games were scored with MAE or correlation.
  - Interview agents beat demographic-only and persona-paragraph baselines on GSS and BFI, with no significant difference on the games.
  - Agents replicated 4 of 5 experiments, the same as the human replication.
  - Sources: [arXiv](https://arxiv.org/abs/2411.10109); [Stanford HAI](https://hai.stanford.edu/news/ai-agents-simulate-1052-individuals-personalities-with-impressive-accuracy). The normalisation arithmetic comes from a secondary summary ([gonzoml](https://gonzoml.substack.com/p/generative-agents-20)) and should be checked against the paper.
- **Kim & Lee (2023), "AI-Augmented Surveys: Leveraging Large Language Models and Surveys for Opinion Prediction," arXiv:2305.09620 [PP][K].**
  - The authors fine-tuned LLMs on GSS 1972–2021 using belief and respondent embeddings.
  - Retrodiction of missing responses reached high AUC (~0.86).
  - Prediction of never-asked ("unasked") questions was much weaker (~0.73).
  - [arXiv](https://arxiv.org/abs/2305.09620)

### Inferences
- None of the foundational papers tested item covariance, factor structure, internal consistency or measurement invariance. "Algorithmic fidelity" was set up for marginals and bivariate patterns. That leaves a clear gap for a psychometric-level validation paper.
- Park et al.'s normalisation by test–retest reliability is a useful template: it scores synthetic accuracy relative to the human ceiling. Lukauskas & Šarkauskaitė (2026, §3) do the same with a human-vs-human ceiling.

### Gaps
- Exact Argyle tetrachoric values per year, and per-subgroup Cramér's V errors, were not re-verified this session.
- The Hämäläinen et al. human-distinguishability numbers were not re-verified.

## 2. Large-scale replications, megastudies and benchmarks (2024–2026)

### Takeaway
At scale, LLMs predict the **direction and rank order of treatment effects well**: r ≈ 0.85 across 70 US survey experiments, and 73–81% of main effects replicate. But they **systematically inflate effect sizes**: Fisher z is about 2–3 times the human value. They are much weaker at **individual-level prediction**: digital twins correlate r ≈ 0.20 with their humans across 164 outcomes. On **group-level distribution matching** the best of 45 models scored only 40.8/100 on SimBench. Pew's 2026 test found about 12 points of average absolute error, with stereotyped exaggeration in subgroups.

### Cited Findings
- **Hewitt, Ashokkumar, Ghezae & Willer (2024), "Predicting Results of Social Science Experiments Using Large Language Models," working paper (Stanford) [PP][V].**
  - GPT-4 simulated representative US samples on 70 preregistered, nationally representative survey experiments (TESS and similar).
  - Predicted effects correlate r = 0.85 with observed treatment effects, as good as or better than human forecasters.
  - On unpublished studies outside the training data, r = 0.90.
  - A later version reports that predictions systematically overestimated effect sizes.
  - Sources: [Stanford AI4PB](https://ai4pb.stanford.edu/projects/predicting-results-of-social-science-experiments-using-large-language-models); [Stanford GSB](https://www.gsb.stanford.edu/faculty-research/publications/large-language-models-can-predict-results-social-science-experiments); [Stanford News 2025](https://news.stanford.edu/stories/2025/07/ai-social-science-research-simulated-human-subjects)
- **Cui, Li & Zhou (2024–2025), "Can Large Language Models Replace Human Subjects? A Large-Scale Replication of Scenario-Based Experiments in Psychology and Management," arXiv:2409.00128 (v3 June 2025) [PP][V], 2025.**
  - Covers 156 experiments.
  - 73–81% of main effects replicate, and 46–63% of interaction effects.
  - LLM effect sizes are consistently inflated, with Fisher z about 2–3 times the human value.
  - Replication is significantly lower for socially sensitive topics (race, gender, ethics).
  - The earlier v2 (154 experiments, GPT-4 only) reported that only 19.44% of replicated CIs contained the original effect size. Versions differ, so cite v3.
  - [arXiv](https://arxiv.org/abs/2409.00128v3)
- A related marketing replication (Yeykelis et al.) reported a 68% overall replication rate including interactions [PP] — [via search summary of arXiv:2408.16073](https://arxiv.org/pdf/2408.16073v2). A Many Labs 2 temperature study reports that low temperature gives near-zero response variance and overestimated effect sizes — [search summary, arXiv:2503.10671](https://pdf.arxiv.org/pdf/2503.10671). Authors and venue for both were not verified.
- **Binz et al. (2025), "A foundation model to predict and capture human cognition" (Centaur), *Nature* 644:1002–1009, doi:10.1038/s41586-025-09215-4 [PR][V for metadata], 2025.**
  - Llama 3.1 70B was fine-tuned (QLoRA) on Psych-101: trial-by-trial data from more than 60,000 participants making more than 10M choices across 160 experiments.
  - It predicts held-out participants better than more than a dozen domain-specific cognitive models.
  - It generalises to unseen cover stories, structures and domains.
  - The work drew skepticism (WEIRD data; is it "capturing cognition"?).
  - Scope note: this covers trial-level cognitive tasks, not questionnaires or scales. A "64% accuracy" figure appears only in one unverified secondary source, so do not use it.
  - Sources: [PubMed](https://pubmed.ncbi.nlm.nih.gov/40604288/); [Princeton PDF](https://cocosci.princeton.edu/jpeterson/papers/binz-peterson-2025-centaur.pdf); [EBSCO skeptic coverage](https://www.ebsco.com/articles/psychology/ef7bc311-0fd4-5fcf-b262-f93f4606d27d/researchers-claim-their-ai-model-simulates-the-human-mind-others-are-skeptical)
- **Toubia et al. (2025), "Twin-2K-500: A dataset for building digital twins of over 2,000 people based on their answers to over 500 questions," arXiv:2505.17479 [PP; an INFORMS *Marketing Science* listing exists, doi:10.1287/mksc.2025.0262][V], 2025.**
  - A public dataset of 2,058 US participants with 500+ items each, across 4 waves including psychometric scales.
  - It is the obvious individual-level benchmark.
  - Sources: [arXiv](https://arxiv.org/pdf/2505.17479); [INFORMS](https://pubsonline.informs.org/doi/pdf/10.1287/mksc.2025.0262)
- **Peng, Toubia et al. (2025), "A mega-study of digital twins reveals strengths, weaknesses and opportunities for further improvement," arXiv:2509.19088 (later versions retitled "Digital Twins as Funhouse Mirrors: Five Key Distortions") [PP][V], 2025.**
  - 19 preregistered sub-studies with 164 outcomes. Twins were built in-context from 500+ answers.
  - Twin answers correlate with human answers at only r ≈ 0.20 on average, just modestly better than the base LLM.
  - Twin responses are less variable than human ones.
  - Accuracy is higher for more educated, higher-income and ideologically moderate people.
  - A "blue-shift" bias: richer persona descriptions push simulated responses in a progressive direction.
  - A secondary "≈75% individual accuracy" figure is a different metric from r = 0.20 and should not be conflated with it.
  - Sources: [arXiv v4](https://arxiv.org/html/2509.19088v4); [Columbia DAPLab](https://daplab.cs.columbia.edu/projects/digitaltwins); [Stanford SCALE](https://scale.stanford.edu/ai/repository/mega-study-digital-twins-reveals-strengths-weaknesses-and-opportunities-further)
- **Hu, Baumann, Lupo, Collier, Hovy & Röttger (2025), "SimBench: Benchmarking the Ability of Large Language Models to Simulate Human Behaviors," arXiv:2510.17516; ICLR 2026 poster [PR (conference)][V], 2025–2026.**
  - 20 datasets in a unified format, spanning decision-making and self-assessment, with hundreds of thousands of participants worldwide.
  - 45 LLMs were evaluated on group-level response distributions.
  - The best model scores only 40.80/100.
  - Scores rise log-linearly with model size but not with inference-time compute.
  - Instruction tuning helps on consensus items but hurts on diverse-opinion items, an "alignment–simulation trade-off".
  - Accuracy is worse for specific demographic groups.
  - Simulation ability correlates r = 0.939 with MMLU-Pro.
  - Sources: [arXiv](https://arxiv.org/abs/2510.17516v1); [ICLR 2026](https://iclr.cc/virtual/2026/poster/10009688)
- **Pew Research Center (Chapekis, Lau, Bestvater, Shah, Mercer & Smith), "How well synthetic samples replicate public opinion," 30 Sep 2026 [REP][V], 2026.**
  - Claude Opus 4.6 acted as digital twins of real ATP panelists. Personas combined demographics with answers to Pew's 2025 political typology survey.
  - The model answered three 2026 waves (185, 190, 192) in full.
  - Average absolute error was 12.4 percentage points overall (11.2–14.7 by wave).
  - The worst subgroups were Republicans (16.1) and Black adults (15.1).
  - Stereotyped exaggeration examples:
    - 97% of synthetic Hispanic respondents said they would follow the World Cup, versus 42% of real Hispanic adults.
    - 86% of synthetic Democrats called billionaires a bad thing, versus 45% of real Democrats.
    - Synthetic Republicans were above 90% favourable to Israel, versus 58% of real Republicans.
  - Pew does not plan to use synthetic samples. The report gives no variance or inter-item correlation results.
  - [Pew](https://www.pewresearch.org/data-labs/2026/09/30/how-well-synthetic-samples-replicate-public-opinion.md)

### Inferences
- The robust pattern from 2024 to 2026: **sign and rank-order fidelity is good; magnitude, variance and individual-level fidelity are poor.** Effect inflation (2–3 times) and variance compression are two sides of the same over-coherence.
- Richer conditioning does not reliably fix this. The twin "blue shift" shows richer persona text can *add* bias. This is directly relevant to the planned system's LLM-written life stories, which should be tested for systematic drift.

### Gaps
- I found no 2025–2026 megastudy that reports *scale-level* psychometrics (alpha, CFA) across many instruments, apart from Lukauskas & Šarkauskaitė (one dataset, §3).
- SimBench's exact scoring formula (believed to be a TVD-based score normalised against a uniform baseline) was not verified.

## 3. Opinion and attitude surveys: further validation evidence

### Takeaway
Means can look right while **variance is compressed, regression coefficients differ or flip sign, results are prompt-sensitive and drift over model versions, and intersectional groups are flattened**. Fine-tuning on survey data, or conditioning on rich backstories, improves distributional match by 18–46% relative to baselines, but does not reach human ceilings.

### Cited Findings
- **Bisbee, Clinton, Dorff, Kenkel & Larson (2024), "Synthetic Replacements for Human Survey Data? The Perils of Large Language Models," *Political Analysis* 32(4):401–416, doi:10.1017/pan.2024.5 [PR][V partly].**
  - ChatGPT-3.5 personas answered ANES 2016 and 2020 feeling thermometers.
  - Average responses looked similar to ANES, but variance was lower.
  - Regressions of thermometers on demographics often led to different conclusions than the human data.
  - Results were sensitive to prompt wording and changed over time with the same model, which breaks reproducibility.
  - A secondary page claims 48% of coefficients differ significantly and 32% of those flip sign; this is unverified against the paper.
  - [Cambridge PDF](https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/B92267DC26195C7F36E63EA04A47D2FE/S1047198724000056a.pdf/synthetic-replacements-for-human-survey-data-the-perils-of-large-language-models.pdf)
- **Moon, Abdulhai, Kang, Suh, Soedarmadji, Kohen Behar & Chan (2024), "Virtual Personas for Language Models via an Anthology of Backstories," EMNLP 2024, pp. 19864–19897, arXiv:2407.06576 [PR][V].**
  - **Closest prior art to the planned "LLM writes a life story" step.**
  - Method: LLM-generated open-ended life narratives ("backstories") are matched to target demographics and then used as conditioning context.
  - On Pew ATP Waves 34, 92 and 99, distribution matching (Wasserstein distance) improved by up to 18% and consistency metrics by up to 27% over demographic-prompt baselines.
  - About 10,000 backstories were released.
  - Follow-up: Kang, Moon et al., COLM 2025 (arXiv:2504.11673), report up to 87% Wasserstein improvement on partisan misperception tasks (a different setting).
  - Sources: [ACL Anthology](https://aclanthology.org/2024.emnlp-main.1110/); [BAIR blog](https://bair.berkeley.edu/blog/2024/11/12/virutal-persona-llm); [arXiv 2504.11673](https://arxiv.org/pdf/2504.11673.pdf)
- **Wang, Morgenstern & Dickerson (2025), "Large language models that replace human participants can harmfully misportray and flatten identity groups," *Nature Machine Intelligence* 7:400–411, doi:10.1038/s42256-025-00986-z [PR][K], 2025.** Identity-prompted LLMs misportray groups, toward how outsiders see them, and flatten within-group diversity. Intersectional personas collapse into generic types. [doi](https://doi.org/10.1038/s42256-025-00986-z); summary in [Lukauskas & Šarkauskaitė 2026](https://arxiv.org/html/2608.14606)
- **Hu & Collier (2024), "Quantifying the Persona Effect in LLM Simulations," ACL 2024, arXiv:2402.10811 [PR][K].** In subjective NLP annotation datasets, persona (demographic) variables explain under 10% of variance in human responses. Persona prompting therefore has a low ceiling when the target variance is not carried by demographics. [arXiv](https://arxiv.org/abs/2402.10811)
- **Suh, Jahanparast, Moon, Kang & Chang (2025), "Language Model Fine-Tuning on Scaled Survey Data for Predicting Distributions of Public Opinions" (SubPOP), ACL 2025, arXiv:2502.16761 [PR][K], 2025.** Fine-tuning on about 70K subpopulation–response pairs from ATP and GSS reduces the LLM–human distributional gap by up to ~46% relative to baselines and generalises to unseen surveys. [arXiv](https://arxiv.org/abs/2502.16761)
- **Boelaert, Coavoux, Ollion, Petev & Präg (2025), "Machine Bias: How Do Generative Language Models Answer Opinion Polls?" *Sociological Methods & Research*, doi:10.1177/00491241251330582 [PR][K], 2025.** WVS-based tests across several LLMs. Answers are not representative of any population, vary little, and are unstable across prompts. The authors call this "machine bias", meaning model-specific rather than demographically structured error. [doi](https://doi.org/10.1177/00491241251330582)
- **Lukauskas & Šarkauskaitė (2026), "Probable but Not Valid: A Psychometric Audit of Decision Models as Synthetic Survey Respondents," arXiv:2610.14912 [PP][V], 2026.**
  - 14 "decision models" output probability vectors, compared with 47 generative LLMs.
  - Averaged probability vectors track human item marginals much better than rounded answers.
  - As individual-answer forecasts, every decision model underperforms the answer frequencies of other respondents.
  - Profile regression improves on those frequencies by only 1.0%, so demographic profile fields carry little individual information.
  - The authors conclude that synthetic respondents should target sample-level fidelity.
  - [arXiv](https://arxiv.org/abs/2610.14912)

### Inferences
- Moon et al. (backstories) is the key baseline the planned paper must cite and beat. The novelty of the planned system is the *latent-trait sampling upstream* of the narrative, plus scale-level psychometric validation. Moon et al. validated only marginal distributions on Pew items.
- The Hu & Collier and Lukauskas results (demographics explain little individual variance) give a theoretical argument for conditioning on latent traits rather than demographics alone.

### Gaps
- Exact numbers for Boelaert et al. and Wang et al. were not re-verified this session.
- Other opinion studies exist but were not checked here, for example von der Heyde et al. (German GLES vote prediction) and Sarstedt et al. (2024, *Psychology & Marketing*, guidelines for silicon samples). Verify before citing.

## 4. Psychometric scales: factor structure, reliability, correlations, invariance

### Takeaway
This is the thinnest and most recent part of the literature, and almost all of it is 2024–2026 preprints. The consistent finding is **"plausible but not valid"**:
- LLM respondents reproduce the *direction* of inter-construct relations and often the intended factor structure (3 of 4 scales in Cipriani et al.).
- But they are **over-coherent**: alpha inflated, within-respondent SD 0.79 vs 1.19 in humans, near-perfectly detectable (AUC 0.99).
- Correlations and mediation are distorted: 44 of 77 null human paths become significant.
- They fail scalar invariance against humans (PHQ-9/GAD-7).
- Simple statistical baselines (a Gaussian copula) match or beat the best LLM.
- Demographic personas give poor psychometrics. Latent-trait conditioning gives much better factor congruence (Tucker 0.85 vs 0.46–0.50 for persona prompts).

### Cited Findings
- **Serapio-García, Safdari, Crepy, Sun, Fitz, Romero, Abdulhai, Faust & Matarić (2023), "Personality Traits in Large Language Models," arXiv:2307.00184 [PP][V for claim].**
  - Uses IPIP-NEO and BFI with large batteries of "silicon personas".
  - Psychometric tests give reliable and valid measurements of synthetic personality for sufficiently large, instruction-tuned models (PaLM family): adequate internal consistency, plus convergent, discriminant and criterion validity.
  - Persona prompts shift trait levels in the intended direction.
  - The validation is of the *model's* personality construct across personas. It is not a test against human item-level data.
  - Sources: [arXiv](https://arxiv.org/pdf/2307.00184); persona-shift summary in [Milano & Marocco 2026](https://arxiv.org/html/2611.35882)
- **Petrov, Serapio-García & Rentfrow (2024), "Limited Ability of LLMs to Simulate Human Psychological Behaviours: a Psychometric Analysis," arXiv:2405.07248 [PP][V partly].**
  - Compared GPT-3.5/4 persona responses on personality-related constructs against a UK human dataset with N = 123,828.
  - Generic personas can give acceptable psychometric properties.
  - Personas built from **real respondents' demographics** give poor psychometric properties. The authors conclude LLMs cannot simulate individual-level human responses from demographics.
  - Sources: [arXiv](https://arxiv.org/abs/2405.07248v1); claim also echoed in a search summary of [Milano & Marocco 2026](https://arxiv.org/html/2611.35882)
- **Salecha et al. (2024), "Large language models display human-like social desirability biases in Big Five personality surveys," *PNAS Nexus* [PR][K].** When LLMs detect a personality assessment, they shift toward socially desirable trait poles. Cited in [Milano & Marocco 2026](https://arxiv.org/html/2611.35882).
- **Gupta et al. (2024)** report that LLM personality self-reports are unstable under rephrasing and option reordering [PP][K] — cited in [Milano & Marocco 2026](https://arxiv.org/html/2611.35882).
- **Cipriani, Okopnyi, Menicucci & Grassini (2025), "In Silico Development of Psychometric Scales: Feasibility of Representative Population Data Simulation with LLMs," arXiv:2512.02910 (v1 2 Dec 2025, v2 27 Dec 2025) [PP][V], 2025.**
  - Four preregistered studies, each with about 300 human participants and a matched LLM-simulated sample.
  - Simulated data replicated the intended factor structure in 3 of 4 studies.
  - They showed notable differences in correlations, score distributions and variances.
  - Scalar invariance held in the two newly developed ("ex-novo") scales.
  - Verdict: useful for early group-level psychometric prototyping, "not as substitutes for individual-level validation".
  - Sources: [arXiv abs](https://arxiv.org/abs/2512.02910); [search summary](https://arxiv.org/pdf/2512.02910)
- **Lukauskas & Šarkauskaitė (2026), "Plausible but Not Valid: A Psychometric Audit of LLMs as Synthetic Survey Respondents," arXiv:2608.14606 (v2 10 Oct 2026) [PP; analysis plan locked before LLM calls][V], 2026.** This is the most complete scale-level audit found.
  - **Design:**
    - Human data: 263 Lithuanian employees, 68 items, 12 subscales (Attitudes-to-Change, UWES-17, IWPQ, change engagement).
    - Models: 37 LLMs.
    - Conditions: 5 disclosure levels, from no profile up to an 11-field demographic profile plus narrative; per-subscale vs single-call presentation; Lithuanian vs English.
    - About 65k questionnaires in total.
    - Score: a six-part **Psychometric Similarity Score (PSS)** covering distributions, correlations, reliability (one minus the alpha gap), mediation, demographic effects and construct fidelity (Tucker's φ).
    - Benchmarks: statistical baselines (marginal, MVN, Gaussian copula, stratum mean, kNN) and a human-vs-human ceiling.
  - **Overall results:**
    - Best LLM PSS 0.81, versus 0.82 for a copula fit on the *other* 163 humans and 0.825 for a held-out human split.
    - The ensemble mean of all LLMs is 0.56.
    - In-sample MVN (0.95) and copula (0.94) beat every LLM.
    - Demographic conditioning (C0→C3) raises PSS by 0.18.
    - A classifier separates LLM samples from humans with **median AUC 0.99**. Copula samples score 0.39 and MVN 0.52, both near chance.
    - With more respondents (n from 10 to 200), the copula improves from 0.69 to 0.82, while the best LLM only goes from 0.69 to 0.74.
  - **Over-coherence:**
    - Within-respondent SD is **0.79 for LLMs vs 1.19 for humans**.
    - Within-persona SD is 0.21 Likert points (range 0.03–0.51), so nearly all between-respondent variance comes from persona fields.
    - LLM alpha runs above human alpha. Human alphas: IWPQ .72, ATC .92, UWES .93.
  - **Structure:** Tucker's φ on UWES is inside the item-permutation null for **10 of 37 models**.
  - **Mediation:** The human indirect effect is 0.16. Five models produced indirect effects of 0.69–1.19. Synthetic samples showed significant indirect effects on **44 of 77 paths that are null in humans**.
  - **Subgroup effects (SD units):** role 0.49 vs 0.46 in humans; education 0.33 vs 0.44; gender 0.06 where the human effect is null.
  - **Other checks:**
    - Predictive validity: training on synthetic data gives held-out R² of −0.14, versus 0.28 for human data.
    - Test–retest ICC median 0.87, versus 0.78 for humans.
    - Lithuanian–English drift is 0.26 Likert points.
    - Verbatim item memorisation is at most 4.7% and does not track PSS.
  - [arXiv HTML](https://arxiv.org/html/2608.14606)
- **Shen & Han (2026), "The Reliability Illusion in Synthetic Patients: Psychometric Misalignment of Open-weight LLMs on PHQ-9 and GAD-7," CLPsych 2026, pp. 88–99, doi:10.18653/v1/2026.clpsych-1.7 [PR (workshop)][V], 2026.**
  - Four open-weight LLMs, with prompts, temperature and contextual scenarios varied.
  - Methods: multi-group CFA and DIF against human data.
  - Responses show "exceptionally high internal consistency" but a structural mismatch with human data.
  - They **fail scalar measurement invariance** against human baselines, show pervasive DIF, and are highly sensitive to prompt wording.
  - The authors read this as stereotype-driven semantic matching, not latent dynamics.
  - No numeric fit indices are given in the abstract.
  - [ACL Anthology](https://aclanthology.org/2026.clpsych-1.7/)
- Other mental-health simulation evidence is thin and mixed:
  - A 2026 preprint (GPT-4o, DeepSeek) reports PHQ-9 single-generation stability ICC(2,1) = .84–.88, with GAD-7 less stable and human alignment stronger for PHQ-9 [PP] — [arXiv 2604.17359 via search summary](https://arxiv.org/html/2604.17359).
  - A Research Square preprint found internally consistent LLM-generated screening scores that did not track participants' PHQ-9/GAD-7 totals [PP] — [Research Square](https://www.researchsquare.com/article/rs-11666457/v1).
  - Authors and exact designs of both were not verified.
- **Milano & Marocco (2026), "Beyond Persona Prompting: Latent-Conditioned Language Models as Psychometrically Valid Synthetic Respondents," arXiv:2611.35882 (26 Nov 2026) [PP][V], 2026. Closest methodological neighbour to the planned system.**
  - **Method:**
    - 5-D Big Five factor scores, from a CFA on Open Psychometrics IPIP-50 human data, are encoded into a soft prefix plus LoRA on Qwen2.5-1.5B and Llama-3-8B.
    - The models are trained by NLL on 30 items and evaluated on 20 held-out items.
    - Latents are sampled from the human factor-score distribution, and responses are sampled rather than argmaxed, to keep item-unique variance.
  - **Tucker congruence on held-out IPIP items:**
    - No trait information: 0.284.
    - Verbal persona prompt: 0.464.
    - Numeric persona prompt: 0.496.
    - Trained prefix + LoRA: 0.842–0.856.
    - Over 5 seeds: Qwen 0.850 ± 0.014, Llama 0.873 ± 0.034.
    - Human split-half ceiling: 0.988.
  - **Cross-inventory and cross-lingual transfer (Czech BFI-2, n = 1,733):** 0.80, slightly below the 0.85 "fair" threshold.
  - **Inter-factor correlations:**
    - They correlate r ≈ 0.95 with the human pattern.
    - Frobenius error of Φ is 0.64–0.73, versus a human ceiling of about 0.20.
  - **Criterion validity (Open Psychometrics Grit, n = 4,029):**
    - Conscientiousness–grit correlation is 0.54 in the synthetic data vs 0.56 in humans.
    - Profile r is 0.93–0.94.
    - A pure evaluative-halo baseline already reaches 0.82, so halo is only partly ruled out.
  - **Other:**
    - Calibrated sampling temperature T* = 1.12–1.20.
    - Generative test–retest r = 0.63–0.69.
    - The authors acknowledge circularity, because latents are injected and then recovered.
  - [arXiv HTML](https://arxiv.org/html/2611.35882)
- **"From Five Dimensions to Many: Large Language Models as Precise and Interpretable Psychological Profilers," ICLR 2026 poster, arXiv:2508.00742 [PR (conference)][V partly], 2025–2026.** Inter-scale correlation patterns in LLM-generated responses align strongly with human data (R² > 0.88). Note that the task is to infer other scales from a person's Big Five profile, which is a different design from free simulation. [ICLR](https://iclr.cc/virtual/2026/poster/10010190); [arXiv](https://arxiv.org/html/2508.00742v2)
- **Generative personality simulation via theory-informed structured interview, arXiv:2502.12109 [PP][V for existence only].** It conditions LLMs on structured personality interviews to simulate personality research data. Its numbers were not retrieved. [arXiv](https://arxiv.org/html/2502.12109v2)

### Inferences
- **The literature converges on a specific failure profile the planned paper must test for and report:**
  - inflated alpha and low within-person variance (over-coherence);
  - correct sign but inflated magnitude of inter-construct correlations and mediation paths;
  - failed scalar invariance and DIF;
  - easy detectability;
  - beaten by a Gaussian copula fit on human data.
- A credible Q1 paper should therefore include:
  - a **copula/MVN baseline** fit on literature correlations, which is what the latent-trait sampler already encodes;
  - a **classifier-detectability (C2ST) test**;
  - a **human-vs-human split ceiling**.
- **Positioning:**
  - Milano & Marocco show that latent-trait conditioning beats persona prompting, but they need white-box fine-tuning (LoRA) on human item data.
  - The planned system conditions a black-box LLM on latent traits *through narrative text*, with no fine-tuning. That is untested middle ground between persona prompting (Tucker ~0.46–0.50) and trained latent conditioning (~0.85).
  - Lukauskas' finding that within-persona SD is tiny, with variance coming from persona fields, implies that in the planned system almost all item covariance will be inherited from the latent-trait sampler. This raises a circularity critique: structure in, structure out. The paper needs an argument for what the LLM adds beyond a copula, such as item-level response styles, realistic non-normality, or open-text coherence.
- Answering one construct at a time (per-subscale presentation) is a design factor Lukauskas tested explicitly, as single call vs per-instrument vs per-subscale. Their full per-mode results were in the unread portion of the paper.

### Gaps
- I found no study testing **measurement invariance across demographic subgroups *within* synthetic data**, compared with the same test in human data (for example gender invariance of the BFI in synthetic vs human data). Shen & Han test invariance *between* LLM and human groups only.
- No study validated Schwartz values (PVQ) or WVS value scales at the factor level against human item-level data. Searches turned up none, and this gap is unconfirmed.
- Numeric CFA fit indices (CFI/RMSEA/SRMR) for synthetic data were not available in any abstract retrieved. Cipriani et al. and Shen & Han full texts are needed.
- Lukauskas' per-presentation-mode results (single call vs per-subscale) and narrative condition (C9) results were in the unread part of the paper (characters beyond 100k).

## 5. Standard evaluation metrics in this literature

### Takeaway
There is no single standard metric. Opinion work uses distributional distance on item marginals: Wasserstein, Jensen–Shannon, TVD, or absolute percentage-point error. Experiment work uses effect-size correlation and replication rate. Individual-level work uses accuracy normalised by test–retest. The new psychometric audits (2025–2026) add composite batteries: Tucker congruence, the alpha gap, Frobenius norm of the correlation matrix, invariance, classifier AUC, and statistical-baseline anchoring.

### Cited Findings
- **Algorithmic fidelity criteria:** Turing test, backward and forward continuity, pattern correspondence (Cramér's V) — [Argyle et al. 2023](https://doi.org/10.1017/pan.2023.2) [K].
- **1-Wasserstein representativeness** on ordinal answers — [Santurkar et al. 2023](https://arxiv.org/abs/2303.17548) [K]; [Moon et al. 2024](https://www.arxiv.org/pdf/2407.06576) [V].
- **Jensen–Shannon similarity** of cross-national opinion distributions — [Durmus et al. 2023](https://arxiv.org/abs/2306.16388) [K].
- **Average absolute percentage-point error** per question, with subgroup breakdowns — [Pew 2026](https://www.pewresearch.org/data-labs/2026/09/30/how-well-synthetic-samples-replicate-public-opinion.md) [V].
- **Correlation between predicted and observed treatment effects**, plus comparison with human forecasters — [Hewitt et al. 2024](https://ai4pb.stanford.edu/projects/predicting-results-of-social-science-experiments-using-large-language-models) [V].
- **Replication rate of main and interaction effects, and Fisher z effect-size ratio** — [Cui et al. 2025](https://arxiv.org/abs/2409.00128v3) [V].
- **Normalised accuracy** (agent accuracy divided by human test–retest), MAE and correlation — [Park et al. 2024](https://arxiv.org/abs/2411.10109) [V].
- **Individual-level correlation across outcomes, and variance ratio** — [Peng/Toubia mega-study 2025](https://arxiv.org/html/2509.19088v4) [V].
- **Composite Psychometric Similarity Score**, with:
  - distribution, correlation, reliability (alpha gap), mediation, demographic-effect and Tucker φ components;
  - statistical baselines (copula, MVN, kNN);
  - a human split-half ceiling;
  - classifier AUC detectability;
  - predictive validity (train on synthetic, test on human R²);
  - test–retest ICC.
  - Source: [Lukauskas & Šarkauskaitė 2026](https://arxiv.org/html/2608.14606) [V].
- **Tucker congruence per factor; Frobenius error of the inter-factor Φ matrix; alpha and corrected item-total correlations; criterion β profiles; generative test–retest** — [Milano & Marocco 2026](https://arxiv.org/html/2611.35882) [V].
- **Multi-group CFA, scalar invariance and DIF** between LLM and human groups — [Shen & Han 2026](https://aclanthology.org/2026.clpsych-1.7/) [V]; [Cipriani et al. 2025](https://arxiv.org/abs/2512.02910) [V].
- **Benchmark-wide group-level simulation score** across 20 datasets — [SimBench 2025](https://arxiv.org/abs/2510.17516v1) [V].

### Inferences
- A defensible metric suite for the planned paper:
  1. Marginals: Wasserstein or JS distance per item.
  2. Correlation structure: Frobenius or RMSE of item and construct correlation matrices.
  3. Structure: Tucker congruence and CFA fit with the same model in both samples.
  4. Reliability: alpha or omega *gap*, flagging inflation.
  5. Multi-group invariance (configural, metric, scalar) across human vs synthetic data *and* across demographic subgroups within each.
  6. Subgroup effect recovery, in d units with sign agreement.
  7. C2ST detectability (AUC).
  8. Baselines: Gaussian copula from the same literature correlations, plus a demographic-only persona prompt, plus a human split-half ceiling.

  Every item in this suite has a precedent cited above.

### Gaps
- No consensus thresholds exist for "acceptable" synthetic fidelity. Lukauskas' human-split ceiling and Milano's Tucker ≥ 0.85 convention are the closest.

## 6. Latent-variable or psychometric conditioning of personas vs demographic-only prompting

### Takeaway
Direct comparisons consistently favour richer or latent conditioning over demographic-only prompting, but no study yet does what the planned system does: sample from a literature-specified latent-trait model, render it as an LLM-written life story, and answer construct by construct. The closest are:
- Milano & Marocco 2026: trained latent conditioning, Tucker 0.85 vs 0.46–0.50 for persona prompts.
- Moon et al. 2024: backstory narratives, up to 18% better Wasserstein than demographic prompts.
- Park et al. 2024: interviews beat demographic-only on GSS and BFI.

### Cited Findings
- Latent-conditioned prefix + LoRA reaches Tucker congruence 0.842–0.856, versus 0.464 (verbal) and 0.496 (numeric) for Big Five persona prompts, and 0.284 with no trait information (Qwen, held-out IPIP items). — [Milano & Marocco 2026](https://arxiv.org/html/2611.35882) [V]
- Demographics-derived personas of real people give poor psychometric properties. — [Petrov et al. 2024](https://arxiv.org/abs/2405.07248v1) [V partly]
- Demographic profile fields add only 1.0% over population answer frequencies when predicting individual answers. — [Lukauskas & Šarkauskaitė 2026b](https://arxiv.org/abs/2610.14912) [V]
- Demographic conditioning raises PSS by +0.18 over no profile, but still does not beat a copula fit on human data. — [Lukauskas & Šarkauskaitė 2026a](https://arxiv.org/html/2608.14606) [V]
- Interview-based agents beat demographic-only and persona baselines on GSS and BFI. — [Park et al. 2024](https://arxiv.org/abs/2411.10109) [V]
- Narrative backstories beat demographic prompts on Pew distribution matching (up to 18%) and consistency (up to 27%). — [Moon et al. 2024](https://aclanthology.org/2024.emnlp-main.1110/) [V]
- Richer persona descriptions in digital twins add a progressive "blue-shift" bias. — [Peng/Toubia 2025](https://daplab.cs.columbia.edu/projects/digitaltwins) [V]
- Persona variables explain under 10% of response variance. — [Hu & Collier 2024](https://arxiv.org/abs/2402.10811) [K]

### Inferences
- The planned design sits in a novel cell: black-box LLM, latent-trait-sampled personas, narrative rendering, scale-level validation against public item-level data.
- It should be benchmarked against at least four comparators:
  - demographic-only persona prompting;
  - numeric trait-score prompting without a narrative, which isolates the narrative's contribution (Milano's "numeric persona" condition is a precedent);
  - a Gaussian copula from the same latent model, which isolates the LLM's contribution;
  - the human split-half ceiling.
- Expect the narrative step to risk the same "blue-shift" and stereotype exaggeration seen in Peng/Toubia and Pew. Audit the life stories for drift away from the sampled latent values, for example by having a second model recover the latent values from the story.

### Gaps
- I found no published study that conditions LLM personas on a *literature-specified* structural or latent model, such as SEM-implied correlations among constructs plus demographics, and then validates factor structure and invariance against GSS, ESS, WVS or ANES item-level data. This appears to be an open niche, though the search was limited to about 17 queries and fetches.
- Whether answering one construct per call reduces over-coherence and alpha inflation compared with a single call is not established. Lukauskas tested presentation modes, but those results were not retrieved.
