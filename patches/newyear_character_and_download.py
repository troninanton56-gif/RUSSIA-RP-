from pathlib import Path
import xml.etree.ElementTree as ET

APP = Path("client-source/сурсы/app")
MAIN = APP / "src/main"
RES = MAIN / "res"
asset = Path("assets/russia_newyear.jpg")
target = RES / "drawable-nodpi/russia_newyear.jpg"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(asset.read_bytes())

# Use the supplied New Year artwork on the file-preparation screen.
download = MAIN / "java/com/multirium/mobile/launcher/fragments/DownloadFilesFragment.java"
if download.exists():
    text = download.read_text(encoding="utf-8")
    text = text.replace("R.drawable.russia_winter_scene", "R.drawable.russia_newyear")
    download.write_text(text, encoding="utf-8")

# Add a photographic winter background beneath the existing character-creation
# controls. All original IDs, inputs, gender/skin controls and click targets remain.
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
A = "{http://schemas.android.com/apk/res/android}"
matches = []
for layout in (RES / "layout").glob("*.xml"):
    raw = layout.read_text(encoding="utf-8")
    if ("Имя персонажа" in raw and "Фамилия персонажа" in raw) or "СОЗДАНИЕ ПЕРСОНАЖА" in raw:
        matches.append((layout, raw))

if not matches:
    raise SystemExit("Character creation layout was not found; no character controls were modified")

for layout, raw in matches:
    root = ET.fromstring(raw)
    if any(node.get(A + "id") == "@+id/russia_newyear_character_bg" for node in root.iter()):
        continue
    image = ET.Element("ImageView", {
        A + "id": "@+id/russia_newyear_character_bg",
        A + "layout_width": "match_parent",
        A + "layout_height": "match_parent",
        A + "src": "@drawable/russia_newyear",
        A + "scaleType": "centerCrop",
        A + "contentDescription": "@null",
        A + "importantForAccessibility": "no",
    })
    shade = ET.Element("View", {
        A + "id": "@+id/russia_newyear_character_shade",
        A + "layout_width": "match_parent",
        A + "layout_height": "match_parent",
        A + "background": "#76061120",
        A + "importantForAccessibility": "no",
    })
    root.insert(0, image)
    root.insert(1, shade)
    layout.write_text(ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n", encoding="utf-8")

print(f"Installed supplied New Year artwork; styled {len(matches)} character-creation layout(s) without changing existing controls.")
