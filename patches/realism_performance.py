from pathlib import Path
import math
import wave
from array import array

ROOT = Path(__file__).resolve().parents[1]
APP = Path("client-source/сурсы/app")
MAIN = APP / "src/main"
JAVA = MAIN / "java/com/multirium/mobile"
RES = MAIN / "res"

# Compact photographic winter artwork for the launcher, stored density-neutral.
source_art = ROOT / "assets/russia_winter_scene.webp"
if not source_art.is_file() or source_art.stat().st_size < 10_000:
    raise SystemExit("Photographic launcher artwork is missing or unexpectedly small")
poster_dir = RES / "drawable-nodpi"
poster_dir.mkdir(parents=True, exist_ok=True)
(poster_dir / "russia_winter_scene.webp").write_bytes(source_art.read_bytes())
old_vector = RES / "drawable/russia_winter_scene.xml"
if old_vector.exists():
    old_vector.unlink()

# Adapt snowfall cost to actual device memory and CPU capacity.
snow = JAVA / "launcher/LrSnowfallOverlay.java"
snow_text = snow.read_text(encoding="utf-8")
if "private final int particleCount;" not in snow_text:
    old_fields = """    private static final int COUNT = 58;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final float[] x = new float[COUNT];
    private final float[] y = new float[COUNT];
    private final float[] speed = new float[COUNT];
    private final float[] radius = new float[COUNT];
    private final float[] drift = new float[COUNT];"""
    new_fields = """    private final int particleCount;
    private final long frameDelayMs;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final float[] x;
    private final float[] y;
    private final float[] speed;
    private final float[] radius;
    private final float[] drift;"""
    if old_fields not in snow_text:
        raise SystemExit("Snowfall field declarations changed; refusing a blind performance patch")
    snow_text = snow_text.replace(old_fields, new_fields, 1)
    old_ctor = """        setClickable(false);
        setFocusable(false);
        setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
        for (int i = 0; i < COUNT; i++) {
            speed[i] = 18f + random.nextFloat() * 38f;
            radius[i] = 1.2f + random.nextFloat() * 3.2f;
            drift[i] = 7f + random.nextFloat() * 22f;
        }"""
    new_ctor = """        setClickable(false);
        setFocusable(false);
        setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
        android.app.ActivityManager manager = (android.app.ActivityManager)
            context.getSystemService(Context.ACTIVITY_SERVICE);
        android.app.ActivityManager.MemoryInfo memory = new android.app.ActivityManager.MemoryInfo();
        if (manager != null) manager.getMemoryInfo(memory);
        long totalRam = memory.totalMem;
        int cores = Runtime.getRuntime().availableProcessors();
        boolean entryDevice = (manager != null && manager.isLowRamDevice())
            || totalRam < 3_500L * 1024L * 1024L || cores <= 4;
        boolean fastDevice = totalRam >= 6L * 1024L * 1024L * 1024L && cores >= 8;
        particleCount = entryDevice ? 24 : (fastDevice ? 82 : 50);
        frameDelayMs = entryDevice ? 55L : (fastDevice ? 32L : 42L);
        x = new float[particleCount];
        y = new float[particleCount];
        speed = new float[particleCount];
        radius = new float[particleCount];
        drift = new float[particleCount];
        for (int i = 0; i < particleCount; i++) {
            speed[i] = 18f + random.nextFloat() * 38f;
            radius[i] = 1.1f + random.nextFloat() * 2.6f;
            drift[i] = 5f + random.nextFloat() * 17f;
        }"""
    if old_ctor not in snow_text:
        raise SystemExit("Snowfall constructor changed; refusing a blind performance patch")
    snow_text = snow_text.replace(old_ctor, new_ctor, 1)
    snow_text = snow_text.replace("i < COUNT", "i < particleCount")
    snow_text = snow_text.replace("postInvalidateDelayed(32L)", "postInvalidateDelayed(frameDelayMs)")
    old_draw = """            paint.setColor(0xffeaf6ff);
            paint.setAlpha(75 + (i % 5) * 28);
            canvas.drawCircle(x[i], y[i], radius[i], paint);"""
    new_draw = """            float twinkle = 0.62f + 0.38f * (float) Math.sin(now / 580.0 + i * 1.73);
            int alpha = Math.max(38, Math.min(220, (int) ((78 + (i % 5) * 27) * twinkle)));
            paint.setColor(i % 13 == 0 ? 0xffffe5b3 : 0xffeaf6ff);
            paint.setAlpha(alpha);
            canvas.drawCircle(x[i], y[i], radius[i], paint);
            if (i % 9 == 0) {
                paint.setAlpha(Math.max(18, alpha / 5));
                canvas.drawCircle(x[i], y[i], radius[i] * 2.8f, paint);
            }
            if (i % 17 == 0) {
                paint.setColor(0xfff7fbff);
                paint.setAlpha(alpha / 2);
                paint.setStrokeWidth(Math.max(0.7f, radius[i] * 0.28f));
                float arm = radius[i] * 1.65f;
                canvas.drawLine(x[i] - arm, y[i], x[i] + arm, y[i], paint);
                canvas.drawLine(x[i], y[i] - arm, x[i], y[i] + arm, paint);
            }"""
    if new_draw not in snow_text:
        if snow_text.count(old_draw) != 1:
            raise SystemExit("Snow drawing anchor changed; refusing a blind visual patch")
        snow_text = snow_text.replace(old_draw, new_draw, 1)
    snow.write_text(snow_text, encoding="utf-8")

# Keep the original upbeat New-Year synth arrangement created by winter_polish.py.
# It has a new melody, bright bell lead, sleigh-bell accents, bass and light percussion.
raw = RES / "raw"
raw.mkdir(parents=True, exist_ok=True)
out = raw / "russia_winter_theme.wav"
if not out.is_file() or out.stat().st_size < 500_000:
    raise SystemExit("The New-Year soundtrack was not generated by winter_polish.py")
print("Preserved original upbeat New-Year soundtrack:", out, "(about 57.6 sec)")

