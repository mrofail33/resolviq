"""Source-linked extractive service desk. No remote calls or credentials."""

import json
from time import perf_counter
from statistics import median
from sklearn.feature_extraction.text import TfidfVectorizer

# Short original summaries from the nine project READMEs, reviewed Dec 2026.
DOCS = {
    "seatbid": "Ticket listings are visible after approval. Checkout and bidding are disabled during pre-launch.",
    "ticket-queue-service": "Tickets have response deadlines of 4 hours for P1, 8 for P2, 24 for P3 and 72 for P4. Overdue tickets are checked every minute.",
    "url-shortener-analytics-service": "Short link redirects fall back to PostgreSQL if Redis is unavailable or the cache entry is malformed. The stats endpoint reports clicks.",
    "cloud-security-monitor": "The CloudTrail monitor flags IAM permission changes, access key changes, security group edits and failed sign-ins for human review.",
    "nyc-data-pipeline": "NYC 311 requests with duplicate identifiers or invalid creation dates go into a reject file with reasons.",
    "fraud-detection-ml-system": "The random forest caught 84 of 98 fraud cases with 38 false alarms in the held-out credit card test split.",
    "trading-algorithms": "Trade reconciliation compares synthetic executions with clearing records, flags breaks and calculates FIFO profit and loss.",
    "resolviq": "Upload a receipt or denial letter to prepare a dispute checklist and draft complaint. Check the evidence and deadlines before submitting.",
    "helpdesk-companion": "The assistant cites support articles and escalates unanswered questions to a person. The free demo can take a minute on first load.",
}
STAFF = {"ticket-queue-service", "cloud-security-monitor", "trading-algorithms"}
CASES = [
    ("Can I use checkout for ticket listings?", "seatbid"),
    ("Is bidding enabled at pre-launch?", "seatbid"),
    ("What is the deadline for P1 tickets?", "ticket-queue-service"),
    ("When are overdue tickets checked?", "ticket-queue-service"),
    ("What happens when Redis is unavailable?", "url-shortener-analytics-service"),
    ("Where do I find short link clicks?", "url-shortener-analytics-service"),
    ("Does CloudTrail flag IAM changes?", "cloud-security-monitor"),
    ("Who reviews access key changes?", "cloud-security-monitor"),
    ("Where do duplicate 311 requests go?", "nyc-data-pipeline"),
    ("What happens to invalid creation dates?", "nyc-data-pipeline"),
    ("How many cases did the random forest catch?", "fraud-detection-ml-system"),
    ("How many false alarms on credit cards?", "fraud-detection-ml-system"),
    ("What does reconciliation compare?", "trading-algorithms"),
    ("How is FIFO profit calculated?", "trading-algorithms"),
    ("Can I upload a denial letter?", "resolviq"),
    ("Who drafts my dispute complaint?", "resolviq"),
    ("Why is the demo slow on first load?", "helpdesk-companion"),
    ("What if support articles cannot answer?", "helpdesk-companion"),
    ("Can I book a hotel?", None),
    ("What is my balance?", None),
    ("Renew a passport", None),
    ("Is the cafeteria open?", None),
    ("What is the weather?", None),
    ("Who issues payroll checks?", None),
]


class Desk:
    def __init__(self, role):
        self.keys = [
            k for k in DOCS if role == "staff" or (role == "guest" and k not in STAFF)
        ]
        if self.keys:
            self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            self.index = self.vectorizer.fit_transform([DOCS[k] for k in self.keys])

    def search(self, question, threshold=0.15):
        if not self.keys or not isinstance(question, str) or len(question) > 500:
            return []
        vector = self.vectorizer.transform([question])
        scores = (self.index @ vector.T).toarray().ravel()
        return [self.keys[i] for i in scores.argsort()[::-1] if scores[i] >= threshold][
            :3
        ]

    def reply(self, question):
        hits = self.search(question)
        if not hits:
            return {"action": "escalate"}
        key = hits[0]
        return {
            "action": "show article",
            "excerpt": DOCS[key],
            "source": "https://github.com/mrofail33/" + key + "#readme",
        }


def evaluate():
    desk = Desk("staff")
    report = []
    for threshold in (0.05, 0.15, 0.25, 0.35):
        hits = wrong = declines = 0
        failures = []
        for q, expected in CASES:
            results = desk.search(q, threshold)
            first = results[0] if results else None
            hits += int(first == expected and expected is not None)
            wrong += int(first is not None and first != expected)
            declines += int(first is None and expected is None)
            if first != expected:
                failures.append({"query": q, "expected": expected, "returned": first})
        report.append(
            dict(
                threshold=threshold,
                top_one_correct=hits,
                correct_escalations=declines,
                wrong_articles=wrong,
                errors=failures,
            )
        )
    times = []
    for q, _ in CASES * 10:
        start = perf_counter()
        desk.reply(q)
        times.append((perf_counter() - start) * 1000)
    return dict(
        answerable=18,
        unsupported=6,
        thresholds=report,
        warm_queries=len(times),
        median_ms=round(median(times), 3),
        p95_ms=round(sorted(times)[227], 3),
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
