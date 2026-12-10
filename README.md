# Behind Your Drive – 2027 Family Fit Studio (BYD 슬라이드)

- 보기: https://cyhportfolio.github.io/byd-slides/
- `index.html` + `assets/` : 배포되는 슬라이드 (GitHub Pages, `main` 브랜치 루트)
- `tools/` : PPTX → HTML 변환 스크립트 (`build_html.py`, `template.html`, `overrides/`)

## 작업 방법
- 화면/동작 수정: `tools/template.html`(공통 UI·스타일) 또는 `index.html` 직접 수정
- PPTX를 다시 변환하면 `index.html`이 새로 만들어지므로, 직접 고친 내용은 덮어써집니다. 변환 전에 서로 알려 주세요.
- 변환: `python tools/build_html.py BYD.pptx <출력폴더>` (필요: `pip install lxml`)
- 로컬 확인: `python -m http.server` 후 http://localhost:8000
- 2번(항목 강조)·3·6번 슬라이드 단계별 등장(→로 원이 하나씩 채워짐)은 `python tools/add_steps.py index.html` 로 덧붙이며, `build_html.py`로 다시 변환했다면 변환 후 한 번 더 실행해야 합니다.
- 14번째 슬라이드(캠페인 흐름 다이어그램)는 `python tools/flow_slide.py index.html` 로 만들었으며, 변환 후 다시 적용해야 합니다.
- 9번 슬라이드(STEP 1~4 순서 카드)는 `python tools/slide9_flow.py index.html` 로 만들었으며, 변환 후 다시 적용해야 합니다.
- 15번 슬라이드(캠페인 퍼널, 온라인/오프라인 전환 버튼)는 `python tools/funnel_slide.py index.html` 로 만들었으며, 변환 후 다시 적용해야 합니다.
- 4번(3C·PESTEL)·5번(문제 카드 단계별 등장) 슬라이드는 `python tools/slide45.py index.html` 로 만들었으며, 변환 후 다시 적용해야 합니다.
- 8번 문구 수정과 팝업 리플렛(앞면/뒷면 전환) 슬라이드는 `python tools/leaflet_slide.py index.html` 로 만들었으며, 변환 후 다시 적용해야 합니다.
- 7번과 8번 사이 영상 슬라이드는 `python tools/video_slide.py index.html` 로 만들었으며(영상은 `tools/overrides/story_video.mp4`), 변환 후 다시 적용해야 합니다.
- 브랜치를 만들어 수정하고 Pull Request로 합치는 것을 권장합니다.
- 채널 선정 이유 슬라이드는 `python tools/channel_slide.py index.html` 로 다시 만들며(leaflet_slide.py 다음에 실행), 변환 후 다시 적용해야 합니다.
- 번호+Enter 로 슬라이드 이동 기능은 `python tools/goto_page.py index.html` 로 넣었으며, 변환 후 다시 적용해야 합니다.
- 애니메이션 도중 "다음"을 누르면 완성 화면을 먼저 보여주는 기능은 `python tools/finish_anim.py index.html` 로 넣었으며, 변환 후 다시 적용해야 합니다.
