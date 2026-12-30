from pathlib import Path
import re
import sys
import shutil

root = Path(sys.argv[1])
brand = "CoresesMusic"
pattern = re.compile(r"(?i)Mochy(?:\\s+Music)?")

gradle = root / "app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s, n = re.subn(r'applicationId\\s*=\\s*"[^"]+"',
               'applicationId = "com.coreses.music"', s, count=1)
if n != 1:
    raise SystemExit("Could not find app applicationId")
gradle.write_text(s, encoding="utf-8")

for p in (root / "app/src").rglob("*.xml"):
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(>)([^<>]*)(<)",
               lambda m: m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3), s)
    s = re.sub(r"(\\bandroid:label\\s*=\\s*['\"])(.*?)(['\"])",
               lambda m: m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3), s)
    s = re.sub(r"Theme\\.mochy", "Theme.CoresesMusic", s, flags=re.IGNORECASE)
    p.write_text(s, encoding="utf-8")

# Accept the filename GitHub assigned when the asset was uploaded.
mascot = Path("coreses_mascot.webp")
if not mascot.is_file():
    mascot = Path("coreses_mascot(1).webp")
if not mascot.is_file():
    raise SystemExit("Missing repository asset: coreses_mascot.webp or coreses_mascot(1).webp")
for name in (
    "donate_character.webp",
    "ic_launcher_anime.webp",
    "tv_mascot.webp",
    "mochy_box.webp",
    "mochy_discord.webp",
    "mochy_reading.webp",
    "module_store_welcome.webp",
):
    target = root / "app/src/main/res/drawable-nodpi" / name
    if target.exists():
        shutil.copyfile(mascot, target)

print("CoresesMusic branding and mascot applied")
