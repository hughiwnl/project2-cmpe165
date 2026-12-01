# Checklists

## 1-minute Loom demo
- [ ] Run `streamlit run app.py` beforehand and make sure the data loads (the cache file exists).
- [ ] 0:00–0:10: Say the app name and "educational, not financial advice". Show the disclaimer.
- [ ] 0:10–0:20: Enter `abc` or `-5` and show the friendly error. Then enter `10000`.
- [ ] 0:20–0:35: Pick a profile, click **Generate Portfolio**, and show 4 stocks, ≥3 sectors, allocations and the reasons.
- [ ] 0:35–0:45: Show the historical return, the final value and the equal-weight comparison.
- [ ] 0:45–0:52: Show the 10% decline scenario ($1,000 loss, $9,000 remaining for $10,000).
- [ ] 0:52–1:00: Mention that no AI is used at runtime, show the tests (`pytest`), and wrap up.
- [ ] Put the Loom link in the README.

## Final GitHub submission
- [ ] `pip install -r requirements.txt` and `streamlit run app.py` work in a fresh clone or virtual environment.
- [ ] `pytest -v` passes. The numbers in `TEST_RESULTS.md` match your latest run.
- [ ] Manual tests done and the acceptance table updated (including the browser checks).
- [ ] `data/prices_cache.csv` committed (so the demo works offline).
- [ ] Screenshots added to `screenshots/`.
- [ ] README placeholders filled: team names, report, presentation and Loom links.
- [ ] `AI_DISCLOSURE.md` human-review table filled in honestly.
- [ ] `.venv/` and `__pycache__/` are not committed (see `.gitignore`).
- [ ] Report (1,500–2,000 words) and slides (≤10) finished and linked.
- [ ] Every team member can explain each module, the selection algorithm and the Strategy Pattern.
- [ ] Repository access is shared with the instructor or TA, if required.
