"""Build two presentation decks from the paper figures:
  outreach_intro.pptx  -- general-audience introduction (Korean)
  expert_seminar.pptx  -- expert-level seminar deck (English)
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = Inches(13.333), Inches(7.5)  # 16:9
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GRAY = RGBColor(0x40, 0x40, 0x40)


def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    return prs


def _txbox(slide, l, t, w, h):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    return tf


def title_slide(prs, title, subtitle, author):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tf = _txbox(s, Inches(0.8), Inches(2.2), Inches(11.7), Inches(2.0))
    p = tf.paragraphs[0]; p.text = title
    p.font.size = Pt(36); p.font.bold = True; p.font.color.rgb = NAVY
    tf2 = _txbox(s, Inches(0.8), Inches(4.3), Inches(11.7), Inches(1.0))
    p = tf2.paragraphs[0]; p.text = subtitle
    p.font.size = Pt(20); p.font.color.rgb = GRAY
    tf3 = _txbox(s, Inches(0.8), Inches(5.6), Inches(11.7), Inches(1.2))
    for line in author.split("\n"):
        p = tf3.add_paragraph() if tf3.paragraphs[0].text else tf3.paragraphs[0]
        p.text = line; p.font.size = Pt(16)
    return s


def bullet_slide(prs, title, bullets, note=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tf = _txbox(s, Inches(0.6), Inches(0.35), Inches(12.1), Inches(1.0))
    p = tf.paragraphs[0]; p.text = title
    p.font.size = Pt(28); p.font.bold = True; p.font.color.rgb = NAVY
    tf2 = _txbox(s, Inches(0.9), Inches(1.6), Inches(11.6), Inches(5.3))
    first = True
    for text, lvl in bullets:
        p = tf2.paragraphs[0] if first else tf2.add_paragraph()
        first = False
        p.text = ("• " if lvl == 0 else "– ") + text
        p.level = lvl
        p.font.size = Pt(20 if lvl == 0 else 17)
        p.space_after = Pt(10)
    if note:
        tf3 = _txbox(s, Inches(0.9), Inches(6.8), Inches(11.6), Inches(0.5))
        p = tf3.paragraphs[0]; p.text = note
        p.font.size = Pt(12); p.font.italic = True; p.font.color.rgb = GRAY
    return s


def image_slide(prs, title, img, caption=None, bullets=None):
    """Title on top; image fitted below (left if bullets given)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tf = _txbox(s, Inches(0.6), Inches(0.3), Inches(12.1), Inches(0.9))
    p = tf.paragraphs[0]; p.text = title
    p.font.size = Pt(26); p.font.bold = True; p.font.color.rgb = NAVY
    img_path = HERE / img
    iw, ih = Image.open(img_path).size
    area_w = Inches(7.6) if bullets else Inches(12.1)
    area_h = Inches(5.5) if caption else Inches(5.9)
    scale = min(area_w / iw, area_h / ih)
    pw, ph = int(iw * scale), int(ih * scale)
    left = Inches(0.6) if bullets else int((W - pw) / 2)
    s.shapes.add_picture(str(img_path), left, Inches(1.3), pw, ph)
    if caption:
        tf2 = _txbox(s, Inches(0.6), Inches(6.9), Inches(12.1), Inches(0.5))
        p = tf2.paragraphs[0]; p.text = caption
        p.font.size = Pt(13); p.font.italic = True; p.font.color.rgb = GRAY
    if bullets:
        tf3 = _txbox(s, Inches(8.5), Inches(1.5), Inches(4.4), Inches(5.4))
        first = True
        for text in bullets:
            p = tf3.paragraphs[0] if first else tf3.add_paragraph()
            first = False
            p.text = "• " + text
            p.font.size = Pt(16)
            p.space_after = Pt(10)
    return s


# ====================================================================
# Deck 1: general audience (Korean)
# ====================================================================
def build_outreach():
    prs = new_deck()
    title_slide(
        prs,
        "빛으로 자석을 뒤집다",
        "컴퓨터 시뮬레이션으로 밝히는 초고속 자성 반전 이야기",
        "유천열 (Chun-Yeol You)\nDGIST 물리화학과 · cyyou@dgist.ac.kr")

    bullet_slide(prs, "우리 주변의 자석: 데이터 저장의 심장", [
        ("하드디스크의 정보 1비트 = 아주 작은 자석 하나의 N/S 방향", 0),
        ("자석의 방향을 바꾸는 것이 곧 '쓰기' — 지금 기술은 나노초(10⁻⁹초) 수준", 0),
        ("더 빠르고, 더 적은 에너지로 쓸 수는 없을까?", 0),
        ("1000배 빠른 쓰기를 향한 아이디어: 자기장 대신 빛(레이저)을 쓰자", 1),
    ])

    bullet_slide(prs, "놀라운 발견: 레이저가 자석을 순식간에 바꾼다", [
        ("1996년: 펨토초(10⁻¹⁵초) 레이저 펄스를 맞은 니켈이 1피코초 안에 자성을 잃음", 0),
        ("2007~2012년: 특별한 합금 GdFeCo는 한 발의 레이저 '열'만으로 N/S가 완전히 반전", 0),
        ("자기장이 전혀 없어도 뒤집힌다 — 교과서적 상식을 깨는 현상", 1),
        ("비결: 합금 속 철(Fe)은 빠르게, 가돌리늄(Gd)은 느리게 반응하는 '엇박자'", 0),
    ])

    image_slide(prs, "연구 지도: 이 연구는 어디에 있나",
                "fig1_concept_flow.png",
                caption="30년간의 연구 흐름과 본 연구(초록 상자)의 위치")

    bullet_slide(prs, "컴퓨터 속의 실험실: 원자 시뮬레이션", [
        ("실험은 순간(10⁻¹²초)과 나노 세계를 직접 보기 어려움 → 컴퓨터로 재현", 0),
        ("원자 하나하나의 '스핀(나침반 바늘)' 수천 개를 물리 방정식으로 동시에 계산", 0),
        ("세계 표준 시뮬레이션 코드 LAMMPS: 원자의 움직임과 스핀을 함께 다루는 유일한 대중적 도구", 0),
        ("그런데 레이저 가열 시뮬레이션에 필요한 기능 하나가 빠져 있었음 — 여기서 연구 시작", 1),
    ])

    bullet_slide(prs, "우리가 한 일 ①: 빠진 기능을 만들어 넣다", [
        ("레이저를 맞으면 전자·원자·스핀 세 시스템의 '온도'가 제각각 요동(3-온도 모델)", 0),
        ("전자의 온도를 스핀에 전달하는 연결 고리를 LAMMPS에 새로 구현", 0),
        ("이제 LAMMPS로 레이저 유도 자성 반전을 처음부터 끝까지 시뮬레이션 가능", 1),
    ])

    bullet_slide(prs, "우리가 한 일 ②: 숨어 있던 계산 오류를 발견하다", [
        ("검증 중 이상 발견: 무거운 Gd가 가벼운 Fe보다 '빨리' 반응 — 물리적으로 거꾸로!", 0),
        ("소스 코드를 추적해 원인 규명: 원자마다 다른 자기모멘트를 나누는 항(1/μ)이 누락", 0),
        ("전 세계 연구자가 쓰는 코드에 10년 가까이 숨어 있던 문제 — 수정 코드 제작·공개", 1),
        ("수정 후: 반전 성공률 30% → 90%, 실험과 같은 수준으로", 0),
    ])

    image_slide(prs, "결과: 성공률 지도가 달라졌다",
                "fig6b_phasediagram_corrected.png",
                caption="레이저 세기(세로) × 식는 시간(가로)에 따른 반전 성공률 — 수정 후 최대 90%",
                bullets=[
                    "세로축: 레이저가 만든 전자 온도",
                    "가로축: 열이 식는 시간",
                    "밝은 색일수록 반전 성공률이 높음",
                    "수정 전에는 최대 30%에 그쳤던 성공률이 90%까지 상승",
                ])

    image_slide(prs, "원자 하나하나가 뒤집히는 순간",
                "fig9b_ovito_render.png",
                caption="시뮬레이션 속 스핀(화살표)의 시간 변화: 정렬 → 레이저로 뒤죽박죽 → 반대 방향으로 재정렬")

    bullet_slide(prs, "의미와 전망", [
        ("공개 소프트웨어의 물리적 정확성을 높이는 기여 — 코드·데이터 전체 공개(GitHub)", 0),
        ("원자의 '움직임'까지 함께 계산할 수 있는 유일한 도구가 완성 → 열·변형이 얽힌 새 연구 가능", 0),
        ("응용: 초고속·저전력 자기 메모리, 열보조 자기기록(HAMR), 테라헤르츠 소자", 0),
        ("이 연구의 코드 진단·개발은 AI 코딩 도구(Claude Code)와 협업으로 수행 — 새로운 연구 방식의 사례", 0),
    ], note="논문 준비 중 · 코드: github.com/mirryou-maker/lammps-ultrafast-demag")

    out = HERE / "outreach_intro.pptx"
    prs.save(out)
    print("saved", out.name)
    return out


# ====================================================================
# Deck 2: expert seminar (English)
# ====================================================================
def build_expert():
    prs = new_deck()
    title_slide(
        prs,
        "Three-temperature atomistic spin–lattice dynamics in LAMMPS",
        "Diagnosis and correction of a missing (1/μᵢ) prefactor, validated on GdFeCo all-optical switching",
        "Chun-Yeol You\nDepartment of Physics and Chemistry, DGIST\ncyyou@dgist.ac.kr")

    bullet_slide(prs, "Background: ultrafast demagnetization & AOS", [
        ("Beaurepaire 1996: sub-ps demagnetization of Ni under fs laser pulses", 0),
        ("GdFeCo: single thermal pulse suffices for deterministic switching (Ostler 2012); transient ferromagnetic-like state (Radu 2011)", 0),
        ("Mechanism: antiferromagnetically coupled sublattices with distinct response times, τ ∝ μ within LLG at fixed damping", 0),
        ("Standard theory tool: atomistic spin dynamics (VAMPIRE, UppASD) + two-temperature model", 0),
    ])

    image_slide(prs, "Where this work sits", "fig1_concept_flow.png")

    bullet_slide(prs, "The gap: spin-only ASD vs LAMMPS SPIN", [
        ("VAMPIRE et al.: stochastic LLG on a rigid lattice — no phonons, no strain channel", 0),
        ("LAMMPS SPIN (Tranchida 2018): symplectic coupled spin + lattice MD with real interatomic potentials", 0),
        ("But: spin Langevin bath accepts only a single global constant temperature", 0),
        ("fix ttm heats the lattice; no electron→spin leg existed → no 3TM in LAMMPS", 1),
        ("This work: (i) close that gap; (ii) fix a physical defect found on the way", 0),
    ])

    image_slide(prs, "New fix: langevin/spin/ttm", "fig2_ttm_spin_schematic.png",
                caption="Spin bath follows the local, time-varying Te(r,t) of the fix ttm grid; two-line virtual-method patch upstream")

    image_slide(prs, "Methodological detail: radial exchange re-derivation",
                "fig3_radial_exchange_rederivation.png",
                bullets=[
                    "J(r) = 4J₁x(1−J₂x)e⁻ˣ, x=(r/J₃)²",
                    "bcc parameterization reused on fcc → only 66% of nominal J₁ at r₁",
                    "Impose J(r₁)=J₁ and J′(r₁)=0 → J₂=0.405, J₃=3.168 Å",
                    "General prescription for any non-bcc lattice (Appendix)",
                ])

    image_slide(prs, "Validation on bcc Fe with live lattice dynamics",
                "fig4_fe_demag_validation.png",
                bullets=[
                    "hybrid/overlay eam/alloy + spin/exchange",
                    "Te⁰=1500 K pulse → sub-ps demagnetization",
                    "control stays ordered; machine-precision energy conservation",
                    "full electron→lattice + electron→spin coupling with phonons live",
                ])

    bullet_slide(prs, "The defect: missing per-atom (1/μᵢ) prefactor", [
        ("Atomistic LLG: Hᵢ = −(1/μᵢ) ∂H/∂sᵢ; noise variance carries matching μᵢ dependence (FDT)", 0),
        ("LAMMPS SPIN: pair spin/exchange ωᵢ has no μᵢ; langevin/spin noise has no μᵢ", 0),
        ("Harmless for single species (absorbed into J and time unit) — fatal for GdFeCo (μ_Gd/μ_Fe = 3.44)", 0),
        ("Fix: new optional style moment/scale/spin, rescales accumulated torque by μ_ref/μᵢ", 0),
        ("Pitfall worth knowing: post_force hook is silently overwritten every quarter-substep → hook inside ComputeInteractionsSpin (as setforce/spin does)", 1),
    ])

    image_slide(prs, "Effect on sublattice dynamics", "fig5b_moment_correction_validation.png",
                bullets=[
                    "uncorrected: τ_Gd/τ_Fe = 0.57 — wrong order",
                    "corrected: τ_Gd/τ_Fe = 2.73 (prediction 3.44)",
                    "P(switch) at fixed cell: 0.05 → 0.80 (16×)",
                    "invariant under choice of μ_ref",
                ])

    image_slide(prs, "Direct benchmark vs VAMPIRE (Ostler 2012, 10 T)",
                "fig5c_ostler_comparison.png",
                bullets=[
                    "same conditions: 10 T opposing field",
                    "same pathway: Fe reverses first, Gd follows through zero",
                    "transient ferromagnetic-like state reproduced",
                    "our dynamics ~2× faster (model differences)",
                    "6/10 switch under 10 T ≈ zero-field → field-insensitivity reproduced",
                ])

    image_slide(prs, "Phase diagram without the correction",
                "fig6a_phasediagram_uncorrected.png",
                caption="8×8 cells, n=20 each, Wilson 95% CI — sporadic, max 0.30")

    image_slide(prs, "Phase diagram with the correction",
                "fig6b_phasediagram_corrected.png",
                caption="Boundary unchanged; probability inside the region rises to 0.90 — quantitative fidelity restored, no new physics invented")

    image_slide(prs, "Convergence and robustness", "fig7b_convergence_corrected.png",
                bullets=[
                    "corrected: monotonic 0.53 → 0.80 (N = 500–8788)",
                    "uncorrected: non-monotonic, CIs overlap",
                    "large-N recheck 8788/16384/23328: no size trend",
                    "adiabatic |ΔE/E| ≈ 10⁻⁴ over 3000 steps",
                    "K ×0.5–1.5: no significant change; α_t×0.5 → P=1.0 (monotonic)",
                ])

    image_slide(prs, "Critical cooling rate", "fig8_critical_cooling_rate.png",
                bullets=[
                    "below a threshold cooling duration: P = 0 at every Te⁰",
                    "Gd must stay hot long enough to complete its slow response",
                    "boundary insensitive to the (1/μᵢ) correction",
                ])

    image_slide(prs, "Microscopic pathway", "fig9a_spin_map_corrected.png",
                caption="Per-atom spin maps: order → pulse-induced disorder → reversed state (corrected run, Te⁰ = 1400 K, d = 2.0)")

    bullet_slide(prs, "Community contribution & outlook", [
        ("Upstream: issue filed at lammps/lammps (#5097) — is 1/μᵢ omission intentional?; two PRs prepared", 0),
        ("All code, patches, drivers, data public: github.com/mirryou-maker/lammps-ultrafast-demag (GPL-2.0)", 0),
        ("Caveat for the field: published LAMMPS SPIN results on heterogeneous-moment systems need re-examination", 0),
        ("Next: Fe–Gd interatomic potential → magnetoelastic AOS with live lattice; fix ttm source-term pulses; amorphous geometries", 0),
        ("Workflow note: source-level diagnosis and implementation were AI-assisted (Claude Code) — cf. J. Magn. 31, 204 (2026)", 0),
    ])

    bullet_slide(prs, "Summary", [
        ("LAMMPS now does three-temperature spin–lattice dynamics: fix langevin/spin/ttm", 0),
        ("A physically required (1/μᵢ) prefactor was missing from the SPIN integrator; we diagnosed and corrected it", 0),
        ("GdFeCo AOS benchmark: τ ordering restored, P(switch) 0.30 → 0.90, boundary unchanged, VAMPIRE pathway reproduced", 0),
        ("Validated, open, and ready for the lattice-strain frontier of ultrafast magnetism", 0),
    ])

    out = HERE / "expert_seminar.pptx"
    prs.save(out)
    print("saved", out.name)
    return out


if __name__ == "__main__":
    build_outreach()
    build_expert()
