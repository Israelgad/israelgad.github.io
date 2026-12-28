document.documentElement.classList.add('js');

// Keep links shared before the move to separate pages useful.
if (document.body.dataset.page === 'home') {
  const legacyTargets = {
    '#research': 'research.html',
    '#projects': 'research.html#projects',
    '#teaching': 'teaching.html',
  };
  const target = legacyTargets[window.location.hash];
  if (target) window.location.replace(target);
  else if (window.location.hash.startsWith('#paper-')) {
    window.location.replace(`research.html${window.location.hash}`);
  }
}

const button = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#site-navigation');
const mobile = window.matchMedia('(max-width: 850px)');

function closeMenu() {
  button.setAttribute('aria-expanded', 'false');
  navigation.classList.remove('is-open');
}

function updateMenu() {
  button.hidden = !mobile.matches;
  closeMenu();
}

button.addEventListener('click', () => {
  const open = button.getAttribute('aria-expanded') !== 'true';
  button.setAttribute('aria-expanded', String(open));
  navigation.classList.toggle('is-open', open);
});
navigation.addEventListener('click', (event) => {
  if (event.target.closest('a')) closeMenu();
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && button.getAttribute('aria-expanded') === 'true') {
    closeMenu();
    button.focus();
  }
});
document.addEventListener('click', (event) => {
  if (!event.target.closest('.site-header')) closeMenu();
});
mobile.addEventListener('change', updateMenu);
updateMenu();

// A direct link to a paper opens its abstract; all abstracts also work without JavaScript.
function revealLinkedPaper() {
  const hash = window.location.hash;
  if (!hash.startsWith('#paper-')) return;
  const paper = document.getElementById(hash.slice(1));
  const abstract = paper?.querySelector('details');
  if (abstract) abstract.open = true;
}
window.addEventListener('hashchange', revealLinkedPaper);
revealLinkedPaper();
