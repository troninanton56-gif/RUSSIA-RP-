#!/usr/bin/env python3
"""Allow only catalogued custom vehicle IDs in the streamed-model preview path."""
from pathlib import Path
import re
import sys

EXTRA_VEHICLE_MODELS = [2372, 2374, 2378, 2379, 2381, 2382, 2383, 2385, 2387, 2390, 2394, 2399, 2403, 2404, 2421, 2423, 2460, 2484]

HELPER = """
    // Additional server-side vehicle IDs used by the donation catalog.
    private static final int[] EXTRA_VEHICLE_MODELS = {
        2372, 2374, 2378, 2379, 2381, 2382, 2383, 2385, 2387, 2390, 2394, 2399, 2403, 2404, 2421, 2423, 2460, 2484
    };
    private static boolean isVehicleModel(int model) {
        return (model >= 400 && model <= 645)
                || java.util.Arrays.binarySearch(EXTRA_VEHICLE_MODELS, model) >= 0;
    }
    private static void loadQuarantinedModels() {
        for(int m=400;m<=645;m++)if(guard.getBoolean("blocked_"+m,false))quarantined.add(m);
        for(int m:EXTRA_VEHICLE_MODELS)if(guard.getBoolean("blocked_"+m,false))quarantined.add(m);
    }
"""

LOOP = re.compile(
    r'for\s*\(\s*int\s+m\s*=\s*400\s*;\s*m\s*<=\s*645\s*;\s*m\+\+\s*\)'
    r'\s*if\s*\(\s*guard\.getBoolean\("blocked_"\+m,\s*false\)\s*\)'
    r'\s*quarantined\.add\(m\)\s*;'
)

def patch(source: str) -> str:
    has_helper = "private static boolean isVehicleModel(int model)" in source

    # Patch the old initGuard loop BEFORE inserting HELPER, so the loop inside
    # loadQuarantinedModels() itself cannot be replaced accidentally.
    if not has_helper:
        source, pending = re.subn(
            r"prev\s*>=\s*400\s*&&\s*prev\s*<=\s*645",
            "isVehicleModel(prev)", source, count=1
        )
        # The imported client may already use a different pending-model guard.
        # Replace the legacy expression when present; otherwise preserve its
        # implementation and still extend the preview allowlist below.
        if pending == 0 and "isVehicleModel(prev)" not in source:
            print("Note: no legacy pending-vehicle guard found; preserving imported implementation")

        source, loaded = LOOP.subn("loadQuarantinedModels();", source, count=1)

        declaration = re.compile(
            r"(private\s+static\s+final\s+(?:java\.util\.)?HashSet<Integer>\s+"
            r"quarantined\s*=\s*new\s+(?:java\.util\.)?HashSet<>\s*\(\s*\)\s*;)"
        )
        source, count = declaration.subn(lambda m: m.group(1) + HELPER, source, count=1)
        if count != 1:
            raise SystemExit("ModelPreview.java: quarantine field not found")
    else:
        array = re.compile(
            r"(private\s+static\s+final\s+int\[\]\s+EXTRA_VEHICLE_MODELS\s*=\s*\{)[^}]*\};"
        )
        replacement = "private static final int[] EXTRA_VEHICLE_MODELS = {2372, 2374, 2378, 2379, 2381, 2382, 2383, 2385, 2387, 2390, 2394, 2399, 2403, 2404, 2421, 2423, 2460, 2484};"
        source, count = array.subn(replacement, source, count=1)
        if count != 1:
            raise SystemExit("ModelPreview.java: custom vehicle allowlist not found")
        # Existing imported versions can already have a different initGuard.

    # The packed client update has both negative-range and positive-range
    # guards. Replace either form so custom server vehicle IDs use one
    # canonical allowlist check in both request and preview paths.
    guard_patterns = (
        (r"\b([A-Za-z_]\w*)\s*<\s*400\s*\|\|\s*\1\s*>\s*(?:611|645|2489)\b", r"!isVehicleModel(\1)"),
        (r"\b([A-Za-z_]\w*)\s*>=\s*400\s*&&\s*\1\s*<=\s*(?:611|645|2489)\b", r"isVehicleModel(\1)"),
        (r"\b([A-Za-z_]\w*)\s*>\s*(?:611|645|2489)\s*\|\|\s*\1\s*<\s*400\b", r"!isVehicleModel(\1)"),
        (r"\b([A-Za-z_]\w*)\s*<=\s*(?:611|645|2489)\s*&&\s*\1\s*>=\s*400\b", r"isVehicleModel(\1)"),
    )
    updated_guards = 0
    for pattern, replacement in guard_patterns:
        source, count = re.subn(pattern, replacement, source)
        updated_guards += count
    if updated_guards == 0:
        relevant = [line.strip() for line in source.splitlines() if "model" in line.lower() and any(x in line for x in ("400", "611", "645", "2489"))]
        raise SystemExit("ModelPreview.java: no supported vehicle range guards found; inspect: " + " | ".join(relevant[:5]))
    print(f"Updated {updated_guards} vehicle range guard(s) to use isVehicleModel().")
    if "loadQuarantinedModels();" not in source:
        # Inject the quarantine load into initGuard using brace matching.
        match = re.search(r"private\s+static\s+void\s+initGuard\s*\([^)]*\)\s*\{", source)
        if not match:
            raise SystemExit("ModelPreview.java: initGuard method not found for quarantine initialization")
        depth = 1
        pos = match.end()
        while pos < len(source) and depth:
            if source[pos] == "{":
                depth += 1
            elif source[pos] == "}":
                depth -= 1
            pos += 1
        if depth:
            raise SystemExit("ModelPreview.java: malformed initGuard method")
        source = source[:pos-1] + "loadQuarantinedModels();" + source[pos-1:]
    if source.count("loadQuarantinedModels();") < 1:
        raise SystemExit("ModelPreview.java: quarantine loader was not wired")
    if "private static boolean isVehicleModel(int model)" not in source:
        raise SystemExit("ModelPreview.java: vehicle allowlist helper is missing")
    expected_ids = ",".join(str(model) for model in EXTRA_VEHICLE_MODELS)
    array_match = re.search(r"EXTRA_VEHICLE_MODELS\s*=\s*\{([^}]*)\}", source)
    if not array_match or re.sub(r"\s+", "", array_match.group(1)) != expected_ids:
        raise SystemExit("ModelPreview.java: custom vehicle allowlist does not match the catalog IDs")
    return source

def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: extend_vehicle_model_ids.py path/to/ModelPreview.java")
    path = Path(sys.argv[1])
    if not path.is_file():
        raise SystemExit(f"ModelPreview.java not found: {path}")
    before = path.read_text(encoding="utf-8")
    after = patch(before)
    path.write_text(after, encoding="utf-8")
    print(f"Extended vehicle preview allowlist for {len(EXTRA_VEHICLE_MODELS)} custom IDs in {path}")

    # The later workflow stage replaces game.cpp after texture_cache_repair.py.
    # Re-apply its ASTC-only preflight fix here, after the final native source
    # replacement, so ASTC caches without models/imglist.dat can launch.
    game = Path("client-source/сурсы/app/src/main/cpp/multirium/game/core/game.cpp")
    if not game.is_file():
        raise SystemExit(f"Final native game.cpp not found: {game}")
    native = game.read_text(encoding="utf-8")
    old_game = """    if (newResourceCache) {
        const auto catalog = CachePaths::ReadImages(g_pszStorage, TOTAL_IMG_ARCHIVES, sizeof(CStreaming::ms_files[0].m_szName));
        Log("[CACHE] new cache manifest detected; native IMG capacity=%u", TOTAL_IMG_ARCHIVES);
        TextureDatabaseRuntime::InspectAstcArchives(g_pszStorage);
        if (!catalog.error.empty()) {
            Log("[WORLD] resource preflight rejected: %s", catalog.error.c_str());
            return false;
        }
        Log("[IMG] preflight accepted %zu paths", catalog.paths.size());
        Log("[ASTCARC] V3 index and diagnostic RGBA provider available");
    } else Log("[CACHE] legacy resource mode");
"""
    new_game = """    if (newResourceCache) {
        Log("[CACHE] ASTC resource cache detected");
        if (CachePaths::HasImageList(g_pszStorage)) {
            const auto images = CachePaths::ReadImages(g_pszStorage, TOTAL_IMG_ARCHIVES, sizeof(CStreaming::ms_files[0].m_szName));
            if (!images.error.empty()) {
                Log("[WORLD] IMG resource preflight rejected: %s", images.error.c_str());
                return false;
            }
            Log("[IMG] preflight accepted %zu paths", images.paths.size());
        } else {
            static const char* requiredImages[] = {
                "models/lr_accessories.img",
                "models/lr_cars.img",
                "models/lr_interiors.img",
                "models/lr_island.img",
                "models/lr_map.img",
                "models/lr_map02.img",
                "models/lr_map03.img",
                "models/lr_skins.img"
            };
            for (const char* relative : requiredImages) {
                if (CachePaths::Resolve(g_pszStorage, relative).empty()) {
                    Log("[WORLD] required IMG model archive missing: %s", relative);
                    return false;
                }
            }
            Log("[IMG] no imglist.dat; validated all eight RUSSIA RP model archives for native fallback registration");
        }
        if (!TextureDatabaseRuntime::InspectAstcArchives(g_pszStorage)) {
            Log("[WORLD] ASTC cache preflight failed; refusing incomplete texture cache");
            return false;
        }
        Log("[ASTCARC] V3 archive catalog validated");
    } else Log("[CACHE] legacy resource mode");
"""
    if new_game not in native:
        count = native.count(old_game)
        if count != 1:
            raise SystemExit(
                "Final game.cpp ASTC patch anchor mismatch; refusing to build an APK "
                f"with the unpatched native cache preflight (matches={count})."
            )
        native = native.replace(old_game, new_game, 1)
        game.write_text(native, encoding="utf-8")
    required = (
        "CachePaths::HasImageList(g_pszStorage)",
        "required IMG model archive missing",
        "validated all eight RUSSIA RP model archives",
        "TextureDatabaseRuntime::InspectAstcArchives(g_pszStorage)",
    )
    missing = [item for item in required if item not in native]
    if missing:
        raise SystemExit("Final game.cpp ASTC validation failed: " + ", ".join(missing))
    print("Final native game.cpp ASTC-only cache preflight repaired and verified.")

if __name__ == "__main__":
    main()
