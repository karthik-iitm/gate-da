import { originalFormat } from '../src/originalFormat.js'
import { readFileSync, readdirSync } from 'node:fs'
import assert from 'node:assert/strict'
import katex from 'katex'
const read = f => JSON.parse(readFileSync(f,'utf8'))
const formats = new Map(read('review/GATE-DA-Complete-Question-Bank-Gemini-Review.json').questions.map(q => [q.id, q.format]))
const topics=read('src/catalog.json')[1], ids=new Set()
for(const file of readdirSync('src/originals').filter(f=>f.endsWith('.json'))){
 const rows=read('src/originals/'+file), subject=file.split('.')[0]
 assert.ok(topics[subject])
 for (let level=1;level<=5;level++) assert.equal(rows.filter(q=>q.level===level).length,3)
 for (const row of rows) {
   const kind = originalFormat(row)
   assert(['NAT','MSQ','MCQ'].includes(kind), row.id)
   if (row.format) assert.equal(row.format,kind,row.id)
   if (kind === 'MCQ') assert.equal(row.answer.length,1,row.id)
   if (kind === 'NAT') assert.equal(row.options.length,0,row.id)
   assert.equal(formats.get(row.id),kind,row.id)
 }
 for(const {id,skill,marks,prompt,options,answer,solution,pitfall} of rows){
  assert.ok(!ids.has(id) && id.startsWith(subject+'-') && skill && pitfall && solution && prompt && [1,2].includes(marks),id)
  ids.add(id)
  if(options.length){
   assert.equal(options.length,4)
   assert.equal(new Set(options).size,4)
   assert.match(answer,/^[ABCD]+$/)
   assert.equal([...new Set(answer)].sort().join(''),answer)
  }else assert.match(answer,/^-?\d+(\.\d+)?$/)
  for(const text of [prompt,...options,solution]){
   const plain=text.replace(/(\${1,2})(.+?)\1/gs,(_,delimiter,tex)=>{
     katex.renderToString(tex,{strict:'error',displayMode:delimiter==='$$'})
     return ''
   })
   assert.ok(!plain.includes('$') && !plain.includes('\\'),id)
  }
 }
}
console.log(ids.size,'originals passed content and LaTeX checks')
