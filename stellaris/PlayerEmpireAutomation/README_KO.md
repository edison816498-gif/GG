# Player Empire Automation — Stellaris 4.6.2 — plugin 0.1.10

## 설치 및 업데이트
1. ZIP을 다운로드한 뒤 압축을 풉니다.
2. Stellaris와 런처를 종료합니다.
3. 압축을 푼 폴더에서 `install.ps1`을 실행합니다. PowerShell 실행 정책으로 차단되면 해당 파일을 우클릭해 PowerShell로 실행하거나, PowerShell에서 해당 폴더로 이동해 `powershell -ExecutionPolicy Bypass -File .\\install.ps1`을 실행합니다.
4. 설치 후 런처의 플러그인/플레이셋 화면에서 **Player Empire Automation**을 활성화하고 게임을 시작합니다.

설치기는 Documents\\Paradox Interactive\\Stellaris\\plugins 아래에서 manifest의 ID가 정확히 `player-empire-automation`인 기존 플러그인만 찾아 백업 폴더로 이동한 뒤 새 파일을 설치합니다. 백업은 Documents\\Paradox Interactive\\Stellaris\\plugin-backups에 보관합니다. 동일 이름의 폴더라도 manifest ID가 다르거나 확인되지 않으면 덮어쓰지 않고 중단합니다. 다른 플러그인, 세이브, 게임 파일은 삭제하지 않습니다.

제거하려면 압축을 푼 폴더의 `uninstall.ps1`을 실행하세요. 동일한 manifest ID의 플러그인 폴더만 백업 위치로 이동합니다.

## 자동화
- 과학선 2척을 목표로 게임 내 조선소에서 정상 비용으로 건조
- 유휴 과학선에 과학자를 고용·배정
- 미탐사 성계 자동 조사 및 발견된 이상현상 자동 연구
- 조사 완료·미점유·자국 영토 인접 조건을 만족하는 전초기지 우선 확장

## 수동 유지
- 고고학 발굴
- 군사 함대 편성·이동·전투
- NPC 제국은 제어하지 않음
- 바닐라 자동화 토글이나 자원 치트 사용 안 함

이 빌드는 Stellaris 4.6.2 실행 파일 타임스탬프 0x6B12A621에 고정된 브리지 SDK를 사용합니다. DLL 컴파일 및 패키징 성공은 확인했지만, 실제 게임 내 자동화 동작은 별도 실전 검증이 필요합니다.
