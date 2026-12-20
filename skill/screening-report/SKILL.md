---
name: screening-report
description: AI딥러닝 기초 기말 프로젝트(제2형 당뇨병 PPARG 가상 스크리닝)의 결과 검증 및 최종 보고서(report/final.docx, report/final.pdf) 재현 생성에 사용한다.
recommended_model: solar-pro4
reasoning_effort: low
context_window: max
---

# AI딥러닝 기초 기말 프로젝트 보고서 작성 Skill (Solar Pro 4 재현용)

## 1. 목적 및 재현성 원칙 (Blind-Draft & Solar Authorship)
- 저장소 루트 기준으로 작업하며, **Solar Pro 4 (`recommended_model: solar-pro4`, `reasoning_effort: low`, `context_window: max`)**가 로컬 `experiment/` 실측 파일만을 근거로 최종 보고서(`report/final.docx`, `report/final.pdf`)를 재현 생성한다.
- **Solar 모델 스펙과 실행 설정을 구분한다**: 2026-12-20 기준 [Upstage 공식 모델 문서](https://console.upstage.ai/docs/models/solar-pro-4), [Solar Mini 4.5 문서](https://console.upstage.ai/docs/models/solar-mini-4-5), [reasoning 가이드](https://console.upstage.ai/docs/capabilities/generate/reasoning)에 따르면 두 모델의 API 상한은 입력 컨텍스트 512K·출력 128K이며 `low`, `medium`, `high`, `xhigh`, `max`를 지원한다. `none`/`minimal`은 reasoning을 끈다. Upstage API는 `reasoning_tokens`와 본문 `content_tokens`를 출력 예산(`max_tokens`) 안에서 함께 소모하므로, 시각 중심 한국어 학술 보고서(표 7개·시각화 그림 10개·참고문헌 9건) 생성 시 중간 잘림을 방지하고 18개 품질 게이트를 안정적으로 통과하도록 본 프로젝트는 **Pro 4 + `reasoning_effort: low` (`max_tokens >= 32768`)**을 권장 설정으로 고정한다. Mini 4.5는 비교 모델이며 본 프로젝트 생성 설정으로 사용하지 않는다. 실제 실행의 선택 모델·effort·컨텍스트 한도/사용량은 OpenCode/Omx 실행 화면 또는 API 응답 메타데이터로 별도 확인해 기록한다. 이 저장소의 `opencode.json`은 스킬 경로만 설정하며 모델이나 reasoning을 강제하지 않는다.
- **Blind-Draft 원칙**: Omx 재현 테스트 시 기존 `report/final.docx`나 `report/final_report_master.md`의 저장된 문장을 그대로 복사·재실행하지 말고, **원본 `experiment/` CSV/JSON에서 직접 새 문장을 작성해 보고서와 DOCX 빌드 코드를 재현**한다. 재현 전 기존 제출본은 출력 경로 밖에 읽기 전용으로 보존해 두고, 생성 후 차이점을 비교한다.
- `scripts/verify_pipeline_all.py`는 저장된 중간 CSV를 입력으로 선택된 집계·필터 결과가 일치하는지 보는 **정합성 감사**다. 원본 ChEMBL에서 모델 추론·도킹을 다시 수행하지 않으므로 이 스크립트의 통과를 전체 파이프라인 재현으로 간주하지 않는다. Omx 재현은 제출본과 분리된 출력 경로에서 새 세션으로 보고서를 독립 생성한 다음, 생성이 끝난 뒤에만 제출본과 비교한다.
- 재현성 평가의 목적은 문장 단위 암기가 아니라 **프로젝트 범위, 핵심 분석 흐름, 선별 후보 결론, 증거 기반 한계 해석 및 비슷한 분량·깊이**의 재현이다.
- 보고서 본문을 사람이 직접 수정하지 않고, 문체·분량·구성이 부족하면 이 `SKILL.md` 또는 빌드 스크립트를 수정한 뒤 새 세션에서 재생성한다.
- `docs/` 요약 문서와 `experiment/` 원본 CSV/JSON이 충돌하면 **항상 `experiment/` 원자료를 최우선**으로 삼고 불일치를 보고한 뒤 중단한다.

## 2. 필수 입력 파일 확인 및 사전 검산 (누락·불일치 시 즉시 중단)
보고서 작성 전 아래 실측 파일의 존재와 수치 정합성을 먼저 검증한다. 누락되거나 숫자가 불일치하면 보고서를 생성하지 말고 원인 파일명을 반환한다.
- `experiment/target_selection.json`: 질병(`MONDO_0005148`), 타겟(`PPARG`, `P37231`), 비교 후보(`GCK`), 주 PDB(`5Y2O`) 메타데이터 및 공식 URL
- `experiment/counts.csv`: Stage 0~7 단계별 후보 수 및 필터 규칙
- `experiment/audit.csv`: `selected_representative == True` 행 수를 집계해 `counts.csv`의 Stage 5 수와 일치하는지 확인
- `experiment/failed_admet_rows.csv`: ADMET-AI 실패 행 수를 집계해 `Stage 0 == Stage 1 + 실패 행 수` 일치 확인
- `experiment/step5_gnina_results.csv`: 양성 대조군(`is_control == True`) 및 후보 30종의 도킹 성공·실패 건수, 입체 충돌(`Aff > 0`) 건수, 실패 ID 확인
- `experiment/step5_final_priority_candidates.csv`: 엄격 도킹 필터(`pass_docking_filter == True`) 통과 최종 우선 검토 후보 추출
- `experiment/step5_cross_docking_2xkw.csv`: 두 번째 Human WT 구조(`PDB 2XKW`) 교차 도킹 결과
- `experiment/step6_reinvent_evaluated_top10.csv` 및 `experiment/step6_reinvent_failure_summary.csv`: REINVENT4 1차 탐색 상위 10종 평가 및 항목별 ADMET 탈락 집계
- `experiment/step6_reinvent_expanded_all.csv` 및 `experiment/step6_reinvent_full_pipeline_top10.csv`: REINVENT4 2차 5종 Seed 확장 전체 생성 수, 엄격 ADMET 7종 통과 수 및 상위 10종의 풀 파이프라인 순환 검증(ADMET + Tox21 GNN 3종 + `MoLFormer-XL` + GNINA 도킹) 결과
- `experiment/references_verified.json`: 검증된 9개 공식 DB·원 논문 서지정보(저자·연도·저널·URL을 임의로 지어내지 말고 반드시 이 파일에서 그대로 인용)
- 시각화 이미지 **10종** (`experiment/figures/`, 3D 포켓 도킹 포즈·Bemis–Murcko 골격 강조·포켓 잔기 접촉 행렬 포함):
  1. `fig1_screening_funnel.png` — `(a)` 4종 아키텍처 7개 모델 워크플로 모식도 + `(b)` 단계별 후보 축소 funnel
  2. `fig2_scaffold_diversity.png` — `(a)` Stage 4–5 분자량·LogP 화학 공간 분포 + `(b)` 최종 후보의 청록색 Bemis–Murcko 골격 강조 및 추출 골격 비교
  3. `fig3_multimodel_consensus.png` — `(a)` 927종 다중 모델 백분위 산점도 + `(b)` 모델별 백분위 순위 히트맵
  4. `fig4_3d_docking_poses.png` — `py3Dmol` 렌더링 `PDB 5Y2O` 3D 결합 포즈 4패널(`(a)` 결정 `8N6` 대 재도킹 `Pioglitazone` `RMS 0.98 Å`, `(b)` `CHEMBL358058`/`CHEMBL142221` 거울상 쌍 포즈, `(c)` `CHEMBL5314241`, `(d)` 부모 `CHEMBL358058` 대 `REINVX_096` 중첩)
  5. `fig5_gnina_docking_comparison.png` — `(a)` `5Y2O` 대 `2XKW` 교차 도킹 비교 + `(b)` `5Y2O` 3D CNN Affinity·Pose Score 비교
  6. `fig6_pocket_residue_contacts.png` — `PDB 5Y2O` 결합 포켓 핵심 아미노산 19개 잔기별 최소 중원자 접촉 거리 행렬(`Å`)
  7. `fig7_final_structures.png` — 대조군 + 최종 5종 + `REINVENT4` 대표 유도체 2D 화학 구조 카드 그리드
  8. `fig8_admet_safety_profile.png` — `(a)` 최종 5종의 7개 ADMET 프로파일 + `(b)` 수용해도(`logS`) 대 `hERG` 안전 마진 분포
  9. `fig9_reinvent_tradeoff.png` — `(a)` `REINVENT4` 1차 항목별 탈락 분포 대 2차 통과율 + `(b)` 도킹 친화도 대 `hERG` 트레이드오프
  10. `fig10_reinvent_parent_derivative.png` — `(a)` 부모-유도체(`CHEMBL358058`→`REINVX_096`, `CHEMBL184599`→`REINVX_140`) 구조 변환 비교 + `(b)` 풀 파이프라인 지표 변화량(`Δ`)

## 2.1. 과학적 사실 엄밀성 가드레일 (Gate 16–18 강제 검증 — 절대 위반 금지)
1. **REINVENT4 1차·2차 실행 엄격 분리 및 생성 메커니즘 정확 기재**:
   - **1차 탐색**(`step6_reinvent_generated.csv`, `step6_reinvent_evaluated_top10.csv`): 3종 Seed(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`)로 `49`종을 생성한 뒤 QED 기준 상위 10종(모두 부모 `hERG 0.183` 경계였던 `CHEMBL5314241` 파생)을 사후 평가한 결과 **`0/10` 전원 `hERG > 0.2` 탈락**(도킹 범위 `-7.58 ~ +15.25 kcal/mol`, `REINV_044` 입체 충돌 1건 포함).
   - **2차 확장**(`step6_reinvent_expanded_all.csv`, `step6_reinvent_full_pipeline_top10.csv`): 생성 모델 내부에 RL 최적화를 추가한 것이 아니라, **5종 전체 Seed(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`)로 Mol2Mol 유사도 샘플링을 `184`종으로 확장한 뒤 184종 전체에 ADMET-AI 사후 전수 스크리닝을 선적용해 `60/184`(`32.6%`)을 확보**하고 상위 10종을 풀 파이프라인 순환 검증한 절차다. **표 6**에는 반드시 `REINVX_096`, `REINVX_173`, `REINVX_140`을 포함한 대표 6종을 기재한다.
2. **Consensus 규칙·도킹 실패 원인·3중 도킹 필터 정확 기재**:
   - **Consensus 규칙**: 927종 내 각 모델 점수를 백분위(`0~1`, 높을수록 우수, 상위 30% = `pct_rank >= 0.70`)로 환산하고, `models_in_top30pct`(4개 모두 상위 30% 진입 `7`종, 3개 이상 `168`종) → `min_pct_rank` → `median_pct_rank` 내림차순으로 정렬해 상위 `30`종을 선별했다(30종 모두가 4개 모델 전부 상위 30%인 것이 아님).
   - **도킹 실패 및 3중 필터**: `CHEMBL2373953`은 GNINA 포즈 탐색 실패가 아니라 도킹 전 **RDKit 3D 컨포머 임베딩 실패(`embed_failed`)**다. 최종 5종 선별(`pass_docking_filter`)은 `Vina Aff <= -6.0`(13종), `CNNscore >= 0.70`(11종), **`CNNaff >= 6.0`(5종)**의 3중 조건을 모두 충족하는 기준이다.
3. **도킹 지표 구분**: `REINVX_096`과 `REINVX_173`은 부모 `CHEMBL358058`(`Aff -7.77`) 대비 **`Vina Affinity`는 소폭 약화**(`-7.66`, `-7.40`)되었으나 **`CNNscore`와 `CNNaff`가 향상**되었음을 지표별로 정확히 구분한다. (세 도킹 지표가 모두 개선된 것은 `REINVX_140` vs 부모 `CHEMBL184599`.)
4. **모델 출력 의미 및 화학 골격 정확 표기**: `Tox21 GNN 3종`은 `NR-PPAR-gamma` 활성 확률, `IBM MoLFormer-XL`은 대조 약물(`Pioglitazone`, `Rosiglitazone`)과의 **임베딩 코사인 유사도**이다. `CHEMBL184599`는 시아노피라졸린(cyanopyrazoline)-하이드록시아다만탄 골격이며 이미다졸린(imidazoline)으로 오기하지 않는다.
5. **Open Targets 점수 정확한 해석**: `0.861`/`0.868`은 여러 근거 유형을 통합한 **종합 연관 점수(overall association score)**이며, "높은 유전적 근거"나 "신뢰도 점수"로 해석하지 않는다.
6. **입체이성질체 표기**: `CHEMBL358058`/`CHEMBL142221`에 실험적 근거 없는 광학회전 표기 `(+)`/`(-)`를 붙이지 않고 거울상 입체이성질체 쌍으로 서술하며, `PDB 2XKW` 교차 도킹 결과를 반드시 포함한다.
7. **참고문헌 검증**: `7. 참고문헌`의 9개 항목은 반드시 `experiment/references_verified.json`의 원 논문 저자(`Zdrazil`, `Swanson`, `Li`, `Ross`, `McNutt`, `Loeffler`)와 출처를 정확히 사용한다.

## 3. 용어·금지 표현 및 학술 서술 규칙 (Humanizer & Evidence Discipline)
- **금지 표현 (절대 사용 금지)**:
  - 과장·광고성 수식어(`100%`, `완벽한`, `순수한`, `입증된`, `확정된`, `역대급`, `성공적으로`, `대폭`)
  - 수업·과제 메타 발언(`수업 예시 제외`, `과제 배점에 따라`, `수업자료에서 가져옴`, `제출 규격상`)
  - 본문 문단 내부의 기계적 화살표(`->`, `→`) 남발, 방어적 부정문 및 `"A가 아니라 B다(not-X-but-Y)"` 반복
  - 1~5절 본문에 과거 초안 수정 흔적을 불쑥 흘리는 표현 *(반복 오류·개선 이력은 6.1절 표 7에 일괄 정리)*
  - 본문 텍스트 및 표 셀 내부의 로컬 파일 경로·내부 CSV 파일명 직접 노출
- **해석 및 수치 표기 고정**:
  - 후보 수 천 단위 쉼표 정수, `Vina Aff` 소수점 2자리, `CNN Score` 4자리, `CNN Aff` 3자리, `QED/DILI/hERG/AMES/ClinTox/MoLFormer` 3자리.
  - 단위가 다른 raw score를 절대 임의 합산하지 않으며, 모든 최종 후보는 **"모델 예측 기준 우선 검토 후보"**로 표기한다.
  - 후보별 해설 시 장점(도킹·ADMET 우수성)과 개별 한계·주의점(수용해도, `hERG` 경계, 입체중심 합성 난이도 등)을 반드시 나란히 서술한다.
- **시각 중심 간결 서술 원칙 & 시각–문단 리듬 (`Visual-First Concise Prose: Brief framing -> Figure/Table -> Key insight & limits`)**:
  - **줄글 비중 최소화**: 표와 10종의 다중 패널 그림이 이미 보여 주는 수치를 줄글로 길게 반복 나열하지 않는다. 각 문단은 **2~4문장 이내**로 핵심 해석·원인·한계만 밀도 있게 서술하여, 시각 자료가 보고서의 중심이 되도록 구성한다.
  - 모든 그림과 표 앞에 1~2문장으로 비교 목적을 안내하고, 바로 뒤에 핵심 패턴과 한계를 간결하게 짚는다.
  - **연속으로 그림 2개를 연결 문단 없이 붙이지 않는다.**
  - 모든 절/소절 제목은 간결한 명사구로 쓰고 소절 번호 뒤에 마침표를 통일한다(`2.1.`, `2.2.`, `3.1.`, `3.2.`, `4.1.`, `4.2.`, `4.3.`, `5.1.`, `5.2.`, `6.1.`, `6.2.`).
  - 본문 핵심 주장에 참고문헌 번호(`[1]`–`[9]`)를 1:1로 인용하며, 7절 참고문헌에는 본문에서 실제로 인용한 출처만 기재한다.

## 4. Word 타이포그래피 & 디자인 규격 (학술지 Booktabs 표준)
- **페이지 & 폰트**: 여백 `0.65"`, 목차 생략, 본문 **맑은 고딕 `11pt` 고정** (`line_spacing 1.12`, `keep_together=True`), 참고문헌 포함 **20쪽 이하**(권장 14~18쪽, 그림 10종 + 표 7종 포함). 불필요한 장문 줄글을 줄이고 시각 자료와 간결한 핵심 해석 위주로 배치한다.
- **제목 & 푸터**: 문서 제목(`15.5pt` 볼드 `#1A1A1A`) 및 부제(`9.8pt` 이탤릭 `#2D3748`)는 가운데 정렬; H1(`13.5pt` 볼드 `#1A1A1A`) 하단 은은한 회색 밑줄(`#D1D5DB`); H2(`10.8pt` 볼드 `#2D3748`); 하단 중앙 쪽번호 푸터(`8.2pt` `#4B5563`, `| Page <PAGE>`).
- **엄격한 볼드 배치 규칙 (Strict Bold-Placement — `audit_report_quality.py` 강제 검증)**:
  - **볼드 허용 위치**: 문서 제목, H1/H2 제목, 표 제목(`표 N.`), 표 헤더 행, **표 0번 열(첫 열)만**, 그리고 후보/한계 카드의 **짧은 리드인 구절만**.
  - **볼드 금지 위치**: 일반 서술 문단 내부, 카드 본문(카드 전체 볼드 금지), 그림 캡션(`8.8pt Italic, bold = False`), 표 본문 `1..n`열, 참고문헌.
- **Booktabs 3선 표**: 세로선 없음, 상·하단 `#9CA3AF` 가로선, 헤더만 `#E8EAED` + `#1A1A1A` 볼드, 본문 `#FFFFFF`, 셀 폰트 **`8.5pt`**, 명시적 셀 패딩(`w:tcMar`), `w:tblHeader`, `w:cantSplit`, 열 수 **≤ 6개**, 대표 10행 이하, 표 제목(`표 N. ...`, `9.2pt` 볼드 `#2D3748`, `keep_with_next=True`)은 반드시 표 **위**에 배치.
- **요약·부분집합 표의 출처**: 표 제목 또는 캡션 끝에 사용한 저장소 기준 전체 상대 경로를 적는다(예: `출처: experiment/step5_cross_docking_2xkw.csv, experiment/step5_final_priority_candidates.csv`). `experiment/`처럼 폴더만 적거나 표 안의 숫자만으로 출처를 대체하지 않는다. 표 1처럼 공개 데이터베이스에서 직접 비교한 자료는 공식 DB·논문 출처를 표 제목에 적고 본문 참고문헌과 연결한다.
- **시각화**: **10종 그림**(`Okabe-Ito`, `despine`, `py3Dmol` 3D 도킹 포즈, RDKit 골격 하이라이트, 300 DPI) 모두 누락 없이 너비 `6.40"~6.65"` 가운데 정렬 + 하단 `8.8pt` 비볼드 이탤릭 캡션(`#4B5563`, 다중 패널 그림 `그림 1, 2, 3, 4, 5, 8, 9, 10`은 캡션에 `(a)`/`(b)` 명시).

## 5. 절·문단별 구성 청사진 (Section-by-Section Visual-First Blueprint)
1. **1. 요약 (Executive Summary)**: 2문단 이내로 대상 질환–표적–PDB, 다단계 축소·교차 도킹·REINVENT4 1·2차 핵심 결론 및 모델 예측 경계 요약.
2. **2. 질병, 표적 단백질 및 3D 구조 선정 근거**: `2.1.` Open Targets 기반 `GCK` 대 `PPARG` 비교(**표 1**) 및 ADMET 개선 명분; `2.2.` `PDB 5Y2O` 주 구조와 `PDB 2XKW` 교차 구조 선정 근거 및 강체 한계.
3. **3. Virtual Screening 파이프라인 및 모델 선정 근거**: `3.1.` 계산 자원 제약과 4종 아키텍처 7개 모델 사양(**표 2**) + **그림 1**(워크플로 모식도 및 funnel), raw score 비합산 원칙; `3.2.` 단계별 후보 수·실패 기록(**표 3**) + **그림 2**(화학 공간 및 청록색 Bemis–Murcko 골격 추출 비교).
4. **4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과**: `4.1.` 927개 골격 대표 백분위 Consensus 규칙 + **그림 3**(산점도 및 모델별 백분위 히트맵); `4.2.` 양성 대조군 재도킹(`RMS 0.98 Å`), **그림 4**(`py3Dmol` 3D 포켓 도킹 포즈 4패널) + `5Y2O`/`2XKW` 도킹 비교(**표 4**) + **그림 5**(교차 도킹 및 3D CNN 점수) + **그림 6**(`5Y2O` 포켓 아미노산 잔기 접촉 거리 행렬: TZD 대조군의 `SER289/HIS323/TYR473` 극성 네트워크 대비 신규 후보들의 `CYS285/ILE341/LEU330/GLU259/SER342` 소수성·부분작용제형 포켓 점유 비교); `4.3.` **그림 7**(2D 구조 카드) + 최종 5종 후보별 핵심 불릿 카드(각 2~3문장으로 간결화) + **그림 8**(7종 ADMET 및 수용해도 대 `hERG` 안전 마진).
5. **5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과**: `5.1.` 1차 `hERG` 탈락 원인 진단 및 2차 5종 Seed 확장 대비(**표 5**) + **그림 9**(항목별 탈락 수 및 친화도-`hERG` 트레이드오프); `5.2.` 2차 ADMET 통과 상위 6종 풀 파이프라인 순환 검증(**표 6**) + **그림 10**(부모-유도체 구조 변환 및 지표별 `Δ` 변화량).
6. **6. 반복 개선 이력, 한계점 및 향후 연구 방향**: `6.1.` 오류·한계 해결 이력(**표 7**); `6.2.` 예측치 경계, 데이터 불균형·강체 도킹 한계, MD·SA score·실험 검증 계획(핵심 불릿 카드).
7. **7. 참고문헌 (References)**: 본문에서 `[1]`–`[9]`로 인용된 9개 공식 DB·논문 출처 번호 목록.

## 6. 다단계 검증·복구 루프 (Mandatory Review-Fix-Reverify Loop — 초안에서 종료 금지)
1. **Round 1 — 18-Point 자동 품질·과학 팩트 게이트 (`python scripts/audit_report_quality.py`)**:
   - `SUMMARY: 18/18 PASSED, 0 FAILED` (exit code `0`)가 나올 때까지 실패한 게이트(폰트 `11pt`, 금지 표현, 볼드 배치, Booktabs 표, `(a)/(b)` 캡션, 연속 그림 0건, 동적 CSV 수치 교차 검산, PDF `≤ 20쪽`, Gate 16–18 과학 팩트·도킹 지표 구분·검증 참고문헌 9건)를 수정하고 재생성한다. 이 검사는 읽기 전용으로 동작하며 실험 CSV나 제출 PDF를 덮어쓰지 않는다.
2. **Round 2 — 토큰 효율적 레이아웃 확인**:
   - Gate 15는 기존 PDF의 쪽수만 읽는다. 표나 페이지 흐름에 문제가 의심되면 생성된 PDF의 해당 페이지를 렌더링해 확인한다. 자동 점검은 제출 파일을 덮어쓰지 않는다.
3. **Round 3 — 심사자 자가 점검 (Hostile Reviewer Pass)**:
   - 모든 그림·표 앞뒤로 `도입 → 시각자료 → 해석·한계` 리듬이 지켜졌는지, 후보별 장점과 주의점이 나란히 제시되었는지, 모든 주장이 모델 예측 경계 안에 머무는지 최종 점검한 뒤 완료한다.
4. **오류 복구 및 표 파싱 대안 (Recovery Route)**:
   - 스크립트·파싱 오류 시 임의 수치 대체나 게이트 우회를 금지하며, 원인 단계를 수리 후 Round 1부터 재검증한다. 외부 문서 표를 읽어야 할 경우 `python-docx`로 먼저 읽고, 행·열 손실이 발생하면 `Unstructured`(`partition_docx`/`partition_pdf`)를 대안으로 사용한다.
