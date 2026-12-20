당신은 「AI딥러닝 기초」 기말 프로젝트의 독립 최종 검토자다. 보고서와 저장소를 읽고 검토 결과만 작성하라. 보고서 수정이나 재생성은 하지 않는다.

핵심 지시:
“기존 작성자의 판단과 자동 검사 통과를 정답으로 전제하지 말고 독립적으로 검토한다. 우선 전체 문맥을 읽고, 의심되는 항목을 원자료와 대조한다. 문서·모델 재실행이나 파일 수정·커밋·푸시는 하지 않는다. 전체 자동 검사를 반복하지 않고 필요한 확인만 수행한다. 확인된 오류와 근거 부족·추정을 구분한다. 문제마다 위치·문제 문구·대조 근거·영향·최소 수정안을 제시하고, 확인하지 못한 항목도 밝힌다.”

아래 내용은 자료를 찾기 위한 안내이며, 기존 작성자의 결론이나 검토 범위를 제한하는 정답지가 아니다.

━━━━━━━━━━━━━━━━━━━━
1. 과제 요구사항과 근거
━━━━━━━━━━━━━━━━━━━━

작업 폴더:
C:\Users\DS\NY\deep-learning\deep-learning-final-project

이하 상대경로는 모두 이 작업 폴더를 기준으로 한다.

교수님 공지의 로컬 보존본:
- C:\Users\DS\NY\deep-learning\deep-learning-final-project\기말고사_공지_원문.docx
- C:\Users\DS\NY\deep-learning\deep-learning-final-project\기말고사_공지_원문.md

두 파일의 공지 내용을 직접 읽어라. 이들은 로컬 보존본이며, 현재 LMS의 추가·변경 공지까지 확인되었다는 뜻은 아니다.

보존본에 기록된 공지:
- 과목: AI딥러닝 기초[01]
- 작성자: 신현길
- 작성일: 2026-10-26 19:12
- 출처:
  https://lms.duksung.ac.kr/mod/ubboard/article.php?id=522367&bwid=359438

공지에서 확인되는 요구사항:
- 최종 제출물은 GitHub와 보고서다.
- 저장소에 다음 폴더가 필요하다.
  · experiment: 보고서 작성에 필요한 계산 결과
  · skill: 보고서 작성 AI가 참고할 지침·코드·관련 정보
  · report: 최종 보고서
- 보고서는 최대 20장, 본문 글자 크기 11pt, 자유 양식이다.
- 제출 파일 형식은 공지에 “docx/pdf 파일”로 표현되어 있다.
- 최종 보고서는 Solar Pro 4가 skill을 읽고 작성해야 한다.
- skill은 다른 AI로 작성해도 된다.
- 문체를 수정할 때 사람이 보고서 글을 직접 수정하는 대신 skill의 프롬프트를 다듬어 재생성하도록 요구한다.
- 교수님은 제출된 skill을 이용해 보고서 재현을 시도할 예정이다.
- ChEMBL 등 화합물 집합에서 가상 스크리닝을 수행한다.
- GNINA 결합 예측, 물리화학적 성질, ADMET 등을 이용한 후보 축소 과정을 설명해야 한다.
- 질병과 표적 단백질을 직접 선정한다.
- REINVENT 등을 통한 추가 화학 공간 탐색을 다룰 수 있다.

평가 기준:
- 모델 활용 다양성 및 계산 자원 제약을 고려한 선정: 30점
- 보고서 가독성, matplotlib 시각화, 간결한 글과 표·그림 배치: 30점
- 스킬 활용 보고서 재현성: 20점
- 공지의 “추가 점수” 항목: 20점
  · 표적 선정
  · 동점일 때 짧은 보고서에 가산
  · 다양한 분자 구조·화학 공간 탐색

보고서 필수 내용:
1) 질병·표적 단백질 선정 설명
2) 가상 스크리닝 모델 선정 설명
3) 최종 후보 물질의 구조 설명
4) 분자 구조 탐색 범위를 넓혔다면 그 방법 설명

확인되지 않은 요구사항:
- 제출 마감일, 제출 창구의 세부 절차, 파일명 규칙
- DOCX와 PDF를 모두 제출해야 하는지, 둘 중 하나인지
- 표지·참고문헌 등을 20장 제한에서 제외하는 별도 규칙
- 저장소 공개 여부, 특정 양식이나 인용 스타일 의무
- 현재 LMS에 별도의 수정 공지가 있는지

이 사항들은 추측으로 보충하지 말고 미확인으로 표시하라.
표 7개·그림 10개·참고문헌 9건·22개 자동 게이트 등은 프로젝트 자체 작성 규칙이며 교수님의 명시적 요구사항과 구분하라.

━━━━━━━━━━━━━━━━━━━━
2. 최신 제출본과 저장소
━━━━━━━━━━━━━━━━━━━━

최신 제출본:
- DOCX:
  C:\Users\DS\NY\deep-learning\deep-learning-final-project\report\final.docx
- PDF:
  C:\Users\DS\NY\deep-learning\deep-learning-final-project\report\final.pdf
- 본문 Markdown 원본:
  C:\Users\DS\NY\deep-learning\deep-learning-final-project\report\final_report_solar_pro4.md

GitHub:
https://github.com/KNY1029/deep-learning-final-project

브랜치:
main

인수인계 시점의 로컬 HEAD와 원격 main:
e71d042b1a0d9dd031e6d44e3cc74e869a53dc61

커밋 제목:
Correct reviewed scaffold, prediction, and docking claims and add semantic evidence checks

커밋 고정 주소:
https://github.com/KNY1029/deep-learning-final-project/tree/e71d042b1a0d9dd031e6d44e3cc74e869a53dc61

버전 식별용 SHA-256:
- final.docx:
  1a29709388ef67f5b0b6be2cb74d6f4ba510201f31dbc9435e25a298e1ad9508
- final.pdf:
  62b707728a512c9ecf88afe4bc9e6f5428f3be0ea124ef88618eb7903dc98132
- final_report_solar_pro4.md:
  3fa09e0f084cdfdb6ffd419a8b57b71d8f0169c0262e267122ee5f9c63004d97

인수인계 시점에 실제 파일에서 확인한 사항:
- PDF 19쪽
- DOCX 표 7개, 삽입 이미지 10개
- DOCX Normal 스타일 11pt
- DOCX word/media의 이미지 10개 모두 experiment/figures/의 PNG 중 하나와 바이트 단위로 일치

이는 일부 구조 확인 결과이지, 모든 본문 run의 글꼴이나 그림 내용·가독성까지 보증한다는 뜻은 아니다.

구버전 주의:
- report/final_메모본_20261221.docx는 로컬 메모 보존본이며 제출용 최신본이 아니다.
- 이 메모본은 Git에 추적되지 않는 파일로 남아 있다.
- GitHub 커밋 f1d0abc 및 그 이전의 final.docx/final.pdf는 외부 검토 수정 전 버전이다.
- 같은 final.docx라는 이름으로 덮어써 왔으므로 이름만으로 버전을 판단하지 말고 커밋·해시로 구분하라.
- docs/의 과거 체크리스트·핸드오프에는 이전 BACE 작업이나 오래된 수치가 섞여 있을 수 있다. 최신 제출본의 근거로 무조건 사용하지 마라.
- 검토 시작 시 읽기 전용으로 현재 HEAD와 변경 상태를 확인하고, 위 기준과 달라졌다면 검토한 버전을 명시하라. checkout/reset/pull 등은 하지 마라.

━━━━━━━━━━━━━━━━━━━━
3. 근거 파일 지도
━━━━━━━━━━━━━━━━━━━━

A. 전체 문맥·표적 선정

- README.md
  저장소 구성과 재현 범위 안내. 내부 주장 자체는 별도 검증 대상이다.
- experiment/target_selection.json
  질병 MONDO_0005148, PPARG, UniProt P37231, PDB 5Y2O, GCK 비교, Open Targets 점수 등.
- docs/deep-learning_step1_target_selection.md
  표적 비교·선정 과정의 설명 자료.

확인 대상:
- 본문 2절, 표 1
- PPARG와 GCK의 비교 근거
- 더 높은 점수의 KCNJ11·ABCC8을 제외한 이유
- 승인 약물·ChEMBL 활성 데이터 가용성에 관한 주장이 실제 근거를 갖추었는지
- 표적 선정의 타당성과 계산 편의성의 구분

주의:
target_selection.json도 작성자가 정리한 메타데이터다. 저장되어 있다는 이유로 원출처가 검증된 사실로 취급하지 마라.
예를 들어 disease.efo_id라는 기존 키에 MONDO 식별자가 들어 있으므로 키 이름과 식별자 체계를 구분하라.

B. 대규모 원시 입력·ADMET 결과 — 로컬 외부 경로

- D:\dee-lerning\chembl_37_id_smiles\chembl_37_id_smiles.txt
  실제 존재하는 ChEMBL 37 입력 파일.
- D:\dee-lerning\chembl_37_id_smiles\admet_results\chunks\
  실제 존재하며 CSV 분할 결과 580개를 확인했다.

이 대용량 자료는 GitHub 저장소에 포함되지 않는다.
현재 검토에서는 대규모 재처리·모델 추론을 하지 말고 필요한 파일·행·헤더만 선택적으로 확인하라.

관련 코드:
- scripts/prep_input.py
- scripts/preflight_check.py
- scripts/run_admet_parallel.py
- scripts/merge_chunks.py
- scripts/verify_outputs.py
- scripts/step3_filter_admet_scaffold.py

확인 대상:
- 입력 범위와 데이터 버전
- 실패·중복·분모 처리
- Stage 0~5의 필터 기준과 실제 집계
- 원시 라이브러리부터 결과까지의 추적 가능성

C. 선별 단계의 계산 결과

- experiment/counts.csv
  Stage별 집계와 규칙.
- experiment/failed_admet_rows.csv
  invalid_smiles 15건의 기록.
- experiment/step3_admet_passed.csv
  1,720행.
- experiment/audit.csv
  1,720행. 원시 약 290만 건 전체의 행별 감사표가 아니라, 이 단계 후보의 골격 대표 선정 기록이라는 점에 주의.
- experiment/step3_scaffold_representatives.csv
  927행.

확인 대상:
- 본문 3.2절, 표 3, 그림 1·2
- 2,897,819 → 유효 2,897,804 → 1,150,333 → 532,797 → 1,720 → 927의 흐름
- 747개 고유 골격과 대표 분자 927개의 구분
- 누적 제거율과 직전 단계 통과율의 분모
- 실패 15건과 중복 제거의 처리

공지에는 ChEMBL 2,921,148개라는 숫자가 있고 이 프로젝트는 ChEMBL 37 입력 2,897,819개를 사용한다. 차이를 자동으로 오류 또는 버전 차이라고 단정하지 말고, 사용 범위와 설명 근거를 확인하라.

D. 다중 모델 점수·Consensus

결과:
- experiment/step4_tox21_gnn_scores.csv
- experiment/step4_molformer_scores.csv
- experiment/step4_merged_927.csv
- experiment/step4_consensus_top30.csv

코드:
- scripts/step4a_tox21_gnn_pparg.py
- scripts/step4b_molformer_pparg.py
- scripts/step4c_consensus_select.py

확인 대상:
- 본문 3.1·4.1절, 표 2, 그림 3
- GCN/GAT/AttentiveFP의 NR-PPAR-gamma 출력과 MoLFormer 코사인 유사도의 의미 차이
- 백분위 산정 집합과 대조군 제외 여부
- 원시 점수 합산 여부
- 상위 30% 진입 모델 수와 정렬 기준
- 4개 모델 모두 진입 7종, 3개 이상 진입 168종, 최종 선택 30종의 관계
- 그림 3의 범례·축·점선·히트맵과 본문 설명의 일치

E. 도킹·구조·최종 ChEMBL 후보

결과:
- experiment/step5_gnina_results.csv
- experiment/step5_final_priority_candidates.csv
  파일명과 달리 30행이다. 최종 5종은 pass_docking_filter로 구분한다.
- experiment/step5_cross_docking_2xkw.csv
- experiment/docking/ligand_manifest.csv

구조 원본·전처리 결과:
- experiment/pdb/5Y2O.pdb
- experiment/pdb/2XKW.pdb
- experiment/docking/receptor_5Y2O_A.pdb
- experiment/docking/receptor_2XKW_A.pdb
- experiment/docking/autobox_ligand_8N6.pdb
- experiment/docking/autobox_ligand_2XKW_P1B.pdb
- experiment/docking/ligands/*.sdf
- experiment/docking/poses/*_docked.sdf
- experiment/docking/poses/*_2XKW_docked.sdf

코드:
- scripts/step5a_prepare_docking_inputs.py
- scripts/step5b_run_gnina_gpu.py
- scripts/step5c_cross_docking_2xkw.py

확인 대상:
- 본문 4.2·4.3절, 표 4, 그림 4~8
- 후보 30종과 대조군 2종의 집계 구분
- 후보 29종 도킹 완료, CHEMBL2373953의 임베딩 실패, 완료 후보 중 입체 충돌 10건
- Vina Affinity ≤ -6.0 kcal/mol, CNN Pose Score ≥ 0.70, CNN Affinity ≥ 6.0의 교집합
- 5Y2O와 2XKW 결과의 일치·차이와 그 해석
- 화합물별 실제 SMILES/SDF, 입체화학, 골격명, 작용기
- 재도킹 0.95 Å 값의 정의
- 잔기 접촉 거리와 결합 모드·수소결합·활성 주장 사이의 비약

최종 ChEMBL 후보로 보고된 ID:
CHEMBL5314241, CHEMBL358058, CHEMBL142221, CHEMBL184599, CHEMBL1077087

F. REINVENT 1차·2차 탐색

1차 자료:
- experiment/reinvent/seeds.smi
- experiment/reinvent/mol2mol_pparg.toml
- experiment/reinvent/mol2mol_raw_output.csv
- experiment/step6_reinvent_generated.csv — 49행
- experiment/step6_reinvent_validated_top10.csv
- experiment/step6_reinvent_evaluated_top10.csv
- experiment/step6_reinvent_failure_summary.csv

1차 코드:
- scripts/step6_run_reinvent4_mol2mol.py
- scripts/step6b_validate_reinvent_top10.py
- scripts/step6c_analyze_reinvent_admet_reasons.py

2차 자료:
- experiment/reinvent_expanded/seeds5.smi
- experiment/reinvent_expanded/mol2mol_expanded.toml
- experiment/reinvent_expanded/mol2mol_expanded_raw.csv
- experiment/step6_reinvent_expanded_all.csv — 184행
- experiment/step6_reinvent_admet_passed_docked.csv — 10행
- experiment/step6_reinvent_full_pipeline_top10.csv — 10행

2차 코드:
- scripts/step6d_reinvent_expanded_admet_gnina.py
- scripts/step6e_reinvent_full_cycle_gnn_mf.py

확인 대상:
- 본문 5절·6절, 표 5·6·7, 그림 9·10
- 1차 3종 Seed·49종 생성·상위 10종 평가와 2차 5종 Seed·184종 생성의 구분
- 1차 상위 10종의 hERG 탈락과 부모 편중
- 2차 전수 ADMET 선스크리닝 통과 60/184
- 상위 10종의 ADMET 통과·재평가 완료와 도킹 필터 통과의 구분
- 기존 927종 백분위 선별까지 생성물에 동일하게 재적용했다는 근거가 있는지
- 부모별 Vina·CNN Pose Score·CNN Affinity·QED·예측 logS의 변화
- 표 6의 6종은 대표 예시이며 QED 순위 상위 6종과 동일한 집합인지 별도 확인

현재 보고서는 재평가 완료 10/10, 동일 3중 도킹 기준 통과 5/10으로 구분한다.
통과 ID로 기록된 것은 REINVX_081, REINVX_035, REINVX_096, REINVX_173, REINVX_140이다.
이 역시 CSV에서 독립적으로 확인하라.

G. 표·그림 원본과 문서 빌드

표:
- 별도 Excel 표 원본이 있는 구조가 아니다.
- report/final_report_solar_pro4.md의 Markdown 표가 조판 입력이며, 수치 근거는 위 CSV/JSON이다.
- scripts/build_final_docx.py가 DOCX로 조판한다.

그림 생성 코드:
- scripts/step7_generate_figures.py

그림 원본:
- experiment/figures/fig1_screening_funnel.png
- experiment/figures/fig2_scaffold_diversity.png
- experiment/figures/fig3_multimodel_consensus.png
- experiment/figures/fig4_3d_docking_poses.png
- experiment/figures/fig5_gnina_docking_comparison.png
- experiment/figures/fig6_pocket_residue_contacts.png
- experiment/figures/fig7_final_structures.png
- experiment/figures/fig8_admet_safety_profile.png
- experiment/figures/fig9_reinvent_tradeoff.png
- experiment/figures/fig10_reinvent_parent_derivative.png

그림별 주된 대조:
1: counts 및 전체 workflow
2: 골격 대표·SMILES·Murcko 추출·MW/LogP
3: step4 점수·백분위·선정 집합
4: PDB·결정 리간드·도킹 SDF
5: step5 도킹·교차 도킹 수치
6: 수용체와 포즈의 잔기별 최소 중원자 거리
7: 최종 후보·대조군 구조와 지표
8: 최종 후보 QED·흡수·독성·예측 용해도
9: REINVENT 1차 실패와 2차 결과
10: 부모–유도체 구조와 지표 변화

DOCX는 ZIP으로 읽어 word/media 및 relationship XML을 조사할 수 있다.
이미지 바이트 일치뿐 아니라 삽입 순서, 캡션 연결, 크롭·축소·왜곡과 PDF에서의 가독성도 확인하라.
기존 PDF를 읽고 렌더링해서 살펴보되 DOCX를 새 PDF로 변환하거나 원본 파일을 덮어쓰지 마라.

H. 문헌 원장·작성 지침·기존 검토 기록

- experiment/references_verified.json
  참고문헌 9건의 원장.
  Open Targets, UniProt, RCSB 및 Zdrazil 2024, Swanson 2024, Li 2021, Ross 2022, McNutt 2021, Loeffler 2024를 포함한다.
- experiment/attempt_log.md
  8건의 시행착오 기록. 본문 7.1절·표 7의 근거.
- skill/screening-report/SKILL.md
  주 작성 스킬. 과제 공지와 구분해 읽어라.
- skill/scientific-writing/SKILL.md
- skill/scientific-visualization/SKILL.md
- skill/humanizer/SKILL.md
- skill/docx/SKILL.md
  동봉 보조 지침.
- scripts/step8_generate_report_solar_pro4.py
  Solar Pro 4 호출, 정밀 수리, 문서 생성 흐름.
- docs/external_review_corrections.md
  이전 외부 검토 지적과 수정 기록.
- experiment/report_semantic_evidence.json
  일부 구조·도킹 통과 수·백분위·접촉 거리를 재계산해 저장한 파생 근거.
- scripts/verify_report_semantics.py
  위 파생 근거의 계산과 알려진 잘못된 문구를 검사하는 코드.

문헌 원장과 의미 근거 JSON도 독립적인 정답은 아니다.
원 논문·공식 DB가 실제 해당 문장을 뒷받침하는지 확인하라. 저장소에 논문 전문 PDF가 모두 갖춰져 있다고 가정하지 마라.
필요한 경우 공식 DB·원 논문만 선택적으로 조회하고, 접근하지 못한 문헌은 미확인으로 남겨라.

━━━━━━━━━━━━━━━━━━━━
4. 집중 검토할 사항
━━━━━━━━━━━━━━━━━━━━

먼저 공지와 보고서 전체를 읽고 문맥을 파악한 뒤 다음을 검토하라.

- 공지의 필수 내용·배점 취지·분량·본문 글자 크기·제출 구성 누락
- 요약·본문·표·그림·결론이 동일한 대상·단계·결과를 설명하는지
- 수치의 원자료 행, 분모, 중복 제거, 실패 제외, 대조군 포함 여부
- 누적 제거율과 단계별 통과율의 혼동
- 확률·백분위·코사인 유사도·QED·logS·도킹 지표의 단위와 의미
- 선별·평가 6개 모델과 생성 1개 모델의 수 및 실제 아키텍처
- 약 290만 건 전체 추론, 중간 결과 감사, 새 보고서 작성의 범위를 혼동하지 않는지
- 코드·설정·결과에 실제로 남은 작업과 보고서의 수행 설명이 일치하는지
- 문헌의 모델 소개가 해당 표적·질환 효능이나 새 후보의 안전성까지 입증하는 것으로 확대되는지
- 작용제 활성, 비-TZD 신규성, 안전성, 결합 모드 보존, 수소결합 등에 근거보다 강한 표현이 있는지
- 오탈자, 화합물 ID, 화학 골격·입체화학·전문 용어, 저자·연도·논문 제목·DOI·PMID
- PDF의 잘림, 겹침, 과도한 공백, 표 분할·반복 헤더, 캡션과 그림 분리
- 작은 그림 안의 축·범례·잔기·구조식·수치가 제출 크기에서 읽히는지
- 원본 PNG와 DOCX 삽입 이미지의 대응, PDF에서의 실제 표시
- 이전 외부 검토에서 수정한 항목의 잔존·재발 또는 수정 과정에서 생긴 새 불일치

이전 수정 기록을 읽되 그것에만 집중하지 말고, 기록에 없는 문제도 독립적으로 찾되 억지로 오류를 만들지 마라.

━━━━━━━━━━━━━━━━━━━━
5. 알려진 한계·미확인 사항
━━━━━━━━━━━━━━━━━━━━

과학적 범위:
- 본 작업은 계산 기반 후보 선별이며 새 후보의 실제 결합·PPARG 활성·효능·안전성을 실험 검증한 것이 아니다.
- Solubility_AqSolDB는 ADMET-AI 예측 logS이며 QED는 계산 기술자다.
- Tox21 출력은 해당 모델의 예측이며 신규 분자의 실험 활성값이 아니다.
- 0.95 Å는 단방향 최근접 중원자 거리 RMS로 설명되어 있다. 일대일 원자 대응·대칭 보정 표준 RMSD와 동일시하지 마라.
- 강체 수용체 도킹·단일 포즈 접촉 분석에는 한계가 있다.
- MD, 합성 접근성 평가, 실제 합성·실험 검증은 후속 제안이며 수행 완료로 간주하지 마라.

데이터·추적성:
- 원시 ChEMBL 입력과 580개 ADMET 결과 분할 파일, 모델 가중치·Docker 이미지 등은 저장소 밖에 있다.
- 로컬 파일이 존재한다는 확인과 원래 계산 전체의 독립 재현은 다르다.
- 전체 초기 파이프라인·모델 추론을 새 환경에서 독립 재실행한 것은 아니다.
- 표적 비교 점수·임상 약물 가용성·ChEMBL 활성 데이터 규모 등의 정리 문구가 모두 원 응답·원 자료와 연결되는지는 별도 검토가 필요하다.
- 작성자가 기록한 “8건 시행착오”를 모두 원 실행 로그로 독립 입증했다고 가정하지 마라.

실패·대체 방법:
- 원시 ADMET 파싱 실패 15건.
- CHEMBL2373953의 3D 임베딩 실패 1건.
- 도킹 완료 ChEMBL 후보 중 양의 Affinity 사례 10건.
- REINVENT 1차 상위 10종의 hERG 기준 탈락.
- 기록상 기본 mol2mol_medium_similarity.prior 손상 후 PubChem 계열 prior 번들을 사용했다.
  설정 파일의 실제 경로:
  D:\dee-lerning\REINVENT4_PubChem_Prior_Bundle\pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior
  실제 사용 모델의 종류·체크포인트 출처·호환성 설명이 충분한지도 확인 대상이다. 검토를 위해 모델을 로드하거나 실행하지 마라.
- Solar Pro 4가 빈 본문을 반환한 사례가 있었고, 현재 생성기에 빈 응답·불완전 원고의 덮어쓰기 방어가 추가되어 있다.
- 수정 과정에서는 Solar가 전체 원고를 수리한 뒤 일부 문구는 Solar가 생성한 JSON 치환 패치로 반영했다. 이것이 교수님의 작성 방식 요구에 부합하는지 코드·기록을 근거로 평가하라.

현재 관찰한 환경과 실행 당시 환경:
- 인수인계 시점 활성 Python:
  C:\Users\DS\miniforge3\python.exe
- 관찰 버전:
  Windows 11, Python 3.14.7
  RDKit 2026.3.6, pandas 3.0.6, NumPy 2.5.3
  python-docx 1.2.0, PyMuPDF 1.28.2
- 활성 Python에는 torch 배포가 확인되지 않았다.
- 별도 conda 환경 디렉터리 admet-ai, dgl-bace, reinvent4는 존재한다.
- 코드에는 별도 conda Python 경로, GNINA Docker v1.3.3, GPU 사용 설정이 있다.
- 위 활성 Python 버전을 과거 모델 계산 당시 환경의 버전으로 간주하지 마라. 과거 환경의 전체 버전·체크포인트·이미지 digest를 이번 인수인계에서 독립 확인하지 않았다.
- 문서 출력에는 Microsoft Word COM, 3D 그림에는 py3Dmol과 헤드리스 브라우저가 사용된다. 다른 기기의 폰트·Word·브라우저·패키지 차이로 조판·그림이 달라질 수 있다.

자동 검사 범위와 한계:
- 작성 세션의 최종 기록은 22/22 통과, 보고서 수치 194개 대조에서 불일치 0건, DOI/PMID 식별자 11개 확인이다.
- 이번 인수인계 준비에서는 전체 자동 검사를 다시 실행하지 않았다.
- 수치 검사는 숫자가 근거 파일에 존재하거나 파생 가능한지 확인하지만, 항상 올바른 분자·문장·집계 범위에 귀속되는지 보증하지 못한다.
- 문헌 검사는 주로 식별자와 원장 대비 일부 서지정보를 확인한다. 개별 인용 문장이 논문으로 뒷받침되는지, 모든 저자 정보가 정확한지는 별도 검토가 필요하다.
- verify_citations.py는 네트워크 실패 시 원장 기반 대체 확인을 할 수 있다. 통과를 항상 온라인 실재성 재확인으로 해석하지 마라.
- 의미 검사는 알려진 오류 문구와 일부 재계산 항목을 잡지만 자연어 의미 전체를 검증하는 것은 아니다.
- 문단 동기화 검사는 Markdown과 DOCX의 모든 의미·시각적 동일성을 보증하지 않는다.
- 자동 검사만으로 PDF 잘림·겹침·가독성·화학 구조 명명·과학적 해석의 정확성이 보증되지 않는다.

━━━━━━━━━━━━━━━━━━━━
6. 검토 중 실행 제한
━━━━━━━━━━━━━━━━━━━━

- 읽기 전용으로 조사하라.
- 의심되는 항목에 한해 CSV/JSON/SMILES/SDF/XML의 필요한 부분을 읽거나 메모리에서 작은 계산을 수행하는 것은 허용한다.
- 모델 추론, 도킹, REINVENT 생성, 그림 재생성, Solar 호출, DOCX/PDF 재빌드는 하지 마라.
- 파일 수정·저장소 변경·커밋·푸시·의존성 설치는 하지 마라.
- README와 SKILL에 적힌 “재현 실행” 절차를 그대로 실행하지 마라. 이 세션의 검토 전용 지시가 우선한다.
- scripts/audit_report_quality.py는 PDF가 오래되었다고 판단하면 PDF를 생성하는 부수 효과가 있으므로 실행하지 마라.
- scripts/build_final_docx.py, step7_generate_figures.py, step8_generate_report_solar_pro4.py 및 모델 실행 step 스크립트를 실행하지 마라.
- verify_report_semantics.py의 --write-evidence 옵션도 사용하지 마라.
- 전체 자동 검사를 반복하지 말고 검사 코드 자체를 읽거나 필요한 소규모 확인만 하라.
- 파일·원문·원자료에 접근하지 못하면 그 한계를 명시하고, 확인하지 않은 내용을 확인했다고 쓰지 마라.
- 검토 중 사용자에게 수정 승인을 요청하거나 작업을 고치기 시작하지 말고 검토 보고만 반환하라.

━━━━━━━━━━━━━━━━━━━━
7. 원하는 검토 결과 형식
━━━━━━━━━━━━━━━━━━━━

한국어로 작성하고 심각도 순으로 제시하라.

먼저:
- 실제 검토한 커밋·파일
- 실제 읽은 범위와 접근하지 못한 자료
- 제출 전에 반드시 고쳐야 할 문제가 확인되었는지에 대한 짧은 판단

문제마다 다음 정보를 포함하라:
1) 심각도
2) 분류: 확인된 오류 / 근거 부족 / 추정·추가 확인 필요 / 선택적 개선
3) 위치: PDF 쪽수, 절·표·그림, DOCX 문단 또는 코드·자료 위치
4) 문제 문구: 짧은 정확한 인용
5) 대조 근거: 정확한 파일·행·화합물 ID·컬럼·식 또는 원 문헌 위치
6) 영향: 어떤 해석·결과·평가 요건에 영향을 주는지
7) 최소 수정안: 필요한 최소 범위의 수정 제안만 제시

이어:
- 과제 요구사항 충족·미확인 사항 표
- 확인하지 못한 항목과 이유
- 필요하다면 작성 세션에서 추가 확인해야 할 질문

같은 원인의 반복 문구는 한 문제로 묶고 관련 위치를 나열하라.
단순 취향을 사실 오류로 분류하지 마라.
이전 검토자의 결론을 복사하거나 자동 검사 통과를 제출 적합성의 충분조건으로 삼지 마라.

이번 세션에서는 검토 결과만 제출한다.
사용자가 그 결과를 원래 작성 세션에 가져와 타당한 항목만 수정할 예정이다.
