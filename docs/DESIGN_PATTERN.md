# Strategy Pattern in this project

## What it is
The Strategy Pattern puts several interchangeable ways of doing the same job behind one common interface, so the program can choose one at run time without if/else chains. Examples are different sorting algorithms and different payment methods.

## Why it fits
Conservative, Balanced and Growth all do the same job: take the stock metrics and return a score for each stock. They differ only in how they score. The rest of the program (ranking, diversification, weights, display) doesn't need to know which one is in use.

## What we implemented
A **lightweight, functional** version, not a full class hierarchy:
```python
def conservative_score(metrics): return weighted_score(metrics, 0.30, 0.70)
def balanced_score(metrics):     return weighted_score(metrics, 0.50, 0.50)
def growth_score(metrics):       return weighted_score(metrics, 0.80, 0.20)

STRATEGIES = {"Conservative": {"score_function": conservative_score, ...}, ...}
score = STRATEGIES[profile]["score_function"](metrics)   # pick at run time
```
Functions play the role of the "strategy classes", and the dictionary is the lookup. A fully object-oriented version would use an abstract `Strategy` class with three subclasses. That would add code without adding behaviour here, so we used the idea but not the class structure.

## Benefits
- Adding a profile = one function plus one dictionary entry. Nothing else changes.
- The UI and tests loop over `STRATEGIES`, so new profiles are picked up automatically.
- Each strategy is easy to test alone (`test_score_formula_matches_manual_calculation`).
- No `if profile == "Growth"` chains.

## Trade-offs
- The functional version is less formal than classes. There is no enforced interface, only a convention.
- All three strategies currently differ only by two numbers, so some might argue that plain configuration would do. We kept functions so a future strategy can use completely different logic.
- Only the scoring step varies. Selection and weighting are shared, which is simple but less flexible.
