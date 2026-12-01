# Prompt for ChatGPT: build the presentation

Attach these files to the chat: `docs/Final_Report.md`, `docs/ARCHITECTURE.md`, `docs/PRESENTATION_OUTLINE.md`, `CALCULATION_VERIFICATION.md`, `TEST_RESULTS.md`, and the screenshots from `screenshots/` you want to use. Then paste everything below the line.

---

I need a presentation for a university software engineering course: a maximum of 10 slides, for a talk of at most 10 minutes. The project is the "Stock Portfolio Suggestion Engine", an educational Streamlit app. I've attached the final report and supporting documents. **Use only facts and numbers from the attached files. Do not invent results, test counts or statistics. If something is missing, write [MISSING] instead.**

Produce:
1. A slide-by-slide outline: a title, 3 to 5 short bullets, and one line for what to show visually, such as which screenshot or diagram.
2. Speaker notes of about 60 to 90 words per slide, in first person, simple language.
3. A PowerPoint (.pptx) file if you can. Otherwise give the outline in a form I can paste into PowerPoint or Google Slides.

Required slide order (10 slides):
1. Title: Stock Portfolio Suggestion Engine, Hugh Nguyen, educational disclaimer
2. Real-world problem and target users
3. How the application works (input, then four stocks, then comparison and scenario), with a screenshot
4. Requirements, system model and architecture: the layered architecture diagram, the six modules and their responsibilities
5. Module APIs: the main internal functions, with inputs and outputs (see the table in PRESENTATION_OUTLINE.md)
6. Portfolio-suggestion strategy: return and volatility formulas, normalization, the three profile score formulas
7. Diversification and allocation: the selection algorithm and the weight formula (60% equal share, 40% score share, with 15% to 55% bounds), plus results for the three profiles
8. One important design decision: the Strategy Pattern (what it is, why it fits, benefits, trade-offs)
9. Testing: acceptance-criteria categories (input validation, strategy and diversification, allocation and rounding, calculation accuracy, comparison and scenario), the 75 automated tests, the manual browser tests, the offline test and the bug it found
10. Limitations, risks and AI use: key limitations, top 3 risks, and one sentence saying generative AI helped with development only and the app makes no AI calls at runtime

Style: clean and simple, with little text per slide, large readable fonts, a consistent colour scheme, and no stock photos. Use a table where it helps. Do not copy long paragraphs from the report.

At the end, list 5 questions a professor might ask about this project, with short answers based on the report.
