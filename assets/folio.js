const $ = s => document.querySelector(s);
const modal = $('dialog'), article = $('article');
const esc = v => String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
const motion = matchMedia('(prefers-reduced-motion: reduce)');

function show(p) {
  const img = p.evidence || p.image;
  article.innerHTML = '<span class="field">'+esc(p.field)+'</span><h2 id="heading">'+esc(p.title)+'</h2>'+
    (p.question ? '<p class="question">'+esc(p.question)+'</p>' : '')+
    '<p>'+esc(p.text)+'</p>'+(p.note ? '<p>'+esc(p.note)+'</p>' : '')+
    '<div class="links">'+Object.entries(p.links).map(([t,u]) => '<a target="_blank" rel="noopener" href="'+esc(u)+'">'+esc(t)+' ↗</a>').join('')+'</div>'+
    (img ? '<img alt="'+esc(p.title)+'" src="'+esc(img)+'">' : '');
  modal.showModal(); modal.scrollTop = 0;
}
modal.onclick = e => { if (e.target === modal) modal.close(); };
$('#profile').onclick = () => show({
  title: 'Carlos Rinaldi Rivera', field: 'Gainesville, Florida',
  text: 'I’m a bilingual analyst in Gainesville. I test whether AI systems and data pipelines give people the right answer, in English and in Spanish, and I build the checks that show it.',
  note: 'I work in Python, SQL and dbt, Excel and n8n. I’m open to data, AI evaluation and operations roles.',
  links: {'Résumé':'assets/Carlos-Rinaldi-Rivera-Resume.pdf','LinkedIn':'https://linkedin.com/in/crinaldirivera','GitHub':'https://github.com/AdvisingDoor604'}
});

const rail = '<svg class="rail" aria-hidden="true" viewBox="0 0 1000 44" preserveAspectRatio="none">'+
  [0,5,10].map((y,i) => { const d='M0 '+(6+y)+' H'+(90-i*8)+' l22 22 H'+(830+i*8)+' l22 -22 H1000'; return '<path d="'+d+'"/><path class="pulse" pathLength="1" d="'+d+'"/>'; }).join('')+'</svg>';
for (const p of projects) {
  const b = document.createElement('button');
  b.className = 'project' + (p.fit ? ' fit' : '');
  b.innerHTML = '<span class="copy"><span class="field">'+esc(p.field)+'</span><span class="title">'+esc(p.title)+'</span>'+
    '<span class="question">'+esc(p.question)+'</span><span class="action">View project ↗</span></span>'+
    '<span class="plate"><span class="crop"><img alt="" loading="lazy" src="'+esc(p.image)+'"></span></span>'+rail;
  b.onclick = () => show(p);
  $('#selected').append(b);
}

const rails = [...document.querySelectorAll('.rail')];
let pending = false;
function draw() {
  pending = false;
  if (motion.matches) return;
  for (const line of rails) {
    const y = line.getBoundingClientRect().top;
    line.style.setProperty('--lit', y < innerHeight && y > 0 ? '1' : '0');
    const progress = (innerHeight - y) / innerHeight;
    line.querySelectorAll('.pulse').forEach((el,i) => el.style.strokeDashoffset = .2 + i*.04 - Math.min(1, Math.max(0, progress))*1.45);
  }
}
function queue() { if (!pending) { pending = true; requestAnimationFrame(draw); } }
addEventListener('scroll', queue, {passive:true}); addEventListener('resize', queue); draw();
