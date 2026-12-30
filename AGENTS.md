# 저장소 작업 규칙

- 한국어로 답한다. 먼저 `git status -sb`, `git fetch origin --prune`, `git branch -avv`와 최근 PR을 확인한다. 기존 설정과 미커밋 작업을 보존한다.
- 기본 브랜치와 유일한 통합 기준은 `develop`이다. `main`을 만들지 않는다. 강제 푸시와 `develop` 직접 푸시는 하지 않는다.
- 한국 날짜 기준 `daily/YYYY-MM-DD`에서만 작업한다. 당일 병합된 PR이 있으면 `-2`, `-3` 순으로 붙인다.
- 커밋 전 로컬 Git 작성자 이름과 이메일이 개인 계정 `CommonResearcher`인지 확인한다. 제목은 `Codex: ` 또는 `Antigravity: `로 시작한다. 비밀 키(`EBIRD_API_KEY` 등), 계정 정보, 개인 데이터를 커밋하지 않는다.
- 데이터 또는 `js/` 모듈 변경 후에는 반드시 `node --test test/verify.mjs`로 검증한다.
- 소비자 앱(`lifer-atlas`, `birding-tour-planner` 등)은 태그(`vX.Y.Z`)를 기준으로 참조하므로, 병합 후 필요한 시점에 버전과 태그·GitHub Release를 함께 발행한다.
