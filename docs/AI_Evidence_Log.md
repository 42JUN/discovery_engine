
Last updated 13 December 2026

## Summary

The engine codes public conversations about home services against a metric tree, corrects for who tends to post, and ranks the opportunity areas a customer-side product could move. The pilot run coded 71 items from 45 public pages: 59 are customer voice and 12 are company or analyst context.

The pilot's headline: before correction, "job done badly" is the top theme, at 37% of customer posts. After re-weighting reviews to the platform's real star mix (95% of ratings are 4–5★), it falls to about 1% of customers. The top customer-side opportunities then become **planned cadence** (the next need is recognised in time) and the **local default** (Urban Company is not the first call for the next need).

The pilot is directional. After re-weighting, the effective sample of reviews is about 12. The deployed engine adds App Store, Reddit and YouTube at scale.

| Deliverable | Link |
| --- | --- |
| Discovery engine, live | [https://02discoveryengine-5zc9qxmadhmwnayuevg2rv.streamlit.app/](https://02discoveryengine-5zc9qxmadhmwnayuevg2rv.streamlit.app/) |
| HouseCheck MVP, live | [https://03mvphousecheck-a9zkyh44keonhyun3tggbj.streamlit.app/](https://03mvphousecheck-a9zkyh44keonhyun3tggbj.streamlit.app/) |
| This evidence log | [https://02discoveryengine-5zc9qxmadhmwnayuevg2rv.streamlit.app/AI_Evidence_Log](https://02discoveryengine-5zc9qxmadhmwnayuevg2rv.streamlit.app/AI_Evidence_Log) |
| Code | In the repository behind each app (`discovery-engine/`, `mvp-housecheck/`) |

## Sources and volume

The pilot coded 71 items from 45 public pages, read between 8 and 11 December 2026. Text in the dataset is a short paraphrase with the source URL, so every item can be checked.

| Source | How it was reached | Pages | Items coded | Lens | At scale in the deployed engine |
| --- | --- | --- | --- | --- | --- |
| Reviews on Urban Company's public service pages (AC, cleaning, plumbing, electrical, salon; 9 cities) | Public web pages | 25 | 27 | Review | Paste or CSV |
| Trustpilot (Urban Company listings) | Public web pages | 8 | 11 | Review | Paste or CSV |
| App Store India | Public listing page | 1 | 8 | Review | Apple public RSS, up to 500 reviews |
| Google Play India | Public listing, plus a third-party preview of recent reviews | 2 | 5 | Review | Optional, off by default (Google's terms) |
| Complaint forum comments | Public page | 1 | 1 | Review | Paste or CSV |
| Forums: TechEnclave AC thread, NoBroker forum | Public pages | 3 | 7 | Community | Paste or CSV |
| Reddit city subreddits | Blocked from the pilot environment | 0 | 0 | Community | Official API |
| YouTube comments | Not reachable from the pilot environment | 0 | 0 | Community | YouTube Data API v3 |
| Urban Company Q2 FY27 shareholder letter and earnings-call transcript | NSE filings | 2 | 5 | Context | PDF upload |
| Kotak Institutional Equities report (Feb 2026) | Public PDF | 1 | 5 | Context | PDF upload |
| News and an external survey (US benchmark) | Public pages | 2 | 2 | Context | Paste |
| **Total** |  | **45** | **71** |  |  |

Customer-voice items by category: AC and appliances 19, cleaning 16, plumbing, electrical and carpentry 7, InstaHelp 6, salon 3, water purifier 2, unstated 6.

Nothing was collected from Urban Company's app or from any logged-in page. Phone numbers, emails, invoice numbers, PIN codes and flat numbers are stripped before storage.

## How the engine works

Every reason a customer gives is coded to one node of the metric tree, so each theme turns into "which part of the 90-day repeat rate does this move".

1. **Collect** from permitted public routes (table above).
2. **Clean**: strip personal details, remove near-duplicates by text hash, drop posts that mention no home service.
3. **Code** each post with an LLM through a forced JSON tool call (the pilot was coded with Claude; the deployed engine uses whichever key is set: free Google Gemini or Groq, or Claude): customer voice or not, category, city, sentiment band, stance (rebooked, intends to, conditional, switched to local, churned...), reason codes, trigger (planned, reactive, occasion, life event), alternative used, household cues, whether anything went wrong, the 20-word evidence span, and confidence. A star rating, when present, overrides the model's sentiment guess.
4. **Correct for who posts** (two biases, below).
5. **Quantify**: share of customers per theme, with Wilson 95% intervals on the effective sample.
6. **Score opportunities** with the formula below and compare them across category, city, trigger and alternative.
7. **Validate** against a 20-item hand-labelled golden set, and later against the interview notes, which are pasted in as source type `interview` and coded the same way.
8. **Ask**: for each research question in the brief, retrieve the coded items and have the LLM answer with item-ID citations, saying when the evidence is thin or one-sided.

| Metric-tree node | What it means | Example codes |
| --- | --- | --- |
| N: need arises in the 90 days | Something in the home needs doing | no need yet, occasion-driven |
| R: need recognised and acted on in time | The customer notices and plans it | planned cadence, need unnoticed, advice valued |
| C: Urban Company considered | UC comes to mind for this need | local default, didn't know UC does it |
| S: UC chosen over the alternative | UC wins the choice | same-professional attachment, DIY, price feel, scope unclear |
| F: booking completes validly | No redo, refund or cancellation | job done badly, no-show, couldn't judge the job |

**Bias 1: unhappy customers post more.** In the pilot, 61% of customer posts are negative. On the platform's own public star histograms (three service pages, about 2.0 million ratings), only 3.5% of ratings are 1–2★. Review-type posts are re-weighted to that mix (post-stratification by sentiment band). Raw and corrected shares are always shown side by side.

**Bias 2: people who drift away leave no trace.** Community posts (forums, Reddit, YouTube) form a second lens that is not star-weighted: they come from people choosing where to go next, including non-users and quiet leavers. Posts where someone left or hedged although nothing went wrong are pulled out as a silent-churn proxy. Themes that show up only in company or analyst data are flagged for the interviews, not counted as customer voice.

**Opportunity score.** Reach is the average of the star-weighted review share and the community share. In-scope is 1.0 when a customer-side product can act on the theme without touching prices, offers, memberships or professionals, else 0.2, scaled up by the share of posts where nothing went wrong. Confidence rises with the number of distinct source types and with company or analyst support.

@@FORMULA@@

## Pilot results

Read raw, public posts point at service failures, which a customer-side product cannot fix and which describe few of Urban Company's customers. Corrected, the leading themes are about *what happens next* in the home: whether the next need is planned, and who gets the call.

@@CHART@@

| Opportunity area | Metric-tree node | Score index |
| --- | --- | --- |
| Books on a planned schedule (the next need is recognised in time) | R | 100 |
| Local guy, building staff or neighbour is the default | C | 68 |
| Could not judge whether the job was done right | F | 20 |
| Feels expensive, thinks twice (out of scope: pricing) | S | 16 |
| Does it themselves | S | 11 |
| Wants the same professional (mostly out of scope: professionals) | S | 10 |

The two leaders sit on the R and C nodes, where a customer-side product can act without touching price or professionals. That is where the interviews dig.

## Golden set

Twenty items, chosen to span every source type, five categories and every stance, are labelled by hand and compared with the engine. The agreement figures below stay blank until the hand labels exist: they cannot be filled by the same AI that did the coding.

**Protocol**

1. Download `golden_set_template.csv` from the engine's *Golden set* tab. It holds only the ID, source and text.
2. Label the six fields from the codebook (stance, category, nothing went wrong, trigger, alternative, reasons) without opening the engine's codes.
3. In the deployed engine, re-code the 20 items with the live model, upload your file, and record the numbers below. Run it a second time to check the model is stable.
4. For each disagreement, decide who was right and note why in the last table.

| ID | Item (paraphrased) | Source |
| --- | --- | --- |
| V02 | Two ACs serviced in 30 minutes, no readings; felt like a local service | [UC AC page, Delhi NCR](https://urbancompany.com/delhi-ncr-ac-service) |
| V03 | Will call local mechanics for servicing from now on | [UC AC page, Kolkata](https://www.urbancompany.com/kolkata-ac-service-repair-karunamoyee) |
| V07 | Booked AC service again because last visit went well | [UC AC page, Hyderabad](https://urbancompany.com/hyderabad-ac-service-repair-chudi-bazaar) |
| V09 | UC plumber suggested the apartment's maintenance plumber for quick fixes | [UC plumber page, Bengaluru](https://www.urbancompany.com/ar/bangalore-plumbers-chikkabanavara) |
| V11 | Skipped the usual local electrician for UC this time and regretted it | [UC electrician page, Bengaluru](https://urbancompany.com/bangalore-electricians-jalahalli) |
| V14 | Took a plan of two deep cleans a year; worth it | [UC cleaning page, Bengaluru](https://www.urbancompany.com/bangalore-professional-home-cleaning-hongasandra) |
| V18 | Would like the same cleaner again | [UC cleaning page, Bengaluru](https://www.urbancompany.com/bangalore-professional-home-cleaning-richards-town) |
| V24 | Team suggested how to keep the home in shape; would book again | [UC cleaning page, Bengaluru](https://www.urbancompany.com/bangalore-professional-home-cleaning-suddaguntapalya-c-v-raman-nagar) |
| V29 | Two-year customer; purifier warranty visit never assigned | [Trustpilot](https://nl-be.trustpilot.com/review/www.urbancompany.com) |
| V33 | On the second AC service, told last year's gas refill was not needed | [Trustpilot](https://ca.trustpilot.com/review/www.urbancompany.com) |
| V37 | Paid for a deep clean, got a basic one twice; elderly parents couldn't check | [Trustpilot](https://br.trustpilot.com/review/www.urbancompany.com) |
| V39 | Moved city; locality not served, so will stop using UC everywhere | [App Store India](https://apps.apple.com/in/app/urban-company-home-services/id1032480595?see-all=reviews) |
| V42 | InstaHelp pricier, but other UC services are good | [App Store India](https://apps.apple.com/in/app/urban-company-home-services/id1032480595?see-all=reviews) |
| V46 | Poor cleaning; recommends local vendors | [App Store India](https://apps.apple.com/in/app/urban-company-home-services/id1032480595?see-all=reviews) |
| V50 | Good but costly, so thinks hard before each booking | [Google Play via Kimola preview](https://kimola.com/reports/insightful-urban-company-feedback-report-google-play-en-157520) |
| V51 | Extra charge for a part not mentioned up front | [Google Play via Kimola preview](https://kimola.com/reports/insightful-urban-company-feedback-report-google-play-en-157520) |
| V53 | Would use UC only with a top-rated technician | [TechEnclave](https://techenclave.com/t/ac-foam-cleaning-service-by-urbancompany/270439) |
| V54 | Recommends a local technician once a year before summer | [TechEnclave](https://techenclave.com/t/ac-foam-cleaning-service-by-urbancompany/270439) |
| V57 | Compared two apps for cleaning, picked the other | [NoBroker forum](https://www.nobroker.in/forum/how-do-i-find-the-best-cleaning-service/) |
| V58 | Local technicians cheaper and quicker; branded more dependable | [NoBroker forum](https://www.nobroker.in/forum/which-is-better-for-ac-gas-refill-a-local-technician-or-a-branded-service-provider/) |

**Agreement (fill after labelling)**

| Field | Accuracy | Cohen's kappa | Notes |
| --- | --- | --- | --- |
| Stance |  |  |  |
| Nothing went wrong |  |  |  |
| Category |  |  |  |
| Trigger |  |  |  |
| Alternative |  |  |  |
| Reason codes (mean Jaccard) |  |  |  |

Items to watch, because the codebook allows two readings: V09 (a referral away from UC, or a neutral tip?), V33 (billing surprise, or a verification gap?), V42 (churn, or a conditional stay?), V53 (conditional rebook, or verification gap?) and V58 (a general opinion, not a personal booking).

**Where the engine failed (fill after labelling)**

| ID | Field | Engine said | You said | Who was right, and why |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## Where AI output was rejected or corrected

**1. One clean "repeat share" number.** AI search summaries offered 82% (FY25), about 86% (Q1 FY26, from an IPO note) and 84% as Urban Company's repeat-customer share of NTV, each stated as current. All three were rejected as stated, and the figure was traced to its source: a Kotak Institutional Equities exhibit shows 72.1% (FY22) rising to 84.2% (nine months of FY26). The latest shareholder letter (Q2 FY27) gives no repeat share at all, so the deck cites 84.2% with its period, not as today's number. [Kotak report](https://bsmedia.business-standard.com/_media/bs/data/market-reports/equity-brokertips/2026-02/17721943850.94815000.pdf), [Q2 FY27 letter](https://nsearchives.nseindia.com/corporate/URBANCO_16102026160706_Urban_Company_Shareholders_Letter_Q2_FY27.pdf).

**2. Reviews of the wrong company.** Searches for Urban Company reviews returned "Urban | Massage & beauty at home" (a separate UK company), an Australian Urban Company listing, and UrbanPro (a tutoring marketplace). A summariser merges these without comment. Every non-India listing and every other company was dropped; only reviews whose text or page ties them to Urban Company's Indian services were coded.

**3. The engine's first scoring was wrong.** The first version re-weighted *all* customer posts by star band. Forum posts carry no stars, so they were almost erased, and "came back because the last job went well" ranked as the top opportunity, which is an outcome, not a lever. The fix split the data into a review lens (star-weighted) and a community lens (not weighted), and took outcome codes out of the opportunity ranking. The tests in the engine's code now check both rules.

Also excluded: a third-party "AI feedback report" on Google Play reviews, because it rests on 30 reviews with only 6 visible (two of those are kept as single items, not as prevalence); and Urban Company's own marketing copy on its service pages, which sits beside real reviews but is not customer voice.

## Limitations and what the interviews must close

The pilot shows direction, not size: 59 customer-voice items, an effective review sample of about 12 after re-weighting, and a community lens of 7 posts.

- **No Reddit or YouTube in the pilot.** Both were unreachable from the pilot environment. The deployed engine reads them through their official APIs; rerun the Insights tab after collecting them.
- **Coder and codebook share a designer.** The same AI drafted the codebook and coded the pilot, so it may agree with itself. The hand-labelled golden set is the check.
- **Star mix from three pages.** The correction uses about 2.0 million ratings from three service pages (electrician, AC, cleaning). Other categories or cities may differ.
- **The quiet leavers are still missing.** Two of the most plausible reasons for not rebooking, a need that went unnoticed and not thinking of Urban Company for a different job, never appear in customer posts. They show up only in context data: the 2018 cohort used 1.25 categories in its first year ([Kotak](https://bsmedia.business-standard.com/_media/bs/data/market-reports/equity-brokertips/2026-02/17721943850.94815000.pdf)), and in a US survey 56% acted on their last maintenance task only after something looked wrong ([Nextdoor](https://blog.nextdoor.com/new-research-from-nextdoor-and-groundworks-homeowners-know-maintenance-matters-and-most-still-wait-too-long)).

The interviews therefore test three hypotheses, each with a way to be wrong:

1. **H1, the next need goes unnoticed.** Non-returners had a care need in the 90 days (AC before summer, pest control, tank, purifier) that they noticed late or not at all. *Refuted if* most say nothing at home needed doing.
2. **H2, Urban Company is not the default for the next, different job.** When a small reactive job came up, they went to building staff, a neighbour's contact or "the local guy" without considering UC. *Refuted if* they considered UC and rejected it on price or quality.
3. **H3, people can't judge the job, so trust stays with a person, not the platform.** *Refuted if* returners and non-returners describe judging the job equally well.
