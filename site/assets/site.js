document.documentElement.classList.add('js');
const toggle=document.querySelector('.nav-toggle');
const nav=document.querySelector('#navlinks');
if(toggle&&nav){toggle.addEventListener('click',()=>{const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));});nav.addEventListener('keydown',e=>{if(e.key==='Escape'){nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');document.querySelectorAll('nav details[open]').forEach(d=>d.removeAttribute('open'));toggle.focus();}});}
document.addEventListener('click',e=>{document.querySelectorAll('nav details[open]').forEach(d=>{if(!d.contains(e.target))d.removeAttribute('open');});});