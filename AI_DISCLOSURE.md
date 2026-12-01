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

## Human review
_[Placeholder: team members should state what they personally reviewed, ran, modified and verified, for example "I read every module and ran the test suite on [date]". Do not leave this section claiming anything that was not actually done.]_

| Team member | What they reviewed / changed / verified |
|---|---|
| _[Name]_ | _[fill in]_ |
