import Prism from 'prismjs'
import 'prismjs/components/prism-python'
import 'prismjs/components/prism-sql'

export default function CodeBlock({ text }) {
  const language = /^\s*(select|with|update|insert into|create table)\b/i.test(text)
    ? 'sql' : /^(?:def |class |print\(|\w+\s*=(?!=)|for .* in )/m.test(text)
      ? 'python' : null
  if (!language || !text.includes('\n') && language !== 'sql') {
    return <pre>{text}</pre>
  }
  const html = Prism.highlight(text, Prism.languages[language], language)
  return (
    <span className="listing">
      <span className="listingTitle">{language === 'sql' ? 'SQL' : 'Python 3'}</span>
      <span className="listingBody">
        <span aria-hidden="true" className="lineNumbers">
          {text.split('\n').map((_, i) => i + 1).join('\n')}
        </span>
        <code tabIndex={0} dangerouslySetInnerHTML={{ __html: html }} />
      </span>
    </span>
  )
}
