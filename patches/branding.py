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
    <path android:fillColor="#061326" android:pathData="M64,2 C98.2,2 126,29.8 126,64 C126,98.2 98.2,126 64,126 C29.8,126 2,98.2 2,64 C2,29.8 29.8,2 64,2 Z"/>
    <path android:fillColor="#397DB7" android:pathData="M64,7 C95.4,7 121,32.6 121,64 C121,95.4 95.4,121 64,121 C32.6,121 7,95.4 7,64 C7,32.6 32.6,7 64,7 Z"/>
    <path android:fillColor="#0C203B" android:pathData="M64,13 C92.1,13 115,35.9 115,64 C115,92.1 92.1,115 64,115 C35.9,115 13,92.1 13,64 C13,35.9 35.9,13 64,13 Z"/>
    <path android:fillColor="#F4F8FC" android:pathData="M25,31 L32,13 L45,25 L57,7 L69,25 L82,13 L94,29 L103,19 L108,36 L96,43 L33,43 Z"/>
    <path android:fillColor="#F7FBFF" android:pathData="M34,45 L69,45 C90,45 102,56 102,73 C102,87 93,97 78,101 L104,117 L78,117 L54,101 L52,101 L52,117 L34,117 Z M52,61 L52,84 L68,84 C78,84 84,80 84,72 C84,65 78,61 68,61 Z"/>
    <path android:fillColor="#D93D4B" android:pathData="M27,122 L52,122 L52,126 L27,126 Z"/>
    <path android:fillColor="#F5F7FA" android:pathData="M52,122 L77,122 L77,126 L52,126 Z"/>
    <path android:fillColor="#3984CE" android:pathData="M77,122 L102,122 L102,126 L77,126 Z"/>
</vector>
"""
(drawable / "russia_rp_logo.xml").write_text(crowned_logo, encoding="utf-8")
(app / "src/main/res/drawable/russia_rp_launcher_icon.xml").write_text(
    crowned_logo, encoding="utf-8"
)
print("Updated RUSSIA RP launcher icon with a clean navy, silver and tricolour emblem.")
