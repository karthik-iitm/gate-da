import { BookOpen, Timer, ArrowRight } from "lucide-react";
import { topics, subjects, day, grade } from "./content";
import legacyChoices from "./legacyMockChoices.json";
const files = import.meta.glob("./mock[0-9][0-9].json", {eager:true, import:"default"});
export const papers = Object.keys(files).sort().map(file=>files[file]);
export const getPaper = id => papers.find(p=>p.id===id) ?? papers[0];
// Keep the original wording and grading together for pre-revision attempts.
const previousPapers = papers.map(p => ({...p, questions:p.questions.map(q => {
  const old = legacyChoices[q.id];
  if (!old) return q;
  const options = [...q.options];
  options[old.index] = old.option;
  return {...q, options, answer:old.answer, solution:old.solution};
})}));
const makeBanks = list => Object.fromEntries(list.map(p=>[p.id,p.questions.map(q => [
  q.id, topics[q.topicCode][0], q.marks, q.prompt, q.options, q.answer, q.solution,
  { format:q.format, level:q.level, pitfall:q.pitfall, figure:q.figure, related:[] }
])]));
const banks = makeBanks(papers), previousBanks = makeBanks(previousPapers);
export const bankFor = (id, version) => (version === 1 ? previousBanks : banks)[getPaper(id).id];
const total = paper => paper.questions.reduce((sum,q)=>sum+q.marks,0);

export function scoreExam(test) {
  const current=getPaper(test.paperId);
  const paper=test.choiceVersion === 1 ? previousPapers.find(p=>p.id===current.id) : current;
  const answers = {}, breakdown = {};
  let thirds=0, answered=0, correctCount=0;
  for(const q of paper.questions){
    const subject = subjects[q.topicCode[0]];
    const row = breakdown[subject] ??= {thirds:0,max:0};
    const nat=q.format==="NAT";
    let value=test[q.id]?.value || "";
    if(nat && !validNumber(value)) value="";
    const correct=!!value && grade(q.answer,value,nat);
    const points=correct ? 3*q.marks : value && q.format==="MCQ" ? -q.marks : 0;
    thirds+=points;
    row.thirds+=points;
    row.max+=q.marks;
    if(value) answered++;
    if(correct) correctCount++;
    answers[q.id]={value,correct,solved:correct,attempts:value?1:0};
  }
  return {choiceVersion:test.choiceVersion ?? 2,paperId:paper.id,answers,breakdown,answered,correctCount,score:thirds/3,day:day(),expired:Date.now()>=test.end};
}
import {validNumber} from "./content";

export function Catalogue({paper,choose,drill,test,tests,start,open}) {
  const max=total(paper);
  return <>
    <div className="row mockCount">
      <strong>{papers.length} mock {papers.length===1?"paper":"papers"} available</strong>
      <small>{test?"Submit the active exam to unlock the other papers.":"Select a paper, then choose a mode."}</small>
    </div>
    <div className="paperPicker" role="group" aria-label="Choose a mock paper">
      {papers.map(p=><button key={p.id} aria-pressed={paper.id===p.id}
        disabled={!!test && paper.id!==p.id} onClick={()=>choose(p.id)}>
        <strong>{p.title}</strong>
        <span className="difficulty" data-level={p.difficulty}>{p.difficulty}</span>
      </button>)}
    </div>
    <section>
      <div className="row"><h2>{paper.title}</h2><small>{paper.difficulty}</small></div>
      <p>{paper.questions.length} questions · {max} marks · General Aptitude and all seven DA subjects</p>
      <div className="mockModes">
        <div>
          <h3><BookOpen/> Practice mode</h3>
          <p>Work at your own pace. Check each answer for a worked solution and retry as needed. No scorecard.</p>
          <button disabled={!!test} onClick={()=>start(false)}>{drill?"Resume practice":"Start practice"} <ArrowRight/></button>
        </div>
        <div>
          <h3><Timer/> Exam mode</h3>
          <p>3 hours, without pauses. The timer keeps running if you leave. Submit or let time expire to see your scorecard and solutions.</p>
          <button className="primary" onClick={()=>start(true)}>{test?"Resume exam":"Start exam"} <ArrowRight/></button>
        </div>
      </div>
      <p>Both modes use the same questions. {test?"Practice and answer reviews unlock after submission.":"For a fresh attempt, take the exam first."}</p>
      <p><b>Marking</b> · Wrong MCQs lose ⅓ of the question’s marks. MSQs require all correct choices and no others. No penalty for MSQs, NATs or skipped questions.</p>
    </section>
    {tests.length>0 && !test && <section><h2>Exam history</h2>
      {tests.map((x,j)=><button className="row item" key={j} onClick={()=>open(j)}>
        {getPaper(x.paperId).title} · Attempt {tests.length-j} · {x.day} <b>{x.score.toFixed(2)} / {total(getPaper(x.paperId))}</b> Scorecard <ArrowRight/>
      </button>)}
    </section>}
  </>;
}

export function Scorecard({x,show}){
  const paper=getPaper(x.paperId), max=total(paper);
  return <>
    <section>
      <div className="row"><strong>{paper.title} · {paper.difficulty}</strong><small>{x.day} · {x.expired?"Time expired":"Submitted"}</small></div>
      <h2 className="mockTotal">{x.score.toFixed(2)} <small>/ {max}</small></h2>
      <p>{x.correctCount} correct · {x.answered-x.correctCount} incorrect · {paper.questions.length-x.answered} skipped</p>
    </section>
    <section>
      <h2>Marks by subject</h2>
      <p>Each bar shows the share of available marks earned after penalties.</p>
      {Object.entries(x.breakdown).map(([name,{thirds,max}])=>
        <div className="mockSubject" key={name}>
          <div className="row"><span>{name}</span><b>{(thirds/3).toFixed(2)} / {max}</b></div>
          <div className="mockTrack"><div style={{width:Math.abs(thirds)*100/(3*max)+"%",background:thirds<0?"var(--error)":"var(--green)"}}/></div>
        </div>)}
      <div className="row"><button onClick={()=>show("Tests")}>Mock papers</button>
      <button className="primary" onClick={()=>show("Review")}>Review answers <ArrowRight/></button></div>
    </section>
  </>;
}
