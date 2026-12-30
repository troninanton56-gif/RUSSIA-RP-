from pathlib import Path

path = Path("client-source/сурсы/app/src/main/java/com/multirium/mobile/launcher/fragments/MainFragment.java")
source = path.read_text(encoding="utf-8")

anchor = "    private void startGameTimer() {"
helper = """    private boolean hasRussiaRpCache() {
        java.io.File external = requireActivity().getExternalFilesDir(null);
        // Use the same full file and ASTC validation as the cache installer.
        return DownloadFilesFragment.isValidInstalledCache(external);
    }

    private boolean hasRussiaRpCacheFootprint() {
        java.io.File external = requireActivity().getExternalFilesDir(null);
        if (external == null) return false;
        // A partially installed RUSSIA RP cache must never fall through to the
        // legacy "game installed" shortcut.
        return new java.io.File(external, ".russia-rp-cache.sha256").isFile()
            || new java.io.File(external, "Textures/archives.dat").isFile()
            || new java.io.File(external, "Textures/lr_skins.astc_arc").isFile();
    }

"""

if "private boolean hasRussiaRpCache()" not in source:
    if anchor not in source:
        raise SystemExit("startGameTimer anchor not found")
    source = source.replace(anchor, helper + anchor, 1)

old = "            if (Utils.isGameInstalled()) {"
new = "            if (hasRussiaRpCache() || (Utils.isGameInstalled() && !hasRussiaRpCacheFootprint())) {"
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
