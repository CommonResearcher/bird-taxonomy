# bird-taxonomy

탐조 앱(`lifer-atlas`, `birding-tour-planner`, macOS 앱 등)이 함께 사용하는 **공용 조류 분류·생태·보전 데이터 및 조회 유틸리티** 저장소입니다.

## 포함 데이터 (`data/`)

| 파일 | 내용 |
| --- | --- |
| `species-index.json` | eBird 종 코드별 `[영문명, 학명, 한국어명, ...별칭]` (11,201종) |
| `species-taxonomy.json` | 목(Order)·과(Family) 목록(공식 한국어 24목·85과 포함) 및 분류학 순서 인덱스 |
| `species-iucn.json` | 공식 IUCN Red List(2026-1) 보전 등급 (`LC`·`NT`·`VU`·`EN`·`CR`·`EW`·`EX`·`DD`) |
| `species-traits.json` | AVONET 평균 체중, 날개 길이, 먹이, 활동 방식, 주요 서식지, 이동 유형 |
| `species-sizes.json` | AVONET 체중·날개 길이 기반 포스터용 상대 크기 데이터 |
| `species-stickers.json` | `huashu-bird-sticker` 매핑 및 CDN/원본 경로 |
| `guide-regions.json` | eBird API v2 국가·지역별 체크리스트 (253개 지역) |
| `guide-extinct-species.json` | eBird 분류표 기준 멸종 종 코드 목록 |

## Web에서 사용하기 (Git 패키지)

소비자 프로젝트의 `package.json`에 태그를 지정해 의존성을 추가합니다.

```json
{
  "dependencies": {
    "bird-taxonomy": "github:CommonResearcher/bird-taxonomy#v0.1.0"
  }
}
```

```ts
import { lookup, buildFamilyCatalog, koreanSpecies, scientificAliasesForCode } from "bird-taxonomy/lookup";
import { countryName, countryCodeOfSp, coordsForRegion } from "bird-taxonomy/regions";
import { loadStaticIucnCategory, peekStaticIucnCategory } from "bird-taxonomy/iucn";
import extinctSpecies from "bird-taxonomy/data/guide-extinct-species.json";
```

## macOS / Swift에서 사용하기 (SwiftPM)

`Package.swift`에 Git 의존성을 추가하고 타깃에 `BirdTaxonomy` 제품을 연결합니다.

```swift
dependencies: [
  .package(url: "https://github.com/CommonResearcher/bird-taxonomy.git", from: "0.2.0")
],
targets: [
  .target(name: "MyApp", dependencies: [
    .product(name: "BirdTaxonomy", package: "bird-taxonomy")
  ])
]
```

```swift
import BirdTaxonomy

let taxonomy = try BirdTaxonomy.shared.get()
let ko = taxonomy.koreanName(forCode: "stonec7") // "검은딱새"
let initials = BirdTaxonomy.koreanInitials("큰고니") // "ㅋㄱㄴ"
```

## 검증

```sh
node --test test/verify.mjs
swift test
```

## 데이터 동기화

`EBIRD_API_KEY`는 저장소 코드에 포함되지 않으며, **GitHub Actions 시크릿** 또는 로컬 환경변수로만 사용합니다.

- **GitHub Actions**: `Settings → Secrets and variables → Actions`에 `EBIRD_API_KEY`를 등록하고, `Allow GitHub Actions to create and approve pull requests`를 켠 뒤 **Sync eBird Data** 워크플로(`.github/workflows/sync-ebird.yml`)를 실행합니다. 매년 11월 1일(UTC 03:00) 자동 실행됩니다.
- **로컬 실행**: `EBIRD_API_KEY=... python3 scripts/guide-regions.py --ebird`

## 출처 및 라이선스

- 분류표·체크리스트: eBird / Cornell Lab of Ornithology (API v2 및 공개 분류표)
- 한국어 목(Order)·과(Family)명: (사)한국조류학회 조류종목록위원회, 《한국조류목록 (개정판; 2025)》 (v2.1, 공식 등재 24목·85과만 수록; 미등재 목·과는 빈 문자열로 두어 영문명·학명 표시)
- 보전 등급: [The IUCN Red List of Threatened Species](https://www.iucnredlist.org/) (Version 2026-1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), GBIF DwC-A 미러)
- 생태·형태 특성: [AVONET (Tobias et al., 2022)](https://doi.org/10.1111/ele.13898) (CC BY 4.0)
- 스티커 매핑: [huashu-bird-sticker](https://github.com/alchaincyf/huashu-bird-sticker) (CC BY 4.0)
