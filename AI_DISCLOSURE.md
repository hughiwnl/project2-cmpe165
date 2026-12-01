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
- Claude drafted the code (`app.py`, `modules/`, `tests/`) and the documents (README, calculation verification, test results, acceptance criteria, risks, outlines, report).
- Claude ran the automated tests and a headless Streamlit check while building, and recorded those results in `TEST_RESULTS.md`.

## My review and verification
- I read the modules and understand them well enough to explain them.
- I ran `pytest -v` myself on 11-30-2026, and all tests passed.
- I ran the app in a browser with the Conservative, Balanced and Growth profiles, entered an invalid amount (`-5`) and saw the error message, and ran the offline test. I recorded the results in `TEST_RESULTS.md`. The dollar total for the `1234.56` test is not yet confirmed.
- I checked the hand calculations in `CALCULATION_VERIFICATION.md`.
