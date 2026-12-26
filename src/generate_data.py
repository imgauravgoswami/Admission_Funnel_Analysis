"""Simulate 12 weeks of admissions data for a made-up business programme.

Nothing here is real: people, phone numbers (all start 00000), campaigns, spend and
conversion rates are invented. The seed is fixed, so every run gives the same data.
The export deliberately contains the problems a real one has: people who submit a form
twice, leads that never reach the CRM, wrong source tags and mixed phone formats.
"""
import csv, json, random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = datetime(2026, 9, 7)          # Monday, week 1
WEEKS, EXPERIMENT_FROM_WEEK = 12, 7
rng = random.Random(42)

# campaign: channel, weekly spend (INR), weekly visits, visit->lead, P(qualified | contacted)
CAMPAIGNS = {
    "Meta - Broad":         ("Meta Ads",   90000, 2600, .034, .22),
    "Meta - Lookalike":     ("Meta Ads",   60000, 1300, .036, .36),
    "Google - Brand":       ("Google Ads", 25000,  420, .090, .58),
    "Google - Generic":     ("Google Ads", 70000,  900, .045, .44),
    "LinkedIn - Graduates": ("LinkedIn",   50000,  380, .042, .50),
    "Organic":              ("Organic",        0,  900, .040, .46),
    "Referral":             ("Referral",       0,  160, .120, .62),
}
P_APPLY, P_PAY = .48, .36             # given qualified / given applied
P_CONTACT = [(1, .80), (4, .72), (24, .60), (10**6, .45)]   # by hours to first call


def phone_format(digits):
    return rng.choice([f"+91 {digits[:5]} {digits[5:]}", digits, f"+91-{digits}", f"{digits[:5]}-{digits[5:]}"])


def call_delay(group):
    if group == "Fast call":          # target: first call within 1 hour (not always met)
        return rng.uniform(.1, 1) if rng.random() < .82 else rng.uniform(1, 10)
    return rng.choices([rng.uniform(.2, 1), rng.uniform(1, 4), rng.uniform(4, 24), rng.uniform(24, 72)],
                       [12, 23, 40, 25])[0]


def main():
    traffic, ads, crm = [], [], []
    truth = {"duplicate": 0, "missing": 0, "wrong_source": 0}
    person = 0
    for week in range(1, WEEKS + 1):
        monday = START + timedelta(weeks=week - 1)
        for camp, (channel, spend, visits, cvr, p_qual) in CAMPAIGNS.items():
            v = round(visits * rng.uniform(.88, 1.12))
            traffic.append([week, monday.date(), channel, camp, v, round(spend * rng.uniform(.94, 1.06))])
            for _ in range(sum(rng.random() < cvr for _ in range(v))):
                person += 1
                digits = f"00000{person:05d}"
                created = monday + timedelta(minutes=rng.randrange(7 * 24 * 60 - 60))
                paid_media = spend > 0
                if paid_media:
                    ads.append([created, channel, camp, phone_format(digits)])
                    if rng.random() < .05:
                        truth["duplicate"] += 1
                        ads.append([created + timedelta(minutes=rng.randrange(5, 2880)), channel, camp, phone_format(digits)])
                    if rng.random() < .04:
                        truth["missing"] += 1
                        continue
                crm_channel, crm_camp = channel, camp
                if paid_media and rng.random() < .05:
                    truth["wrong_source"] += 1
                    crm_channel = crm_camp = "Organic"
                group = rng.choice(["Fast call", "Usual queue"]) if week >= EXPERIMENT_FROM_WEEK else ""
                delay = call_delay(group)
                called = created + timedelta(hours=delay)
                contacted = qualified = applied = paid = None
                if rng.random() < next(p for h, p in P_CONTACT if delay <= h):
                    contacted = called
                    if rng.random() < p_qual:
                        qualified = contacted + timedelta(hours=rng.uniform(1, 72))
                        if rng.random() < P_APPLY:
                            applied = qualified + timedelta(days=rng.uniform(1, 8))
                            if rng.random() < P_PAY:
                                paid = applied + timedelta(days=rng.uniform(2, 7))
                crm.append([created, phone_format(digits), crm_channel, crm_camp, group,
                            called, contacted, qualified, applied, paid])
    ads.sort(key=lambda r: r[0]); crm.sort(key=lambda r: r[0])

    def write(name, head, rows, prefix=None):
        with open(ROOT / "data" / name, "w", newline="") as f:
            w = csv.writer(f); w.writerow(head)
            for i, r in enumerate(rows, 1):
                r = [x.strftime("%Y-%m-%d %H:%M:%S") if isinstance(x, datetime) else x for x in r]
                w.writerow(([f"{prefix}{i:05d}"] if prefix else []) + r)
    write("traffic_spend.csv", ["week", "week_start", "channel", "campaign", "visits", "spend"], traffic)
    write("ad_platform_leads.csv", ["ad_lead_id", "submitted_at", "channel", "campaign", "phone"], ads, "AD")
    write("crm_leads.csv", ["lead_id", "created_at", "phone", "channel", "campaign", "test_group", "first_call_at",
                            "contacted_at", "qualified_at", "applied_at", "paid_at"], crm, "CRM")
    (ROOT / "data" / "planted_errors.json").write_text(json.dumps(truth, indent=1))
    print(len(traffic), "traffic rows,", len(ads), "ad leads,", len(crm), "CRM leads,", truth)


main()
