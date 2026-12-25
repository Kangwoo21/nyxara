"""Ubah source Amethyst menjadi Nyxara Launcher. Pakai: python3 patch.py <folder-amethyst>"""
import re, sys
from pathlib import Path
from PIL import Image

here = Path(__file__).resolve().parent
app = Path(sys.argv[1]) / "app_pojavlauncher"
res = app / "src/main/res"

def sub(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        sys.exit(f"Tidak ketemu '{old}' di {path}")
    path.write_text(text.replace(old, new), encoding="utf-8")

# Nama aplikasi (kredit dan lisensi Amethyst tidak diubah)
gradle = app / "build.gradle"
sub(gradle, '"Amethyst (Debug)"', '"Nyxara Launcher"')
strings = res / "values/strings.xml"
for key in ("app_name", "app_short_name"):
    sub(strings, f'name="{key}" translatable="false">Amethyst<', f'name="{key}" translatable="false">Nyxara Launcher<')

# Warna: gelap + ungu
colors = res / "values/colors.xml"
text = colors.read_text()
for name, value in {
    "minebutton_color": "#8B7CD8", "background_app": "#0D0B14",
    "background_overlay": "#2A2540", "background_status_bar": "#0D0B14",
    "background_bottom_bar": "#15121F", "secondary_text": "#A9A3C2",
}.items():
    text, n = re.subn(f'(name="{name}">)[^<]*', rf'\g<1>{value}', text)
    if not n:
        sys.exit(f"Warna {name} tidak ketemu")
colors.write_text(text)

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'

# Menu: panel kaca gelap bersudut bulat dengan garis ungu di kiri
def card(fill):
    return f'''<inset android:insetLeft="8dp" android:insetRight="8dp" android:insetTop="4dp" android:insetBottom="4dp">
  <layer-list>
    <item><shape><solid android:color="#8B7CD8"/><corners android:radius="8dp"/></shape></item>
    <item android:left="3dp"><shape><solid android:color="{fill}"/><corners android:radius="6dp"/>
      <padding android:left="12dp" android:right="12dp"/></shape></item>
  </layer-list>
</inset>'''

(res / "drawable/nyx_menu.xml").write_text(f'''<selector {NS}>
  <item android:state_pressed="true">{card("#3A3163")}</item>
  <item android:state_focused="true">{card("#3A3163")}</item>
  <item>{card("#1A1628")}</item>
</selector>''')
sub(res / "values/styles.xml",
    '<item name="android:background">?android:attr/selectableItemBackground</item>',
    '<item name="android:background">@drawable/nyx_menu</item>')

# Tombol Play: gradasi ungu
def button(a, b):
    return f'<shape><gradient android:startColor="{a}" android:endColor="{b}" android:angle="0"/><corners android:radius="8dp"/></shape>'

(res / "drawable/mine_button_background.xml").write_text(f'''<selector {NS}>
  <item android:state_pressed="true">{button("#54468F", "#7565B5")}</item>
  <item android:state_focused="true">{button("#8B7CD8", "#C4BEEF")}</item>
  <item>{button("#6C5FB0", "#9D92E0")}</item>
</selector>''')

# Ikon aplikasi
logo = Image.open(here / "icon.png").convert("RGBA")

def place(size, scale, bg=(0, 0, 0, 0)):
    canvas = Image.new("RGBA", (size, size), bg)
    mark = logo.copy()
    mark.thumbnail((int(size * scale),) * 2, Image.LANCZOS)
    canvas.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return canvas

dark = (13, 11, 20, 255)
for density, k in {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}.items():
    folder = res / f"mipmap-{density}"
    full, adaptive = int(48 * k), int(108 * k)
    place(full, 0.82, dark).save(folder / "ic_launcher.webp", lossless=True)
    place(full, 0.72, dark).save(folder / "ic_launcher_round.webp", lossless=True)
    place(adaptive, 0.56).save(folder / "ic_launcher_foreground.webp", lossless=True)
    Image.new("RGBA", (adaptive, adaptive), dark).save(folder / "ic_launcher_background.webp", lossless=True)

print("Nyxara Launcher siap di-build")
