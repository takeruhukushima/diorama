// MAGI
import { DID, appview, getRecord, listRecords, t, type Rec } from './atproto';
import { formatDate, formatDateTime, h, link, note, safeUrl, section } from './dom';
import { menu } from './menu';

const content = document.querySelector<HTMLElement>('#content')!;
const page = document.body.dataset.page ?? '';

document.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape' || event.isComposing || menu.open) return;
  if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) return;
  document.querySelector<HTMLAnchorElement>('main .close')!.click();
});

const employment: Record<string, string> = {
  internship: 'インターン', fullTime: '正社員', partTime: 'パートタイム', contract: '契約', freelance: 'フリーランス',
};
const degrees: Record<string, string> = { bachelor: '学士', master: '修士', doctor: '博士', associate: '準学士' };

const careerProfile = () => listRecords('id.career.profile').then((records) => records[0]?.value);
const education = () => listRecords('id.career.education');
const positions = () => listRecords('id.sifa.profile.position');
const presentations = () => listRecords('id.career.presentation');
const oss = () => listRecords('id.career.openSourceContribution');

async function papers() {
  const authorships = await listRecords('id.career.authorship');
  const resolved = await Promise.all(authorships.map(async (a) => ({
    authorship: a.value,
    reference: a.value.reference?.uri ? await getRecord(a.value.reference.uri) : undefined,
  })));
  return resolved.filter((p) => p.reference);
}

async function documents() {
  const [publications, docs] = await Promise.all([
    listRecords('site.standard.publication'), listRecords('site.standard.document'),
  ]);
  const bySite = new Map(publications.map((p) => [p.uri, p.value]));
  return docs
    .map((d) => ({ ...d.value, publication: bySite.get(d.value.site) }))
    .sort((a, b) => (b.publishedAt ?? '').localeCompare(a.publishedAt ?? ''));
}

function period(start?: string, end?: string, current?: boolean) {
  if (!start) return '';
  return `${formatDate(start)} – ${end ? formatDate(end) : current ? '現在' : ''}`;
}

function authors(reference: any) {
  return (reference.contributors ?? [])
    .sort((a: any, b: any) => (a.sequence ?? 0) - (b.sequence ?? 0))
    .map((c: any) => t(c.literal) || [c.given, c.family].filter(Boolean).join(' '))
    .join(', ');
}

function educationList(records: Rec[]) {
  return h('ul', { class: 'entries' }, records
    .sort((a, b) => (b.value.startedAt ?? '').localeCompare(a.value.startedAt ?? '', undefined, { numeric: true }))
    .map(({ value: e }) => h('li', {},
      h('span', { class: 'when' }, period(e.startedAt, e.endedAt, e.status === 'inProgress')),
      h('strong', {}, `${t(e.institution?.name)} ${t(e.institution?.department)}`),
      h('span', {}, [t(e.degreeName) || degrees[e.degree], t(e.fieldOfStudy)].filter(Boolean).join('・')),
      e.thesisTitle && h('span', { class: 'sub' }, `論文：${t(e.thesisTitle)}`),
    )));
}

function positionList(records: Rec[]) {
  return h('ul', { class: 'entries' }, records.map(({ value: p }) => {
    const kind = employment[(p.employmentType ?? '').split('#')[1]] ?? '';
    const url = safeUrl(p.entityRef);
    return h('li', {},
      h('span', { class: 'when' }, period(p.startedAt, p.endedAt, !p.endedAt)),
      h('strong', {}, url ? link(url, p.company) : p.company),
      h('span', {}, [p.title, kind].filter(Boolean).join('・')),
    );
  }));
}

function presentationList(records: Rec[]) {
  return h('ul', { class: 'entries' }, records.map(({ value: p }) => h('li', {},
    h('span', { class: 'when' }, formatDate(p.date)),
    h('strong', {}, t(p.title)),
    h('span', {}, [t(p.eventName), t(p.place)].filter(Boolean).join('、')),
  )));
}

function paperList(items: Awaited<ReturnType<typeof papers>>) {
  return h('ol', { class: 'entries' }, items.map(({ reference }) => {
    const r = reference!.value;
    const href = r.doi ? `https://doi.org/${r.doi}` : safeUrl(r.url);
    return h('li', {},
      h('span', { class: 'sub' }, authors(r)),
      h('strong', {}, href ? link(href, t(r.title)) : t(r.title)),
      h('span', {}, [t(r.containerTitle), r.issued?.year].filter(Boolean).join(', ')),
      r.doi && h('span', { class: 'sub' }, `DOI: ${r.doi}`),
    );
  }));
}

function ossList(records: Rec[]) {
  return h('ul', { class: 'entries' }, records
    .sort((a, b) => (b.value.createdAt ?? '').localeCompare(a.value.createdAt ?? ''))
    .map(({ value: o }) => {
      const url = safeUrl(o.repoUrl);
      return h('li', {},
        h('strong', {}, url ? link(url, t(o.name)) : t(o.name)),
        h('span', {}, t(o.description)),
        h('span', { class: 'sub' }, [o.projectKind, o.role, o.status, o.startedAt].filter(Boolean).join(' · ')),
      );
    }));
}

function documentList(items: Awaited<ReturnType<typeof documents>>) {
  return h('ul', { class: 'entries' }, items.map((d) => {
    const base = safeUrl(d.publication?.url);
    const href = base && d.path ? base.replace(/\/$/, '') + d.path : base;
    return h('li', {},
      h('span', { class: 'when' }, formatDateTime(d.publishedAt).split(' ')[0]),
      h('strong', {}, href ? link(href, d.title || '(無題)') : d.title || '(無題)'),
      d.description && h('span', {}, d.description),
      d.publication?.name && h('span', { class: 'sub' }, d.publication.name),
    );
  }));
}

function empty<T>(items: T[], render: (items: T[]) => Node, what: string) {
  return items.length ? render(items) : note(`${what}は PDS にまだありません。`);
}

/**
 * 特設記事：leaflet.pub に投稿した site.standard.document を1本ずつ表示する。
 * 記事ができたら at://did:plc:.../site.standard.document/<rkey> をここに入れる。
 */
const articles: Record<string, string> = {
  desci: '',
  research: '',
  katana: '',
};

async function article(slug: string) {
  const uri = articles[slug];
  if (!uri) return [note('準備中です。')];
  const record = await getRecord(uri);
  if (!record) return [note('記事を取得できませんでした。')];
  const doc = record.value;
  const publication = doc.site ? (await getRecord(doc.site))?.value : undefined;
  const base = safeUrl(publication?.url);
  const original = base && doc.path ? base.replace(/\/$/, '') + doc.path : base;
  if (doc.title) {
    document.title = `${doc.title} — Takeru Fukushima`;
    document.querySelector('h1')!.textContent = doc.title;
  }
  const { renderDocument } = await import('./leaflet');
  return [
    doc.publishedAt && h('p', { class: 'sub' }, formatDateTime(doc.publishedAt).split(' ')[0]),
    await renderDocument(doc, uri.split('/')[2]),
    original && h('p', { class: 'sub' }, link(original, 'leaflet.pub で読む')),
  ];
}

const renderers: Record<string, () => Promise<(Node | false | undefined)[]>> = {
  async about() {
    const [profile, bsky] = await Promise.all([
      careerProfile(),
      appview('app.bsky.actor.getProfile', { actor: DID }).catch(() => undefined),
    ]);
    if (!profile && !bsky) return [note('プロフィールは PDS にまだありません。')];
    const avatar = safeUrl(bsky?.avatar);
    const sites = (profile?.websites ?? []).filter((w: any) => safeUrl(w.url));
    return [
      h('div', { class: 'profile' },
        avatar && h('img', { src: avatar, alt: '', width: '96', height: '96' }),
        h('div', {},
          h('p', { class: 'name' }, t(profile?.displayName) || bsky?.displayName || ''),
          h('p', { class: 'sub' }, [t(profile?.headline), t(profile?.primaryAffiliation?.name), t(profile?.primaryAffiliation?.department)].filter(Boolean).join(' · ')),
        )),
      profile?.bio && h('p', {}, t(profile.bio)),
      profile?.keywords?.length && section('関心',
        h('ul', { class: 'tags' }, profile.keywords.map((k: any) => h('li', {}, t(k.variants))))),
      sites.length && section('リンク',
        h('ul', { class: 'links' }, sites.map((w: any) => h('li', {}, link(w.url, t(w.label)))))),
      bsky?.description && section('Bluesky', h('p', { class: 'pre' }, bsky.description)),
    ];
  },

  async cv() {
    const [profile, edu, pos, pres, works, contributions] = await Promise.all([
      careerProfile(), education(), positions(), presentations(), papers(), oss(),
    ]);
    return [
      profile && h('div', { class: 'profile' }, h('div', {},
        h('p', { class: 'name' }, t(profile.displayName)),
        h('p', { class: 'sub' }, [t(profile.headline), t(profile.primaryAffiliation?.name), t(profile.primaryAffiliation?.department)].filter(Boolean).join(' · ')),
        profile.orcid && h('p', { class: 'sub' }, 'ORCID ', link(`https://orcid.org/${profile.orcid}`, profile.orcid)),
      )),
      section('学歴', empty(edu, educationList, '学歴')),
      section('職歴', empty(pos, positionList, '職歴')),
      section('論文', empty(works, paperList, '論文')),
      section('学会発表', empty(pres, presentationList, '発表')),
      section('OSS', contributions.length
        ? h('p', {}, `${contributions.length} 件のプロジェクト。`, link('../oss/', '一覧を見る'))
        : note('OSS の記録は PDS にまだありません。')),
    ];
  },

  async history() {
    const [edu, pos] = await Promise.all([education(), positions()]);
    const events = [
      ...edu.map(({ value: e }) => ({ at: e.startedAt, end: e.endedAt, current: e.status === 'inProgress', title: `${t(e.institution?.name)} ${t(e.institution?.department)}`, sub: [t(e.degreeName), t(e.fieldOfStudy)].filter(Boolean).join('・') })),
      ...pos.map(({ value: p }) => ({ at: p.startedAt, end: p.endedAt, current: !p.endedAt, title: p.company, sub: [p.title, employment[(p.employmentType ?? '').split('#')[1]]].filter(Boolean).join('・') })),
    ].sort((a, b) => (a.at ?? '').localeCompare(b.at ?? '', undefined, { numeric: true }));
    if (!events.length) return [note('学歴・職歴は PDS にまだありません。')];
    return [h('ol', { class: 'timeline' }, events.map((e) => h('li', {},
      h('span', { class: 'when' }, period(e.at, e.end, e.current)),
      h('strong', {}, e.title),
      e.sub && h('span', {}, e.sub),
    )))];
  },

  async papers() {
    const [works, pres] = await Promise.all([papers(), presentations()]);
    return [section('論文', empty(works, paperList, '論文')), section('学会発表', empty(pres, presentationList, '発表'))];
  },

  async oss() {
    return [empty(await oss(), ossList, 'OSS の記録')];
  },

  async blog() {
    return [empty(await documents(), documentList, '記事')];
  },

  research: () => article('research'),
  desci: () => article('desci'),
  katana: () => article('katana'),
};

async function render() {
  const renderer = renderers[page];
  if (!renderer) return;
  try {
    content.replaceChildren(...(await renderer()).filter((n): n is Node => n instanceof Node));
  } catch (error) {
    console.error(error);
    content.replaceChildren(note('PDS からデータを取得できませんでした。時間をおいて再度お試しください。'));
  }
  content.removeAttribute('aria-busy');
}

if (page === '3lue-ch') import('./board').then((m) => m.mountBoard(content));
else render();
// /MAGI
