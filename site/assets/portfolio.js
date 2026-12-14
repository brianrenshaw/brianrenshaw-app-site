const directory = document.querySelector('#apps');
const projects = [...directory.querySelectorAll('li[data-category]')];
const groups = [...directory.querySelectorAll('.collection')];
const filters = [...directory.querySelectorAll('[data-filter]')];

function filterProjects(platform) {
  let count = 0;
  for (const project of projects) {
    project.hidden = platform !== 'all' && !project.dataset.category.split(' ').includes(platform);
    if (!project.hidden) count++;
  }
  for (const group of groups) {
    group.hidden = !group.querySelector('li:not([hidden])');
  }
  for (const button of filters) {
    button.setAttribute('aria-pressed', String(button.dataset.filter === platform));
  }
  directory.querySelector('.project-count').textContent = count + (count === 1 ? ' project' : ' projects');
}

for (const button of filters) {
  button.addEventListener('click', () => filterProjects(button.dataset.filter));
}
filterProjects('all');
directory.querySelector('.project-browser').hidden = false;

// The list is also the no-script homepage. Use its copy and links for every key.
const instrument = document.querySelector('.instrument');
const banks = document.querySelector('.banks');
const keys = document.querySelector('#keys');
const display = document.querySelector('#display');
const featured = projects.filter(project => project.dataset.featured)
  .sort((a, b) => a.dataset.featured - b.dataset.featured);

function makeKey(label) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'key';
  const span = document.createElement('span');
  span.textContent = label;
  button.append(span);
  return button;
}

function press(container, selected) {
  for (const key of container.children) {
    key.setAttribute('aria-pressed', String(key === selected));
  }
}

function showProject(project, key) {
  press(keys, key);
  const number = [...keys.children].indexOf(key) + 1;
  const twoDigits = value => String(value).padStart(2, '0');
  instrument.querySelector('.scale b').textContent = twoDigits(number) + ' / ' + twoDigits(keys.childElementCount);

  const info = document.createElement('div');
  info.className = 'info';
  const name = document.createElement('h2');
  name.textContent = project.querySelector('h4').textContent;
  if (name.textContent.length > 14) name.className = 'wide';
  else if (name.textContent.length > 9) name.className = 'medium';
  info.append(name);
  for (const part of project.querySelectorAll('p, .availability, small, .project-actions')) {
    info.append(part.cloneNode(true));
  }

  // Only load a screenshot when its key is selected.
  const artwork = project.querySelector('template')?.content || project.querySelector('.icon');
  display.dataset.project = project.id;
  if (artwork) {
    const screen = document.createElement('div');
    screen.className = 'screen';
    screen.append(artwork.cloneNode(true));
    display.replaceChildren(info, screen);
  } else {
    display.replaceChildren(info);
  }
}

function showGroup(button, initial) {
  press(banks, button);
  const group = button.dataset.group;
  const list = group === 'featured' ? featured : [...document.getElementById(group).querySelectorAll('li')];
  const buttons = list.map(project => {
    const name = project.querySelector('h4').textContent;
    const key = makeKey(project.dataset.label || name);
    key.dataset.app = project.id;
    key.setAttribute('aria-controls', 'display');
    if (project.dataset.label) key.setAttribute('aria-label', name);
    const icon = project.querySelector('.icon')?.cloneNode(true);
    if (icon) {
      icon.removeAttribute('loading');
      key.prepend(icon);
    }
    key.addEventListener('click', () => showProject(project, key));
    return key;
  });
  keys.style.setProperty('--count', list.length);
  keys.replaceChildren(...buttons);
  const index = Math.max(0, list.indexOf(initial));
  showProject(list[index], buttons[index]);
}

for (const link of directory.querySelectorAll('.categories a')) {
  const button = makeKey(link.textContent);
  button.dataset.group = link.hash.slice(1);
  button.setAttribute('aria-controls', 'keys');
  banks.append(button);
  link.addEventListener('click', () => filterProjects('all'));
}
for (const button of banks.children) {
  button.addEventListener('click', () => showGroup(button));
}

// Arrow keys work within each row, while Tab can still reach every button.
for (const row of [banks, keys]) {
  row.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.shiftKey) return;
    const buttons = [...row.children];
    const current = buttons.indexOf(event.target);
    const last = buttons.length - 1;
    const next = {
      ArrowLeft: current === 0 ? last : current - 1,
      ArrowRight: current === last ? 0 : current + 1,
      Home: 0,
      End: last,
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    buttons[next].focus();
    buttons[next].click();
  });
}

showGroup(banks.firstElementChild);
instrument.hidden = false;
directory.open = false;

function revealHashTarget() {
  const hash = location.hash.slice(1);
  const legacy = { 'show-mac': 'ingest', 'show-iphone': 'robot-health', 'show-ipad': 'decks', 'show-web': 'lankford-legends' };
  if (Object.hasOwn(legacy, hash)) {
    const project = document.getElementById(legacy[hash]);
    const group = project.closest('.collection').id;
    showGroup(banks.querySelector('[data-group="' + group + '"]'), project);
    instrument.scrollIntoView({ block: 'start' });
    return;
  }
  const target = document.getElementById(hash);
  if (!directory.contains(target)) return;
  if (target.closest('[hidden]')) filterProjects('all');
  directory.open = true;
  target.scrollIntoView({ block: 'start' });
}

document.querySelector('.skip').addEventListener('click', () => { directory.open = true; });
window.addEventListener('hashchange', revealHashTarget);
revealHashTarget();
