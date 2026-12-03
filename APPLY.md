# APPLY: Relate by Neo4j Hackathon 2026 (lead f5c1d595ad6)

**Deadline: Fri 2026-12-11, 6:00 PM PST.** Judging closes Dec 16; winners are announced Dec 17.
Page: https://relate.devpost.com/ (rules were confirmed from Neo4j's announcement; the Devpost page itself was not opened)
Prizes are hardware: 1st Mac Studio M5 Max, 2nd Mac mini M6 32GB, 3rd Mac mini M6 16GB, plus a community vote favorite.
Requirements: a description of the use case, a PUBLIC GitHub repo with a setup README, a 1-2 minute demo video, and working code. The work must be new.
Judging (equal weight): creativity, usefulness, completeness, clarity, use of connected context, and use of AI/agentic features.

## Drake's steps
1. Register at relate.devpost.com and accept the official rules (check eligibility and country there).
2. Make a public GitHub repo and push this folder (`git push`). I did not push anything.
3. Optional, raises the agentic score: wire `blastradius.core.main` up as a tool for Claude Code or MCP.
4. Record the video from the script below and upload it to YouTube as unlisted.
5. Fill in the Devpost form with the text below, the repo link and the video link, then submit before Dec 11 6 PM PST.

## Devpost text
**BlastRadius: know what breaks before your agent touches it.**
Coding agents edit code without knowing its connected context: which tests cover a function, and which modules depend on it. BlastRadius turns a Python repo into a graph in Relate's embedded database: modules, functions and tests, with IMPORTS/DEFINES/CALLS edges. Agents call three tools (impacted_tests, impacted_modules, untested). Each one answers with a single variable-length Cypher traversal. Everything runs locally, in memory, with no server.
Built with: Python, Relate (relate-db), Cypher, ast.

## Video script (~90s)
1. (0-15s) "Agents change code blind. BlastRadius gives them the connected context."
2. (15-40s) Show `sample/`: pricing.base_price -> quote -> cart.total -> test_total.
3. (40-65s) Run `python -m blastradius.core sample impacted_tests app.pricing.base_price` and show the transitive test it finds.
4. (65-80s) Run `untested` and show that it flags legacy_discount.
5. (80-90s) Show the Cypher `[:CALLS*1..8]` query. "One embedded graph query, no server."
