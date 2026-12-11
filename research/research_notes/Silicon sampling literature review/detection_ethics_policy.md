# Detection of LLM/bot survey responses, and ethics, standards and policies for synthetic respondents (2022 – Dec 2026)

Notes compiled 2026-12-11. Status legend: [PR] = peer-reviewed; [PP] = preprint / not peer-reviewed; [STD] = professional-body document; [POL] = publisher policy; [NEWS] = journalism / secondary. **2025–2026 items are flagged with (2025) / (2026).** Where only a secondary summary was available, this is stated explicitly.

## Q1. How prevalent is LLM use / AI-agent responding among crowd workers and online panel respondents?

### Takeaway
Estimates vary by more than an order of magnitude depending on platform, task and detection method: open-text LLM *assistance* by humans is common (roughly 10–45% in text-heavy tasks, highest on MTurk), while fully *autonomous agent* completion appears low on curated panels (≈1–6%, statistically hard to separate from false positives) but substantial on MTurk (≈11–41%). Two 2026 studies reach opposing headline framings, and one of them is industry-funded.

### Cited Findings
- **Veselovsky, Ribeiro & West (2023) [PP]**, "Artificial Artificial Artificial Intelligence: Crowd Workers Widely Use Large Language Models for Text Production Tasks", arXiv:2306.07899. Reran a summarisation task on MTurk; keystroke detection plus a synthetic-text classifier estimated that **33–46% of crowd workers used LLMs**; the authors say it is unclear whether this generalises to less LLM-friendly tasks. — [arXiv](https://arxiv.org/pdf/2306.07899)
- **Veselovsky et al. (2025) [PR]**, "Prevalence and Prevention of Large Language Model Use in Crowd Work", *Communications of the ACM* 68(3), Feb 2025, doi:10.1145/3685527. Field experiments on **Prolific**: asking workers not to use LLMs, or adding hurdles, "significantly reduce[d], but [did] not eliminate" LLM use; LLM use "remained common" even with mitigation. Trade-off: summaries written by workers told not to use LLMs contained fewer essential keywords. (Google Scholar dates an earlier version to 2023; cite the 2025 ACM version.) — [ACM DL](https://dl.acm.org/doi/10.1145/3685527)
- **Zhang, Xu & Alvero (2025) [PR]**, "Generative AI meets open-ended survey responses: Research participant use of AI and homogenization", *Sociological Methods & Research*. Self-report data from Prolific participants (summer 2024): **34% use generative AI tools such as LLMs to help with open-ended survey responses**; the paper also reports homogenisation of AI-assisted answers. (34% figure from a search summary of the paper, not read in full.) — [Prolific citations page](https://citations.prolific.com/paper/generative-ai-meets-open-ended-survey-responses-research-participant-use-of-ai-and-homogenization)
- **Xu & Malkin (2026) [PR at SOUPS 2026; arXiv version 1 Jul 2026]**, "A Penny for Your Prompts: Experiments Detecting and Mitigating LLM Usage by Survey Respondents", arXiv:2607.00403. N = 250 across surveys on Prolific and MTurk, varying platform, survey length, a request not to use AI, and disabled copy-paste. LLM-use prevalence "varied widely, from **under 10% on Prolific to over 80% on Mechanical Turk**". Mitigations "reduced LLM usage but did not necessarily improve data quality". No participants used browser-use agents at the time. — [arXiv](https://arxiv.org/abs/2607.00403)
- **(2026) [PR]** "Detecting and managing participants' large language model use for open-ended questions in online research", Springer (journal code s11573 = *Journal of Business Economics*), doi:10.1007/s11573-026-01268-9. Cites earlier estimates of up to 30% LLM use on Prolific/MTurk. In its own sample only 25.83% (39 participants) showed *no* indication of LLM use. Asking participants not to use LLMs reduced LLM indications on Prolific but **not on MTurk**. (Authors not captured; details from a search summary.) — [Springer](https://link.springer.com/article/10.1007/s11573-026-01268-9)
- **(2025) [PP]** "Recognising, Anticipating, and Mitigating LLM Pollution of Online Behavioural Research", arXiv:2508.01390. Reports that the authors' lab repeatedly saw evidently LLM-mediated responses in **up to 45% of submissions**. This is a single-lab observation, not a representative estimate. — [arXiv](https://arxiv.org/html/2508.01390v2)
- **Zhang, Walatka, Chen, Moore, Urminsky, Fernandez, Low, Bogard & Fox (2026) [PR]**, "Estimating the threat of AI-agent responding across online survey platforms", *PNAS*, doi:10.1073/pnas.2606460123. They validated a battery of AI-detection tests against **verified in-person humans and three AI agents**, then used the five best tests on **seven platforms**. Failure rates on the AI tests ranged **6% to 41% across platforms**, against a **2.4% false-positive rate for in-person humans**. Undetected agents changed substantive results; for example, flagged responses rated using AI to complete surveys as more ethically permissible. Commentary gives per-platform failure rates of **Prolific 6%, CloudResearch 10%, MTurk ≈40%**, and notes that the Prolific 6% does not differ significantly from the in-person baseline. (PNAS page returned 403. These figures come from search summaries of the abstract, the UCLA Anderson Review and the APS Observer; verify against the PDF before quoting.) — [PNAS](https://www.pnas.org/doi/10.1073/pnas.2606460123); [WashU profile](https://profiles.wustl.edu/en/publications/estimating-the-threat-of-ai-agent-responding-across-online-survey/); [UCLA Anderson Review](https://anderson-review.ucla.edu/ai-bots-posing-as-humans-arent-yet-an-existential-threat-to-quality-online-research); [APS Observer](https://www.psychologicalscience.org/publications/observer/humans-not-bots.html)
- **Gordon et al. (Apr 2026) [PP, PsyArXiv pvdjr_v2; Prolific-funded]**, reported by Retraction Watch, "Are AI chatbots infiltrating online survey data? Not yet, says new study" (30 Apr 2026).
  - Of about 4,800 responses from 12 companies, **<1%** contained text likely not written by a human. A 13th company (400 responses) had about **16%** flagged; MTurk is singled out as the platform where data "appeared chatbot-completed 16% of the time".
  - Flagged cases looked like old scripted bots rather than LLM chatbots.
  - Prolific's authenticity checker flagged **125/125** chatbot-completed surveys (25 each from ChatGPT, Gemini, Claude, Perplexity and an internal agent) and **0/124** human surveys.
  - **COI:** Prolific funded the study, two authors (including lead author Andrew Gordon) are Prolific employees, and a third is a former adviser. Westwood declined to collaborate and said the claims are unverifiable because the checker is not available to outside researchers.
  - [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
  - A Verasight summary puts MTurk agent detections at 11–16%, with other platforms at or below 1%: [Verasight](https://www.verasight.io/post/two-independent-research-studies-validate-verasight-human-respondents). The Prolific CEO's open letter cites a 5,200-participant, 10-platform comparison: [Prolific](https://www.prolific.com/resources/ai-agent-debate-open-letter-by-ceo-phelim-bradley). Both are vendor sources.
- **Westwood & Frederick (Feb 2026) [PR, PNAS letter]**, "Will online behavioral research follow the fate of online survey research?", doi:10.1073/pnas.2535585123. Using data from an online Posner cueing task, they "find patterns consistent with AI-generated responding in reaction time (RT) datasets" and argue the threat "may be considerably more pervasive than suggested". — [PNAS](https://www.pnas.org/doi/10.1073/pnas.2535585123)
- **Counter-view (2026) [NEWS/commentary]:** an APS Observer piece argues that "The Biggest Threat to Online Data Collection Is Humans, Not Bots". It reports that Sulik and Litman (CloudResearch) disagreed with Westwood's assessment. — [APS Observer](https://www.psychologicalscience.org/publications/observer/humans-not-bots.html). An independent researcher quoted by Retraction Watch (N. Pinzón, UC Davis) says the bigger challenge is "coordinated human fraud and sophisticated invalid responses". — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- **Software-engineering surveys (Dec 2025) [PP]:** "An Investigation on How AI-Generated Responses Affect Software Engineering Surveys", arXiv:2512.17455. Domain-specific evidence of contamination; not read in detail. — [arXiv](https://arxiv.org/pdf/2512.17455)

### Inferences
- Prevalence is clearly **platform-dependent**. MTurk is consistently the worst (16–80% depending on construct and task). Curated research panels (Prolific, CloudResearch Connect) show low autonomous-agent rates but still meaningful LLM *assistance* on open-ends.
- The literature separates two constructs that the paper should keep apart: (i) humans using LLMs to help write open-ended answers, and (ii) autonomous agents completing whole surveys. AAPOR (2026) makes a similar four-way split (see Q3).
- There is an evidence-quality asymmetry. The "not yet" result comes from a platform-funded preprint using a proprietary checker, while the "threat" result is a peer-reviewed PNAS paper with an in-person validation baseline. Report both and state the COI.
- For the product, this literature cuts both ways. Contamination of human panels weakens "human data" as an unquestioned gold standard. It also strengthens the norm that synthetic data must be clearly labelled, because undisclosed synthetic data is exactly what the field is trying to detect.

### Gaps
- Primary full texts of Zhang et al. (2026, PNAS) and Westwood (2025, PNAS) could not be fetched (HTTP 403). Per-platform numbers need checking against the PDFs.
- No independent (non-vendor) prevalence estimate specific to CloudResearch Connect was found, apart from the ≈10% in Zhang et al. (2026) commentary.
- No non-US / non-English prevalence estimates were found (e.g. Persian-language or Iranian panels such as Porsline). This is a clear gap and a possible contribution.

## Q2. Detection approaches for LLM / agent survey responses, and their accuracy and evasion

### Takeaway
Standard attention checks and consistency checks are essentially useless against persona-conditioned LLM agents. The approaches with reported success are paradata (copy-paste detection, typing metrics, IP/user-agent/device fingerprinting), "reverse shibboleth" items that are hard for humans but easy for AI, and (vendor-claimed) proprietary authenticity checkers. A purpose-built agent can be instructed to evade reverse shibboleths, and almost no study reports validated false-positive and false-negative rates.

### Cited Findings
- **Westwood (2025) [PR]**, "The potential existential threat of large language models to online survey research", *PNAS* 122(47): e2518075122, published 20 Nov 2025, doi:10.1073/pnas.2518075122. **Verified: the paper exists.**
  - **Design.** An autonomous "synthetic respondent" with two layers: an extraction layer that reads questions, options and multimedia, and an LLM reasoning layer that generates answers.
  - **Attention checks.** **99.8% pass rate on 6,000 trials** of standard attention checks. A press release describes about 43,000 tests in total, so the 99.8% applies to attention checks specifically.
  - **Reverse shibboleths.** The agent "strategically declines **97.7%** of 'reverse shibboleth' tasks", concealing that it is not human.
  - **Implementation and cost.** Built on a ~500-word prompt using OpenAI o4-mini. Costs about **$0.05 per response vs ~$1.50** for a human.
  - **Poll manipulation.** Across seven major pre-2024-election national polls, **10–52 synthetic responses** would have flipped which candidate led, and 55–97 would have moved results outside the margin of error.
  - **Conclusion.** Existing detection methods are largely ineffective.
  - Sources: [PNAS](https://www.pnas.org/doi/10.1073/pnas.2518075122); [Semantic Scholar](https://www.semanticscholar.org/paper/The-potential-existential-threat-of-large-language-Westwood/9fc7f21ff6d8a51d50b6361287f5751cd1a89c79); [EurekAlert press release](https://www.eurekalert.org/news-releases/1106172); [404 Media](https://www.404media.co/a-researcher-made-an-ai-that-completely-breaks-the-online-surveys-scientists-rely-on/)
- **Rebuttal of Westwood (2025–26) [commentary/vendor].**
  - Survey fraud only pays at scale. Platforms that enforce one account per person make that hard.
  - The agent was judged against subjective quality checks, not against the messy, inconsistent way real people answer.
  - Sources: [Research Live opinion](https://www.research-live.com/article/opinion/the-right-safeguards-can-protect-public-opinion-polls-from-ai-pollution/id/5148723); [Verasight](https://www.verasight.io/post/solving-the-existential-threat-of-large-language-models-to-online-survey-research)
- **Martherus, Podkul, Cook & Liebowitz (2025) [PR]**, "How to detect AI-assisted interviews in online surveys", *Survey Practice* 18, doi:10.29115/SP-2025-0016. OpenAI **Operator** completed a Qualtrics survey **100 times** (12 Mar – 9 Apr 2025), with three persona prompts and one no-persona prompt.
  - **Methods that did not detect Operator:**
    - image recognition;
    - honeypot (hidden highest number), which it avoided 100% of the time;
    - "impossible activities" attention check, passed 100%;
    - prompt injection;
    - direct honesty question, where it claimed to be human 100% of the time;
    - reCAPTCHA v3.
  - **Consistency checks:** with a persona, Operator was 100%/99%/100% consistent on age, children and income (n = 71). Without a persona it was 28%/72%/78% (n = 29).
  - **Methods that did detect Operator:**
    - reverse-shibboleth items (it answered 2/3 correctly 100% of the time; on a Fortran "hello world" item it first claimed unfamiliarity, then answered);
    - **copy-paste detection** (it pasted text into open-ends even when told to type);
    - **paradata/device fingerprinting** (a narrow band of data-centre IPs, "identical or near-identical user agents").
  - **reCAPTCHA v2:** mixed result.
  - **Response-pattern signature:** over 80% of ZIP codes were 90210, 10001 or 90001, and ice-cream choices skewed to vanilla/chocolate.
  - **No human comparison group,** so there are no false-positive or false-negative rates. The authors warn that some humans can answer reverse shibboleths and may share IP ranges.
  - [Survey Practice](https://www.surveypractice.org/article/146046-how-to-detect-ai-assisted-interviews-in-online-surveys)
- **Morning Consult, AAPOR 2025 conference handout [conference, not PR]**, "Are Bots Taking Online Surveys?". Tested Operator. It passed a three-item reverse-shibboleth battery including a Fortran "hello world" item. Paste detection and reverse shibboleths were flagged as promising. — [AAPOR 2025 handout](https://aapor.confex.com/aapor/2025/mediafile/Handout/Paper4192/AAPOR-2025-Operator.pdf)
- **Zhang et al. (2026, PNAS) [PR]** (see Q1). The validated battery included **typing metrics, multipart reverse shibboleths, prompt injection and reCAPTCHA**. The five most effective tests gave a **2.4% false-positive rate on verified in-person humans**, the only human-validated false-positive figure found in this review. The authors attribute detectability to AI differing from humans in "survey–interface interactions (typing metrics) and enhanced information processing". — [PNAS](https://www.pnas.org/doi/10.1073/pnas.2606460123)
- **Prolific authenticity checker (2026) [PP, vendor].** 100% sensitivity (125/125) and 100% specificity (0/124 false positives) on an in-house test. It is proprietary and has not been independently verified. — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- **Keystroke / paste paradata.** Veselovsky et al. (2023) combined keystroke logging with a synthetic-text classifier to estimate LLM use. — [arXiv](https://arxiv.org/pdf/2306.07899). Xu & Malkin (2026) recommend "recording and analyzing keystroke data" and "crafting instructions and questions aimed at AI"; disabling copy-paste reduced LLM use but did not clearly improve quality. — [arXiv](https://arxiv.org/abs/2607.00403)
- **Reaction-time signatures (2026) [PR letter].** Westwood & Frederick report patterns consistent with AI responding in RT data from a Posner cueing task. — [PNAS](https://www.pnas.org/doi/10.1073/pnas.2535585123)
- **Statistical signatures.**
  - **Low variance:** AAPOR (2026) cites Bisbee et al. (2024) finding that synthetic respondents give "far less variable" responses than humans. — [AAPOR report](https://aapor.org/wp-content/uploads/2026/05/Responsible-AI-Integration-In-Survey-Research.pdf)
  - **Likert midpoint:** a health-survey bot study (JMIR preprint 73622, summary only) found bots "concentrated in the middle of Likert scales, whereas humans were more likely to select extreme values". — [JMIR preprint](https://preprints.jmir.org/preprint/73622)
  - **Homogenisation of open text:** Zhang, Xu & Alvero (2025) report that AI-assisted open-ended answers are more homogeneous. — [Prolific citations](https://citations.prolific.com/paper/generative-ai-meets-open-ended-survey-responses-research-participant-use-of-ai-and-homogenization)
- **Older fraud-detection reviews.** "AI-powered fraud and the erosion of online survey integrity: an analysis of 31 fraud detection strategies" (2024) [PR], on PMC11646990. — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11646990/)

### Inferences
- **Detection ranking** from the evidence above, most to least effective against agents:
  1. paradata (paste, typing cadence, device/IP fingerprint);
  2. reverse shibboleths (but an agent can be prompted to decline them, as Westwood's did 97.7% of the time);
  3. proprietary platform checkers (unverified);
  4. statistical signatures (low variance, midpoint bias, homogenised text, stereotyped answers like ZIP 90210);
  5. attention / consistency / honesty checks (ineffective).
- **Alternative paper angle.** Item-correlation or "covariance fingerprint" detection of synthetic respondents is under-studied: no study was found reporting accuracy for multivariate-structure detectors. The PBRfactor pipeline (LLM personas filling validated scales) could produce labelled synthetic data to train and test such detectors against human benchmark data. This would be a clean, defensible contribution that also matches AAPOR's call to test "correlations, joint distributions, subgroup interactions" (see Q3).
- **Dual-use.** A methods paper showing how to make synthetic respondents human-like across item correlations is, in effect, an evasion manual for survey fraud. Westwood framed his agent explicitly as a threat demonstration. A disclosed-simulation product should document safeguards: no submission to live human panels, and watermarking or labelling of outputs.

### Gaps
- No study found reporting ROC/AUC for **open-text AI detectors** (GPTZero-style) on survey open-ends with a human ground truth. False positives on non-native English writers are a known concern, but no survey-specific source was verified.
- No validated accuracy for "item-correlation fingerprint" or internal-consistency-based detectors was found.
- Lebrun, Temtsin, Vonasch & Bartneck (2024, *Frontiers*), on detecting AI-corrupted questionnaires, is often cited, but its details were not verified in this session.

## Q3. Professional standards: AAPOR, ESOMAR, MRS, Insights Association, WAPOR, ISO 20252

### Takeaway
As of December 2026, the major bodies agree on three points: (1) synthetic / AI-generated responses must be **clearly labelled and kept separate from human data**; (2) they should **not be called a "poll" or "survey"**, and no margin of error should be reported (AAPOR); (3) full replacement of human respondents is the **highest-risk** use, while pretesting or diagnostic use is acceptable. ESOMAR's formal buyer checklist covers *augmented* synthetic data only; fully synthetic data and personas are outside its scope.

### Cited Findings
- **AAPOR (May 2026) [STD, primary text read]**, Rothschild, Marlar (co-chairs), Amaya, Barari, Buskirk, Cobb, Gennai, Hillygus, Korlakai Vinayak, Krupenkin, Lee, Steiger & Webb (2026), *Responsible AI Integration in Survey Research*. Task force report "commissioned, reviewed, and accepted by the AAPOR Executive Council"; it states it does not necessarily reflect the Council's views. — [AAPOR PDF](https://aapor.org/wp-content/uploads/2026/05/Responsible-AI-Integration-In-Survey-Research.pdf)
  - **Risk.** "Synthetic responses are used to supplement or replace human respondents and pose particularly serious validity and disclosure risks if applied beyond clearly labeled pretesting, pilot work, or exploratory diagnostics." (p.4)
  - **Three uses.** (1) pre-field diagnostic testing, (2) post-field augmentation/imputation, (3) "synthetic data collection as a substitute for human respondents. Overall, synthetic responses are the most risky of the core tasks we consider." (pp.13–14)
  - **Terminology.** "some vendors now market 'samples' generated entirely from synthetic responses. This is particularly risky… we prefer using the term synthetic responses… rather than synthetic samples: the method is not a sampling design". It also says "Eliminating the human respondents is basically outside the bounds of total survey error". (p.14)
  - **Not public opinion.** "a response generated or inferred by an AI system is a model‑based approximation of what a person might say, not a direct observation of human expression… At a minimum, researchers should be transparent about and clearly distinguish between data derived from human respondents and data generated by AI systems." (p.13)
  - **Labelling rule.** "Generated responses or data that are generated, inferred or modeled through artificial intelligence (e.g., silicon responses, digital twins, synthetic responses) are not research 'participants.' Cases created in this manner and included in a purported study of public opinion must be identified as having been created through artificial intelligence. 'Poll,' 'polling,' 'survey,' and 'surveying' and other similar terms imply that the primary source of data are from human respondents. These terms should not be used to describe data created through artificial intelligence."
  - **Required disclosures (Table 4).** "the tasks for which AI was used, the number of human respondents, and validation and human oversight". **Enhanced disclosures** apply where reproducibility or audit is needed. AAPOR also provides a disclosure checklist and example vignettes (§5.1–5.2).
  - **Example disclosure language.** "A margin of error cannot be produced from synthetic responses. The use of AI-based simulated responses, along with the question prompts used to generate the data, may introduce error or bias into the findings."
  - **Evaluation frontier.** It is "shifting from… whether an LLM can match the average response to a single item toward… whether synthetic responses preserve correlations, joint distributions, subgroup interactions, and multivariate structure". Synthetic responses "frequently fail to capture the nuance, contextual grounding, and heterogeneity", especially for "marginalized groups, culturally specific concepts, and emotionally charged topics". (pp.14–15)
  - **Model drift.** Models "are continually retrained, updated, or realigned without notice", so conclusions about congruence can "quickly and dramatically vary". (p.15)
  - **Respondent AI use.** The report distinguishes (a) LLM light editing, (b) LLM augmentation, (c) "AI-automated agents as bots to complete surveys deceptively", and (d) "digital clones". Assistance "can be addressed through instructions and disclosure, while deceptive use calls for detection, process controls, and transparency". (p.15)
  - **Evaluation framework.** Four criteria: validity, performance, sensitivity (to prompt/model variation) and reliability. (p.5)
- **ESOMAR (Sept 2025) [STD, primary text read]**, *5 Topics of Discussion to Help Buyers of Augmented Synthetic Data for market research and insights*, ISBN 978-90-8347094-8. — [PDF copy hosted by IA España](https://ia-espana.org/wp-content/uploads/2026/01/ESOMAR_5_Topics_of_Discussion_to_Help_Buyers_of_Augmented_Synthetic_Data_bc665edbbd.pdf)
  - **Three categories.** (1) "Synthetic data boosting and imputation (also known as augmented synthetic data)"; (2) "Fully synthetic or whole synthetic data… The term might also be applied to digital twins"; (3) "Synthetic personas. Digital representations of a person or group of people created to mimic the behaviours, preferences, and characteristics of real people or groups."
  - **Scope.** "The scope of this framework covers the first area… and excludes the second and third." **LLM-persona products such as PBRfactor fall under the excluded categories.**
  - **The five topics.** Role of augmented synthetic data; data types; synthesis method; evaluation; use of additional information. Plus a compliance section on provenance, privacy notices, DPIA/consent, security, data ownership and input-data restrictions.
  - **Specific asks.** Buyers should request "examples of where your system produced poor or misleading results", the minimum sample size, and whether synthesis "amplif[ies] the bias in the real-world data set".
  - **Relation to the Code.** It is a companion to the *20 Questions*. It states that the 2025 ICC/ESOMAR Code "has specific requirements relevant to the use of synthetic data in terms of transparency, disclosure, provision of technical information and validation".
  - **Unverified vendor claims.** The vendor-blog claims about a "Minimum Viable Data" threshold and "15% of sample / ≥300 real respondents" rules were **not found in the primary text read** (the doc asks about minimum sample size). Treat them as unverified.
- **ESOMAR *20 Questions to help buyers of AI-based services for market research and insights* (version dated Nov 2024) [STD].** Copy hosted by Toluna. Not read in full this session. — [PDF](https://tolunacorporate.com/wp-content/uploads/2025/03/2024-11-ESOMAR-20-Questions-AI-Based-Services.pdf)
- **ICC/ESOMAR International Code (2025 revision) [STD; secondary only].** Secondary sources say it added a definition of synthetic data and requires disclosure when AI, synthetic data or synthetic personas "play a significant role" in sampling, analysis or reporting. ESOMAR's own checklist confirms the Code has synthetic-data requirements on transparency, disclosure, technical information and validation (see above). Exact Code wording was not retrieved. — [ESOMAR checklist](https://ia-espana.org/wp-content/uploads/2026/01/ESOMAR_5_Topics_of_Discussion_to_Help_Buyers_of_Augmented_Synthetic_Data_bc665edbbd.pdf); secondary: [projectbist](https://projectbist.com/blog/synthetic-data-market-research-promise-risks-honest-guide)
- **Insights Association (US) Code of Standards (2025/2026 revisions) [STD; partly secondary].**
  - A search summary reports that it defines synthetic data as "artificially generated data that simulates human-generated data", with examples including digital twins, sample boosting, synthetic personas/respondents and synthetic panel data.
  - Section 4.2 reportedly requires AI-generated data to be clearly distinguished from human-participant data in reporting.
  - IA guidance reportedly says synthetic participant use "should be fully disclosed to research buyers" and should not be presented as equivalent to human responses "without appropriate validation".
  - The PDF filename suggests Sept 2026 revisions; version history is unclear.
  - Sources: [IA Code PDF](https://7333719.fs1.hubspotusercontent-na1.net/hubfs/7333719/IA%20Code%20Sept%202026%20revisions%20final%2010-12-26.pdf); [IA "Code in Action: Synthetic Data Revisited"](https://www.insightsassociation.org/News-Updates/Articles/ArticleID/2614/Code-in-Action-Synthetic-Data-Revisited); [IA 2026 Code course](https://ia.insightsassociation.org/codeofstandards)
- **MRS (UK) [STD; secondary only].** AI guidance reportedly issued Nov 2023 and updated Apr 2025. A 2025 paper reportedly says "Organizations should disclose how synthetic data is created, what real-world data it is based on, and any assumptions made in its generation". A reported Delphi report treats synthetic participants as supplements, not replacements. **No primary MRS document was retrieved.** — secondary: [market-research-companies.in](https://www.market-research-companies.in/insights/synthetic-data-market-research)
- **Private certification (Nov 2026) [NEWS].** An independent "Synthetic Data Standard" certification announced SDX-1 guidelines. It is a private initiative, not an industry-body standard. — [EIN Presswire](https://www.einpresswire.com/article/954272739/synthetic-data-standard-launches-independent-certification-for-synthetic-research-data)
- **Pew Research Center (30 Sept 2026) [institutional research].** "Can AI Stand In for Human Survey-Takers? Not Really" (Chapekis, Lau, Bestvater, Shah, Mercer & Smith).
  - **Design.** Digital twins of American Trends Panel respondents (Wave 185, Jan 2026, N = 8,512), compared over more than 100 questions.
  - **Average absolute error.** GPT-5.1 13.1–16.0 points; GPT-5 nano 17.4; **Claude Opus 4.6 11.4 (best)**.
  - **Individual match.** Person-level match about 55%. Aggregate accuracy flatters the models through averaging.
  - **Relevance.** This is a strong external benchmark for the paper.
  - Sources: [Pew methodology](https://www.pewresearch.org/data-labs/2026/09/30/methodology-silicon-samples/); [Pew chart](https://www.pewresearch.org/chart/ai-generated-surveys-consistently-miss-results-of-human-polls/)

### Inferences
- **Product implications.**
  - Never call outputs a "survey", "poll" or "sample" (AAPOR).
  - Use "synthetic responses" / "simulated responses".
  - Report no margin of error.
  - Always state the number of human respondents (zero, if fully synthetic) and the validation performed.
  - Keep synthetic and human data separable in every deliverable (IA §4.2, AAPOR).
- **Positioning for the paper.**
  - The research uses fit pre-field diagnostics (AAPOR's lowest-risk category) or validation against human benchmarks. Substitution of human respondents is the use AAPOR flags as riskiest.
  - If the commercial use case is delivering synthetic data to clients as stand-in respondents, the paper should say plainly that this is AAPOR's highest-risk category.
- **Disclosure templates.** AAPOR's required-disclosure table and example vignettes can be adopted almost verbatim as the paper's and product's disclosure statement.

### Gaps
- **WAPOR:** no 2024–2026 statement on synthetic respondents found (not searched exhaustively).
- **ISO 20252:2019** (market, opinion and social research): no evidence of an amendment covering synthetic data. Not verified.
- **ICC/ESOMAR 2025 Code** exact synthetic-data clauses, and **MRS** primary guidance: not retrieved.
- **AAPOR Code of Professional Ethics and Practices** (the binding code, as opposed to the task-force report): not checked for whether it has formally incorporated the AI disclosure items.

## Q4. Journal and publisher policies on synthetic/LLM-simulated participants and AI-generated data

### Takeaway
No major publisher policy found addresses "LLM-simulated participants" by name. Existing generative-AI policies distinguish AI used for *writing* (disclose in an AI statement) from AI used as a *research method* (describe reproducibly in Methods: model name, version, developer). They all prohibit AI being used to "fabricate" or "invent" data, so synthetic responses must never be presented as observed data.

### Cited Findings
- **Elsevier, "Generative AI policies for journals" (page states "Policy updated December 2026") [POL, primary read].** — [Elsevier](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
  - **Scope.** The policy covers AI used "to create content for publication". "This policy does not prevent the use of AI tools in formal research design or research methods".
  - **Methods disclosure.** When AI is used in research, "the use of the tools must also be described in a reproducible manner in the Methods section… This should include the name of the model or tool, the version used, and the developer or manufacturer".
  - **Writing disclosure.** Writing assistance goes in "a separate AI declaration statement". Basic grammar and spelling checks are exempt.
  - **Fabrication.** "AI tools must not be used to fabricate results, invent or alter underlying data". Synthetic data is mentioned only in a definitional footnote.
- **APA Journals [POL; secondary summary only].**
  - When generative AI is used in drafting, it must be disclosed in the methods section and cited as software, and AI cannot be an author.
  - Authors remain responsible for accuracy and are advised "not to enter confidential research material or participant data into generative AI tools".
  - Sources: [EdTech Innovation Hub summary](https://www.edtechinnovationhub.com/news/apa-publishes-new-policy-on-generative-ai-in-scholarly-publishing-clarifying-authorship-and-disclosure-rules); [Elon conference doc](https://eloncdn.blob.core.windows.net/eu3/sites/923/2025/07/T2509.pdf)
- **Editors' panel (2026) [PP], "Generative AI in Publishing: An Editors' Panel on Ethics and Policies", arXiv:2610.10224.**
  - Hswen (editor) states research using synthetic data "should clearly disclose its use, compare it with relevant real-world data, and validate its suitability for the intended purpose".
  - The integrity question is whether authors "avoid presenting synthetic evidence as direct observation, rather than simply whether the data are synthetic".
  - [arXiv](https://arxiv.org/pdf/2610.10224)
- **ACM** (as cited in a CHI-community paper) requires researchers to be open about any LLM use, "including any pilot studies with simulated participants". — [arXiv 2409.19430](https://arxiv.org/html/2409.19430)
- **Emerging norms (2026).** A CHI 2026 workshop addressed standards and documentation for LLMs as simulated research participants, and a paper proposes risk-calibrated standards. — [arXiv 2608.17099](https://arxiv.org/pdf/2608.17099); [AIES version](https://ojs.aaai.org/index.php/AIES/article/download/43274/50834)
- **Precedent of journals publishing silicon-sample work with validation-to-humans framing:** Shrestha et al. (2024), "Beyond WEIRD: Can synthetic survey participants substitute for humans in global policy research?", *Behavioral Science & Policy* (SAGE). It found synthetic participants are suitable for preliminary piloting but recommends human studies for later-stage policy testing. — [SAGE](https://journals.sagepub.com/doi/10.1177/23794607241311793)

### Inferences
- **What the paper should do to satisfy all of these:**
  - In Methods: model name, version, provider, access date, temperature/decoding, prompts (full persona and instrument prompts in supplement/OSF).
  - A separate AI-writing declaration.
  - Explicit language that synthetic responses are model outputs, not observations.
  - Comparison against real human data (also an AAPOR requirement).
- **Preregistration.** No publisher found *requires* preregistration for silicon-sampling studies. Preregistering the human-benchmark comparisons (which scales, which metrics, which success thresholds) would pre-empt the "forking paths / prompt hacking" critique implied by AAPOR's sensitivity and reliability criteria (inference).

### Gaps
- **Nature Portfolio, Science, PNAS, Cambridge (*Political Analysis*), SAGE:** primary AI-policy text could not be retrieved (403 / login redirect). Wording must be checked directly before submission. Nature: https://www.nature.com/nature-portfolio/editorial-policies/ai ; Science: https://www.science.org/content/page/science-journals-editorial-policies .
- **POQ / JSSAM (Oxford/AAPOR):** whether they have adopted the AAPOR 2026 disclosure items as submission requirements was not verified.
- **COPE:** guidance specific to synthetic data was not found.

## Q5. Ethics / IRB positions, use of public human datasets for benchmarking, and integrity cases (2023–2026)

### Takeaway
AAPOR (2026) says AI "heightens" rather than reduces obligations to human subjects, and frames them proportionally. Nothing found classifies purely simulated participants as human subjects, but the human data used to condition or validate personas *are* covered (privacy notices, consent for secondary use, DPIA). The clearest 2026 integrity case involves an AI-company CEO's survey paper being retracted after data were withheld and a self-owned "ethics body" approved the study, not a confirmed LLM-fabrication case.

### Cited Findings
- **AAPOR 2026 §6.** "AI does not diminish researchers' ethical obligations to human subjects. Instead, it heightens them. Disclosure, consent, data protection, risk assessment, and fairness must explicitly account for AI‑enabled inference, automation, and downstream reuse… proportional safeguards, continuous reassessment, and participant‑centered design". — [AAPOR PDF](https://aapor.org/wp-content/uploads/2026/05/Responsible-AI-Integration-In-Survey-Research.pdf)
- **ESOMAR 2025 checklist on using real people's data to build synthetic data.**
  - "clear and meaningful information should be given to data subjects about the intention to collect their personal data for the subsequent generation of synthetic data".
  - Where data are anonymised first, best practice is to inform subjects of that use.
  - Risk assessment via DPIA, and consent "where necessary".
  - Buyers should ask whether policies cover "potential withdrawal of personal data, when it has subsequently been used in the creation of synthetic data".
  - Data owners "may not be comfortable with their data being processed for the production of synthetic data".
  - [ESOMAR checklist](https://ia-espana.org/wp-content/uploads/2026/01/ESOMAR_5_Topics_of_Discussion_to_Help_Buyers_of_Augmented_Synthetic_Data_bc665edbbd.pdf)
- **APA journals** advise against entering participant data into generative AI tools (secondary summary). — [EdTech Innovation Hub](https://www.edtechinnovationhub.com/news/apa-publishes-new-policy-on-generative-ai-in-scholarly-publishing-clarifying-authorship-and-disclosure-rules)
- **Integrity case: Baldeo (2026) [NEWS], *Technology, Mind, and Behavior* (APA).** — [Retraction Watch, 14 Sep 2026](https://retractionwatch.com/2026/09/14/american-psychological-association-technology-mind-behavior-sarah-baldeo-id-quotient/)
  - **The paper.** Published April 2026, promoted in an APA press release, and claiming a survey of 1,923 online adults. Retracted with a notice dated 31 Aug 2026.
  - **Concerns.** PubPeer users raised inconsistent graphs and results, "erroneous" references, and missing ethics approval.
  - **Notice wording.** "the requested transfer of both anonymized participant-level materials and analytic syntax was not authorized". The named university "formally indicated that the research was not approved, conducted, or supervised by the University".
  - **Self-owned ethics body.** The sole author is CEO of ID Quotient Advisory Group, an AI consulting firm, which also served as the approving "ethics body". A critic called this "a remarkable loophole… an author can set up a company to grant their own ethics approval".
  - **What is not established.** The data were never shown to be AI-generated; the retraction rests on refusal to share data and lack of approval.
- **Retraction scale.** An analysis of Retraction Watch's "computer-generated content" reason counts 9,161 of 66,013 retractions (13.9%) with computer-aided or computer-generated content reasons [PP]. — [Research Square](https://assets-eu.researchsquare.com/files/rs-10546212/v1/be97952a-ea63-4143-969d-0c862a59c969.pdf?c=1787883280). 205 papers from Korean institutions were retracted since 2023 for AI-generated-material issues. — [Korea JoongAng Daily](https://www.koreajoongangdaily.com/korea/false-citing-paper-retractions-come-into-focus-as-ai-hallucinations-blur-academias-vision/12978055)

### Inferences
- For a benchmark built on public human survey datasets (e.g. open replication data):
  - check each dataset's licence and terms of use;
  - check whether the original consent covered secondary use and model conditioning;
  - avoid re-identification, especially if personas are conditioned on individual-level records ("digital twins");
  - obtain an IRB/ethics determination ("not human subjects research" or exempt) from an independent institutional board, never a company-affiliated one (lesson of the Baldeo case).
- Data and code sharing are the main protection against Baldeo-type outcomes. Deposit prompts, generated synthetic datasets and analysis code openly (OSF), and share human benchmark data as their licences allow.

### Gaps
- No verified 2023–2026 retraction was found where survey data were *proven* to be LLM-fabricated. Searching the Retraction Watch database directly (reason = "computer-generated content" + "survey") is recommended.
- No US OHRP or institutional IRB guidance specific to "simulated participants" was found.

## Q6. Conflict-of-interest norms for authors who commercialise the method

### Takeaway
No source specific to silicon sampling was found, but the two most-discussed 2026 cases both turn on undisclosed or under-scrutinised commercial interest. Prolific-employed authors published a reassuring "not yet" bot study using a proprietary, unverifiable tool. An AI-company CEO's survey paper was approved by her own company's "ethics body". For a paper written by the product's developers, full COI disclosure and independent, reproducible validation are the expected minimum.

### Cited Findings
- **Prolific "not yet" preprint (2026).** It was funded by Prolific, two authors are Prolific employees and one is a former adviser. A critic noted Prolific's financial stake and said claims cannot be verified because the checker is unavailable to outside researchers. A reader comment criticised coverage for not prominently disclosing company ties. — [Retraction Watch](https://retractionwatch.com/2026/04/30/are-ai-chatbots-infiltrating-online-survey-data-not-yet-says-new-study/)
- **Baldeo / ID Quotient (2026).** Author-owned company acted as the ethics approver, and the data were withheld. — [Retraction Watch](https://retractionwatch.com/2026/09/14/american-psychological-association-technology-mind-behavior-sarah-baldeo-id-quotient/)
- **ESOMAR (2025) on supplier claims.** Answers to the checklist "are their responsibility and do not reflect the views of ESOMAR". It asks suppliers for failure cases, implying buyers should discount unvalidated vendor claims. — [ESOMAR checklist](https://ia-espana.org/wp-content/uploads/2026/01/ESOMAR_5_Topics_of_Discussion_to_Help_Buyers_of_Augmented_Synthetic_Data_bc665edbbd.pdf)
- **AAPOR 2026 example disclosure.** The template names the product ("[insert product name]'s AI-driver simulation methods") and links to "documentation… including prior validation work". This presupposes vendor documentation is disclosed. — [AAPOR PDF](https://aapor.org/wp-content/uploads/2026/05/Responsible-AI-Integration-In-Survey-Research.pdf)

### Inferences
- For a Q1 submission by authors who sell the method, expected minimum practice is:
  - a competing-interests statement naming the company, ownership/equity and revenue;
  - open release of the code, prompts and synthetic outputs needed to reproduce headline results, so the evidence does not depend on a proprietary black box;
  - pre-specified human benchmarks;
  - reporting failure cases (the ESOMAR ask);
  - ideally an independent co-author or external replication.
- Reporting where the method fails is a credibility asset given the Prolific precedent. Pew (2026) and AAPOR (2026) both emphasise failure modes (subgroups, emotionally charged topics, individual-level match about 55%).

### Gaps
- ICMJE / COPE wording on financial competing interests, and the specific competing-interest forms of target journals, were not retrieved this session. They should be checked directly (e.g. ICMJE disclosure form; Nature "Competing interests" policy; PNAS COI policy).
