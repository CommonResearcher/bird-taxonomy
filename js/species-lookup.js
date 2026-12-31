import data from "../data/species-index.json" with { type: "json" };
import taxonomy from "../data/species-taxonomy.json" with { type: "json" };

export const speciesKey = (s) =>
  s.normalize("NFC").trim().replace(/\s+/g, " ").toLowerCase();

const names = data;
const orders = taxonomy.orders ?? [];
const families = taxonomy.families;
const orderMap = taxonomy.order;

const resolveOrder = (orderIndex) => {
  const ord = typeof orderIndex === "number" ? orders[orderIndex] : undefined;
  return ord ? { index: orderIndex, korean: ord[0], scientific: ord[1] } : undefined;
};

const looseKey = (s) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .normalize("NFC")
    .trim()
    .toLowerCase()
    .replace(/[’‘`´]/g, "'")
    .replace(/[-‐‑‒–—]+/g, " ")
    .replace(/\bgrey/g, "gray")
    .replace(/\bcolour/g, "color")
    .replace(/\bsulphur/g, "sulfur")
    .replace(/\s+/g, " ");

const compactKey = (s) => looseKey(s).replace(/[\s']+/g, "");

const addKey = (map, key, code) => {
  if (!key) return;
  map.set(key, map.has(key) && map.get(key) !== code ? null : code);
};

// "쇠오리 / 미국쇠오리" lists two names for one species.
export const koreanSpecies = Object.entries(names).flatMap(([code, [english, , korean]]) =>
  korean ? korean.split(" / ").map((name) => ({ code, name, english })) : [],
);

const codes = new Map();
const looseCodes = new Map();
const compactCodes = new Map();
for (const [code, aliases] of Object.entries(names)) {
  for (const alias of aliases) {
    if (!alias) continue;
    addKey(codes, speciesKey(alias), code);
    addKey(looseCodes, looseKey(alias), code);
    addKey(compactCodes, compactKey(alias), code);
  }
}

const resolveName = (raw) => {
  if (!raw) return undefined;
  const exact = codes.get(speciesKey(raw));
  if (exact !== undefined) return exact ?? undefined;
  const loose = looseCodes.get(looseKey(raw));
  if (loose !== undefined) return loose ?? undefined;
  const compact = compactCodes.get(compactKey(raw));
  return compact ?? undefined;
};

export function lookup(name, provided, scientificHint) {
  const normalizedProvided = provided?.toLowerCase();
  const validProvided =
    normalizedProvided && (Object.hasOwn(names, normalizedProvided) || Object.hasOwn(orderMap, normalizedProvided))
      ? normalizedProvided
      : undefined;
  const code = validProvided ?? resolveName(scientificHint) ?? resolveName(name) ?? normalizedProvided;
  if (!code) return undefined;
  const [english, scientific, rawKorean] = Object.hasOwn(names, code) ? names[code] : [];
  const korean = rawKorean || undefined;
  const tax = Object.hasOwn(orderMap, code) ? orderMap[code] : undefined;
  const fam = tax ? families[tax[1]] : undefined;
  const family = fam
    ? { index: tax[1], korean: fam[0], english: fam[1], scientific: fam[2], order: resolveOrder(fam[3]) }
    : undefined;
  return { code, english, scientific, korean, taxonOrder: tax?.[0], family };
}

const EXTRA_SCIENTIFIC_ALIASES = {
  y00960: ["Apus nipalensis"],
};

export function scientificAliasesForCode(code) {
  if (!code) return [];
  const raw = Object.hasOwn(names, code) ? names[code].slice(3) : [];
  const sci = raw.filter((v) => /^[A-Z][a-z]+ [a-z]+/.test(v));
  const extra = EXTRA_SCIENTIFIC_ALIASES[code] ?? [];
  return extra.length ? [...sci, ...extra] : sci;
}

export function buildFamilyCatalog() {
  const catalog = families.map(([korean, english, scientific, orderIndex], index) => ({
    index,
    korean,
    english,
    scientific,
    order: resolveOrder(orderIndex),
    species: [],
  }));
  for (const [code, [, familyIndex]] of Object.entries(orderMap).sort((a, b) => a[1][0] - b[1][0])) {
    const [english, scientific, korean] = names[code] ?? [];
    if (english) {
      catalog[familyIndex]?.species.push({
        code,
        english,
        korean: korean || undefined,
        scientific: scientific || undefined,
        scientificAliases: scientificAliasesForCode(code),
      });
    }
  }
  return catalog.filter((family) => family.species.length > 0);
}
