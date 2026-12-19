'use strict'

const $ = id => document.getElementById(id)
const all = selector => Array.from(document.querySelectorAll(selector))
const pressed = (el, active) => el.setAttribute('aria-pressed', String(active))
const names = ['Light', 'Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold', 'Black']
const preference = 'geocarbon.lang'
let locale = 'en'
const t = (en, de) => locale === 'de' ? de : en
const samples = {
  en: ['GeoCarbon Sans', 'ChatGuessr', 'Across the Alps', 'Route No. 7', '48°12’ N 16°22’ E', 'Where are you?'],
  de: ['GeoCarbon Sans', 'ChatGuessr', 'Über die Alpen', 'Straße Nr. 7', '48°12’ N 16°22’ E', 'Wo bist du?']
}
let customSample = false
const tester = $('tester')
const weight = $('weight')
const size = $('size')
const space = $('space')
const italic = $('italic')
const fonts = "'GeoCarbon Sans VF'"
const two = n => String(n).padStart(2, '0')
const unicode = cp => 'U+' + cp.toString(16).toUpperCase().padStart(4, '0')
let current = 0
let manualSize = false
let toastTimer

function notify(message) {
  clearTimeout(toastTimer)
  $('toast').textContent = message
  toastTimer = setTimeout(() => { $('toast').textContent = '' }, 2300)
}

function progress(control) {
  const ratio = (control.value - control.min) / (control.max - control.min)
  control.style.setProperty('--progress', ratio * 100 + '%')
}

function fit() {
  const limit = $('stage').clientWidth
  if (manualSize || !limit) return
  const text = tester.innerText.trim() || tester.dataset.empty
  const context = document.createElement('canvas').getContext('2d')
  context.font = (italic.checked ? 'italic ' : '') + weight.value + ' 200px ' + fonts
  const measure = t => context.measureText(t).width / 200 + t.length * space.value / 100
  const mobile = window.innerWidth <= 620
  const pieces = text.split(mobile ? /\s+/ : /\n/)
  const units = Math.max(...pieces.slice(0, 250).map(measure), 1)
  let target = Math.min(limit * (mobile ? .215 : .19), limit / (units + .39))
  if (text.length > 38) target = Math.max(target, Math.min(42, limit * .055))
  size.value = Math.floor(target)
}

function render() {
  const w = Number(weight.value)
  const em = space.value / 100
  const style = italic.checked ? 'italic' : 'normal'
  fit()
  const name = w % 100 === 0 ? ' ' + names[(w - 300) / 100] : ''
  $('weightOut').textContent = w + name
  $('sizeOut').textContent = size.value + ' px'
  $('spaceOut').textContent = em.toLocaleString(locale) + ' em'
  Object.assign(tester.style, {
    fontStyle: style, fontWeight: w, fontSize: size.value + 'px', letterSpacing: em + 'em'
  })
  $('css').textContent = [
    '<link rel="stylesheet" href="./variable.css">',
    '<style>',
    t('  .type-sample {', '  .schriftprobe {'),
    '    font-family: ' + fonts + ', sans-serif;',
    '    font-weight: ' + w + ';',
    '    font-style: ' + style + ';',
    '    letter-spacing: ' + em + 'em;',
    '  }',
    '</style>'
  ].join('\n')
  for (const control of [weight, size, space]) progress(control)
}

function chooseSample(n) {
  customSample = false
  current = (n + samples[locale].length) % samples[locale].length
  tester.textContent = samples[locale][current]
  $('count').textContent = two(current + 1) + ' / ' + two(samples[locale].length)
  manualSize = false
  render()
}

function palette(button) {
  $('map').dataset.color = button.dataset.bg
  all('[data-bg]').forEach(b => pressed(b, b === button))
}

function selectText(node) {
  node.focus({ preventScroll: true })
  const range = document.createRange()
  range.selectNodeContents(node)
  const sel = getSelection()
  sel.removeAllRanges()
  sel.addRange(range)
}

$('prev').onclick = () => chooseSample(current - 1)
$('next').onclick = () => chooseSample(current + 1)
$('write').onclick = () => selectText(tester)
tester.addEventListener('input', () => {
  customSample = true
  $('count').textContent = t('Custom text', 'Eigener Text')
  render()
})
tester.addEventListener('blur', () => {
  if (!tester.innerText.trim()) chooseSample(current)
})
tester.addEventListener('keydown', e => {
  if (e.key === 'Escape') tester.blur()
})
weight.oninput = italic.onchange = space.oninput = render
size.oninput = () => { manualSize = true; render() }
all('[data-bg]').forEach(button => { button.onclick = () => palette(button) })
$('resetBtn').onclick = () => {
  for (const control of [weight, space]) control.value = control.defaultValue
  italic.checked = true
  palette(all('[data-bg]')[0])
  chooseSample(0)
}
document.fonts.ready.then(render)
window.addEventListener('resize', render)
render()

// Der Pfad und die Griffpunkte stammen aus den jeweiligen statischen Black-Dateien.
const englishNotes = {
  d: 'The bowl of the d curves up to meet the stem. That extra arc smooths out a sharp corner at the join.',
  s: 'The narrow turn in the middle of the s sets the rhythm when two appear side by side.',
  W: 'The diagonals of the W meet in sharp points inside the letter. The outer corners at the base are gently rounded.',
  ß: 'The ß needs two distinct spaces inside the letter. The upper curve is tighter than the lower one.',
  '↗': 'The arrowhead and diagonal shaft are drawn within a single em square.'
}
const germanNotes = {
  d: 'Beim d steigt der Bauch in einem eigenen Bogen zum Stamm an. So verschwindet die spitze Kante am Ansatz.',
  s: 'Beim s entscheidet der schmale Übergang in der Mitte darüber, wie ruhig zwei s nebeneinander aussehen.',
  W: 'Beim W laufen die Diagonalen innen spitz zusammen. Die äußeren Füße sind weich gerundet.',
  ß: 'Das ß braucht zwei klare Innenräume. Der obere Bogen fällt enger aus als der untere.',
  '↗': 'Die Pfeilspitze und der diagonale Schaft sind im selben Geviert gezeichnet.'
}
let letter = 'd'
let points = true
let older = false
function draw() {
  const choices = window.kurven[letter]
  $('old').disabled = !choices.draft
  if ($('old').disabled) older = false
  const version = older ? t('Early draft', 'Früher Entwurf') : '1.0'
  const shape = older ? choices.draft : choices.release
  const [left, bottom, right, top] = shape.bounds
  const x = (left + right) / 2
  const w = Math.max(right - left + 170, (top - bottom) * 1.3)
  const view = $('outline')
  view.setAttribute('viewBox', [x - w / 2, -top - 55, w, top - bottom + 110].join(' '))
  const guides = [bottom, top].map(y =>
    '<path d="M' + (x - w) + ' ' + y + 'h' + (w * 2) + '" stroke="#141418" stroke-width="2" opacity=".38" stroke-dasharray="9 10"/>'
  ).join('')
  const controls = shape.lines.map(line =>
    '<polyline points="' + line.join(' ') + '" fill="none" stroke="#52534f" stroke-width="3"/>'
  ).join('')
  const dots = (items, color) => items.map(([a, b]) =>
    '<circle cx="' + a + '" cy="' + b + '" r="10" stroke="#11140f" fill="' + color + '" stroke-width="3"/>'
  ).join('')
  view.innerHTML = '<g transform="scale(1 -1)">' + guides +
    '<path d="' + shape.path + '" fill="#13150f"/>' +
    (points ? controls + dots(shape.off, '#faf9f3') + dots(shape.on, '#d4fc4b') : '') + '</g>'
  view.setAttribute('aria-label', t('Character ', 'Zeichen ') + letter + ' · ' + version)
  $('curveCode').textContent = unicode(letter.codePointAt(0)) + '  /  ' + version
  $('detail').textContent = older
    ? t('Select “Early draft” again to return to version 1.0.',
        'Wähle „Früher Entwurf“ erneut, um zu Version 1.0 zurückzukehren.')
    : t(englishNotes, germanNotes)[letter]
  pressed($('points'), points)
  pressed($('old'), older)
  all('#letters button').forEach(b => pressed(b, b.textContent === letter))
}
for (const ch of Object.keys(englishNotes)) {
  const btn = document.createElement('button')
  btn.textContent = ch
  btn.onclick = () => { letter = ch; draw() }
  $('letters').append(btn)
}
$('old').onclick = () => { older = !older; draw() }
$('points').onclick = () => { points = !points; draw() }
draw()

const line = $('line')
function waterfall() {
  all('.cut div').forEach(row => { row.textContent = line.value || line.defaultValue })
}
names.forEach((name, i) => {
  const row = document.createElement('div')
  row.className = 'cut'
  const w = 300 + 100 * i
  row.innerHTML = '<span class="mono">' + w + ' ' + name + '</span><div dir="auto" style="font-weight:' + w + '"></div>'
  $('waterfall').append(row)
})
line.oninput = waterfall
waterfall()
const styles = all('#familyStyle button')
styles.forEach((button, i) => {
  button.onclick = () => {
    styles.forEach(b => pressed(b, b === button))
    $('waterfall').style.fontStyle = i === 1 ? 'italic' : 'normal'
  }
})
$('readWeight').oninput = () => {
  const input = $('readWeight')
  $('readOut').textContent = input.value
  $('digits').parentElement.style.fontWeight = input.value
  progress(input)
}
$('readWeight').oninput()
$('tabular').onchange = () => {
  $('digits').parentElement.style.fontVariantNumeric = $('tabular').checked ? 'tabular-nums' : 'proportional-nums'
}
const paragraph = $('paragraph')
const paragraphEN = paragraph.textContent
const paragraphDefault = () => t(paragraphEN, paragraph.dataset.de)
paragraph.onblur = () => {
  if (!paragraph.innerText.trim()) paragraph.textContent = paragraphDefault()
}

const glyphs = window.zeichensatz
const filters = [
  (n, name) => name.startsWith('LATIN '),
  n => 'ÄÖÜäöüßẞ„“”‚‘’–—…€'.includes(String.fromCodePoint(n)),
  (n, name, category) => category[0] === 'N',
  (n, name, category) => category[0] === 'P',
  (n, name, category) => category[0] === 'S',
  (n, name) => name.includes('CYRILLIC'),
  (n, name) => name.includes('HEBREW'),
  (n, name) => name.includes('ARABIC'),
  () => true
]
const visibleGlyph = ([cp, name, category]) => {
  if (['Z', 'C'].includes(category[0])) return '␣'
  return (category[0] === 'M' ? '◌' : '') + String.fromCodePoint(cp)
}
let selectedChar = 'G'
function pick(glyph, button) {
  const [cp, name] = glyph
  selectedChar = String.fromCodePoint(cp)
  $('giant').textContent = visibleGlyph(glyph)
  $('glyphName').textContent = unicode(cp) + ' · ' + name
  all('#grid [aria-pressed=true]').forEach(b => pressed(b, false))
  pressed(button, true)
}
function grid() {
  const search = $('search').value.trim()
  const result = glyphs.filter(g => {
    if (!search) return filters[$('filter').selectedIndex](...g)
    if ([...search].length === 1) return g[0] === search.codePointAt(0)
    return unicode(g[0]).includes(search.toUpperCase()) || g[1].includes(search.toUpperCase())
  })
  const container = $('grid')
  container.replaceChildren()
  $('found').textContent = result.length + t(result.length === 1 ? ' character' : ' characters', ' Zeichen')
  $('copyglyph').disabled = !result.length
  if (!result.length) {
    $('giant').textContent = ''
    $('glyphName').textContent = t('No matches', 'Kein Treffer')
    return
  }
  const currentGlyph = result.find(g => g[0] === selectedChar.codePointAt(0)) || result[0]
  for (const glyph of result) {
    const button = document.createElement('button')
    button.textContent = visibleGlyph(glyph)
    button.title = unicode(glyph[0]) + ' ' + glyph[1]
    button.setAttribute('aria-label', button.title)
    button.onclick = () => pick(glyph, button)
    container.append(button)
    if (glyph === currentGlyph) pick(glyph, button)
  }
  container.scrollTop = 0
}
$('search').oninput = () => { $('filter').selectedIndex = filters.length - 1; grid() }
$('filter').onchange = () => { $('search').value = ''; grid() }
grid()

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text)
  } catch {
    const area = document.createElement('textarea')
    area.value = text
    area.style.position = 'fixed'
    document.body.append(area)
    area.select()
    const ok = document.execCommand('copy')
    area.remove()
    if (!ok) return notify(t('Please copy manually', 'Bitte manuell kopieren'))
  }
  notify(t('Copied', 'Kopiert'))
}
$('copycss').onclick = () => copyText($('css').textContent)
$('copyglyph').onclick = () => copyText(selectedChar)
all('[data-download]').forEach(a => {
  a.onclick = e => {
    if (!$('downloads').showModal) return
    e.preventDefault()
    $('downloads').showModal()
  }
})
$('downloads').onclick = e => {
  const bounds = $('downloads').getBoundingClientRect()
  if (e.target === $('downloads') && (e.clientX < bounds.left || e.clientX > bounds.right || e.clientY < bounds.top || e.clientY > bounds.bottom)) $('downloads').close()
}
function menu(open) {
  $('nav').classList.toggle('open', open)
  $('menubtn').setAttribute('aria-expanded', open)
  $('menubtn').setAttribute('aria-label', open ? t('Close menu', 'Menü schließen') : t('Open menu', 'Menü öffnen'))
}
$('menubtn').onclick = () => menu(!$('nav').classList.contains('open'))
document.addEventListener('click', e => { if (!e.target.closest('#menubtn')) menu(false) })
document.addEventListener('keydown', e => { if (e.key === 'Escape') menu(false) })

// Keep the original text nodes so controls, inline links and open panels survive a switch.
const labels = all('[data-de]:not(#paragraph)').map(element => {
  const node = element.firstChild
  const en = node.data
  const de = en.replace(en.trim(), element.dataset.de)
  return () => { node.data = t(en, de) }
})
for (const name of ['aria-label', 'title', 'placeholder', 'content', 'value', 'data-empty']) {
  const attr = 'data-de-' + name.replace(/^data-/, '')
  for (const element of all('[' + attr + ']')) {
    const en = element.getAttribute(name)
    const de = element.getAttribute(attr)
    labels.push(() => element.setAttribute(name, t(en, de)))
  }
}

function setLanguage(next) {
  if (next === locale) return
  const defaultLine = line.value === line.defaultValue
  const defaultParagraph = paragraph.textContent === paragraphDefault()
  locale = next
  document.documentElement.lang = locale
  labels.forEach(update => update())
  all('[data-locale]').forEach(button => pressed(button, button.dataset.locale === locale))
  if (defaultLine) line.value = line.defaultValue
  if (defaultParagraph) paragraph.textContent = paragraphDefault()
  if (customSample) $('count').textContent = t('Custom text', 'Eigener Text')
  else tester.textContent = samples[locale][current]
  $('toast').textContent = ''
  render()
  draw()
  waterfall()
  const scroll = $('grid').scrollTop
  grid()
  $('grid').scrollTop = scroll
}

for (const button of all('[data-locale]')) {
  button.onclick = () => {
    setLanguage(button.dataset.locale)
    try { localStorage.setItem(preference, locale) } catch { /* Storage is optional. */ }
  }
}
function initialLanguage() {
  try { return localStorage.getItem(preference) === 'de' ? 'de' : 'en' }
  catch { return 'en' }
}
setLanguage(initialLanguage())
