# 돌진 UI 자료

NKK_PROJECT의 origin/main-game(c39f5816)에서 확인했다. 기업 피드백에 관한 설명은 정승운이 정리한 내용을 바탕으로 작성했다.

| 문서 파일 | NKK 프로젝트 출처 |
| --- | --- |
| cursor_normal.png | Unity_Making/NKK_Project/Assets/Art/Cursor/cursor_normal.png |
| rush_arrow.png | Unity_Making/NKK_Project/Assets/Resources/RushUI/rush_arrow.png |
| rush_center.png | Unity_Making/NKK_Project/Assets/Resources/RushUI/rush_center.png |
| cooldown-empty.png / cooldown-fill.png / cooldown-ready.png | 위 커서 원본과 RushUI.cs 및 CursorOutline.cs의 표시 논리를 바탕으로 재현한 상태 예시 |

- bdef8ca8에서 클릭 지점으로 모이는 화살표와 중심 원을 추가했다.
- d0220aad에서 초기 원형 게이지를 실제 커서 외곽선을 따라 차는 방식으로 변경했다. 최종 화면은 대기 중 초록색, 준비가 끝나면 치즈색으로 잠깐 강조한다.
- 20쪽 왼쪽은 기존 인게임 녹화에서 캡처한 rush-mark.jpg와 같은 장면이다.
