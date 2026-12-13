// MAGI
import { resolvePds } from './atproto';
import { h } from './dom';

const encoder = new TextEncoder();
const decoder = new TextDecoder();

/** Render leaflet rich text: facets index UTF-8 byte ranges and may overlap. */
function richText(plaintext: string, facets: any[] = []) {
  const raw = encoder.encode(plaintext);
  const valid = facets.filter((f) => f.index && f.index.byteStart < f.index.byteEnd && f.index.byteEnd <= raw.length);
  const cuts = [...new Set([0, raw.length, ...valid.flatMap((f) => [f.index.byteStart, f.index.byteEnd])])].sort((a, b) => a - b);
  const out: Node[] = [];
  for (let i = 0; i < cuts.length - 1; i++) {
    const [from, to] = [cuts[i], cuts[i + 1]];
    let node: Node = document.createTextNode(decoder.decode(raw.slice(from, to)));
    for (const facet of valid.filter((f) => f.index.byteStart <= from && f.index.byteEnd >= to)) {
      for (const feature of facet.features ?? []) {
        const kind = String(feature.$type ?? '').split('#')[1];
        const tag = { bold: 'strong', italic: 'em', underline: 'u', strikethrough: 's', code: 'code', highlight: 'mark' }[kind];
        if (tag) node = h(tag, {}, node);
        else if (kind === 'link' && /^https?:/.test(feature.uri ?? '')) node = h('a', { href: feature.uri, rel: 'noopener', target: '_blank' }, node);
      }
    }
    out.push(node);
  }
  return out;
}

function list(items: any[] = [], did: string, pds: string): HTMLElement {
  return h('ul', {}, items.map((item) => h('li', {},
    item.content && block(item.content, did, pds),
    item.children?.length && list(item.children, did, pds),
  )));
}

function block(b: any, did: string, pds: string): Node | null {
  switch (String(b?.$type ?? '').replace('pub.leaflet.blocks.', '')) {
    case 'text': return b.plaintext ? h('p', {}, richText(b.plaintext, b.facets)) : null;
    case 'header': return h(`h${Math.min(Math.max(Number(b.level) || 1, 1), 3) + 1}`, {}, richText(b.plaintext ?? '', b.facets));
    case 'blockquote': return h('blockquote', {}, richText(b.plaintext ?? '', b.facets));
    case 'unorderedList': return list(b.children, did, pds);
    case 'horizontalRule': return h('hr');
    case 'code': return h('pre', {}, h('code', {}, b.plaintext ?? ''));
    case 'image': {
      const cid = b.image?.ref?.$link;
      if (!cid) return null;
      const src = `${pds}/xrpc/com.atproto.sync.getBlob?${new URLSearchParams({ did, cid })}`;
      return h('figure', {}, h('img', { src, alt: b.alt ?? '', loading: 'lazy' }));
    }
    default: return null;
  }
}

/** Render a site.standard.document whose content is pub.leaflet.content. */
export async function renderDocument(value: any, did: string) {
  const pds = await resolvePds(did);
  const pages = value.content?.pages ?? [];
  return h('article', { class: 'article' },
    pages.flatMap((page: any) => (page.blocks ?? []).map((item: any) => block(item.block, did, pds)).filter(Boolean)));
}
// /MAGI
