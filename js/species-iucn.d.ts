export type IucnCode = "LC" | "NT" | "VU" | "EN" | "CR" | "EW" | "EX" | "DD";

export function peekStaticIucnCategory(code?: string): IucnCode | null | undefined;
export function loadStaticIucnCategory(code?: string): Promise<IucnCode | null>;
