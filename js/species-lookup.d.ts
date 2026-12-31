export type OrderInfo = {
  index: number;
  korean: string;
  scientific: string;
};

export type FamilyInfo = {
  index: number;
  korean: string;
  english: string;
  scientific: string;
  order?: OrderInfo;
};

export type KoreanSpeciesEntry = {
  code: string;
  name: string;
  english: string;
};

export type SpeciesLookupResult = {
  code: string;
  english?: string;
  scientific?: string;
  korean?: string;
  taxonOrder?: number;
  family?: FamilyInfo;
};

export type CatalogSpecies = {
  code: string;
  korean?: string;
  english: string;
  scientific?: string;
  scientificAliases: string[];
};

export type CatalogFamily = {
  index: number;
  korean: string;
  english: string;
  scientific: string;
  order?: OrderInfo;
  species: CatalogSpecies[];
};

export function speciesKey(s: string): string;
export const koreanSpecies: KoreanSpeciesEntry[];
export function lookup(
  name: string,
  provided?: string,
  scientificHint?: string,
): SpeciesLookupResult | undefined;
export function scientificAliasesForCode(code?: string): string[];
export function buildFamilyCatalog(): CatalogFamily[];
