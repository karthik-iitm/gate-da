import { ArrowRight, Info, HardDrive } from "lucide-react";
import { originals, previous } from "./content";

export default function Home() {
  return (
    <div className="welcome">
      <section className="notice">
        <Info aria-hidden="true" />
        <div>
          <h2>AI disclaimer</h2>
          <p>
            AI generated this entire website, including the original practice
            questions and worked solutions.{" "}
            <strong>No human has verified the content yet.</strong>
          </p>
          <p>
            Previous-year questions and answer keys come from official GATE
            papers. Transcriptions, grading and explanations may contain errors.
            Check important answers against the official keys or a trusted
            textbook.
          </p>
          <p>The models used in this project are:</p>
          <ul>
            <li>GPT-6.3 Astra (Light) for website UI/UX.</li>
            <li>GPT-6.3 Astra (Light/Medium) for question creation and review.</li>
            <li>Gemini Neon (High) for independent question review.</li>
          </ul>
        </div>
      </section>
      <h2>How to use this website</h2>
      <p>
        Choose a section in the sidebar or open the menu on your phone. You can
        also start here. Use the sun or moon button at the top right to switch between light and dark modes.
      </p>
      <div className="startLinks">
        <a href="#Practice">
          <span>
            Practice <ArrowRight />
          </span>
          <p>
            {originals.length + previous.length} questions across GATE DA
            subjects. Choose from {originals.length} originals and{" "}
            {previous.length} previous-year questions.
          </p>
        </a>
        <a href="#PYQs">
          <span>
            Previous-year questions <ArrowRight />
          </span>
          <p>
            {previous.length} questions from GATE DA 2024–2026. Choose a year or
            filter by topic. Open the original layout to compare a question with
            the paper.
          </p>
        </a>
      </div>
      <section className="guide">
        <ol>
          <li>
            <div>
              <h3>Choose what to study</h3>
              <p>
                Search the <a href="#Syllabus">Syllabus</a> for a topic. In{" "}
                <a href="#Practice">Practice</a>, filter by subject, topic,
                level or format. Choose <b>Originals</b> for AI-generated practice questions or <b>Past papers</b> for previous-year questions.
              </p>
            </div>
          </li>
          <li>
            <div>
              <h3>Try a question</h3>
              <p>
                Choose one option for MCQ, select every correct option for MSQ,
                or enter a number for NAT. Select <b>Check answer</b> to see the
                result and worked solution. Use the numbered palette to jump
                between questions.
              </p>
            </div>
          </li>
          <li>
            <div>
              <h3>Review and retry</h3>
              <p>
                Select <b>Save</b> to add a question to{" "}
                <a href="#Bookmarks">Bookmarks</a>. Incorrect answers appear in{" "}
                <a href="#Revision">Mistakes</a> and stay there after a
                successful retry.
              </p>
            </div>
          </li>
          <li>
            <div>
              <h3>Track your progress</h3>
              <p>
                Resume from the <a href="#Dashboard">Dashboard</a> or open{" "}
                <a href="#Analytics">Analytics</a> to review topic performance.
                A correct retry counts as solved. First-try accuracy keeps your
                original result. Mark topics complete in the syllabus when you
                finish studying them.
              </p>
            </div>
          </li>
        </ol>
        <p className="storage">
          <HardDrive aria-hidden="true" />
          Progress and bookmarks stay in this browser on this device. Clearing
          site data erases them.
        </p>
      </section>
    </div>
  );
}
