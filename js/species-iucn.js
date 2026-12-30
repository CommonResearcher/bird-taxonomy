let iucnMap = null;
let pending = null;

function ensureLoaded() {
  if (iucnMap !== null) return Promise.resolve(iucnMap);
  if (pending) return pending;
  pending = import("../data/species-iucn.json", { with: { type: "json" } })
    .then(({ default: data }) => {
      iucnMap = data;
      return iucnMap;
    })
    .catch(() => null)
    .finally(() => {
      pending = null;
    });
  return pending;
}

export function peekStaticIucnCategory(code) {
  if (!code) return null;
  if (iucnMap === null) return undefined;
  return Object.hasOwn(iucnMap, code) ? iucnMap[code] : null;
}

export async function loadStaticIucnCategory(code) {
  if (!code) return null;
  const map = await ensureLoaded();
  if (!map) return null;
  return Object.hasOwn(map, code) ? map[code] : null;
}
