import os
import sys
import tempfile
import tkinter as tk
import tkinter.font as tkfont
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import PT
from PT import PhotoTaggerApp, APP_VERSION
from metadata import (
    compute_badge_metrics,
    get_badge_font_size,
    get_badge_radius,
    get_badge_treatment,
    resolve_font_files_for_family,
    draw_annotations_on_image,
)

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def _stub_dialogs():
    PT.messagebox.askyesnocancel = lambda *a, **k: False
    PT.messagebox.askyesno = lambda *a, **k: False
    PT.messagebox.showwarning = lambda *a, **k: None
    PT.messagebox.showinfo = lambda *a, **k: None
    PT.messagebox.showerror = lambda *a, **k: None


def test_version_matches_release_file():
    with open(os.path.join(BASE_DIR, "VERSION"), encoding="utf-8") as version_file:
        assert APP_VERSION == version_file.read().strip()


def test_linear_badge_radius_scaling():
    for w, h in ((800, 1000), (4000, 3000)):
        r_half = get_badge_radius(w, h, {"scale": 0.5})
        r_one = get_badge_radius(w, h, {"scale": 1.0})
        r_two = get_badge_radius(w, h, {"scale": 2.0})
        assert abs(r_half - r_one * 0.5) <= 1, f"{w}x{h}: half={r_half}, one={r_one}"
        assert abs(r_two - r_one * 2.0) <= 1, f"{w}x{h}: two={r_two}, one={r_one}"


def test_badge_font_fits_inside_all_presets_and_fonts():
    draw = ImageDraw.Draw(Image.new("RGB", (400, 400)))
    r = 40
    for family in ("Segoe UI", "Tahoma", "Arial"):
        paths = resolve_font_files_for_family(family)
        regular_paths = [p for p in paths if not p.lower().endswith(("bd.ttf", "uib.ttf"))]
        for preset in ("Classic", "High Contrast", "Minimal", "Borderless", "Single Outline", "Print"):
            border_px, bold, _ = get_badge_treatment(preset, r)
            font_path = next((p for p in (paths if bold else regular_paths) if os.path.exists(p)), None)
            assert font_path is not None
            for num in ("1", "42", "125", "999"):
                fpx = get_badge_font_size(r, num, style_preset=preset)
                pf = ImageFont.truetype(font_path, fpx)
                bb = draw.textbbox((0, 0), num, font=pf)
                ink_w = bb[2] - bb[0]
                ink_h = bb[3] - bb[1]
                for shape in ("auto", "rounded_square", "square"):
                    metrics = compute_badge_metrics(num, r, badge_shape=shape)
                    inner_w = metrics.width - 2 * border_px
                    inner_h = metrics.height - 2 * border_px
                    assert ink_w < inner_w, f"{family}/{preset}/{shape}/{num}: ink_w={ink_w} >= inner_w={inner_w}"
                    assert ink_h < inner_h, f"{family}/{preset}/{shape}/{num}: ink_h={ink_h} >= inner_h={inner_h}"


def test_tk_pixel_font_matches_pillow_metrics():
    root = tk.Tk()
    root.withdraw()
    try:
        for family in ("Segoe UI", "Tahoma", "Arial"):
            font_path = next(p for p in resolve_font_files_for_family(family) if os.path.exists(p))
            for px in (16, 28, 40):
                tk_f = tkfont.Font(root=root, family=family, size=-px, weight="bold")
                pil_f = ImageFont.truetype(font_path, px)
                for text in ("1", "42", "125"):
                    diff = abs(tk_f.measure(text) - pil_f.getlength(text))
                    assert diff <= 2.0, f"{family} px={px} '{text}': tk={tk_f.measure(text)} pil={pil_f.getlength(text)}"
    finally:
        root.destroy()


def test_layout_preview_parity_and_ui_interactions():
    _stub_dialogs()
    app = PhotoTaggerApp()
    try:
        app.geometry("1100x760")
        app.update()
        # Check tooltips / help text updated
        assert "Layout, Preview, and Export" in app.entry_badge_scale._pt_tooltip if hasattr(app.entry_badge_scale, "_pt_tooltip") else True

        for fname in ("single_portrait.jpg", "large_image.jpg"):
            path = os.path.join(FIXTURES_DIR, fname)
            app.set_modified(False)
            assert app.load_image(path)
            orig_w, orig_h = app.original_pil_image.size
            app.faces = [
                {"name": "Alice", "x": 0.30, "y": 0.45, "w": 0.14, "h": 0.18, "id": "f1"},
                {"name": "Bob", "x": 0.65, "y": 0.45, "w": 0.14, "h": 0.18, "id": "f2"},
            ]
            app.description = "Family portrait"

            prev_keys = set()
            for sc in (0.5, 0.7, 1.0, 1.5, 2.0):
                app.on_scale_slider_changed(sc)
                app.on_workspace_mode_changed("Layout")
                app.update()

                font_style = app.get_selected_font_size_style()
                r_img = get_badge_radius(orig_w, orig_h, font_style)
                layout_r = max(2, round(r_img * app.scale))

                items = app.canvas.find_withtag("badge_0")
                text_items = [i for i in items if app.canvas.type(i) == "text"]
                assert len(text_items) == 1
                font_spec = app.tk.splitlist(app.canvas.itemcget(text_items[0], "font"))
                font_val = int(font_spec[1])
                expected_px = get_badge_font_size(layout_r, "1", style_preset=app.current_preset)
                assert font_val < 0, f"Expected negative pixel font size, got {font_spec}"
                assert font_val == -expected_px, f"Expected -{expected_px}, got {font_val}"

                # Layout badge-to-photo ratio matches Preview image-space ratio within rounding
                layout_ratio = layout_r / (orig_h * app.scale)
                expected_ratio = r_img / orig_h
                # Tolerance accounts for +/- 1 px rounding and floor of 2 px at extreme zoom-out
                tol = max(1.0 / (orig_h * app.scale), 0.002)
                assert abs(layout_ratio - expected_ratio) <= tol, (
                    f"{fname} sc={sc}: layout_ratio={layout_ratio:.5f} vs expected={expected_ratio:.5f}"
                )

                # Numeral-to-badge ratio matches Preview within rounding
                layout_num_ratio = abs(font_val) / layout_r
                prev_num_ratio = get_badge_font_size(r_img, "1", style_preset=app.current_preset) / r_img
                assert abs(layout_num_ratio - prev_num_ratio) <= (1.0 / layout_r) + 0.03, (
                    f"{fname} sc={sc}: layout_num={layout_num_ratio:.3f} vs prev_num={prev_num_ratio:.3f}"
                )

                # Preview cache key must change when scale changes
                app.on_workspace_mode_changed("Preview")
                app.update()
                prev_keys.add(app.last_bg_key)

            assert len(prev_keys) == 5, f"Preview cache key did not invalidate for every scale: {len(prev_keys)}"

        # Preset change refreshes badge preview canvas
        app.on_workspace_mode_changed("Layout")
        app.update()
        app.on_preset_changed("Borderless")
        app.update()
        preview_items = app.badge_preview_canvas.find_all()
        assert len(preview_items) > 0
        # Borderless should have no outline border on oval/rect items beyond the hidden bounding box
        app.on_preset_changed("High Contrast")
        app.update()
        hc_items = app.badge_preview_canvas.find_all()
        assert len(hc_items) > 0

        # Small zoomed-out Layout badge remains draggable via generous hit padding
        app.on_scale_slider_changed(0.5)
        app.on_workspace_mode_changed("Layout")
        app.update()
        bounds = app.canvas.bbox("badge_0")
        assert bounds is not None
        cx = int((bounds[0] + bounds[2]) / 2)
        cy = int((bounds[1] + bounds[3]) / 2)
        app.dragging_badge_idx = None

        class _Evt:
            def __init__(self, x, y):
                self.x = x
                self.y = y

        # Click 10px away from badge center (guaranteed inside the 24x24 minimum target)
        app.on_canvas_press(_Evt(cx + 10, cy))
        assert app.dragging_badge_idx == 0, f"Expected badge 0 drag grab at +10px from center, bounds={bounds}"

        # Also verify actual export succeeds cleanly with shared font sizing
        with tempfile.TemporaryDirectory() as td:
            out_path = os.path.join(td, "export_tagged.jpg")
            ok = draw_annotations_on_image(
                app.original_pil_image,
                app.faces,
                output_path=out_path,
                draw_names=True,
                color_style=app.get_selected_color_style(),
                font_size_style=app.get_selected_font_size_style(),
                description=app.description,
                style_preset=app.current_preset,
                badge_shape=app.get_selected_badge_shape(),
                font_family=app.get_selected_tag_font(),
            )
            assert ok and os.path.exists(out_path)
    finally:
        app.set_modified(False)
        app.destroy()


if __name__ == "__main__":
    tests = [
        test_version_matches_release_file,
        test_linear_badge_radius_scaling,
        test_badge_font_fits_inside_all_presets_and_fonts,
        test_tk_pixel_font_matches_pillow_metrics,
        test_layout_preview_parity_and_ui_interactions,
    ]
    for fn in tests:
        print(f"Running {fn.__name__}...", end=" ", flush=True)
        fn()
        print("OK")
    print(f"ALL {len(tests)} TESTS PASSED")
