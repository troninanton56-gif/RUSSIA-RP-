from pathlib import Path

path = Path("client-source/сурсы/app/src/main/java/com/multirium/mobile/launcher/fragments/MainFragment.java")
source = path.read_text(encoding="utf-8")

anchor = "    private void startGameTimer() {"
helper = """    private boolean hasRussiaRpCache() {
        java.io.File external = requireActivity().getExternalFilesDir(null);
        if (external == null) return false;
        java.io.File marker = new java.io.File(external, ".russia-rp-cache.sha256");
        // Match the actual RUSSIA RP cache archive; it has no legacy models/imglist.dat.
        return marker.isFile() && marker.length() > 0
            && new java.io.File(external, "scache.txt").isFile()
            && new java.io.File(external, "Textures/archives.dat").isFile()
            && new java.io.File(external, "audio/CONFIG/SOUNDINF.DAT").isFile()
            && new java.io.File(external, "anim/anim.img").isFile()
            && new java.io.File(external, "data/HANDLING.CFG").isFile();
    }

"""

if "private boolean hasRussiaRpCache()" not in source:
    if anchor not in source:
        raise SystemExit("startGameTimer anchor not found")
    source = source.replace(anchor, helper + anchor, 1)

old = "            if (Utils.isGameInstalled()) {"
new = "            if (Utils.isGameInstalled() || hasRussiaRpCache()) {"
if old not in source:
    raise SystemExit("game-installed condition not found")
source = source.replace(old, new, 1)

old_guard = "        if (Utils.hasNewCache(requireActivity().getExternalFilesDir(null))) {"
new_guard = "        if (Utils.hasNewCache(requireActivity().getExternalFilesDir(null)) && !hasRussiaRpCache()) {"
if old_guard not in source:
    raise SystemExit("legacy cache guard not found")
source = source.replace(old_guard, new_guard, 1)

path.write_text(source, encoding="utf-8")
print("RUSSIA RP cache marker now enables the normal Samp launch flow.")
