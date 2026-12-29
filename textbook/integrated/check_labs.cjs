/* npm install --prefix <temporary-directory> jsdom
   NODE_PATH=<temporary-directory>/node_modules node textbook/integrated/check_labs.cjs */
const {JSDOM, VirtualConsole} = require('jsdom')
const {join} = require('node:path')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const folder = join(__dirname, '../../integrated/library/resources/labs')
const files = fs.readdirSync(folder).filter(f=>f.endsWith('.html'))
for (const f of files) {
  const errors = []
  const vc = new VirtualConsole()
  vc.on('jsdomError', e => errors.push(e.cause || e))
  const dom = new JSDOM(fs.readFileSync(join(folder,f),'utf8'),
    {runScripts:'outside-only', pretendToBeVisual:true, virtualConsole:vc})
  const w = dom.window, doc = w.document
  try {
    for (const script of doc.scripts) w.eval(script.textContent)
    const controls = [...doc.querySelectorAll('input, select, button')]
    assert(controls.length || f==='A019.html',f)
    for (const control of controls) {
      if (control.type === 'range') control.value = control.value===control.max?control.min:control.max
      if (control.type === 'checkbox') control.checked = !control.checked
      if (control.tagName === 'SELECT') control.selectedIndex = control.options.length-1
      if (control.tagName === 'BUTTON') control.click()
      for (const type of ['input','change']) control.dispatchEvent(new w.Event(type,{bubbles:true}))
    }
    assert(!/NaN|undefined/.test(doc.querySelector('main').textContent),f)
    assert(!doc.querySelector('.lab[hidden],.experiment[hidden]'), f)
    assert(!errors.length, errors.map(String).join('\n'))
  } catch(e) {
    console.error(f,e.message)
    process.exitCode = 1
  } finally { w.close() }
}
console.log('Exercised', files.length, 'local controls in a simulated DOM')
