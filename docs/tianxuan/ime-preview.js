// Browser-only interaction study. No game files, global keyboard hooks or storage.
function twoSet(raw) {
  const initials = 'rRseEfaqQtTdwWczxvg'
  const vowels = 'k o i O j p u P h hk ho hl y n nj np nl b m ml l'.split(' ')
  const finals = ' r R rt s sw sg e f fr fa fq ft fx fv fg a q qt t T d w c z x v g'.split(' ')
  const keys = raw.replace(/[A-Z]/g, c => 'REQTWOP'.includes(c) ? c : c.toLowerCase())
  let result = ''
  for (let i = 0; i < keys.length;) {
    const lead = initials.indexOf(keys[i])
    if (lead < 0 || !vowels.includes(keys[i+1])) {
      result += raw[i++]
      continue
    }
    i++
    let vowel = keys[i++]
    if (vowels.includes(vowel + keys[i])) vowel += keys[i++]
    let tail = ''
    if (finals.includes(keys[i]) && !vowels.includes(keys[i+1])) {
      tail = keys[i++]
      if (finals.includes(tail + keys[i]) && !vowels.includes(keys[i+1])) tail += keys[i++]
    }
    result += String.fromCharCode(0xac00 + (lead * 21 + vowels.indexOf(vowel)) * 28 + finals.indexOf(tail))
  }
  return result
}

// Keep the existing 2A results, selection, paging and return path.
const assisted = document.body.dataset.method === 'keys'
let composing = false
function preview(input) {
  if (!assisted) return
  const header = app.querySelector('header')
  const label = header.querySelector('output') || header.appendChild(document.createElement('output'))
  label.textContent = '두벌식  /  ' + (twoSet(input.value) || '입력 대기')
}
function setup() {
  const input = app.querySelector('input')
  if (!input) return
  input.autocomplete = 'off'
  input.spellcheck = false
  if (assisted) input.placeholder = '영문 두벌식'
  preview(input)
}
app.addEventListener('compositionstart', () => {composing = true})
app.addEventListener('compositionend', e => {composing = false; preview(e.target)})
app.addEventListener('input', e => {if (e.target.matches('input')) preview(e.target)})
app.addEventListener('keydown', e => {
  if (composing || e.isComposing || e.keyCode === 229) e.stopPropagation()
})
app.addEventListener('submit', e => {
  e.preventDefault()
  e.stopImmediatePropagation()
  if (composing) return
  const value = app.querySelector('input').value.trim()
  query = assisted ? twoSet(value) : value
  resetPage()
}, true)
new MutationObserver(setup).observe(app, {childList:true})
query = ''
resetPage()
setup()
