import os
import sys
import json
import sqlite3
import urllib.request
import subprocess
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"C:\Users\DS\NY\deep-learning\deep-learning-final-project"
EXP_DIR = os.path.join(ROOT, "experiment")
REP_DIR = os.path.join(ROOT, "report")
SKILL_PATH = os.path.join(ROOT, "skill", "screening-report", "SKILL.md")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_final_docx import build_docx


def get_upstage_api_key():
    key = os.environ.get("UPSTAGE_API_KEY")
    if key:
        return key
    conn = sqlite3.connect(r"C:\Users\DS\.local\share\opencode\opencode.db")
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
        f"ro5_pass={int(reinv2_all['ro5_pass'].sum())}, strict_7_admet_pass={int(reinv2_all['pass_admet_filter'].sum())}/{len(reinv2_all)} "
        f"({reinv2_all['pass_admet_filter'].mean()*100:.1f}%)"
    )
    reinv2_top10 = open(os.path.join(EXP_DIR, "step6_reinvent_full_pipeline_top10.csv"), "r", encoding="utf-8-sig").read()

    return {
        "skill": skill_text,
        "target_json": target_json,
        "refs_json": refs_json,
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
        "제공된 SKILL.md 규칙(18-Point 게이트 포함)과 experiment/ 실측 데이터만 근거로 완전히 새로운 한국어 학술 보고서를 Markdown으로 작성하라.\n\n"
        "엄격 준수 마커 및 형식 규칙:\n"
        "1. 최상위 제목(# ) 1개, 대제목(## 1. ~ ## 7. 참고문헌 (References)), 소제목(### 2.1. ~ ### 6.2. — 반드시 마침표 포함).\n"
        "2. 정확히 7개의 표를 작성하되, **모든 표는 반드시 6열 이하**로 작성하라(특히 표 4는 정확히 6열: `ID | 5Y2O / 2XKW Aff | 5Y2O CNN Score | 5Y2O CNN Aff | QED | DILI / hERG`, 표 6은 정확히 6열: `신규 생성 ID | 부모 후보 | QED | DILI / hERG | GAT / AFP / MF | 5Y2O Aff / CNN Score`). 각 표 바로 위에 `**`나 백틱 없이 단독 줄로 다음 마커를 작성하라:\n"
        "   [TABLE_TITLE: 표 1. Open Targets 기반 제2형 당뇨병 저분자 후보 표적 비교 (출처: experiment/target_selection.json)]\n"
        "   [TABLE_TITLE: 표 2. Virtual Screening 파이프라인 구성 모델 사양 및 선정 근거 (출처: scripts/step3_filter_admet_scaffold.py, scripts/step4a_tox21_gnn_pparg.py, scripts/step4b_molformer_pparg.py, scripts/step5b_run_gnina_gpu.py, scripts/step6d_reinvent_expanded_admet_gnina.py)]\n"
        "   [TABLE_TITLE: 표 3. 단계별 후보 수 변화, 통과율 및 실패 기록 요약 (출처: experiment/counts.csv, experiment/audit.csv, experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv)]\n"
        "   [TABLE_TITLE: 표 4. 양성 대조군 2종 및 최종 우선 검토 후보 5종의 5Y2O·2XKW 도킹 및 핵심 ADMET 비교 (출처: experiment/step5_final_priority_candidates.csv, experiment/step5_cross_docking_2xkw.csv, experiment/step5_gnina_results.csv)]\n"
        "   [TABLE_TITLE: 표 5. REINVENT4 1차 탐색 대 2차 대량 확장 탐색 비교 (출처: experiment/step6_reinvent_evaluated_top10.csv, experiment/step6_reinvent_failure_summary.csv, experiment/step6_reinvent_expanded_all.csv)]\n"
        "   [TABLE_TITLE: 표 6. REINVENT4 2차 확장 엄격 ADMET 통과 분자 상위 6종의 풀 파이프라인 순환 검증 결과 (출처: experiment/step6_reinvent_full_pipeline_top10.csv)]\n"
        "   [TABLE_TITLE: 표 7. 파이프라인 구축·검증 과정의 주요 오류 진단 및 해결 이력 (출처: experiment/failed_admet_rows.csv, experiment/step5_gnina_results.csv, experiment/step6_reinvent_failure_summary.csv)]\n"
        "3. 정확히 6개의 그림을 본문 흐름 속에 분산 배치(절대 두 그림을 연속 배치 금지! 각 그림 앞뒤에 도입/해석 문단 필수)하고, 마커를 단독 줄로 작성하라. `[FIGURE: ...]` 마커가 자동으로 캡션을 생성하므로, 마커 위나 아래에 별도의 `그림 N. ...` 줄을 절대 중복 작성하지 마라! (그림 3과 그림 6 캡션에 반드시 (a)와 (b) 포함, 캡션 60자 이상):\n"
        "   [FIGURE: fig1_screening_funnel.png | 그림 1. ...]\n"
        "   [FIGURE: fig2_multimodel_consensus.png | 그림 2. ...]\n"
        "   [FIGURE: fig3_gnina_docking_comparison.png | 그림 3. (a) ... (b) ...]\n"
        "   [FIGURE: fig4_final_structures.png | 그림 4. ...]\n"
        "   [FIGURE: fig5_admet_safety_profile.png | 그림 5. ...]\n"
        "   [FIGURE: fig6_reinvent_tradeoff.png | 그림 6. (a) ... (b) ...]\n"
        "4. 엄격 볼드 배치: 첫 줄은 반드시 `# 제2형 당뇨병 PPARG 표적 다단계 딥러닝 가상 스크리닝 및 화학 공간 확장`으로만 시작하고, 그 아래에 별도의 부제 줄이나 `**AI딥러닝...**` 볼드 줄을 절대 쓰지 마라(부제는 DOCX 빌더가 자동 생성함). 일반 서술 문단 내부에는 **볼드**를 단 한 번도 쓰지 마라! 4.3절 최종 후보 5종 해설과 6.2절 한계 항목은 반드시 `- **CHEMBL5314241**: 본문...`처럼 하이픈(`- `)으로 시작하는 불릿 카드로 작성하고, 짧은 리드인 구절에만 볼드를 사용하라. `[TABLE_TITLE:...]`와 `[FIGURE:...]`에는 절대 `**`를 붙이지 마라.\n"
        "5. 금지 표현 절대 사용 금지: 100%, 완벽한, 순수한, 입증된, 확정된, 역대급, 성공적으로, 대폭, 수업 예시, 과제 배점, 수업자료에서, `->`, `→`(표 셀 포함 어디에도 유니코드 화살표 절대 금지! '에서 ~으로'로 서술), 광학회전 (+)/(-), 본문 내 CSV 파일명(`counts.csv`, `audit.csv`, `failed_admet_rows.csv` 등 — 오직 `[TABLE_TITLE: ... (출처: ...)]` 괄호 안에만 허용).\n"
        "6. 과학적 사실 엄밀성: (a) Consensus는 927종 내 백분위(0~1, 상위 30%=pct_rank>=0.70) 기준 models_in_top30pct(4개 모두 진입 7종, 3개 이상 168종) -> min_pct_rank -> median_pct_rank 내림차순 상위 30종 선별임; (b) GNINA 도킹 대상은 후보 30종 + 양성 대조군 2종 = 총 32종이며 후보 29종 + 대조군 2종이 완료되고 CHEMBL2373953 1종이 RDKit 3D 컨포머 임베딩 실패(embed_failed)였고, 최종 5종 도킹 필터는 Aff<=-6.0(13종), CNNscore>=0.70(11종), CNNaff>=6.0(5종) 3중 기준임(표 4 대조군 2종의 QED 및 DILI/hERG 열은 반드시 '—'로 표기); (c) REINVENT4(시퀀스 기반 생성 사전학습 모델 + Mol2Mol, VAE 아님) 1차(3종 Seed: CHEMBL5314241/358058/142221, 49종 생성, QED 상위 10종 전원 CHEMBL5314241 파생으로 0/10 hERG > 0.2 탈락, 도킹 범위 -7.58~+15.25)와 2차(RL 없이 5종 전체 Seed Mol2Mol 샘플링 184종 확장 후 사후 ADMET-AI 전수 스크리닝으로 60/184=32.6% 확보, Top 10 전원 통과)를 엄격 구분하고 표 6에는 반드시 REINVX_096, REINVX_173, REINVX_140을 포함한 대표 6종을 기재하라; (d) REINVX_096(-7.66)/REINVX_173(-7.40)은 부모 CHEMBL358058(-7.77) 대비 Vina Affinity는 소폭 약화되었으나 CNN Pose Score(0.9095, 0.9004)와 CNN Affinity(6.756, 6.706)가 향상됨을 명시하고, REINVX_140은 세 도킹 지표 모두 개선됨을 구분; (e) MoLFormer-XL은 대조군과의 코사인 유사도이며, CHEMBL5314241은 메톡시-하이드록시피리딘 및 바이사이클릭 디아민 카복실산 구조, CHEMBL184599는 시아노피라졸린-하이드록시아다만탄 골격으로만 서술(본문 어디에도 '이미다졸린'이라는 단어를 절대 언급하지 마라), MONDO_0005148은 질병 식별자(MONDO ID)로 표기, F[PH](F)(F)(F)(F)F는 육플루오린화 인산염(인 화합물)로 표기, Open Targets 0.861/0.868은 종합 연관 점수임; (f) 7. 참고문헌은 references_verified.json의 9개 항목을 정확히 1. ~ 9. 번호 목록으로 기재하고 본문에서 [1]~[9]를 모두 개별 인용하라."
    )

    user_prompt = f"""=== skill/screening-report/SKILL.md ===
{ctx['skill']}

=== experiment/target_selection.json ===
{ctx['target_json']}

=== experiment/references_verified.json ===
{ctx['refs_json']}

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
{extra_feedback}

위 SKILL.md와 실측 experiment/ 데이터를 바탕으로 18-Point 게이트를 모두 통과하는 최종 보고서(총 11~15쪽 분량, 문단 억지 압축 없이 충실한 학술 서술)를 한국어 Markdown으로 작성해 줘."""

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


def call_solar_pro4_repair(api_key, draft_md, audit_log):
    url = "https://api.upstage.ai/v1/chat/completions"
    payload = {
        "model": "solar-pro4",
        "messages": [
            {
                "role": "system",
                "content": (
                    "너는 방금 네가 작성한 한국어 학술 보고서 Markdown 초안을 18-Point 품질 게이트 통과 수준으로 정밀 수리하는 에이전트다.\n"
                    "기존 초안의 구조, 7개 표, 6개 그림 마커, 9개 참고문헌, 실측 수치는 그대로 유지하면서 아래 FAIL 항목만 정확히 수정하여 수정된 전체 Markdown을 출력하라.\n"
                    "절대 금지: '100%', '완벽한', '순수한', '입증된', '확정된', '역대급', '성공적으로', '대폭', '->', '→'(표 셀 포함 모든 곳에서 제거), 본문이나 표 셀 내부의 '.csv' 파일명(오직 [TABLE_TITLE: ... (출처: ...)]에만 허용), 중복 [TABLE_TITLE] 줄(표 없이 제목만 있는 줄 삭제), '이미다졸린' 단어 자체(방어적 부정문 포함 완전 삭제하고 시아노피라졸린-하이드록시아다만탄 골격으로만 서술), 'VAE 기반'(시퀀스 기반 생성 사전학습 모델 + Mol2Mol로 수정), '질병 EFO ID | MONDO_0005148'('질병 식별자 (MONDO ID)'로 수정), '플루오린화 황' 또는 'P[PH](F)(F)(F)(F)F'('육플루오린화 인산염(F[PH](F)(F)(F)(F)F)'으로 정확히 수정하고 CHEMBL184599 카드 내 중복된 골격 설명 문장 1개를 정리), '후보 28종'('총 32종(후보 30종 + 대조군 2종)'으로 수정), 표 4 대조군 2종의 QED 및 DILI/hERG 숫자(반드시 '—'로 표기), CHEMBL5314241의 '피리미딘/4급 암모늄'('메톡시-하이드록시피리딘 및 바이사이클릭 디아민 카복실산'으로 수정)."
                ),
            },
            {
                "role": "user",
                "content": f"=== AUDIT LOG (FIX ONLY FAILED GATES) ===\n{audit_log}\n\n=== YOUR PREVIOUS DRAFT ===\n{draft_md}\n\n위 FAIL 항목만 정확히 수정한 완전한 Markdown 보고서 전문을 출력해 줘.",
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
    return data["choices"][0]["message"].get("content") or ""


def main():
    api_key = get_upstage_api_key()
    ctx = load_all_evidence()
    md_out = os.path.join(REP_DIR, "final_report_solar_pro4.md")
    docx_out = os.path.join(REP_DIR, "final.docx")
    pdf_out = os.path.join(REP_DIR, "final.pdf")

    if "--repair-only" in sys.argv and os.path.exists(md_out):
        print("\n=== RUNNING SURGICAL REPAIR ON EXISTING SOLAR PRO 4 DRAFT ===")
        md_text = open(md_out, "r", encoding="utf-8").read()
    else:
        print("\n=== SOLAR PRO 4 GENERATION ATTEMPT 1 ===")
        md_text = call_solar_pro4(api_key, ctx, extra_feedback="\n분량 안내: 총 14~16쪽(약 15,000~19,000자)의 여유 있는 학술 보고서 분량으로 작성하라.")
    for attempt in range(1, 4):
        with open(md_out, "w", encoding="utf-8") as f:
            f.write(md_text)
        print(f"Saved {md_out} ({len(md_text)} chars)")

        build_docx(md_out, docx_out)
        export_pdf(docx_out, pdf_out)

        proc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", "audit_report_quality.py")],
            capture_output=True, text=True, encoding="utf-8", errors="ignore"
        )
        print(proc.stdout)
        if proc.returncode == 0:
            print(f"SUCCESS: Solar Pro 4 authored report PASSED 18/18 gates on round {attempt}!")
            sys.exit(0)
        if attempt < 3:
            print(f"Round {attempt} had failures; invoking Solar Pro 4 surgical repair...")
            md_text = call_solar_pro4_repair(api_key, md_text, proc.stdout)

    print("WARNING: Did not pass all 18 gates within 3 rounds.")
    sys.exit(1)


if __name__ == "__main__":
    main()
