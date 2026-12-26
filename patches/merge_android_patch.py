#!/usr/bin/env python3
"""Merge the supplied Android patch into the final project sources after the packed update."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("client-source/сурсы")
JAVA = ROOT / "app/src/main/java/com/multirium/mobile/gui/network"
CPP = ROOT / "app/src/main/cpp/multirium/game/renderer/snapshothelper.cpp"


def read(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Required source file is missing: {path}")
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if new in text:
        return text
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one source match, found {count}")
    return text.replace(old, new, 1)


def patch_donate(path: Path) -> None:
    s = read(path)
    # Catalog entries may contain previewModel while vehicleModel is omitted.
    # Treat category 2 as a vehicle when previewModel is a GTA vehicle ID.
    old_entry = 'if(CAR[id]>=400&&CAR[id]<=645){MODEL[id]=CAR[id];KIND[id]=1;}'
    new_entry = ('if(CAR[id]>=400&&CAR[id]<=2489){MODEL[id]=CAR[id];KIND[id]=1;}'
                 'else if(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=2489){KIND[id]=1;}')
    if old_entry in s:
        s = s.replace(old_entry, new_entry, 1)
        print("Added vehicle preview fallback for catalog entries with previewModel only.")
    elif 'CAT[id]==2&&MODEL[id]>=400' not in s:
        # The packed client update has several DonateGui.java revisions. Do not
        # depend on one exact minified line or one hard-coded vehicle ID limit.
        # Anchor to the parsed previewKind assignment, which is part of the
        # catalog entry contract, then add the vehicle fallback immediately
        # after it.
        preview_kind = re.compile(
            r'(KIND\\s*\\[\\s*id\\s*\\]\\s*=\\s*e\\.optInt\\(\\s*"previewKind"\\s*,\\s*2\\s*\\)\\s*;)'
        )
        match = preview_kind.search(s)
        if not match:
            raise SystemExit(
                "DonateGui catalog parser changed: could not locate previewKind assignment"
            )
        fallback = (
            'if(CAR[id]>=400&&CAR[id]<=2489){MODEL[id]=CAR[id];KIND[id]=1;}'
            'else if(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=2489){KIND[id]=1;}'
        )
        s = s[:match.end()] + fallback + s[match.end():]
        print("Inserted vehicle preview fallback after DonateGui previewKind parsing.")

    s = re.sub(r'(CAR\\[id\\]\\s*<=\\s*)(611|645)', r'\\g<1>2489', s)
    s = s.replace(
        'ImageView im=KIND[id]==1?ModelPreview.product(a,MODEL[id],1,0,false,true):ModelPreview.image(a,MODEL[id],KIND[id],res);',
        'boolean vehiclePreview=KIND[id]==1||CAR[id]>0||(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=2489);'
        'ImageView im=vehiclePreview?ModelPreview.product(a,MODEL[id],1,0,false,true):ModelPreview.image(a,MODEL[id],KIND[id],res);'
    )
    s = s.replace('if(custom!=null&&KIND[id]!=1)im.setImageBitmap(custom);',
                  'if(custom!=null&&!vehiclePreview)im.setImageBitmap(custom);')
    s = s.replace('dp(KIND[id]==1?4:12)', 'dp(vehiclePreview?4:12)')
    s = s.replace(
        'ImageView im=KIND[id]==1?ModelPreview.product(a,MODEL[id],1,0,true,true):ModelPreview.rotatable(a,MODEL[id],KIND[id],iconRes(id));',
        'boolean vehiclePreview=KIND[id]==1||CAR[id]>0||(CAT[id]==2&&MODEL[id]>=400&&MODEL[id]<=2489);'
        'ImageView im=vehiclePreview?ModelPreview.product(a,MODEL[id],1,0,true,true):ModelPreview.rotatable(a,MODEL[id],KIND[id],iconRes(id));'
    )
    s = s.replace('if(custom!=null&&KIND[id]!=1)im.setImageBitmap(custom);',
                  'if(custom!=null&&!vehiclePreview)im.setImageBitmap(custom);')
    write(path, s)

def patch_model_preview(path: Path) -> None:
    s = read(path)
    s, guard_count = re.subn(r'axiom_preview_guard_v\d+', 'axiom_preview_guard_v10849', s, count=1)
    if guard_count != 1 and 'axiom_preview_guard_v10849' not in s:
        raise SystemExit("ModelPreview guard preference key was not found")

    changed = False
    relevant = []
    output = []
    for line in s.splitlines():
        is_preview_guard = any(token in line.lower() for token in (
            "model", "vehicle", "pending_vehicle", "quarantined", "kind==1", "kind == 1"
        ))
        if is_preview_guard:
            updated = re.sub(r'\b(?:611|645)\b', '2489', line)
            if updated != line:
                changed = True
            line = updated
            relevant.append(line)
        output.append(line)
    s = "\n".join(output) + "\n"
    leftovers = [line for line in relevant if re.search(r'\b(?:611|645)\b', line)]
    if leftovers:
        raise SystemExit("ModelPreview still contains a legacy vehicle limit: " + " | ".join(leftovers[:3]))
    if changed:
        print("Expanded ModelPreview vehicle limits from 611/645 to 2489.")
    else:
        print("ModelPreview has no legacy 611/645 vehicle limit; preserving its existing range.")
    write(path, s)


def patch_phone(path: Path) -> None:
    s = read(path)
    s = replace_once(
        s,
        'private void unavailable(){toast("Приложение пока не подключено к серверу");}',
        'private void unavailable(){toast("Эта служба пока не реализована на сервере");}',
        "PhoneGui unavailable message",
    )
    old = 'if(j==0)openApp(4);else if(j==1)openApp(16);else if(j==7)openApp(6);else if(j==8){hide();a.toggleMusicPlayer();}else if(j==3||j==6)toast("Работа: нефтезавод. Команда /oil");else unavailable();'
    new = 'if(j==0)openApp(4);else if(j==1)openApp(16);else if(j==2)openApp(17);else if(j==3||j==6)toast("Работа: нефтезавод. Команда /oil");else if(j==4)openApp(18);else if(j==5)openApp(19);else if(j==7)openApp(6);else if(j==8){hide();a.toggleMusicPlayer();}else if(j==9)openApp(20);else unavailable();'
    s = replace_once(s, old, new, "PhoneGui app actions")
    write(path, s)


def patch_snapshot(path: Path) -> None:
    s = read(path)
    s = re.sub(r'(model\s*>\s*)(611|645)', r'\g<1>2489', s)
    if 'model>2489' not in s and 'model > 2489' not in s:
        raise SystemExit("snapshothelper vehicle model upper bound was not updated")
    write(path, s)


patch_donate(JAVA / "DonateGui.java")
patch_model_preview(JAVA / "ModelPreview.java")
patch_phone(JAVA / "PhoneGui.java")
patch_snapshot(CPP)
print("Merged treasure-box handling, vehicle preview range, phone app routes and native snapshot range.")
