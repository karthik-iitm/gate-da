# Maintaining GATE DA practice

Use Node 24. Run `npm ci` then `npm run dev`. Run `npm run build` to generate static files in dist.

## GitHub Pages

Place this directory's contents at the root of your repository, including .github. Choose Settings → Pages → Source → GitHub Actions. Push to main or run Deploy practice site manually. The workflow reads the Pages base path automatically.

## Progress

The browser stores answers, saved questions and attempts in localStorage. Accuracy uses first submissions only. Solved means correct at least once. Retry leaves these records intact. Clearing site data removes progress.

## Question authoring policy

Use reference/phase-1/topics.txt as the initial syllabus map. Expand it whenever a valid syllabus concept needs additional coverage. PYQ frequencies are descriptive only. Never use them as eligibility filters, difficulty ceilings or generation weights. For each topic plan three original focused questions at each of five levels, plus mixed practice as specified in reference/phase-1/index.html. Track named subtopics separately to prevent gaps. Keep all five levels when revising allocations. Verify solutions, distractors and NAT tolerances independently.

Read each prompt as a first-time student. State the relevant domain, units, conventions and requested quantity without naming a solution method unnecessarily. Read every choice with its stem, checking for dropped verbs and parallel wording. Verify that hints address the actual question and stop short of giving the answer. Use KaTeX even for isolated values in prose, answer choices, explanations, hints and pitfalls. Preserve literal code in backticks. After refreshing the review JSON, run `node tests/bank.mjs` and check narrow screens for clipped content.

Write each solution around the actual inputs. Explain the decisive step, resolve plausible alternatives and finish with the quantity requested. Avoid shared introductions. The bank test rejects repeated paragraphs of 50 characters or more. Keep each formula or code block within one solution step.

## Data and navigation

The hash routes use the same static entry point under any Pages base path. Practice uses the original v1 localStorage IDs. Incorrect responses are kept in the mistake notebook, including after a successful retry. There is no scheduled review. Test answers and history live separately from practice answers in the same browser. A test deadline persists across refreshes and is checked when the app reopens.

The 195 PYQs are native text in src/pyq.json with diagram and original-layout assets in public/pyq. Each entry stores prompt, options, official answer or range, explanation, figure flag and common mistake. Format, marks and related topics come from catalog.json. 2024 Q59 is unscored. Estimated times are editorial targets based on level. To refresh src/catalog.json after regenerating the Phase 1 data, strip the JavaScript assignment from reference/phase-1/data.js. Topic codes and difficulty for interactive questions are in src/content.js. Keep each aligned with the corresponding bank item.

Treat src/pyq.json as the edited source of record. Re-running the initial PDF extraction over it would discard manual corrections. Use single dollar signs for inline LaTeX, double dollar signs for display equations and backticks for code. Keep diagram labels inside the image bounds and check the rendered result on mobile.

## Original topic sets

The original sets in src/originals use one JSON array per topic code. IDs are permanent. Each record stores a skill, level, marks, prompt, options, answer, solution and pitfall. Empty options indicate NAT. Store exact decimal answers as strings and use sorted letters for option keys.

Run node tests/originals.mjs for structural and KaTeX checks. Run python3 tests/check_probability.py for independent finite enumerations of selected counting and probability answers.

Run `python3 tests/check_second_batch.py` to verify selected results in P4 through P6 using exact arithmetic and enumeration, including every numerical answer in those sets.

Run `python3 tests/check_third_batch.py` for P7 through P9. It checks all numerical entries and selected multiple-choice answers, including the conditional mixture, threshold prediction and circular adjacency problems.

Run `python3 tests/check_fourth_batch.py` to check P10 through P12 using enumeration, exact fractions and Poisson probability recurrences. The checks cover all numerical entries and the single-answer multiple-choice keys.

Run `python3 tests/check_fifth_batch.py` for numerical integration and probability checks on all MCQ and NAT items in P13 through P15.

## Probability and Statistics checkpoint

All 25 focused topic sets P1 through P25 are present, with 15 questions per topic. The 375 count excludes previous papers and planned mixed-topic practice.

Run `python3 tests/check_probability_finish.py` with SciPy installed for the P16–P25 NAT and MCQ regression tests. They use numerical calculations, distribution functions and selected-option comparisons. Use `node tests/originals.mjs` to validate the content and math markup for the full bank.

## Calculus and Optimization

Run `python3 tests/check_calculus.py` with SymPy installed to check the format mix across all seven topics, all 35 numerical answers and five additional symbolic results.

## Linear Algebra

Run `python3 tests/check_linear_algebra.py` with NumPy and SciPy installed to check L1–L15 for distinct prompts, five difficulty levels, one numerical, one single-answer and one multiple-answer key per level, 75 numerical answer keys and 150 reviewed option keys. The option keys are regression checks. They do not independently establish mathematical correctness.

## Single-file review export

Every build regenerates `review/GATE-DA-Complete-Question-Bank-Gemini-Review.json`. Use `npm run review:json` for a manual refresh or `npm run review:watch` during editing. Update scripts/figures.json when a diagram changes. The export includes descriptions and source URLs. Upload the latest copy after edits.

## Machine Learning

Run `python3 tests/check_ml.py` with NumPy and SciPy installed. It checks M1–M18 for 270 distinct prompts, one single-answer key, one multiple-answer key and one numerical key per difficulty level in each topic, and all 90 numerical answer keys. The browser grading check exercises the saved keys separately from mathematical verification.

## Bank checks and hints

Keep hints in `src/hints.json` keyed by stable question ID, including the mock ID before display shuffling. Each scored question needs a hint. A hint opened before the first submission excludes that question from both parts of first-try accuracy. Retrying with a hint leaves an existing first attempt unchanged. Mock practice is separate from bank progress. Timed exams must never display hints.

Run `npm run review:json` followed by `node tests/bank.mjs` to validate the combined export, including hint coverage, solution presence, option structure, numerical ranges and KaTeX syntax. Run `python3 tests/check_papers.py` for Mock 01 and past-paper calculation checks. Run `python3 tests/check_mock_series.py` for the paper layouts and Mock 02–05 numerical keys. With the preview running, use `python3 tests/browser/mock_papers.py` to check practice saves, exam scoring and history. The catalogue and review export both discover `src/mockNN.json` files by their two-digit suffix. Preserve existing paper and question IDs so saved attempts still load. Run the subject checks listed above after content changes.

For the browser check, serve the built site at http://127.0.0.1:3000/ or set `SITE_URL` to your preview base URL. Run `python3 tests/browser/hints.py` with Python Playwright and Chromium installed. The test uses an isolated browser session.

An original with exactly one correct option defaults to MCQ. Set `"format": "MSQ"` on an original when students should assess each option independently even though exactly one is true. Both the app and review export use `src/originalFormat.js`. Run `npm run review:json` before `node tests/originals.mjs` to check format agreement.

## Progressive hints

Keep the first clue in `src/hints.json`. Store any additional steps in `src/furtherHints.json` as an ordered array under the same question ID. Omit the entry when the first clue is enough. The review export keeps the original `hint` string and adds `furtherHints`. Check that each step gives a usable intermediate action without stating the final answer. Run `npm run review:json`, `node tests/bank.mjs` and the browser hint test after changes.

## Private Quality Lab

Run `npm ci` and use Python 3.11+ with NumPy, SciPy, SymPy and Playwright. Use a system Chromium on PATH or run `python3 -m playwright install chromium`. Launch the lab from the project root.

- `npm run quality` builds the site at the root path and refreshes the bank export. It runs the subject and bank checks, duplicate search, mock scoring, browser regressions, storage stress, navigation benchmark and automated accessibility audit.
- `npm run quality:full` adds the layout sweep. Allow several minutes. Both commands use a temporary loopback server, disposable browser profiles and local files. The lab never sends test traffic to GitHub Pages.
- Read `.quality/GATE-DA-Quality-Report.md` for the summary and `.quality/results.json` for per-check results and the individual JSON reports for details. A failed check returns a nonzero exit status. Only full runs refresh `layout.json`. The reports and test bundle are excluded from Git and the deployed site.

The layout sweep mounts the real practice components in a test shell with the production CSS. It checks the question, options, images, expanded hints and worked answer at 320, 360, 430, 768, 1280 and 1920 pixels in both themes. A locally scrollable formula or code block is a review item. Overflow of the surrounding content fails the sweep. This measures geometry and image loading. Inspect diagram semantics and visual quality separately.

The duplicate report flags identical stems, stems with numbers replaced by placeholders, similar token triples (Dice similarity of at least 0.72) and repeated first hints. Inspect candidates before editing. The score measures lexical overlap only.

The accessibility report uses axe-core on eleven routes in desktop light and narrow dark layouts. The navigation benchmark times twenty palette jumps through two animation frames with a large saved history. Browser timings depend on machine load and are diagnostics. Use real devices and assistive technology for additional checks.
