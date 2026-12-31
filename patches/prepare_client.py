from pathlib import Path
import re

APP = Path("client-source/сурсы/app")
gradle_file = APP / "build.gradle"
text = gradle_file.read_text(encoding="utf-8")

# Publish the next compatible client version. The versionCode must increase so
# Android treats this as an upgrade of the existing com.axiom.mobile package.
code_old = re.compile(r"(?m)^([ \t]*versionCode[ \t]*=?[ \t]*)216([ \t]*(?://.*)?)$")
code_new = re.compile(r"(?m)^[ \t]*versionCode[ \t]*=?[ \t]*217[ \t]*(?://.*)?$")
name_old = re.compile(r"""(?m)^([ \t]*versionName[ \t]*=?[ \t]*['"])0[.]8[.]2[.]112(['"][ \t]*(?://.*)?)$""")
name_new = re.compile(r"""(?m)^[ \t]*versionName[ \t]*=?[ \t]*['"]1[.]1[.]0['"][ \t]*(?://.*)?$""")
text, code_count = code_old.subn(lambda m: m.group(1) + "217" + m.group(2), text, count=1)
if code_count == 0 and not code_new.search(text):
    raise SystemExit("Expected the baseline versionCode 216 or already-updated 217")
text, name_count = name_old.subn(lambda m: m.group(1) + "1.1.0" + m.group(2), text, count=1)
if name_count == 0 and not name_new.search(text):
    raise SystemExit("Expected baseline versionName 0.8.2.112 or already-updated 1.1.0")
gradle_file.write_text(text, encoding="utf-8")

if "ndkVersion" not in text:
    text = text.replace(
        "    compileSdk 34\n",
        "    compileSdk 34\n    ndkVersion '26.1.10909125'\n",
        1,
    )

if "externalNativeBuild" not in text:
    boundary = "\n}\n\ntasks.withType"
    native_config = """
    externalNativeBuild {
        cmake {
            path file('src/main/cpp/CMakeLists.txt')
            version '3.22.1'
        }
    }"""
    if boundary not in text:
        raise SystemExit("Could not locate end of Android Gradle configuration")
    text = text.replace(boundary, native_config + boundary, 1)

# Remove the archive's obsolete preBuild guard: it points to a helper script not shipped.
guard = re.compile(
    r"\n// V108 source checkpoint: packaging must use a freshly built native client\.\n"
    r"tasks\.named\('preBuild'\)\.configure \{\n"
    r"    doFirst \{\n"
    r"        if \(!file\('src/main/jniLibs/arm64-v8a/libmultirium-client\.so'\)\.isFile\(\)\) \{\n"
    r"            throw new GradleException\('Build V108 native client first: \./build_native_arm64\.sh'\)\n"
    r"        \}\n"
    r"    \}\n"
    r"\}\n?"
)
text, removed = guard.subn("\n", text, count=1)
if removed != 1:
    raise SystemExit(f"Expected one stale V108 preBuild guard, removed {removed}")
gradle_file.write_text(text, encoding="utf-8")

# Configure the native build independently of the baseline project's project() name.
root_cmake = APP / "src/main/cpp/CMakeLists.txt"
cmake_text = root_cmake.read_text(encoding="utf-8")

if not re.search(r"(?m)^\s*project\s*\(", cmake_text):
    minimum = re.search(r"(?m)^cmake_minimum_required\([^\n]*\)\s*$", cmake_text)
    if not minimum:
        raise SystemExit("CMake minimum-version declaration not found")
    insert_at = minimum.end()
    cmake_text = cmake_text[:insert_at] + "\nproject(RussiaRPClient LANGUAGES C CXX)" + cmake_text[insert_at:]

minimum = re.search(r"(?m)^cmake_minimum_required\([^\n]*\)\s*$", cmake_text)
if not minimum:
    raise SystemExit("CMake minimum-version declaration not found")

build_flags = []
if "add_compile_options(-O2 -fno-omit-frame-pointer)" not in cmake_text:
    build_flags.append("# Keep conservative native optimization and frame pointers for crash traces.")
    build_flags.append("add_compile_options(-O2 -fno-omit-frame-pointer)")
if "add_link_options(-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384)" not in cmake_text:
    build_flags.append("# Align native ELF LOAD segments for Android 16 KB page-size devices.")
    build_flags.append("add_link_options(-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384)")
if build_flags:
    insert_at = minimum.end()
    cmake_text = cmake_text[:insert_at] + "\n" + "\n".join(build_flags) + cmake_text[insert_at:]

root_cmake.write_text(cmake_text, encoding="utf-8")

# Conservative graphics defaults for devices without a saved graphics profile.
# Existing user-selected values in SAMP/graphic_settings.json remain authoritative.
gfx = APP / "src/main/cpp/multirium/game/graphics/nextgen/GraphicsSettings.h"
gfx_text = gfx.read_text(encoding="utf-8")
gfx_replacements = {
    "GraphicsProfile profile = GraphicsProfile::Medium;": "GraphicsProfile profile = GraphicsProfile::Low;",
    "int effectsQuality = 2; // Menu id 0. Native GTA visuals remain High.": "int effectsQuality = 1; // Conservative default; saved menu choice remains authoritative.",
    "int textureDetail = 100;": "int textureDetail = 80;",
    "int skyResolution = 4096;": "int skyResolution = 1024;",
}
for old, new in gfx_replacements.items():
    if old not in gfx_text:
        raise SystemExit(f"Graphics defaults patch anchor missing: {old}")
    gfx_text = gfx_text.replace(old, new, 1)
gfx.write_text(gfx_text, encoding="utf-8")

# Build native client from patched C++ sources; do not package stale copies or duplicate bass.
for abi in ("arm64-v8a", "armeabi-v7a"):
    jni_dir = APP / "src/main/jniLibs" / abi
    client_lib = jni_dir / "libmultirium-client.so"
    if not client_lib.is_file():
        raise SystemExit(f"Expected original native library missing: {client_lib}")
    client_lib.unlink()
    bass_lib = jni_dir / "libbass.so"
    if bass_lib.is_file():
        bass_lib.unlink()

# Set the actual app label used by Android's launcher and system UI.
strings = APP / "src/main/res/values/strings.xml"
strings_text = strings.read_text(encoding="utf-8")
strings_text, count = re.subn(
    r'(<string\s+name="app_name">).*?(</string>)',
    r'\1RUSSIA RP\2',
    strings_text,
    count=1,
)
if count != 1:
    raise SystemExit("Could not update app_name in strings.xml")
strings.write_text(strings_text, encoding="utf-8")

# Replace the spider GIF with an animated vector snowflake.
loading = APP / "src/main/java/com/multirium/mobile/gui/LoadingScreen.kt"
loading_text = loading.read_text(encoding="utf-8")
loading_text = loading_text.replace(
    "import android.app.Activity\n",
    "import android.app.Activity\nimport android.graphics.drawable.Animatable\n",
    1,
)
loading_text = loading_text.replace("import com.bumptech.glide.Glide\n", "")
loading_text = loading_text.replace("import com.bumptech.glide.RequestManager\n", "")
loading_text = loading_text.replace("    private var gifRequests: RequestManager? = null\n", "")
loading_text = loading_text.replace("lr41LoadingSpider", "lr41LoadingSnowflake")
old_show = """            gifRequests = Glide.with(binding!!.lr41LoadingSnowflake)
            gifRequests?.asGif()?.load(R.raw.loading_halloween_spider)?.into(binding!!.lr41LoadingSnowflake)"""
new_show = """            binding!!.lr41LoadingSnowflake.setImageResource(R.drawable.loading_snowflake)
            (binding!!.lr41LoadingSnowflake.drawable as? Animatable)?.start()"""
if old_show not in loading_text:
    raise SystemExit("Could not locate spider GIF loading code")
loading_text = loading_text.replace(old_show, new_show, 1)
old_close = """            gifRequests?.clear(binding!!.lr41LoadingSnowflake)
            gifRequests = null"""
new_close = """            (binding!!.lr41LoadingSnowflake.drawable as? Animatable)?.stop()"""
if old_close not in loading_text:
    raise SystemExit("Could not locate spider GIF cleanup code")
loading_text = loading_text.replace(old_close, new_close, 1)
loading.write_text(loading_text, encoding="utf-8")

layout = APP / "src/main/res/layout/game_load_screen.xml"
layout_text = layout.read_text(encoding="utf-8")
if "lr41_loading_spider" not in layout_text:
    raise SystemExit("Could not locate old loading image view id")
layout_text = layout_text.replace("lr41_loading_spider", "lr41_loading_snowflake")
layout_text = layout_text.replace("Анимация загрузки", "Снежинка загрузки")
layout.write_text(layout_text, encoding="utf-8")

drawable = APP / "src/main/res/drawable"
drawable.mkdir(parents=True, exist_ok=True)
(drawable / "ic_russia_snowflake.xml").write_text(
    """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="96dp"
    android:height="96dp"
    android:viewportWidth="96"
    android:viewportHeight="96">
    <group
        android:name="snowflake_group"
        android:pivotX="48"
        android:pivotY="48">
        <path
            android:fillColor="@android:color/transparent"
            android:strokeColor="#558ED8FF"
            android:strokeWidth="8"
            android:strokeLineCap="round"
            android:strokeLineJoin="round"
            android:pathData="M48,9 L48,87 M14,28 L82,68 M14,68 L82,28 M48,9 L40,20 M48,9 L56,20 M48,87 L40,76 M48,87 L56,76 M14,28 L26,28 M14,28 L20,40 M82,68 L70,68 M82,68 L76,56 M14,68 L20,56 M14,68 L26,68 M82,28 L76,40 M82,28 L70,28" />
        <path
            android:fillColor="@android:color/transparent"
            android:strokeColor="#EAF8FF"
            android:strokeWidth="3.5"
            android:strokeLineCap="round"
            android:strokeLineJoin="round"
            android:pathData="M48,9 L48,87 M14,28 L82,68 M14,68 L82,28 M48,9 L40,20 M48,9 L56,20 M48,87 L40,76 M48,87 L56,76 M14,28 L26,28 M14,28 L20,40 M82,68 L70,68 M82,68 L76,56 M14,68 L20,56 M14,68 L26,68 M82,28 L76,40 M82,28 L70,28" />
    </group>
</vector>
""",
    encoding="utf-8",
)
(drawable / "loading_snowflake.xml").write_text(
    """<animated-vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:drawable="@drawable/ic_russia_snowflake">
    <target
        android:name="snowflake_group"
        android:animation="@animator/snowflake_rotation" />
</animated-vector>
""",
    encoding="utf-8",
)
animator = APP / "src/main/res/animator"
animator.mkdir(parents=True, exist_ok=True)
(animator / "snowflake_rotation.xml").write_text(
    """<objectAnimator xmlns:android="http://schemas.android.com/apk/res/android"
    android:propertyName="rotation"
    android:duration="2800"
    android:valueFrom="0"
    android:valueTo="360"
    android:repeatCount="infinite"
    android:repeatMode="restart"
    android:interpolator="@android:interpolator/linear" />
""",
    encoding="utf-8",
)

spider = APP / "src/main/res/raw/loading_halloween_spider.gif"
if spider.exists():
    spider.unlink()


# Install the RUSSIA RP emblem as both the Android app icon and launcher branding.
logo = APP / "src/main/res/drawable/russia_rp_logo.xml"
logo.write_text(
    """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="128dp"
    android:height="128dp"
    android:viewportWidth="128"
    android:viewportHeight="128">
    <path android:fillColor="#10131C" android:pathData="M64,4 L119,35 L119,93 L64,124 L9,93 L9,35 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M64,10 L112,38 L112,88 L64,116 L16,88 L16,38 Z"/>
    <path android:fillColor="#17243A" android:pathData="M64,16 L106,40 L106,86 L64,110 L22,86 L22,40 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M22,43 L106,43 L106,52 L22,52 Z"/>
    <path android:fillColor="#2367D1" android:pathData="M22,54 L106,54 L106,65 L22,65 Z"/>
    <path android:fillColor="#E52B37" android:pathData="M22,67 L106,67 L106,78 L22,78 Z"/>
    <path android:fillColor="#E8EDF5" android:pathData="M64,19 L69,31 L82,31 L72,39 L76,52 L64,44 L52,52 L56,39 L46,31 L59,31 Z"/>
    <path android:fillColor="#E8EDF5" android:pathData="M43,79 L43,57 L51,57 L51,79 Z M77,79 L77,57 L85,57 L85,79 Z M51,57 L64,42 L77,57 L72,62 L64,53 L56,62 Z"/>
    <path android:fillColor="#E52B37" android:pathData="M30,86 L98,86 L98,105 L30,105 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M38,91 L46,91 L46,100 L38,100 Z M51,91 L59,91 L59,100 L51,100 Z M64,91 L72,91 L72,100 L64,100 Z M77,91 L85,91 L85,100 L77,100 Z"/>
</vector>
""",
    encoding="utf-8",
)
# Dedicated launcher artwork stays separate from in-game/loading artwork.
launcher_icon = APP / "src/main/res/drawable/russia_rp_launcher_icon.xml"
launcher_icon.write_text(
    """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="128dp"
    android:height="128dp"
    android:viewportWidth="128"
    android:viewportHeight="128">
    <path android:fillColor="#101827" android:pathData="M64,4 C97.1,4 124,30.9 124,64 C124,97.1 97.1,124 64,124 C30.9,124 4,97.1 4,64 C4,30.9 30.9,4 64,4 Z"/>
    <path android:fillColor="#2769C8" android:pathData="M64,12 C92.7,12 116,35.3 116,64 C116,92.7 92.7,116 64,116 C35.3,116 12,92.7 12,64 C12,35.3 35.3,12 64,12 Z"/>
    <path android:fillColor="#17243A" android:pathData="M64,19 C88.9,19 109,39.1 109,64 C109,88.9 88.9,109 64,109 C39.1,109 19,88.9 19,64 C19,39.1 39.1,19 64,19 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M35,29 L62,29 C82,29 94,39 94,56 C94,68 87,77 75,81 L96,101 L77,101 L59,83 L51,83 L51,101 L35,101 Z M51,43 L51,69 L62,69 C72,69 78,64 78,56 C78,48 72,43 62,43 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M28,91 L100,91 L100,101 L28,101 Z"/>
    <path android:fillColor="#2769C8" android:pathData="M52,91 L76,91 L76,101 L52,101 Z"/>
    <path android:fillColor="#E63946" android:pathData="M76,91 L100,91 L100,101 L76,101 Z"/>
</vector>
""",
    encoding="utf-8",
)

# Point the installed package icon at the new emblem (including round/TV variants).
manifest = APP / "src/main/AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
manifest_text = re.sub(r'android:(icon|roundIcon|banner)="@drawable/ic_launcher"', r'android:\1="@drawable/russia_rp_launcher_icon"', manifest_text)
manifest.write_text(manifest_text, encoding="utf-8")

# Replace the donor launcher logo artwork wherever its resource is referenced.
for folder in (APP / "src/main/res", APP / "src/main/java"):
    for file in folder.rglob("*"):
        if not file.is_file() or file.suffix.lower() not in (".xml", ".kt", ".java"):
            continue
        try:
            source_text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        updated = source_text.replace("@drawable/loading_logotype", "@drawable/russia_rp_logo")
        updated = updated.replace("@drawable/mylogo", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.loading_logotype", "R.drawable.russia_rp_logo")
        updated = updated.replace("R.drawable.mylogo", "R.drawable.russia_rp_logo")
        if updated != source_text:
            file.write_text(updated, encoding="utf-8")


# Reduce launcher server-list frame work: diff only changed cards instead of rebinding all rows.
adapter = APP / "src/main/java/com/multirium/mobile/launcher/fragments/adapter/ServersAdapter.kt"
adapter_text = adapter.read_text(encoding="utf-8")
if "DiffUtil" not in adapter_text:
    adapter_text = adapter_text.replace(
        "import androidx.recyclerview.widget.RecyclerView",
        "import androidx.recyclerview.widget.DiffUtil\nimport androidx.recyclerview.widget.RecyclerView",
        1,
    )
    adapter_text = adapter_text.replace(
        ") : RecyclerView.Adapter<ServersAdapter.ServerViewHolder>() {",
        ") : RecyclerView.Adapter<ServersAdapter.ServerViewHolder>() {\n    init { setHasStableIds(true) }",
        1,
    )
    old_submit = """    fun submitServers(values: List<ServerInfoResponse>, selected: Int) {
        servers = values.toList()
        selectedServerId = selected
        notifyDataSetChanged()
    }"""
    new_submit = """    override fun getItemId(position: Int): Long = servers[position].serverId.toLong()

    fun submitServers(values: List<ServerInfoResponse>, selected: Int) {
        val next = values.toList()
        val previous = servers
        val previousSelected = selectedServerId
        val diff = DiffUtil.calculateDiff(object : DiffUtil.Callback() {
            override fun getOldListSize(): Int = previous.size
            override fun getNewListSize(): Int = next.size
            override fun areItemsTheSame(oldItemPosition: Int, newItemPosition: Int): Boolean =
                previous[oldItemPosition].serverId == next[newItemPosition].serverId
            override fun areContentsTheSame(oldItemPosition: Int, newItemPosition: Int): Boolean {
                val old = previous[oldItemPosition]
                val new = next[newItemPosition]
                return old == new &&
                    (old.serverId == previousSelected) == (new.serverId == selected)
            }
        })
        servers = next
        selectedServerId = selected
        diff.dispatchUpdatesTo(this)
    }"""
    if old_submit not in adapter_text:
        raise SystemExit("ServersAdapter submitServers block changed; refusing unsafe patch")
    adapter_text = adapter_text.replace(old_submit, new_submit, 1)
    adapter.write_text(adapter_text, encoding="utf-8")

# Keep the server grid's measured size stable and avoid costly default change animations.
fragment = APP / "src/main/java/com/multirium/mobile/launcher/fragments/ServerSelectionFragment.kt"
fragment_text = fragment.read_text(encoding="utf-8")
anchor = "        b.serversAllRc.layoutManager = GridLayoutManager(requireContext(), 4)"
if "b.serversAllRc.setHasFixedSize(true)" not in fragment_text:
    if anchor not in fragment_text:
        raise SystemExit("ServerSelectionFragment RecyclerView setup not found")
    fragment_text = fragment_text.replace(
        anchor,
        anchor + "\n        b.serversAllRc.setHasFixedSize(true)\n        b.serversAllRc.setItemViewCacheSize(8)\n        b.serversAllRc.itemAnimator = null",
        1,
    )
    fragment.write_text(fragment_text, encoding="utf-8")

# Reuse decoded donor preview bitmaps across page/category rerenders.
donate = APP / "src/main/java/com/multirium/mobile/gui/network/DonateGui.java"
donate_text = donate.read_text(encoding="utf-8")
old_icon = """private android.graphics.Bitmap localIcon(int id){String name=I[id];if(!name.matches("file:[A-Za-z0-9_-]{1,80}\\\\.(png|webp|jpg)"))return null;try{java.io.File base=a.getExternalFilesDir(null);if(base==null)return null;java.io.File f=new java.io.File(new java.io.File(base,"donate_textures"),name.substring(5));if(!f.isFile()||f.length()>2097152)return null;android.graphics.BitmapFactory.Options o=new android.graphics.BitmapFactory.Options();o.inJustDecodeBounds=true;android.graphics.BitmapFactory.decodeFile(f.getPath(),o);if(o.outWidth<1||o.outHeight<1||o.outWidth>2048||o.outHeight>2048)return null;o.inJustDecodeBounds=false;o.inSampleSize=Math.max(1,Math.max(o.outWidth,o.outHeight)/512);return android.graphics.BitmapFactory.decodeFile(f.getPath(),o);}catch(Exception ex){return null;}}"""
new_icon = """private static final android.util.LruCache<String,android.graphics.Bitmap> DONATE_TEXTURE_CACHE = new android.util.LruCache<String,android.graphics.Bitmap>(12 * 1024 * 1024) { @Override protected int sizeOf(String key, android.graphics.Bitmap value) { return value.getAllocationByteCount(); } };
 private android.graphics.Bitmap localIcon(int id){String name=I[id];if(name==null||!name.matches("file:[A-Za-z0-9_-]{1,80}\\\\.(png|webp|jpg)"))return null;try{java.io.File base=a.getExternalFilesDir(null);if(base==null)return null;java.io.File f=new java.io.File(new java.io.File(base,"donate_textures"),name.substring(5));if(!f.isFile()||f.length()>2097152)return null;String key=f.getCanonicalPath()+":"+f.lastModified()+":"+f.length();android.graphics.Bitmap cached=DONATE_TEXTURE_CACHE.get(key);if(cached!=null&&!cached.isRecycled())return cached;android.graphics.BitmapFactory.Options o=new android.graphics.BitmapFactory.Options();o.inJustDecodeBounds=true;android.graphics.BitmapFactory.decodeFile(f.getPath(),o);if(o.outWidth<1||o.outHeight<1||o.outWidth>4096||o.outHeight>4096)return null;int sample=1;while(Math.max(o.outWidth,o.outHeight)/sample>384)sample*=2;o.inJustDecodeBounds=false;o.inSampleSize=sample;o.inPreferredConfig=android.graphics.Bitmap.Config.RGB_565;android.graphics.Bitmap decoded=android.graphics.BitmapFactory.decodeFile(f.getPath(),o);if(decoded!=null)DONATE_TEXTURE_CACHE.put(key,decoded);return decoded;}catch(Exception ex){return null;}}"""
if old_icon not in donate_text:
    raise SystemExit("DonateGui localIcon anchor changed; refusing unsafe texture patch")
donate_text = donate_text.replace(old_icon, new_icon, 1)

# Vehicle entries can be flagged by CAR even when KIND is absent/legacy.
# Route every vehicle to the 3D product preview instead of an empty generic icon.
old_preview = "ImageView im=KIND[id]==1?ModelPreview.product(a,MODEL[id],1,0,false,true):ModelPreview.image(a,MODEL[id],KIND[id],res);if(custom!=null&&KIND[id]!=1)im.setImageBitmap(custom);im.setPadding(dp(KIND[id]==1?4:12),dp(2),dp(KIND[id]==1?4:12),dp(2));"
new_preview = "boolean vehiclePreview=KIND[id]==1||CAR[id]>0;ImageView im=vehiclePreview?ModelPreview.product(a,MODEL[id],1,0,false,true):ModelPreview.image(a,MODEL[id],KIND[id],res);if(custom!=null&&!vehiclePreview)im.setImageBitmap(custom);im.setPadding(dp(vehiclePreview?4:12),dp(2),dp(vehiclePreview?4:12),dp(2));"
if old_preview not in donate_text:
    raise SystemExit("DonateGui vehicle preview anchor changed; refusing unsafe patch")
donate_text = donate_text.replace(old_preview, new_preview, 1)

# Missing optional file: icons must not leave blank/placeholder-less product cards.
# The upstream protocol may reference donate_textures files that are not shipped in
# the cache. Keep a clear branded visual fallback until the matching asset is present.
old_missing_preview = 'else add(card,text(CAT[id]==2?"Модель не сопоставлена":"Нет ресурса превью",11,0xffa3c6d9),-1,0,1);'
new_missing_preview = 'else {TextView fallback=text(CAR[id]>0||CAT[id]==2?"АВТОМОБИЛЬ":"RUSSIA RP",CAR[id]>0||CAT[id]==2?16:18,0xffe6f0ff);fallback.setGravity(Gravity.CENTER);fallback.setBackground(bg(CAR[id]>0||CAT[id]==2?0xff263c55:0xff27334d));add(card,fallback,-1,0,1);}'
if old_missing_preview not in donate_text:
    raise SystemExit("DonateGui missing-preview anchor changed; refusing unsafe fallback patch")
donate_text = donate_text.replace(old_missing_preview, new_missing_preview, 1)
donate.write_text(donate_text, encoding="utf-8")

# Route the native game client to the configured RUSSIA RP server.
# The upstream source contains a stale hard-coded endpoint; launcher selection alone
# cannot override this constructor, so replace the exact endpoint during source prep.
main_cpp = APP / "src/main/cpp/multirium/main.cpp"
main_text = main_cpp.read_text(encoding="utf-8")
old_endpoint = 'pNetGame = new CNetGame(OBFUSCATE("5.182.4.101"), 4745,'
new_endpoint = 'pNetGame = new CNetGame(OBFUSCATE("178.130.53.117"), 1609,'
if old_endpoint not in main_text:
    if new_endpoint not in main_text:
        raise SystemExit("Native server endpoint anchor changed; refusing to build with an unknown endpoint")
else:
    main_text = main_text.replace(old_endpoint, new_endpoint, 1)
    main_cpp.write_text(main_text, encoding="utf-8")

print("RUSSIA RP branding, snowflake, native build, launcher RecyclerView and vehicle donation previews configured.")

# Find the first *valid* skinned-atomic hierarchy for player attachment transforms.
# RpClumpForAllAtomics stops when its callback returns nullptr. The old callback
# returned nullptr even when the first atomic had no skin hierarchy, so later
# skinned atomics were never checked and attached accessories had no bone matrices.
rw_helper = APP / "src/main/cpp/multirium/game/fakerw/RwHelper.cpp"
rw_text = rw_helper.read_text(encoding="utf-8")
old_hierarchy_callback = """RpAtomic* SkinAtomicGetHAnimHierarchCB(RpAtomic* atomic, void* data) {
    *(RpHAnimHierarchy**)(data) = RpSkinAtomicGetHAnimHierarchy(atomic);
    return nullptr;
}"""
new_hierarchy_callback = """RpAtomic* SkinAtomicGetHAnimHierarchCB(RpAtomic* atomic, void* data) {
    if (!atomic || !data) return atomic;
    RpHAnimHierarchy* hierarchy = RpSkinAtomicGetHAnimHierarchy(atomic);
    if (!hierarchy) return atomic; // no skin on this atomic: continue walking the clump
    *(RpHAnimHierarchy**)(data) = hierarchy;
    return nullptr; // stop only after a usable bone hierarchy has been found
}"""
if new_hierarchy_callback not in rw_text:
    if old_hierarchy_callback not in rw_text:
        raise SystemExit("Expected skin hierarchy callback not found; refusing accessory patch")
    rw_text = rw_text.replace(old_hierarchy_callback, new_hierarchy_callback, 1)
    rw_helper.write_text(rw_text, encoding="utf-8")


# RUSSIA RP deferred attachment recovery.
# Keep attachment RPCs even when an accessory's IDE/streaming entry is not ready yet.
# The render tick requests the model and creates the object after it becomes available.
playerped_h = APP / "src/main/cpp/multirium/game/peds/playerped.h"
playerped_cpp = APP / "src/main/cpp/multirium/game/peds/playerped.cpp"
header_text = playerped_h.read_text(encoding="utf-8")
if "dwNextLoadAttemptMs" not in header_text:
    if header_text.count("dwSampBone;") != 1:
        raise SystemExit("Attached-object state anchor changed; refusing deferred accessory patch")
    header_text = header_text.replace(
        "dwSampBone;",
        "dwSampBone;\n    uint32_t dwNextLoadAttemptMs;",
        1,
    )
    playerped_h.write_text(header_text, encoding="utf-8")

ped_text = playerped_cpp.read_text(encoding="utf-8")
attach_start = ped_text.find("void CPlayerPed::AttachObject(")
attach_end = ped_text.find("\nvoid CPlayerPed::SetAttachOffset(", attach_start)
if attach_start < 0 or attach_end < 0 or ped_text.find("void CPlayerPed::AttachObject(", attach_start + 1) >= 0:
    raise SystemExit("AttachObject method boundaries changed; refusing deferred accessory patch")
new_attach = r"""void CPlayerPed::AttachObject(ATTACHED_OBJECT_INFO* pInfo, int iSlot)
{
    if (GetAttachedObject(iSlot)) {
        DeattachObject(iSlot);
    }
    if (!pInfo || iSlot < 0 || iSlot >= 10 ||
        pInfo->dwModelId >= CModelInfo::NUM_MODEL_INFOS) {
        return;
    }

    // Do not drop the server's accessory command if the model has not streamed yet.
    // ProcessAttach will retry registration/loading and create the object later.
    auto& attach = m_aAttachedObject[iSlot] = CAttachedPlayerObject();
    attach.vecRotation = pInfo->vecRotation;
    attach.vecOffset = pInfo->vecOffset;
    attach.dwModelId = pInfo->dwModelId;
    attach.vecScale = pInfo->vecScale;
    attach.dwColor[0] = pInfo->dwColor[0];
    attach.dwColor[1] = pInfo->dwColor[1];
    attach.dwSampBone = pInfo->dwBoneId_MP;
    attach.dwBone = GetInternalBoneIDFromSampID(attach.dwSampBone);
    attach.pObject = nullptr;
    attach.dwNextLoadAttemptMs = 0;
}
"""
ped_text = ped_text[:attach_start] + new_attach + ped_text[attach_end:]
process_start = ped_text.find("void CPlayerPed::ProcessAttach()")
process_end = ped_text.find("\nvoid CPlayerPed::ProcessHeadMatrix()", process_start)
if process_start < 0 or process_end < 0 or ped_text.find("void CPlayerPed::ProcessAttach()", process_start + 1) >= 0:
    raise SystemExit("ProcessAttach method boundaries changed; refusing deferred accessory patch")
new_process = r"""void CPlayerPed::ProcessAttach()
{
    if (!m_pPed) return;
    bool needRender = true;

    if (m_pPed->IsInVehicle() && m_pPed->pVehicle->IsRCVehicleModelID())
        needRender = false;

    m_pPed->UpdateRpHAnim();
    if (m_pPed->IsAdded()) {
        ProcessHeadMatrix();
    }

    for (auto& iter : m_aAttachedObject) {
        auto& attach = iter.second;

        // Accessory RPCs can arrive before their model is registered or streamed.
        // Retry at a bounded interval instead of permanently losing the attachment.
        if (!attach.pObject || !attach.pObject->m_pEntity) {
            const uint32_t now = static_cast<uint32_t>(GetTickCount());
            if (static_cast<int32_t>(now - attach.dwNextLoadAttemptMs) < 0)
                continue;
            attach.dwNextLoadAttemptMs = now + 1000U;

            if (attach.dwModelId >= CModelInfo::NUM_MODEL_INFOS)
                continue;

            CBaseModelInfo* modelInfo = CModelInfo::GetModelInfo(attach.dwModelId);
            if (!modelInfo) {
                Log("[ATTACH] model %u is not registered yet; keeping slot %d pending",
                    attach.dwModelId, iter.first);
                continue;
            }

            auto& streamInfo = CStreaming::GetInfo(attach.dwModelId);
            if (!streamInfo.IsLoaded() || !modelInfo->m_pRwObject) {
                CStreaming::RequestModel(
                    attach.dwModelId,
                    STREAMING_GAME_REQUIRED | STREAMING_KEEP_IN_MEMORY
                );
                CStreaming::LoadAllRequestedModels(false);
                if (!CStreaming::GetInfo(attach.dwModelId).IsLoaded() || !modelInfo->m_pRwObject)
                    continue;
            }

            CVector vecPos = m_pPed->GetPosition();
            CVector vecRot{0.0f, 0.0f, 0.0f};
            CObject* created = new CObject(attach.dwModelId, vecPos, vecRot, 200.0f, 1);
            if (!created || !created->m_pEntity) {
                delete created;
                attach.pObject = nullptr;
                Log("[ATTACH] model %u object creation failed in slot %d; retrying",
                    attach.dwModelId, iter.first);
                continue;
            }

            attach.pObject = created;
            created->m_pEntity->m_bUsesCollision = false;
            Log("[ATTACH] model %u created in slot %d", attach.dwModelId, iter.first);
        }

        CObject* pObject = attach.pObject;
        if (!pObject || !pObject->m_pEntity)
            continue;

        if (!m_pPed->IsAdded() || !m_pPed->m_pRwClump) {
            pObject->m_pEntity->Remove();
            continue;
        }

        auto hierarchy = GetAnimHierarchyFromSkinClump(m_pPed->m_pRwClump);
        if (!hierarchy || !hierarchy->pMatrixArray) {
            pObject->m_pEntity->Remove();
            continue;
        }

        const int iID = RpHAnimIDGetIndex(hierarchy, attach.dwBone);
        if (iID < 0) {
            pObject->m_pEntity->Remove();
            continue;
        }

        pObject->m_pEntity->Remove();
        if (!needRender)
            continue;

        RwMatrix outMat;
        memcpy(&outMat, &hierarchy->pMatrixArray[iID], sizeof(RwMatrix));

        CVector vecOut;
        ProjectMatrix(&vecOut, (CMatrix*)&outMat, &attach.vecOffset);
        outMat.pos = vecOut;

        CVector axis{1.0f, 0.0f, 0.0f};
        if (attach.vecRotation.x != 0.0f)
            RwMatrixRotate(&outMat, &axis, attach.vecRotation.x);

        axis.Set(0.0f, 1.0f, 0.0f);
        if (attach.vecRotation.y != 0.0f)
            RwMatrixRotate(&outMat, &axis, attach.vecRotation.y);

        axis.Set(0.0f, 0.0f, 1.0f);
        if (attach.vecRotation.z != 0.0f)
            RwMatrixRotate(&outMat, &axis, attach.vecRotation.z);

        RwMatrixScale(&outMat, &attach.vecScale);

        constexpr float boundaryLimit = 10000.0f;
        if (!std::isfinite(outMat.pos.x) || !std::isfinite(outMat.pos.y) ||
            !std::isfinite(outMat.pos.z) ||
            std::abs(outMat.pos.x) >= boundaryLimit ||
            std::abs(outMat.pos.y) >= boundaryLimit ||
            std::abs(outMat.pos.z) >= boundaryLimit) {
            pObject->m_pEntity->Remove();
            continue;
        }

        pObject->m_pEntity->SetMatrix((CMatrix&)outMat);
        pObject->m_pEntity->UpdateRW();
        pObject->m_pEntity->UpdateRwFrame();
        pObject->m_pEntity->Add();
    }
}
"""
ped_text = ped_text[:process_start] + new_process + ped_text[process_end:]
if "RUSSIA RP deferred attachment recovery" not in ped_text:
    ped_text = ped_text.replace(
        "void CPlayerPed::AttachObject(",
        "// RUSSIA RP deferred attachment recovery\nvoid CPlayerPed::AttachObject(",
        1,
    )
playerped_cpp.write_text(ped_text, encoding="utf-8")
