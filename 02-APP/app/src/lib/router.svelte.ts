// Every screen has an address, kept in the URL's #fragment so it survives a reload and the
// back button works on both apps: #/p/02-electrical/blocks/01.29.

/** The Manual's pages (D-417): Car state is the Manual's own address, #/manual. Connect and
 *  log and Scan (BL2, BL5) are reached from its header, not its tabs. The model (03-cad D-518,
 *  MG1) is #/manual/model, with a part isolated at #/manual/model/<id> and alone at
 *  #/manual/model-part/<id>. */
export const MANUAL_PAGES = ['state', 'trends', 'systems', 'car', 'model', 'model-part', 'specs', 'service', 'diagrams', 'diagnosis', 'references', 'notes', 'part', 'connect', 'scan'] as const;
export type ManualPage = (typeof MANUAL_PAGES)[number];

export type Route =
  | { name: 'home' }
  | { name: 'manual'; page?: ManualPage; id?: string }
  | { name: 'projects' }
  | { name: 'process'; id?: string }
  | { name: 'new-project' }
  | { name: 'project'; area: string }
  | { name: 'blocks'; area: string; id?: string }
  | { name: 'picks'; area: string; id?: string }
  | { name: 'todo'; area: string; id?: string }
  | { name: 'decisions'; area: string; id?: string }
  | { name: 'parts'; area: string }
  | { name: 'dream'; area: string }
  | { name: 'run'; area: string }
  | { name: 'design'; area: string; id?: string }
  | { name: 'decision'; id: string }
  | { name: 'row'; area: string; table: string; key: string }
  | { name: 'search'; q: string }
  | { name: 'waiting' }
  | { name: 'settings' };

const PAGES = ['blocks', 'picks', 'todo', 'decisions', 'parts', 'dream', 'run', 'design'] as const;

export function parse(hash: string): Route {
  const [path, query = ''] = hash.replace(/^#/, '').split('?');
  const seg = path.split('/').filter(Boolean).map(decodeURIComponent);
  const q = new URLSearchParams(query);
  switch (seg[0]) {
    case undefined:
      return { name: 'home' };
    case 'manual': {
      const page = seg[1] as ManualPage | undefined;
      if (!page || page === 'state' || !MANUAL_PAGES.includes(page)) return { name: 'manual' };
      return seg[2] ? { name: 'manual', page, id: seg[2] } : { name: 'manual', page };
    }
    case 'projects':
      return seg[1] === 'new' ? { name: 'new-project' } : { name: 'projects' };
    case 'process':
      return seg[1] ? { name: 'process', id: seg[1] } : { name: 'process' };
    case 'p': {
      const area = seg[1];
      const page = seg[2] as (typeof PAGES)[number] | undefined;
      if (!area) return { name: 'projects' };
      if (!page || !PAGES.includes(page)) return { name: 'project', area };
      if (page === 'parts' || page === 'dream' || page === 'run') return { name: page, area };
      return { name: page, area, id: seg[3] };
    }
    case 'd':
      return seg[1] ? { name: 'decision', id: seg[1] } : { name: 'home' };
    case 'row':
      return { name: 'row', area: seg[1] ?? '', table: seg[2] ?? '', key: seg.slice(3).join('/') };
    case 'search':
      return { name: 'search', q: q.get('q') ?? '' };
    case 'waiting':
      return { name: 'waiting' };
    case 'settings':
      return { name: 'settings' };
    default:
      return { name: 'home' };
  }
}

export function href(r: Route): string {
  const e = encodeURIComponent;
  switch (r.name) {
    case 'home':
      return '#/';
    case 'manual':
      return r.page && r.page !== 'state' ? `#/manual/${r.page}${r.id ? `/${e(r.id)}` : ''}` : '#/manual';
    case 'projects':
      return '#/projects';
    case 'new-project':
      return '#/projects/new';
    case 'project':
      return `#/p/${e(r.area)}`;
    case 'parts':
    case 'dream':
    case 'run':
      return `#/p/${e(r.area)}/${r.name}`;
    case 'process':
      return `#/process${r.id ? `/${e(r.id)}` : ''}`;
    case 'todo':
      // The Process's own list is its page (01-PROCESS, D-878), not a project's tab.
      if (r.area === '01-PROCESS') return `#/process${r.id ? `/${e(r.id)}` : ''}`;
      return `#/p/${e(r.area)}/${r.name}${r.id ? `/${e(r.id)}` : ''}`;
    case 'blocks':
    case 'picks':
    case 'decisions':
    case 'design':
      return `#/p/${e(r.area)}/${r.name}${r.id ? `/${e(r.id)}` : ''}`;
    case 'decision':
      return `#/d/${e(r.id)}`;
    case 'row':
      return `#/row/${e(r.area)}/${e(r.table)}/${e(r.key)}`;
    case 'search':
      return `#/search${r.q ? `?q=${e(r.q)}` : ''}`;
    case 'waiting':
      return '#/waiting';
    case 'settings':
      return '#/settings';
  }
}

class Router {
  route = $state<Route>(parse(typeof location === 'undefined' ? '' : location.hash));

  constructor() {
    if (typeof window !== 'undefined') {
      window.addEventListener('hashchange', () => {
        this.route = parse(location.hash);
      });
    }
  }

  go(r: Route, replace = false) {
    const h = href(r);
    if (replace) {
      history.replaceState(null, '', h);
      this.route = parse(h);
    } else {
      location.hash = h;
    }
  }
}

export const router = new Router();
