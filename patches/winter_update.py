from pathlib import Path
import re

APP = Path("client-source/сурсы/app")
MAIN = APP / "src/main"
JAVA = MAIN / "java/com/multirium/mobile"
RES = MAIN / "res"


def replace_once(path: Path, old: str, new: str, label: str, *, must_exist: bool = True) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        if not must_exist and count == 0:
            return
        raise SystemExit(f"{label}: expected exactly one anchor, found {count} in {path}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


# Keep the stable native optimization profile used by build 97.
cmake = APP / "src/main/cpp/CMakeLists.txt"
cmake_text = cmake.read_text(encoding="utf-8")
cmake_text, changed = re.subn(
    r"add_compile_options\(-O[0-3] -fno-omit-frame-pointer\)",
    "add_compile_options(-O2 -fno-omit-frame-pointer)",
    cmake_text,
)
if changed == 0 and "add_compile_options(-O2 -fno-omit-frame-pointer)" not in cmake_text:
    raise SystemExit("Native optimization flag not found; refusing unknown CMake config")
cmake.write_text(cmake_text, encoding="utf-8")

# Replace the generic server signal with the existing R-crown brand emblem.
adapter = JAVA / "launcher/fragments/adapter/ServersAdapter.kt"
old_palette = """        Palette(0xff75672b.toInt(), 0xff63551e.toInt(), 0xffa99a59.toInt(), 0xffffd93a.toInt()),
        Palette(0xff27566a.toInt(), 0xff1e4a5e.toInt(), 0xff39839b.toInt(), 0xff42c7f3.toInt()),
        Palette(0xff38695e.toInt(), 0xff30584e.toInt(), 0xff609b89.toInt(), 0xff7ff5d1.toInt()),
        Palette(0xff425760.toInt(), 0xff354750.toInt(), 0xff668998.toInt(), 0xff90cde7.toInt())"""
new_palette = """        Palette(0xff1b3154.toInt(), 0xff101d35.toInt(), 0xff7ab8ea.toInt(), 0xff72c8f4.toInt()),
        Palette(0xff1b3154.toInt(), 0xff101d35.toInt(), 0xff7ab8ea.toInt(), 0xff72c8f4.toInt()),
        Palette(0xff1b3154.toInt(), 0xff101d35.toInt(), 0xff7ab8ea.toInt(), 0xff72c8f4.toInt()),
        Palette(0xff1b3154.toInt(), 0xff101d35.toInt(), 0xff7ab8ea.toInt(), 0xff72c8f4.toInt())"""
replace_once(adapter, old_palette, new_palette, "Server card winter palette")
replace_once(
    adapter,
    "binding.lr42ServerSignal.setColorFilter(if (available) 0xff21ca68.toInt() else 0xff9a9a9a.toInt())",
    "binding.lr42ServerSignal.clearColorFilter()",
    "Server logo tint removal",
)

server_layout = RES / "layout/launcher_servers_item.xml"
replace_once(
    server_layout,
    '''<ImageView android:id="@+id/lr42_server_signal" android:layout_width="26px" android:layout_height="23px"
        android:layout_marginLeft="20px" android:layout_marginTop="70px" android:layout_gravity="top|left"
        android:src="@drawable/lr42_server_signal" android:scaleType="fitCenter" android:contentDescription="@null" />''',
    '''<ImageView android:id="@+id/lr42_server_signal" android:layout_width="36px" android:layout_height="36px"
        android:layout_marginLeft="12px" android:layout_marginTop="63px" android:layout_gravity="top|left"
        android:src="@drawable/russia_rp_logo" android:scaleType="fitCenter" android:contentDescription="Эмблема RUSSIA RP" />''',
    "Server card R-crown logo",
)

server_card = JAVA / "launcher/LrServerCardLayout.java"
replace_once(
    server_card,
    "private int startColor = 0xff70632a, endColor = 0xff62551e, edgeColor = 0xffa99c61;",
    "private int startColor = 0xff1b3154, endColor = 0xff101d35, edgeColor = 0xff7ab8ea;",
    "Server card default palette",
)

# Disable the old seasonal video without repeatedly opening resource id 0.
media = JAVA / "launcher/LrMediaBackground.java"
replace_once(
    media,
    "if(video==null) startVideo(texture.getSurfaceTexture());",
    "if(video==null && videoRes!=0) startVideo(texture.getSurfaceTexture());",
    "Optional winter video guard",
)
replace_once(
    media,
    "addView(texture,new LayoutParams(-1,-1));",
    "addView(texture,new LayoutParams(-1,-1));\n        addView(new LrSnowfallOverlay(c),new LayoutParams(-1,-1));",
    "Snowfall overlay in media background",
)

# Main launcher: winter poster, no Halloween video, existing launcher soundtrack.
panel = JAVA / "launcher/LrLauncherPanel.java"
replace_once(
    panel,
    "media=new LrMediaBackground(a,R.drawable.lr40_lr_main_poster,R.raw.launcher_main_screen_video,R.raw.liverussia_music_launcher);",
    "media=new LrMediaBackground(a,R.drawable.russia_winter_scene,0,R.raw.liverussia_music_launcher);",
    "Winter main-screen media",
)
replace_once(
    panel,
    """        ((FrameLayout)home).addView(media,0,new LayoutParams(-1,-1));
        addView(home,new LayoutParams(-1,-1));addView(slots,new LayoutParams(-1,-1));addView(account,new LayoutParams(-1,-1));""",
    """        ((FrameLayout)home).addView(media,0,new LayoutParams(-1,-1));
        ((FrameLayout)slots).addView(new LrSnowfallOverlay(a),1,new LayoutParams(-1,-1));
        addView(home,new LayoutParams(-1,-1));addView(slots,new LayoutParams(-1,-1));addView(account,new LayoutParams(-1,-1));""",
    "Snowfall on launcher screens",
)

slots_layout = RES / "layout/lr40_launcher_slots.xml"
replace_once(
    slots_layout,
    "android:src=\"@drawable/lr40_lr_select_bg\"",
    "android:src=\"@drawable/russia_winter_scene\"",
    "Winter character selection background",
)

# Replace the old loading video/poster/music anywhere the launcher references them.
for folder in (JAVA, RES / "layout"):
    for path in folder.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in (".xml", ".kt", ".java"):
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        updated = content
        for old, new in (
            ("R.drawable.lr40_lr_loading_poster", "R.drawable.russia_winter_scene"),
            ("R.drawable.lr40_lr_main_poster", "R.drawable.russia_winter_scene"),
            ("R.raw.game_loading_screen_video", "0"),
            ("R.raw.liverussia_music_loading", "R.raw.liverussia_music_launcher"),
            ("@drawable/lr40_lr_loading_poster", "@drawable/russia_winter_scene"),
            ("@drawable/lr40_lr_main_poster", "@drawable/russia_winter_scene"),
            ("@drawable/lr40_lr_select_bg", "@drawable/russia_winter_scene"),
        ):
            updated = updated.replace(old, new)
        if updated != content:
            path.write_text(updated, encoding="utf-8")

# Original winter city scene, vector-only so it scales cleanly on different phones.
drawable = RES / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
(drawable / "russia_winter_scene.xml").write_text("""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="1920dp"
    android:height="1080dp"
    android:viewportWidth="1920"
    android:viewportHeight="1080">
    <path android:fillColor="#071326" android:pathData="M0,0 H1920 V1080 H0 Z" />
    <path android:fillColor="#0D2447" android:pathData="M0,0 H1920 V610 C1580,520 1440,680 1110,604 C790,530 520,700 0,590 Z" />
    <path android:fillColor="#16345E" android:fillAlpha="0.8" android:pathData="M0,540 C310,440 470,545 700,492 C980,425 1160,550 1390,493 C1610,438 1770,475 1920,430 V1080 H0 Z" />
    <path android:fillColor="#1D426D" android:fillAlpha="0.68" android:pathData="M0,720 C260,655 420,715 640,660 C840,610 1020,680 1200,634 C1480,560 1700,670 1920,600 V1080 H0 Z" />
    <path android:fillColor="#EAF6FF" android:fillAlpha="0.75" android:pathData="M150,180 C390,88 550,148 710,102 C900,48 1080,110 1255,70 C1480,20 1690,84 1920,26 V48 C1680,130 1490,80 1260,132 C1050,182 900,126 715,170 C510,220 360,156 150,230 Z" />
    <path android:fillColor="#FFFFFF" android:fillAlpha="0.92" android:pathData="M1500,150 C1500,96 1544,52 1598,52 C1652,52 1696,96 1696,150 C1696,204 1652,248 1598,248 C1544,248 1500,204 1500,150 Z" />
    <path android:fillColor="#B8D7F2" android:fillAlpha="0.55" android:pathData="M1540,152 C1540,116 1568,88 1604,88 C1640,88 1668,116 1668,152 C1668,188 1640,216 1604,216 C1568,216 1540,188 1540,152 Z" />
    <path android:fillColor="#DDEEFF" android:pathData="M265,425 L265,318 L306,318 L306,260 L348,260 L348,425 Z M284,317 L327,317 L327,425 L284,425 Z" />
    <path android:fillColor="#C7E0F5" android:pathData="M235,318 L285,268 L336,318 Z M294,260 L327,225 L360,260 Z" />
    <path android:fillColor="#E8F4FF" android:pathData="M540,470 L540,300 L608,300 L608,470 Z M528,300 L574,250 L620,300 Z M567,250 L574,222 L581,250 Z" />
    <path android:fillColor="#D8E9FA" android:pathData="M700,480 L700,360 L750,360 L750,480 Z M680,360 L725,322 L770,360 Z M720,322 L725,291 L730,322 Z" />
    <path android:fillColor="#E8F4FF" android:pathData="M880,505 L880,310 L1025,310 L1025,505 Z M860,310 L952,245 L1045,310 Z M938,245 L952,197 L966,245 Z" />
    <path android:fillColor="#C7DFF4" android:pathData="M915,345 H990 V505 H915 Z M950,345 V505" />
    <path android:fillColor="#EAF6FF" android:pathData="M1160,484 L1160,330 L1214,330 L1214,484 Z M1148,330 L1187,284 L1226,330 Z M1180,284 L1187,250 L1194,284 Z" />
    <path android:fillColor="#D6E8F8" android:pathData="M1335,510 L1335,374 L1400,374 L1400,510 Z M1320,374 L1367,330 L1415,374 Z M1360,330 L1367,294 L1374,330 Z" />
    <path android:fillColor="#EAF6FF" android:pathData="M1510,470 L1510,300 L1578,300 L1578,470 Z M1496,300 L1544,250 L1592,300 Z M1535,250 L1544,210 L1553,250 Z" />
    <path android:fillColor="#C6DFF5" android:pathData="M1690,520 L1690,360 L1760,360 L1760,520 Z M1675,360 L1725,310 L1775,360 Z" />
    <path android:fillColor="#E8F4FF" android:pathData="M0,770 C230,720 400,780 610,738 C830,692 1025,770 1220,720 C1470,654 1700,758 1920,694 V1080 H0 Z" />
    <path android:fillColor="#112B4D" android:pathData="M0,770 L90,630 L180,770 Z M40,850 L150,660 L260,850 Z M1630,805 L1745,600 L1860,805 Z M1740,860 L1850,640 L1960,860 Z" />
    <path android:fillColor="#EAF6FF" android:fillAlpha="0.9" android:pathData="M80,686 L90,630 L100,686 L180,770 L0,770 Z M135,738 L150,660 L165,738 L260,850 L40,850 Z M1729,672 L1745,600 L1761,672 L1860,805 L1630,805 Z M1835,714 L1850,640 L1865,714 L1960,860 L1740,860 Z" />
    <path android:fillColor="#D9ECFC" android:pathData="M0,910 C250,850 430,940 660,900 C930,852 1085,930 1320,880 C1560,826 1740,890 1920,838 V1080 H0 Z" />
    <path android:fillColor="#FFFFFF" android:fillAlpha="0.82" android:pathData="M0,944 C280,884 450,982 690,942 C950,900 1110,973 1330,920 C1560,870 1745,930 1920,880 V920 C1720,974 1560,916 1338,968 C1110,1020 947,948 694,990 C450,1030 270,935 0,986 Z" />
    <path android:fillColor="#BBD9F2" android:fillAlpha="0.6" android:pathData="M0,1015 C350,955 470,1038 760,1006 C1040,974 1260,1040 1500,992 C1680,955 1800,982 1920,960 V1080 H0 Z" />
    <path android:fillColor="#FFFFFF" android:fillAlpha="0.8" android:pathData="M112,112 C119,105 126,112 126,119 C126,126 119,133 112,133 C105,133 98,126 98,119 C98,112 105,105 112,112 Z M430,180 C435,175 442,179 442,185 C442,191 435,195 430,190 C425,185 425,185 430,180 Z M780,110 C786,104 794,110 794,117 C794,124 786,130 780,124 C774,118 774,116 780,110 Z M1110,220 C1116,214 1124,220 1124,227 C1124,234 1116,240 1110,234 C1104,228 1104,226 1110,220 Z M1390,88 C1396,82 1404,88 1404,95 C1404,102 1396,108 1390,102 C1384,96 1384,94 1390,88 Z M1800,280 C1806,274 1814,280 1814,287 C1814,294 1806,300 1800,294 C1794,288 1794,286 1800,280 Z" />
</vector>
""", encoding="utf-8")

# Lightweight animated snowfall for launcher and media/loading backgrounds.
snow = JAVA / "launcher/LrSnowfallOverlay.java"
snow.write_text("""package com.multirium.mobile.launcher;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.os.SystemClock;
import android.view.View;
import java.util.Random;

/** Lightweight, touch-transparent snowfall for the RUSSIA RP winter launcher. */
public final class LrSnowfallOverlay extends View {
    private static final int COUNT = 58;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final float[] x = new float[COUNT];
    private final float[] y = new float[COUNT];
    private final float[] speed = new float[COUNT];
    private final float[] radius = new float[COUNT];
    private final float[] drift = new float[COUNT];
    private final Random random = new Random(241224L);
    private long lastFrame;
    private boolean running;

    public LrSnowfallOverlay(Context context) { this(context, null); }
    public LrSnowfallOverlay(Context context, android.util.AttributeSet attrs) {
        super(context, attrs);
        setClickable(false);
        setFocusable(false);
        setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
        for (int i = 0; i < COUNT; i++) {
            speed[i] = 18f + random.nextFloat() * 38f;
            radius[i] = 1.1f + random.nextFloat() * 2.6f;
            drift[i] = 5f + random.nextFloat() * 17f;
        }
    }

    @Override protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        for (int i = 0; i < COUNT; i++) {
            x[i] = random.nextFloat() * Math.max(1, w);
            y[i] = random.nextFloat() * Math.max(1, h);
        }
    }

    @Override protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        running = true;
        lastFrame = 0L;
        postInvalidate();
    }

    @Override protected void onDetachedFromWindow() {
        running = false;
        super.onDetachedFromWindow();
    }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        if (!running || getWidth() <= 0 || getHeight() <= 0) return;
        long now = SystemClock.uptimeMillis();
        float dt = lastFrame == 0L ? 0.016f : Math.min(0.05f, (now - lastFrame) / 1000f);
        lastFrame = now;
        int height = getHeight();
        int width = getWidth();
        for (int i = 0; i < COUNT; i++) {
            y[i] += speed[i] * dt;
            x[i] += (float) Math.sin((now / 1200.0) + i) * drift[i] * dt;
            if (y[i] > height + radius[i]) {
                y[i] = -radius[i];
                x[i] = random.nextFloat() * Math.max(1, width);
            }
            if (x[i] < -4f) x[i] = width + 4f;
            else if (x[i] > width + 4f) x[i] = -4f;
            paint.setColor(0xffeaf6ff);
            paint.setAlpha(75 + (i % 5) * 28);
            canvas.drawCircle(x[i], y[i], radius[i], paint);
        }
        if (isShown()) postInvalidateDelayed(32L);
    }
}
""", encoding="utf-8")

# Startup cache check: fast presence/version validation, without hashing several GB each launch.
verifier = JAVA / "launcher/CacheIntegrityVerifier.java"
verifier.write_text("""package com.multirium.mobile.launcher;

import android.content.Context;
import java.io.File;
import java.io.FileInputStream;
import java.nio.charset.StandardCharsets;

/** Checks the installed RUSSIA RP file set without blocking the launcher UI. */
public final class CacheIntegrityVerifier {
    private static final String CACHE_ID = "dropbox-tzdjzedfmca3se3v079zc";
    private static final String[] REQUIRED = {
        "scache.txt", "Textures/archives.dat", "Textures/lr_skins.astc_arc",
        "Textures/lr_cars.astc_arc", "Textures/lr_accessories.astc_arc",
        "Textures/lr_interiors.astc_arc", "Textures/lr_maps.astc_arc",
        "Textures/lr_maps02.astc_arc", "Textures/lr_lods.astc_arc",
        "Textures/lr_effects.astc_arc", "Textures/lr_gui.astc_arc",
        "Textures/lr_mobile.astc_arc", "Textures/lr_vinyls.astc_arc",
        "Textures/lr_island.astc_arc", "Textures/lr_radar.astc_arc",
        "audio/CONFIG/SOUNDINF.DAT", "anim/anim.img", "anim/ped.ifp",
        "data/HANDLING.CFG", "data/CARMODS.DAT", "data/VEHICLES.IDE",
        "data/outfit.dat", "data/ped_models.json", "data/vehicleAudioSettings.json"
    };

    private CacheIntegrityVerifier() { }

    public static String verify(Context context) {
        if (context == null) return "Не удалось проверить папку игры.";
        File root = context.getExternalFilesDir(null);
        if (root == null || !root.isDirectory()) return "Папка игры недоступна. Проверьте разрешения хранилища.";
        File marker = new File(root, ".russia-rp-cache.sha256");
        if (!marker.isFile()) return "Файлы игры ещё не установлены. Нажмите «Играть», чтобы загрузить их.";
        String markerValue = readMarker(marker);
        if (!CACHE_ID.equals(markerValue)) return "Версия файлов RUSSIA RP не совпадает. Запустите обновление через «Играть».";
        int missing = 0;
        String firstMissing = null;
        for (String relative : REQUIRED) {
            File file = new File(root, relative);
            if (!file.isFile() || file.length() <= 0L) {
                missing++;
                if (firstMissing == null) firstMissing = relative;
            }
        }
        if (missing > 0) {
            return "Проверка завершена: не хватает " + missing + " файлов (например, " + firstMissing + "). Нажмите «Играть», чтобы восстановить кэш.";
        }
        return "Проверка файлов завершена — всё готово к игре.";
    }

    private static String readMarker(File marker) {
        try (FileInputStream in = new FileInputStream(marker)) {
            byte[] data = new byte[128];
            int count = in.read(data);
            return count <= 0 ? "" : new String(data, 0, count, StandardCharsets.UTF_8).trim();
        } catch (Exception ignored) {
            return "";
        }
    }
}
""", encoding="utf-8")

# Run the verification once after the launcher screen is shown, off the UI thread.
activity = JAVA / "launcher/MainActivity.kt"
activity_text = activity.read_text(encoding="utf-8")
if "private var fileCheckStarted" not in activity_text:
    anchor = "    var serversLoadFailed = false\n        private set\n"
    if activity_text.count(anchor) != 1:
        raise SystemExit("MainActivity cache-check field anchor changed")
    activity_text = activity_text.replace(anchor, anchor + "    private var fileCheckStarted = false\n", 1)
old_start = """    private fun startLauncher() {
        replaceWithLauncherMainFragment(MainFragment())
    }"""
new_start = """    private fun startLauncher() {
        replaceWithLauncherMainFragment(MainFragment())
        if (fileCheckStarted) return
        fileCheckStarted = true
        android.widget.Toast.makeText(this, "Проверка файлов RUSSIA RP…", android.widget.Toast.LENGTH_SHORT).show()
        Thread({
            val result = CacheIntegrityVerifier.verify(this)
            runOnUiThread {
                if (!isFinishing && !isDestroyed) {
                    android.widget.Toast.makeText(this, result, android.widget.Toast.LENGTH_LONG).show()
                }
            }
        }, "russia-rp-cache-check").start()
    }"""
if new_start not in activity_text:
    if activity_text.count(old_start) != 1:
        raise SystemExit("MainActivity startLauncher anchor changed")
    activity_text = activity_text.replace(old_start, new_start, 1)
activity.write_text(activity_text, encoding="utf-8")

print("Winter RUSSIA RP theme, crowned server emblem, animated snowfall and startup cache check installed.")


# Foreground hero composition: a premium winter sedan and a standing character.
# Keep these shapes in the same vector scene so every launcher screen shares one artwork.
scene = RES / "drawable/russia_winter_scene.xml"
scene_text = scene.read_text(encoding="utf-8")
hero = """\n    <path android:fillColor="#071321" android:pathData="M1010,900 C1050,846 1110,814 1190,802 L1370,784 C1440,777 1510,808 1555,860 L1640,881 C1670,891 1685,920 1685,950 L1685,979 L990,979 L990,936 C990,920 997,908 1010,900 Z"/>\n    <path android:fillColor="#18395B" android:pathData="M1115,844 L1202,819 L1368,803 C1420,798 1460,817 1498,861 L1115,861 Z"/>\n    <path android:fillColor="#A9D7F5" android:fillAlpha="0.82" android:pathData="M1142,843 L1210,825 L1280,825 L1280,858 L1120,858 Z M1294,825 L1365,813 C1412,810 1440,824 1476,858 L1294,858 Z"/>\n    <path android:fillColor="#0A1728" android:pathData="M1008,923 L1668,923 L1668,954 L1008,954 Z"/>\n    <path android:fillColor="#030A12" android:pathData="M1090,930 C1090,886 1125,851 1168,851 C1211,851 1246,886 1246,930 C1246,973 1211,1008 1168,1008 C1125,1008 1090,973 1090,930 Z M1460,930 C1460,886 1495,851 1538,851 C1581,851 1616,886 1616,930 C1616,973 1581,1008 1538,1008 C1495,1008 1460,973 1460,930 Z"/>\n    <path android:fillColor="#9FC9E8" android:pathData="M1120,930 C1120,903 1142,881 1168,881 C1195,881 1216,903 1216,930 C1216,956 1195,978 1168,978 C1142,978 1120,956 1120,930 Z M1490,930 C1490,903 1512,881 1538,881 C1565,881 1586,903 1586,930 C1586,956 1565,978 1538,978 C1512,978 1490,956 1490,930 Z"/>\n    <path android:fillColor="#DDF2FF" android:pathData="M1008,902 L1064,887 L1085,903 L1074,920 L1005,920 Z M1600,888 L1663,905 L1663,922 L1595,919 Z"/>\n    <path android:fillColor="#EAF6FF" android:fillAlpha="0.72" android:pathData="M1000,982 L1680,982 L1680,990 L1000,990 Z"/>\n    <path android:fillColor="#101D31" android:pathData="M875,725 C875,696 895,675 922,675 C950,675 971,698 971,726 L971,799 L1002,844 L990,872 L955,838 L948,789 L944,900 L916,900 L910,814 L896,900 L868,900 L883,786 L865,846 L840,836 L875,763 Z"/>\n    <path android:fillColor="#D7E9F8" android:pathData="M886,714 C886,688 902,668 925,668 C949,668 965,688 965,714 C965,740 949,759 925,759 C902,759 886,740 886,714 Z"/>\n    <path android:fillColor="#152A43" android:pathData="M881,710 C883,674 904,655 934,660 C957,664 971,685 967,709 L954,697 L940,678 L923,696 L899,703 Z"/>\n    <path android:fillColor="#D8E9F8" android:pathData="M860,900 L955,900 L965,925 L850,925 Z"/>\n    <path android:fillColor="#FFFFFF" android:fillAlpha="0.9" android:pathData="M1040,1010 C1180,990 1400,1000 1630,1015 L1700,1028 L980,1028 Z"/>\n"""
if "M1010,900 C1050,846" not in scene_text:
    if scene_text.count("</vector>") != 1: raise SystemExit("Winter scene vector closing anchor changed")
    scene.write_text(scene_text.replace("</vector>",hero+"</vector>"),encoding="utf-8")

# Replace the rough placeholder poster with a detailed, festive illustrated scene.
# This Android VectorDrawable stays crisp on all screen sizes.
scene = RES / "drawable/russia_winter_scene.xml"
artwork = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="1920dp" android:height="1080dp"
    android:viewportWidth="1920" android:viewportHeight="1080">
    <path android:fillColor="#071528" android:pathData="M0,0 H1920 V1080 H0 Z"/>
    <path android:fillColor="#102D4C" android:fillAlpha="0.9" android:pathData="M0,0 H1920 V430 C1590,350 1330,445 1030,390 C690,325 330,440 0,360 Z"/>
    <path android:fillColor="#1A4166" android:fillAlpha="0.8" android:pathData="M0,250 C270,150 480,235 700,175 C1020,85 1220,220 1460,150 C1670,90 1810,135 1920,85 V540 H0 Z"/>
    <path android:fillColor="#64B6DF" android:fillAlpha="0.28" android:pathData="M-20,280 C210,105 430,150 640,225 C850,300 1055,115 1240,185 C1480,275 1620,112 1940,185 L1940,255 C1640,190 1490,350 1240,255 C1015,165 850,365 620,300 C390,230 195,200 -20,370 Z"/>
    <path android:fillColor="#E6F7FF" android:fillAlpha="0.85" android:pathData="M1470,105 C1535,105 1586,156 1586,220 C1586,284 1535,335 1470,335 C1406,335 1354,284 1354,220 C1354,156 1406,105 1470,105 Z"/>
    <path android:fillColor="#F4FBFF" android:fillAlpha="0.9" android:pathData="M112,92 l7,-18 l7,18 l18,7 l-18,7 l-7,18 l-7,-18 l-18,-7 Z M470,145 l5,-13 l5,13 l13,5 l-13,5 l-5,13 l-5,-13 l-13,-5 Z M895,72 l6,-16 l6,16 l16,6 l-16,6 l-6,16 l-6,-16 l-16,-6 Z M1210,125 l5,-13 l5,13 l13,5 l-13,5 l-5,13 l-5,-13 l-13,-5 Z M1735,85 l7,-18 l7,18 l18,7 l-18,7 l-7,18 l-7,-18 l-18,-7 Z"/>
    <!-- distant snow-lit city -->
    <path android:fillColor="#0A1D32" android:pathData="M0,620 L0,520 L80,520 L80,465 L150,465 L150,550 L205,550 L205,440 L280,440 L280,510 L345,510 L345,390 L405,390 L405,540 L465,540 L465,465 L520,465 L520,560 L580,560 L580,430 L650,430 L650,540 L720,540 L720,490 L790,490 L790,560 L850,560 L850,430 L925,430 L925,555 L1000,555 L1000,490 L1058,490 L1058,570 L1125,570 L1125,445 L1200,445 L1200,565 L1270,565 L1270,500 L1345,500 L1345,570 L1420,570 L1420,460 L1490,460 L1490,570 L1560,570 L1560,485 L1630,485 L1630,575 L1700,575 L1700,445 L1775,445 L1775,560 L1840,560 L1840,500 L1920,500 L1920,680 Z"/>
    <path android:fillColor="#183957" android:pathData="M0,630 L0,570 L105,570 L105,515 L175,515 L175,595 L260,595 L260,485 L315,485 L315,560 L390,560 L390,460 L450,460 L450,590 L530,590 L530,515 L590,515 L590,605 L665,605 L665,505 L735,505 L735,610 L810,610 L810,545 L875,545 L875,610 L950,610 L950,505 L1015,505 L1015,610 L1090,610 L1090,535 L1160,535 L1160,620 L1245,620 L1245,520 L1310,520 L1310,620 L1385,620 L1385,520 L1450,520 L1450,620 L1535,620 L1535,535 L1600,535 L1600,625 L1680,625 L1680,520 L1740,520 L1740,625 L1825,625 L1825,570 L1920,570 L1920,690 Z"/>
    <path android:fillColor="#D8EDFC" android:pathData="M0,520 L0,510 L80,510 L80,465 L150,465 L150,455 L205,455 L205,430 L280,430 L280,420 L345,420 L345,380 L405,380 L405,530 L465,530 L465,455 L520,455 L520,550 L580,550 L580,420 L650,420 L650,530 L720,530 L720,480 L790,480 L790,550 L850,550 L850,420 L925,420 L925,545 L1000,545 L1000,480 L1058,480 L1058,560 L1125,560 L1125,435 L1200,435 L1200,555 L1270,555 L1270,490 L1345,490 L1345,560 L1420,560 L1420,450 L1490,450 L1490,560 L1560,560 L1560,475 L1630,475 L1630,565 L1700,565 L1700,435 L1775,435 L1775,550 L1840,550 L1840,490 L1920,490 L1920,510 L1840,510 L1840,570 L1775,570 L1775,455 L1700,455 L1700,585 L1630,585 L1630,495 L1560,495 L1560,585 L1490,585 L1490,475 L1420,475 L1420,595 L1345,595 L1345,515 L1270,515 L1270,580 L1200,580 L1200,460 L1125,460 L1125,585 L1058,585 L1058,505 L1000,505 L1000,570 L925,570 L925,445 L850,445 L850,575 L790,575 L790,505 L720,505 L720,555 L650,555 L650,445 L580,445 L580,575 L520,575 L520,480 L465,480 L465,555 L405,555 L405,405 L345,405 L345,445 L280,445 L280,455 L205,455 L205,475 L150,475 L150,475 L80,475 L80,530 Z"/>
    <path android:fillColor="#EAF7FF" android:pathData="M30,565 h24 v18 H30 Z M111,548 h26 v16 h-26 Z M230,525 h27 v16 h-27 Z M365,495 h24 v17 h-24 Z M425,545 h20 v16 h-20 Z M550,540 h25 v18 h-25 Z M610,475 h25 v16 h-25 Z M745,545 h22 v16 h-22 Z M875,505 h26 v17 h-26 Z M970,550 h22 v16 h-22 Z M1080,535 h26 v18 h-26 Z M1150,480 h28 v16 h-28 Z M1305,555 h26 v16 h-26 Z M1390,505 h24 v18 h-24 Z M1518,550 h24 v16 h-24 Z M1650,530 h26 v18 h-26 Z M1730,500 h27 v18 h-27 Z M1850,550 h28 v16 h-28 Z"/>
    <path android:fillColor="#061522" android:pathData="M0,700 C210,645 385,690 550,655 C775,607 940,690 1130,644 C1385,585 1580,675 1920,620 V1080 H0 Z"/>
    <path android:fillColor="#0B243C" android:pathData="M0,775 C210,710 410,760 610,715 C845,665 1020,740 1230,690 C1480,630 1695,730 1920,665 V1080 H0 Z"/>
    <!-- festive Christmas tree -->
    <path android:fillColor="#071A29" android:pathData="M1715,260 L1660,380 L1690,380 L1618,500 L1655,500 L1578,625 L1635,625 L1555,755 L1875,755 L1790,625 L1848,625 L1770,500 L1805,500 L1738,380 L1770,380 Z"/>
    <path android:fillColor="#0E674F" android:pathData="M1715,285 L1674,376 L1700,376 L1634,493 L1670,493 L1600,614 L1650,614 L1580,735 L1848,735 L1777,614 L1825,614 L1755,493 L1790,493 L1728,376 L1754,376 Z"/>
    <path android:fillColor="#17836A" android:pathData="M1715,325 L1685,390 L1710,390 L1658,488 L1687,488 L1625,598 L1665,598 L1608,704 L1820,704 L1762,598 L1800,598 L1738,488 L1768,488 L1722,390 L1745,390 Z"/>
    <path android:fillColor="#F8D67A" android:pathData="M1715,238 L1727,264 L1755,267 L1734,286 L1740,314 L1715,300 L1690,314 L1696,286 L1675,267 L1703,264 Z"/>
    <path android:fillColor="#FFE7A0" android:pathData="M1685,424 h10 v10 h-10 Z M1745,453 h10 v10 h-10 Z M1650,520 h10 v10 h-10 Z M1710,552 h10 v10 h-10 Z M1780,585 h10 v10 h-10 Z M1668,626 h10 v10 h-10 Z M1740,650 h10 v10 h-10 Z M1800,690 h10 v10 h-10 Z M1700,700 h10 v10 h-10 Z M1770,390 h10 v10 h-10 Z"/>
    <path android:fillColor="#F5C45A" android:pathData="M1655,445 C1680,470 1735,475 1775,445 M1625,560 C1675,585 1755,600 1810,555 M1592,670 C1660,700 1765,718 1835,665" android:strokeColor="#F5C45A" android:strokeWidth="5" android:fillAlpha="0"/>
    <!-- snow banks -->
    <path android:fillColor="#C9E4F6" android:pathData="M0,850 C240,790 435,870 635,830 C890,780 1060,870 1280,820 C1510,770 1710,845 1920,795 V1080 H0 Z"/>
    <path android:fillColor="#F2FAFF" android:pathData="M0,910 C230,850 420,920 625,885 C860,840 1085,930 1295,875 C1520,820 1730,900 1920,850 V1080 H0 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M0,1010 C250,950 460,1010 680,985 C960,950 1125,1020 1350,970 C1590,925 1770,980 1920,940 V1080 H0 Z"/>
    <!-- sporty winter sedan -->
    <path android:fillColor="#06111D" android:pathData="M880,895 C915,845 990,812 1090,802 L1330,790 C1400,786 1460,823 1505,866 L1585,885 C1625,897 1640,927 1640,964 L1640,986 L840,986 L840,940 C840,920 855,903 880,895 Z"/>
    <path android:fillColor="#17466B" android:pathData="M1005,846 L1090,818 L1320,806 C1375,805 1415,827 1450,863 L1005,863 Z"/>
    <path android:fillColor="#A6DDF7" android:pathData="M1030,844 L1099,825 L1195,820 L1195,856 L1010,856 Z M1210,820 L1320,813 C1368,812 1398,827 1428,856 L1210,856 Z"/>
    <path android:fillColor="#071522" android:pathData="M1202,819 L1210,819 L1210,863 L1202,863 Z M995,870 L1510,870 L1510,902 L995,902 Z"/>
    <path android:fillColor="#DCEEFF" android:pathData="M846,908 L935,891 L956,910 L943,932 L842,932 Z M1510,891 L1606,910 L1610,933 L1518,925 Z"/>
    <path android:fillColor="#050A11" android:pathData="M960,950 C960,906 995,872 1038,872 C1082,872 1117,906 1117,950 C1117,993 1082,1028 1038,1028 C995,1028 960,993 960,950 Z M1400,950 C1400,906 1435,872 1478,872 C1522,872 1557,906 1557,950 C1557,993 1522,1028 1478,1028 C1435,1028 1400,993 1400,950 Z"/>
    <path android:fillColor="#89B5D6" android:pathData="M990,950 C990,924 1012,902 1038,902 C1065,902 1087,924 1087,950 C1087,977 1065,999 1038,999 C1012,999 990,977 990,950 Z M1430,950 C1430,924 1452,902 1478,902 C1505,902 1527,924 1527,950 C1527,977 1505,999 1478,999 C1452,999 1430,977 1430,950 Z"/>
    <path android:fillColor="#D8F3FF" android:pathData="M840,984 L1640,984 L1640,994 L840,994 Z"/>
    <!-- standing winter-clad character -->
    <path android:fillColor="#081726" android:pathData="M700,660 C700,622 726,594 760,594 C794,594 820,622 820,660 L820,715 L850,770 L831,799 L801,760 L794,717 L800,910 L762,910 L754,800 L742,910 L704,910 L724,717 L704,762 L674,748 L700,697 Z"/>
    <path android:fillColor="#D8E9F7" android:pathData="M709,640 C709,608 730,584 760,584 C790,584 811,608 811,640 C811,674 790,696 760,696 C730,696 709,674 709,640 Z"/>
    <path android:fillColor="#102C45" android:pathData="M700,634 C703,591 728,567 765,572 C801,577 819,602 814,640 L793,624 L772,602 L751,624 L715,633 Z"/>
    <path android:fillColor="#D9EAF8" android:pathData="M690,910 L810,910 L828,940 L675,940 Z"/>
    <!-- snow sparkle -->
    <path android:fillColor="#FFFFFF" android:fillAlpha="0.9" android:pathData="M210,715 l5,-15 l5,15 l15,5 l-15,5 l-5,15 l-5,-15 l-15,-5 Z M480,820 l4,-12 l4,12 l12,4 l-12,4 l-4,12 l-4,-12 l-12,-4 Z M1180,720 l5,-15 l5,15 l15,5 l-15,5 l-5,15 l-5,-15 l-15,-5 Z M1840,780 l4,-12 l4,12 l12,4 l-12,4 l-4,12 l-4,-12 l-12,-4 Z"/>
</vector>
"""
scene.write_text(artwork, encoding="utf-8")


# Replace the server-status image itself and strip every tint applied to it.
import re
for folder in (JAVA, RES):
    for path in folder.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in (".xml", ".kt", ".java"):
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        updated = content.replace("@drawable/lr42_server_signal", "@drawable/russia_rp_logo")
        updated = updated.replace("R.drawable.lr42_server_signal", "R.drawable.russia_rp_logo")
        updated = re.sub(
            r'(<ImageView\b(?=[^>]*android:id="@\+id/lr42_server_signal")[^>]*?)\s+android:(?:tint|tintMode|imageTint|imageTintMode)="[^"]+"',
            r'\1',
            updated,
        )
        updated = re.sub(
            r'binding\.lr42ServerSignal\.setColorFilter\([^;]*\);',
            "binding.lr42ServerSignal.clearColorFilter();",
            updated,
        )
        updated = re.sub(
            r'binding\.lr42ServerSignal\.setImageTintList\([^;]*\);',
            "binding.lr42ServerSignal.setImageTintList(null);",
            updated,
        )
        for old_color in (
            "0xffffd93a", "0xFFFFD93A", "#ffffd93a", "#FFD93A",
            "0xff75672b", "0xff63551e", "0xffa99a59",
        ):
            updated = updated.replace(old_color, "0xff72c8f4")
        if updated != content:
            path.write_text(updated, encoding="utf-8")
for obsolete in RES.rglob("lr42_server_signal.*"):
    if obsolete.is_file():
        obsolete.unlink()
print("Festive RUSSIA RP artwork and untinted server logo installed.")

# Use the cinematic, pre-rendered game-scene artwork instead of the old vector poster.
# The same resource ID is retained, so all launcher/loading references keep working.
import base64
winter_art = Path("branding-assets/russia_winter_scene.webp")
if not winter_art.is_file():
    raise SystemExit(f"Winter background asset is missing: {winter_art}")
winter_target = RES / "drawable-nodpi/russia_winter_scene.webp"
winter_target.parent.mkdir(parents=True, exist_ok=True)
winter_target.write_bytes(winter_art.read_bytes())
print(f"Installed cinematic winter background: {winter_target} ({winter_target.stat().st_size} bytes)")

