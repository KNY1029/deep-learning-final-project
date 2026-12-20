from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import os
import argparse
import sys
import json
import sqlite3
import urllib.request
import subprocess
from pathlib import Path
import pandas as pd

ROOT = str(Path(__file__).resolve().parents[1])
EXP_DIR = os.path.join(ROOT, "experiment")
REP_DIR = os.path.join(ROOT, "report")
SKILL_PATH = os.path.join(ROOT, "skill", "screening-report", "SKILL.md")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import re
from build_final_docx import build_docx
from verify_skill_numbers import measure_report_lengths


def sync_skill_ref_if_within_bands() -> None:
    """Update `ref. N` baseline measurements in SKILL.md Section 4.1 when actual counts sit inside [lo, hi]."""
    lengths, cap_total, cap_max = measure_report_lengths()
    if len(lengths) != 7:
        return
    prose_total = sum(n for _, n in lengths)
    txt = open(SKILL_PATH, "r", encoding="utf-8").read()
    idx = [0]

    def _sub_sec(m: re.Match) -> str:
        i = idx[0]
        idx[0] += 1
        lo, hi = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))
        actual = lengths[i][1] if i < len(lengths) else None
        if actual is not None and lo <= actual <= hi:
            return f"{m.group(1)}–{m.group(2)}자 (`ref. {actual:,}`)"
        return m.group(0)

    txt = re.sub(r"([\d,]+)\s*[-–]\s*([\d,]+)자\s*\(`ref\.\s*[\d,]+`\)", _sub_sec, txt, count=7)
    m_pt = re.search(r"(순수 본문 산문 총합\s*\*\*`ref\.\s*)([\d,]+)(자`\*\*\s*\(권장 범위\s*\*\*`([\d,]+)[-–]([\d,]+)자`\*\*\))", txt)
    if m_pt and int(m_pt.group(4).replace(",", "")) <= prose_total <= int(m_pt.group(5).replace(",", "")):
        txt = txt[:m_pt.start()] + f"{m_pt.group(1)}{prose_total:,}{m_pt.group(3)}" + txt[m_pt.end():]
    m_ct = re.search(r"(캡션 총합\s*\*\*`ref\.\s*)([\d,]+)(자`\*\*\s*\(권장 범위\s*\*\*`([\d,]+)[-–]([\d,]+)자`\*\*,\s*개별 캡션 상한\s*`([\d,]+)자`\))", txt)
    if m_ct and int(m_ct.group(4).replace(",", "")) <= cap_total <= int(m_ct.group(5).replace(",", "")) and cap_max <= int(m_ct.group(6).replace(",", "")):
        txt = txt[:m_ct.start()] + f"{m_ct.group(1)}{cap_total:,}{m_ct.group(3)}" + txt[m_ct.end():]
    open(SKILL_PATH, "w", encoding="utf-8").write(txt)


def get_upstage_api_key():
    key = os.environ.get("UPSTAGE_API_KEY")
    if key:
        return key
    db_path = Path.home() / ".local" / "share" / "opencode" / "opencode.db"
    conn = sqlite3.connect(str(db_path))
    c = conn.cursor()
    c.execute("SELECT value FROM credential WHERE integration_id = 'upstage' AND active = 1 LIMIT 1")
    row = c.fetchone()
    conn.close()
    if not row:
        raise RuntimeError("Upstage API key not found in opencode.db")
    val = row[0]
    try:
        parsed = json.loads(val)
        if isinstance(parsed, dict):
            return parsed.get("apiKey") or parsed.get("key") or parsed.get("token") or str(val)
    except Exception:
        pass
    return str(val).strip()


def load_all_evidence():
    skill_text = open(SKILL_PATH, "r", encoding="utf-8").read()
    target_json = open(os.path.join(EXP_DIR, "target_selection.json"), "r", encoding="utf-8").read()
    refs_json = open(os.path.join(EXP_DIR, "references_verified.json"), "r", encoding="utf-8").read()
    counts_csv = open(os.path.join(EXP_DIR, "counts.csv"), "r", encoding="utf-8-sig").read()
    failed_csv = open(os.path.join(EXP_DIR, "failed_admet_rows.csv"), "r", encoding="utf-8-sig").read()

    merged927 = pd.read_csv(os.path.join(EXP_DIR, "step4_merged_927.csv"))
    consensus_summary = (
        f"total_scaffold_reps={len(merged927)}, rank_metric=per_model_percentile_0_to_1_higher_is_better (top 30% = pct_rank >= 0.70), "
        f"models_in_top30pct_all4={int((merged927['models_in_top30pct']==4).sum())}, "
        f"models_in_top30pct_ge3={int((merged927['models_in_top30pct']>=3).sum())}, "
        f"sort_rule=(models_in_top30pct desc, min_pct_rank desc, median_pct_rank desc, chembl_id asc) -> Top 30 selected"
    )

    gnina_df = pd.read_csv(os.path.join(EXP_DIR, "step5_gnina_results.csv"))
    ctrl_csv = gnina_df.loc[gnina_df["is_control"]].to_csv(index=False)
    cand_gn = gnina_df.loc[~gnina_df["is_control"]]
    ok_gn = cand_gn.loc[cand_gn["docking_status"] == "ok"]
    fail_rows = cand_gn.loc[cand_gn["docking_status"] != "ok", ["chembl_id", "docking_error"]].to_dict("records")
    gnina_summary = (
        f"candidates_total={len(cand_gn)}, ok={len(ok_gn)}, failed={len(fail_rows)} (failed_details={fail_rows} — RDKit 3D conformer embedding failure before GNINA), "
        f"steric_clash_aff_gt_0={(ok_gn['gnina_affinity_kcal']>0).sum()}, "
        f"aff_le_minus6={(ok_gn['gnina_affinity_kcal']<=-6.0).sum()}, "
        f"aff_le_minus6_and_cnn70={((ok_gn['gnina_affinity_kcal']<=-6.0)&(ok_gn['gnina_cnn_pose_score']>=0.70)).sum()}, "
        f"pass_docking_filter_3criteria(Aff<=-6.0 & CNNscore>=0.70 & CNNaff>=6.0)="
        f"{((ok_gn['gnina_affinity_kcal']<=-6.0)&(ok_gn['gnina_cnn_pose_score']>=0.70)&(ok_gn['gnina_cnn_affinity']>=6.0)).sum()}"
    )

    final5_df = pd.read_csv(os.path.join(EXP_DIR, "step5_final_priority_candidates.csv"))
    final5_csv = final5_df.loc[final5_df["pass_docking_filter"]].to_csv(index=False)
    cross_2xkw_csv = open(os.path.join(EXP_DIR, "step5_cross_docking_2xkw.csv"), "r", encoding="utf-8-sig").read()

    reinv1_gen = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_generated.csv"))
    reinv1_seeds = reinv1_gen["parent_chembl_id"].value_counts().to_dict()
    reinv1_sum = (
        f"round1_total_generated={len(reinv1_gen)}, round1_3_seeds={reinv1_seeds} (CHEMBL5314241, CHEMBL358058, CHEMBL142221; NOTE: all QED-top-10 evaluated molecules came from CHEMBL5314241 whose parent hERG=0.183 was near the 0.20 cutoff; REINV_044 had steric clash +15.25 kcal/mol so Round 1 docking range is -7.58 to +15.25 kcal/mol)\n"
        + open(os.path.join(EXP_DIR, "step6_reinvent_failure_summary.csv"), "r", encoding="utf-8-sig").read()
    )
    reinv1_eval = open(os.path.join(EXP_DIR, "step6_reinvent_evaluated_top10.csv"), "r", encoding="utf-8-sig").read()

    reinv2_all = pd.read_csv(os.path.join(EXP_DIR, "step6_reinvent_expanded_all.csv"))
    reinv2_summary = (
        f"round2_mechanism=Mol2Mol_similarity_sampling_across_all_5_seeds_WITHOUT_RL + post-hoc_full_ADMET-AI_screening_on_all_184_molecules_before_top10_selection, "
        f"round2_total_generated={len(reinv2_all)}, seeds_used=5 ({sorted(reinv2_all['parent_chembl_id'].unique().tolist())}), "
        f"ro5_pass={int(reinv2_all['ro5_pass'].sum())}, 7_criteria_admet_pass={int(reinv2_all['pass_admet_filter'].sum())}/{len(reinv2_all)} "
        f"({reinv2_all['pass_admet_filter'].mean()*100:.1f}%)"
    )
    attempt_log_md = open(os.path.join(EXP_DIR, "attempt_log.md"), "r", encoding="utf-8").read()
    reinv2_top10 = open(os.path.join(EXP_DIR, "step6_reinvent_full_pipeline_top10.csv"), "r", encoding="utf-8-sig").read()

    return {
        "skill": skill_text,
        "semantic_evidence": Path(EXP_DIR, "report_semantic_evidence.json").read_text(encoding="utf-8"),
        "target_json": target_json,
        "refs_json": refs_json,
        "attempt_log_md": attempt_log_md,
        "counts_csv": counts_csv,
        "failed_csv": failed_csv,
        "consensus_summary": consensus_summary,
        "ctrl_csv": ctrl_csv,
        "gnina_summary": gnina_summary,
        "final5_csv": final5_csv,
        "cross_2xkw_csv": cross_2xkw_csv,
        "reinv1_sum": reinv1_sum,
        "reinv1_eval": reinv1_eval,
        "reinv2_summary": reinv2_summary,
        "reinv2_top10": reinv2_top10,
    }


def call_solar_pro4(api_key, ctx, extra_feedback=""):
    url = "https://api.upstage.ai/v1/chat/completions"
    system_prompt = (
        "너는 AI딥러닝 기초 기말 프로젝트 최종 보고서를 작성하는 전문 과학 보고서 작성 에이전트다.\n"
        "제공된 SKILL.md 규칙(22-Point 게이트 포함)과 experiment/ 실측 데이터만 근거로 완전히 새로운 한국어 학술 보고서를 Markdown으로 작성하라.\n\n"
        "엄격 준수 마커 및 형식 규칙:\n"
        "1. 최상위 제목(# ) 1개, 대제목(## 1. ~ ## 8. 참고문헌 (References), ## 6. 종합 결론 포함), 소제목(### 2.1., ### 2.2., ### 3.1., ### 3.2., ### 4.1., ### 4.2., ### 4.3., ### 5.1., ### 5.2., ### 7.1., ### 7.2. — 반드시 마침표 포함; ## 6. 종합 결론은 소제목 없이 2문단으로 작성).\n"
        "2. Write exactly seven tables, each with at most six columns. Keep every table title free of source paths. Place each title marker directly above its table without bold or backticks.\n"
        "   [TABLE_TITLE: 표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교]\n"
        "   [TABLE_TITLE: 표 2. 가상 스크리닝 파이프라인 구성 모델 사양 및 선정 근거]\n"
        "   [TABLE_TITLE: 표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약]\n"
        "   [TABLE_TITLE: 표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교]\n"
        "   [TABLE_TITLE: 표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교]\n"
        "   [TABLE_TITLE: 표 6. REINVENT4 2차 확장 ADMET 통과 분자 대표 6종의 선별된 10종의 추가 모델 평가 결과]\n"
        "   [TABLE_TITLE: 표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력] (열 헤더 고정: `| 오류·시행착오 항목 | 발생 단계 | 원인 진단 | 개선 조치 | 적용 결과 |`)\n"
        "3. **시각 중심 간결 서술 (Visual-First Concise Prose — 가장 중요!)**: 장황한 줄글 설명을 줄이고 10개 그림과 7개 표가 말하게 하라! 각 일반 서술 문단은 **2~3문장(약 150~240자)** 이내로 핵심 인사이트·원인·범위만 압축 서술하여 전체 보고서가 그림 10개 + 표 7개 + 6절 종합 결론을 모두 포함하고도 **반드시 16~19쪽(20쪽 이하 필수)** 안에 들어오게 하라. 특히 **3.2절 표 3 앞 도입은 단 1문장**으로만 쓰고 표 3에 있는 단계별 숫자를 줄글로 반복 나열하지 말며, **5.1절에서도 1차 hERG 탈락 원인을 표 5 앞뒤로 두 번 반복하지 마라.**\n"
        "   정확히 **10개의 그림**을 순서대로 본문 흐름 속에 분산 배치하되(절대 두 그림을 연속 배치 금지! 모든 두 그림 사이에는 반드시 최소 1개 이상의 해설 문단 또는 표를 배치), 마커를 단독 줄로 작성하라. `[FIGURE: ...]` 마커가 자동으로 캡션을 생성하므로 별도의 `그림 N.` 줄을 중복 작성하지 마라! **다중 패널 그림(그림 1, 2, 3, 4, 5, 8, 9, 10)의 캡션에는 반드시 `(a)`와 `(b)`를 모두 포함**하고 모든 캡션은 55자 이상으로 작성하라:\n"
        "   - 3.1절: `[FIGURE: fig1_screening_funnel.png | 그림 1. (a) 선별·평가 6개 모델과 생성 1개 모델(총 7개) 가상 스크리닝 워크플로 모식도 및 (b) ChEMBL 원시 데이터부터 최종 우선 후보까지의 단계별 로그 축소 funnel.]`\n"
        "   - 3.2절: `[FIGURE: fig2_scaffold_diversity.png | 그림 2. (a) Stage 4–5 분자량 대 LogP 화학 공간 분포(747개 고유 골격) 및 (b) 최종 후보의 청록색 Bemis–Murcko 골격 강조와 추출 골격 구조.]`\n"
        "   - 4.1절: `[FIGURE: fig3_multimodel_consensus.png | 그림 3. (a) 927종 골격 대표의 Tox21 GNN 중앙 백분위 대 MoLFormer-XL 유사도 산점도와 (b) 상위 후보의 모델별 백분위 순위 히트맵.]`\n"
        "   - 4.2절(표 4 앞): `[FIGURE: fig4_3d_docking_poses.png | 그림 4. py3Dmol로 렌더링한 PDB 5Y2O 결합 포켓 3D 도킹 포즈: (a) 결정 리간드 8N6과 재도킹 Pioglitazone(단방향 최근접 중원자 거리 RMS 0.95 Å), (b) 거울상 쌍 CHEMBL358058·CHEMBL142221, (c) CHEMBL5314241, (d) 최종 후보 CHEMBL184599.]`\n"
        "   - 4.2절(표 4 및 해설 문단 뒤): `[FIGURE: fig5_gnina_docking_comparison.png | 그림 5. (a) PDB 5Y2O 주 구조 대 PDB 2XKW 교차 도킹 친화도 일관성 비교 및 (b) 5Y2O 3D CNN Affinity·CNN Pose Score 비교.]`\n"
        "   - 4.2절(그림 5 뒤): `[FIGURE: fig6_pocket_residue_contacts.png | 그림 6. 양성 대조군과 최종 후보 5종이 PDB 5Y2O 포켓의 주요 아미노산 잔기 19개에 대해 보이는 최소 중원자 접촉 거리 행렬(6.0 \u00c5 미만 값만 표기하고 상한으로 제한된 칸은 비움).]`\n"
        "   - 4.3절: `[FIGURE: fig7_final_structures.png | 그림 7. 양성 대조군 Pioglitazone과 최종 우선 검토 후보 5종의 2D 화학 구조 및 핵심 지표(5Y2O Affinity, CNN Pose Score, QED) 카드.]`\n"
        "   - 4.3절(불릿 카드 뒤): `[FIGURE: fig8_admet_safety_profile.png | 그림 8. (a) 최종 후보 5종의 7개 ADMET-AI 안전성·흡수 프로파일과 (b) 동일한 최종 후보 5종의 수용해도(logS) 대 hERG 안전 마진 분포.]`\n"
        "   - 5.1절(표 5 뒤): `[FIGURE: fig9_reinvent_tradeoff.png | 그림 9. (a) REINVENT4 1차 탐색 상위 10종의 항목별 ADMET 탈락 건수(hERG 10/10) 대 2차 전수 스크리닝 통과율(60/184) 및 (b) 5Y2O 도킹 친화도 대 hERG 안전성 분포.]`\n"
        "   - 5.2절(표 6 뒤): `[FIGURE: fig10_reinvent_parent_derivative.png | 그림 10. (a) 부모 후보(CHEMBL358058, CHEMBL184599)에서 유도체(REINVX_096, REINVX_140)로의 2D 구조 변환 및 (b) 추가 평가 핵심 지표 변화량 비교.]`\n"
        "4. 엄격 볼드 배치: 첫 줄은 반드시 `# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장`으로만 시작하고, 그 아래에 별도의 부제 줄이나 `**AI딥러닝...**` 볼드 줄을 절대 쓰지 마라(부제는 DOCX 빌더가 자동 생성함). 일반 서술 문단 내부에는 **볼드**를 단 한 번도 쓰지 마라! 4.3절 최종 후보 5종 해설과 7.2절 한계·후속 검토 제안 5개 항목은 반드시 `- **CHEMBL5314241**: 본문...`처럼 하이픈(`- `)으로 시작하는 단일문단 불릿 카드로 작성하고, 짧은 리드인 구절에만 볼드를 사용하라. `[TABLE_TITLE:...]`와 `[FIGURE:...]`에는 절대 `**`를 붙이지 마라.\n"
        "5. 금지 표현·문체 및 수치·인용 위생: `100%`, `완벽한`, `순수한`, `입증된`, `확정된`, `역대급`, `성공적으로`, `대폭`, `불구하고`, `구조가 두드러진다`, `엄격 7종`, `엄격 ADMET`, `교훈`, `Lesson Learned`, `향후 계획`, `검토 계획`, `검증 계획`, 한글 골격 음차(`시아노피라졸린`, `하이드록시아다만탄`, `메톡시-하이드록시피리딘`, `바이사이클릭`, `옥타하이드로나프탈렌`, `데칼린계`), 수업 메타 발언(`수업 예시`, `과제 배점`, `수업자료에서`), `->`, `→`(표 셀 포함 금지), 본문·표 내 `[1]`, `[5][7]` 등 대괄호 숫자 인용 태그 금지(외부 논문만 첫 핵심 소개 위치에 `(Swanson et al., 2024)` 등 `(저자, 연도)` 괄호 표기), 광학회전 `(+)`/`(-)`, 본문·표 제목·표 셀 내 `.csv`/`.py`/`.md`/`experiment/` 경로 노출을 전면 금지한다. 또한 `~이며 ~하지 않는다`, `~일 뿐 ~가 아니다` 식의 방어적 부정문 반복(특히 2.1절 Open Targets 점수 설명, 4.1절 그림 3 뒤 MoLFormer 설명, 7.2절 한계 카드 5개)을 피하고, 각 지표의 정의와 모델링 범위를 긍정문과 다양한 문장 구조로 직접 서술하라(`아니라`는 보고서 전체 2회 이하). 숫자는 한국어 혼합 수사(`289만 7,819`) 대신 표준 천 단위 쉼표 정수(`2,897,819`)만 사용하고 근거 없는 어림수(`99.8%` 대신 정확한 `99.94%` 또는 `0.32%`)를 절대 쓰지 마라.\n"
        "6. 과학적 사실 및 참고문헌 DOI/PMID 엄밀성: (a) 2.1절에서 Open Targets 상위 표적 중 `KCNJ11`·`ABCC8`을 소분자 도킹 적합성 기준에서 제외하고 `GCK`·`PPARG` 비교군을 구성한 근거와 최종 `PPARG` 선택 근거를 분리 서술하며(`불구하고` 금지), 기존 TZD 계열 작용제의 체액 저류·울혈성 심부전 위험은 `(Nesto et al., 2003)`, 골절 위험 증가는 `(Loke et al., 2009)`로 각각 인용하라; 2.2절에서는 `PDB 5Y2O` 결합 포켓과 공결정 리간드 `8N6`의 3D 시각화가 4.2절 `그림 4(a)`에 제시됨을 안내하라; (b) Consensus는 927종 내 백분위(0~1, 상위 30%=pct_rank>=0.70) 기준 models_in_top30pct(4개 모두 진입 7종, 3개 이상 168종) 내림차순 -> min_pct_rank -> median_pct_rank 내림차순 상위 30종 선별임; (c) 양성 대조군 선정 근거(`Pioglitazone` = 임상 승인 `thiazolidinedione (TZD)` 계열 `PPARG` 작용제이자 `PDB 5Y2O` 공결정 리간드 `8N6`, `Rosiglitazone` = 동일 `TZD` 계열 임상 승인 `PPARG` 작용제 비교 기준)를 4.2절 도입에 밝히고, GNINA 도킹 대상 총 32종(후보 30종 + 대조군 2종) 중 총 31종(후보 29종 + 대조군 2종)이 완료되고 `CHEMBL2373953` 1종이 RDKit 3D 컨포머 임베딩 실패(embed_failed)였음을 정확히 기술하라(`Pioglitazone` 재도킹 값 `0.95 Å`는 각 재도킹 중원자에서 결정 리간드 `8N6`의 최근접 중원자까지 거리들의 제곱평균제곱근인 단방향 지표이며 표준 RMSD와 구분; 최종 5종 도킹 필터는 Aff<=-6.0 13종, CNNscore>=0.70 11종, CNNaff>=6.0 5종 3중 기준; 표 4 대조군 2종의 QED 및 DILI/hERG 열은 `—` 표기; 포켓 접촉 행렬은 대조군과 최종 5종만 다루며 대조군의 SER289/TYR327/HIS449/TYR473 극성 네트워크 및 CHEMBL5314241의 SER289/TYR327/HIS449 근접 접촉을 나머지 네 후보의 CYS285/ILE341/LEU330/GLU259/SER342 arm II/β-sheet 서브포켓을 비교; REINVENT4 유도체는 5절에서만 다룸); (d) REINVENT4(시퀀스 기반 생성 사전학습 모델 + Mol2Mol) 1차(3종 Seed: CHEMBL5314241/358058/142221, 49종 생성, QED 상위 10종 전원 CHEMBL5314241 파생으로 0/10 hERG > 0.2 탈락, 도킹 범위 -7.58~+15.25)와 2차(RL 없이 5종 전체 Seed Mol2Mol 샘플링 184종 확장 후 전수 ADMET-AI 선스크리닝으로 7종 ADMET 기준 통과 60/184=32.6% 확보, Top 10 재평가 완료, 동일 3중 도킹 필터 통과 5/10)를 구분하고 표 6에는 REINVX_096, REINVX_173, REINVX_140을 포함한 대표 6종과 `QED / logS` 계산·예측값을 제시하라(REINVX_096/173은 부모 대비 Vina Affinity가 소폭 약화되었으나 CNN Pose Score·CNN Affinity 향상, REINVX_140은 세 도킹 지표 모두 개선; 편집 방침 문장 금지); (e) 화학 구조·골격명은 반드시 영어로 표기하라: `CHEMBL5314241`은 `methoxy-hydroxypyridine` 및 `bicyclic diamine carboxylic acid` scaffold, `CHEMBL184599`는 `cyanopyrazoline-hydroxyadamantane` scaffold, `CHEMBL1077087`은 `hexahydronaphthalene carboxylic acid` scaffold로 표기하며, `F[PH](F)(F)(F)(F)F`는 `hexafluorophosphate`(`육플루오린화 인산염` 병기 가능), `MONDO_0005148`은 제2형 당뇨병 질병 식별자, Open Targets `0.861`/`0.868`은 종합 연관 점수임; (f) `## 6. 종합 결론`(2문단)을 `## 7. 반복 개선 이력, 한계점 및 후속 검토 제안`(`### 7.1.`, `### 7.2.`) 앞에 두고, `## 8. 참고문헌 (References)`은 `references_verified.json`의 `citation` 문자열 11개(논문 8건의 정확한 `https://doi.org/...`와 콜론이 붙은 `PMID:<id>` 포함)를 글자 그대로 `1.` ~ `11.` 번호 목록으로 기재하되 본문에서는 `[1]`~`[11]` 대괄호 태그 없이 논문 8편만 `(Zdrazil et al., 2024)`, `(Swanson et al., 2024)`, `(Li et al., 2021)`, `(Ross et al., 2022)`, `(McNutt et al., 2021)`, `(Loeffler et al., 2024)`, `(Nesto et al., 2003)`, `(Loke et al., 2009)` 형식으로 인용하라."
    )

    user_prompt = f"""=== skill/screening-report/SKILL.md ===
{ctx['skill']}

=== experiment/target_selection.json ===
{ctx['target_json']}

=== experiment/references_verified.json (USE EXACT CITATION STRINGS INCLUDING DOI & PMID:) ===
{ctx['refs_json']}

=== experiment/attempt_log.md (Iterative Fixes for Section 7.1 Table 7) ===
{ctx['attempt_log_md']}

=== experiment/counts.csv ===
{ctx['counts_csv']}

=== experiment/failed_admet_rows.csv (15 rows) ===
{ctx['failed_csv']}

=== Step 4 Multi-Model Consensus Summary (experiment/step4_merged_927.csv) ===
{ctx['consensus_summary']}

=== experiment/step5_gnina_results.csv (Controls + Summary) ===
{ctx['gnina_summary']}
{ctx['ctrl_csv']}

=== experiment/step5_final_priority_candidates.csv (Final 5 passed) ===
{ctx['final5_csv']}

=== experiment/step5_cross_docking_2xkw.csv ===
{ctx['cross_2xkw_csv']}

=== experiment/step6_reinvent_failure_summary.csv (Round 1: 3 seeds, 49 generated, Top 10 evaluated) ===
{ctx['reinv1_sum']}

=== experiment/step6_reinvent_evaluated_top10.csv (Round 1 Top 10) ===
{ctx['reinv1_eval']}

=== REINVENT4 Round 2 Summary & Full Pipeline Top 10 ===
{ctx['reinv2_summary']}
{ctx['reinv2_top10']}
=== Verified interpretation evidence (corrected structure, counts and figure semantics) ===
{ctx['semantic_evidence']}
{extra_feedback}

위 SKILL.md와 실측 experiment/ 데이터를 바탕으로 22-Point 게이트를 모두 통과하는 시각 중심(Visual-First) 최종 보고서(1~8절 체계: 6. 종합 결론, 7. 반복 개선 이력·한계·후속 검토 제안, 8. 참고문헌)를 한국어 Markdown으로 작성해 줘. 특히 10개의 그림과 7개의 표가 풍부하게 들어가므로 줄글 설명은 핵심만 2~3문장 단위로 간결하게 줄여 전체 쪽수가 16~19쪽(절대 20쪽 이하)이 되도록 작성하라."""

    payload = {
        "model": "solar-pro4",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "reasoning_effort": "low",
        "temperature": 0.2,
        "max_tokens": 32768,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    print("Calling Upstage solar-pro4 API (reasoning_effort=low, max_tokens=32768)...")
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"].get("content") or ""
    print("Solar Pro 4 usage:", data.get("usage", {}))
    return content


def export_pdf(docx_path, pdf_path):
    ps = f"""
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Open("{docx_path}")
$doc.SaveAs([ref]"{pdf_path}", [ref]17)
$doc.Close()
$word.Quit()
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


def call_solar_pro4_repair(api_key, draft_md, audit_log, refs_json, attempt_log_md):
    url = "https://api.upstage.ai/v1/chat/completions"
    skill_text = Path(SKILL_PATH).read_text(encoding="utf-8")
    semantic_evidence = Path(EXP_DIR, "report_semantic_evidence.json").read_text(encoding="utf-8")
    payload = {
        "model": "solar-pro4",
        "messages": [
            {
                "role": "system",
                "content": (
                    "TEXT-ONLY SURGICAL REPAIR (No-Fabrication Rule): 너는 방금 네가 작성한 한국어 학술 보고서 Markdown 초안에서 22-Point 품질 게이트 FAIL 항목만 정밀 수리하는 에이전트다.\n"
                    "하드 제약: 제공된 원고와 references_verified.json, attempt_log.md, report_semantic_evidence.json 및 SKILL.md의 검증된 근거만 사용하라. 외부 검토에서 발견한 오류는 검증된 새 근거로 바로잡고, 관계없는 문장은 보존하라. 새 수치나 인용을 추측하지 마라.\n"
                    "수리 지침:\n"
                    "0. REINVENT4는 '시퀀스 기반 생성 사전학습 모델(Mol2Mol 유사도 샘플링)'로만 긍정 정의하라. 다른 생성 아키텍처를 언급하는 부정형 비교절도 삭제하라. FAIL과 관계없는 문장, 표, 그림 캡션, 인용은 글자 그대로 보존하라.\n"
                    "1. Gate 19 (check_numbers): '289만 7,819' 같은 한글 혼합 수사는 표준 '2,897,819'로 바꾸고, 원자료에 없는 어림수 '99.8%'는 정확한 'Stage 1 대비 Stage 4 저독성 단계까지의 누적 제거율 99.94%(직전 단계 대비 통과율 0.32%)'로 교체하라.\n"
                    "2. Gate 12 & Gate 20 (citations): 본문과 표의 `[1]`~`[11]` 대괄호 숫자 인용 태그는 전부 제거하고 논문 8편만 첫 소개 위치에 `(Zdrazil et al., 2024)`, `(Swanson et al., 2024)`, `(Li et al., 2021)`, `(Ross et al., 2022)`, `(McNutt et al., 2021)`, `(Loeffler et al., 2024)`, `(Nesto et al., 2003)`, `(Loke et al., 2009)`로 괄호 표기하며, `## 8. 참고문헌 (References)`의 1. ~ 11. 항목은 반드시 아래 제공된 `references_verified.json`의 `citation` 문자열 그대로(모든 `https://doi.org/...`와 콜론이 붙은 `PMID:...` 및 `Accessed 2026-12-04` 포함) 교체하라.\n"
                    "3. Keep all seven table titles free of source paths; retain provenance only in internal working notes. Keep Table 7 at five columns (`| 오류·시행착오 항목 | 발생 단계 | 원인 진단 | 개선 조치 | 적용 결과 |`). Ensure `## 6. 종합 결론` (2 paragraphs, no subsections) precedes `## 7. 반복 개선 이력, 한계점 및 후속 검토 제안` (`### 7.1.`, `### 7.2.` with 5 single-paragraph bullet cards) and `## 8. 참고문헌 (References)`.\n"
                    "4. 절대 금지: '100%', '완벽한', '순수한', '입증된', '확정된', '역대급', '성공적으로', '대폭', '불구하고', '구조가 두드러진다', '엄격 7종', '엄격 ADMET', '교훈', 'Lesson Learned', '향후 계획', '검토 계획', '검증 계획', 한글 골격 음차('시아노피라졸린', '하이드록시아다만탄', '메톡시-하이드록시피리딘', '바이사이클릭', '옥타하이드로나프탈렌', '데칼린계' — 반드시 영문 'cyanopyrazoline-hydroxyadamantane', 'methoxy-hydroxypyridine', 'bicyclic diamine carboxylic acid', 'hexahydronaphthalene carboxylic acid' 사용), '->', '→', 본문/표 내 `[1]` 등 대괄호 인용 태그, 본문/표 제목/표 셀 내 '.csv'/'.py'/'.md', '이미다졸린', 'imidazoline', '단순 사이클로헥센', '그래디언트 부스팅', 'VAE 기반'."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"=== AUDIT LOG (FIX ONLY FAILED GATES) ===\n{audit_log}\n\n"
                    f"=== experiment/references_verified.json ===\n{refs_json}\n\n"
                    f"=== experiment/attempt_log.md ===\n{attempt_log_md}\n\n"
                    f"=== VERIFIED SEMANTIC EVIDENCE (OVERRIDES INCORRECT OLD DRAFT CLAIMS) ===\n{semantic_evidence}\n\n"
                    f"=== CURRENT SKILL RULES ===\n{skill_text}\n\n"
                    f"=== YOUR PREVIOUS DRAFT ===\n{draft_md}\n\n"
                    "위 FAIL 항목만 정확히 수리한 완전한 Markdown 보고서 전문을 출력해 줘."
                ),
            },
        ],
        "reasoning_effort": "low",
        "temperature": 0.1,
        "max_tokens": 32768,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    print("Calling Upstage solar-pro4 API for surgical repair (reasoning_effort=low)...")
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print("Solar Pro 4 repair usage:", data.get("usage", {}))
    content = data["choices"][0]["message"].get("content") or ""
    if not content.strip():
        raise RuntimeError("Solar Pro 4 returned empty content; existing report must be preserved.")
    return content


def call_solar_pro4_patches(api_key, draft_md, feedback):
    """Let Solar author literal replacements without regenerating valid paragraphs."""
    evidence = Path(EXP_DIR, "report_semantic_evidence.json").read_text(encoding="utf-8")
    payload = {
        "model": "solar-pro4", "reasoning_effort": "low", "temperature": 0.1, "max_tokens": 32768,
        "messages": [
            {"role": "system", "content": (
                "You repair Korean scientific prose using verified evidence. Return ONLY a JSON array of "
                "objects with string keys old and new. Each old is an exact literal substring from the "
                "provided manuscript; each new is the complete grammatical correction authored by you. "
                "Use minimal replacements and fix every requested item, including repeated occurrences. "
                "Copy every old substring EXACTLY from the manuscript. Keep replacements non-overlapping; "
                "never include both a paragraph replacement and a separate replacement inside that paragraph. "
                "Do not change unrelated numbers, tables, captions, citations or section structure. "
                "All replacements will be checked and applied by the generator, followed by DOCX/PDF builds. "
                "No explanatory text or Markdown fences. Do not create new factual claims." )},
            {"role": "user", "content": f"REVIEWER CORRECTIONS:\n{feedback}\nVERIFIED EVIDENCE:\n{evidence}\nMANUSCRIPT:\n{draft_md}"},
        ],
    }
    request = urllib.request.Request(
        "https://api.upstage.ai/v1/chat/completions", data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"})
    print("Calling Solar Pro 4 for literal prose repair patches...")
    with urllib.request.urlopen(request, timeout=240) as response:
        result = json.loads(response.read().decode("utf-8"))
    print("Solar Pro 4 patch usage:", result.get("usage", {}))
    content = result["choices"][0]["message"].get("content") or ""
    if not content.strip():
        raise RuntimeError("Empty patch response rejected; existing report preserved.")
    patches = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip()))
    import tempfile
    patch_record = Path(tempfile.gettempdir()) / "dl_solar_last_prose_patches.json"
    patch_record.write_text(json.dumps(patches, ensure_ascii=False, indent=2), encoding="utf-8")
    if not isinstance(patches, list) or not patches:
        raise ValueError("Expected a nonempty literal patch array")
    return apply_solar_patches(draft_md, patches)


def apply_solar_patches(draft_md, patches):
    revised = draft_md
    for patch in patches:
        old, new = patch["old"], patch["new"]
        if isinstance(old, str) and old not in revised and re.match(r"^CHEMBL\d+:", old):
            # Preserve the existing candidate-card Markdown when Solar quotes plain text.
            old = re.sub(r"^(CHEMBL\d+):", r"- **\1**:", old, count=1)
            new = re.sub(r"^(CHEMBL\d+):", r"- **\1**:", new, count=1)
        if not isinstance(old, str) or not old or not isinstance(new, str) or old not in revised:
            raise ValueError(f"Solar patch does not match current manuscript: {old[:160]!r}; no files changed.")
        revised = revised.replace(old, new)
    print(f"Applied {len(patches)} Solar-authored replacements in memory")
    return revised


def main():
    parser = argparse.ArgumentParser(description="Generate or repair the Solar Pro 4 report.")
    parser.add_argument("--repair-only", action="store_true")
    parser.add_argument("--repair-feedback", help="Reviewer feedback to repair before rebuilding an existing draft.")
    parser.add_argument("--repair-feedback-file", type=Path, help="UTF-8 reviewer feedback file.")
    parser.add_argument("--repair-patches", action="store_true", help="Ask Solar for literal replacements instead of a full manuscript.")
    parser.add_argument("--apply-solar-patches", type=Path, help="Apply reviewed Solar-authored JSON patches without another API call.")
    args = parser.parse_args()
    api_key = get_upstage_api_key()
    ctx = load_all_evidence()
    md_out = os.path.join(REP_DIR, "final_report_solar_pro4.md")
    docx_out = os.path.join(REP_DIR, "final.docx")
    pdf_out = os.path.join(REP_DIR, "final.pdf")

    if args.repair_only and os.path.exists(md_out):
        print("\n=== RUNNING SURGICAL REPAIR ON EXISTING SOLAR PRO 4 DRAFT ===")
        md_text = open(md_out, "r", encoding="utf-8").read()
    else:
        print("\n=== SOLAR PRO 4 GENERATION ATTEMPT 1 ===")
        md_text = call_solar_pro4(api_key, ctx, extra_feedback="\n분량 안내: 그림 10개, 표 7개, 6절 종합 결론이 포함되므로 줄글 본문은 약 12,000~14,500자 수준의 간결하고 밀도 높은 학술 서술로 작성하여 PDF 총 페이지가 16~19쪽(20쪽 이하)에 안착하게 하라.")
    feedback = args.repair_feedback or ""
    if args.repair_feedback_file:
        feedback += "\n" + args.repair_feedback_file.read_text(encoding="utf-8")
    if args.apply_solar_patches:
        md_text = apply_solar_patches(md_text, json.loads(args.apply_solar_patches.read_text(encoding="utf-8")))
    elif feedback:
        if args.repair_patches:
            md_text = call_solar_pro4_patches(api_key, md_text, feedback)
        else:
            md_text = call_solar_pro4_repair(api_key, md_text, feedback, ctx["refs_json"], ctx["attempt_log_md"])
    for attempt in range(1, 4):
        if not md_text.strip() or "## 8." not in md_text:
            raise RuntimeError("Incomplete manuscript rejected before replacing report files.")
        with open(md_out, "w", encoding="utf-8") as f:
            f.write(md_text)
        print(f"Saved {md_out} ({len(md_text)} chars)")
        sync_skill_ref_if_within_bands()

        build_docx(md_out, docx_out)
        export_pdf(docx_out, pdf_out)

        proc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", "audit_report_quality.py")],
            capture_output=True, text=True, encoding="utf-8", errors="ignore"
        )
        print(proc.stdout)
        if proc.returncode == 0:
            print(f"SUCCESS: Solar Pro 4 authored report PASSED 22/22 gates on round {attempt}!")
            sys.exit(0)
        if attempt < 3:
            print(f"Round {attempt} had failures; invoking Solar Pro 4 surgical repair...")
            md_text = call_solar_pro4_repair(api_key, md_text, proc.stdout, ctx["refs_json"], ctx["attempt_log_md"])

    print("WARNING: Did not pass all 22 gates within 3 rounds.")
    sys.exit(1)


if __name__ == "__main__":
    main()
