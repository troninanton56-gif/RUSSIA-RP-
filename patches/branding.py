from pathlib import Path
import re

app = Path("client-source/сурсы/app")
drawable = app / "src/main/res/drawable"
drawable.mkdir(parents=True, exist_ok=True)

# Vector-only RUSSIA RP emblem: crisp at launcher, server-card and loading sizes.
logo = drawable / "russia_rp_logo.xml"
logo.write_text("""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="128dp"
    android:height="128dp"
    android:viewportWidth="128"
    android:viewportHeight="128">
    <path android:fillColor="#10101B" android:pathData="M64,3 C97.7,3 125,30.3 125,64 C125,97.7 97.7,125 64,125 C30.3,125 3,97.7 3,64 C3,30.3 30.3,3 64,3 Z"/>
    <path android:fillColor="#792BFF" android:pathData="M64,9 C94.4,9 119,33.6 119,64 C119,94.4 94.4,119 64,119 C33.6,119 9,94.4 9,64 C9,33.6 33.6,9 64,9 Z"/>
    <path android:fillColor="#171326" android:pathData="M64,15 C91.1,15 113,36.9 113,64 C113,91.1 91.1,113 64,113 C36.9,113 15,91.1 15,64 C15,36.9 36.9,15 64,15 Z"/>
    <path android:fillColor="#B88CFF" android:pathData="M29,27 L36,15 L43,26 L52,11 L61,25 L70,11 L79,26 L88,15 L95,27 L89,35 L35,35 Z"/>
    <path android:fillColor="#F8F5FF" android:pathData="M32,40 L65,40 C86,40 98,51 98,69 C98,83 89,93 75,97 L98,111 L75,111 L54,98 L49,98 L49,111 L32,111 Z M49,56 L49,82 L64,82 C75,82 81,77 81,69 C81,60 75,56 64,56 Z"/>
    <path android:fillColor="#A65BFF" android:pathData="M76,40 L95,40 L95,56 L76,56 Z"/>
</vector>
""", encoding="utf-8")

manifest = app / "src/main/AndroidManifest.xml"
if manifest.is_file():
    text = manifest.read_text(encoding="utf-8")
    text = text.replace("@drawable/russia_rp_launcher_icon", "@drawable/russia_rp_logo")
    text = text.replace("@drawable/ic_launcher", "@drawable/russia_rp_logo")
    text = text.replace("@mipmap/ic_launcher", "@drawable/russia_rp_logo")
    text = re.sub(r'android:icon="[^"]+"', 'android:icon="@drawable/russia_rp_logo"', text)
    text = re.sub(r'android:roundIcon="[^"]+"', 'android:roundIcon="@drawable/russia_rp_logo"', text)
    if 'android:icon=' not in text:
        text = text.replace("<application", '<application android:icon="@drawable/russia_rp_logo"', 1)
    if 'android:roundIcon=' not in text:
        text = text.replace("<application", '<application android:roundIcon="@drawable/russia_rp_logo"', 1)
    manifest.write_text(text, encoding="utf-8")

# Route existing launcher branding references to the same vector emblem.
for folder in (app / "src/main/res", app / "src/main/java"):
    for path in folder.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in (".xml", ".kt", ".java"):
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        updated = content.replace("@drawable/loading_logotype", "@drawable/russia_rp_logo")
        updated = updated.replace("@drawable/mylogo", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.loading_logotype", "R.drawable.russia_rp_logo")
        updated = updated.replace("R.drawable.mylogo", "R.drawable.russia_rp_logo")
        updated = updated.replace("@mipmap/ic_launcher", "@drawable/russia_rp_logo")
        updated = updated.replace("R.mipmap.ic_launcher", "R.drawable.russia_rp_logo")
        updated = updated.replace("@drawable/ic_launcher_round", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.ic_launcher_round", "R.drawable.russia_rp_logo")
        updated = updated.replace("@drawable/ic_launcher_foreground", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.ic_launcher_foreground", "R.drawable.russia_rp_logo")
        updated = updated.replace("@drawable/ic_launcher_background", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.ic_launcher_background", "R.drawable.russia_rp_logo")
        updated = updated.replace("@mipmap/ic_launcher_round", "@drawable/russia_rp_logo")
        updated = updated.replace("@mipmap/ic_launcher_foreground", "@drawable/russia_rp_logo")
        updated = updated.replace("@mipmap/ic_launcher_background", "@drawable/russia_rp_logo")
        updated = updated.replace("@drawable/ic_launcher", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.ic_launcher", "R.drawable.russia_rp_logo")
        updated = re.sub(r"@drawable/[A-Za-z0-9_]*(?:logo|logotype)[A-Za-z0-9_]*", "@drawable/russia_rp_logo", updated, flags=re.IGNORECASE)
        updated = re.sub(r"R\.drawable\.[A-Za-z0-9_]*(?:logo|logotype)[A-Za-z0-9_]*", "R.drawable.russia_rp_logo", updated, flags=re.IGNORECASE)
        # Replace the donor server badge in the in-game server HUD and any
        # launcher/server-card layouts that still reference the old artwork.
        updated = updated.replace("@drawable/lr_game_hud_overlays_server_logo", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.lr_game_hud_overlays_server_logo", "R.drawable.russia_rp_logo")
        if updated != content:
            path.write_text(updated, encoding="utf-8")

print("RUSSIA RP vector emblem installed for app icon and existing launcher branding references.")


# Remove old project logos after every known reference has been redirected.
obsolete_stems = {
    "mylogo", "lr_game_hud_overlays_server_logo", "lr42_server_signal",
    "loading_logotype", "ic_launcher", "ic_launcher_round",
    "ic_launcher_foreground", "ic_launcher_background",
}
for obsolete in (app / "src/main/res").rglob("*"):
    if obsolete.is_file() and obsolete.stem.lower() in obsolete_stems:
        obsolete.unlink()

# Set the visible Android application name consistently.
for strings_file in (app / "src/main/res").rglob("strings.xml"):
    content = strings_file.read_text(encoding="utf-8")
    import re
    content, count = re.subn(
        r'(<string\s+name=["\']app_name["\'][^>]*>).*?(</string>)',
        r'\1RUSSIA RP\2',
        content,
        count=1,
        flags=re.DOTALL,
    )
    if count:
        strings_file.write_text(content, encoding="utf-8")

# Ensure the manifest uses the branded app-name resource.
if manifest.is_file():
    content = manifest.read_text(encoding="utf-8")
    content = re.sub(r'android:label="[^"]*"', 'android:label="@string/app_name"', content, count=1)
    manifest.write_text(content, encoding="utf-8")

print("Old logo assets removed; Android app label set to RUSSIA RP.")

# Final crowned R emblem used by the app and server cards.
crowned_logo = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="128dp"
    android:height="128dp"
    android:viewportWidth="128"
    android:viewportHeight="128">
    <path android:fillColor="#07172D" android:pathData="M64,3 C97.7,3 125,30.3 125,64 C125,97.7 97.7,125 64,125 C30.3,125 3,97.7 3,64 C3,30.3 30.3,3 64,3 Z"/>
    <path android:fillColor="#1769C2" android:pathData="M64,8 C94.9,8 120,33.1 120,64 C120,94.9 94.9,120 64,120 C33.1,120 8,94.9 8,64 C8,33.1 33.1,8 64,8 Z"/>
    <path android:fillColor="#0B1C35" android:pathData="M64,15 C91,15 113,37 113,64 C113,91 91,113 64,113 C37,113 15,91 15,64 C15,37 37,15 64,15 Z"/>
    <path android:fillColor="#F4F8FF" android:pathData="M26,43 L35,27 L47,32 L55,20 L64,31 L73,20 L82,32 L94,27 L103,43 L94,53 L35,53 Z"/>
    <path android:fillColor="#F4F8FF" android:pathData="M26,58 C26,43 42,35 57,42 L64,49 L71,42 C86,35 102,43 102,58 L98,79 L86,96 L72,105 L56,105 L42,96 L30,79 Z"/>
    <path android:fillColor="#0B1C35" android:pathData="M43,64 C43,57 49,53 55,57 L60,65 L54,69 C49,69 46,68 43,64 Z M85,64 C85,57 79,53 73,57 L68,65 L74,69 C79,69 82,68 85,64 Z"/>
    <path android:fillColor="#0B1C35" android:pathData="M48,82 C53,73 75,73 80,82 L73,91 L55,91 Z"/>
    <path android:fillColor="#DCEBFF" android:pathData="M56,84 L64,80 L72,84 L64,91 Z"/>
    <path android:fillColor="#D83C54" android:pathData="M28,112 L64,112 L64,119 L28,119 Z"/>
    <path android:fillColor="#F5F7FB" android:pathData="M64,112 L100,112 L100,119 L64,119 Z"/>
    <path android:fillColor="#3986D6" android:pathData="M100,112 L116,112 L116,119 L100,119 Z"/>
</vector>
"""
(drawable / "russia_rp_logo.xml").write_text(crowned_logo, encoding="utf-8")
(app / "src/main/res/drawable/russia_rp_launcher_icon.xml").write_text(
    crowned_logo, encoding="utf-8"
)
print("Updated RUSSIA RP launcher icon with a clean navy, silver and tricolour emblem.")
