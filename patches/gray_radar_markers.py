from pathlib import Path

ROOT = Path("client-source/сурсы/app/src/main/cpp/multirium")

def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one target, found {count}")
    path.write_text(text.replace(old, new), encoding="utf-8")

# Radar palette index 6 is the existing neutral slate-gray color.
replace_once(
    ROOT / "game/vehicles/vehicle.cpp",
    "ScriptCommand(&set_marker_color, m_dwMarkerID, 1004);",
    "ScriptCommand(&set_marker_color, m_dwMarkerID, 6);",
)
replace_once(
    ROOT / "game/peds/playerped.cpp",
    "ScriptCommand(&set_marker_color, m_dwArrow, nIndex);",
    "ScriptCommand(&set_marker_color, m_dwArrow, 6);",
)
print("Vehicle and player radar squares set to neutral gray (palette index 6).")
