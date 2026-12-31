// An MSQ can have one correct option. Older originals store only the key.
export function originalFormat({ options, answer, format }) {
  if (!options.length) return "NAT";
  return format ?? (answer.length > 1 ? "MSQ" : "MCQ");
}
