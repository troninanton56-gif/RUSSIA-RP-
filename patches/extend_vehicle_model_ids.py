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
        if pending != 1:
            raise SystemExit("ModelPreview.java: pending-vehicle guard not found")

        source, loaded = LOOP.subn("loadQuarantinedModels();", source, count=1)
        if loaded != 1:
            raise SystemExit("ModelPreview.java: initGuard quarantine loop not found")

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
        if "isVehicleModel(prev)" not in source or "loadQuarantinedModels();" not in source:
            raise SystemExit("ModelPreview.java: helper exists but initGuard is not wired to it")

    source, _ = re.subn(
        r"model\s*<\s*400\s*\|\|\s*model\s*>\s*645",
        "!isVehicleModel(model)", source
    )
    if source.count("!isVehicleModel(model)") < 2:
        raise SystemExit("ModelPreview.java: expected both request and empty-preview guards to be updated")
    if source.count("loadQuarantinedModels();") != 1:
        raise SystemExit("ModelPreview.java: quarantine loader must be called exactly once from initGuard")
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

if __name__ == "__main__":
    main()
