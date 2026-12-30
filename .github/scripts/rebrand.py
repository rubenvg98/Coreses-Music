from pathlib import Path
import re
import sys

root = Path(sys.argv[1])

# Give the fork its own Android application identity.
gradle = root / "app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s, n = re.subn(r'applicationId\s*=\s*"[^"]+"',
               'applicationId = "com.coreses.music"', s, count=1)
if n != 1:
    raise SystemExit("Could not find app applicationId")
gradle.write_text(s, encoding="utf-8")

# Replace the launcher label and visible brand strings in Android resources.
for p in (root / "app/src").rglob("*.xml"):
    s = p.read_text(encoding="utf-8")
    s = re.sub(r'(?i)Mochy(?:\s+Music)?', 'Coreses Music', s)
    p.write_text(s, encoding="utf-8")

# Replace visible brand mentions in Kotlin string literals, avoiding URLs.
for p in (root / "app/src").rglob("*.kt"):
    s = p.read_text(encoding="utf-8")
    def repl(m):
        value = m.group(0)
        if "://" in value:
            return value
        return re.sub(r'(?i)Mochy(?:\s+Music)?', 'Coreses Music', value)
    s = re.sub(r'"(?:\\.|[^"\\])*"', repl, s)
    p.write_text(s, encoding="utf-8")

print("Coreses Music branding applied")
