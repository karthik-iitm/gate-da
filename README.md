# GATE DA practice

Use Node 24. Run `npm ci` then `npm run dev`. Run `npm run build` to generate static files in dist.

## GitHub Pages

Place this directory's contents at the root of your repository, including .github. Choose Settings → Pages → Source → GitHub Actions. Push to main or run Deploy practice site manually. The workflow reads the Pages base path automatically.

## Questions

The starter questions are original practice material. Append rows to src/questions.js following the existing format. Keep IDs unique and stable. Escape backslashes in JavaScript math strings. Use a number for exact numerical answers, or uppercase letters in alphabetical order for correct options. Two or more letters enable multiple selection. Scoring requires the exact set. Marks are informational.

## Progress

The browser stores answers, saved questions and attempts in localStorage. Accuracy uses first submissions only. Solved means correct at least once. Retry leaves these records intact. Clearing site data removes progress.

## Question authoring policy

Use public/phase-1/topics.txt as the initial syllabus map. Expand it whenever a valid syllabus concept needs additional coverage. PYQ frequencies are descriptive only. Never use them as eligibility filters, difficulty ceilings or generation weights. For each topic plan three original focused questions at each of five levels, plus mixed practice as specified in public/phase-1/index.html. Track named subtopics separately to prevent gaps. Keep all five levels when revising allocations. Verify solutions, distractors and NAT tolerances independently. Count original starter items only after review.

## Phase 2

The hash routes use the same static entry point under any Pages base path. Practice uses the original v1 localStorage IDs. Streaks count local calendar days with practice submissions since activity logging began. Incorrect responses are kept in the mistake notebook, including after a successful retry. There is no scheduled review. Test answers and history live separately from practice answers in the same browser. A test deadline persists across refreshes and is checked when the app reopens.

The 195 PYQs are native text in src/pyq.json with diagram and original-layout assets in public/pyq. Each entry stores prompt, options, official answer or range, explanation, figure flag and common mistake. Format, marks and related topics come from catalog.json. 2024 Q59 is unscored. Estimated times are editorial targets based on level. To refresh src/catalog.json after regenerating the Phase 1 data, strip the JavaScript assignment from public/phase-1/data.js. Topic codes and difficulty for interactive questions are in src/content.js. Keep each aligned with the corresponding bank item.

Treat src/pyq.json as the edited source of record. Re-running the initial PDF extraction over it would discard manual corrections. Use single dollar signs for inline LaTeX, double dollar signs for display equations and backticks for code. Keep diagram labels inside the image bounds and check the rendered result on mobile.

## Original topic sets

The original sets in src/originals use one JSON array per topic code. IDs are permanent. Each record stores a skill, level, marks, prompt, options, answer, solution and pitfall. Empty options indicate NAT. Store exact decimal answers as strings and use sorted letters for option keys. The starter bank remains the separate timed test.

Run node tests/originals.mjs for structural and KaTeX checks. Run python3 tests/check_probability.py for independent finite enumerations of selected counting and probability answers.

Run `python3 tests/check_second_batch.py` to verify selected results in P4 through P6 using exact arithmetic and enumeration, including every numerical answer in those sets.

Run `python3 tests/check_third_batch.py` for P7 through P9. It checks all numerical entries and selected multiple-choice answers, including the conditional mixture, threshold prediction and circular adjacency problems.

Run `python3 tests/check_fourth_batch.py` to check P10 through P12 using enumeration, exact fractions and Poisson probability recurrences. The checks cover all numerical entries and the single-answer multiple-choice keys.

Run `python3 tests/check_fifth_batch.py` for numerical integration and probability checks on all MCQ and NAT items in P13 through P15.

## Probability and Statistics checkpoint

All 25 focused topic sets P1 through P25 are present, with 15 questions per topic. The 375 count excludes the legacy starter items, previous papers and planned mixed-topic practice.

Run `python3 tests/check_probability_finish.py` with SciPy installed for the P16–P25 NAT and MCQ regression tests. They use numerical calculations, distribution functions and selected-option comparisons. Use `node tests/originals.mjs` to validate the content and math markup for the full bank.
