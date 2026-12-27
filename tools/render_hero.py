"""Render a clean README hero image from the app's white-theme preview."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
FONT_BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")
FONT_REGULAR = Path(r"C:\Windows\Fonts\msyh.ttc")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold and FONT_BOLD.exists() else FONT_REGULAR
    return ImageFont.truetype(str(path), size)


def main() -> int:
    width, height = 1400, 900
    canvas = Image.new("RGB", (width, height), "#F5F5F7")
    draw = ImageDraw.Draw(canvas)

    for y in range(height):
        t = y / (height - 1)
        r = round(248 + (232 - 248) * t)
        g = round(248 + (243 - 248) * t)
        b = round(250 + (255 - 250) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([920, -200, 1520, 400], fill=(98, 176, 255, 62))
    gd.ellipse([-210, 540, 440, 1100], fill=(150, 140, 255, 36))
    gd.ellipse([1080, 660, 1540, 1080], fill=(52, 199, 89, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), glow).convert("RGB")

    draw = ImageDraw.Draw(canvas)
    title_font = font(56, bold=True)
    sub_font = font(23)
    title = "RelicLock"
    tw = draw.textlength(title, font=title_font)
    draw.text(((width - tw) / 2, 42), title, font=title_font, fill="#1D1D1F")
    subtitle = "原神圣遗物锁定小助手 · 现已兼容星穹铁道"
    sw = draw.textlength(subtitle, font=sub_font)
    draw.text(((width - sw) / 2, 122), subtitle, font=sub_font, fill="#6E6E73")

    panel = Image.open(SHOTS / "panel_expanded.png").convert("RGBA")
    target_w = 790
    panel = panel.resize(
        (target_w, round(panel.height * target_w / panel.width)),
        Image.Resampling.LANCZOS,
    )
    canvas.paste(panel, ((width - panel.width) // 2, 168), panel)

    # Three quiet feature chips under the panel.
    chips = ["白色 · 夜间双主题", "鼠标 / 键盘自定义", "F10 总开关"]
    chip_font = font(20, bold=True)
    pad_x, gap, chip_h, chip_y = 22, 16, 46, 832
    widths = [round(draw.textlength(text, font=chip_font)) + pad_x * 2 for text in chips]
    total = sum(widths) + gap * (len(chips) - 1)
    x = (width - total) // 2
    for text, chip_w in zip(chips, widths):
        draw.rounded_rectangle(
            [x, chip_y, x + chip_w, chip_y + chip_h],
            radius=chip_h // 2,
            fill="#FFFFFF",
            outline="#E5E5EA",
            width=1,
        )
        draw.text((x + pad_x, chip_y + 10), text, font=chip_font, fill="#3A3A3C")
        x += chip_w + gap

    canvas.save(SHOTS / "hero.png", optimize=True)
    print("saved", SHOTS / "hero.png", canvas.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
