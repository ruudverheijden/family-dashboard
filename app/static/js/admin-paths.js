const paths = {
  family: '/beheer',
  rewards: '/beheer/punten-en-beloningen',
  savings: '/beheer/punten-en-beloningen/spaardoel',
  dashboard: '/beheer/dashboard',
  integrations: '/beheer/koppelingen',
  calendar: '/beheer/koppelingen/agenda',
  contacts: '/beheer/koppelingen/contacten',
  home: '/beheer/koppelingen/home-assistant',
  immich: '/beheer/koppelingen/immich',
  device: '/beheer/dit-scherm',
  backups: '/beheer/back-up-en-herstel'
};
const gamePrefix = `${paths.rewards}/spelprijzen/`;
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

export function adminPath(page) {
  if (Object.hasOwn(paths, page)) return paths[page];
  if (page.startsWith('game-') && slug.test(page.slice(5))) return gamePrefix + page.slice(5);
  return paths.family;
}

export function adminPage(pathname) {
  const path = pathname.replace(/\/+$/, '');
  const match = Object.keys(paths).find((page) => paths[page] === path);
  if (match) return match;
  if (path.startsWith(gamePrefix) && slug.test(path.slice(gamePrefix.length)))
    return 'game-' + path.slice(gamePrefix.length);
  return path.startsWith('/beheer/') ? 'family' : null;
}

export function adminPageAt({ pathname, hash }) {
  return adminPage(pathname) ?? adminPage(hash.slice(1));
}

export function adminUrl(page, { pathname, search }, supportsRoutes) {
  const path = adminPath(page);
  if (supportsRoutes) return path;
  return `${adminPage(pathname) ? '/' : pathname}${search}#${path}`;
}
