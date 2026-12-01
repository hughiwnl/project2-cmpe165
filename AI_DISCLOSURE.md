# AI Disclosure

## Use of generative AI during development
Generative AI (Claude, via Claude Code) was used as a **development assistant** for:
- understanding the assignment requirements
- code assistance (drafting the modules and the Streamlit interface)
- debugging
- documentation (README, verification and planning documents)
- test development
- learning and explanations of the concepts used

## Use of AI in the running application
The deployed application does **NOT** call a generative-AI API to select stocks, generate the portfolio strategy, or produce runtime investment recommendations.

The portfolio suggestion is produced by **deterministic Python logic** using historical market data and predefined scoring and diversification rules. No machine learning is used.

## Team and tools
- **Team:** Hugh Nguyen (sole team member)
- **Tool:** Claude (Anthropic), used through Claude Code

## What the AI did and what I did
- I provided the assignment requirements and asked Claude to help build the project.
- Claude drafted the code (`app.py`, `modules/`, `tests/`) and the documents (README, calculation verification, test results, acceptance criteria, risks, outlines, report draft).
- Claude ran the automated tests and a headless Streamlit check while building, and recorded those results in `TEST_RESULTS.md`.

## My review and verification
Tick only what you have actually done, then delete the unticked lines.

- [ ] I read and understand each module and can explain it.
- [ ] I ran `pytest -v` myself on [DATE] with result: [RESULT].
- [x] I ran the app in a browser (Conservative and Balanced with $10,000, and the `-5` error) and recorded the results in `TEST_RESULTS.md`. I also ran the offline test. I also ran Growth. Still to do: confirm the dollar total for the `1234.56` test.
- [ ] I checked the hand calculations in `CALCULATION_VERIFICATION.md`.
- [ ] I rewrote the report in my own words and wrote the final reflection myself.
- Changes I made to AI-generated code or text: [LIST, or "none"]
