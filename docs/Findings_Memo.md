# Memo: where the admissions funnel loses people

**From:** Gaurav Goswami
**Data:** simulated. 12 weeks, 79,291 visits, 3,220 CRM leads, ₹35.2 lakh ad spend. These are not real results.

## Recommendations
1. **Call every new lead within an hour.** In a randomised test, 15.5% of fast-call leads applied, against 10.1% in the usual queue.
2. **Judge campaigns on cost per qualified lead, not cost per lead.** The two rankings disagree for three of the five campaigns.
3. **Fix the hand-off from ad platforms to the CRM.** 124 people who filled in a form never reached a counsellor.

## 1. The funnel
| Stage | People | % of previous stage |
|---|---|---|
| Visits | 79,291 | |
| Leads | 3,220 | 4.1% |
| Contacted | 2,078 | 64.5% |
| Qualified | 831 | 40.0% |
| Applied | 421 | 50.7% |
| Paid | 145 | 34.4% |

After someone becomes a lead, applied to paid is the weakest step. The data doesn't say why, so the next step is to interview applicants who didn't pay.

## 2. Calling faster
| Group | Leads | Called within 1h | Contacted | Applied |
|---|---|---|---|---|
| Fast call | 843 | 80.8% | 76.9% | 15.5% |
| Usual queue | 791 | 12.4% | 58.8% | 10.1% |

The application rate is 5.4 points higher (95% range: 2.2 to 8.7 points, p = 0.001). Leads were assigned at random, so the difference isn't down to counsellors calling the best leads first. The older data shows a similar pattern but can't prove it.

Before rolling this out, check that counsellors have the capacity for it, including evenings and weekends.

## 3. Campaigns
| Campaign | Cost per lead | Lead to qualified | Cost per qualified lead | Payments |
|---|---|---|---|---|
| Google - Brand | ₹783 | 37.8% | ₹2,069 | 27 |
| Meta - Lookalike | ₹1,498 | 24.2% | ₹6,186 | 16 |
| Google - Generic | ₹1,879 | 27.6% | ₹6,808 | 27 |
| Meta - Broad | ₹1,128 | 14.8% | ₹7,601 | 31 |
| LinkedIn - Graduates | ₹3,313 | 30.2% | ₹10,963 | 8 |

- **Meta - Broad** looks cheap (2nd on cost per lead) but drops to 4th on cost per qualified lead.
- **I wouldn't cut it yet.** Its cost per application is about the same as Lookalike and Google Generic, and payments per campaign (8 to 31) are too few to compare reliably.
- **Google - Brand** is cheapest, but only people already searching for the programme see it, so more budget won't scale it at the same cost.

## 4. Ad platforms vs the CRM
Of 2,808 ad platform leads, 86.9% match the CRM cleanly. The rest are 128 duplicates, 124 missing from the CRM and 117 with the wrong source. The missing leads cost about ₹1.57 lakh to acquire.

## Limits
- The fast-call effect and the campaign quality differences were built into the simulated data. The project shows the method, not a discovery.
- Wrongly tagged leads count as Organic, so paid campaigns look slightly worse than they are.
- The P&L tab uses made-up fees and costs.
