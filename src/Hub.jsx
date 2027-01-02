import Appearance from "./Appearance";
import { useState, useEffect, useRef } from "react";
import {
  Layers,
  LayoutDashboard,
  BookOpen,
  Files,
  Timer,
  History,
  Bookmark,
  ChartColumn,
  ClipboardList,
  ArrowRight,
  ChevronRight,
  Target,
  House,
  CheckCircle2,
  BookMarked,
  Menu,
  Clock,
} from "lucide-react";
import {
  subjects,
  topics,
  questions as Q,
  levels,
  papers,
  originals,
  mixed,
  day,
  record,
} from "./content";

import pdsaOptionSwaps from "./pdsaOptionSwaps.json";
import Practice from "./Practice";
import "./hub.css";
import Home from "./Home";

import { Catalogue, Scorecard, scoreExam, bankFor, papers as mockPapers, getPaper } from "./Mocks";
const testsEnabled = mockPapers.length > 0;
const byId = new Map(Q.map(q => [q.id,q]));
const routes = {
  Home: House,
  Dashboard: LayoutDashboard,
  Practice: BookOpen,
  PYQs: Files,
  ...(testsEnabled ? { Tests: Timer } : {}),
  Revision: History,
  Bookmarks: Bookmark,
  Analytics: ChartColumn,
  Syllabus: ClipboardList,
};
const key = "gate-da.practice.v1",
  T = Object.entries(topics),
  S = Object.entries(subjects),
  scored = Q.filter((x) => x.level).length;
const percent = (a, b) => (b ? Math.round((100 * a) / b) + "%" : "—");
const name = (q) => q.t === "mixed" ? "Mixed Practice" : topics[q.t][0];
const difficulty = (q) => q.t === "mixed" && q.level === 3 ? "Medium" : levels[q.level];
const originalCounts = S.map(([code, subject]) => ({
  subject,
  count: originals.filter((q) => q.t[0] === code).length,
})).filter(({ count }) => count > 0);
const practiceOrder = [...originals, ...mixed, ...Q.filter((q) => q.year)];
// These MSQs gained a new distractor. Old selections belong to the previous wording.
const revisedProbabilityItems = [
  "P1-06", "P2-03", "P3-06", "P4-06", "P5-03",
  "P6-03", "P7-03", "P8-07", "P9-03", "P10-05",
  "P11-01", "P12-03", "P13-02", "P14-09", "P15-15",
  "P16-06", "P17-06", "P18-06", "P19-06", "P20-03",
  "P21-03", "P22-06", "P23-03", "P24-06", "P25-06",
];
function defaultGroup(q) {
  if (q.t === "mixed") return mixed;
  if (q.year) return Q.filter((x) => x.year === q.year);
  return originals.filter((x) => x.t === q.t);
}
function Hub() {
  const [d, set] = useState({}),
    [page, route] = useState("Home"),
    [fail, warn] = useState(false),
    [filters, F] = useState({}),
    [menu, toggle] = useState(false),
    [now, tick] = useState(0),
    [result, R] = useState(0),
    [idx, I] = useState(0);
  const snapshot = useRef();
  function loadProgress() {
    try {
      const raw = localStorage.getItem(key);
      const stored = raw === null ? {} : JSON.parse(raw);
      const object = x => !!x && typeof x === "object" && !Array.isArray(x);
      if (!object(stored)) throw new Error("Invalid progress record");
      if (!Array.isArray(stored.group)) delete stored.group;
      if (!Array.isArray(stored.log)) stored.log = [];
      if (!object(stored.checks)) stored.checks = {};
      if (!object(stored.drills)) stored.drills = {};
      if (stored.mockExam && !Number.isFinite(stored.mockExam.end)) delete stored.mockExam;
      if (!Array.isArray(stored.mockHistory)) stored.mockHistory = [];
      stored.mockHistory = stored.mockHistory.filter(x => object(x) &&
        Number.isFinite(x.score) && object(x.breakdown) && object(x.answers));
      for (const { id } of Q)
        if (stored[id]) {
          delete stored[id].stage;
          delete stored[id].due;
        }
      // Older saves indexed the 12 retired questions before the PYQs.
      if (!stored.currentId && Number.isInteger(stored.position))
        stored.currentId = Q[stored.position - 12]?.id;
      stored.log = (stored.log || []).filter((entry) =>
        byId.has(entry?.id),
      );
      for (const result of stored.mockHistory) result.choiceVersion ??= 1;
      // Older attempts saved a position in the original subject-grouped order.
      if(stored.mockPractice) {
        stored.drills = {...stored.drills, mock01:stored.mockPractice};
        delete stored.mockPractice;
      }
      for (const attempt of [...Object.values(stored.drills || {}), stored.mockExam]) {
        if (!object(attempt)) continue;
        attempt.choiceVersion ??= 1;
        const mockBank = bankFor(attempt.paperId, attempt.choiceVersion);
        const id = attempt.currentId ?? (attempt.paperId
          ? mockBank[attempt.i]?.[0]
          : "Mock01-Q" + String(attempt.i + 1).padStart(2, "0"));
        attempt.i = Math.max(0, mockBank.findIndex(q => q[0] === id));
        attempt.currentId = mockBank[attempt.i][0];
      }
      // The first PDSA preview stored answer letters before the option reorder.
      // Move both correct and incorrect selections with their original text.
      if (!stored.pdsaOrderVersion) {
        for (const [id, [a, b]] of Object.entries(pdsaOptionSwaps)) {
          const entry = stored[id];
          if (entry?.value === a) entry.value = b;
          else if (entry?.value === b) entry.value = a;
        }
        stored.pdsaOrderVersion = 1;
      }
      if (!stored.probabilityRevision) {
        // Preserve first attempts, mistakes, bookmarks, hints and the activity log.
        for (const id of revisedProbabilityItems) {
          if (!object(stored[id])) continue;
          delete stored[id].value;
          delete stored[id].correct;
        }
        stored.probabilityRevision = 1;
      }
      snapshot.current = raw;
      set(stored);
      warn(false);
    } catch {
      snapshot.current = undefined;
      warn(true);
    }
  }
  useEffect(() => {
    loadProgress();
    function sync() {
      let next;
      try { next = decodeURIComponent(location.hash.slice(1)); } catch { next = ""; }
      if (!Object.hasOwn(routes, next) && !S.some(([id]) => next === "Syllabus-" + id) &&
          !["Practice-mixed","Solve","Scorecard","MockPractice","Review","Exam"].includes(next))
        next = "Home";
      route(
        !testsEnabled && ["Tests", "Exam", "Review"].includes(next)
          ? "Home"
          : next,
      );
      F({});
      toggle(false);
      window.scrollTo(0, 0);
    }
    sync();
    window.addEventListener("hashchange", sync);
    function onReset(event) {
      if (event.key !== key && event.key !== null) return;
      if (event.newValue === null) location.reload();
      else loadProgress();
    }
    window.addEventListener("storage", onReset);
    return () => {
      window.removeEventListener("hashchange", sync);
      window.removeEventListener("storage", onReset);
    };
  }, []);
  function show(p) {
    location.hash = p;
    route(p);
    toggle(false);
    F({});
    window.scrollTo(0, 0);
  }
  function save(patch) {
    const next = { ...d, ...patch, pdsaOrderVersion: 1, probabilityRevision: 1 };
    try {
      // A blocked or unreadable save must never be overwritten by an empty session.
      if (snapshot.current !== undefined) {
        if (localStorage.getItem(key) !== snapshot.current) {
          loadProgress();
          return;
        }
        const raw = JSON.stringify(next);
        localStorage.setItem(key, raw);
        snapshot.current = raw;
        warn(false);
      }
    } catch {
      warn(true);
    }
    set(next);
  }
  const { log = [], checks = {}, mockHistory: tests = [] } = d;
  const test = d.mockExam, paper = getPaper(test ? test.paperId : d.selectedPaper);
  const drill = d.drills?.[paper.id];
  function saveDrill(attempt) {
    save({drills:{...d.drills,[paper.id]:attempt}});
  }
  const current = Q.find((q) => q.id === d.currentId) || originals[0],
    done = Q.filter((x) => d[x.id]?.attempts),
    unassisted = done.filter((x) => !d[x.id].hinted),
    solved = done.filter((x) => d[x.id].solved);
  const wrong = done.filter(
    (x) => !d[x.id].first || d[x.id].missed || d[x.id].correct === false,
  );
  const checkCount = T.filter(([t]) => checks[t]).length;
  const stats = (
    <div className="stats">
      {[
        [CheckCircle2, "Questions solved", solved.length + " / " + scored],
        [
          Target,
          "First-try accuracy",
          percent(unassisted.filter((x) => d[x.id].first).length, unassisted.length),
        ],
        [BookMarked, "Topics completed", checkCount + " / " + T.length],
      ].map(([Icon, title, n]) => (
        <section key={title}>
          <Icon />
          <div>
            <small>{title}</small>
            <h2>{n}</h2>
          </div>
        </section>
      ))}
    </div>
  );
  function open(q, group = defaultGroup(q), retry = false) {
    save({
      position: Q.indexOf(q),
      currentId: q.id,
      group: group.map((x) => x.id),
      ...(retry
        ? { [q.id]: { ...d[q.id], correct: undefined, value: "" } }
        : {}),
    });
    show("Solve");
  }
  function update(p) {
    const id = Object.keys(p)[0],
      r = p[id];
    if ((r.attempts || 0) > (d[id]?.attempts || 0)) {
      const prior = d[id] || {};
      save({
        [id]: {
          ...record(prior, r.correct),
          value: r.value,
          missed: prior.missed || !r.correct,
        },
        log: [{ id, ok: r.correct, day: day() }, ...log],
      });
    } else save(p);
  }
  const timer = test
    ? Math.max(0, Math.ceil((test.end - (now || Date.now())) / 1000))
    : 0;
  function finish() {
    save({mockExam:null,selectedPaper:paper.id,mockHistory:[scoreExam(test),...tests]});
    R(0);
    I(0);
    show("Scorecard");
  }
  useEffect(() => {
    if (!test) return;
    const id = setInterval(() => tick(Date.now()), 500);
    return () => clearInterval(id);
  }, [test?.end]);
  useEffect(() => {
    if (test && Date.now() >= test.end) finish();
  }, [now, test?.end]);
  const select = (k, title, opts) => (
    <select
      aria-label={title}
      value={filters[k] || ""}
      onChange={(e) =>
        F({
          ...filters,
          [k]: e.target.value,
          ...(k === "subject" ? { topic: "" } : {}),
        })
      }
    >
      <option value="">{title}</option>
      {opts.map(([v, l]) => (
        <option key={v} value={v}>
          {l}
        </option>
      ))}
    </select>
  );
  const matches = (t, l, k) =>
    t.startsWith(filters.subject || "") &&
    (!filters.topic || filters.topic === t) &&
    (!filters.level || filters.level == l) &&
    (!filters.format || filters.format === k);
  const controls = (
    <div className="filters">
      {select("subject", "All subjects", S)}
      {select(
        "topic",
        "All topics",
        T.filter(([t]) => t.startsWith(filters.subject || "")).map(
          ([t, [n]]) => [t, n],
        ),
      )}
      {select("level", "All levels", levels.map((l, i) => [i, l]).slice(1))}
      {select(
        "format",
        "All formats",
        ["MCQ", "MSQ", "NAT"].map((x) => [x, x]),
      )}
      {page === "PYQs" &&
        select(
          "year",
          "All years",
          Object.keys(papers).map((y) => [y, y]),
        )}
      <button onClick={() => F({})}>Reset</button>
    </div>
  );
  function list(group, retry = false) {
    return group.length ? (
      group.map((q) => (
        <div className="item" key={q.id}>
          <button onClick={() => open(q, retry ? [q] : group, retry)}>
            <span>
              <b>
                {q.id.toUpperCase()} · {name(q)}
                {q.skill && " · " + q.skill}
              </b>
              <small>
                {q.format} · {difficulty(q)} · {q.q[2]} mark
                {q.q[2] > 1 ? "s" : ""}
              </small>
            </span>
            <small>
              {retry
                ? "Review"
                : d[q.id]?.correct
                  ? "Correct"
                  : d[q.id]?.correct === false
                    ? "Incorrect"
                    : d[q.id]?.attempts
                      ? "Retry"
                      : "Start"}
            </small>
            <ChevronRight />
          </button>
          <button
            aria-label={"Bookmark " + q.id}
            aria-pressed={!!d[q.id]?.saved}
            onClick={() =>
              save({ [q.id]: { ...d[q.id], saved: !d[q.id]?.saved } })
            }
          >
            <Bookmark fill={d[q.id]?.saved ? "currentColor" : "none"} />
          </button>
        </div>
      ))
    ) : (
      <p className="empty">
        {page === "Bookmarks"
          ? "Bookmark a question to find it here."
          : page === "Revision"
            ? "No mistakes yet. Incorrect practice answers will appear here."
            : "No matches. Try clearing the filters."}
      </p>
    );
  }
  const isMixed = page === "Practice-mixed";
  const practice = practiceOrder.filter(
    (q) =>
      matches(q.t, q.level, q.format) &&
      (!filters.source || filters.source === (q.year ? "paper" : q.t === "mixed" ? "mixed" : "original")),
  );
  const past = practice.filter(
    (q) => q.year && (!filters.year || q.year == filters.year),
  );
  function content() {
    switch (page) {
      case "Home":
        return <Home onReset={() => {
          try {
            for (const name of ["gate.mode", "gate.appearance", key])
              localStorage.removeItem(name);
            location.reload();
          } catch {
            warn(true);
            alert("Could not clear saved data. Check your browser’s storage settings.");
          }
        }} />;
      case "Dashboard":
        return (
          <>
            <div className="hero">
              <svg viewBox="0 0 400 220" aria-hidden="true">
                {Array.from({ length: 28 }, (_, i) => (
                  <rect
                    key={i}
                    x={108 + i * 2}
                    y={5 + i * 1.1}
                    width={204 - i * 3}
                    height={204 - i * 3}
                    rx="26"
                    transform={"rotate(" + i * 3 + " 211 108)"}
                    fill="none"
                    stroke="var(--on)"
                    strokeWidth="1.4"
                  />
                ))}
              </svg>
              <div className="eyebrow">
                {current.year
                  ? "GATE DA　/　" + current.year
                  : current.t === "mixed" ? current.id : "Original practice　 /　 " + current.id}
              </div>
              <h2>{current.t === "mixed" ? name(current) : subjects[current.t[0]]}</h2>
              <p>
                {current.t === "mixed" ? current.format + " · " + difficulty(current) : current.skill
                  ? name(current) + " · " + levels[current.level]
                  : "Question " +
                    (current.n || Q.indexOf(current) + 1) +
                    " · " +
                    name(current)}
              </p>
              <button className="primary" onClick={() => show("Solve")}>
                {done.length ? "Resume" : "Start"} practice <ArrowRight />
              </button>
            </div>
            {stats}
            <button className="archiveLink" onClick={() => show("PYQs")}>
              <Files />
              Previous year questions · 2024–2026 <ArrowRight />
            </button>
            <div className="columns">
              <section>
                <div className="row">
                  <strong>Subject progress</strong>
                  <button onClick={() => show("Syllabus")}>
                    Syllabus <ArrowRight />
                  </button>
                </div>
                {S.map(([s, n]) => {
                  const ids = T.filter(([t]) => t.startsWith(s)),
                    a = ids.filter(([t]) => checks[t]).length;
                  return (
                    <button
                      className="subject"
                      key={s}
                      onClick={() => {
                        location.hash = "Syllabus-" + s;
                      }}
                    >
                      <span>{n}</span>
                      <small>
                        {a}/{ids.length}
                      </small>
                      <ChevronRight />
                    </button>
                  );
                })}
              </section>
              <div>
                <section>
                  <strong>Mistake notebook</strong>
                  <p>{wrong.length} questions missed in practice</p>
                  <button className="link" onClick={() => show("Revision")}>
                    Open notebook <ArrowRight />
                  </button>
                </section>
                <section>
                  <strong>Recent activity</strong>
                  {!log.length && (!testsEnabled || !tests.length) && (
                    <p>Practice results will appear here.</p>
                  )}
                  {log.slice(0, 4).map((x, j) => (
                    <button
                      className="subject"
                      key={j}
                      onClick={() => open(Q.find((q) => q.id === x.id))}
                    >
                      {x.id.toUpperCase()}
                      <small>{x.day}</small>
                      <b>{x.ok ? "Correct" : "Incorrect"}</b>
                    </button>
                  ))}
                  {testsEnabled && tests.length > 0 && (
                    <button className="link" onClick={() => show("Tests")}>
                      Latest test · {tests[0].score.toFixed(2)} marks
                    </button>
                  )}
                </section>
              </div>
            </div>
          </>
        );
      case "Practice-mixed":
      case "Practice":
      case "Bookmarks": {
        const visible = isMixed ? mixed : practice.filter(
          (q) => page === "Practice" || d[q.id]?.saved,
        );
        return (
          <section>
            {page !== "Bookmarks" && (
              <div className="bankOverview">
                <h2>{isMixed ? mixed.length + " mixed practice questions" : Q.length + " practice questions"}</h2>
                {!isMixed && <>
                <p>
                  {originals.length} originals · {mixed.length} mixed practice questions · {Q.length - originals.length - mixed.length} PYQs
                </p>
                <p>
                  Originals by subject{" · "}
                  {originalCounts.map(({ subject, count }) => subject + " (" + count + ")").join(" · ")}
                </p>
                </>}
                <div
                  className="sourceSwitch"
                  role="group"
                  aria-label="Question source"
                >
                  {[
                    ["", "All questions"],
                    ["original", "Originals"],
                    ["mixed", "Mixed Practice"],
                    ["paper", "PYQs"],
                  ].map(([source, label]) => (
                    <button
                      key={source}
                      aria-pressed={(isMixed ? "mixed" : filters.source || "") === source}
                      onClick={() => {
                        if (source === "mixed") return show("Practice-mixed");
                        if (isMixed) {
                          history.replaceState(null, "", "#Practice");
                          route("Practice");
                        }
                        F({ ...filters, source });
                      }}
                    >
                      {label}
                    </button>
                  ))}
                </div>
                {isMixed && (
                  <p className="mixedNote">
                    <strong>Which subject is this, and which concept should you apply?</strong>{" "}
                    Work that out for yourself across all eight subjects. We’ve hidden the subject and topic labels. You can still open a hint if you get stuck.
                  </p>
                )}
              </div>
            )}
            {!isMixed && controls}
            {isMixed ? <p role="status">{mixed.filter(q => d[q.id]?.attempts).length} of {mixed.length} attempted</p> : <p role="status">
              Showing {visible.length} of{" "}
              {page === "Practice"
                ? Q.length
                : Q.filter((q) => d[q.id]?.saved).length}{" "}
              questions
            </p>}
            {list(visible)}
          </section>
        );
      }
      case "Solve": {
        const group = (
          d.group?.includes(current.id)
            ? d.group
            : defaultGroup(current).map((x) => x.id)
        )
          .map(id => byId.get(id))
          .filter(Boolean);
        return (
          <Practice
            bank={group.map((q) => q.q)}
            data={d}
            save={update}
            i={group.indexOf(current)}
            move={(i) =>
              save({ position: Q.indexOf(group[i]), currentId: group[i].id })
            }
            show={show}
          />
        );
      }
      case "PYQs":
        return (
          <section>
            <strong>GATE DA · 2024–2026</strong>
            <p>
              Practise here with official keys and worked explanations. Text and
              notation have been adapted for the web. Each question includes its
              original layout for comparison.
            </p>
            <div className="years">
              {[2026, 2025, 2024].map((y) => (
                <button
                  key={y}
                  aria-pressed={filters.year == y}
                  onClick={() =>
                    F({ ...filters, year: filters.year == y ? "" : String(y) })
                  }
                >
                  <strong>{y}</strong>
                  <small>
                    {done.filter((q) => q.year === y).length} /{" "}
                    {y === 2024 ? 64 : 65} attempted
                  </small>
                </button>
              ))}
            </div>
            {controls}
            <p>
              {past.length} questions · Filtered by primary topic · Difficulty
              levels are estimates
            </p>
            {list(past)}
          </section>
        );
      case "Revision":
        return (
          <section>
            <strong>Previously missed</strong>
            <p>
              Retry any question here. Correct retries stay in the notebook and
              preserve your first attempt.
            </p>
            {controls}
            {list(
              wrong.filter((q) => matches(q.t, q.level, q.format)),
              true,
            )}
          </section>
        );
      case "Analytics":
        return (
          <>
            {stats}
            <section>
              <strong>Topic performance</strong>
              <p>
                First-try accuracy excludes questions where you opened a hint before your first check. All attempts still count towards progress.
              </p>
              {[...new Set(Q.filter((x) => x.level).map((x) => x.t))]
                .map((t) => {
                  let g = Q.filter((x) => x.t === t && x.level),
                    a = g.filter((x) => d[x.id]?.attempts),
                    eligible = a.filter((x) => !d[x.id].hinted),
                    c = eligible.filter((x) => d[x.id].first).length;
                  return { g, a, c, n: eligible.length, rate: eligible.length ? c / eligible.length : 2 };
                })
                .sort((x, y) => x.rate - y.rate)
                .map(({ g, a, c, n }) => (
                  <button
                    className="subject"
                    key={g[0].id}
                    onClick={() => open(g[0], g)}
                  >
                    {name(g[0])}
                    <small>
                      {a.length}/{g.length} attempted
                    </small>
                    <b>{percent(c, n)}</b>
                    <ChevronRight />
                  </button>
                ))}
            </section>
            <section>
              <strong>Practice history</strong>
              {list(done)}
            </section>
          </>
        );
      case "Tests":
        return <Catalogue paper={paper} choose={selectedPaper=>save({selectedPaper})} drill={drill} test={test} tests={tests}
          open={j=>{R(j);I(0);show("Scorecard")}}
          start={timed=>{
            if(timed && !test){
              const start=Date.now();
              tick(start);
              save({mockExam:{paperId:paper.id,choiceVersion:2,i:0,end:start+paper.minutes*60000}});
            } else if(!timed && !drill) saveDrill({paperId:paper.id,choiceVersion:2,i:0});
            show(timed?"Exam":"MockPractice");
          }}/>;
      case "Scorecard":
      case "MockPractice":
      case "Review":
      case "Exam": {
        const timed=page==="Exam", review=page==="Review";
        const x=timed?test:page==="MockPractice"?drill:tests[result];
        if(!x || (test && !timed)) return <button onClick={()=>show("Tests")}>Return to mock papers</button>;
        if(page==="Scorecard") return <Scorecard x={x} show={p=>{I(0);show(p)}}/>;
        const mockBank=bankFor(x.paperId,x.choiceVersion);
        function persist(patch){
          if(timed && Date.now()>=test.end) return finish();
          if(timed) save({mockExam:{...x,...patch}});
          else saveDrill({...x,...patch});
        }
        function submit(){
          if(confirm("Submit this exam and see your score? You cannot change answers after submitting.")) finish();
        }
        return <>
          <div className="row bar mockBar">
            <strong>{timed?clock+" remaining":review?"Answer review":"Untimed practice"}</strong>
            <button onClick={()=> timed?submit():show(review?"Scorecard":"Tests")}>
              {timed?"Submit exam":review?"Scorecard":"Mock papers"}
            </button>
          </div>
          <Practice mock test={timed} review={review} bank={mockBank}
            data={review?x.answers:x} i={review?idx:x.i}
            move={i=>review?I(i):persist({i,currentId:mockBank[i][0]})} save={persist} finish={submit}
            show={()=>show(review?"Scorecard":"Tests")}/>
        </>;
      }
      default:
        return (
          <>
            <section>
              <strong>
                {checkCount} of {T.length} topics completed
              </strong>
              <p>
                Check each topic when you finish studying it. This checklist is
                independent of practice scores.
              </p>
              <input
                type="search"
                placeholder="Search topics and subtopics"
                aria-label="Search syllabus"
                value={filters.q || ""}
                onChange={(e) => F({ q: e.target.value })}
              />
            </section>
            {S.map(([s, n]) => {
              const group = T.filter(
                ([t, a]) =>
                  t.startsWith(s) &&
                  a
                    .join(" ")
                    .toLowerCase()
                    .includes((filters.q || "").toLowerCase()),
              );
              return group.length ? (
                <details key={s} open={!!filters.q || page === "Syllabus-" + s}>
                  <summary>
                    {n} · {group.filter(([t]) => checks[t]).length}/
                    {group.length}
                  </summary>
                  {group.map(([t, [title, scope]]) => (
                    <label className="subject" key={t}>
                      <input
                        type="checkbox"
                        checked={!!checks[t]}
                        onChange={() =>
                          save({ checks: { ...checks, [t]: !checks[t] } })
                        }
                      />
                      <span>
                        {title}
                        <small>{scope}</small>
                      </span>
                    </label>
                  ))}
                </details>
              ) : null;
            })}
          </>
        );
    }
  }
  const clock = [Math.floor(timer/3600), Math.floor(timer/60)%60, timer%60].map(n=>String(n).padStart(2,"0")).join(":");
  const active = page.split("-")[0],
    title =
      {
        Solve: current.year
          ? "GATE DA " + current.year + " · Q" + current.n
          : name(current) + " · " + current.id,
        Revision: "Mistake notebook",
        PYQs: "Previous year questions",
        Exam: paper.title+" · Exam",
        MockPractice: paper.title+" · Practice",
        Scorecard: "Exam scorecard",
        Review: getPaper(tests[result]?.paperId).title+" · Answer review",
        Tests: "Mock papers",
        Home: "GATE DA practice guide",
        Dashboard: "Study dashboard",
      }[active] || active;
  return (
    <div className="shell">
      <div className="rail">
        <a href="#Home" className="brand" onClick={() => toggle(false)}>
          <Layers />
          GATE <em>DA</em>
        </a>
        <button
          className="mobile"
          aria-label="Toggle menu"
          aria-expanded={menu}
          onClick={() => toggle(!menu)}
        >
          <Menu />
        </button>
        <div className={menu ? "links expanded" : "links"}>
          {Object.entries(routes).map(([n, Icon]) => (
            <a
              key={n}
              className={
                (active === "Solve"
                  ? current.year
                    ? "PYQs"
                    : "Practice"
                  : ["Exam", "Review","Scorecard","MockPractice"].includes(active)
                    ? "Tests"
                    : active) === n
                  ? "chosen"
                  : ""
              }
              href={"#" + n}
              onClick={() => toggle(false)}
            >
              <Icon />
              {n === "Tests" ? "Mock papers" : n === "Revision" ? "Mistakes" : n}
            </a>
          ))}
        </div>
      </div>
      <main>
        <div className="row">
          <div className="eyebrow">GATE DA　/　2027</div>
          <small className="storageHint">
            {fail ? "Storage unavailable" : "Saved in this browser"}
          </small>
          <Appearance />
        </div>
        {fail && <p className="saveWarning" role="alert">
          Progress may not be saved. Keep this tab open and check your browser’s storage settings.
        </p>}
        <h1>{title}</h1>
        {test && page !== "Exam" && (
          <button className="bar" onClick={() => show("Exam")}>
            <Clock />
            Resume exam · {clock}
          </button>
        )}
        {content()}
      </main>
    </div>
  );
}
export default Hub;
