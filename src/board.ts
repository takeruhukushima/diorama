// MAGI
import type { BrowserOAuthClient, OAuthSession } from '@atproto/oauth-client-browser';
import { appview } from './atproto';
import { h, note, safeUrl } from './dom';

const TAG = '3lue-ch';
const SCOPE = 'atproto repo:app.bsky.feed.post?action=create';
const MAX_GRAPHEMES = 300;
const boardPath = `${import.meta.env.BASE_URL}3lue-ch/`;
const loopback = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);

type Post = {
  uri: string;
  cid: string;
  author: { did: string; handle: string; displayName?: string };
  record: { text: string; createdAt: string; reply?: unknown; facets?: any[] };
  indexedAt: string;
};
type Thread = { root: Post; posts: Post[]; updatedAt: string };

let client: BrowserOAuthClient | undefined;
let session: OAuthSession | undefined;
let handle = '';
let root: HTMLElement;

// ---------- auth ----------

async function loadClient() {
  const { BrowserOAuthClient } = await import('@atproto/oauth-client-browser');
  if (loopback) {
    const redirect = `http://127.0.0.1:${location.port}${boardPath}`;
    return new BrowserOAuthClient({
      handleResolver: 'https://bsky.social',
      clientMetadata: {
        client_id: `http://localhost?${new URLSearchParams({ redirect_uri: redirect, scope: SCOPE })}`,
        redirect_uris: [redirect],
        scope: SCOPE,
        response_types: ['code'],
        grant_types: ['authorization_code', 'refresh_token'],
        token_endpoint_auth_method: 'none',
        application_type: 'native',
        dpop_bound_access_tokens: true,
      },
    });
  }
  return BrowserOAuthClient.load({
    clientId: new URL(`${boardPath}../client-metadata.json`, location.origin).href,
    handleResolver: 'https://bsky.social',
  });
}

async function initAuth() {
  if (loopback && location.hostname !== '127.0.0.1') {
    location.replace(location.href.replace(location.hostname, '127.0.0.1'));
    return;
  }
  client = await loadClient();
  const result = await client.init();
  session = result?.session;
  if (result && 'state' in result && result.state?.startsWith('?')) {
    history.replaceState(null, '', boardPath + result.state);
  }
  if (session) {
    const profile = await appview('app.bsky.actor.getProfile', { actor: session.did }).catch(() => undefined);
    handle = profile?.handle ?? session.did;
  }
}

async function signIn(input: string) {
  if (!client) throw new Error('ログインの準備ができていません');
  await client.signIn(input.trim().replace(/^@/, ''), { scope: SCOPE, state: location.search || '?' });
}

async function signOut() {
  await session?.signOut();
  session = undefined;
  handle = '';
  route();
}

// ---------- read ----------

function flatten(node: any): Post[] {
  if (node?.$type !== 'app.bsky.feed.defs#threadViewPost') return [];
  return [node.post, ...(node.replies ?? []).flatMap(flatten)];
}

async function loadThread(uri: string): Promise<Thread> {
  const data = await appview('app.bsky.feed.getPostThread', { uri, depth: '1000', parentHeight: '0' });
  const [first, ...replies] = flatten(data.thread);
  if (!first) throw new Error('スレが見つかりません');
  replies.sort((a, b) => a.record.createdAt.localeCompare(b.record.createdAt));
  const posts = [first, ...replies];
  const updatedAt = posts.map((p) => p.indexedAt).sort().at(-1)!;
  return { root: first, posts, updatedAt };
}

/** Pages through every #3lue-ch post, oldest included; nothing is cut off. */
function threadSource() {
  let cursor = '';
  let done = false;
  let limited = false;
  const seen = new Set<string>();
  return {
    get done() { return done; },
    /** True when older posts exist but the public API refused to page further. */
    get limited() { return limited; },
    /** Fetch search pages until at least `want` new threads are found or the archive ends. */
    async next(want = 30): Promise<Thread[]> {
      const roots: Post[] = [];
      while (!done && roots.length < want) {
        const params: Record<string, string> = { q: `#${TAG}`, tag: TAG, sort: 'latest', limit: '100' };
        if (cursor) params.cursor = cursor;
        let result;
        try {
          result = await appview('app.bsky.feed.searchPosts', params);
        } catch (error) {
          // 未ログインの公開 API は2ページ目以降（cursor 付き）を 403 で拒否する
          if (!cursor) throw error;
          done = true;
          limited = true;
          break;
        }
        for (const post of result.posts as Post[]) {
          if (!post.record.reply && !seen.has(post.uri)) { seen.add(post.uri); roots.push(post); }
        }
        cursor = result.cursor ?? '';
        done = !cursor || result.posts.length === 0;
      }
      const threads = await Promise.all(roots.map((p) => loadThread(p.uri).catch(() => undefined)));
      return threads.filter((x): x is Thread => !!x);
    },
  };
}

const hasTag = (post: Post) =>
  post.record.facets?.some((f) => f.features?.some((x: any) => x.tag?.toLowerCase() === TAG)) ||
  new RegExp(`(^|\\s)#${TAG}(\\s|$)`, 'i').test(post.record.text);

function title(post: Post) {
  const line = post.record.text.replace(new RegExp(`#${TAG}`, 'gi'), '').trim().split('\n')[0].trim();
  return [...line].length > 48 ? `${[...line].slice(0, 48).join('')}…` : line || '(無題)';
}

const weekday = ['日', '月', '火', '水', '木', '金', '土'];
function stamp(value: string) {
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '';
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}/${p(d.getMonth() + 1)}/${p(d.getDate())}(${weekday[d.getDay()]}) ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}

const shortId = (did: string) => did.split(':').at(-1)!.slice(-8);
const threadKey = (uri: string) => uri.replace('at://', '').replace('/app.bsky.feed.post/', '/');

/** The post's own page on Bluesky (bsky.app accepts a DID in place of the handle). */
function bskyUrl(uri: string) {
  const [, , did, , rkey] = uri.split('/');
  return `https://bsky.app/profile/${did}/post/${rkey}`;
}

function bskyLink(uri: string, label: string, text = 'Bluesky') {
  return h('a', {
    class: 'bsky', href: bskyUrl(uri), rel: 'noopener', target: '_blank',
    title: label, 'aria-label': text === label ? undefined : label,
  }, text);
}

function anchors(text: string) {
  const parts: (Node | string)[] = [];
  let last = 0;
  for (const match of text.matchAll(/>>(\d+)|https?:\/\/[^\s<>"]+/g)) {
    parts.push(text.slice(last, match.index));
    const url = match[1] ? undefined : safeUrl(match[0]);
    parts.push(match[1]
      ? h('a', { href: `#res-${match[1]}`, class: 'anchor' }, match[0])
      : url ? h('a', { href: url, rel: 'noopener nofollow', target: '_blank' }, match[0]) : match[0]);
    last = match.index! + match[0].length;
  }
  parts.push(text.slice(last));
  return parts;
}

/** Render post text, using rich-text facets (full link targets, mentions) where present. */
function body(post: Post) {
  const out = h('div', { class: 'res-body' });
  const raw = encoder.encode(post.record.text);
  const decode = (from: number, to: number) => new TextDecoder().decode(raw.slice(from, to));
  const spans = (post.record.facets ?? [])
    .filter((f) => f.index && f.index.byteStart < f.index.byteEnd && f.index.byteEnd <= raw.length)
    .sort((a, b) => a.index.byteStart - b.index.byteStart);
  let cursor = 0;
  for (const facet of spans) {
    const { byteStart, byteEnd } = facet.index;
    if (byteStart < cursor) continue;
    out.append(...anchors(decode(cursor, byteStart)));
    const label = decode(byteStart, byteEnd);
    const feature = facet.features?.[0] ?? {};
    const href = feature.$type === 'app.bsky.richtext.facet#link' ? safeUrl(feature.uri)
      : feature.$type === 'app.bsky.richtext.facet#mention' ? `https://bsky.app/profile/${encodeURIComponent(feature.did)}`
      : undefined;
    out.append(href ? h('a', { href, rel: 'noopener nofollow', target: '_blank' }, label) : label);
    cursor = byteEnd;
  }
  out.append(...anchors(decode(cursor, raw.length)));
  return out;
}

// ---------- write ----------

const encoder = new TextEncoder();
const bytes = (s: string) => encoder.encode(s).length;
const graphemes = (s: string) => [...new Intl.Segmenter('ja', { granularity: 'grapheme' }).segment(s)].length;

function facets(text: string) {
  const result: any[] = [];
  for (const m of text.matchAll(/https?:\/\/[^\s<>"]+/g)) {
    const start = bytes(text.slice(0, m.index));
    result.push({ index: { byteStart: start, byteEnd: start + bytes(m[0]) }, features: [{ $type: 'app.bsky.richtext.facet#link', uri: m[0] }] });
  }
  for (const m of text.matchAll(new RegExp(`(^|\\s)(#${TAG})(?=\\s|$)`, 'gi'))) {
    const start = bytes(text.slice(0, m.index! + m[1].length));
    result.push({ index: { byteStart: start, byteEnd: start + bytes(m[2]) }, features: [{ $type: 'app.bsky.richtext.facet#tag', tag: TAG }] });
  }
  return result;
}

async function createPost(text: string, reply?: { root: Post; parent: Post }) {
  if (!session) throw new Error('ログインしてください');
  const record: Record<string, unknown> = {
    $type: 'app.bsky.feed.post', text, createdAt: new Date().toISOString(), langs: ['ja'], facets: facets(text),
  };
  if (reply) record.reply = {
    root: { uri: reply.root.uri, cid: reply.root.cid },
    parent: { uri: reply.parent.uri, cid: reply.parent.cid },
  };
  const response = await session.fetchHandler('/xrpc/com.atproto.repo.createRecord', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ repo: session.did, collection: 'app.bsky.feed.post', record }),
  });
  if (!response.ok) throw new Error(`書き込みに失敗しました (${response.status})`);
  return response.json() as Promise<{ uri: string; cid: string }>;
}

// ---------- view ----------

function authBar() {
  if (session) {
    return h('p', { class: 'auth' }, `@${handle} で書き込み中 `,
      button('ログアウト', () => signOut().catch(console.error)));
  }
  const input = h('input', { type: 'text', name: 'handle', placeholder: 'handle.bsky.social', autocomplete: 'username', required: '', 'aria-label': 'ハンドル' }) as HTMLInputElement;
  const status = h('span', { class: 'status', role: 'status' });
  const form = h('form', { class: 'auth' }, h('span', {}, '書き込むには AT Protocol アカウントでログイン：'), input, h('button', { type: 'submit' }, 'ログイン'), status);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    status.textContent = '移動しています…';
    signIn(input.value).catch((error) => { status.textContent = `ログインできませんでした：${error.message ?? error}`; });
  });
  return form;
}

function button(text: string, onClick: () => void) {
  const b = h('button', { type: 'button' }, text);
  b.addEventListener('click', onClick);
  return b;
}

function postForm(kind: 'thread' | 'reply', submit: (title: string, text: string) => Promise<void>) {
  if (!session) return null;
  const subject = kind === 'thread' ? h('input', { type: 'text', name: 'title', placeholder: 'スレタイ', required: '', maxlength: '60', 'aria-label': 'スレッドのタイトル' }) as HTMLInputElement : null;
  const textarea = h('textarea', { name: 'text', rows: kind === 'thread' ? '5' : '3', required: kind === 'reply' ? '' : undefined, placeholder: kind === 'thread' ? '本文（末尾に #3lue-ch が付きます）' : '本文（>>1 で安価）', 'aria-label': '本文' }) as HTMLTextAreaElement;
  const counter = h('span', { class: 'counter' });
  const status = h('span', { class: 'status', role: 'status' });
  const submitButton = h('button', { type: 'submit' }, kind === 'thread' ? '新規スレッド作成' : '書き込む') as HTMLButtonElement;
  const compose = () => kind === 'thread' ? [subject!.value.trim(), textarea.value.trim(), `#${TAG}`].filter(Boolean).join('\n') : textarea.value.trim();
  const update = () => {
    const n = graphemes(compose());
    counter.textContent = `${n} / ${MAX_GRAPHEMES}`;
    counter.classList.toggle('over', n > MAX_GRAPHEMES);
    submitButton.disabled = n > MAX_GRAPHEMES;
  };
  subject?.addEventListener('input', update);
  textarea.addEventListener('input', update);
  update();
  const form = h('form', { class: `post-form ${kind}` }, subject, textarea, h('div', { class: 'row' }, counter, status, submitButton)) as HTMLFormElement;
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    submitButton.disabled = true;
    status.textContent = '書き込み中…';
    try {
      await submit(subject?.value.trim() ?? '', compose());
      form.reset();
      status.textContent = '';
    } catch (error: any) {
      status.textContent = error.message ?? String(error);
    }
    update();
  });
  return form;
}

async function showList() {
  document.title = '3lue-ch 掲示板 — Takeru Fukushima';
  const list = h('ol', { class: 'thread-list', 'aria-busy': 'true' }, h('li', {}, '読み込み中…'));
  root.replaceChildren(
    authBar(),
    postForm('thread', async (_title, text) => {
      const created = await createPost(text);
      history.pushState(null, '', `?t=${threadKey(created.uri)}`);
      await waitFor(created.uri);
      route();
    }) ?? '',
    h('h2', {}, 'スレッド一覧'),
    list,
  );
  const source = threadSource();
  const threads: Thread[] = [];
  const more = h('button', { type: 'button', class: 'more' }, '過去のスレッドをもっと読む') as HTMLButtonElement;
  const draw = () => {
    threads.sort((x, y) => y.updatedAt.localeCompare(x.updatedAt));
    list.replaceChildren(...(threads.length ? threads.map((thread, i) => h('li', {},
      h('a', { href: `?t=${threadKey(thread.root.uri)}` }, `${i + 1}: ${title(thread.root)} (${thread.posts.length})`),
      h('span', { class: 'meta' },
        h('span', { class: 'updated' }, stamp(thread.updatedAt)),
        bskyLink(thread.root.uri, `「${title(thread.root)}」を Bluesky で開く`)),
    )) : [h('li', { class: 'note' }, `スレッドはまだありません。#${TAG} を付けて Bluesky に投稿すると、ここに並びます。`)]));
    more.hidden = source.done;
    limitNote.hidden = !source.limited;
  };
  const load = async () => {
    more.disabled = true;
    list.setAttribute('aria-busy', 'true');
    try {
      threads.push(...await source.next());
      draw();
    } catch (error) {
      console.error(error);
      if (!threads.length) list.replaceChildren(h('li', { class: 'note' }, 'スレッド一覧を取得できませんでした。'));
    }
    list.removeAttribute('aria-busy');
    more.disabled = false;
  };
  const limitNote = h('p', { class: 'note', hidden: '' }, 'これより古いスレッドは、Bluesky の公開 API の制限で表示できません。');
  more.hidden = true;
  root.append(limitNote);
  more.addEventListener('click', load);
  root.append(more);
  await load();
}

async function waitFor(uri: string) {
  for (let i = 0; i < 6; i++) {
    try { await loadThread(uri); return; } catch { await new Promise((r) => setTimeout(r, 700)); }
  }
}

async function showThread(key: string) {
  const [did, rkey] = key.split('/');
  const uri = `at://${did}/app.bsky.feed.post/${rkey}`;
  root.replaceChildren(h('p', { class: 'nav' }, h('a', { href: './' }, '■ 掲示板に戻る')), h('p', { 'aria-busy': 'true' }, '読み込み中…'));
  let thread: Thread;
  try {
    thread = await loadThread(uri);
  } catch {
    root.append(note('スレッドを取得できませんでした。'));
    return;
  }
  root.lastElementChild!.remove();
  if (thread.root.record.reply || !hasTag(thread.root)) {
    root.append(note('この投稿は 3lue-ch のスレッドではありません。'));
    return;
  }
  document.title = `${title(thread.root)} — 3lue-ch`;
  const list = h('dl', { class: 'thread' }, thread.posts.flatMap((post, i) => [
    h('dt', { id: `res-${i + 1}` },
      h('span', { class: 'num' }, `${i + 1}`), ' 名前：',
      h('a', { class: 'name', href: `https://bsky.app/profile/${post.author.did}`, rel: 'noopener', target: '_blank' }, post.author.displayName || post.author.handle),
      ` ：${stamp(post.record.createdAt)} ID:${shortId(post.author.did)} `,
      bskyLink(post.uri, `${i + 1} 番のレスを Bluesky で開く`)),
    h('dd', {}, body(post)),
  ]));
  root.append(
    h('h2', { class: 'thread-title' }, title(thread.root)),
    h('p', { class: 'thread-meta' }, bskyLink(thread.root.uri, 'このスレを Bluesky で開く', 'このスレを Bluesky で開く')),
    list,
    h('div', { class: 'reply-dock' },
      authBar(),
      postForm('reply', async (_title, text) => {
        const ref = Number(text.match(/>>(\d+)/)?.[1]);
        const parent = thread.posts[ref - 1] ?? thread.root;
        await createPost(text, { root: thread.root, parent });
        await new Promise((r) => setTimeout(r, 1200));
        await showThread(key);
        document.querySelector('.thread dt:last-of-type')?.scrollIntoView({ block: 'center' });
      }) ?? ''),
  );
  if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
}

function route() {
  const key = new URLSearchParams(location.search).get('t') ?? '';
  if (/^did:[a-z]+:[A-Za-z0-9._:%-]+\/[A-Za-z0-9._~:-]+$/.test(key)) showThread(key);
  else showList();
}

export async function mountBoard(container: HTMLElement) {
  root = container;
  root.removeAttribute('aria-busy');
  document.body.classList.add('board');
  window.addEventListener('popstate', route);
  try {
    await initAuth();
  } catch (error) {
    console.error('OAuth の初期化に失敗しました', error);
  }
  route();
}
// /MAGI
