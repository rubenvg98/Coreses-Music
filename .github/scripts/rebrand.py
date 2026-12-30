from pathlib import Path
import re
import sys
import shutil

root = Path(sys.argv[1])
brand = "CoresesMusic"
pattern = re.compile(r"(?i)Mochy(?:\s+Music)?")

gradle = root / "app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s, n = re.subn(r'applicationId\s*=\s*"[^"]+"',
               'applicationId = "com.coreses.music"', s, count=1)
if n != 1:
    raise SystemExit("Could not find app applicationId")
gradle.write_text(s, encoding="utf-8")

for p in (root / "app/src").rglob("*.xml"):
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"(>)([^<>]*)(<)",
               lambda m: m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3), s)
    s = re.sub(r"(\bandroid:label\s*=\s*['\"])(.*?)(['\"])",
               lambda m: m.group(1) + pattern.sub(brand, m.group(2)) + m.group(3), s)
    s = re.sub(r"Theme\.mochy", "Theme.CoresesMusic", s, flags=re.IGNORECASE)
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


# The welcome screen uses a layered animated anime rig, so replace that composable
# with the supplied Coreses mascot instead of only swapping unrelated artwork.
welcome = root / "app/src/main/kotlin/com/mochyy/mochymusic/ui/screens/setup/welcome/WelcomeGirl.kt"
mascot_target = root / "app/src/main/res/drawable-nodpi/coreses_mascot.webp"
shutil.copyfile(mascot, mascot_target)
welcome.write_text("""package com.mochyy.mochymusic.ui.screens.setup.welcome

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.FloatState
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import com.mochyy.mochymusic.R

@Composable
internal fun WelcomeGirl(
    motion: GirlMotion,
    seconds: FloatState,
    modifier: Modifier = Modifier,
    screen: @Composable BoxScope.() -> Unit = {},
) {
    Image(
        painter = painterResource(R.drawable.coreses_mascot),
        contentDescription = "Coreses Music",
        modifier = modifier.fillMaxSize(),
        contentScale = ContentScale.Fit,
    )
}
""", encoding="utf-8")



# Keep the app's support area branded for Coreses Music: no upstream donation
# providers, no unsolicited donation prompts, and no upstream Discord entry.
def replace_kotlin_function(path, signature, replacement):
    file = root / path
    source = file.read_text(encoding="utf-8")
    start = source.find(signature)
    if start < 0:
        raise SystemExit("Could not find Kotlin function: " + signature)
    brace = source.find("{", start)
    depth = 0
    end = -1
    for i in range(brace, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end < 0:
        raise SystemExit("Unclosed Kotlin function: " + signature)
    file.write_text(source[:start] + replacement + source[end:], encoding="utf-8")

donate_path = "app/src/main/kotlin/com/mochyy/mochymusic/ui/screens/donate/DonateSheet.kt"
replace_kotlin_function(donate_path, "private fun DonateSheetContent()", """private fun DonateSheetContent() {
    Column(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 26.dp, vertical = 28.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Text(
            text = "Apoya Coreses Music",
            fontSize = 30.sp,
            lineHeight = 34.sp,
            fontWeight = FontWeight.Bold,
            color = Color.White,
        )
        Text(
            text = "Habla con Rubén para hacerle Bizum",
            fontSize = 17.sp,
            lineHeight = 23.sp,
            fontWeight = FontWeight.Bold,
            color = DonateSoftText,
        )
    }
}""")

support_path = "app/src/main/kotlin/com/mochyy/mochymusic/ui/screens/donate/SupportSheet.kt"
replace_kotlin_function(support_path, "private fun SupportButtons(popup: PopupSheetState)", """private fun SupportButtons(popup: PopupSheetState) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        DonatePillButton(
            text = "Donaciones",
            onClick = { popup.showDonateSheet() },
        )
        DonatePillButton(
            text = "Cerrar",
            onClick = popup::dismiss,
            quiet = true,
        )
    }
}""")
replace_kotlin_function(support_path, "private fun SupportSheetContent()", """private fun SupportSheetContent() {
    Column(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 26.dp, vertical = 28.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(
            text = "Coreses Music",
            fontSize = 30.sp,
            fontWeight = FontWeight.Bold,
            color = Color.White,
        )
        Spacer(Modifier.height(8.dp))
        Text(
            text = "Gracias por apoyar el proyecto.",
            fontSize = 14.sp,
            fontWeight = FontWeight.Bold,
            color = DonateSoftText,
        )
    }
}""")

prompt_path = "app/src/main/kotlin/com/mochyy/mochymusic/ui/screens/donate/DonatePrompt.kt"
replace_kotlin_function(prompt_path, "fun DonatePromptScheduler(enabled: Boolean)", """fun DonatePromptScheduler(enabled: Boolean) {
    // Coreses Music never interrupts listening with donation prompts.
}""")

catalog_path = root / "app/src/main/kotlin/com/mochyy/mochymusic/ui/screens/settings/SettingsCatalog.kt"
catalog = catalog_path.read_text(encoding="utf-8")
catalog = re.sub(r"^.*SettingsEntry\(\"Discord\", \"Integrations\", DiscordRoute,.*\\n", "", catalog, flags=re.MULTILINE)
catalog_path.write_text(catalog, encoding="utf-8")

# Remove upstream action buttons and developer/credit lists from About; retain the
# license information because it is legally relevant to the open-source components.
about_path = root / "app/src/main/kotlin/com/mochyy/mochymusic/ui/screens/update/AboutSheet.kt"
about = about_path.read_text(encoding="utf-8")
a = about.find('            SectionHeader(stringResource(R.string.about_actions))')
b = about.find('            SectionHeader(stringResource(R.string.about_license))', a)
if a >= 0 and b > a:
    about = about[:a] + """            SectionHeader("Coreses Music")
            Spacer(Modifier.height(8.dp))
            AboutPillRow(
                text = "Donaciones",
                onClick = { popup.showSupportSheet() },
            )

            Spacer(Modifier.height(18.dp))
""" + about[b:]
# Hide upstream contributor/developer area below license.
c = about.find('            SectionHeader(stringResource(R.string.about_cool_contributors))')
if c >= 0:
    d = about.find('\\n        }\\n    }\\n}', c)
    if d > c:
        about = about[:c] + about[d:]
about_path.write_text(about, encoding="utf-8")

print("Coreses Music support and community branding applied")

print("CoresesMusic branding and mascot applied")
