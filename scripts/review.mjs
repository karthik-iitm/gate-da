import {originalFormat} from '../src/originalFormat.js'
import {pyqFigure} from '../src/pyqFigure.js'
import {readFileSync,writeFileSync,readdirSync,mkdirSync,renameSync,watch,existsSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const read = path => JSON.parse(readFileSync(path,'utf8'))
const target='review/GATE-DA-Complete-Question-Bank-Gemini-Review.json'
function generate(){
  const [subjects,topics,rows]=read('src/catalog.json')
  const pyq=read('src/pyq.json'), descriptions=read('scripts/figures.json')
  const furtherHints=read("src/furtherHints.json")
  const hints=read("src/hints.json")
  const questions=[], ids=new Set()
  function add(q,code){
    if(ids.has(q.id)||!q.prompt||!q.solution||!q.answer) throw Error(q.id)
    ids.add(q.id)
    questions.push({...q,hint:hints[q.id]??null,furtherHints:furtherHints[q.id]??[],subject:subjects[code[0]],topicCode:code,topic:topics[code][0],
      difficulty:q.source==='Mixed Practice' && q.level===3 ? 'Medium' : ['Unscored','Foundational','Easy','Moderate','Hard','Challenge'][q.level]})
  }
  for(const file of readdirSync('src/originals').filter(f=>f.endsWith('.json')).sort((a,b)=>a.localeCompare(b,'en',{numeric:true}))){
    for(const q of read('src/originals/'+file)){
      add({...q,source:'Original',format:originalFormat(q)},file.slice(0,-5))
    }
  }
  const originals=questions.length
  for(const [year,n,code,format,marks,level,secondary] of rows){
    const id=year+'-Q'+n
    const [prompt,options,answer,solution,hasFigure,pitfall]=pyq[id]
    delete pyq[id]
    const q={id,source:'PYQ',year,number:n,format,marks,level,prompt,options,answer,solution,pitfall,
      relatedTopics:secondary.map(t=>({code:t,topic:topics[t][0]}))}
    if(hasFigure){
      const {file}=pyqFigure(id)
      if(!existsSync('public/pyq/'+file)) throw Error(file)
      q.figure={description:descriptions[id]??null,
        requiresVisualCheck:!descriptions[id]||['2024-Q2','2024-Q9','2024-Q42','2024-Q53','2025-Q8','2026-Q3'].includes(id),
        url:'https://karthik-iitm.github.io/gate-da/pyq/'+file,
        originalLayoutUrl:'https://karthik-iitm.github.io/gate-da/pyq/'+id+'.webp'}
    }
    add(q,code)
  }
  if(Object.keys(pyq).length) throw Error('Unindexed PYQs')
  const mixed=read('src/mixed.json')
  for(const q of mixed) add({...q,source:'Mixed Practice'},q.topicCode)
  const mocks=readdirSync('src').filter(f=>/^mock\d{2}\.json$/.test(f)).sort().map(f=>read('src/'+f))
  for(const mock of mocks){
    for(const [index,q] of mock.questions.entries()){
      add({...q,number:index+1,source:mock.title,mockDifficulty:mock.difficulty},q.topicCode)
    }
  }
  const data={mixedQuestions:mixed.length,mockQuestions:mocks.reduce((n,m)=>n+m.questions.length,0),title:'GATE DA Complete Question Bank',total:questions.length,originals,previousYear:rows.length,
    conventions:'Options are A, B, C, D in array order. MSQ keys list all correct letters, which may be a single letter. NAT keys are numbers or inclusive ranges. MTA means marks to all. Math uses LaTeX. Figure descriptions are review aids. Check the linked images for visual details.',questions}
  mkdirSync('review',{recursive:true})
  const temp=target+'.'+process.pid
  writeFileSync(temp,JSON.stringify(data,null,2)+'\n')
  renameSync(temp,target)
  console.log(target,questions.length)
}
if(process.argv.includes('--watch')){
  let timer
  for(const dir of ['src','src/originals','public/pyq','scripts']){
    watch(dir,(_,name)=>{
      if(name&&!/\.json$|-fig\.webp$|-chart\.svg$/.test(name))return
      clearTimeout(timer)
      timer=setTimeout(()=>{try{generate()}catch(err){console.error(err)}},350)
    })
  }
}
generate()
