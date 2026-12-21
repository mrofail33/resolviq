# Service desk retrieval and escalation benchmark

[Threshold results and errors](benchmark.json) · [Test log](verification.txt) · [Original role fixtures](lab.py)

This AI-assisted offline experiment asks whether a service desk can return a suitable reference without making a model call. Nine short articles summarize the author's repository READMEs. Each result links to its repository. A trusted caller supplies the role. The guest index excludes three simulated staff references before fitting TF-IDF. All underlying repository material is public.

## Run locally

Use a clean Python 3.12 environment in this directory.

    pip install -r requirements.txt
    python -m unittest discover -v
    python desk.py
    python -c "from desk import Desk; print(Desk('guest').reply('What if Redis is unavailable?'))"

## Decision

At a 0.15 cosine cutoff, the expected article ranked first for all 18 answerable examples and all six unrelated examples escalated. At 0.35, five relevant questions lost their match. The 0.05 result ties 0.15 on this set. Keep 0.15 as an experimental default and collect ambiguous cases before tuning further. The benchmark logs all mistakes, then times 240 warm local lookups. It excludes startup, network and model generation. Timing depends on the host.

The questions were written with knowledge of the small corpus. They measure regression behavior and source selection only. Returning a relevant article does not guarantee it resolves a question. The original 29-case fixture suite is separate. There is no live identity provider or LLM in this extension. Never accept a role directly from an untrusted request.
