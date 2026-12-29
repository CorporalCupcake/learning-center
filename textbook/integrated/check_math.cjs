/* Parse rendered notebook formulae with the Learning Center's local KaTeX installation. */
const fs = require('node:fs')
const path = require('node:path')
const katex = require('katex')
const root = path.join(__dirname,'../../integrated')
let count = 0
const errors = []
const books = fs.readdirSync(root).filter(f=>f.endsWith('.ipynb'))
books.push('library/00-start.ipynb')
for (const folder of ['library/projects', 'library/studies']) {
  for (const file of fs.readdirSync(path.join(root,folder), {recursive:true})) {
    if (/^[0-9]{2}-[^/\\]+\.ipynb$/.test(path.basename(file)) && !file.includes('.ipynb_checkpoints')) {
      books.push(path.join(folder,file))
    }
  }
}
if (books.length !== 83) throw new Error('Expected 83 course notebooks')
for (const file of books) {
  const book = JSON.parse(fs.readFileSync(path.join(root,file),'utf8'))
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
