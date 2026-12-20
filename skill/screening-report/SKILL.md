---
name: screening-report
description: AI딥러닝 기초 기말 프로젝트(제2형 당뇨병 PPARG 다단계 가상 스크리닝 및 화학 공간 확장)의 실험 산출물 감사, 엄격한 출처·용어·수치 정합성 검증, 그리고 20쪽 이하의 한국어 제출 보고서(report/final.docx, report/final.pdf) 및 Solar Pro 4 독립 재현 보고서 생성에 사용한다.
recommended_model: solar-pro4
reasoning_effort: low
context_window: max
---

# 목적 및 핵심 재현성 원칙 (Purpose & Core Reproducibility Principle)
이 스킬은 AI 에이전트가 저장소의 실험 산출물(`experiment/*.csv`, `experiment/*.json`, `experiment/docking/`, `experiment/figures/`)과 반복 개선 기록(`experiment/attempt_log.md`)을 독립적으로 감사한 뒤, 명확하고 근거 추적 가능한 한국어 학술 보고서(`report/final.docx`, `report/final.pdf`)를 처음부터 새로 합성하도록 지시한다.

- **평가 프로토콜 (Omx Reproducibility Protocol)**: 채점 시 Omx는 이 GitHub 저장소의 `skill/`과 `experiment/`만을 이용해 지정된 보고서 작성 모델에게 새 보고서를 생성하도록 요청한다. YAML에 명시된 `recommended_model: solar-pro4`, `reasoning_effort: low`, `context_window: max`를 그대로 따르며, 설정이 생략된 환경에서는 `solar-pro4` 최대 컨텍스트를 사용한다. 채점 전 새로 생성된 보고서와 기존 제출본의 실질적 차이(절 구성, 선별 후보 결론, 핵심 수치·근거, 표·그림 구성, 한계 해석 및 대략적 분량)를 비교 요약하되, 문장 단위의 글자 일치율로 채점하지 않는다.
- **모델 스펙과 실행 설정의 엄격 구분**: 2026-12-20 기준 [Upstage Solar Pro 4 공식 문서](https://console.upstage.ai/docs/models/solar-pro-4), [Solar Mini 4.5 문서](https://console.upstage.ai/docs/models/solar-mini-4-5), [Reasoning 가이드](https://console.upstage.ai/docs/capabilities/generate/reasoning)에 따르면 두 모델의 API 상한은 입력 컨텍스트 512K·출력 128K이며 `low`, `medium`, `high`, `xhigh`, `max`를 지원한다(`none`/`minimal`은 reasoning 비활성화). Upstage API는 `reasoning_tokens`와 본문 `content_tokens`를 출력 예산(`max_tokens`) 안에서 합산 소모하므로, 표 7개·그림 10개·참고문헌 9건을 포함한 학술 보고서 생성 시 추론 토큰 과소비에 따른 본문 잘림을 막고 22개 품질 게이트를 안정적으로 통과하도록 **`solar-pro4` + `reasoning_effort: low` (`max_tokens >= 32768`)**를 본 프로젝트의 표준 실행 설정으로 고정한다(Mini 4.5는 비교 대상 모델이며 본 프로젝트 생성에 사용하지 않음). 저장소 루트의 `opencode.json`은 스킬 탐색 경로(`./skill`)만 지정하므로 실제 실행 시 선택된 모델·추론 강도·토큰 사용량은 CLI 또는 API 응답 메타데이터로 확인해 기록한다.
- **독창적 문장으로 전체 분석 구조와 결론 재현 (Blind-Draft Principle)**: 재현 실행 시 기존 `report/final.docx`, `report/final_report_solar_pro4.md`의 저장된 문장은 물론 **이 `SKILL.md` 안의 안내 문장도 그대로 복사하지 말고**(재현 전 기존 제출본은 출력 경로 밖에 읽기 전용으로 보존), **`experiment/` 원자료에서 직접 새로운 한국어 학술 문장을 작성**한다. 동시에 필수 절 계층(`1.` ~ `7. 참고문헌 (References)` 및 `2.1.` ~ `6.2.`), 7개 Booktabs 표 스키마(5.1절), 10개 고해상도 그림과 `(a)`/`(b)` 캡션(5.2절), 번호 매긴 참고문헌 `1.`–`9.`(DOI·PMID 포함)를 엄격히 보존하며, 제출본 기준 **20쪽 이하**(본문 `11.0pt` 고정, 실측 기준 약 16~18쪽)를 유지한다.
- **아키텍처·모델 수 불변량 및 공식 모델 출처 (Model-Count Invariant & Official Repositories)**: 보고서 제목·요약·3절·표 2 전반에서 항상 **`4종 아키텍처 7개 모델`**로 일관되게 지칭하며, 각 모델의 실제 아키텍처를 오기하지 않는다:
  1. `ADMET-AI` (`Chemprop` 방향성 메시지 전달 신경망 `D-MPNN` + RDKit 기술자 결합 `MLP`; 절대 그래디언트 부스팅으로 오기 금지) — `https://github.com/swansonk14/admet_ai`
  2. `Tox21 GNN 3종` (`GCN`, `GAT`, `AttentiveFP` 그래프 신경망, `NR-PPAR-gamma` 활성 확률) — `https://github.com/awslabs/dgl-lifesci`
  3. `IBM MoLFormer-XL` (화학 언어 트랜스포머, 768차원 임베딩 대조군 코사인 유사도) — `https://huggingface.co/ibm/MoLFormer-XL-both-10pct`
  4. `GNINA v1.3.3` (3D CNN 구조 기반 도킹) — `https://github.com/gnina/gnina` 및 `REINVENT4 Mol2Mol` (시퀀스 기반 생성 사전학습 모델; `VAE` 아님) — `https://github.com/MolecularAI/REINVENT4`
- **수치·식별자·인용 날조 절대 금지**: 모든 후보 수, 화학 식별자(`CHEMBL...`, `REINVX_...`), 도킹 점수, ADMET 확률, 잔기 번호, DOI, `PMID:`는 반드시 `experiment/*.csv`, `experiment/*.json`, `experiment/docking/`에서 직접 읽어야 하며 기억에 의존해 추측하지 않는다.
- **중간 산출물 정합성 감사와 전체 파이프라인 실행의 구분**: `scripts/verify_pipeline_all.py`는 저장된 중간 CSV들의 행 수·집계·필터 재계산 일치를 확인하는 읽기 전용 정합성 감사이며, 290만 개 ChEMBL 원시 데이터 추론이나 GPU 도킹을 다시 실행하지 않는다. 반면 `scripts/step7_generate_figures.py`는 저장된 `experiment/` 산출물로부터 10종의 300-DPI 그림을 결정론적으로 재생성한다.
- **수동 편집 금지 & 표적 수정 모드 (Never Hand-Edit DOCX & Targeted Revision Mode)**: `report/final.docx`를 사람이 직접 열어 수동 편집하지 않는다. 문체·레이아웃·쪽수·해석 수정이 필요하면 이 `SKILL.md` 또는 생성/빌드 스크립트를 고친 뒤 재생성한다. 사용자가 기존 보고서의 특정 항목만 부분 수정하라고 요청한 경우에는 현재 산출물을 기준선으로 삼아 승인된 항목만 정밀 수정(Text-Only 치환 패턴 활용)하고 나머지 검증된 구성과 서식을 보존한다.
- **원자료–문장 역추적 감사 (Source-to-Sentence Audit)**: 숫자를 고치거나 문단을 축약할 때마다 해당 수치가 나온 CSV 행과 인접한 표·그림 캡션을 함께 다시 읽어 주체(부모 vs 유도체), 조건(1차 vs 2차, `5Y2O` vs `2XKW`), 지표(`Vina Affinity` vs `CNN Pose Score` vs `CNN Affinity`), 통과 건수를 대조한다. 특히 **문단 축약("줄이기") 요청 시에는 절대 자유 재작성하지 말고 불필요한 문장만 삭제**하며, 원본에 없던 새 숫자·새 논문 인용·새 화학 용어를 단 하나도 추가하지 않는다.

---

# 1. 저장소 탐색, 보조 스킬 표준 및 시각화 재생성 (Run First)
1. `README.md`와 `기말고사_공지_원문.md`를 읽어 저장소 구조(`experiment/`, `scripts/`, `skill/`, `report/`, `docs/`)와 필수 평가 기준(본문 `11pt`, `<= 20쪽`, 필수 포함 4대 항목 + 모델 다양성 + 화학 공간 확장)을 확인한다.
2. `python scripts/verify_pipeline_all.py`를 실행하여 `DATA INTEGRITY AUDIT: ALL PASS`를 먼저 확인한다. 누락 파일이나 수치 불일치가 있으면 보고서를 작성하지 말고 원인 파일명을 즉시 보고한다.
3. 필요 시 `python scripts/step7_generate_figures.py`를 실행하여 `experiment/figures/` 아래 **10종의 300-DPI PNG 시각화 그림**(`fig1_`–`fig10_`)이 오류 없이 생성되는지 확인한다.
4. `experiment/attempt_log.md`를 읽어 파이프라인 구축 및 검증 과정에서 발생한 **8건의 실제 시행착오·원인·교훈·해결책**을 확인하고 6.1절 표 7에 반영한다.
5. `experiment/references_verified.json`을 열어 검증된 **9개 공식 DB·원 논문 서지정보(정확한 저자, 연도, 저널, DOI URL, `PMID:`)**를 확인한다. 참고문헌의 DOI나 `PMID:`를 절대 기억으로 지어내지 않는다.

## 1.1. 단계별 동봉 보조 스킬 및 필수 품질 표준 (Bundled in `skill/`)
이 저장소의 `skill/` 폴더에는 4개의 보조 스킬(`skill/scientific-visualization/SKILL.md`, `skill/scientific-writing/SKILL.md`, `skill/humanizer/SKILL.md`, `skill/docx/SKILL.md`)이 함께 동봉되어 있다. 각 단계에서 아래 핵심 표준을 적용한다.

| 작업 단계 | 저장소 동봉 보조 스킬 (`skill/`) | 핵심 필수 표준 (Distilled Mandatory Standard) |
|---|---|---|
| **1. 데이터·문헌 사전 감사** | *(내장 게이트 — 2절)* | `counts.csv`, `audit.csv`, `failed_admet_rows.csv`, `step4~6_*.csv`, `references_verified.json`의 행 수·식별자·실패 사유(`invalid_smiles` 15건, `embed_failed` 1건, 입체 충돌 10건, REINVENT 1차 `0/10` 대 2차 `60/184`)를 교차 검증한다. |
| **2. 분석 및 10종 시각화** | `skill/scientific-visualization/SKILL.md` | 300 DPI, `layout="constrained"`, `despine`(히트맵·구조 카드 제외 상·우측 축선 제거), 색맹 안전 Okabe-Ito 팔레트 일관 유지, `py3Dmol` 3D 도킹 포즈 및 청록색 Bemis–Murcko 골격 강조 포함, 생성된 PNG의 라벨 겹침·잘림 0건 육안 확인, 페이지 내 최소 글자 실효 크기 `>= 4.0pt` 하한 준수. |
| **3. 과학적 서술 리듬** | `skill/scientific-writing/SKILL.md` | 모든 표·그림 전후로 **`도입(1~2문장) -> 시각자료/표 -> 핵심 해석 및 한계(2~3문장)`** 리듬 준수; 표·그림이 이미 보여주는 숫자를 줄글로 장황하게 반복 나열하지 않는 **시각 중심 간결 서술(Visual-First Concise Prose)** 적용; 1~5절 본문은 자기완결적으로 서술하고 시행착오 이력은 6.1절 표 7에만 정리. |
| **4. 문체 정제 (Humanizer)** | `skill/humanizer/SKILL.md` | 과장 수식어(`100%`, `완벽한`, `순수한`, `입증된`, `확정된`, `역대급`, `성공적으로`, `대폭`), 수업 메타 발언(`수업 예시`, `과제 배점`, `수업자료에서`), 기계적 화살표(`->`, `→`), 방어적 부정문(`"A가 아니라 B다"` 남발), 프롬프트 누수 문구, 과도한 줄표(`—` 본문 12회 이하)를 전면 제거한다. |
| **5. DOCX 조판 및 타이포그래피** | `skill/docx/SKILL.md` | `Normal` 스타일과 모든 본문·카드 run에 **맑은 고딕 `11.0pt`** 명시 고정; 여백 `0.65"`, 먹색/진회색 제목(`#1A1A1A`/`#2D3748`), `#E8EAED` 표 헤더 + `#FFFFFF` 본문(`<= 6`열, 세로선·줄무늬 금지), 헤더 셀 `keep_with_next=True`, 전 행 `w:cantSplit`, 캡션 `keep_together=True`, 카드 좌측 정렬(`left_indent=0`), 중앙 쪽번호 푸터 적용. |
| **6. 22-Point 자동 검증** | *(내장 게이트 — 6.1절)* | `python scripts/audit_report_quality.py` 실행(`verify_pipeline_all.py` + `check_numbers.py` 불일치 0건 + `verify_citations.py` DOI/PMID 실재 확인 + 원고-DOCX 문단 동기화 + `verify_skill_numbers.py` 스킬 수치·분량 대조 + 17개 서식·팩트·쪽수 게이트 = **`22/22 PASS`**), PDF 레이아웃 확인 및 16개 항목 심사자 자가 점검 완료. |

---

# 2. 작성 전 필수 증거·과학 팩트 감사 게이트 (Pre-Writing Evidence & Fact Gate)
보고서 작성 전 아래 7가지 과학적 사실 경계를 원자료와 대조한다(Gate 16–22 강제 검증 대상). `docs/` 문서와 `experiment/` CSV/JSON이 다를 경우 **항상 `experiment/` 원자료를 최우선**으로 삼는다.

1. **단계별 후보 수 및 산술 일치 (`counts.csv`, `audit.csv`, `failed_admet_rows.csv`)**:
   - `Stage 0` (`2,897,819`) = `Stage 1` 유효 `status == 'ok'` (`2,897,804`) + `invalid_smiles` 실패 (`15`건; 육플루오린화 인산염 `F[PH](F)(F)(F)(F)F`, 아르신 `F[AsH](F)(F)(F)(F)F` 등 RDKit 원자가 파싱 불가 사례 — 절대 `플루오린화 황`이나 `P[PH]...`로 오기하지 말 것).
   - `Stage 1` (`2,897,804`)에서 `Stage 4` 저독성(`1,720`)까지의 누적 제거율은 **`99.94%`**(직전 `Stage 3` `532,797` 대비 통과율 `0.32%`)이다. 근거 없는 어림수(`99.8%` 등)를 쓰지 말고 `check_numbers.py`가 검증할 수 있는 정확한 비율만 기재한다.
   - `Stage 5` Bemis–Murcko 골격 대표 수(`927`종, `747`개 고유 골격)는 `audit.csv`의 `selected_representative == True` 행 수와 정확히 일치해야 한다.
2. **비합산 다중 모델 Consensus 선별 규칙 (`step4_merged_927.csv`, `step4_consensus_top30.csv`)**:
   - `Tox21 GNN 3종`(`GCN`, `GAT`, `AttentiveFP`)은 `NR-PPAR-gamma` 활성 확률을 출력하고, `IBM MoLFormer-XL`은 대조 약물(`Pioglitazone`, `Rosiglitazone`)과의 **768차원 임베딩 코사인 유사도**를 출력한다. 물리량과 단위가 다른 원시 점수를 절대 합산하지 않으며, `MoLFormer-XL` 유사도를 PPARG 활성 확률로 혼동 서술하지 않는다.
   - 927종 내 모델별 백분위 순위(`0~1`, 높을수록 우수, 상위 30% = `pct_rank >= 0.70`)에서 4개 모델 모두 상위 30%에 진입한 분자는 **`7`종**, 3개 이상 진입한 분자는 **`168`종**이며, `(models_in_top30pct 내림차순, min_pct_rank 내림차순, median_pct_rank 내림차순, chembl_id 오름차순)` 정렬로 상위 `30`종을 선별했다(30종 전원이 4개 모델 모두 상위 30%인 것이 아님).
3. **GNINA 도킹 검증, 전처리 실패 분리 및 3중 필터 (`step5_gnina_results.csv`, `step5_final_priority_candidates.csv`, `step5_cross_docking_2xkw.csv`)**:
   - 도킹 대상은 후보 `30`종 + 양성 대조군 `2`종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`) = **총 `32`종**이다. 결정 리간드 `8N6` 대비 재도킹된 `Pioglitazone`의 중원자 최근접 RMS 거리는 **`0.98 Å`**(`-7.62 kcal/mol`, `CNN Pose Score 0.9496`, `CNN Affinity 7.470`)으로 `SER289`, `TYR327`, `HIS449`, `TYR473` 극성 수소결합 네트워크를 재현한다.
   - 후보 `30`종 중 `29`종이 완료되었고 `CHEMBL2373953` `1`종은 GNINA 포즈 탐색 실패가 아니라 도킹 전 **RDKit 3D 컨포머 임베딩 실패(`embed_failed`)**로 제외되었다. 완료된 `29`종 중 `10`종에서 입체 충돌(`Aff > 0`)이 관찰되었다(주의: `+15.25 kcal/mol`을 기록한 `REINV_044`는 REINVENT4 1차 탐색 분자이므로 Stage 7 ChEMBL 30종 도킹 내역에 섞어 쓰지 않는다).
   - 최종 우선 검토 후보 `5`종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`)은 `Vina Affinity <= -6.0 kcal/mol`(`13`종), `CNN Pose Score >= 0.70`(`11`종), **`CNN Affinity >= 6.0`(`5`종)**의 3중 필터를 모두 통과한 집합이며, 두 번째 Human WT 구조인 `PDB 2XKW`(`2.02 Å`) 교차 도킹 결과를 함께 보고한다. 표 4에서 대조군 2종의 미측정 파이프라인 `QED` 및 `DILI / hERG` 칸은 임의 숫자를 넣지 않고 `—`로 표기한다.
4. **포켓 아미노산 잔기 접촉 양상 및 화학 골격 정확 표기**:
   - `PDB 5Y2O` 포켓 접촉 행렬(그림 6)에서 `Pioglitazone`은 `SER289`(`2.6 Å`), `TYR327`(`2.7 Å`), `HIS449`(`2.8 Å`), `TYR473`(`2.9 Å`)의 TZD 전형적 극성 네트워크에 결합하는 반면, `CHEMBL358058`·`CHEMBL142221`·`CHEMBL184599` 및 `REINVX_096`·`REINVX_140`은 `CYS285`, `ILE341`, `LEU330`, `GLU259`, `SER342`, `ARG280` 중심의 arm II/β-sheet 서브포켓을 점유한다.
   - `CHEMBL5314241`은 메톡시-하이드록시피리딘 및 바이사이클릭 디아민 카복실산 골격, `CHEMBL184599`는 **시아노피라졸린(cyanopyrazoline)-하이드록시아다만탄** 골격(절대 `이미다졸린`으로 오기하거나 방어적 부정문으로 언급하지 말 것), `CHEMBL1077087`은 **바이사이클릭 옥타하이드로나프탈렌(데칼린계) 카복실산** 골격(`C1=CC2CCC=CC2CC1`; 절대 `단순 사이클로헥센`으로 축소 오기하지 말 것)이다.
   - `CHEMBL358058`과 `CHEMBL142221`은 실험적 광학회전 측정값이 없는 **거울상 입체이성질체 쌍**이므로 임의의 `(+)`/`(-)` 부호를 붙이지 않는다. 수용해도(`Solubility_AqSolDB`)는 `CHEMBL184599`(`-1.94 logS`)와 `CHEMBL5314241`(`-2.02 logS`)이 가장 양호하고 `CHEMBL358058`(`-3.22 logS`), `CHEMBL142221`(`-3.36 logS`), `REINVX_096`(`-3.61 logS`)이 상대적으로 낮은 편이다.
5. **REINVENT4 1차·2차 실행 엄격 분리 및 도킹 지표별 변화 구분 (`step6_reinvent_*.csv`)**:
   - `REINVENT4`는 시퀀스 기반 생성 사전학습 모델(`Mol2Mol` 유사도 샘플링)이지 `VAE`가 아니다.
   - **1차 탐색**: 3종 Seed(`CHEMBL5314241` 17종, `CHEMBL358058` 16종, `CHEMBL142221` 16종)로 `49`종 생성 → `QED` 상위 10종(전원 부모 `hERG 0.183`이던 `CHEMBL5314241` 파생) 사후 평가 결과 **`0/10` 전원 `hERG > 0.2` 탈락**(`hERG` 10/10, `ClinTox` 5/10, `DILI` 3/10, `AMES` 1/10; 도킹 범위 `-7.58 ~ +15.25 kcal/mol`, `REINV_044` 입체 충돌 1건).
   - **2차 확장**: RL 최적화 추가 없이 **5종 전체 Seed로 `Mol2Mol` 샘플링을 `184`종으로 확장한 뒤 184종 전수에 ADMET-AI 스크리닝을 선적용하여 엄격 7종 기준 통과 `60/184`(`32.6%`) 확보** → 상위 10종 풀 파이프라인 순환 검증 전원 통과.
   - **도킹 지표 구분**: `REINVX_096`(`-7.66`)과 `REINVX_173`(`-7.40`)은 부모 `CHEMBL358058`(`-7.77`) 대비 **`Vina Affinity`는 소폭 약화**되었으나 **`CNN Pose Score`(`0.9095`, `0.9004` vs 부모 `0.8671`)와 `CNN Affinity`(`6.756`, `6.706` vs 부모 `6.394`)가 향상**된 사례이며, 세 도킹 지표가 모두 개선된 것은 `REINVX_140`(`-7.30 / 0.8247 / 6.845` vs 부모 `CHEMBL184599` `-6.69 / 0.7155 / 6.235`)이다.
6. **질병 식별자 및 Open Targets 점수 정의 (`target_selection.json`)**:
   - 제2형 당뇨병의 식별자는 **`MONDO_0005148`**(질병 식별자 `MONDO ID`; 절대 `EFO ID`로 표기하거나 식별자 코드를 누락하지 말 것)이다. Open Targets `0.861`(`PPARG`)과 `0.868`(`GCK`)은 다중 근거를 통합한 **종합 연관 점수(overall association score)**이지 유전적 신뢰도 확률이 아니다.
7. **참고문헌 9건 전수 실재성 및 DOI/`PMID:` 표기 (`references_verified.json`)**:
   - `7. 참고문헌 (References)`의 `1.`–`9.` 항목은 반드시 `experiment/references_verified.json`의 서지정보를 그대로 사용하여 논문 6건(`4.`–`9.`)의 **정확한 `https://doi.org/...`와 콜론이 붙은 `PMID:<번호>`**(`PMID:37933841`, `PMID:38913862`, `PMID:34693143`, `PMID:34108002`, `PMID:38383444`; 7번 Ross 2022는 Nature Machine Intelligence DOI `10.1038/s42256-022-00580-7`)를 빠짐없이 기재해야 Gate 20(`verify_citations.py`)을 통과한다.

---

# 3. 통제 용어, 금지 표현 및 문체 위생 규칙 (Controlled Terminology & Prose Hygiene)
- **일관된 표준 용어**: `종합 연관 점수(overall association score)`, `거울상 입체이성질체 쌍`, `시아노피라졸린-하이드록시아다만탄 골격`, `백분위 순위 기반 Consensus`, `3중 도킹 필터`, `강체(rigid-body) 수용체 도킹`, `모델 예측 기준 우선 검토 후보`.
- **절대 금지 표현 (Gate 05–06 강제 차단)**:
  - 과장·단정 수식어: `100%`, `완벽한`, `순수한`, `입증된`, `확정된`, `역대급`, `성공적으로`, `대폭`
  - 수업·평가 메타 발언: `수업 예시`, `과제 배점`, `수업자료에서`, `제출 규격상`
  - 프롬프트·생성기 누수: 본문·캡션 내 원시 색상 헥스 코드(`#0072B2`, `#E8EAED` 등), `matplotlib` 파라미터(`alpha = 0.4` 등), 제작 변명("글자가 좁아 생략함"), 캡션 끝 `Source:` 꼬리말, 인라인 화살표(`->`, `→` — 표 셀 포함 전면 금지)
  - 파일 경로·내부 파일명 노출: `.py` 스크립트 파일명은 표 제목을 포함해 **문서 어디에도 절대 쓰지 않는다**. 일반 서술 문단(한국어 조사가 바로 붙는 `.csv에서`, `.md를` 등 포함), 그림 캡션, **모든 표 셀 내부**에는 `experiment/...`, `scripts/...`, `.csv`, `.py`, `.md`를 절대 쓰지 않으며, 완결된 소규모 표(**표 1~2**)는 출처 꼬리말 없는 깔끔한 제목만 두고 발췌·요약 표(**표 3~7**)만 캡션 끝 `(출처: experiment/...)`에 저장소 상대 경로를 병기한다.
  - 숫자 표기 위생: 한국어 혼합 수사(`289만 7,819개`) 대신 표준 천 단위 쉼표 정수(`2,897,819개`)를 일관되게 사용하여 `check_numbers.py`가 **불일치 0건**으로 전수 검산할 수 있게 한다. `PMID`는 반드시 콜론을 붙여 `PMID:38913862` 형식으로만 표기한다.
  - 줄표(`—`) 남용 금지: 본문 문단 전체에서 `—` 사용은 12회 이하로 제한하고 쉼표나 괄호로 자연스럽게 풀어 쓴다(표의 결측/비해당 셀 `—`는 제외).

---

# 4. 분량 예산(Page & Character Budget), 조판 및 시각 가독성 규칙

## 4.1. 절별 분량 가이드 (참고 기준치 — 할당량 아님, 5.3절 중복 기재 금지)
제출 보고서는 참고문헌·표 7개·그림 10개를 모두 포함해 **20쪽 이하**(실측 기준 **17~18쪽**)에 안착해야 하며, 기준 보고서(`report/final_report_solar_pro4.md`) 실측치는 순수 본문 산문 총합 **`ref. 13,193자`** (권장 범위 **`11,500–15,800자`**), 표·그림 17개 캡션 총합 **`ref. 2,041자`** (권장 범위 **`1,700–2,500자`**, 개별 캡션 상한 `220자`)이다.
- **이 범위는 기준 보고서의 실측 분량을 설명하는 안내치이지 채워야 할 할당량이 아니다.** 10종의 다중 패널 그림과 7종의 요약 표가 이미 정량 수치를 제시하므로, 본문 문단은 **2~3문장 단위**로 핵심 패턴·원인·한계만 간결하게 해설한다(분량 예산을 5.3절에 중복 기재하지 않고 이 표를 단일 정본으로 유지하며 `scripts/verify_skill_numbers.py`로 자동 대조한다). 분량이 길어져 20쪽에 근접하면 필수 수치나 한계를 삭제하지 말고 표·그림과 중복되는 장황한 줄글 설명만 압축한다.

| 구간 | 권장 문단·분량 가이드 (`ref.` = 기준본 실측) | 독자가 이해해야 할 핵심 내용 |
|---|---|---|
| **1. 요약** | 2문단, 800–1,150자 (`ref. 946`) | 질환(`MONDO_0005148`)–표적(`PPARG`, `P37231`)–구조(`5Y2O`/`2XKW`), 4종 아키텍처 7개 모델 축소(`2,897,819` → 최종 `5`종), `REINVENT4` 1·2차(`0/10` 대 `60/184`), 모델 예측 경계 및 표 출처 병기 원칙 선언. |
| **2. 질병·표적·3D 구조 (`2.1.`, `2.2.`)** | 표 1 + 4문단, 800–1,350자 (`ref. 962`) | Open Targets 종합 연관 점수(`PPARG 0.861` vs `GCK 0.868`)와 대조군·활성 데이터 규모 기반 선정 명분; `5Y2O`(`1.801 Å`, WT, `8N6`) 주 구조와 `2XKW`(`2.02 Å`) 교차 검증 및 강체 도킹 한계. |
| **3. 파이프라인 및 단계별 축소 (`3.1.`, `3.2.`)** | 표 2–3 + 그림 1–2 + 5~6문단, 1,650–2,400자 (`ref. 1,948`) | 계산 자원 제약과 4종 아키텍처 7개 모델(`Chemprop D-MPNN` 등) 사양, 비합산 백분위 원칙; `Stage 0`~`Stage 7` 후보 수, `invalid_smiles` 15건(`F[PH](F)(F)(F)(F)F` 등), `CHEMBL2373953` 3D 임베딩 실패, 747개 청록색 Bemis–Murcko 골격 추출 다양성. |
| **4. 다중 모델 선별 및 3D 도킹 (`4.1.`–`4.3.`)** | 표 4 + 그림 3–8 + 6~7문단 + 5개 단일문단 후보 카드, 4,600–6,000자 (`ref. 5,438`) | 927종 백분위 Consensus(`7`종/`168`종 → `30`종); `Pioglitazone` 재도킹(`RMS 0.98 Å`), `py3Dmol` 3D 포켓 포즈 4패널, 3중 도킹 필터(`13` → `11` → `5`종), `5Y2O`/`2XKW` 비교, 19개 아미노산 잔기 접촉 거리 행렬(`TZD` 극성 네트워크 vs arm II/β-sheet 서브포켓), 최종 5종 카드 및 수용해도 대 `hERG` 안전 마진. |
| **5. REINVENT4 확장 및 순환 검증 (`5.1.`, `5.2.`)** | 표 5–6 + 그림 9–10 + 4~5문단, 2,000–2,800자 (`ref. 2,338`) | 1차 3종 Seed 49종 생성(`CHEMBL5314241` 파생 편중 `0/10` `hERG > 0.2` 탈락, `REINV_044` `+15.25` 충돌) 진단 vs 2차 5종 Seed 184종 샘플링 + 전수 ADMET 선스크리닝(`60/184`, `32.6%`); 대표 6종 풀 파이프라인 순환 검증 및 부모 대비 지표별(`Vina` vs `3D CNN`) 변화량(`Δ`). |
| **6. 반복 개선 이력 및 한계 (`6.1.`, `6.2.`)** | 표 7 + 2문단 + 5개 단일문단 한계 카드, 1,300–2,100자 (`ref. 1,561`) | `attempt_log.md` 기반 주요 오류 진단·해결 이력 요약(표 7); 예측치 경계, 데이터 편중, 강체 도킹(헬릭스 12·유도 적합 미반영), MD·SA score, in vitro 실험 검증 계획 카드. |
| **7. 참고문헌 (References)** | 번호 목록 `1.`–`9.` (`8.4pt`) | `references_verified.json` 정본 9건(논문 6건 DOI URL 및 콜론 표기 `PMID:` 필수 포함, 본문 `[1]`–`[9]` 전수 인용). |

## 4.2. 정밀 DOCX 조판·타이포그래피 및 Keep-Group 레이아웃 규칙 (`scripts/build_final_docx.py`)
| 문서 요소 | 폰트·크기·스타일 | 색상 (Hex) | 정렬·들여쓰기 | 간격 및 줄간격 | 테두리·채우기·페이지 분할 XML |
|---|---|---|---|---|---|
| **용지 및 여백** | Letter (`8.5" × 11"`), 사방 여백 `0.65"` (본문 폭 `7.20"`) | — | — | 푸터 거리 `0.35"` | 수동 페이지 나누기(`add_page_break`) 금지 |
| **Normal 스타일** | `Malgun Gothic 11.0pt` (`ascii`/`hAnsi`/`eastAsia` 명시) | `#1A1A1A` | 왼쪽 정렬 | `line_spacing = 1.12` | `Normal` 폰트 크기를 `None`으로 두지 않음 |
| **문서 제목 / 부제** | 제목 `15.5pt` **Bold** / 부제 `9.8pt` *Italic* | `#1A1A1A` / `#2D3748` | **가운데 정렬** | 제목 `after=2pt`, 부제 `after=8pt` | 제목 `keep_with_next=True`, 간결한 명사구 |
| **대제목 (H1, `## `)** | `13.5pt` **Bold** (명사구) | `#1A1A1A` | 왼쪽 정렬 | `before=10pt`, `after=3pt` | 하단 얇은 회색선(`sz=6`, `#D1D5DB`), `keep_with_next=True` |
| **소제목 (H2, `### `)** | `10.8pt` **Bold** (명사구, 번호 뒤 마침표 `2.1.`) | `#2D3748` | 왼쪽 정렬 | `before=7pt`, `after=2pt` | 테두리 없음, `keep_with_next=True` |
| **일반 본문 문단** | **`11.0pt` Regular** (모든 run 명시 지정, **볼드 금지**) | `#1A1A1A` | 왼쪽 정렬 (첫 줄 들여쓰기 없음) | `before=1pt`, `after=4pt`, `1.12` | Block style 여백 구분, `keep_together=True` |
| **후보·한계 카드 (`- `)** | **`11.0pt`**: **짧은 리드인만 Bold** + 본문 Regular (카드 1개 = 단일 문단, 2문단 분리 금지) | `#1A1A1A` | 왼쪽 정렬, **Flush (`left_indent=0`)** | `before=2pt`, `after=4pt`, `1.10` | `keep_together=True`, `4.3절` 5개·`6.2절` 5개 구조 검증(Gate 07) |
| **표 제목 (`표 N.`)** | `9.2pt` **Bold** (반드시 표 **위** 배치) | `#2D3748` | 왼쪽 정렬 | `before=5pt`, `after=2pt` | `keep_with_next=True`, 완결 표 1–2는 제목만, 발췌·요약 표 3–7은 `(출처: experiment/...)` 병기 |
| **Booktabs 표 헤더** | `8.5pt` **Bold** | `#1A1A1A` | 세로 가운데 정렬 | 셀 패딩 상하 `46`, 좌우 `65 dxa` | 배경 `#E8EAED`, 하단선 `#9CA3AF`(`sz=8`), `w:tblHeader`, `w:cantSplit`, **전 헤더 셀 `keep_with_next=True`** |
| **Booktabs 표 본문** | `8.5pt` Regular (**0번 열만 Bold**) | `#1A1A1A` | 세로 가운데 정렬 | 셀 패딩 상하 `34`, 좌우 `65 dxa`, `1.06` | 순백색 `#FFFFFF`, 내부 가로선 `#D1D5DB`(세로선·줄무늬 없음), 전 행 `w:cantSplit`, 숫자 열 한 줄 유지 폭 배분 |
| **시각화 그림 (10종)** | 300-DPI PNG (`6.10"–6.22"` 폭, 가독성 하한 준수) | 흰색 배경 | **가운데 정렬** | `before=4pt`, `after=0pt` | `keep_with_next=True` (캡션과 분리 방지) |
| **그림 캡션 (`그림 N.`)** | `8.6pt` *Italic* (**볼드 금지**, 그림 **아래** 배치) | `#4B5563` | **가운데 정렬** | `before=2pt`, `after=5pt` | **`keep_together=True`**, 다중 패널 `(a)`/`(b)` 각 1회씩만 도입, 색상 의미·축 스케일 설명, 파일 경로·헥스 코드 금지 |
| **참고문헌 (`7절`)** | `8.4pt` Regular (`1.`–`9.` 번호 목록) | `#1A1A1A` | 내어쓰기 (`left=0.20"`, `first=-0.20"`) | `before=0pt`, `after=2pt`, `1.05` | 본문 인용 문헌만 기재, DOI URL 및 `PMID:` 포함 |
| **하단 쪽번호 푸터** | `8.2pt` Regular + 동적 `PAGE` 필드 | `#4B5563` | **가운데 정렬** | `0pt` | 프로젝트 약칭 + `\| Page <PAGE>` |

- **Keep-Group 쪽수 원리 및 그림 가독성 하한 (`4.0pt` Floor)**:
  - 쪽수는 개별 그림 높이가 아니라 `그림(keep_with_next) + 캡션(keep_together) + 표 제목(keep_with_next) + 표 행(cantSplit)`으로 묶인 **keep-group 블록**이 앞 페이지 잔여 공간에 들어가는지로 결정된다. 따라서 쪽수를 줄이려고 개별 그림 폭만 임의로 축소하지 않는다.
  - 페이지에 인쇄되는 그림 내부 글자의 실효 크기(`matplotlib fontsize × 배치 폭 / 캔버스 폭`)는 **최소 `4.0pt` 이상**이어야 한다(본 프로젝트 10종 그림은 캔버스 `10.8"~11.2"`, 최소 폰트 `7.0~7.6pt`, 배치 폭 `6.10"~6.22"`로 실효 `>= 4.0pt` 충족). Word의 기본 PDF 내보내기는 이미지를 200 DPI로 리샘플링하므로 그림 속 글자 크기를 애초에 넉넉히 설계하는 것이 선명도의 핵심이다.

---

# 5. 표·그림 상세 설계 및 절별 순서 청사진 (Tables, Figures & Ordered Blueprint)

## 5.1. 7종 Booktabs 요약 표 규격 (모두 `<= 6`열, 표 셀 내부 파일명 노출 금지)
| 표 번호 | 표 제목 및 필수 `(출처: ...)` 경로 | 정확한 열 구성 (`<= 6`열) | 핵심 행·포맷 규칙 |
|---|---|---|---|
| **표 1** | `표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교` *(완결 표 — 출처 괄호 생략)* | `비교 항목 \| PPARG \| GCK` (3열) | 유전자/Ensembl/UniProt(`P37231`), 질병 식별자(`MONDO_0005148`), Open Targets 종합 연관 점수(`0.861` vs `0.868`), 대조군·활성 데이터 규모 기반 선정 사유. |
| **표 2** | `표 2. 가상 스크리닝 파이프라인 구성 모델 사양 및 선정 근거` *(완결 표 — `.py` 경로 절대 금지)* | `모델 \| 아키텍처 유형 \| 주요 출력 지표 \| 학습 기반 \| 파이프라인 역할 및 선정 근거` (5열) | **주의**: 표 제목과 셀 어디에도 `.py` 파일명을 쓰지 않는다(Gate 06/10). `ADMET-AI`(`Chemprop D-MPNN` + RDKit 기술자 MLP), `Tox21 GCN`, `Tox21 GAT`, `Tox21 AttentiveFP`, `IBM MoLFormer-XL`, `GNINA v1.3.3`, `REINVENT4`(`Mol2Mol` 시퀀스 생성 사전학습) 7행 완결 기재. |
| **표 3** | `표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약 (출처: experiment/counts.csv, experiment/audit.csv, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv)` | `단계 \| 후보 수 \| 주요 필터 규칙 \| 통과율 \| 실패·제외 기록` (5열) | `Stage 0`(`2,897,819`) ~ `Stage 7`(`29`); 천 단위 쉼표 정수, `Stage 1` `invalid_smiles` 15건, `Stage 7` `CHEMBL2373953` RDKit 3D 임베딩 실패(`embed_failed`) 1건 명시. |
| **표 4** | `표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교 (출처: experiment/step5_final_priority_candidates.csv, experiment/step5_cross_docking_2xkw.csv, experiment/step5_gnina_results.csv)` | `ID \| 5Y2O / 2XKW Aff (kcal/mol) \| 5Y2O CNN Score \| 5Y2O CNN Aff \| QED \| DILI / hERG` (6열) | 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`)의 `QED` 및 `DILI / hERG`는 반드시 `—`로 표기; 최종 5종 소수점 자릿수 고정(`Aff` 2자리, `CNN Score` 4자리, `CNN Aff` 3자리, `QED/DILI/hERG` 3자리). |
| **표 5** | `표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교 (출처: experiment/step6_reinvent_evaluated_top10.csv, experiment/step6_reinvent_failure_summary.csv, experiment/step6_reinvent_expanded_all.csv)` | `비교 항목 \| 1차 탐색 \| 2차 확장 탐색` (3열) | Seed 구성(3종 vs 5종 전체), 생성 메커니즘(RL 미적용 `Mol2Mol`), 생성 수(`49` vs `184`), 평가 방식(`QED` 상위 10종 사후 평가 vs `184`종 전수 ADMET 선스크리닝), 통과율(`0/10` 전원 `hERG > 0.2` 탈락 vs `60/184`, `32.6%`), 도킹 범위(`-7.58~+15.25` vs 입체 충돌 0건). |
| **표 6** | `표 6. REINVENT4 2차 확장 엄격 ADMET 통과 분자 상위 6종의 풀 파이프라인 순환 검증 결과 (출처: experiment/step6_reinvent_full_pipeline_top10.csv)` | `신규 생성 ID \| 부모 후보 \| QED \| DILI / hERG \| GAT / AFP / MF \| 5Y2O Aff / CNN Score` (6열) | 반드시 `REINVX_096`, `REINVX_173`, `REINVX_140`을 포함한 대표 6종 기재; 본문에서 `CNN Affinity`(`6.756`, `6.706`, `6.845`)를 함께 비교 해설. |
| **표 7** | `표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력 (출처: experiment/attempt_log.md, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv, experiment/step6_reinvent_failure_summary.csv)` | `오류·시행착오 항목 \| 발생 단계 \| 원인 진단 \| 교훈 (Lesson Learned) \| 적용 해결책` (5열) | `experiment/attempt_log.md`의 핵심 시행착오(육플루오린화 인산염 `F[PH](F)(F)(F)(F)F` 파싱 실패, `GCN` self-loop, 비합산 Consensus, `CHEMBL2373953` 3D 임베딩 실패 및 입체 충돌, `REINVENT4` 1차 `hERG` 편중 탈락 → 2차 5종 Seed 전수 ADMET 선스크리닝 등)를 셀 내 파일명 노출 없이 정리. |

## 5.2. 10종 고해상도 시각화 설계 청사진 (`scripts/step7_generate_figures.py`)
| 그림 번호 | 파일명 (`experiment/figures/`) & 배치 폭 | 입력 원자료 및 시각화 구성 | 필수 캡션 요소 (패널 문자 `(a)`/`(b)` 각 1회만 사용, 헥스 코드·파일명 금지) |
|---|---|---|---|
| **그림 1** | `fig1_screening_funnel.png` (`6.22"`) | `counts.csv`, `step5_final_priority_candidates.csv` | `(a)` 4종 아키텍처 7개 모델 워크플로 모식도 및 `(b)` `Stage 0`(`2,897,819`)부터 최종 우선 후보(`5`종)까지의 로그 스케일(`log10`) 단계별 후보 축소 funnel과 `Stage 4` 저독성 병목(`0.32%`). |
| **그림 2** | `fig2_scaffold_diversity.png` (`6.22"`) | `step3_admet_passed.csv`, `step3_scaffold_representatives.csv`, `step5_final_priority_candidates.csv` | `(a)` `Stage 4`(`1,720`종, 회색) 대 `Stage 5` 대표(`927`종, 하늘색) 및 최종 `5`종(주황 별표)의 분자량–LogP 화학 공간 분포(`747`개 고유 골격)와 `(b)` 최종 후보의 청록색 Bemis–Murcko 골격 강조 및 추출 코어 골격 비교. |
| **그림 3** | `fig3_multimodel_consensus.png` (`6.22"`) | `step4_merged_927.csv`, `step5_final_priority_candidates.csv` | `(a)` `927`종 골격 대표의 Tox21 GNN 중앙 백분위 대 `MoLFormer-XL` 대조군 최대 코사인 유사도 산점도(파란 원 = 상위 30종, 주황 별표 = 최종 5종, 점선 = 상위 30% 기준 `0.70`) 및 `(b)` 상위 후보의 4개 모델별 백분위 히트맵. |
| **그림 4** | `fig4_3d_docking_poses.png` (`6.10"`) | `receptor_5Y2O_A.pdb`, `autobox_ligand_8N6.pdb`, `poses/*_docked.sdf` (`py3Dmol` 렌더링) | `PDB 5Y2O` 결합 포켓 3D 도킹 포즈: `(a)` 결정 리간드 `8N6`(회색) 대 재도킹 `Pioglitazone`(초록, `RMS 0.98 Å`), `(b)` 거울상 쌍 `CHEMBL358058`(청록)·`CHEMBL142221`(주황), `(c)` `CHEMBL5314241`(마젠타), `(d)` 부모 `CHEMBL358058`과 유도체 `REINVX_096`(연두) 포즈 중첩. |
| **그림 5** | `fig5_gnina_docking_comparison.png` (`6.22"`) | `step5_gnina_results.csv`, `step5_cross_docking_2xkw.csv`, `step5_final_priority_candidates.csv`, `step6_reinvent_admet_passed_docked.csv` | `(a)` 양성 대조군 2종 및 최종 5종의 `PDB 5Y2O`(진파랑) 대 `PDB 2XKW`(하늘색) 교차 도킹 `-Vina Affinity` 일관성 비교(주황 점선 `-6.0 kcal/mol`) 및 `(b)` `5Y2O` 3D `CNN Affinity`(실선 막대)와 `CNN Pose Score × 10`(빗금 막대) 비교. |
| **그림 6** | `fig6_pocket_residue_contacts.png` (`6.22"`) | `receptor_5Y2O_A.pdb`, `poses/*_docked.sdf` (중원자 최소 접촉 거리 계산) | `PDB 5Y2O` 결합 포켓 핵심 아미노산 19개 잔기와의 최소 중원자 접촉 거리 행렬(`4.2 Å` 이하 수치 표기; 대조군의 `SER289·TYR327·HIS449·TYR473` 극성 네트워크 대 신규 후보·유도체의 `CYS285·ILE341·LEU330·GLU259·SER342` 서브포켓 접촉 비교). |
| **그림 7** | `fig7_final_structures.png` (`6.22"`) | `step5_final_priority_candidates.csv`, `step6_reinvent_admet_passed_docked.csv` (RDKit 2D 입체 주석) | 양성 대조군 `Pioglitazone`(회색 테두리), 최종 우선 검토 후보 `5`종(파란 테두리) 및 `REINVENT4` 2차 대표 유도체 `2`종(`REINVX_096`, `REINVX_140`, 초록 테두리)의 2D 화학 구조식과 핵심 도킹·QED·안전성 지표 카드. |
| **그림 8** | `fig8_admet_safety_profile.png` (`6.22"`) | `step5_final_priority_candidates.csv`, `step6_reinvent_full_pipeline_top10.csv` | `(a)` 최종 후보 5종의 7개 ADMET-AI 흡수·저독성 프로파일(주황 점선 = 독성 상한 `0.20`) 및 `(b)` 최종 5종(파란 별표)과 `REINVENT4` 유도체 3종(초록 원)의 예측 수용해도(`logS`) 대 `hERG` 위험도 안전 마진 분포. |
| **그림 9** | `fig9_reinvent_tradeoff.png` (`6.22"`) | `step6_reinvent_failure_summary.csv`, `step6_reinvent_evaluated_top10.csv`, `step6_reinvent_admet_passed_docked.csv` | `(a)` `REINVENT4` 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수(`hERG` 10/10, `ClinTox` 5/10, `DILI` 3/10, `AMES` 1/10) 대 2차 전수 스크리닝 통과율(`60/184`, `32.6%`) 및 `(b)` `5Y2O` `-Vina Affinity` 대 `hERG` 위험도 분포. |
| **그림 10** | `fig10_reinvent_parent_derivative.png` (`6.22"`) | `step5_final_priority_candidates.csv`, `step6_reinvent_full_pipeline_top10.csv` | `(a)` 부모 후보(`CHEMBL358058`, `CHEMBL184599`)에서 `REINVENT4` 유도체(`REINVX_096`, `REINVX_140`)로의 2D 구조 변환 비교 및 `(b)` 유도체 3종의 부모 대비 풀 파이프라인 5대 지표 변화량(`유도체 − 부모`, `> 0` 개선) 막대 차트. |

## 5.3. 절·슬롯별 순서 청사진 (Ordered Slot-by-Slot Blueprint)
1. **`# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장`** (단독 첫 줄; 부제는 빌더 자동 생성)
2. **`## 1. 요약 (Executive Summary)`**: P1(질환 `MONDO_0005148`, `PPARG`/`P37231`, `5Y2O`/`2XKW`, `2,897,819`개에서 4종 아키텍처 7개 모델로 최종 5종 선별 및 `REINVENT4` 2차 `60/184` 확장 `[1]–[9]`), P2(비합산 원칙, 모델 출력 의미 분리, 모든 결론이 실험 검증 전 "모델 예측 기준 우선 검토 후보"임을 명시).
3. **`## 2. 질병, 표적 단백질 및 3D 구조 선정 근거`**:
   - `### 2.1. Open Targets 기반 GCK 대 PPARG 비교`: 도입 문단 → **`표 1`** → 종합 연관 점수(`0.861` vs `0.868`) 해석 및 TZD 부작용 대비 ADMET 개선 신규 골격 탐색 명분 `[1][2]`.
   - `### 2.2. PDB 5Y2O 주 구조와 PDB 2XKW 교차 구조 선정 근거`: `5Y2O`(`1.801 Å`, WT, 돌연변이 0건, `8N6`, 포켓 좌표 `-48.350, -2.169, 78.208`) 선정 근거 및 `2XKW`(`2.02 Å`) 교차 도킹 보조 검증과 강체 한계 `[3]`.
4. **`## 3. Virtual Screening 파이프라인 및 모델 선정 근거`**:
   - `### 3.1. 계산 자원 제약과 4종 아키텍처 7개 모델 사양`: 도입 문단 → **`표 2`** → 비합산 백분위 원칙 → **`그림 1`** → 워크플로 및 `Stage 1` 대비 `Stage 4` `99.94%` 제거(직전 단계 대비 `0.32%` 통과) 병목 해석 `[4]–[9]`.
   - `### 3.2. 단계별 후보 수·실패 기록`: 도입 문단 → **`표 3`** → `invalid_smiles` 15건(`F[PH](F)(F)(F)(F)F` 등) 및 Stage 7 총 32종 중 `CHEMBL2373953` 3D 임베딩 실패 1건·입체 충돌 10건 설명 → **`그림 2`** → 747개 고유 골격 화학 공간 및 청록색 Bemis–Murcko 골격 추출 비교.
5. **`## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과`**:
   - `### 4.1. 927개 골격 대표 백분위 Consensus 규칙`: 정렬 규칙(`7`종/`168`종 → 상위 `30`종) 설명 → **`그림 3`** → 산점도·히트맵 일치도 및 `MoLFormer-XL` 코사인 유사도 해석 한계 `[6][7]`.
   - `### 4.2. 양성 대조군 재도킹, 3D 포켓 도킹 포즈 및 교차 도킹 검증`: `Pioglitazone` 재도킹(`RMS 0.98 Å`) → **`그림 4`** → 3D 포즈 4패널 해설 → **`표 4`** → 3중 필터(`13` → `11` → `5`종) 및 대조군 `—` 표기 설명 → **`그림 5`** → `5Y2O` 대 `2XKW` 친화도 역전/민감도 및 3D CNN 지표 비교 → **`그림 6`** → 19개 아미노산 잔기 접촉 행렬(`SER289·HIS323·TYR473` vs `CYS285·ILE341·LEU330·GLU259·SER342`) 구조적 해석 `[3][8]`.
   - `### 4.3. 최종 5종 후보별 핵심 지표 및 ADMET 안전성 프로파일`: 도입 문단 → **`그림 7`** → 2D 구조 카드 요약 → **최종 5종 불릿 카드**(`- **CHEMBL5314241**: ...` 등 5개, 장점+주의점 균형 서술) → **`그림 8`** → 7종 ADMET 프로파일 및 수용해도(`CHEMBL184599 -1.94`, `CHEMBL5314241 -2.02` 양호 vs `CHEMBL358058 -3.22`, `CHEMBL142221 -3.36` 상대적 저용해도) 대 `hERG` 안전 마진 해석 `[5]`.
6. **`## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과`**:
   - `### 5.1. 1차 hERG 탈락 원인 진단 및 2차 5종 Seed 확장 대비`: 1차 탈락 원인 도입 → **`표 5`** → 1차(`0/10`, `REINV_044 +15.25`) 대 2차(RL 미적용 5종 Seed 184종 + 전수 ADMET `60/184 = 32.6%`) 비교 → **`그림 9`** → 항목별 탈락 수 및 친화도-`hERG` 분포 해석 `[9]`.
   - `### 5.2. 2차 ADMET 통과 상위 6종 풀 파이프라인 순환 검증`: 도입 문단 → **`표 6`** → `REINVX_096`/`173`(`Vina` 소폭 약화 vs `CNN Pose Score`·`CNN Affinity` 향상) 대 `REINVX_140`(세 지표 모두 개선) 구분 → **`그림 10`** → 부모-유도체 구조 변환 및 지표별 `Δ` 해석.
7. **`## 6. 반복 개선 이력, 한계점 및 향후 연구 방향`**:
   - `### 6.1. 오류·한계 해결 이력`: 도입 문단 → **`표 7`**(`attempt_log.md` 핵심 교훈 반영) → 간결한 종합 해석.
   - `### 6.2. 예측치 경계, 데이터 불균형·강체 도킹 한계, MD·SA score·실험 검증 계획`: 도입 1문장 + **5개 한계·향후 계획 불릿 카드**(`- **모델 예측 경계**: ...`, `- **데이터 불균형과 화학 공간 커버리지**: ...`, `- **강체 도킹 한계**: ...`, `- **분자 동역학(MD) 및 합성 접근성(SA) 점수 검토 계획**: ...`, `- **실험 검증 계획**: ...`).
8. **`## 7. 참고문헌 (References)`**: `experiment/references_verified.json`의 `1.`–`9.` 정본(논문 6건의 DOI URL 및 콜론 포함 `PMID:` 필수 기재).

---

# 6. 다단계 검증·수리 루프 및 에이전트 운용 복구 규율 (Mandatory Review-Fix-Reverify Loop & Recovery Discipline)

## 6.1. 초안 종료 금지 & 3-Round 필수 검증 루프
보고서 초안을 생성한 직후 절대 작업을 종료하지 말고, 아래 3개 라운드를 순서대로 모두 통과할 때까지 반복한다. **어느 한 라운드에서라도 결함이 발견되면 원인이 되는 생성/빌드 코드를 수리해 `report/final.docx`와 `report/final.pdf`를 재생성한 뒤 반드시 Round 1부터 다시 시작한다.**

1. **Round 1 — 22-Point 자동 하드 게이트 (`python scripts/audit_report_quality.py` & `--selftest`)**:
   - 내부적으로 `verify_pipeline_all.py`(Gate 18), `check_numbers.py --ignore-small-ints`(Gate 19, 불일치 숫자 0건), `verify_citations.py`(Gate 20, 논문 DOI/PMID 실재성 온라인 대조), 마크다운 원고–DOCX 문단 동기화(Gate 21), `verify_skill_numbers.py`(Gate 22, 스킬 수치·절별 `ref.` 분량 대조) 및 17개 서식·금지표현·조사 결합 파일명 차단·단일문단 카드·표 출처 규약·단독 동적 `PAGE` 푸터·쪽수·과학 팩트 게이트를 일괄 실행한다. 모든 Python 스크립트는 한국어 Windows `cp949` 콘솔에서도 깨지지 않도록 상단에 `sys.stdout.reconfigure(encoding="utf-8")` 가드를 유지해야 한다.
   - **종료 조건**: 반드시 `SUMMARY: 22/22 PASSED, 0 FAILED` (종료 코드 `0`)가 출력되어야 한다.
   - **검사기 수정 절대 금지**: 통과가 어렵다는 이유로 `scripts/audit_report_quality.py`, `scripts/check_numbers.py`, `scripts/verify_citations.py`, `scripts/verify_skill_numbers.py`를 수정·약화·우회하는 행위를 엄격히 금지한다. 고쳐야 할 대상은 항상 보고서이지 검사기가 아니다.
2. **Round 2 — 토큰 효율적 레이아웃 및 최신 PDF 확인**:
   - `final.pdf`가 `final.docx`보다 최신 시각인지(Gate 01) 및 총 쪽수가 `<= 20쪽`(목표 16~18쪽, Gate 15)인지 확인한다. 표 분할이나 그림 겹침이 의심되는 페이지만 선택적으로 렌더링해 육안 확인한다.
3. **Round 3 — 16개 항목 비판적 심사자 자가 점검 (Hostile Reviewer Pass)**:
   1. 요약 2문단에 질환(`MONDO_0005148`)–표적(`PPARG`)–구조(`5Y2O`/`2XKW`)–7개 모델–최종 5종–REINVENT 1·2차–예측 경계가 모두 들어 있는가?
   2. 모든 표(7개)와 그림(10개) 앞뒤로 `도입 -> 시각자료 -> 핵심 해석·한계` 리듬이 지켜지고 연속 그림이 0건인가?
   3. 표·그림 숫자를 줄글로 지루하게 재나열하지 않고 문단당 2~3문장으로 간결하게 작성되었는가?
   4. 천 단위 쉼표 정수(`2,897,819`)를 일관되게 사용하여 `check_numbers.py` 미일치 숫자가 0건인가?
   5. `Tox21 GNN`(활성 확률)과 `MoLFormer-XL`(대조군 코사인 유사도)의 의미가 혼동 없이 분리되었는가?
   6. Consensus 상위 30종 정렬 규칙(`7`종/`168`종)과 비합산 원칙이 정확히 서술되었는가?
   7. Stage 7 총 32종 중 `CHEMBL2373953`의 RDKit 3D 임베딩 실패(`embed_failed`)와 입체 충돌 10건이 REINVENT 1차(`REINV_044`)와 섞이지 않았는가?
   8. 최종 5종 3중 도킹 필터(`Aff <= -6.0`, `CNN Pose Score >= 0.70`, `CNN Affinity >= 6.0`)와 표 4 대조군 미측정 칸(`—`)이 정확한가?
   9. 그림 4(3D 도킹 포즈, 재도킹 `RMS 0.98 Å`)와 그림 6(19개 잔기 접촉 행렬: `SER289/HIS323/TYR473` 대 `CYS285/ILE341/GLU259/SER342`)이 구조적으로 해석되었는가?
   10. `CHEMBL184599` 골격이 시아노피라졸린-하이드록시아다만탄으로 정확히 표기되고 `이미다졸린` 오기나 광학회전 `(+)`/`(-)` 임의 부여가 없는가?
   11. 수용해도(`logS`) 해석에서 `CHEMBL184599`(`-1.94`)·`CHEMBL5314241`(`-2.02`)이 양호하고 `CHEMBL358058`(`-3.22`)·`CHEMBL142221`(`-3.36`)이 상대적으로 낮다고 올바르게 서술했는가?
   12. REINVENT4 1차(`3`종 Seed, `49`종, `CHEMBL5314241` 편중 `0/10` `hERG > 0.2` 탈락)와 2차(RL 미적용 `5`종 Seed, `184`종, 전수 ADMET `60/184 = 32.6%`)가 명확히 분리되었는가?
   13. `REINVX_096`/`173`(`Vina` 소폭 약화 vs `3D CNN` 향상)과 `REINVX_140`(세 지표 모두 개선)이 정확히 구분되었는가?
   14. 본문·캡션·표 셀 내부에 `.csv`/`.py` 파일명, 헥스 색상 코드(`#...`), `alpha=`, 화살표(`->`, `→`), 캡션 패널 문자 중복(`(b)` 2회)이 0건인가?
   15. 7절 참고문헌 9건에 논문 DOI URL과 콜론 붙은 `PMID:`가 모두 포함되고 본문 `[1]`–`[9]`에 100% 인용되었는가?
   16. 최종 응답에 완료 체크리스트(`22/22 PASS`, 실측 쪽수·`11pt`, 수리 라운드 요약, 공지 필수 요건 매핑)를 포함했는가?

## 6.2. 진전 규율, 에스컬레이션 사다리 및 실패 복구 경로 (Escalation Ladder & Operational Discipline)
- **편집 스래싱(Edit Thrash) 및 Rate-Limit 방지**: 긴 스크립트나 원고를 수정할 때 8~10줄씩 좁게 끊어 읽지 말고 **대상 주변 100줄 이상을 한 번에 넓게 읽은 뒤 방금 읽은 문자열을 그대로 복사**해 매칭한다. 같은 부분 수정이 2회 실패하면 조각 매칭을 멈추고 문단·함수 블록 전체를 교체한다. 부분 문구 수리 시에는 에이전트가 도구를 수십 번 호출하게 두지 말고 **교체할 텍스트만 생성받아 반영하는 Text-Only 정밀 수리 패턴**을 우선 사용한다.
- **무진전 반복 금지 및 6단계 에스컬레이션 사다리**: 루프 횟수에 임의 상한은 두지 않되, 직전 사이클과 실패 게이트 목록이 완전히 동일한 **무진전 사이클이 2회 연속 발생하면 즉시 방법을 바꾼다**: ① 100줄 이상 넓게 다시 읽기 → ② 조각 대신 블록 전체 교체 → ③ `experiment/` 원자료에서 수치 재도출 및 상류 스크립트 점검 → ④ 실패한 단일 검사기(`check_numbers.py` 또는 `verify_citations.py`)만 단독 실행해 실제 추출 문자열을 글자 단위로 대조 → ⑤ `step7_generate_figures.py`부터 깨끗하게 재생성 → ⑥ 다른 실패 게이트를 먼저 해결한 뒤 복귀.
- **일시적 오류 대기 및 표 파싱 복구**: API 속도 제한(429)·일시적 네트워크 지연은 중단 사유가 아니므로 지수 백오프(30초 → 1분 → 2분) 후 완료된 작업을 보존한 채 이어서 재개한다. 렌더링된 DOCX/PDF 표 검증 시에는 `python-docx`/PyMuPDF를 우선 사용하고, 구조 손실 시 로컬 **Unstructured**(`partition_docx`/`partition_pdf`)로 복구해 원자료 CSV와 대조한다. 3회 완전 복구 패스 후에도 해결되지 않는 불가피한 환경 차단 시에만 `experiment/reproduction_log.md`에 시도한 모든 경로와 미해결 게이트를 정직하게 기록하고 보고한다.
