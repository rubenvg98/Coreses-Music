from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
brand = "CoresesMusic"
pattern = re.compile(r"(?i)Mochy(?:\\s+Music)?")

# Give the fork its own Android application identity.
gradle = root / "app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s, n = re.subn(r'applicationId\\s*=\\s*"[^"]+"',
               'applicationId = "com.coreses.music"', s, count=1)
if n != 1:
    raise SystemExit("Could not find app applicationId")
gradle.write_text(s, encoding="utf-8")

# Change visible XML text and attribute values, but never resource names/IDs.
for p in (root / "app/src").rglob("*.xml"):
    s = p.read_text(encoding="utf-8")
    def replace_text(m):
        return m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3)
    s = re.sub(r"(>)([^<>]*)(<)", replace_text, s)
    def replace_attr(m):
        name, quote, value = m.group(1), m.group(2), m.group(3)
        if name.split(":")[-1] in {"name", "id"}:
            return m.group(0)
        return name + "=" + quote + pattern.sub(brand, value) + quote
    s = re.sub(r'([A-Za-z_:][\\w:.-]*)=(["\'])(.*?)\\2', replace_attr, s)
    p.write_text(s, encoding="utf-8")

# Replace visible brand mentions in Kotlin string literals, avoiding URLs.
for p in (root / "app/src").rglob("*.kt"):
    s = p.read_text(encoding="utf-8")
    def repl(m):
        value = m.group(0)
        if "://" in value:
            return value
        return pattern.sub(brand, value)
    s = re.sub(r'"(?:\\\\.|[^"\\\\])*"', repl, s)
    p.write_text(s, encoding="utf-8")

print("CoresesMusic branding applied")
