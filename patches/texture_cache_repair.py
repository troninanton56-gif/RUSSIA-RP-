from pathlib import Path

ROOT = Path("client-source/сурсы/app/src/main")
CPP = ROOT / "cpp/multirium/game/core"
JAVA = ROOT / "java/com/multirium/mobile/launcher/Utils.kt"


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one target, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


# ASTC-only packages use Textures/archives.dat; the optional IMG list is separate.
replace_once(
    CPP / "CachePaths.h",
    "bool NewCache(const char* root);\n",
    "bool HasImageList(const char* root);\nbool NewCache(const char* root);\n",
)
replace_once(
    CPP / "CachePaths.cpp",
    'bool NewCache(const char* root) { return root && !Resolve(root,"models/imglist.dat").empty(); }\n',
    'bool HasImageList(const char* root) { return root && !Resolve(root,"models/imglist.dat").empty(); }\n'
    'bool NewCache(const char* root) {\n'
    '    return root && (HasImageList(root) || !Resolve(root,"Textures/archives.dat").empty());\n'
    '}\n',
)

# An ASTC-only cache is valid without a legacy IMG manifest. Still validate that
# manifest when present, then require a fully readable ASTC catalog.
game = CPP / "game.cpp"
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
            Log("[IMG] no models/imglist.dat; continuing with ASTC-only cache");
        }
        if (!TextureDatabaseRuntime::InspectAstcArchives(g_pszStorage)) {
            Log("[WORLD] ASTC cache preflight failed; refusing incomplete texture cache");
            return false;
        }
        Log("[ASTCARC] V3 archive catalog validated");
    } else Log("[CACHE] legacy resource mode");
"""
replace_once(game, old_game, new_game)

# Preserve the legacy manifest path, but register the eight packaged model IMG
# archives when this RUSSIA RP cache has no optional models/imglist.dat.
stream = CPP / "Streaming.cpp"
stream_text = stream.read_text(encoding="utf-8")
function_start = stream_text.find("void CStreaming::InitImageList() {")
function_end = stream_text.find("void CStreaming::LoadInitialPeds()", function_start)
if function_start < 0 or function_end < 0 or stream_text.find("void CStreaming::InitImageList() {", function_start + 1) >= 0:
    raise SystemExit("Streaming.cpp: InitImageList function boundaries were not unique")
new_function = """void CStreaming::InitImageList() {
    readAheadReady = false;
    for (auto& path : readAheadImages) path.clear();
    for (auto& ms_file : ms_files) {
        ms_file.m_szName[0] = 0;
        ms_file.m_StreamHandle = -1;
    }

    if (CachePaths::NewCache(g_pszStorage)) {
        std::array<std::string, TOTAL_IMG_ARCHIVES> imagePaths{};
        size_t imageCount = 0;
        if (CachePaths::HasImageList(g_pszStorage)) {
            const auto list = CachePaths::ReadImages(g_pszStorage, TOTAL_IMG_ARCHIVES, sizeof(ms_files[0].m_szName));
            if (!list.error.empty()) {
                Log("[IMG] rejected manifest: %s", list.error.c_str());
                return;
            }
            for (const auto& name : list.paths) {
                if (imageCount >= imagePaths.size()) {
                    Log("[IMG] manifest exceeds native image descriptor capacity");
                    return;
                }
                imagePaths[imageCount++] = name;
            }
        } else {
            static const char* fallbackImages[] = {
                "models/lr_accessories.img",
                "models/lr_cars.img",
                "models/lr_interiors.img",
                "models/lr_island.img",
                "models/lr_map.img",
                "models/lr_map02.img",
                "models/lr_map03.img",
                "models/lr_skins.img"
            };
            for (const char* relative : fallbackImages) {
                const auto resolved = CachePaths::Resolve(g_pszStorage, relative);
                if (resolved.empty()) {
                    Log("[IMG] required model archive missing: %s", relative);
                    return;
                }
                if (imageCount >= imagePaths.size()) {
                    Log("[IMG] fallback archive list exceeds native descriptor capacity");
                    return;
                }
                imagePaths[imageCount++] = resolved;
            }
            Log("[IMG] no imglist.dat; using eight validated RUSSIA RP model archives");
        }

        if (imageCount != TOTAL_IMG_ARCHIVES) {
            Log("[IMG] expected %u model archives, resolved %zu", TOTAL_IMG_ARCHIVES, imageCount);
            return;
        }

        for (size_t i = 0; i < imageCount; ++i) {
            const auto& name = imagePaths[i];
            const auto index = AddImageToList(name.c_str(), true);
            if (index < 0) {
                Log("[STREAMING] IMG registration stopped at %zu: %s", i, name.c_str());
                return;
            }
            try {
                readAheadImages[index] = CachePaths::Absolute(g_pszStorage, name);
            } catch (...) {
                /* preserve native loading */
            }
        }
        readAheadReady = true;
        Log("[STREAMING] registered %zu IMG model archives", imageCount);
        return;
    }

    CStreaming::AddImageToList("TEXDB\\\\GTA3.IMG", true);
    CStreaming::AddImageToList("TEXDB\\\\GTA_INT.IMG", true);
    CStreaming::AddImageToList("TEXDB\\\\SAMP.IMG", true);
    CStreaming::AddImageToList("TEXDB\\\\SAMPCOL.IMG", true);
    CStreaming::AddImageToList("TEXDB\\\\CARS.IMG", true);
    CStreaming::AddImageToList("TEXDB\\\\SKINS.IMG", true);
}

"""
stream_text = stream_text[:function_start] + new_function + stream_text[function_end:]
stream.write_text(stream_text, encoding="utf-8")
print("Streaming.cpp now registers all eight RUSSIA RP IMG model archives when imglist.dat is absent.")

# Propagate archive-manifest/index failure to game startup rather than silently
# continuing in strict ASTC mode with an empty catalog.
runtime_h = CPP / "textures/TextureDatabaseRuntime.h"
replace_once(
    runtime_h,
    "static void InspectAstcArchives(const char* root);",
    "static bool InspectAstcArchives(const char* root);",
)
runtime_cpp = CPP / "textures/TextureDatabaseRuntime.cpp"
old_runtime = """void TextureDatabaseRuntime::InspectAstcArchives(const char* root) {
    if (!root || !*root) return;
    // Enable strict routing even if the manifest fails: never fall back to absent legacy DBs.
    g_astcCatalog=AstcArchive::ReadCatalog(root);
    std::error_code detailError;
    g_astcProvider.Start(std::filesystem::exists(std::filesystem::path(root)/"SAMP/astc_quality_log",detailError));
    std::error_code astcOptOutError;
    if(std::filesystem::exists(std::filesystem::path(root)/"SAMP/astc_rgba_fallback",astcOptOutError)){
        AstcNative::enabled.store(false);Log("[ASTCARC][GPU] disabled by SAMP/astc_rgba_fallback; V108.15 path selected");
    }
    g_newTextureMode.store(true,std::memory_order_release);
    Log("[TEXTURE][DB] strict ASTCARC lookup enabled; legacy DB names bypassed; null DB registrations blocked");
    if(!g_astcCatalog.error.empty()) {Log("[ASTCARC] manifest rejected: %s",g_astcCatalog.error.c_str());return;}
    Log("[ASTCARC] V108.36 bounded archive read-ahead, split RGBA budgets and queue diagnostics; near-detail prefetch; batched mip reads; native ASTC queue=%s; source mip0 preferred; adaptive compressed general cap + 4MiB radar + 20MiB sky; bounded RGBA fallback; animated frame0",AstcNative::enabled.load()?"enabled":"unavailable");
    Log("[ASTCARC] manifest indexed archives=%zu entries=%zu animated=%zu unique=%zu duplicates=%zu (last manifest entry wins); ASTC/RGBA hybrid provider",g_astcCatalog.archives,g_astcCatalog.entries,g_astcCatalog.animated,g_astcCatalog.textures.size(),g_astcCatalog.duplicates);
}
"""
new_runtime = """bool TextureDatabaseRuntime::InspectAstcArchives(const char* root) {
    if (!root || !*root) {
        Log("[ASTCARC] invalid cache root");
        return false;
    }
    g_astcCatalog=AstcArchive::ReadCatalog(root);
    if(!g_astcCatalog.error.empty()) {
        g_newTextureMode.store(false,std::memory_order_release);
        Log("[ASTCARC] manifest rejected: %s",g_astcCatalog.error.c_str());
        return false;
    }
    std::error_code detailError;
    g_astcProvider.Start(std::filesystem::exists(std::filesystem::path(root)/"SAMP/astc_quality_log",detailError));
    std::error_code astcOptOutError;
    if(std::filesystem::exists(std::filesystem::path(root)/"SAMP/astc_rgba_fallback",astcOptOutError)){
        AstcNative::enabled.store(false);Log("[ASTCARC][GPU] disabled by SAMP/astc_rgba_fallback; V108.15 path selected");
    }
    g_newTextureMode.store(true,std::memory_order_release);
    Log("[TEXTURE][DB] strict ASTCARC lookup enabled; legacy DB names bypassed; null DB registrations blocked");
    Log("[ASTCARC] V108.36 bounded archive read-ahead, split RGBA budgets and queue diagnostics; near-detail prefetch; batched mip reads; native ASTC queue=%s; adaptive compressed general cap + radar + sky; bounded RGBA fallback; animated frame0",AstcNative::enabled.load()?"enabled":"unavailable");
    Log("[ASTCARC] manifest indexed archives=%zu entries=%zu animated=%zu unique=%zu duplicates=%zu (last manifest entry wins); ASTC/RGBA hybrid provider",g_astcCatalog.archives,g_astcCatalog.entries,g_astcCatalog.animated,g_astcCatalog.textures.size(),g_astcCatalog.duplicates);
    return true;
}
"""
replace_once(runtime_cpp, old_runtime, new_runtime)

# The launcher must use the same ASTC/IMG cache-mode decision as native code.
replace_once(
    JAVA,
    """    fun hasNewCache(root: File?): Boolean {
        if (root == null) return false
        val models = child(root, "models") ?: return false
        return models.isDirectory && child(models, "imglist.dat")?.isFile == true
    }
""",
    """    fun hasNewCache(root: File?): Boolean {
        if (root == null) return false
        val models = child(root, "models")
        val hasImages = models?.isDirectory == true && child(models, "imglist.dat")?.isFile == true
        val textures = child(root, "Textures")
        val hasAstc = textures?.isDirectory == true && child(textures, "archives.dat")?.isFile == true
        return hasImages || hasAstc
    }
""",
)

# If a non-world texture does not fit at its largest stored mip, retry smaller
# stored mips before declaring it unavailable. Full resolution is still chosen
# first whenever its allocation fits the existing memory budget.
budget = CPP / "textures/AstcBudgetPolicy.h"
import re
budget_text = budget.read_text(encoding="utf-8")
# Drop only the early-exit test for non-world textures. This lets cars, skins,
# accessories and UI textures retry their smaller embedded mips if memory is tight.
budget_text, budget_changes = re.subn(
    r"\(\s*!\s*world\s*&&\s*!\s*sky\s*\)\s*\|\|\s*",
    "",
    budget_text,
)
if budget_changes != 2:
    relevant = [line.strip() for line in budget_text.splitlines()
                if "world" in line.lower() or "sky" in line.lower() or "maxLevel" in line]
    raise SystemExit(
        f"{budget}: expected two non-world mip early exits, changed {budget_changes}; "
        f"relevant source lines: {relevant[:30]}"
    )
budget.write_text(budget_text, encoding="utf-8")

native_plan = CPP / "textures/AstcNativePlan.h"
native_text = native_plan.read_text(encoding="utf-8")
native_text, native_changes = re.subn(
    r"if\s*\(\s*sky\s*\|\|\s*!\s*AstcBudget::IsWorld\(path\)\s*\)\s*break\s*;",
    "if(sky)break;",
    native_text,
)
if native_changes != 1:
    relevant = [line.strip() for line in native_text.splitlines()
                if "IsWorld" in line or "sky" in line.lower()]
    raise SystemExit(
        f"{native_plan}: expected one ASTC native early exit, changed {native_changes}; "
        f"relevant source lines: {relevant[:30]}"
    )
native_plan.write_text(native_text, encoding="utf-8")

print("Repaired ASTC-only cache detection, archive preflight, and mip fallback under memory pressure.")
