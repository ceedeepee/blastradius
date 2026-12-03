# BlastRadius

Change-impact context for coding agents, built on Relate by Neo4j (an embedded graph database: no server, no Docker).

BlastRadius parses a Python repo into a graph of `Module`, `Function` and test nodes, with `IMPORTS`, `DEFINES` and `CALLS` edges. Before an agent edits code, it can ask three questions as JSON tools:

- `impacted_tests <module.func>`: the tests that reach the function through any chain of calls (`[:CALLS*1..8]`)
- `impacted_modules <module>`: everything that imports the module, directly or indirectly
- `untested`: functions that no test reaches

## Setup
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
    .venv/bin/python -m pytest
    .venv/bin/python -m blastradius.core sample impacted_tests app.pricing.base_price
