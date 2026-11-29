# Deep Learning Final Project

딥러닝 기말 프로젝트(Virtual Screening 파이프라인 및 재현 가능한 보고서) 작업을 위한 GitHub 저장소입니다.

## 폴더 구조

- `docs/`: 과목명(`deep-learning_`)이 포함된 인계 문서, 체크리스트, 실행 설명서
- `scripts/`: 전처리, 사전점검, 병합, 검증, BACE 배치 추론, ADMET 병렬, GNINA GPU 실행 스크립트
- `experiment/`: 단계별 후보 수(`counts.csv`), 필터 감사 기록(`audit.csv`), 예측·도킹 결과 및 시각화 원자료
- `skill/screening-report/`: 보고서 생성·검증용 `SKILL.md`
- `report/`: 최종 보고서 (`final.docx`, `final.pdf`)

## 작업 환경 분담

- **메인 워크스테이션 (대용량 계산 전용)**
  - ChEMBL 원본 및 전체 ADMET-AI 결과(`D:\dee-lerning\chembl_37_id_smiles\`), GNINA Docker GPU(`gnina/gnina:v1.3.3`), REINVENT4 등 대용량 데이터·모델 실행
  - 필터링 및 선별 후 가벼운 결과물만 `experiment/`에 저장하여 GitHub에 Push
- **다른 컴퓨터 (분석·문서·스킬 작업)**
  - GitHub에서 Pull 후 `experiment/` 결과 분석, `skill/screening-report/SKILL.md` 수정, OpenCode(Solar Pro 4)로 `report/` 재생성 및 검산
