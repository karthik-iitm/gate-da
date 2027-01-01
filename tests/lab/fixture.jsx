import React from "react";
import {createRoot} from "react-dom/client";
import {flushSync} from "react-dom";
import Practice, {Hint} from "../../src/Practice";
import {questions, validNumber} from "../../src/content";
import {papers, bankFor, scoreExam} from "../../src/Mocks";
import hints from "../../src/hints.json";
import steps from "../../src/furtherHints.json";

const subset = new Set(window.labIds || []);
const rows = [...questions.map(x=>x.q), ...papers.flatMap(p=>bankFor(p.id))].filter(([id])=>!subset.size || subset.has(id));
const root = createRoot(document.querySelector("main"));
window.lab = {
  validNumber, papers, scoreExam, size:rows.length,
  render(start, count) {
    flushSync(()=>root.render(rows.slice(start,start+count).map(q=>{
      const [id,,,,,answer] = q;
      return <div key={id} data-id={id}>
        <Practice bank={[q]} i={0} data={{[id]:{correct:true,value:answer.split(' to ')[0]}}}/>
        {hints[id] && <section><Hint text={hints[id]} steps={steps[id]} attempted/></section>}
      </div>;
    })));
    for(let i=0;i<=Math.max(0,...rows.slice(start,start+count).map(q=>steps[q[0]]?.length||0));i++){
      flushSync(()=>document.querySelectorAll(i?".hint button:nth-of-type(2)":".hint button:first-child").forEach(b=>b.click()));
    }
  }
};
