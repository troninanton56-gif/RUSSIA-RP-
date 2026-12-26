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
    s = replace_once(
        s,
        "private final boolean[] REF=new boolean[CAP],VISIBLE=new boolean[CAP];",
        "private final boolean[] REF=new boolean[CAP],VISIBLE=new boolean[CAP]; private final int[] TREASURE=new int[CAP];",
        "DonateGui treasure field",
    )
    if "Arrays.fill(TREASURE,0);" not in s:
        s = replace_once(s, "Arrays.fill(MODEL,0);", "Arrays.fill(MODEL,0);Arrays.fill(TREASURE,0);", "DonateGui treasure reset")
    s = replace_once(
        s,
        'KIND[id]=e.optInt("previewKind",2);',
        'KIND[id]=e.optInt("previewKind",2);TREASURE[id]=e.optInt("treasureTier");',
        "DonateGui treasure catalog field",
    )
    s = re.sub(r"CAR\[id\]\s*<=\s*(?:611|645)", "CAR[id]<=2489", s)
    s = replace_once(
        s,
        'button(price(id)>0?"КУПИТЬ":"НЕДОСТУПНО"',
        'button(price(id)>0?(TREASURE[id]>0?"ОТКРЫТЬ":"КУПИТЬ"):"НЕДОСТУПНО"',
        "DonateGui treasure button",
    )
    old_info = 'D[id]+"\\nСтоимость: "+(price(id)>0?price(id):OBS[id])+" LC\\n"+(price(id)<=0?"Покупка отключена.":CAR[id]>0?"Поступит в личный автопарк.":"Поступит в инвентарь.")'
    new_info = 'D[id]+"\\nСтоимость: "+(price(id)>0?price(id):OBS[id])+" LC\\n"+(TREASURE[id]>0?"Награда выбирается случайно из подключённых предметов и машин. Перед открытием проверьте свободное место в инвентаре и автопарке.":(price(id)<=0?"Покупка отключена.":CAR[id]>0?"Поступит в личный автопарк.":"Поступит в инвентарь."))'
    s = replace_once(s, old_info, new_info, "DonateGui treasure description")
    lines = s.splitlines()
    purchase_idx = next((i for i, line in enumerate(lines) if "private void purchase(int id)" in line), None)
    if purchase_idx is None:
        raise SystemExit("DonateGui purchase method is missing")
    if "TREASURE[id]>0" not in lines[purchase_idx]:
        lines[purchase_idx] = ' private void purchase(int id){int cost=price(id);if(cost<=0){info("Товар недоступен","Для этой записи ещё не назначена цена или не подключена игровая модель. LIVE COIN не списываются.");return;}if(lc<cost){info("Недостаточно LIVE COIN","Стоимость: "+cost+" LC\\nВаш баланс: "+lc+" LC\\nНе хватает: "+(cost-lc)+" LC");return;}String description=TREASURE[id]>0?"Будет случайно выдан один предмет или автомобиль из подключённых наград. Нужно место в инвентаре или автопарке.":(CAR[id]>0?"Автомобиль поступит в автопарк (/car).":"Предмет поступит в инвентарь (/inv).");confirm(TREASURE[id]>0?"Открытие сокровищницы":"Подтверждение покупки",N[id]+"\\nСтоимость: "+cost+" LC\\n"+description,TREASURE[id]>0?"Открыть":"Купить",()->{select(0);send(1,id);});}'
    write(path, "\n".join(lines) + "\n")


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
