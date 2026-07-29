"""Convert PAPER_DRAFT.md and SUPPLEMENTARY.md to .docx with embedded
figures. Each figure reference of the form `figNAME.png` (backticked) that
appears in a figure-caption bullet/paragraph gets the actual image inserted
right below, then pandoc renders the result.
"""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The draft text no longer contains file names; captions are matched to
# image files here. A caption line starting with "- **Fig. X**" or
# "**Fig. X**" gets its image(s) inserted right below it.
FIGMAP = {
    "Fig. 1": ["fig1_concept_flow.png"],
    "Fig. 2": ["fig2_ttm_spin_schematic.png"],
    "Fig. 3": ["fig3_radial_exchange_rederivation.png"],
    "Fig. 4": ["fig4_fe_demag_validation.png"],
    "Fig. 5": ["fig5a_sublattice_timeconstants.png",
               "fig5b_moment_correction_validation.png",
               "fig5c_ostler_comparison.png"],
    "Fig. 6": ["fig6a_phasediagram_uncorrected.png",
               "fig6b_phasediagram_corrected.png"],
    "Fig. 7": ["fig7a_convergence_uncorrected.png",
               "fig7b_convergence_corrected.png"],
    "Fig. 8": ["fig8_critical_cooling_rate.png"],
    "Fig. 9": ["fig9a_spin_map_corrected.png",
               "fig9b_ovito_render.png"],
    "Fig. S1": ["figS1_energy_conservation.png"],
    "Fig. S2": ["figS2_sensitivity_scan.png"],
    "Fig. S3": ["figS3_largeN_convergence.png"],
}
CAPTION_RE = re.compile(r"^(?:- )?\*\*(Fig\. S?\d+)\*\*")

# raw OpenXML page break understood by pandoc's docx writer
PAGE_BREAK = ['```{=openxml}',
              '<w:p><w:r><w:br w:type="page"/></w:r></w:p>',
              '```']


def embed_figures(text):
    """Each figure gets its own page: page break before the caption, then
    the caption, then its image(s)."""
    out_lines = []
    for para in text.split("\n"):
        m = CAPTION_RE.match(para.strip())
        if m and m.group(1) in FIGMAP:
            out_lines += [""] + PAGE_BREAK + [""]
            out_lines.append(para)
            for png in FIGMAP[m.group(1)]:
                if (HERE / png).exists():
                    out_lines += ["", f"![]({png})", ""]
        else:
            out_lines.append(para)
    return "\n".join(out_lines)


# Ordered (longest first) plain-text -> LaTeX math replacements. Pandoc
# renders $...$ as native Word equations: variables italic, true sub/
# superscripts. Applied outside code spans/fences only.
MATH_SUBS = [
    ("τ_Gd/τ_Fe", r"$\tau_{\mathrm{Gd}}/\tau_{\mathrm{Fe}}$"),
    ("τ_Gd", r"$\tau_{\mathrm{Gd}}$"),
    ("τ_Fe", r"$\tau_{\mathrm{Fe}}$"),
    ("Tₑ(**r**ᵢ, t)", r"$T_e(\mathbf{r}_i, t)$"),
    ("Tₑ(**r**, t)", r"$T_e(\mathbf{r}, t)$"),
    ("Tₑ(t)", r"$T_e(t)$"),
    ("Tₑ⁰", r"$T_e^{\,0}$"),
    ("Tₑ", r"$T_e$"),
    ("μ_Gd/μ_FeCo", r"$\mu_{\mathrm{Gd}}/\mu_{\mathrm{FeCo}}$"),
    ("μ_Gd/μ_Fe", r"$\mu_{\mathrm{Gd}}/\mu_{\mathrm{Fe}}$"),
    ("μ_FeCo", r"$\mu_{\mathrm{FeCo}}$"),
    ("μ_Gd", r"$\mu_{\mathrm{Gd}}$"),
    ("μ_Fe", r"$\mu_{\mathrm{Fe}}$"),
    ("μ_TM", r"$\mu_{\mathrm{TM}}$"),
    ("μ_ref", r"$\mu_{\mathrm{ref}}$"),
    ("μ_B", r"$\mu_B$"),
    ("μᵢ", r"$\mu_i$"),
    ("α_t", r"$\alpha_t$"),
    ("m_z^Fe", r"$m_z^{\mathrm{Fe}}$"),
    ("m_z^Gd", r"$m_z^{\mathrm{Gd}}$"),
    ("m_z(t)/m_z(0)", r"$m_z(t)/m_z(0)$"),
    ("m_z(t)", r"$m_z(t)$"),
    ("m_z(0)", r"$m_z(0)$"),
    ("|m_z|", r"$|m_z|$"),
    ("m_z", r"$m_z$"),
    ("|ΔE/E|", r"$|\Delta E/E|$"),
    ("J(rᵢⱼ)", r"$J(r_{ij})$"),
    ("J(r₁)", r"$J(r_1)$"),
    ("J(r)", r"$J(r)$"),
    ("J₁", r"$J_1$"),
    ("J₂", r"$J_2$"),
    ("J₃", r"$J_3$"),
    ("r₁", r"$r_1$"),
    ("x₁", r"$x_1$"),
    ("k_B", r"$k_B$"),
    ("**sᵢ**", r"$\mathbf{s}_i$"),
    ("**sⱼ**", r"$\mathbf{s}_j$"),
    ("**ωᵢ**", r"$\boldsymbol{\omega}_i$"),
    ("**Hᵢ**", r"$\mathbf{H}_i$"),
    ("**rᵢⱼ**", r"$\mathbf{r}_{ij}$"),
    ("ωᵢ", r"$\omega_i$"),
    ("D_i(t)", r"$D_i(t)$"),
]

CODE_SPLIT_RE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)


def mathify(text):
    """Apply MATH_SUBS to prose only, leaving code spans/fences untouched.
    Replacements go through opaque placeholders first so that a later,
    shorter pattern can never corrupt the output of an earlier one
    (e.g. `m_z` inside an already-built $m_z(t)/m_z(0)$)."""
    parts = CODE_SPLIT_RE.split(text)
    for i, part in enumerate(parts):
        if i % 2 == 0:  # non-code
            for k, (old, _new) in enumerate(MATH_SUBS):
                part = part.replace(old, f"\x00{k}\x01")
            for k, (_old, new) in enumerate(MATH_SUBS):
                part = part.replace(f"\x00{k}\x01", new)
            parts[i] = part
    return "".join(parts)


def split_references(text):
    """Put a blank line between numbered references so each renders as its
    own paragraph in docx (consecutive md lines otherwise merge)."""
    return re.sub(r"\n(\[\d+\] )", r"\n\n\1", text)


def convert(src_md, dst_docx):
    text = (HERE / src_md).read_text(encoding="utf-8")
    text = mathify(text)
    text = split_references(text)
    text = embed_figures(text)
    tmp = HERE / f"_tmp_{src_md}"
    tmp.write_text(text, encoding="utf-8")
    subprocess.run(
        ["pandoc", str(tmp), "-o", str(HERE / dst_docx),
         "--resource-path", str(HERE), "--from", "markdown", "--to", "docx"],
        check=True)
    tmp.unlink()
    print(f"{dst_docx} written")


if __name__ == "__main__":
    convert("PAPER_DRAFT.md", "PAPER_DRAFT.docx")
    convert("SUPPLEMENTARY.md", "SUPPLEMENTARY.docx")
