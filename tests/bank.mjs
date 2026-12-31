import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import katex from 'katex'
const {questions} = JSON.parse(readFileSync('review/GATE-DA-Complete-Question-Bank-Gemini-Review.json'))
const prompts=new Set()
const paragraphs=new Map()
let count=0
for (const q of questions) {
  assert(q.answer==="MTA" || q.hint?.trim(), q.id)
  const steps = [q.hint, ...q.furtherHints]
  assert.equal(new Set(steps).size, steps.length, q.id)
  assert(q.furtherHints.every(h => h.trim() && h !== q.solution),q.id)
  assert(q.answer!=="MTA" || !q.furtherHints.length,q.id)
  assert(q.solution.trim() && q.pitfall.trim() && q.subject && q.topic, q.id)
  for (const part of q.solution.split(/\n\s*\n/)) {
    const paragraph=part.trim().replace(/\s+/g,' ')
    assert(paragraph && paragraph.split('$').length%2 && paragraph.split('`').length%2, q.id)
    if (paragraph.length < 50) continue
    const previous=paragraphs.get(paragraph)
    assert(!previous, `Repeated solution paragraph in ${previous} and ${q.id}`)
    paragraphs.set(paragraph,q.id)
  }
  assert(!prompts.has(q.prompt.trim()), q.id)
  prompts.add(q.prompt.trim())
  if (q.id === '2024-Q32') {
    // Each deque operation needs a real line break, not a printed escape.
    const operations = q.prompt.split('`')[1]
    assert.equal(operations.split('\n').length, 7, q.id)
    assert.doesNotMatch(operations, /\\n/, q.id)
  }
  if (q.source === 'PYQ' && q.figure?.url.endsWith('.svg')) {
    assert(q.figure.description?.trim(), q.id)
    const file = new URL(q.figure.url).pathname.split('/').pop()
    const svg = readFileSync('public/pyq/' + file, 'utf8')
    assert.match(svg, /<svg\b[^>]*\bviewBox=/, q.id)
  }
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
  for (const txt of [q.prompt,...q.options,q.solution,q.hint??"",...q.furtherHints,q.pitfall]) {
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
