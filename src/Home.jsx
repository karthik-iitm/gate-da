import { useRef } from "react";
import { ArrowRight, Info, HardDrive } from "lucide-react";
import { originals, previous, mixed } from "./content";

export default function Home({ onReset }) {
  const resetDialog = useRef(null);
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
          <p>Project credits</p>
          <ul>
            <li>GPT-6.3 Astra (Light) for website UI/UX.</li>
            <li>GPT-6.3 Astra (Light/Medium) for question creation.</li>
            <li>GPT-6.3 Astra (Medium/High) for question review.</li>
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
            {(originals.length + previous.length + mixed.length).toLocaleString("en-IN")} questions across all eight GATE DA subjects. Choose from{" "}
            {originals.length.toLocaleString("en-IN")} originals, {mixed.length} mixed practice questions and{" "}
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
        <a href="#Tests">
          <span>Mock papers <ArrowRight /></span>
          <p>
            Choose from five papers (one Easy, two Medium and two Hard). Practise without a timer or sit a
            three-hour exam with a scorecard and subject breakdown.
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
                level or format. Choose <b>Originals</b> for AI-generated practice questions or <b>PYQs</b> for previous-year questions. Use <a href="#Practice-mixed">Mixed Practice</a> to identify the subject and concept yourself, without labels or filters.
              </p>
            </div>
          </li>
          <li>
            <div>
              <h3>Try a question</h3>
              <p>
                Choose one option for MCQ, select all correct options for MSQ (one or more),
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
                Use <b>Show hint</b> in Practice, PYQs or untimed mock practice.
                If you’re still stuck, choose <b>Show next hint</b> where available.
                Opening a hint before your first check excludes the question
                from first-try accuracy. A correct retry still counts as solved. Mark topics complete in the syllabus when you
                finish studying them.
              </p>
            </div>
          </li>
          <li>
            <div>
              <h3>Take a mock exam</h3>
              <p>
                Open <a href="#Tests">Mock papers</a> and choose a mode.
                Both modes use the chosen paper’s 65 questions, starting with 10 General
                Aptitude questions followed by 55 mixed technical questions.
                Practice lets you check each answer immediately. In exam mode,
                the timer keeps running even if you leave. Submit or let time
                expire to see your score out of 100, marks by subject and worked solutions.
              </p>
            </div>
          </li>
        </ol>
        <p className="storage">
          <HardDrive aria-hidden="true" />
          Progress, bookmarks and mock attempts stay in this browser on this device.
          {" "}When answer choices change, you may need to select an answer again. Your attempt history is preserved. If a storage warning appears, keep the tab open and check your browser’s storage settings.
        </p>
        <button className="clearData" onClick={() => resetDialog.current.showModal()}>
          Clear all site data
        </button>
        <dialog className="resetDialog" ref={resetDialog} aria-labelledby="resetTitle" aria-describedby="resetInfo">
          <h2 id="resetTitle">Clear all GATE DA data?</h2>
          <p id="resetInfo">
            This permanently deletes your progress, bookmarks, mistakes, syllabus
            checks, mock results, any active exam and theme preference from this
            browser. You can’t undo this.
          </p>
          <div className="row">
            <button onClick={() => resetDialog.current.close()}>Cancel</button>
            <button className="eraseData" onClick={onReset}>Delete all data</button>
          </div>
        </dialog>
      </section>
    </div>
  );
}
