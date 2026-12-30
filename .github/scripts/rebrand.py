from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
brand = "CoresesMusic"
pattern = re.compile(r"(?i)Mochy(?:\\s+Music)?")

# Give this build a separate Android application identity.
gradle = root / "app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s, n = re.subn(r'applicationId\\s*=\\s*"[^"]+"',
               'applicationId = "com.coreses.music"', s, count=1)
if n != 1:
    raise SystemExit("Could not find app applicationId")
gradle.write_text(s, encoding="utf-8")

# Rebrand visible XML text, labels, and the matching theme resource declaration.
for p in (root / "app/src").rglob("*.xml"):
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(>)([^<>]*)(<)",
               lambda m: m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3), s)
    s = re.sub(r'(\\bandroid:label\\s*=\\s*["\\'])(.*?)(["\\'])',
               lambda m: m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3), s)
    s = re.sub(r'([\\s<]name=["\\'])Theme\\.Mochy(["\\'])',
               r'\\1Theme.CoresesMusic\\2', s)
    p.write_text(s, encoding="utf-8")

print("CoresesMusic app label applied")
