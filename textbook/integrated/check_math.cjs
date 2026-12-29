/* Parse rendered notebook formulae with the Learning Center's local KaTeX installation. */
const fs = require('node:fs')
const path = require('node:path')
const katex = require('katex')
const root = path.join(__dirname,'../../integrated')
let count = 0
const errors = []
const projects = JSON.parse(fs.readFileSync(path.join(root,'resources/workshops.json'),'utf8'))
const books = projects.flatMap(project => project.workshops.map(([slug]) =>
  path.join(root,project.folder,slug + '.ipynb')))
if (books.length !== 20) throw new Error('Expected 20 workshops')
for (const file of books) {
  const book = JSON.parse(fs.readFileSync(file,'utf8'))
  for (const cell of book.cells.filter(c=>c.cell_type==='markdown')) {
    const text = cell.source.join('').replace(/```[\s\S]*?```|`[^`\n]+`/g, '')
    const expr = /\$\$([\s\S]*?)\$\$|\$([^$\n]+?)\$/g
    if (text.replace(expr, '').includes('$')) errors.push([file,cell.id,'unpaired dollar'])
    for (const [, block, inline] of text.matchAll(expr)) {
      const formula = (block || inline).replaceAll('&lt;', '<').replaceAll('&gt;', '>').replaceAll('&amp;', '&')
      try {
        katex.renderToString(formula,{displayMode:!!block,throwOnError:true,strict:'ignore'})
        count++
      } catch (err) {errors.push([file,cell.id,formula,err.message.slice(0,85)])}
    }
  }
}
console.log(count,'formulae parsed,',errors.length,'errors')
if (errors.length) {
  console.error(errors.slice(0,18))
  process.exitCode=1
}
