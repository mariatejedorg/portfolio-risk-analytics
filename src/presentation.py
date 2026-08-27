"""Genera la presentación final (.pptx, 6 diapositivas) en lenguaje de cliente.

Reutiliza los PNG de visualize.py -- una presentación no puede embeber gráficos
Plotly interactivos, así que las imágenes estáticas son el entregable aquí.
"""

import sys
from datetime import date
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import BENCHMARK_NAME, PORTFOLIO_NAME, VAR_CONFIDENCE

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"

NAVY = RGBColor(0x1A, 0x1F, 0x38)
INK = RGBColor(0x0B, 0x0B, 0x0B)
MUTED = RGBColor(0x52, 0x51, 0x4E)
ACCENT = RGBColor(0x4A, 0x3A, 0xA7)

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)


def _blank_slide(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _add_title(slide, text: str, top=Inches(0.4)):
    box = slide.shapes.add_textbox(Inches(0.6), top, Inches(12), Inches(0.9))
    tf = box.text_frame
    tf.text = text
    run = tf.paragraphs[0].runs[0]
    run.font.size = Pt(30)
    run.font.bold = True
    run.font.color.rgb = INK
    return box


def _add_subtitle(slide, text: str, top=Inches(1.15)):
    box = slide.shapes.add_textbox(Inches(0.6), top, Inches(12), Inches(0.5))
    tf = box.text_frame
    tf.text = text
    run = tf.paragraphs[0].runs[0]
    run.font.size = Pt(15)
    run.font.color.rgb = MUTED
    return box


def _add_bullets(slide, items: list[str], top=Inches(1.9), width=Inches(12)):
    box = slide.shapes.add_textbox(Inches(0.6), top, width, Inches(4.5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(16)
        p.font.color.rgb = INK
        p.space_after = Pt(12)


def _add_image(slide, path: Path, left, top, width):
    slide.shapes.add_picture(str(path), left, top, width=width)


def _title_slide(prs: Presentation, period_start: str, period_end: str):
    slide = _blank_slide(prs)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY

    box = slide.shapes.add_textbox(Inches(1), Inches(2.6), Inches(11.3), Inches(1.2))
    tf = box.text_frame
    tf.text = PORTFOLIO_NAME
    run = tf.paragraphs[0].runs[0]
    run.font.size = Pt(40)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    sub = slide.shapes.add_textbox(Inches(1), Inches(3.7), Inches(11.3), Inches(0.8))
    tf2 = sub.text_frame
    tf2.text = f"Análisis de riesgo de cartera · {period_start} — {period_end}"
    run2 = tf2.paragraphs[0].runs[0]
    run2.font.size = Pt(18)
    run2.font.color.rgb = RGBColor(0xC3, 0xC2, 0xB7)

    date_box = slide.shapes.add_textbox(Inches(1), Inches(6.6), Inches(6), Inches(0.5))
    date_box.text_frame.text = date.today().strftime("%B %Y")
    date_box.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x89, 0x87, 0x81)
    date_box.text_frame.paragraphs[0].runs[0].font.size = Pt(12)


def _composition_slide(prs: Presentation):
    slide = _blank_slide(prs)
    _add_title(slide, "Composición de la cartera")
    _add_subtitle(slide, "8 activos europeos, distribuidos entre 6 sectores para evitar concentración excesiva.")
    _add_image(slide, OUTPUTS_DIR / "composicion_cartera.png", Inches(0.8), Inches(1.9), Inches(11.7))


def _risk_metrics_slide(prs: Presentation, risk: dict):
    slide = _blank_slide(prs)
    _add_title(slide, "Métricas de riesgo")
    _add_subtitle(slide, "Cómo se comporta la cartera frente al mercado, y cuánto podría perder en un mal día.")

    items = [
        f'Beta: {risk["beta"]:.2f} — por cada 1% que se mueve el {BENCHMARK_NAME}, la cartera se mueve en promedio un {risk["beta"]:.2f}%.',
        f'VaR histórico al {VAR_CONFIDENCE:.0%}: {risk["var_historico"] * 100:.2f}% — en el peor 5% de los días históricos, la cartera perdió más de esto en un solo día.',
        f'VaR paramétrico al {VAR_CONFIDENCE:.0%}: {risk["var_parametrico"] * 100:.2f}% — misma idea, asumiendo una distribución normal de retornos.',
        f'Sharpe Ratio: {risk["sharpe_cartera"]:.2f} (benchmark: {risk["sharpe_benchmark"]:.2f}) — rentabilidad obtenida por cada unidad de riesgo asumida.',
    ]
    _add_bullets(slide, items)


def _var_evolution_slide(prs: Presentation):
    slide = _blank_slide(prs)
    _add_title(slide, "Evolución del riesgo en el tiempo")
    _add_subtitle(slide, "El VaR no es un número fijo: cambia con la volatilidad reciente del mercado.")
    _add_image(slide, OUTPUTS_DIR / "evolucion_var.png", Inches(0.8), Inches(1.9), Inches(11.7))


def _performance_slide(prs: Presentation, risk: dict):
    slide = _blank_slide(prs)
    _add_title(slide, "Cartera vs. benchmark")
    _add_subtitle(
        slide,
        f'Rentabilidad anualizada: cartera {risk["rentabilidad_anual_cartera"] * 100:+.1f}% '
        f'vs. {BENCHMARK_NAME} {risk["rentabilidad_anual_benchmark"] * 100:+.1f}%.',
    )
    _add_image(slide, OUTPUTS_DIR / "cartera_vs_benchmark.png", Inches(0.8), Inches(1.9), Inches(11.7))


def _conclusions_slide(prs: Presentation, conclusions: list[str]):
    slide = _blank_slide(prs)
    _add_title(slide, "Conclusiones")
    _add_bullets(slide, conclusions, top=Inches(1.6))


def build_presentation(risk: dict, period_start: str, period_end: str, conclusions: list[str]) -> Path:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    _title_slide(prs, period_start, period_end)
    _composition_slide(prs)
    _risk_metrics_slide(prs, risk)
    _var_evolution_slide(prs)
    _performance_slide(prs, risk)
    _conclusions_slide(prs, conclusions)

    OUTPUTS_DIR.mkdir(exist_ok=True)
    out_path = OUTPUTS_DIR / "presentacion_portfolio_risk.pptx"
    prs.save(out_path)
    return out_path
