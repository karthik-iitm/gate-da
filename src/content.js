import raw from "./catalog.json";

export const [subjects, topics, rows] = raw;
export const levels = [
  "Marks to all · Unscored",
  "Foundational",
  "Easy",
  "Moderate",
  "Hard",
  "Challenge",
];
import archive from "./pyq.json";
export const previous = rows.map(
  ([year, n, t, format, marks, level, secondary]) => {
    const id = year + "-Q" + n;
    const [prompt, opts, answer, solution, figure, pitfall] = archive[id];
    return {
      id,
      t,
      year,
      n,
      format,
      level,
      secondary,
      q: [
        id,
        topics[t][0],
        marks,
        prompt,
        opts,
        answer,
        solution,
        {
          format,
          figure,
          year,
          n,
          level,
          pitfall,
          related: secondary.map((i) => topics[i][0]),
        },
      ],
    };
  },
);
const sets = import.meta.glob("./originals/*.json", {
  eager: true,
  import: "default",
});
export const originals = Object.values(sets)
  .sort((a, b) => a[0].id.localeCompare(b[0].id, "en", { numeric: true }))
  .flat()
  .map(
    ({
      id,
      level,
      marks,
      skill,
      prompt,
      options,
      answer,
      solution,
      pitfall,
      figure,
    }) => {
      const t = id.split("-")[0];
      const format = !options.length
        ? "NAT"
        : answer.length > 1
          ? "MSQ"
          : "MCQ";
      const meta = { level, format, skill, pitfall, figure, related: [] };
      return {
        id,
        t,
        level,
        format,
        skill,
        q: [id, topics[t][0], marks, prompt, options, answer, solution, meta],
      };
    },
  );
export const questions = [...previous, ...originals];
export const papers = { 2024: true, 2025: true, 2026: true };
export const validNumber = value => /^[+-]?(?:\d+\.?\d*|\.\d+)$/.test(value);
export function grade(answer, value, nat) {
  if (!nat) return answer === value;
  if (!validNumber(value)) return false;
  const [lo, hi = lo] = String(answer).split(" to ").map(Number);
  return Number(value) >= lo && Number(value) <= hi;
}
export const day = (offset = 0) => {
  let d = new Date();
  d.setDate(d.getDate() + offset);
  return d.toLocaleDateString("sv-SE");
};
export function record(r, correct) {
  const { stage, due, ...previous } = r;
  return {
    ...previous,
    correct,
    first: r.first ?? correct,
    solved: r.solved || correct,
    attempts: (r.attempts || 0) + 1,
  };
}
