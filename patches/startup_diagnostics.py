from pathlib import Path
import re

ROOT = Path("client-source/сурсы/app/src/main/java/com/multirium/mobile")
BOOT = ROOT / "core/BootDiagnostics.java"
APP = ROOT / "App.kt"
SAMP = ROOT / "core/Samp.java"
MAIN = ROOT / "launcher/fragments/MainFragment.java"

# Persist startup markers on both 32-bit and 64-bit Android processes.
boot_source = r'''package com.multirium.mobile.core;

import android.content.Context;
import android.os.Process;
import android.system.Os;
import android.util.Log;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;

public final class BootDiagnostics {
    private static File log;
    private static String architecture = "unknown";
    private BootDiagnostics() {}

    public static synchronized void install(Context suppliedContext) {
        try {
            Context context = suppliedContext.getApplicationContext();
            if (context == null) context = suppliedContext;

            String arch = System.getProperty("os.arch", "unknown");
            architecture = (arch.contains("64") || arch.contains("aarch64"))
                ? "ARM64/64-bit" : "ARM32/32-bit";

            File dir = context.getExternalFilesDir(null);
            if (dir == null || (!dir.exists() && !dir.mkdirs())) dir = context.getFilesDir();
            if (dir == null) return;
            if (!dir.exists() && !dir.mkdirs()) return;

            File candidate = new File(dir, "boot_log.txt");
            if (candidate.isFile() && candidate.length() > 524288L) {
                File old = new File(dir, "boot_log.previous.txt");
                if (old.exists()) old.delete();
                if (!candidate.renameTo(old)) {
                    try (FileOutputStream ignored = new FileOutputStream(candidate, false)) { }
                }
            }
            log = candidate;

            try { Os.setenv("AXIOM_BOOT_LOG", log.getAbsolutePath(), true); }
            catch (Throwable envError) { Log.w("RUSSIA_RP_BOOT", "Cannot set AXIOM_BOOT_LOG", envError); }

            mark("Application start; pid=" + Process.myPid() + "; arch=" + architecture);

            final Thread.UncaughtExceptionHandler oldHandler = Thread.getDefaultUncaughtExceptionHandler();
            Thread.setDefaultUncaughtExceptionHandler((thread, error) -> {
                mark("Java fatal on " + thread.getName() + ": " + Log.getStackTraceString(error));
                if (oldHandler != null) oldHandler.uncaughtException(thread, error);
            });
        } catch (Throwable error) {
            Log.e("RUSSIA_RP_BOOT", "Cannot initialize startup diagnostics", error);
        }
    }

    public static synchronized void mark(String message) {
        try {
            if (log == null) {
                Log.w("RUSSIA_RP_BOOT", "Startup marker before logger installation: " + message);
                return;
            }
            String line = System.currentTimeMillis() + " | [" + architecture + "] " + message + "\n";
            Log.i("RUSSIA_RP_BOOT", message);
            try (FileOutputStream stream = new FileOutputStream(log, true)) {
                stream.write(line.getBytes(StandardCharsets.UTF_8));
                stream.getFD().sync();
            }
        } catch (Throwable error) {
            Log.e("RUSSIA_RP_BOOT", "Cannot save startup marker: " + message, error);
        }
    }

    public static synchronized String readReport(Context suppliedContext) {
        try {
            Context context = suppliedContext.getApplicationContext();
            if (context == null) context = suppliedContext;
            File candidate = log;
            if (candidate == null || !candidate.isFile()) {
                File dir = context.getExternalFilesDir(null);
                candidate = dir == null ? null : new File(dir, "boot_log.txt");
            }
            if (candidate == null || !candidate.isFile()) candidate = new File(context.getFilesDir(), "boot_log.txt");
            if (!candidate.isFile()) return "";
            long length = candidate.length();
            long start = Math.max(0L, length - 32768L);
            try (FileInputStream input = new FileInputStream(candidate);
                 ByteArrayOutputStream output = new ByteArrayOutputStream()) {
                long skipped = 0L;
                while (skipped < start) {
                    long count = input.skip(start - skipped);
                    if (count <= 0) break;
                    skipped += count;
                }
                byte[] buffer = new byte[2048];
                int count;
                while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
                return new String(output.toByteArray(), StandardCharsets.UTF_8);
            }
        } catch (Throwable error) {
            Log.e("RUSSIA_RP_BOOT", "Cannot read startup report", error);
            return "";
        }
    }
}
'''
BOOT.write_text(boot_source, encoding="utf-8")

# Install the logger before launcher/game initialization.
app_source = APP.read_text(encoding="utf-8")
if "BootDiagnostics.install(this)" not in app_source:
    match = re.search(r"override\s+fun\s+onCreate\s*\(\s*\)\s*\{", app_source)
    if not match:
        raise SystemExit("App.kt: Application.onCreate() was not found")
    body_start = match.end()
    super_call = re.search(r"\s*super\.onCreate\s*\(\s*\)", app_source[body_start:])
    if super_call:
        insert_at = body_start + super_call.end()
        app_source = app_source[:insert_at] + "\n        com.multirium.mobile.core.BootDiagnostics.install(this)" + app_source[insert_at:]
    else:
        app_source = app_source[:body_start] + "\n        com.multirium.mobile.core.BootDiagnostics.install(this)" + app_source[body_start:]
APP.write_text(app_source, encoding="utf-8")

# Mark the exact last successful Java stage before a native startup failure.
samp_source = SAMP.read_text(encoding="utf-8")
if 'BootDiagnostics.mark("Samp.onCreate begin")' not in samp_source:
    anchor = '        Log.i(TAG, "**** onCreate");'
    if samp_source.count(anchor) != 1:
        raise SystemExit("Samp.java: onCreate log anchor was not unique")
    samp_source = samp_source.replace(anchor, '        BootDiagnostics.mark("Samp.onCreate begin");\n' + anchor, 1)

init_pattern = re.compile(
    r"try\s*\{\s*initializeSAMP\(\);\s*\}\s*catch\s*\(UnsatisfiedLinkError e5\)\s*\{\s*Log\.e\(TAG, e5\.getMessage\(\)\);\s*\}",
    re.S,
)
if 'BootDiagnostics.mark("initializeSAMP begin")' not in samp_source:
    replacement = '''BootDiagnostics.mark("initializeSAMP begin");
        try {
            initializeSAMP();
            BootDiagnostics.mark("initializeSAMP complete");
        } catch (UnsatisfiedLinkError e5) {
            BootDiagnostics.mark("initializeSAMP UnsatisfiedLinkError: " + e5);
            Log.e(TAG, e5.getMessage());
        }'''
    samp_source, count = init_pattern.subn(replacement, samp_source, count=1)
    if count != 1:
        raise SystemExit("Samp.java: initializeSAMP try/catch block was not found")
SAMP.write_text(samp_source, encoding="utf-8")

# The old dialog depended only on Android's historical-exit API and silently
# disappeared when Android supplied no record. Read our own persistent boot log.
main_source = MAIN.read_text(encoding="utf-8")
start = main_source.find("    private boolean showPreviousNativeCrashDiagnostic() {")
end = main_source.find("    private boolean hasRussiaRpCache() {", start)
if start < 0 or end < 0:
    raise SystemExit("MainFragment.java: diagnostic helper boundaries were not found")

dialog_helper = r'''    private boolean showPreviousNativeCrashDiagnostic() {
        if (!isAdded()) return false;
        try {
            android.content.Context context = requireContext();
            String bootLog = com.multirium.mobile.core.BootDiagnostics.readReport(context);
            if (bootLog == null || bootLog.isEmpty()) return false;

            String[] lines = bootLog.split("\\r?\\n");
            long latestAttempt = 0L;
            for (String line : lines) {
                if (!line.contains("Play pressed; launching Samp")) continue;
                int separator = line.indexOf(" | ");
                if (separator <= 0) continue;
                try {
                    long parsed = Long.parseLong(line.substring(0, separator).trim());
                    if (parsed > latestAttempt) latestAttempt = parsed;
                } catch (NumberFormatException ignored) { }
            }
            if (latestAttempt == 0L) return false;

            android.content.SharedPreferences prefs = context.getSharedPreferences(
                "russia_rp_crash_diagnostics", android.content.Context.MODE_PRIVATE);
            if (latestAttempt <= prefs.getLong("last_shown_play_attempt", 0L)) return false;

            StringBuilder report = new StringBuilder();
            report.append("RUSSIA RP — отчёт последнего запуска\n");
            report.append("Устройство: ").append(android.os.Build.MANUFACTURER)
                .append(" ").append(android.os.Build.MODEL).append("\n");
            report.append("Android: ").append(android.os.Build.VERSION.RELEASE)
                .append(" (API ").append(android.os.Build.VERSION.SDK_INT).append(")\n");
            report.append("Попытка запуска: ").append(new java.text.SimpleDateFormat(
                "dd.MM.yyyy HH:mm:ss", java.util.Locale.getDefault()
            ).format(new java.util.Date(latestAttempt))).append("\n\n");

            if (android.os.Build.VERSION.SDK_INT >= 30) {
                try {
                    android.app.ActivityManager manager = (android.app.ActivityManager)
                        context.getSystemService(android.content.Context.ACTIVITY_SERVICE);
                    java.util.List<android.app.ApplicationExitInfo> exits = manager == null ? null :
                        manager.getHistoricalProcessExitReasons(context.getPackageName(), 0, 12);
                    boolean found = false;
                    if (exits != null) {
                        for (android.app.ApplicationExitInfo info : exits) {
                            if (info == null || info.getTimestamp() < latestAttempt - 10000L) continue;
                            found = true;
                            report.append("Android сообщил о завершении процесса:\n")
                                .append("Причина: ").append(info.getReason())
                                .append(", код: ").append(info.getStatus()).append("\n");
                            if (info.getDescription() != null) report.append(info.getDescription()).append("\n");
                            try (java.io.InputStream input = info.getTraceInputStream()) {
                                if (input != null) {
                                    java.io.ByteArrayOutputStream output = new java.io.ByteArrayOutputStream();
                                    byte[] buffer = new byte[2048];
                                    int count, total = 0;
                                    while ((count = input.read(buffer)) != -1 && total < 8192) {
                                        int accepted = Math.min(count, 8192 - total);
                                        output.write(buffer, 0, accepted);
                                        total += accepted;
                                    }
                                    String trace = output.toString("UTF-8").trim();
                                    if (!trace.isEmpty()) report.append("\nСистемная трассировка:\n").append(trace).append("\n");
                                }
                            } catch (Exception traceError) {
                                report.append("Трассировка Android недоступна.\n");
                            }
                            break;
                        }
                    }
                    if (!found) report.append("Android не предоставил запись о завершении процесса.\n");
                } catch (Exception historyError) {
                    report.append("История завершения Android недоступна: ")
                        .append(historyError.getClass().getSimpleName()).append("\n");
                }
            } else {
                report.append("История завершения Android недоступна на этой версии системы.\n");
            }

            report.append("\nПоследние этапы запуска из boot_log.txt:\n");
            report.append(bootLog);
            final String diagnosticText = report.toString();
            prefs.edit().putLong("last_shown_play_attempt", latestAttempt).apply();

            new android.app.AlertDialog.Builder(context)
                .setTitle("Диагностика вылета игры")
                .setMessage(diagnosticText)
                .setPositiveButton("Копировать отчёт", (dialog, which) -> {
                    android.content.ClipboardManager clipboard = (android.content.ClipboardManager)
                        context.getSystemService(android.content.Context.CLIPBOARD_SERVICE);
                    if (clipboard != null) {
                        clipboard.setPrimaryClip(android.content.ClipData.newPlainText(
                            "RUSSIA RP crash report", diagnosticText));
                        android.widget.Toast.makeText(context, "Отчёт скопирован", android.widget.Toast.LENGTH_LONG).show();
                    }
                })
                .setNegativeButton("Закрыть", null)
                .show();
            return true;
        } catch (Exception error) {
            android.util.Log.e("RUSSIA-RP-DIAG", "Unable to display startup report", error);
            return false;
        }
    }

'''
main_source = main_source[:start] + dialog_helper + main_source[end:]

# Do not block a new Play attempt just because a previous report is displayed.
main_source = main_source.replace("        if (showPreviousNativeCrashDiagnostic()) return;\n", "", 1)

# Ensure the delayed launcher-open diagnostic hook is still present.
on_view_start = main_source.find("public void onViewCreated")
on_view_end = main_source.find("private void installLrPanel", on_view_start)
if on_view_start < 0 or on_view_end < 0:
    raise SystemExit("MainFragment.java: onViewCreated boundaries were not found")
on_view_body = main_source[on_view_start:on_view_end]
if "showPreviousNativeCrashDiagnostic()" not in on_view_body:
    anchor = "        installLrPanel();"
    if anchor not in on_view_body:
        raise SystemExit("MainFragment.java: installLrPanel() hook was not found")
    main_source = main_source.replace(
        anchor,
        anchor + "\n        view.postDelayed(() -> { if (isAdded()) showPreviousNativeCrashDiagnostic(); }, 700L);",
        1,
    )

# Make sure the marker is inside startGame(), immediately before Samp starts.
# The original client may already contain this marker; verify its location rather than
# merely checking for the text somewhere in MainFragment.java.
play_method = "public final void startGame() {"
play_marker = 'com.multirium.mobile.core.BootDiagnostics.mark("Play pressed; launching Samp");'
method_pos = main_source.find(play_method)
if method_pos < 0:
    raise SystemExit("MainFragment.java: startGame() method was not found for diagnostics")
brace_pos = main_source.find("{", method_pos)
if brace_pos < 0:
    raise SystemExit("MainFragment.java: startGame() opening brace was not found")
depth = 1
method_end = brace_pos + 1
while method_end < len(main_source) and depth:
    if main_source[method_end] == "{":
        depth += 1
    elif main_source[method_end] == "}":
        depth -= 1
    method_end += 1
if depth:
    raise SystemExit("MainFragment.java: startGame() method has unbalanced braces")
method_body = main_source[brace_pos + 1:method_end - 1]
if play_marker not in method_body:
    main_source = (
        main_source[:brace_pos + 1]
        + "\n        " + play_marker
        + main_source[brace_pos + 1:]
    )

MAIN.write_text(main_source, encoding="utf-8")
print("Installed ARM32/ARM64 persistent boot logger and launcher crash report.")
