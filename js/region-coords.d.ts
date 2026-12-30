export type TaxonomyLang = "ko" | "en";

export function countryName(code: string, lang?: TaxonomyLang): string;
export function countryCodeOfSp(sp?: string): string;
export function coordsForRegion(sp?: string): [number, number] | undefined;
