// MAGI
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Plugin } from 'vite';

const destinations = [
  { object: 'samurai_armor', prop: '甲冑・兜', label: 'About me', slug: 'about' },
  { object: 'microscope', prop: '顕微鏡', label: 'CV', slug: 'cv' },
  { object: 'globe', prop: '地球儀', label: '来歴', slug: 'history' },
  { object: 'shelf_books', prop: '棚の書物', label: '論文一覧', slug: 'papers' },
  { object: 'karakuri', prop: 'からくり', label: 'OSS 一覧', slug: 'oss' },
  { object: 'documents', prop: '書類の束', label: 'Blog', slug: 'blog' },
  { object: 'blue_butterfly', prop: '青い蝶', label: '3lue-ch 掲示板', slug: '3lue-ch' },
  { object: 'coin_casket', prop: '小判と紋所', label: 'DeSci と AT Protocol', slug: 'desci' },
  { object: 'dna_coil_device', prop: '実験装置', label: 'ハイパーサーミアと核酸医療', slug: 'research' },
  { object: 'katana', prop: '刀', label: '刀の特設記事', slug: 'katana' },
  { object: 'scroll_take', prop: '掛け軸', label: '個人サイトのトップ', url: 'https://takeruhukushima.github.io/' },
];

const SCOPE = 'atproto repo:app.bsky.feed.post?action=create';

/** OAuth client metadata for the 3lue-ch board; client_id must equal its own URL. */
function clientMetadata(base: string) {
  const origin = (process.env.SITE_ORIGIN || 'https://takeruhukushima.github.io').replace(/\/$/, '');
  const root = `${origin}${base}`;
  return JSON.stringify({
    client_id: `${root}client-metadata.json`,
    client_name: '3lue-ch',
    client_uri: root,
    redirect_uris: [`${root}3lue-ch/`],
    scope: SCOPE,
    grant_types: ['authorization_code', 'refresh_token'],
    response_types: ['code'],
    token_endpoint_auth_method: 'none',
    application_type: 'web',
    dpop_bound_access_tokens: true,
  }, null, 2);
}

type Destination = typeof destinations[number];

function navigation(base: string) {
  const links = destinations.map(({ object, label, prop, slug, url }) => `
    <a href="${url ?? `${base}${slug}/`}" data-object="${object}" data-label="${label}">
      <img src="${base}objects/${object}.webp" alt="" width="44" height="44" />
      <span>${label}</span><small>${prop}</small>
    </a>`).join('');
  return `
    <dialog id="menu" aria-labelledby="menu-title">
      <div class="sheet">
        <div class="bar">
          <h2 id="menu-title">書斎の目次</h2>
          <form method="dialog"><button class="close" aria-label="目次を閉じる" autofocus></button></form>
        </div>
        <nav id="links" aria-label="書斎のリンク一覧">${links}</nav>
      </div>
    </dialog>`;
}

function fill(html: string, page: Destination, base: string) {
  return html.replaceAll('__TITLE__', page.label).replaceAll('__PAGE__', page.slug!)
    .replace('<!-- page-object -->', `<img src="${base}objects/${page.object}.webp" alt="${page.prop}" />`);
}

export function roomPages(): Plugin {
  const pages = new Map(destinations.filter(page => page.slug).map(page => [`${page.slug}/`, page]));
  let base = '/';

  return {
    name: 'room-pages',
    applyToEnvironment: (environment) => environment.name === 'client',
    configResolved(config) {
      base = config.base;
    },
    transformIndexHtml: (html) => html.replace('<!-- room-menu -->', navigation(base)),
    configureServer(server) {
      server.middlewares.use(async (request, response, next) => {
        const path = request.url?.split('?')[0] ?? '';
        if (path === `${base}client-metadata.json`) {
          response.setHeader('Content-Type', 'application/json');
          return response.end(clientMetadata(base));
        }
        const target = path.startsWith(base) && pages.get(path.slice(base.length));
        if (!target) return next();
        try {
          const template = readFileSync(resolve(server.config.root, 'section.html'), 'utf8');
          const html = await server.transformIndexHtml(request.url!, fill(template, target, base));
          response.setHeader('Content-Type', 'text/html; charset=utf-8');
          response.end(html);
        } catch (error) {
          next(error);
        }
      });
    },
    generateBundle: {
      order: 'post',
      handler(_options, bundle) {
        const template = bundle['section.html'];
        if (template?.type !== 'asset') throw new Error('section.html was not built');
        const html = String(template.source);
        delete bundle['section.html'];
        for (const [path, page] of pages) {
          this.emitFile({ type: 'asset', fileName: `${path}index.html`, source: fill(html, page, base) });
        }
        this.emitFile({ type: 'asset', fileName: 'client-metadata.json', source: clientMetadata(base) });
      },
    },
  };
}
// /MAGI
