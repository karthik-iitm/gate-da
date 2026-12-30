import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import katex from 'katex'
const {questions} = JSON.parse(readFileSync('review/GATE-DA-Complete-Question-Bank-Gemini-Review.json'))
const prompts=new Set()
let count=0
for (const q of questions) {
  assert(q.answer==="MTA" || q.hint?.trim(), q.id)
  assert(q.solution.trim() && q.pitfall.trim() && q.subject && q.topic, q.id)
  assert(!prompts.has(q.prompt.trim()), q.id)
  prompts.add(q.prompt.trim())
  if(q.format==='NAT'){
    assert.equal(q.options.length,0,q.id)
    if(q.answer!=='MTA'){
      const [a,b=a]=q.answer.split(' to ').map(Number)
      assert(Number.isFinite(a) && Number.isFinite(b) && a<=b,q.id)
    }
  }else{
    assert.equal(q.options.length,4,q.id)
    for (const option of q.options) {
      // Guard against dropped verbs in matrix statements such as L6-15.
      assert.doesNotMatch(option, /^\$[^$]+\$\s+(?:always\s+)?(?:invertible|singular|orthogonal|symmetric)(?:[.]|$)/i, q.id)
    }
    assert.equal(new Set(q.options.map(x=>x.trim())).size,4,q.id)
    assert.match(q.answer,q.format==='MCQ'?/^[ABCD]$/:/^[ABCD]+$/,q.id)
    assert.equal([...new Set(q.answer)].sort().join(''),q.answer,q.id)
  }
  for (const txt of [q.prompt,...q.options,q.solution,q.hint??"",q.pitfall]) {
    const parts=txt.split('`')
    assert(parts.length%2,q.id)
    for(const s of parts.filter((_,i)=>i%2===0)){
      const plain=s.replace(/(\$\$?)(.+?)\1/gs,(_,d,t)=>{
        katex.renderToString(t,{strict:'error',displayMode:d==='$$'})
        count++
        return ''
      })
      // Code is literal. In student-facing prose, keep every numerical value
      // and mathematical operator inside a complete KaTeX expression.
      assert.doesNotMatch(plain, /\b\d+(?:\.\d+)?\b|[∃∀∑∫≤≥≈≠×÷√∩∪∈±−⁰¹²³⁴⁵⁶⁷⁸⁹₀-₉]/u, q.id)
      assert.doesNotMatch(s, /\d\.\$\d|\d\$\.\d|\d\$!/, q.id)
      assert(!plain.includes('$') && !plain.includes('\\'),q.id)
    }
  }
}
console.log(questions.length,'records and',count,'formulas passed')
