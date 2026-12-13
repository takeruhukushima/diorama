// MAGI
export const DID = 'did:plc:nmhfq335cddnwt4ovrq4gzsm';
export const APPVIEW = 'https://api.bsky.app';

type Text = string | { value: string; language?: string }[] | undefined;
export type Rec<T = any> = { uri: string; cid: string; value: T };

/** Pick the Japanese variant of a multilingual field, else the first one. */
export function t(field: Text, lang = 'ja'): string {
  if (!field) return '';
  if (typeof field === 'string') return field;
  return (field.find((v) => v.language === lang) ?? field[0])?.value ?? '';
}

function cached<T>(key: string, load: () => Promise<T>): Promise<T> {
  try {
    const hit = sessionStorage.getItem(key);
    if (hit) return Promise.resolve(JSON.parse(hit));
  } catch {}
  return load().then((value) => {
    try { sessionStorage.setItem(key, JSON.stringify(value)); } catch {}
    return value;
  });
}

async function json(url: string) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.status} ${url}`);
  return response.json();
}

/** The PDS endpoint comes from the DID document, never hard-coded. */
export function resolvePds(did = DID): Promise<string> {
  return cached(`pds:${did}`, async () => {
    const doc = did.startsWith('did:web:')
      ? await json(`https://${did.slice(8)}/.well-known/did.json`)
      : await json(`https://plc.directory/${did}`);
    const service = doc.service?.find((s: any) => s.id === '#atproto_pds' || s.id === `${did}#atproto_pds`);
    if (!service) throw new Error('PDS が DID ドキュメントにありません');
    return service.serviceEndpoint as string;
  });
}

export async function listRecords<T = any>(collection: string, repo = DID): Promise<Rec<T>[]> {
  const pds = await resolvePds(repo);
  const records: Rec<T>[] = [];
  let cursor = '';
  do {
    const query = new URLSearchParams({ repo, collection, limit: '100' });
    if (cursor) query.set('cursor', cursor);
    const page = await json(`${pds}/xrpc/com.atproto.repo.listRecords?${query}`);
    records.push(...page.records);
    cursor = page.records.length === 100 ? page.cursor ?? '' : '';
  } while (cursor);
  return records;
}

export async function getRecord<T = any>(uri: string): Promise<Rec<T> | undefined> {
  const [, , repo, collection, rkey] = uri.split('/');
  const pds = await resolvePds(repo);
  const query = new URLSearchParams({ repo, collection, rkey });
  try {
    return await json(`${pds}/xrpc/com.atproto.repo.getRecord?${query}`);
  } catch {
    return undefined;
  }
}

export function appview(method: string, params: Record<string, string>) {
  return json(`${APPVIEW}/xrpc/${method}?${new URLSearchParams(params)}`);
}
// /MAGI
