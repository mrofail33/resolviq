# Access-scoped help desk retrieval lab

AI-assisted portfolio extension, isolated from the original application.

## Architecture and scope

Trusted caller role -> document filtering -> token-overlap retrieval -> extractive answer or escalation. The role must come from authenticated server-side identity when integrated; this isolated module does not provide authentication. No LLM calls, real data or production integration. The small fixture is a regression suite, not a general measure of accuracy or prompt-injection resistance.

## Reproduce locally

Python 3.11+ in an isolated environment. No third-party packages needed. 

```sh
python lab.py
python -m unittest -v
```

See the checked-in results and test results for the local run. No live services were created.

## Interview exercise

Run the tests, explain each data flow and failure case, then modify a rule or metric, add a test and explain the limitations before representing the project as a demonstrated skill.
