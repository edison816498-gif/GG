# ENDLESS FRONT
Python 기반 Windows PC 공장·전쟁 시뮬레이션 프로토타입.

## 실행
1. Python 3.11 이상 설치
2. `install.bat` 실행
3. `run.bat` 틤행

또는 터미널에서:
```bash
python -m pip install -r requirements.txt
python -m endless_front
```

## 현재 구현
- 연속된 지형 표현(바닥에 바둑판 격자를 그리지 않음)
- 철광석 매장지를 큰 군집 형태로 생성
- 이동 가능한 카메라와 마우스 조작
- 철광석 채굴기, 제련소, 포탑 배치
- 채굴기 → 제련소 자원 흐름
- 적 유닛의 기지 접근 및 포탑 자동 방어
- 파일을 시스템별로 분리한 구조

## 조작
- WASD / 방향키: 카메라 이동
- 마우스 휠: 확대/축소
- 1: 채굴기 선택
- 2: 제련소 선택
- 3: 포탑 선택
- 좌클릭: 건물 배치
- ESC: 선택 취소

## 이 프로젝트는 초기 개발 베이스라인입니다. 현재 연결된 GitHub 저장소 `GG`는 별도 STEEL FRONTIER 프로젝트이므로 수정하지 않았습니다.
