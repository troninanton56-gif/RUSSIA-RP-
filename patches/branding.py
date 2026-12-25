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
    <path android:fillColor="#071321" android:pathData="M64,3 C97.7,3 125,30.3 125,64 C125,97.7 97.7,125 64,125 C30.3,125 3,97.7 3,64 C3,30.3 30.3,3 64,3 Z"/>
    <path android:fillColor="#173B61" android:pathData="M64,9 C94.4,9 119,33.6 119,64 C119,94.4 94.4,119 64,119 C33.6,119 9,94.4 9,64 C9,33.6 33.6,9 64,9 Z"/>
    <path android:fillColor="#0B1C2D" android:pathData="M64,16 C90.5,16 112,37.5 112,64 C112,90.5 90.5,112 64,112 C37.5,112 16,90.5 16,64 C16,37.5 37.5,16 64,16 Z"/>
    <path android:fillColor="#D8E6F2" android:pathData="M39,36 L53,36 L53,48 L70,36 C80,30 93,36 93,48 C93,57 87,63 77,67 L96,91 L77,91 L60,70 L53,70 L53,91 L39,91 Z M53,49 L53,58 L72,58 C78,58 81,56 81,52 C81,49 78,47 73,47 Z"/>
    <path android:fillColor="#C63B4B" android:pathData="M28,101 L64,101 L64,108 L28,108 Z"/>
    <path android:fillColor="#F4F6F8" android:pathData="M64,101 L100,101 L100,108 L64,108 Z"/>
    <path android:fillColor="#397FC0" android:pathData="M100,101 L116,101 L116,108 L100,108 Z"/>
    <path android:fillColor="#8EB8D8" android:pathData="M24,64 C24,41.9 41.9,24 64,24 C86.1,24 104,41.9 104,64" android:strokeColor="#8EB8D8" android:strokeWidth="1.5" android:strokeAlpha="0.6" android:fillAlpha="0"/>
</vector>
"""
(drawable / "russia_rp_logo.xml").write_text(crowned_logo, encoding="utf-8")
(app / "src/main/res/drawable/russia_rp_launcher_icon.xml").write_text(
    crowned_logo, encoding="utf-8"
)
print("Updated RUSSIA RP launcher icon with a clean navy, silver and tricolour emblem.")
