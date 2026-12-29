import { BookOpen, Timer, ArrowRight } from "lucide-react";
import { topics, subjects, day, grade } from "./content";
import paper from "./mock01.json";
export { paper };
const papers = [paper];
export const mockBank = paper.questions.map(q => [
  q.id, topics[q.topicCode][0], q.marks, q.prompt, q.options, q.answer, q.solution,
  { format:q.format, level:q.level, pitfall:q.pitfall, related:[] }
]);
const max = paper.questions.reduce((sum,q)=>sum+q.marks,0);

export function scoreExam(test) {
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
  return {answers,breakdown,answered,correctCount,score:thirds/3,day:day(),expired:Date.now()>=test.end};
}
import {validNumber} from "./content";

export function Catalogue({drill,test,tests,start,open}) {
  return <>
    <div className="row mockCount">
      <strong>{papers.length} mock {papers.length===1?"paper":"papers"} available</strong>
      <small>Difficulty scale · Easy / Moderate / Difficult</small>
    </div>
    <section>
      <div className="row"><h2>{paper.title}</h2><span className="difficulty">{paper.difficulty}</span></div>
      <p>{mockBank.length} questions · {max} marks · General Aptitude and all seven DA subjects</p>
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
        Attempt {tests.length-j} · {x.day} <b>{x.score.toFixed(2)} / {max}</b> Scorecard <ArrowRight/>
      </button>)}
    </section>}
  </>;
}

export function Scorecard({x,show}){
  return <>
    <section>
      <div className="row"><strong>{paper.title} · {paper.difficulty}</strong><small>{x.day} · {x.expired?"Time expired":"Submitted"}</small></div>
      <h2 className="mockTotal">{x.score.toFixed(2)} <small>/ {max}</small></h2>
      <p>{x.correctCount} correct · {x.answered-x.correctCount} incorrect · {mockBank.length-x.answered} skipped</p>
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
