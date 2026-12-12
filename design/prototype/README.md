# 개편 시안 (디자인 원본)

이 폴더의 `index.html` 이 개편 화면의 **디자인 원본**입니다. 디자인 수정은 여기서만 합니다.

## 운영으로 옮기는 법

```bash
python3 scripts/sync_v2.py            # index.html → frontend/public/v2/app.js · app.css
python3 scripts/sync_v2.py design/prototype/index.html <텍스처 폴더>   # 지구 텍스처까지 다시 복사할 때
```

- 운영 화면 주소: `/v2` (확인 전까지 검색 제외, 메뉴에 링크 없음)
- 데이터: 시안은 `window.WWP` 하나만 읽습니다. 시안 단독으로 볼 때는 `data.sample.js`(예시),
  운영에서는 `frontend/lib/v2/brief.ts` 가 공개 API로 같은 모양을 만듭니다.
- 시안이 바뀌어 동기화 스크립트가 치환 지점을 못 찾으면 멈춥니다. 그때는 `scripts/sync_v2.py` 의 치환 규칙을 고칩니다.

## 시안 단독으로 열기

`data.sample.js` 를 `data.js` 로 복사하고, 지구 텍스처(`tex/`)를 옆에 두면 브라우저에서 바로 열립니다.
`frontend/public/v2/tex/` 에 같은 텍스처가 있습니다.
