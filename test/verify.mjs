import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import {
  buildFamilyCatalog,
  coordsForRegion,
  countryCodeOfSp,
  countryName,
  koreanSpecies,
  loadStaticIucnCategory,
  lookup,
  peekStaticIucnCategory,
  scientificAliasesForCode,
} from "../js/index.js";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const dataDir = path.join(root, "data");

test("species lookup resolves Korean, English, and scientific names", () => {
  assert.equal(lookup("갈까마귀")?.code, "daujac1");
  assert.equal(lookup("Coloeus dauuricus")?.korean, "갈까마귀");
  assert.equal(lookup("황로")?.code, "categr2");
  assert.equal(lookup("검은딱새")?.code, "stonec7");
  assert.ok(koreanSpecies.length > 600, `Expected >600 Korean species, got ${koreanSpecies.length}`);
  assert.ok(buildFamilyCatalog().length >= 240, "Expected >=240 bird families");
  assert.ok(scientificAliasesForCode("yetbun1").includes("Emberiza elegans"));
});

test("region helpers handle KR, High Seas (XX), and coordinates", () => {
  assert.equal(countryName("XX", "ko"), "공해");
  assert.equal(countryName("XX", "en"), "High Seas");
  assert.equal(countryName("KR", "ko"), "대한민국");
  assert.equal(countryCodeOfSp("KR-11"), "KR");
  assert.deepEqual(coordsForRegion("KR-11"), [37.5665, 126.978]);
});

test("IUCN Red List static lookup loads lazily and caches values", async () => {
  assert.equal(peekStaticIucnCategory("daujac1"), undefined);
  assert.equal(await loadStaticIucnCategory("daujac1"), "LC");
  assert.equal(peekStaticIucnCategory("blfspo1"), "VU");
  assert.equal(peekStaticIucnCategory("lirplo"), "LC");
  assert.equal(peekStaticIucnCategory(undefined), null);
});

test("all canonical JSON datasets exist and parse with expected entry counts", () => {
  const expected = {
    "species-index.json": (d) => Object.keys(d).length >= 10000,
    "species-taxonomy.json": (d) => Array.isArray(d.families) && d.families.length >= 240 && Object.keys(d.order).length >= 10000,
    "species-iucn.json": (d) => Object.keys(d).length >= 10000,
    "species-traits.json": (d) => Object.keys(d).length >= 10000,
    "species-sizes.json": (d) => Object.keys(d).length >= 10000,
    "species-stickers.json": (d) => d && typeof d.byCode === "object" && Object.keys(d.byCode).length >= 5000,
    "guide-regions.json": (d) => Object.keys(d).length >= 240,
    "guide-extinct-species.json": (d) => Array.isArray(d) && d.length >= 100,
  };
  for (const [file, check] of Object.entries(expected)) {
    const raw = fs.readFileSync(path.join(dataDir, file), "utf-8");
    const parsed = JSON.parse(raw);
    assert.ok(check(parsed), `Validation failed for ${file}`);
  }
});
