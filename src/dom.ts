// MAGI
type Child = Node | string | false | null | undefined;

/** Build DOM safely: strings become text nodes, never HTML. */
export function h(tag: string, attrs: Record<string, string | undefined> = {}, ...children: (Child | Child[])[]) {
  const element = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) if (value !== undefined) element.setAttribute(key, value);
  for (const child of children.flat()) if (child) element.append(child);
  return element;
}

export function link(href: string, text: string) {
  const external = /^https?:/.test(href) && !href.startsWith(location.origin);
  return h('a', external ? { href, rel: 'noopener', target: '_blank' } : { href }, text);
}

/** Only allow http(s) links that come from records. */
export function safeUrl(url: string | undefined) {
  try {
    const parsed = new URL(url ?? '');
    return parsed.protocol === 'https:' || parsed.protocol === 'http:' ? parsed.href : undefined;
  } catch {
    return undefined;
  }
}

export function note(text: string) {
  return h('p', { class: 'note' }, text);
}

export function section(title: string, ...children: (Child | Child[])[]) {
  return h('section', {}, h('h2', {}, title), ...children);
}

export function formatDate(value: string | undefined) {
  if (!value) return '';
  const [year, month] = value.split('-');
  return month ? `${year}年${Number(month)}月` : `${year}年`;
}

export function formatDateTime(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '' : date.toLocaleString('ja-JP', {
    year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
  });
}
// /MAGI
