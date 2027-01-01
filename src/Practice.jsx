import { pyqFigure } from "./pyqFigure";
import descriptions from "../scripts/figures.json";
import {
  Lightbulb,
  Layers,
  BookOpen,
  Bookmark,
  ChartNoAxesColumn,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Check,
  Grid2X2,
  CloudCheck,
  RotateCcw,
} from "lucide-react";
import { grade, levels, validNumber } from "./content";
import hints from "./hints.json";
import furtherHints from "./furtherHints.json";
import katex from "katex";
import CodeBlock from "./CodeBlock";
function Formula({ s }) {
  return s
    .split("`")
    .map((piece, i) =>
      i % 2 ? <CodeBlock key={i} text={piece} /> : <MathText key={i} s={piece} />,
    );
}
import { useState, memo, useEffect, useRef } from "react";
const Equation = memo(function Equation({ tex, display, standalone }) {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    function fit() {
      if (!el.isConnected) return;
      const box = el.querySelector(".katex-html");
      if (!box) return;
      el.classList.remove("wideMath");
      el.style.fontSize = "";
      const width = box.getBoundingClientRect().width;
      // Keep fractional pixels on both sides. Rounding a single glyph's
      // container down to an integer can falsely trigger the shrink rule.
      const available = el.getBoundingClientRect().width;
      if (available > 0 && width > available + 1)
        el.style.fontSize = Math.max(0.88, (available - 3) / width) + "em";
      if (box.getBoundingClientRect().width > el.getBoundingClientRect().width + 1)
        el.classList.add("wideMath");
    }
    const observer = new ResizeObserver(fit);
    observer.observe(el.parentElement);
    document.fonts.ready.then(fit);
    return () => observer.disconnect();
  }, [tex, display, standalone]);
  return (
    <span
      ref={ref}
      className={
        display
          ? "equation displayEq"
          : standalone
            ? "equation standalone"
            : "equation"
      }
      dangerouslySetInnerHTML={{
        __html: katex.renderToString(tex, { displayMode: display }),
      }}
    />
  );
});
function MathText({ s }) {
  return s.split(/(\$\$[\s\S]+?\$\$|\$[^$]+\$[?.,!;:]?)/).map((chunk, i) => {
    if (i % 2 === 0) return chunk;
    const display = chunk.startsWith("$$");
    return (
      <Equation
        key={i}
        standalone={chunk === s}
        tex={display ? chunk.slice(2, -2) : chunk.slice(1).replace("$", "")}
        display={display}
      />
    );
  });
}

export function Hint({ used, attempted, reveal, text, steps = [] }) {
  const [count, setCount] = useState(0);
  const [visible, setVisible] = useState(false);
  return (
    <div className="hint">
      <button type="button" aria-expanded={visible} onClick={() => {
        if (!attempted && !used) reveal();
        setVisible(!visible);
      }}>
        <Lightbulb aria-hidden="true" /> {visible ? "Hide hint" : "Show hint"}
      </button>
      {!attempted && <small>{used
        ? "Excluded from first-try accuracy"
        : "Using a hint excludes this question from first-try accuracy."}</small>}
      {visible && (
        <>
          <div aria-live="polite" className="hintText">
            {[text, ...steps.slice(0, count)].map((hint, i) => (
              <div key={i} className="hintStep">
                {steps.length > 0 && <strong>Hint {i + 1} of {steps.length + 1}</strong>}
                <Formula s={hint} />
              </div>
            ))}
          </div>
          {count < steps.length && (
            <button type="button" onClick={() => setCount(count + 1)}>
              Show next hint
            </button>
          )}
        </>
      )}
    </div>
  );
}

// Only the old and new positions change on a typical palette jump.
const PaletteButton = memo(function PaletteButton({ id, index, mock, current, saved, state }) {
  const number = index + 1;
  return (
    <button
      type="button"
      data-index={index}
      title={mock ? "Question " + number : id}
      aria-label={mock ? "Open question " + number : "Open " + id + ", question " + number}
      aria-current={current ? "step" : undefined}
      className={state + (current ? " current" : "")}
    >
      {number}
      {saved && <Bookmark />}
    </button>
  );
});

export default function Practice({
  bank,
  data,
  save,
  show,
  i,
  move,
  test,
  review,
  mock,
  finish,
}) {
  const total = bank.length,
    [id, topic, marks, prompt, options, answer, solution, meta] = bank[i];
  const r = data[id] || {},
    value = r.value || "",
    nat = !options.length,
    multi = meta ? meta.format === "MSQ" : !nat && answer.length > 1;
  const mta = answer === "MTA",
    graded = bank.filter((q) => q[5] !== "MTA").length;
  const figure = meta?.year && meta.figure ? pyqFigure(id) : null;
  const source = import.meta.env.BASE_URL.replace(/\/$/, "") + "/pyq/" + id;
  const done = mta || r.correct !== undefined,
    valid = nat ? validNumber(value) : !!value;

  function update(patch) {
    save({ [id]: { ...r, ...patch } });
  }
  function go(n) {
    move(n);
    window.scrollTo(0, 0);
  }
  const count = (test) => bank.filter(([k]) => test(data[k] || {})).length;
  const tried = count((x) => x.attempts),
    eligible = count((x) => x.attempts && !x.hinted),
    first = count((x) => x.first && !x.hinted),
    solved = count((x) => x.solved);
  const status = (x) =>
    x?.solved ? "Correct" : x?.attempts ? "Incorrect" : "Unattempted";
  return (
    <div className="layout">
      {" "}
      <section>
        <div className="row">
          <strong>
            Question {i + 1} <small>of {total}</small>
          </strong>
          {!mock && !test && !review && (
            <button
              aria-label="Save question"
              aria-pressed={!!r.saved}
              onClick={() => update({ saved: !r.saved })}
            >
              <Bookmark fill={r.saved ? "currentColor" : "none"} />
              {r.saved ? "Saved" : "Save"}
            </button>
          )}
        </div>
        <div className="badges">
          <b>{nat ? "NAT" : multi ? "MSQ" : "MCQ"}</b>
          <span>
            {marks} mark{marks > 1 ? "s" : ""}
          </span>
          {!test && !meta?.mixed && <span>{topic}</span>}
          {!test && meta && <span>{meta.mixed && meta.level === 3 ? "Medium" : levels[meta.level]}</span>}
          {!test && meta?.level > 0 && (
            <span>Est. {[0, 1, 1.5, 2, 3, 4][meta.level]} min</span>
          )}
        </div>
        <div className={"prompt" + (meta ? " native" : "")}>
          <Formula s={prompt} />
          {meta?.figure?.path ? (
            <img className="originalDiagram"
              src={import.meta.env.BASE_URL.replace(/\/$/, "") + "/" + meta.figure.path}
              alt={meta.figure.description}
            />
          ) : figure && (
            <img
              className={figure.compact ? "originalDiagram" : "diagram"}
              src={import.meta.env.BASE_URL.replace(/\/$/, "") + "/pyq/" + figure.file}
              alt={descriptions[id] || "Figure for GATE DA " + id}
            />
          )}
        </div>
        {meta?.year && (
          <details className="source" key={id}>
            <summary>Original question layout · {id}</summary>
            <img
              loading="lazy"
              src={source + ".webp"}
              alt={"Original GATE DA " + id}
            />
          </details>
        )}
        {!done && !test && !review && hints[id] && (
          <Hint key={id} text={hints[id]} steps={furtherHints[id]} used={r.hinted}
            attempted={mock || !!r.attempts} reveal={() => update({ hinted: true })} />
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (test || !valid || done) return;
            const correct = grade(answer, value, nat);
            update({
              correct,
              attempts: (r.attempts || 0) + 1,
              first: r.first ?? correct,
              solved: correct,
            });
          }}
        >
          {!mta && (
            <>
              {" "}
              <p>
                {nat
                  ? "Enter a numerical answer"
                  : multi
                    ? "Select all correct options. One or more may be correct."
                    : "Select one option"}
              </p>
              {nat ? (
                <input
                  aria-label="Numerical answer"
                  disabled={done}
                  autoComplete="off"
                  value={value}
                  placeholder="Your answer"
                  onChange={(e) => update({ value: e.target.value })}
                />
              ) : (
                options.map((o, j) => {
                  const letter = "ABCD"[j],
                    chosen = value.includes(letter);
                  return (
                    <button
                      type="button"
                      key={letter}
                      disabled={done}
                      aria-pressed={chosen}
                      className={
                        "choice " +
                        (done && answer.includes(letter)
                          ? "good"
                          : chosen
                            ? done
                              ? "bad"
                              : "selected"
                            : "")
                      }
                      onClick={() =>
                        update({
                          value: multi
                            ? chosen
                              ? value.replace(letter, "")
                              : [...value, letter].sort().join("")
                            : letter,
                        })
                      }
                    >
                      <b>{letter}</b>
                      <span className="optionText">
                        <Formula s={o} />
                      </span>
                      <i className={multi ? "square" : ""}>
                        {chosen && <Check />}
                      </i>
                    </button>
                  );
                })
              )}
            </>
          )}{" "}
          {nat && value && !valid && <p>Enter an integer or decimal without units.{test && " An invalid entry counts as skipped."}</p>}
          {done && (
            <article
              role="status"
              className={mta ? "neutral" : r.correct ? "good" : "bad"}
            >
              <strong>
                {mta ? (
                  "Marks to all · Unscored"
                ) : (
                  <>
                    {" "}
                    {!value
                      ? "Skipped"
                      : r.correct
                        ? "Correct!"
                        : "Incorrect"}{" "}
                    · {meta?.year ? "Official answer" : "Answer"}{" "}
                    {nat ? <Formula s={answer.split(" to ").map(n => "$" + n + "$").join(" to ")} /> : answer}
                  </>
                )}
              </strong>
              <div>
                {meta && <h3>Worked solution</h3>}
                {solution.split(/\n\n+/).map((step, index) => (
                  <div className="solutionStep" key={index}>
                    <Formula s={step} />
                  </div>
                ))}
                {meta && (
                  <>
                    <h3>Common mistake</h3>
                    <Formula s={meta.pitfall} />{/[.!?]$/.test(meta.pitfall) ? "" : "."}
                    {meta.related.length > 0 && (
                      <>
                        <h3>Related topics</h3>
                        {meta.related.join(" · ")}
                      </>
                    )}
                  </>
                )}
              </div>
            </article>
          )}
          <footer>
            <button type="button" disabled={!i} onClick={() => go(i - 1)}>
              <ChevronLeft />
              Previous
            </button>
            {test ? (
              <>
                <button type="button" onClick={() => update({ value: "" })}>
                  Clear
                </button>
                <button
                  type="button"
                  className="primary"
                  onClick={() => (i + 1 < total ? go(i + 1) : finish())}
                >
                  {i + 1 < total ? "Next" : "Submit exam"}
                </button>
              </>
            ) : review ? (
              <button
                type="button"
                className="primary"
                onClick={() => (i + 1 < total ? go(i + 1) : show("Tests"))}
              >
                {i + 1 < total ? "Next" : "Results"}
              </button>
            ) : (
              <>
                {mta ? null : done ? (
                  <button
                    type="button"
                    onClick={() => update({ value: "", correct: undefined })}
                  >
                    <RotateCcw />
                    Retry
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() =>
                      i + 1 < total ? go(i + 1) : show("Analytics")
                    }
                  >
                    {i + 1 < total ? "Skip" : mock ? "Finish practice" : "Progress"}
                    <ChevronRight />
                  </button>
                )}
                <button
                  className="primary"
                  disabled={!done && !valid}
                  type={done ? "button" : "submit"}
                  key={done ? "next" : "check"}
                  onClick={
                    done
                      ? () => (i + 1 < total ? go(i + 1) : show("Analytics"))
                      : undefined
                  }
                >
                  {done
                    ? i + 1 < total
                      ? "Next question"
                      : mock ? "Finish practice" : "View progress"
                    : "Check answer"}
                  <ArrowRight />
                </button>
              </>
            )}
          </footer>
        </form>
      </section>
      <aside>
        <section>
          <strong className="flex gap-2 items-center">
            <Grid2X2 />
            Question palette
          </strong>
          <div
            className="palette"
            onClick={event => {
              const button = event.target.closest("button[data-index]");
              if (button) go(Number(button.dataset.index));
            }}
            ref={(node) => {
              if (node) {
                let b = node.children[i];
                if (
                  b &&
                  (b.offsetTop < node.scrollTop ||
                    b.offsetTop + 44 > node.scrollTop + node.clientHeight)
                )
                  node.scrollTop = b.offsetTop - 70;
              }
            }}
          >
            {bank.map(([k], j) => (
              <PaletteButton
                key={k}
                id={k}
                index={j}
                mock={mock}
                current={i === j}
                saved={data[k]?.saved}
                state={test
                  ? (bank[j][4].length ? data[k]?.value : validNumber(data[k]?.value))
                    ? "Answered"
                    : "Unattempted"
                  : status(data[k])}
              />
            ))}
          </div>
          <div className="legend">
            {(test
              ? ["Current", "Answered", "Unattempted"]
              : ["Current", "Correct", "Incorrect", "Unattempted"]
            ).map((s) => (
              <span key={s}>
                <i className={s} />
                {s}
              </span>
            ))}
          </div>
        </section>
        {!mock && !test && !review && (
          <>
            <section>
              <div className="row">
                <strong>Scored progress</strong>
                <b>
                  {tried}/{graded}
                </b>
              </div>
              <progress aria-label="Scored progress" value={tried} max={graded || 1} />
              <p className="row">
                Solved <b>{solved}</b>
              </p>
              <p className="row">
                First-attempt accuracy{" "}
                <b>{eligible ? Math.round((first / eligible) * 100) + "%" : "—"}</b>
              </p>
              <button className="link" onClick={() => show("Analytics")}>
                View progress <ArrowRight />
              </button>
            </section>
          </>
        )}{" "}
      </aside>
    </div>
  );
}
