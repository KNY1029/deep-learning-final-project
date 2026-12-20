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
- **모델 스펙과 실행 설정의 엄격 구분**: 2026-12-20 기준 [Upstage Solar Pro 4 공식 문서](https://console.upstage.ai/docs/models/solar-pro-4), [Solar Mini 4.5 문서](https://console.upstage.ai/docs/models/solar-mini-4-5), [Reasoning 가이드](https://console.upstage.ai/docs/capabilities/generate/reasoning)에 따르면 두 모델의 API 상한은 입력 컨텍스트 512K·출력 128K이며 `low`, `medium`, `high`, `xhigh`, `max`를 지원한다(`none`/`minimal`은 reasoning 비활성화). Upstage API는 `reasoning_tokens`와 본문 `content_tokens`를 출력 예산(`max_tokens`) 안에서 합산 소모하므로, 표 7개·그림 10개·참고문헌 11건을 포함한 학술 보고서 생성 시 추론 토큰 과소비에 따른 본문 잘림을 막고 22개 품질 게이트를 안정적으로 통과하도록 **`solar-pro4` + `reasoning_effort: low` (`max_tokens >= 32768`)**를 본 프로젝트의 표준 실행 설정으로 고정한다(Mini 4.5는 비교 대상 모델이며 본 프로젝트 생성에 사용하지 않음). 저장소 루트의 `opencode.json`은 스킬 탐색 경로(`./skill`)만 지정하므로 실제 실행 시 선택된 모델·추론 강도·토큰 사용량은 CLI 또는 API 응답 메타데이터로 확인해 기록한다.
- **독창적 문장으로 전체 분석 구조와 결론 재현 (Blind-Draft Principle)**: 재현 실행 시 기존 `report/final.docx`, `report/final_report_solar_pro4.md`의 저장된 문장은 물론 **이 `SKILL.md` 안의 안내 문장도 그대로 복사하지 말고**(재현 전 기존 제출본은 출력 경로 밖에 읽기 전용으로 보존), **`experiment/` 원자료에서 직접 새로운 한국어 학술 문장을 작성**한다. 동시에 필수 절 계층(`1.` ~ `8. 참고문헌 (References)`, `6. 종합 결론`, 및 `2.1.` ~ `7.2.`), 7개 Booktabs 표 스키마(5.1절), 10개 고해상도 그림과 `(a)`/`(b)` 캡션(5.2절), 번호 매긴 참고문헌 `1.`–`11.`(DOI·PMID 포함)를 엄격히 보존하며, 제출본 기준 **20쪽 이하**(본문 `11.0pt` 고정, 실측 기준 약 16~19쪽)를 유지한다.
- **아키텍처·모델 수 불변량 및 공식 모델 출처 (Model-Count Invariant & Official Repositories)**: 보고서 제목·요약·3절·표 2 전반에서 항상 **`선별·평가 6개 모델과 생성 1개 모델(총 7개)`**로 일관되게 지칭하며, ADMET-AI, GCN, GAT, AttentiveFP, MoLFormer-XL, GNINA의 여섯 모델과 REINVENT4 Mol2Mol 생성 모델을 구분한다. 아키텍처 종류 수를 임의로 묶지 않으며, 각 모델의 실제 아키텍처를 개별 기술한다:
  1. `ADMET-AI` (`Chemprop` 방향성 메시지 전달 신경망 `D-MPNN` + RDKit 기술자 결합 `MLP`; 절대 그래디언트 부스팅으로 오기 금지) — `https://github.com/swansonk14/admet_ai`
  2. `Tox21 GNN 3종` (`GCN`, `GAT`, `AttentiveFP` 그래프 신경망, `NR-PPAR-gamma` 활성 확률) — `https://github.com/awslabs/dgl-lifesci`
  3. `IBM MoLFormer-XL` (화학 언어 트랜스포머, 768차원 임베딩 대조군 코사인 유사도) — `https://huggingface.co/ibm/MoLFormer-XL-both-10pct`
  4. `GNINA v1.3.3` (3D CNN 구조 기반 도킹) — `https://github.com/gnina/gnina` 및 `REINVENT4 Mol2Mol` (시퀀스 기반 생성 사전학습 모델, Mol2Mol 유사도 샘플링) — `https://github.com/MolecularAI/REINVENT4`
- **수치·식별자·인용 날조 절대 금지**: 모든 후보 수, 화학 식별자(`CHEMBL...`, `REINVX_...`), 도킹 점수, ADMET 확률, 잔기 번호, DOI, `PMID:`는 반드시 `experiment/*.csv`, `experiment/*.json`, `experiment/docking/`에서 직접 읽어야 하며 기억에 의존해 추측하지 않는다.
- **중간 산출물 정합성 감사와 전체 파이프라인 실행의 구분**: `scripts/verify_pipeline_all.py`는 저장된 중간 CSV들의 행 수·집계·필터 재계산 일치를 확인하는 읽기 전용 정합성 감사이며, 290만 개 ChEMBL 원시 데이터 추론이나 GPU 도킹을 다시 실행하지 않는다. 반면 `scripts/step7_generate_figures.py`는 저장된 `experiment/` 산출물로부터 10종의 300-DPI 그림을 결정론적으로 재생성한다.
- **수동 편집 금지 & 표적 수정 모드 (Never Hand-Edit DOCX & Targeted Revision Mode)**: `report/final.docx`를 사람이 직접 열어 수동 편집하지 않는다. 문체·레이아웃·쪽수·해석 수정이 필요하면 이 `SKILL.md` 또는 생성/빌드 스크립트를 고친 뒤 재생성한다. 사용자가 기존 보고서의 특정 항목만 부분 수정하라고 요청한 경우에는 현재 산출물을 기준선으로 삼아 승인된 항목만 정밀 수정(Text-Only 치환 패턴 활용)하고 나머지 검증된 구성과 서식을 보존한다.
- **원자료–문장 역추적 감사 (Source-to-Sentence Audit)**: 숫자를 고치거나 문단을 축약할 때마다 해당 수치가 나온 CSV 행과 인접한 표·그림 캡션을 함께 다시 읽어 주체(부모 vs 유도체), 조건(1차 vs 2차, `5Y2O` vs `2XKW`), 지표(`Vina Affinity` vs `CNN Pose Score` vs `CNN Affinity`), 통과 건수를 대조한다. 특히 **문단 축약("줄이기") 요청 시에는 절대 자유 재작성하지 말고 불필요한 문장만 삭제**하며, 원본에 없던 새 숫자·새 논문 인용·새 화학 용어를 단 하나도 추가하지 않는다.

---

# 1. 저장소 탐색, 보조 스킬 표준 및 시각화 재생성 (Run First)
1. `README.md`와 `기말고사_공지_원문.md`를 읽어 저장소 구조(`experiment/`, `scripts/`, `skill/`, `report/`, `docs/`)와 필수 평가 기준(본문 `11pt`, `<= 20쪽`, 필수 포함 4대 항목 + 모델 다양성 + 화학 공간 확장)을 확인한다.
2. `python scripts/verify_pipeline_all.py`를 실행하여 `DATA INTEGRITY AUDIT: ALL PASS`를 먼저 확인한다. 누락 파일이나 수치 불일치가 있으면 보고서를 작성하지 말고 원인 파일명을 즉시 보고한다.
3. 필요 시 `python scripts/step7_generate_figures.py`를 실행하여 `experiment/figures/` 아래 **10종의 300-DPI PNG 시각화 그림**(`fig1_`–`fig10_`)이 오류 없이 생성되는지 확인한다.
4. `experiment/attempt_log.md`를 읽어 파이프라인 구축 및 검증 과정에서 발생한 **8건의 실제 시행착오·원인 진단·개선 조치·적용 결과**를 확인하고 7.1절 표 7에 반영한다.
5. `experiment/references_verified.json`을 열어 검증된 **11개 공식 DB·원 논문 서지정보(정확한 저자, 연도, 저널, DOI URL, `PMID:`)**를 확인한다. 참고문헌의 DOI나 `PMID:`를 절대 기억으로 지어내지 않는다.

## 1.1. 단계별 동봉 보조 스킬 및 필수 품질 표준 (Bundled in `skill/`)
이 저장소의 `skill/` 폴더에는 4개의 보조 스킬(`skill/scientific-visualization/SKILL.md`, `skill/scientific-writing/SKILL.md`, `skill/humanizer/SKILL.md`, `skill/docx/SKILL.md`)이 함께 동봉되어 있다. 각 단계에서 아래 핵심 표준을 적용한다.

| 작업 단계 | 저장소 동봉 보조 스킬 (`skill/`) | 핵심 필수 표준 (Distilled Mandatory Standard) |
|---|---|---|
| **1. 데이터·문헌 사전 감사** | *(내장 게이트 — 2절)* | `counts.csv`, `audit.csv`, `failed_admet_rows.csv`, `step4~6_*.csv`, `references_verified.json`의 행 수·식별자·실패 사유(`invalid_smiles` 15건, `embed_failed` 1건, 입체 충돌 10건, REINVENT 1차 `0/10` 대 2차 `60/184`)를 교차 검증한다. |
| **2. 분석 및 10종 시각화** | `skill/scientific-visualization/SKILL.md` | 300 DPI, `layout="constrained"`, `despine`(히트맵·구조 카드 제외 상·우측 축선 제거), 색맹 안전 Okabe-Ito 팔레트 일관 유지, `py3Dmol` 3D 도킹 포즈 및 청록색 Bemis–Murcko 골격 강조 포함, 생성된 PNG의 라벨 겹침·잘림 0건 육안 확인, 페이지 내 최소 글자 실효 크기 `>= 4.0pt` 하한 준수. |
| **3. 과학적 서술 리듬** | `skill/scientific-writing/SKILL.md` | 모든 표·그림 전후로 **`도입(1~2문장) -> 시각자료/표 -> 핵심 해석 및 한계(2~3문장)`** 리듬 준수; 표·그림이 이미 보여주는 숫자를 줄글로 장황하게 반복 나열하지 않는 **시각 중심 간결 서술(Visual-First Concise Prose)** 적용; 1~6절 본문은 자기완결적으로 서술하고 시행착오 이력은 7.1절 표 7에만 정리. |
| **4. 문체 정제 (Humanizer)** | `skill/humanizer/SKILL.md` | 과장 수식어(`100%`, `완벽한`, `순수한`, `입증된`, `확정된`, `역대급`, `성공적으로`, `대폭`), 어색한 번역투·비학술 표현(`불구하고`, `구조가 두드러진다`, `엄격 7종`, `엄격 ADMET`, `교훈`, `Lesson Learned`, `향후 계획`), 수업 메타 발언(`수업 예시`, `과제 배점`, `수업자료에서`), 기계적 화살표(`->`, `→`), 프롬프트 누수 문구와 과도한 줄표를 정리한다. 불필요한 방어적 부정형(`~이며 ~하지 않는다`, `~일 뿐 ~가 아니다`) 반복을 피하고 각 지표의 실제 정의와 적용 범위를 긍정문 중심으로 직접 서술한다. 음성·실패 결과, 모델 적용 범위와 과학적 한계는 연구 기록에 맞게 명시한다. |
| **5. DOCX 조판 및 타이포그래피** | `skill/docx/SKILL.md` | `Normal` 스타일과 모든 본문·카드 run에 **맑은 고딕 `11.0pt`** 명시 고정; 여백 `0.65"`, 먹색/진회색 제목(`#1A1A1A`/`#2D3748`), `#E8EAED` 표 헤더 + `#FFFFFF` 본문(`<= 6`열, 세로선·줄무늬 금지), 헤더 셀 `keep_with_next=True`, 전 행 `w:cantSplit`, 캡션 `keep_together=True`, 카드 좌측 정렬(`left_indent=0`), 중앙 쪽번호 푸터 적용. |
| **6. 22-Point 자동 검증** | *(내장 게이트 — 6.1절)* | `python scripts/audit_report_quality.py` 실행(`verify_pipeline_all.py` + `check_numbers.py` 불일치 0건 + `verify_citations.py` DOI/PMID 실재 확인 + 원고-DOCX 문단 동기화 + `verify_skill_numbers.py` 스킬 수치·분량 대조 + 17개 서식·팩트·쪽수 게이트 = **`22/22 PASS`**), PDF 레이아웃 확인 및 16개 항목 심사자 자가 점검 완료. |

---

# 2. 작성 전 필수 증거·과학 팩트 감사 게이트 (Pre-Writing Evidence & Fact Gate)

## 외부 검토 후 확인한 의미·구조 정합성 규칙

### 두 번째 독립 검토 후 정정 사항
- CHEMBL1077087의 고리 내 C=C는 두 개이며 hexahydronaphthalene carboxylic acid로 설명한다. 구조명 출처는 PubChem CID 45380212이다.
- 그림 2의 전체 LogP 범위는 약 -1.81~4.38이다. 0~4는 전체 범위가 아니다.
- 184종은 전수 ADMET 평가했고, 통과 60종 중 QED 상위 10종만 도킹·GNN·MoLFormer 점수 평가를 했다. 전체 184종 또는 60종의 도킹이나 927종 기준 백분위 Consensus 재실행을 주장하지 않는다. 과도한 전체 파이프라인 재검증 표현 대신 이 범위를 직접 설명한다.
- ChEMBL 최종 5종은 5Y2O의 3중 기준으로 선정했다. 선정 후 수행한 2XKW에서는 동일 기준 통과가 2/5이며 CHEMBL358058·CHEMBL142221만 통과한다. CHEMBL5314241은 Affinity, CHEMBL184599는 CNN Pose Score, CHEMBL1077087은 CNN Affinity가 기준에 미달한다. 두 구조가 5종 모두를 지지하거나 공동 선정했다는 표현을 피한다. 표 7·결론에도 동일하게 제한한다.
- GCK는 리간드 결합 구조 PDB 1V4S가 존재한다. 동등 조건의 PDB·ChEMBL 집계와 승인 대조약 수 비교를 하지 않았으므로 구조가 제한적·데이터가 작음·약물이 적음 같은 상대 우열을 쓰지 않는다. PPARG 선택은 이 프로젝트에서 활용한 Pioglitazone·Rosiglitazone 대조군과 5Y2O 고해상도 공결정 구조의 활용성으로 설명한다. Open Targets 수치·순위는 선정 기록값이며 당시 원 응답은 보존하지 못했다는 한계를 숨기지 않는다.
- 자원 설명은 실제 코드·설정에서 확인된 GNINA GPU 실행 옵션, REINVENT CPU sampling 설정과 단계별 대상 축소로 제한한다. 대규모 ADMET 후 927종에서 GNN·MoLFormer를 평가하고 30종만 도킹한 것은 계산량 제한 방식이다. 실행 당시 하드웨어·VRAM·메모리·시간을 추측하지 않는다.
- 도킹 13→11→5는 Affinity, CNN Pose Score, CNN Affinity를 순서대로 누적 적용한 집계이며 각각 독립 기준의 통과 건수로 설명하지 않는다.


`experiment/report_semantic_evidence.json`은 CSV의 도킹 기준 재적용, RDKit SMILES 부분구조·입체화학 검사, 포즈의 잔기별 최소 중원자 거리 재계산으로 생성한 근거다. `scripts/verify_report_semantics.py`는 매번 원자료에서 이를 재계산하고 보고서 서술과 대조한다. 다음 규칙이 과거 원고의 잘못된 서술보다 우선한다.

- CHEMBL358058과 CHEMBL142221은 cyclohexanone과 bridged tricyclic alcohol의 구조를 가진 거울상 입체이성질체 쌍이다. 두 부분은 exocyclic alkene으로 연결되고 vinyl 치환기를 가지며 Murcko 코어는 중원자 17개다. 두 분자에는 carboxylic acid가 없고 decalin 골격으로 설명하지 않는다. CHEMBL1077087의 골격명과 구분한다.
- REINVENT4 2차 상위 10종은 ADMET 기준 통과와 재평가 완료가 10/10이며, 초기 ChEMBL과 동일한 3중 도킹 필터 통과는 5/10이다. 통과 ID는 REINVX_081, REINVX_035, REINVX_096, REINVX_173, REINVX_140이다. 요약·표 5·5.2절·결론·표 7에서 이를 일관되게 구분하며, 생성물에 초기 927종 백분위 선별까지 재적용하여 전원 통과했다는 주장을 하지 않는다.
- 그림 3(a)는 파란 원 25종과 최종 별표 5종을 합쳐 Consensus 상위 30종을 나타낸다. 세로 점선만 x=0.70이며 y축은 MoLFormer 원시 코사인 유사도이다. 그림 3(b)의 최종 후보 백분위 범위는 반올림하여 0.61–0.93이다.
- 그림 8(a)의 항목은 QED, HIA_Hou, Bioavailability_Ma, DILI, hERG, AMES, ClinTox이다. QED는 계산 기술자이고 나머지는 예측값이다. 용해도는 그림 8(b)와 표 6의 ADMET-AI 예측 logS이며 실험 측정값으로 쓰지 않는다. hERG 위험도 값과 기준까지의 안전 마진을 혼동하지 않는다. CHEMBL358058의 hERG 예측 위험도가 가장 낮다는 사실을 모든 독성 항목이 가장 낮다는 주장으로 확대하지 않는다.
- CHEMBL5314241은 SER289, TYR327, HIS449 주변에도 근접 접촉한다. 나머지 네 후보의 CYS285, ILE341, LEU330, GLU259, SER342 주변 접촉과 구분한다. 접촉 거리만으로 수소결합·작용제 활성·부모 결합 모드 보존을 확정하지 않는다.
- CHEMBL5314241 카드에서 1차 생성 탐색은 5.1절로 참조한다. ChEMBL 37 사용 버전과 Zdrazil 논문의 제목·발행연도를 구분한다. GCK UniProt은 P35557이며 참고문헌 RCSB 항목에 5Y2O와 2XKW 링크를 모두 포함한다.


보고서 작성 전 아래 7가지 과학적 사실 경계를 원자료와 대조한다(Gate 16–22 강제 검증 대상). `docs/` 문서와 `experiment/` CSV/JSON이 다를 경우 **항상 `experiment/` 원자료를 최우선**으로 삼는다.

1. **단계별 후보 수 및 산술 일치 (`counts.csv`, `audit.csv`, `failed_admet_rows.csv`)**:
   - `Stage 0` (`2,897,819`) = `Stage 1` 유효 `status == 'ok'` (`2,897,804`) + `invalid_smiles` 실패 (`15`건; 육플루오린화 인산염 `F[PH](F)(F)(F)(F)F`, 아르신 `F[AsH](F)(F)(F)(F)F` 등 RDKit 원자가 파싱 불가 사례 — 절대 `플루오린화 황`이나 `P[PH]...`로 오기하지 말 것).
   - `Stage 1` (`2,897,804`)에서 `Stage 4` 저독성(`1,720`)까지의 누적 제거율은 **`99.94%`**(직전 `Stage 3` `532,797` 대비 통과율 `0.32%`)이다. 근거 없는 어림수(`99.8%` 등)를 쓰지 말고 `check_numbers.py`가 검증할 수 있는 정확한 비율만 기재한다.
   - `Stage 5` Bemis–Murcko 골격 대표 수(`927`종, `747`개 고유 골격)는 `audit.csv`의 `selected_representative == True` 행 수와 정확히 일치해야 한다.
2. **비합산 다중 모델 Consensus 선별 규칙 (`step4_merged_927.csv`, `step4_consensus_top30.csv`)**:
   - `Tox21 GNN 3종`(`GCN`, `GAT`, `AttentiveFP`)은 `NR-PPAR-gamma` 활성 확률을 출력하고, `IBM MoLFormer-XL`은 대조 약물(`Pioglitazone`, `Rosiglitazone`)과의 **768차원 임베딩 코사인 유사도**를 출력한다. 물리량과 단위가 다른 원시 점수를 절대 합산하지 않으며, `MoLFormer-XL` 유사도를 PPARG 활성 확률로 혼동 서술하지 않는다.
   - 927종 내 모델별 백분위 순위(`0~1`, 높을수록 우수, 상위 30% = `pct_rank >= 0.70`)에서 4개 모델 모두 상위 30%에 진입한 분자는 **`7`종**, 3개 이상 진입한 분자는 **`168`종**이며, `(models_in_top30pct 내림차순, min_pct_rank 내림차순, median_pct_rank 내림차순, chembl_id 오름차순)` 정렬로 상위 `30`종을 선별했다(30종 전원이 4개 모델 모두 상위 30%인 것이 아님).
3. **GNINA 도킹 검증, 양성 대조군 선정 근거, 전처리 실패 분리 및 3중 필터 (`step5_gnina_results.csv`, `step5_final_priority_candidates.csv`, `step5_cross_docking_2xkw.csv`)**:
   - **양성 대조군 선정 근거**: `Pioglitazone`은 임상 승인된 `thiazolidinedione (TZD)` 계열 `PPARG` 완전 작용제이자 주 수용체 구조 `PDB 5Y2O`의 공결정 리간드(`8N6`)이므로 결정 포즈 재현성 검증의 직접 기준점이 되며, `Rosiglitazone`은 동일 `TZD` 계열의 두 번째 임상 승인 `PPARG` 작용제로서 `MoLFormer-XL` 임베딩 유사도와 `5Y2O`·`2XKW` 도킹 점수의 외부 기준점을 제공한다.
   - 도킹 대상은 후보 `30`종 + 양성 대조군 `2`종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`) = **총 `32`종**이며, 이 중 **총 `31`종(후보 `29`종 + 대조군 `2`종)**이 정상 완료되었다. 결정 리간드 `8N6` 대비 재도킹 포즈 각 중원자에서 결정 리간드의 최근접 중원자까지 잰 거리들의 제곱평균제곱근(one-way nearest-heavy-atom RMS)은 **`0.95 Å`**이다(원자 일대일 대응과 대칭성을 보정한 표준 RMSD와 구분되는 단방향 지표). 재도킹 포즈에서는 `SER289`, `TYR327`, `HIS449`, `TYR473` 주변의 극성 접촉도 관찰된다(`-7.62 kcal/mol`, `CNN Pose Score 0.9496`, `CNN Affinity 7.470`).
   - 후보 `30`종 중 `29`종이 완료되었고 `CHEMBL2373953` `1`종은 도킹 전 **RDKit 3D 컨포머 임베딩 실패(`embed_failed`)**로 제외되었다. 완료된 후보 `29`종 중 `10`종에서 입체 충돌(`Aff > 0`)이 관찰되었다. 3.2절은 ChEMBL 도킹만 다루고 REINVENT4 생성물과 1차 실패 사례는 5절에서 설명한다.
   - 최종 우선 검토 후보 `5`종(`CHEMBL5314241`, `CHEMBL358058`, `CHEMBL142221`, `CHEMBL184599`, `CHEMBL1077087`)은 `Vina Affinity <= -6.0 kcal/mol`(`13`종), `CNN Pose Score >= 0.70`(`11`종), **`CNN Affinity >= 6.0`(`5`종)**의 3중 필터를 모두 통과한 집합이며, 두 번째 Human WT 구조인 `PDB 2XKW`(`2.02 Å`) 교차 도킹 결과를 함께 보고한다. 표 4에서 대조군 2종의 미측정 파이프라인 `QED` 및 `DILI / hERG` 칸은 임의 숫자를 넣지 않고 `—`로 표기한다.
4. **포켓 아미노산 잔기 접촉 양상 및 화학 골격 영문 표준 표기**:
   - `PDB 5Y2O` 포켓 접촉 행렬(그림 6)에서 `Pioglitazone`은 `SER289`(`2.6 Å`), `TYR327`(`2.7 Å`), `HIS449`(`2.8 Å`), `TYR473`(`2.9 Å`)의 `TZD` 전형적 극성 네트워크에 결합한다. CHEMBL5314241의 SER289·TYR327·HIS449 근접 접촉을 별도로 설명하며, 나머지 네 후보의 접촉은 `CYS285`, `ILE341`, `LEU330`, `GLU259`, `SER342`, `ARG280` 중심의 arm II/β-sheet 서브포켓과 비교한다. REINVENT4 유도체는 별도 생성·평가 절인 5절에서 다룬다.
   - **화학 골격·부분구조 명칭은 한글 음차 대신 영어 화학명으로 통일한다**: `CHEMBL5314241`은 `methoxy-hydroxypyridine` 및 `bicyclic diamine carboxylic acid` 골격, `CHEMBL184599`는 **`cyanopyrazoline-hydroxyadamantane`** 골격(절대 `imidazoline`이나 한글 음차로 표기하지 말 것), `CHEMBL1077087`은 **`hexahydronaphthalene carboxylic acid`** 골격(`C1=CC2CCC=CC2CC1`; 절대 `simple cyclohexene`이나 한글 음차로 표기하지 말 것)으로 서술한다.
   - `CHEMBL358058`과 `CHEMBL142221`은 실험적 광학회전 측정값이 없는 **거울상 입체이성질체 쌍(enantiomeric pair)**이므로 임의의 `(+)`/`(-)` 부호를 붙이지 않는다. 수용해도(`Solubility_AqSolDB`)는 `CHEMBL184599`(`-1.94 logS`)와 `CHEMBL5314241`(`-2.02 logS`)이 가장 양호하고 `CHEMBL358058`(`-3.22 logS`), `CHEMBL142221`(`-3.36 logS`)이 상대적으로 낮은 편이다. REINVENT4 유도체의 용해도는 5.2절의 `표 6` `QED / logS` 열과 그 해설 문단에서 비교한다.
5. **REINVENT4 1차·2차 실행 엄격 분리 및 도킹 지표별 변화 구분 (`step6_reinvent_*.csv`)**:
   - `REINVENT4`는 시퀀스 기반 생성 사전학습 모델(`Mol2Mol` 유사도 샘플링)이다. 보고서에서는 이 아키텍처를 긍정문으로 직접 정의하고 다른 생성 아키텍처와의 부정형 비교를 덧붙이지 않는다.
   - **1차 탐색**: 3종 Seed(`CHEMBL5314241` 17종, `CHEMBL358058` 16종, `CHEMBL142221` 16종)로 `49`종 생성 → `QED` 상위 10종(전원 부모 `hERG 0.183`이던 `CHEMBL5314241` 파생) 사후 평가 결과 **`0/10` 전원 `hERG > 0.2` 탈락**(`hERG` 10/10, `ClinTox` 5/10, `DILI` 3/10, `AMES` 1/10; 도킹 범위 `-7.58 ~ +15.25 kcal/mol`, `REINV_044` 입체 충돌 1건). 5.1절에서 이 원인 진단은 표 5 전후로 한 번만 명확히 서술하고 그림 9 뒤에서 같은 원인을 중복 설명하지 않는다.
   - **2차 확장**: RL 최적화 추가 없이 **5종 전체 Seed로 `Mol2Mol` 샘플링을 `184`종으로 확장한 뒤 184종 전수에 ADMET-AI 스크리닝을 선적용하여 7종 ADMET 기준 통과 `60/184`(`32.6%`) 확보**(`엄격 7종` 같은 비학술 표현 금지) → ADMET 통과 상위 10종 재평가 완료(10/10), 동일 3중 도킹 필터 통과 5/10.
   - **도킹 지표 구분**: `REINVX_096`(`-7.66`)과 `REINVX_173`(`-7.40`)은 부모 `CHEMBL358058`(`-7.77`) 대비 **`Vina Affinity`는 소폭 약화**되었으나 **`CNN Pose Score`(`0.9095`, `0.9004` vs 부모 `0.8671`)와 `CNN Affinity`(`6.756`, `6.706` vs 부모 `6.394`)가 향상**된 사례이며, 세 도킹 지표가 모두 개선된 것은 `REINVX_140`(`-7.30 / 0.8247 / 6.845` vs 부모 `CHEMBL184599` `-6.69 / 0.7155 / 6.235`)이다.
6. **질병 식별자 및 Open Targets 점수 정의 (`target_selection.json`)**:
   - 제2형 당뇨병의 식별자는 **`MONDO_0005148`**(질병 식별자 `MONDO ID`; 절대 `EFO ID`로 표기하거나 식별자 코드를 누락하지 말 것)이다. Open Targets `0.861`(`PPARG`)과 `0.868`(`GCK`)은 유전학·약물·문헌 등 다중 근거를 통합한 **종합 연관 점수(overall association score)**로 긍정문으로 직접 정의하며, 불필요한 `~이며 ~로 해석하지 않는다` 식의 부정문을 덧붙이지 않는다.
   - **비교 후보 집합 선정 근거와 최종 표적 선택 근거를 분리한다**: `experiment/target_selection.json`의 `candidate_comparison`과 `docs/deep-learning_step1_target_selection.md` 3절을 함께 확인한다. 2.1절 첫 문단에서 Open Targets 상위 연관 표적 중 소분자 표적 적합성과 리간드 결합 3D 구조 확보를 비교 기준으로 삼았음을 설명하고, 더 높은 순위의 `KCNJ11`·`ABCC8`을 GNINA 소분자 도킹 적합성 기준에서 제외한 뒤 `GCK`·`PPARG`를 비교군으로 구성한 이유를 간결히 밝힌다. 이어서 두 비교군의 점수(`GCK 0.868`이 수치상 근소하게 높으나 — `불구하고` 사용 금지), 이 연구에서 활용한 승인 양성 대조군과 고해상도 공결정 구조를 근거로 `PPARG`를 최종 표적으로 정한 근거를 설명한다.
7. **참고문헌 11건 전수 실재성, DOI/`PMID:` 표기 및 본문 `(저자, 연도)` 인용 규칙 (`references_verified.json`)**:
   - `8. 참고문헌 (References)`의 `1.`–`11.` 항목은 반드시 `experiment/references_verified.json`의 서지정보를 그대로 사용하여 논문 8건(`4.`–`11.`)의 **정확한 `https://doi.org/...`와 콜론이 붙은 `PMID:<번호>`**(`PMID:37933841`, `PMID:38913862`, `PMID:34693143`, `PMID:34108002`, `PMID:38383444`, `PMID:14662691`, `PMID:19073651`; 7번 Ross 2022는 Nature Machine Intelligence DOI `10.1038/s42256-022-00580-7`)를 빠짐없이 기재해야 Gate 20(`verify_citations.py`)을 통과한다.
   - **본문·표 내 대괄호 숫자 인용(`[1]`, `[5][7][8][9]` 등) 전면 금지**: 데이터베이스(`Open Targets`, `UniProt`, `RCSB PDB`)는 본문에서 이름과 공식 식별자(`MONDO_0005148`, `P37231`, `PDB 5Y2O`, `PDB 2XKW`)로 직접 부르고, 외부 논문 8편만 꼭 필요한 핵심 소개 위치에 **`(Zdrazil et al., 2024)`, `(Swanson et al., 2024)`, `(Li et al., 2021)`, `(Ross et al., 2022)`, `(McNutt et al., 2021)`, `(Loeffler et al., 2024)`, `(Nesto et al., 2003)`, `(Loke et al., 2009)`**처럼 대소문자를 정확히 지킨 `(저자, 연도)` 괄호 형식으로 간결하게 인용한다(Gate 05 & Gate 12).
   - **TZD 계열 부작용 서술의 근거 인용**: 2.1절에서 기존 `TZD` 계열 `PPARG` 작용제의 부작용을 언급할 때는 체액 저류·울혈성 심부전 위험에 `(Nesto et al., 2003)`을, 골절 위험 증가에 `(Loke et al., 2009)`를 각각 붙여 서술한다. 두 문헌 모두 `references_verified.json`의 `10.`·`11.` 항목(DOI·`PMID:` 포함)을 그대로 사용하며, 출처 없는 임상 주장을 남기지 않는다.
---

# 3. 통제 용어, 금지 표현 및 문체 위생 규칙 (Controlled Terminology & Prose Hygiene)
- **일관된 표준 용어**: `종합 연관 점수(overall association score)`, `거울상 입체이성질체 쌍(enantiomeric pair)`, `cyanopyrazoline-hydroxyadamantane`, `methoxy-hydroxypyridine`, `bicyclic diamine carboxylic acid`, `hexahydronaphthalene carboxylic acid`, `백분위 순위 기반 Consensus`, `3중 도킹 필터`, `강체(rigid-body) 수용체 도킹`, `모델 예측 기준 우선 검토 후보`, `후속 검토 제안`.
- **금지어는 부정·인용·비교 문맥을 포함해 어떤 문맥에서도 본문에 한 글자도 등장시키지 않는다**: 예를 들어 "`imidazoline`이나 한글 음차로 표기하지 않는다"처럼 금지어를 부정문으로 쓰는 것도 금지다. 금지어를 언급·암시하는 문장 없이 아래 권장 표기로 바로 쓴다.
- **절대 금지 표현 (Gate 05–06 강제 차단)**:
  - 과장·단정 수식어: `100%`, `완벽한`, `순수한`, `입증된`, `확정된`, `역대급`, `성공적으로`, `대폭`
  - 어색한 표현·비학술 용어·한글 골격 음차: `불구하고`, `구조가 두드러진다`, `엄격 7종`, `엄격 ADMET`, `교훈`, `Lesson Learned`, `향후 계획`, `검토 계획`, `검증 계획`, `시아노피라졸린`, `하이드록시아다만탄`, `메톡시-하이드록시피리딘`, `바이사이클릭`, `옥타하이드로나프탈렌`, `데칼린계`, **`imidazoline`**, **`simple cyclohexene`**, **`decalin`**, **`그래디언트 부스팅`**, **`그래디언트 부스팅으로 기술`** — 위 금지 명칭·기술·음차는 쓰지 말고, 골격명은 아래 표준 용어·영문 화학명(`cyanopyrazoline-hydroxyadamantane`, `hexahydronaphthalene carboxylic acid`, `methoxy-hydroxypyridine`/`bicyclic diamine carboxylic acid`, cyclohexanone·bridged tricyclic alcohol·exocyclic alkene·vinyl 치환기·17중원자 Murcko 코어·거울상 입체이성질체 쌍)으로, ADMET-AI 아키텍처는 "`Chemprop 방향성 메시지 전달 신경망(D-MPNN) + RDKit 기술자 결합 MLP`"로, Tox21 GNN은 "`그래프 신경망(GCN·GAT·AttentiveFP)`"으로만 기술한다. 후보·한계 카드에서도 금지어를 어떤 문맥에서도 등장시키지 않는다.
  - 수업·평가 메타 발언: `수업 예시`, `과제 배점`, `수업자료에서`, `제출 규격상`
  - 프롬프트·생성기 누수 및 대괄호 인용 태그: 본문·캡션·표 내 `[1]`, `[5][7]` 등 **대괄호 숫자 인용 태그 전면 금지**(논문만 `(저자, 연도)` 괄호 표기), 원시 색상 헥스 코드(`#0072B2`, `#E8EAED` 등), `matplotlib` 파라미터(`alpha = 0.4` 등), 제작 변명("글자가 좁아 생략함"), 캡션 끝 `Source:` 꼬리말, 인라인 화살표(`->`, `→` — 표 셀 포함 전면 금지)
  - File-path policy: do not expose repository paths or filenames in prose, figure captions, table titles, or table cells. Keep source provenance in internal working notes.
  - 숫자 표기 위생: 한국어 혼합 수사(`289만 7,819개`) 대신 표준 천 단위 쉼표 정수(`2,897,819개`)를 일관되게 사용하여 `check_numbers.py`가 **불일치 0건**으로 전수 검산할 수 있게 한다. `PMID`는 반드시 콜론을 붙여 `PMID:38913862` 형식으로만 표기한다.
  - 줄표(`—`) 남용 금지: 본문 문단 전체에서 `—` 사용은 12회 이하로 제한하고 쉼표나 괄호로 자연스럽게 풀어 쓴다(표의 결측/비해당 셀 `—`는 제외).

---

# 4. 분량 예산(Page & Character Budget), 조판 및 시각 가독성 규칙

## 4.1. 절별 분량 가이드 (참고 기준치 — 할당량 아님, 5.3절 중복 기재 금지)
제출 보고서는 참고문헌·표 7개·그림 10개를 모두 포함해 **20쪽 이하**(실측 기준 **17~19쪽**)에 안착해야 하며, 기준 보고서(`report/final_report_solar_pro4.md`) 실측치는 순수 본문 산문 총합 **`ref. 16,230자`** (권장 범위 **`10,500–17,200자`**), 표·그림 17개 캡션 총합 **`ref. 1,409자`** (권장 범위 **`1,200–2,200자`**, 개별 캡션 상한 `220자`)이다. 캡션 분량은 출처 경로를 제외한 독자용 제목과 해설만 측정한다. 경로 제거 이전의 분량을 채우기 위한 설명 추가는 하지 않는다.
- **이 범위는 기준 보고서의 실측 분량을 설명하는 안내치이지 채워야 할 할당량이 아니다.** 10종의 다중 패널 그림과 7종의 요약 표가 이미 정량 수치를 제시하므로, 본문 문단은 **2~3문장 단위**로 핵심 패턴·원인·한계만 간결하게 해설한다(분량 예산을 5.3절에 중복 기재하지 않고 이 표를 단일 정본으로 유지하며 `scripts/verify_skill_numbers.py`로 자동 대조한다). 분량이 길어져 20쪽에 근접하면 필수 수치나 한계를 삭제하지 말고 표·그림과 중복되는 장황한 줄글 설명만 압축한다.

| 구간 | 권장 문단·분량 가이드 (`ref.` = 기준본 실측) | 독자가 이해해야 할 핵심 내용 |
|---|---|---|
| **1. 요약** | 2문단, 600–1,350자 (`ref. 1,205`) | 질환(`MONDO_0005148`)–표적(`PPARG`, `P37231`)–구조(`5Y2O`/`2XKW`), 선별·평가 6개 모델과 생성 1개 모델(총 7개) 축소(`2,897,819` → 최종 `5`종), `REINVENT4` 1·2차(`0/10` 대 `60/184`), 모델 예측 경계. 표·그림의 출처 표기 방식 같은 편집 지침은 요약에서 설명하지 않는다. |
| **2. 질병·표적·3D 구조 (`2.1.`, `2.2.`)** | 표 1 + 4문단, 650–1,600자 (`ref. 1,407`) | Open Targets 후보 집합 구성 기준(`KCNJ11`·`ABCC8` 제외)과 `GCK`·`PPARG` 비교 및 최종 표적 선정(종합 연관 점수 `0.861` vs `0.868` 긍정문 정의, 승인 대조군·활성 데이터 가용성, 기존 `TZD` 부작용 `(Nesto et al., 2003)`·`(Loke et al., 2009)` 인용); `5Y2O`(`1.801 Å`, WT, `8N6`) 주 구조(결합 포켓·결정 리간드 3D 시각화는 4.2절 그림 4(a) 참조 안내)와 `2XKW`(`2.02 Å`) 교차 검증 및 강체 도킹 범위. |
| **3. 파이프라인 및 단계별 축소 (`3.1.`, `3.2.`)** | 표 2–3 + 그림 1–2 + 5문단, 1,100–2,600자 (`ref. 2,399`) | 계산 자원 제약과 선별·평가 6개 모델과 생성 1개 모델(총 7개)(`Chemprop D-MPNN` 등) 사양 및 `(저자, 연도)` 원 논문 인용, 비합산 백분위 원칙; `표 3` 앞 1문장 도입(단계별 수치 줄글 반복 금지), `invalid_smiles` 15건(`F[PH](F)(F)(F)(F)F` 등) 및 Stage 7 총 32종 중 31종 완료(후보 29 + 대조군 2)·`CHEMBL2373953` 3D 임베딩 실패 1건·입체 충돌 10건, 747개 청록색 Bemis–Murcko 골격 및 영문 골격명 비교. |
| **4. 다중 모델 선별 및 3D 도킹 (`4.1.`–`4.3.`)** | 표 4 + 그림 3–8 + 6~7문단 + 5개 단일문단 후보 카드, 3,800–6,500자 (`ref. 6,289`) | 927종 백분위 Consensus(`7`종/`168`종 → `30`종; 그림 3 뒤 MoLFormer 주의문 중복 생략); 양성 대조군(`Pioglitazone` = `5Y2O` 공결정 리간드 `8N6`·승인 약물, `Rosiglitazone` = 승인 `TZD` 작용제) 선정 근거 및 재도킹 단방향 최근접 중원자 거리 RMS(`0.95 Å`), `py3Dmol` 3D 포즈 4패널, 3중 도킹 필터(`13` → `11` → `5`종), `5Y2O`/`2XKW` 비교, 19개 잔기 접촉 거리 행렬, 최종 5종 카드(영문 골격명) 및 수용해도 대 `hERG` 안전 마진. |
| **5. REINVENT4 확장 및 순환 검증 (`5.1.`, `5.2.`)** | 표 5–6 + 그림 9–10 + 4문단, 1,400–3,000자 (`ref. 2,308`) | 1차 3종 Seed 49종 생성(`CHEMBL5314241` 파생 편중 `0/10` `hERG > 0.2` 탈락 — 원인 설명 중복 금지) 대 2차 5종 Seed 184종 샘플링 + 전수 ADMET 선스크리닝(`60/184`, `32.6%`); 대표 6종 선별된 10종의 추가 모델 평가(`표 6` `QED / logS`) 및 부모 대비 지표별(`Vina` vs `3D CNN`) 변화량(`Δ`). |
| **6. 종합 결론** | 2문단, 400–1,350자 (`ref. 1,198`) | `2,897,819`종 출발 다단계 가상 스크리닝을 통한 비-`TZD` 계열 골격 최종 후보 `5`종 도출과 `REINVENT4` 2차 확장(`60/184`) 유도체(`REINVX_096`·`173`·`140`)의 3D CNN 결합 지표·물성 개선 결과를 연구 전체 관점에서 종합하고, 모델 예측 기준 우선 검토 후보로서의 의의를 정리. |
| **7. 반복 개선 이력 및 한계 (`7.1.`, `7.2.`)** | 표 7 + 2문단 + 5개 단일문단 카드, 1,000–2,500자 (`ref. 1,424`) | 주요 오류 진단·개선 조치·적용 결과 요약(표 7); `~이고 ~는 아니다` 반복을 피한 직접 서술형 한계 및 후속 검토 제안 카드 5개(모델 출력 범위, 데이터 분포·화학 공간, 강체 도킹 범위, MD·SA score 후속 검토 제안, 실험 검증 제안). |
| **8. 참고문헌 (References)** | 번호 목록 `1.`–`11.` (`8.4pt`) | `references_verified.json` 정본 11건(논문 8건 DOI URL 및 콜론 표기 `PMID:` 필수 포함, 본문 대괄호 태그 없이 `(저자, 연도)`로 인용). |

## 4.2. 정밀 DOCX 조판·타이포그래피 및 Keep-Group 레이아웃 규칙 (`scripts/build_final_docx.py`)
| 문서 요소 | 폰트·크기·스타일 | 색상 (Hex) | 정렬·들여쓰기 | 간격 및 줄간격 | 테두리·채우기·페이지 분할 XML |
|---|---|---|---|---|---|
| **용지 및 여백** | Letter (`8.5" × 11"`), 사방 여백 `0.65"` (본문 폭 `7.20"`) | — | — | 푸터 거리 `0.35"` | 수동 페이지 나누기(`add_page_break`) 금지 |
| **Normal 스타일** | `Malgun Gothic 11.0pt` (`ascii`/`hAnsi`/`eastAsia` 명시) | `#1A1A1A` | 왼쪽 정렬 | `line_spacing = 1.12` | `Normal` 폰트 크기를 `None`으로 두지 않음 |
| **문서 제목 / 부제** | 제목 `15.5pt` **Bold** / 부제 `9.8pt` *Italic* | `#1A1A1A` / `#2D3748` | **가운데 정렬** | 제목 `after=2pt`, 부제 `after=8pt` | 제목 `keep_with_next=True`, 간결한 명사구 |
| **대제목 (H1, `## `)** | `13.5pt` **Bold** (명사구) | `#1A1A1A` | 왼쪽 정렬 | `before=10pt`, `after=3pt` | 하단 얇은 회색선(`sz=6`, `#D1D5DB`), `keep_with_next=True` |
| **소제목 (H2, `### `)** | `10.8pt` **Bold** (명사구, 번호 뒤 마침표 `2.1.`) | `#2D3748` | 왼쪽 정렬 | `before=7pt`, `after=2pt` | 테두리 없음, `keep_with_next=True` |
| **일반 본문 문단** | **`11.0pt` Regular** (모든 run 명시 지정, **볼드 금지**) | `#1A1A1A` | 왼쪽 정렬 (첫 줄 들여쓰기 없음) | `before=1pt`, `after=4pt`, `1.12` | Block style 여백 구분, `keep_together=True` |
| **후보·한계 카드 (`- `)** | **`11.0pt`**: **짧은 리드인만 Bold** + 본문 Regular (카드 1개 = 단일 문단, 2문단 분리 금지) | `#1A1A1A` | 왼쪽 정렬, **Flush (`left_indent=0`)** | `before=2pt`, `after=4pt`, `1.10` | `keep_together=True`, `4.3절` 5개·`7.2절` 5개 구조 검증(Gate 07) |
| **표 제목 (`표 N.`)** | `9.2pt` **Bold** (반드시 표 **위** 배치) | `#2D3748` | 왼쪽 정렬 | `before=5pt`, `after=2pt` | `keep_with_next=True`, 모든 표 제목에 내부 파일 경로·출처 괄호 표기 금지(Gate 06/10) |
| **Booktabs 표 헤더** | `8.5pt` **Bold** | `#1A1A1A` | 세로 가운데 정렬 | 셀 패딩 상하 `46`, 좌우 `65 dxa` | 배경 `#E8EAED`, 하단선 `#9CA3AF`(`sz=8`), `w:tblHeader`, `w:cantSplit`, **전 헤더 셀 `keep_with_next=True`** |
| **Booktabs 표 본문** | `8.5pt` Regular (**0번 열만 Bold**) | `#1A1A1A` | 세로 가운데 정렬 | 셀 패딩 상하 `34`, 좌우 `65 dxa`, `1.06` | 순백색 `#FFFFFF`, 내부 가로선 `#D1D5DB`(세로선·줄무늬 없음), 전 행 `w:cantSplit`, 숫자 열 한 줄 유지 폭 배분 |
| **시각화 그림 (10종)** | 300-DPI PNG (`6.10"–6.22"` 폭, 가독성 하한 준수) | 흰색 배경 | **가운데 정렬** | `before=4pt`, `after=0pt` | `keep_with_next=True` (캡션과 분리 방지) |
| **그림 캡션 (`그림 N.`)** | `8.6pt` *Italic* (**볼드 금지**, 그림 **아래** 배치) | `#4B5563` | **가운데 정렬** | `before=2pt`, `after=5pt` | **`keep_together=True`**, 다중 패널 `(a)`/`(b)` 각 1회씩만 도입, 색상 의미·축 스케일 설명, 파일 경로·헥스 코드 금지 |
| **참고문헌 (`8절`)** | `8.4pt` Regular (`1.`–`11.` 번호 목록) | `#1A1A1A` | 내어쓰기 (`left=0.20"`, `first=-0.20"`) | `before=0pt`, `after=2pt`, `1.05` | 본문 인용 문헌만 기재, DOI URL 및 `PMID:` 포함 |
| **하단 쪽번호 푸터** | `8.2pt` Regular + 동적 `PAGE` 필드 | `#4B5563` | **가운데 정렬** | `0pt` | 프로젝트 약칭 + `\| Page <PAGE>` |

- **Keep-Group 쪽수 원리 및 그림 가독성 하한 (`4.0pt` Floor)**:
  - 쪽수는 개별 그림 높이가 아니라 `그림(keep_with_next) + 캡션(keep_together) + 표 제목(keep_with_next) + 표 행(cantSplit)`으로 묶인 **keep-group 블록**이 앞 페이지 잔여 공간에 들어가는지로 결정된다. 따라서 쪽수를 줄이려고 개별 그림 폭만 임의로 축소하지 않는다.
  - 페이지에 인쇄되는 그림 내부 글자의 실효 크기(`matplotlib fontsize × 배치 폭 / 캔버스 폭`)는 **최소 `4.0pt` 이상**이어야 한다(본 프로젝트 10종 그림은 캔버스 `10.8"~11.2"`, 최소 폰트 `7.0~7.6pt`, 배치 폭 `6.10"~6.22"`로 실효 `>= 4.0pt` 충족). Word의 기본 PDF 내보내기는 이미지를 200 DPI로 리샘플링하므로 그림 속 글자 크기를 애초에 넉넉히 설계하는 것이 선명도의 핵심이다.

---

# 5. 표·그림 상세 설계 및 절별 순서 청사진 (Tables, Figures & Ordered Blueprint)

## 5.1. 7종 Booktabs 요약 표 규격 (모두 `<= 6`열, 표 제목·셀 내부 파일명 노출 금지)
| 표 번호 | 표 제목 (내부 경로·파일명 표기 금지) | 정확한 열 구성 (`<= 6`열) | 핵심 행·포맷 규칙 |
|---|---|---|---|
| **표 1** | `표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교` | `비교 항목 \| PPARG \| GCK` (3열) | 유전자/Ensembl/UniProt(`P37231`), 질병 식별자(`MONDO_0005148`), Open Targets 종합 연관 점수(`0.861` vs `0.868`), 대조군·활성 데이터 규모 기반 선정 사유. |
| **표 2** | `표 2. 가상 스크리닝 파이프라인 구성 모델 사양 및 선정 근거` | `모델 \| 아키텍처 유형 \| 주요 출력 지표 \| 학습 기반 \| 파이프라인 역할 및 선정 근거` (5열) | 표 제목과 셀 어디에도 `.py` 파일명을 쓰지 않는다(Gate 06/10). `ADMET-AI`(`Chemprop D-MPNN` + RDKit 기술자 MLP), `Tox21 GCN`, `Tox21 GAT`, `Tox21 AttentiveFP`, `IBM MoLFormer-XL`, `GNINA v1.3.3`, `REINVENT4`(`Mol2Mol` 시퀀스 생성 사전학습) 7행 완결 기재. |
| **표 3** | `표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약` | `단계 \| 후보 수 \| 주요 필터 규칙 \| 통과율 \| 실패·제외 기록` (5열) | `Stage 0`(`2,897,819`) ~ `Stage 7`(`29`, 대조군 2종 포함 시 총 32종 중 31종 완료); 천 단위 쉼표 정수, `Stage 1` `invalid_smiles` 15건, `Stage 7` `CHEMBL2373953` RDKit 3D 임베딩 실패(`embed_failed`) 1건 명시. |
| **표 4** | `표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교` | `ID \| 5Y2O / 2XKW Aff (kcal/mol) \| 5Y2O CNN Score \| 5Y2O CNN Aff \| QED \| DILI / hERG` (6열) | 대조군 2종(`PIOGLITAZONE_CTRL`, `ROSIGLITAZONE_CTRL`)의 `QED` 및 `DILI / hERG`는 반드시 `—`로 표기; 최종 5종 소수점 자릿수 고정(`Aff` 2자리, `CNN Score` 4자리, `CNN Aff` 3자리, `QED/DILI/hERG` 3자리). |
| **표 5** | `표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교` | `비교 항목 \| 1차 탐색 \| 2차 확장 탐색` (3열) | Seed 구성(3종 vs 5종 전체), 생성 메커니즘(RL 미적용 `Mol2Mol`), 생성 수(`49` vs `184`), 평가 방식(`QED` 상위 10종 사후 평가 vs `184`종 전수 ADMET 선스크리닝), 통과율(`0/10` 전원 `hERG > 0.2` 탈락 vs 7종 ADMET 통과 `60/184`, `32.6%`), 도킹 범위(`-7.58~+15.25` vs 입체 충돌 0건). |
| **표 6** | `표 6. REINVENT4 2차 확장 ADMET 통과 분자 대표 6종의 선별된 10종의 추가 모델 평가 결과` | `신규 생성 ID \| 부모 후보 \| QED / logS \| DILI / hERG \| GAT / AFP / MF \| 5Y2O Aff / CNN Score` (6열) | 반드시 `REINVX_096`, `REINVX_173`, `REINVX_140`을 포함한 대표 6종 기재; 본문에서 `CNN Affinity`(`6.756`, `6.706`, `6.845`)를 함께 비교 해설. `QED / logS` 열에서 QED는 RDKit 계산값이며, `logS`에는 `Solubility_AqSolDB`의 ADMET-AI 예측값을 적는다. 유도체 수용해도는 이 표의 수치로 해설하되, **열 구성·그림 범위·표 작성 방침 자체를 본문 문장으로 설명하지 않는다**. |
| **표 7** | `표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력` | `오류·시행착오 항목 \| 발생 단계 \| 원인 진단 \| 개선 조치 \| 적용 결과` (5열) | 핵심 시행착오(`hexafluorophosphate` `F[PH](F)(F)(F)(F)F` 파싱 실패, `GCN` self-loop, 비합산 Consensus, `CHEMBL2373953` 3D 임베딩 실패 및 입체 충돌, `REINVENT4` 1차 `hERG` 편중 탈락 및 2차 5종 Seed 전수 ADMET 선스크리닝 등)를 셀 내 파일명이나 `교훈 (Lesson Learned)` 표현 없이 정리. |

## 5.2. 10종 고해상도 시각화 설계 청사진 (`scripts/step7_generate_figures.py`)
| 그림 번호 | 파일명 (`experiment/figures/`) & 배치 폭 | 입력 원자료 및 시각화 구성 | 필수 캡션 요소 (패널 문자 `(a)`/`(b)` 각 1회만 사용, 헥스 코드·파일명 금지) |
|---|---|---|---|
| **그림 1** | `fig1_screening_funnel.png` (`6.22"`) | `counts.csv`, `step5_final_priority_candidates.csv` | `(a)` 선별·평가 6개 모델과 생성 1개 모델(총 7개) 워크플로 모식도 및 `(b)` `Stage 0`(`2,897,819`)부터 최종 우선 후보(`5`종)까지의 로그 스케일(`log10`) 단계별 후보 축소 funnel과 `Stage 4` 저독성 병목(`0.32%`). |
| **그림 2** | `fig2_scaffold_diversity.png` (`6.22"`) | `step3_admet_passed.csv`, `step3_scaffold_representatives.csv`, `step5_final_priority_candidates.csv` | `(a)` `Stage 4`(`1,720`종, 회색) 대 `Stage 5` 대표(`927`종, 하늘색) 및 최종 `5`종(주황 별표)의 분자량–LogP 화학 공간 분포(`747`개 고유 골격)와 `(b)` 최종 후보의 청록색 Bemis–Murcko 골격 강조 및 추출 코어 골격 비교. |
| **그림 3** | `fig3_multimodel_consensus.png` (`6.22"`) | `step4_merged_927.csv`, `step5_final_priority_candidates.csv` | `(a)` `927`종 골격 대표의 Tox21 GNN 중앙 백분위 대 `MoLFormer-XL` 대조군 최대 코사인 유사도 산점도(파란 원 = 상위 30종, 주황 별표 = 최종 5종, 점선 = 상위 30% 기준 `0.70`) 및 `(b)` 상위 후보의 4개 모델별 백분위 히트맵. |
| **그림 4** | `fig4_3d_docking_poses.png` (`6.10"`) | `receptor_5Y2O_A.pdb`, `autobox_ligand_8N6.pdb`, ChEMBL 후보 `poses/*_docked.sdf` (`py3Dmol` 렌더링) | `PDB 5Y2O` 결합 포켓 3D 도킹 포즈: `(a)` 결정 리간드 `8N6`(회색) 대 재도킹 `Pioglitazone`(초록, 단방향 최근접 중원자 거리 RMS `0.95 Å`), `(b)` 거울상 쌍 `CHEMBL358058`(청록)·`CHEMBL142221`(주황), `(c)` `CHEMBL5314241`(마젠타), `(d)` 최종 후보 `CHEMBL184599`(주황) 포즈.
| **그림 5** | `fig5_gnina_docking_comparison.png` (`6.22"`) | `step5_gnina_results.csv`, `step5_cross_docking_2xkw.csv`, `step5_final_priority_candidates.csv` | `(a)` 양성 대조군 2종 및 최종 5종의 `PDB 5Y2O`(진파랑) 대 `PDB 2XKW`(하늘색) 교차 도킹 `-Vina Affinity` 일관성 비교(주황 점선 `-6.0 kcal/mol`) 및 `(b)` 동일한 대조군·최종 후보의 `5Y2O` 3D `CNN Affinity`(실선 막대)와 `CNN Pose Score × 10`(빗금 막대) 비교. |
| **Figure 6** | `fig6_pocket_residue_contacts.png` | PDB 5Y2O receptor and control/final ChEMBL docked poses | Minimum heavy-atom contact distance matrix for 19 pocket residues. Show values below 6.0 angstrom; leave cells capped at 6.0 angstrom blank. |
| **그림 7** | `fig7_final_structures.png` (`6.22"`) | `step5_final_priority_candidates.csv` (RDKit 2D 입체 주석) | Section 4.3의 가독성을 위해 양성 대조군 `Pioglitazone`과 최종 우선 검토 후보 `5`종의 2D 구조·핵심 지표 카드만 `2×3` 배열로 제시한다. REINVENT4 생성 유도체는 이 그림에 미리 넣지 않고 5절에서 방법과 결과를 소개한 뒤 다룬다.
| **그림 8** | `fig8_admet_safety_profile.png` (`6.22"`) | `step5_final_priority_candidates.csv` | `(a)` 최종 후보 5종의 7개 ADMET-AI 흡수·저독성 프로파일(주황 점선 = 독성 상한 `0.20`) 및 `(b)` 동일한 최종 후보 5종의 예측 수용해도(`logS`) 대 `hERG` 위험도 안전 마진 분포. |
| **그림 9** | `fig9_reinvent_tradeoff.png` (`6.22"`) | `step6_reinvent_failure_summary.csv`, `step6_reinvent_evaluated_top10.csv`, `step6_reinvent_admet_passed_docked.csv` | `(a)` `REINVENT4` 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수(`hERG` 10/10, `ClinTox` 5/10, `DILI` 3/10, `AMES` 1/10) 대 2차 전수 스크리닝 통과율(`60/184`, `32.6%`) 및 `(b)` `5Y2O` `-Vina Affinity` 대 `hERG` 위험도 분포. |
| **그림 10** | `fig10_reinvent_parent_derivative.png` (`6.22"`) | `step5_final_priority_candidates.csv`, `step6_reinvent_full_pipeline_top10.csv` | `(a)` 부모 후보(`CHEMBL358058`, `CHEMBL184599`)에서 `REINVENT4` 유도체(`REINVX_096`, `REINVX_140`)로의 2D 구조 변환 비교 및 `(b)` 유도체 3종의 부모 대비 추가 모델 평가 5대 지표 변화량(`유도체 − 부모`, `> 0` 개선) 막대 차트. |

## 5.3. 절·슬롯별 순서 청사진 (Ordered Slot-by-Slot Blueprint)
1. **`# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장`** (단독 첫 줄; 부제는 빌더 자동 생성)
2. **`## 1. 요약 (Executive Summary)`**: P1(질환 `MONDO_0005148`, `PPARG`/`P37231`, `5Y2O`/`2XKW`, `2,897,819`개에서 선별·평가 6개 모델과 생성 1개 모델(총 7개)로 최종 5종 선별 및 `REINVENT4` 2차 `60/184` 확장), P2(비합산 원칙, 모델 출력 의미 분리, 모든 결론이 실험 검증 전 "모델 예측 기준 우선 검토 후보"임을 명시; 편집·표기 방침 문장 금지).
3. **`## 2. 질병, 표적 단백질 및 3D 구조 선정 근거`**:
   - `### 2.1. Open Targets 기반 GCK 대 PPARG 비교`: 후보군 구성 기준(`KCNJ11`·`ABCC8` 제외 후 `GCK`·`PPARG` 비교군 설정) 도입 문단 → **`표 1`** → 종합 연관 점수(`0.861` vs `0.868`)의 긍정문 정의(`~로 해석하지 않는다` 식 부정문 금지, `불구하고` 금지) 및 승인 양성 대조군·고해상도 공결정 구조의 활용성에 기반한 `PPARG` 최종 선정 근거와 기존 `TZD` 부작용(`(Nesto et al., 2003)` 체액 저류·울혈성 심부전, `(Loke et al., 2009)` 골절 위험) 대비 신규 골격 탐색 목적.
   - `### 2.2. PDB 5Y2O 주 구조와 PDB 2XKW 교차 구조 선정 근거`: `5Y2O`(`1.801 Å`, WT, 돌연변이 0건, 공결정 리간드 `8N6`, 포켓 중심 좌표 `-48.350, -2.169, 78.208`; 해당 포켓 및 결정 리간드 `8N6`의 3D 구조 시각화는 4.2절 `그림 4(a)`에서 함께 제시함을 안내) 선정 근거 및 `2XKW`(`2.02 Å`) 교차 도킹 보조 검증과 강체 수용체 도킹의 적용 범위.
4. **`## 3. Virtual Screening 파이프라인 및 모델 선정 근거`**:
   - `### 3.1. 계산 자원 제약과 선별·평가 6개 모델과 생성 1개 모델(총 7개) 사양`: 도입 문단(`(Zdrazil et al., 2024)`, `(Swanson et al., 2024)`, `(Li et al., 2021)`, `(Ross et al., 2022)`, `(McNutt et al., 2021)` 괄호 인용) → **`표 2`** → 비합산 백분위 원칙 → **`그림 1`** → 초기 ADMET-AI·저독성 필터가 `Stage 1` 대비 `Stage 4`에서 `99.94%`를 압축(직전 단계 대비 `0.32%` 통과)한 뒤 골격 대표화와 Consensus로 이어지는 정량 축소 흐름 해설(`구조가 두드러진다` 표현 금지).
   - `### 3.2. 단계별 후보 수·실패 기록`: **1문장 단독 도입**(표 3의 단계별 숫자를 도입 문단에서 미리 나열하지 말 것) → **`표 3`** → `invalid_smiles` 15건(`F[PH](F)(F)(F)(F)F` 등) 및 Stage 7 총 32종(후보 30 + 대조군 2) 중 31종 완료(후보 29 + 대조군 2)·`CHEMBL2373953` 3D 임베딩 실패 1건·후보 입체 충돌 10건 핵심 진단 → **`그림 2`** → 747개 고유 골격 분포 및 청록색 Bemis–Murcko 골격 추출과 영문 골격명(`methoxy-hydroxypyridine`, `bicyclic diamine carboxylic acid`, `cyanopyrazoline-hydroxyadamantane`, `hexahydronaphthalene carboxylic acid`) 비교. REINVENT4는 이 절에서 선행 언급하지 않는다.
5. **`## 4. 다중 모델 일치 선별 및 GNINA 3D 도킹·교차 검증 결과`**:
   - `### 4.1. 927개 골격 대표 백분위 Consensus 규칙`: 정렬 규칙(`7`종/`168`종 → 상위 `30`종) 설명 → **`그림 3`** → 우상단 일치 영역과 모델별 백분위 히트맵 패턴만 간결히 해설(3.1절·7.2절과 중복되는 MoLFormer 부정형 주의문 반복 생략).
   - `### 4.2. 양성 대조군 재도킹, 3D 포켓 도킹 포즈 및 교차 도킹 검증`: 양성 대조군 선정 근거(`Pioglitazone` = `5Y2O` 공결정 리간드 `8N6`이자 임상 승인 `TZD` 작용제, `Rosiglitazone` = 임상 승인 `TZD` 작용제 비교 기준) 및 `Pioglitazone` 재도킹 단방향 최근접 중원자 거리 RMS(`0.95 Å`; 표준 RMSD와 구분) → **`그림 4`** → 대조군 및 최종 ChEMBL 후보 3D 포즈 4패널 해설 → **`표 4`** → 3중 필터(`13` → `11` → `5`종) 및 대조군 미측정 항목 `—` 표기 → **`그림 5`** → `5Y2O` 대 `2XKW` 친화도 일관성 및 3D CNN 지표 비교 → **`그림 6`** → 양성 대조군(`SER289`·`TYR327`·`HIS449`·`TYR473` 극성 네트워크)과 최종 5종(arm II/β-sheet 서브포켓) 접촉 거리 행렬 해설. REINVENT4 유도체는 4절에 넣지 않는다.
   - `### 4.3. 최종 5종 후보별 핵심 지표 및 ADMET 안전성 프로파일`: 도입 1문장 → **`그림 7`**(양성 대조군 + 최종 5종 구조 카드) → **최종 5종 불릿 카드**(`- **CHEMBL5314241**: ...` 등 5개, 영문 골격명 사용 및 강점·유의점 균형 서술) → **`그림 8`**(최종 5종 ADMET 프로파일과 logS–hERG 분포) → 후보 간 수용해도(`-1.94`, `-2.02` 대 `-3.22`, `-3.36 logS`) 및 안전 마진 비교.
6. **`## 5. REINVENT4 화학 공간 확장 및 1·2차 순환 평가 결과`**:
   - `### 5.1. 1차 hERG 탈락 원인 진단 및 2차 5종 Seed 확장 대비`: `REINVENT4 Mol2Mol` 샘플링 원리와 1차(`3`종 Seed `49`종, `CHEMBL5314241` 파생 편중으로 `0/10` `hERG > 0.2` 탈락, `REINV_044 +15.25`) 대 2차(RL 미적용 `5`종 Seed `184`종 + 전수 ADMET 선스크리닝, 7종 ADMET 기준 통과 `60/184 = 32.6%`) 설계 대비(`(Loeffler et al., 2024)`) → **`표 5`** → **`그림 9`** → 항목별 탈락 분포(`hERG` 10/10, `ClinTox` 5/10, `DILI` 3/10, `AMES` 1/10)와 2차 친화도–`hERG` 분포 해설(표 5 앞에서 설명한 1차 편중 원인을 그림 9 뒤에서 다시 반복하지 말 것).
   - `### 5.2. 2차 ADMET 통과 대표 6종 선별된 10종의 추가 모델 평가`: 대표 유도체의 부모–생성물 연결 소개 → **`표 6`** → `REINVX_096`/`173`(`Vina` 소폭 약화 vs `CNN Pose Score`·`CNN Affinity` 향상) 대 `REINVX_140`(세 도킹 지표 모두 개선) 및 `QED / logS` 수치 비교 → **`그림 10`** → 부모–유도체 2D 구조 변환 및 5대 지표 변화량(`Δ`) 해석.
7. **`## 6. 종합 결론`**:
   - 소제목 없이 2문단으로 구성: (1) 제2형 당뇨병(`MONDO_0005148`) 표적 `PPARG`(`P37231`, `PDB 5Y2O`/`2XKW`)에 대해 `2,897,819`종 ChEMBL 화합물로부터 선별·평가 6개 모델과 생성 1개 모델(총 7개) 비합산 파이프라인으로 도출한 비-`TZD` 최종 우선 검토 후보 `5`종의 구조적·물성적 의의 요약, (2) 5종 전체 Seed 기반 `REINVENT4` 2차 확장(`60/184`, `32.6%`)과 선별된 10종의 추가 모델 평가을 통해 확보한 유도체(`REINVX_096`, `REINVX_173`, `REINVX_140`)의 3D CNN 결합 지표 개선 성과 및 계산 기반 우선 검토 후보로서의 종합 결론.
8. **`## 7. 반복 개선 이력, 한계점 및 후속 검토 제안`**:
   - `### 7.1. 오류·한계 해결 이력`: 도입 1문장 → **`표 7`**(`오류·시행착오 항목 | 발생 단계 | 원인 진단 | 개선 조치 | 적용 결과` 5열) → 간결한 종합 해석.
   - `### 7.2. 한계점 및 후속 검토 제안`: 도입 1문장(`향후 계획` 대신 `후속 검토 제안` 사용) + **5개 단일문단 불릿 카드**(`- **모델 예측 출력의 해석 범위**: ...`, `- **학습 데이터 분포와 화학 공간 범위**: ...`, `- **강체 수용체 도킹의 구조적 범위**: ...`, `- **분자 동역학(MD) 및 합성 접근성(SA) 후속 검토 제안**: ...`, `- **실험 검증 제안**: ...`). `~이며 ~는 아니다` 식의 천편일률적 부정문 반복을 피하고, 각 모델·방법이 실제로 다루는 물리·생물학적 범위와 후속 검증이 필요한 지점을 직접적이고 다양한 문장 구조로 서술한다.
9. **`## 8. 참고문헌 (References)`**: `experiment/references_verified.json`의 `1.`–`11.` 정본(논문 8건의 DOI URL 및 콜론 포함 `PMID:` 필수 기재).
---

# 6. 다단계 검증·수리 루프 및 에이전트 운용 복구 규율 (Mandatory Review-Fix-Reverify Loop & Recovery Discipline)

## 6.1. 초안 종료 금지 & 3-Round 필수 검증 루프
보고서 초안을 생성한 직후 절대 작업을 종료하지 말고, 아래 3개 라운드를 순서대로 모두 통과할 때까지 반복한다. **어느 한 라운드에서라도 결함이 발견되면 원인이 되는 생성/빌드 코드를 수리해 `report/final.docx`와 `report/final.pdf`를 재생성한 뒤 반드시 Round 1부터 다시 시작한다.**

   - **Checker alignment**: when an approved report requirement changes, update its quality gate to enforce the new requirement. Do not weaken or bypass the gate.
   - 내부적으로 `verify_pipeline_all.py`(Gate 18), `check_numbers.py --ignore-small-ints`(Gate 19, 불일치 숫자 0건), `verify_citations.py`(Gate 20, 논문 DOI/PMID 실재성 온라인 대조), 마크다운 원고–DOCX 문단 동기화(Gate 21), `verify_skill_numbers.py`(Gate 22, 스킬 수치·절별 `ref.` 분량 대조) 및 17개 서식·금지표현·조사 결합 파일명 차단·단일문단 카드·표 출처 규약·단독 동적 `PAGE` 푸터·쪽수·과학 팩트 게이트를 일괄 실행한다. 모든 Python 스크립트는 한국어 Windows `cp949` 콘솔에서도 깨지지 않도록 상단에 `sys.stdout.reconfigure(encoding="utf-8")` 가드를 유지해야 한다.
   - **종료 조건**: 반드시 `SUMMARY: 22/22 PASSED, 0 FAILED` (종료 코드 `0`)가 출력되어야 한다.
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
   9. 그림 4(3D 도킹 포즈, 단방향 최근접 중원자 거리 RMS `0.95 Å`; 표준 RMSD라고 부르지 않음)와 그림 6(19개 잔기 접촉 행렬: `SER289/HIS323/TYR473` 대 `CYS285/ILE341/GLU259/SER342`)이 구조적으로 해석되었는가?
   10. `CHEMBL184599` 골격이 영문 `cyanopyrazoline-hydroxyadamantane`으로 정확히 표기되고 `imidazoline`/`이미다졸린` 오기나 한글 음차, 광학회전 `(+)`/`(-)` 임의 부여가 없는가?
   11. 수용해도(`logS`) 해석에서 `CHEMBL184599`(`-1.94`)·`CHEMBL5314241`(`-2.02`)이 양호하고 `CHEMBL358058`(`-3.22`)·`CHEMBL142221`(`-3.36`)이 상대적으로 낮다고 올바르게 서술했는가?
   12. REINVENT4 1차(`3`종 Seed, `49`종, `CHEMBL5314241` 편중 `0/10` `hERG > 0.2` 탈락)와 2차(RL 미적용 `5`종 Seed, `184`종, 전수 ADMET `60/184 = 32.6%`)가 명확히 분리되었는가?
   13. `REINVX_096`/`173`(`Vina` 소폭 약화 vs `3D CNN` 향상)과 `REINVX_140`(세 지표 모두 개선)이 정확히 구분되었는가?
   14. 본문·캡션·표 셀 내부에 `.csv`/`.py` 파일명, 헥스 색상 코드(`#...`), `alpha=`, 화살표(`->`, `→`), 캡션 패널 문자 중복(`(b)` 2회)이 0건인가?
   15. 6절 종합 결론이 7절 이력·한계 앞에 배치되고, 8절 참고문헌 11건에 논문 DOI URL과 콜론 붙은 `PMID:`가 모두 포함되며, 본문과 표에 `[1]` 등 대괄호 숫자 태그 없이 꼭 필요한 위치에만 `(저자, 연도)`로 인용되었는가?
   16. 최종 응답에 완료 체크리스트(`22/22 PASS`, 실측 쪽수·`11pt`, 수리 라운드 요약, 공지 필수 요건 매핑)를 포함했는가?

## 6.2. 진전 규율, 에스컬레이션 사다리 및 실패 복구 경로 (Escalation Ladder & Operational Discipline)
- **편집 스래싱(Edit Thrash) 및 Rate-Limit 방지**: 긴 스크립트나 원고를 수정할 때 8~10줄씩 좁게 끊어 읽지 말고 **대상 주변 100줄 이상을 한 번에 넓게 읽은 뒤 방금 읽은 문자열을 그대로 복사**해 매칭한다. 같은 부분 수정이 2회 실패하면 조각 매칭을 멈추고 문단·함수 블록 전체를 교체한다. 부분 문구 수리 시에는 에이전트가 도구를 수십 번 호출하게 두지 말고 **교체할 텍스트만 생성받아 반영하는 Text-Only 정밀 수리 패턴**을 우선 사용한다.
- **무진전 반복 금지 및 6단계 에스컬레이션 사다리**: 루프 횟수에 임의 상한은 두지 않되, 직전 사이클과 실패 게이트 목록이 완전히 동일한 **무진전 사이클이 2회 연속 발생하면 즉시 방법을 바꾼다**: ① 100줄 이상 넓게 다시 읽기 → ② 조각 대신 블록 전체 교체 → ③ `experiment/` 원자료에서 수치 재도출 및 상류 스크립트 점검 → ④ 실패한 단일 검사기(`check_numbers.py` 또는 `verify_citations.py`)만 단독 실행해 실제 추출 문자열을 글자 단위로 대조 → ⑤ `step7_generate_figures.py`부터 깨끗하게 재생성 → ⑥ 다른 실패 게이트를 먼저 해결한 뒤 복귀.
- **일시적 오류 대기 및 표 파싱 복구**: API 속도 제한(429)·일시적 네트워크 지연은 중단 사유가 아니므로 지수 백오프(30초 → 1분 → 2분) 후 완료된 작업을 보존한 채 이어서 재개한다. 렌더링된 DOCX/PDF 표 검증 시에는 `python-docx`/PyMuPDF를 우선 사용하고, 구조 손실 시 로컬 **Unstructured**(`partition_docx`/`partition_pdf`)로 복구해 원자료 CSV와 대조한다. 3회 완전 복구 패스 후에도 해결되지 않는 불가피한 환경 차단 시에만 `experiment/reproduction_log.md`에 시도한 모든 경로와 미해결 게이트를 정직하게 기록하고 보고한다.
