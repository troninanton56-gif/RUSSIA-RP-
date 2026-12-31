from pathlib import Path

path = Path("client-source/сурсы/app/src/main/java/com/multirium/mobile/launcher/fragments/MainFragment.java")
source = path.read_text(encoding="utf-8")

anchor = "    private void startGameTimer() {"

crash_helper = r"""    private boolean showPreviousNativeCrashDiagnostic() {
        if (android.os.Build.VERSION.SDK_INT < 30 || !isAdded()) return false;
        try {
            android.content.Context context = requireContext();
            android.app.ActivityManager manager = (android.app.ActivityManager)
                context.getSystemService(android.content.Context.ACTIVITY_SERVICE);
            if (manager == null) return false;

            java.util.List<android.app.ApplicationExitInfo> exits =
                manager.getHistoricalProcessExitReasons(context.getPackageName(), 0, 12);
            if (exits == null || exits.isEmpty()) return false;

            android.content.SharedPreferences prefs =
                context.getSharedPreferences("russia_rp_crash_diagnostics", android.content.Context.MODE_PRIVATE);
            long lastShown = prefs.getLong("last_shown_exit_timestamp", 0L);

            for (android.app.ApplicationExitInfo info : exits) {
                if (info == null) continue;
                int reason = info.getReason();
                long timestamp = info.getTimestamp();
                // Include every recorded termination reason: Android may classify
                // native exits as EXIT_SELF or SIGNALED on some vendor builds.
                if (timestamp <= lastShown ||
                    System.currentTimeMillis() - timestamp > 3L * 24L * 60L * 60L * 1000L) continue;

                String reasonName;
                if (reason == android.app.ApplicationExitInfo.REASON_CRASH_NATIVE) reasonName = "Нативный сбой игрового клиента";
                else if (reason == android.app.ApplicationExitInfo.REASON_CRASH) reasonName = "Сбой Java";
                else if (reason == android.app.ApplicationExitInfo.REASON_ANR) reasonName = "Зависание приложения (ANR)";
                else if (reason == android.app.ApplicationExitInfo.REASON_LOW_MEMORY) reasonName = "Недостаточно памяти";
                else if (reason == android.app.ApplicationExitInfo.REASON_SIGNALED) reasonName = "Процесс завершён системным сигналом";
                else if (reason == android.app.ApplicationExitInfo.REASON_EXIT_SELF) reasonName = "Процесс завершился самостоятельно";
                else if (reason == android.app.ApplicationExitInfo.REASON_USER_REQUESTED) reasonName = "Остановка по запросу пользователя или Android";
                else reasonName = "Завершение процесса (код причины " + reason + ")";

                StringBuilder report = new StringBuilder();
                report.append("RUSSIA RP — диагностика предыдущего вылета\n");
                report.append("Причина: ").append(reasonName).append(" (код ").append(reason).append(")\n");
                report.append("Процесс: ").append(info.getProcessName()).append("\n");
                report.append("Код завершения: ").append(info.getStatus()).append("\n");
                report.append("Память при завершении: PSS=").append(info.getPss())
                    .append(" KB, RSS=").append(info.getRss()).append(" KB\n");
                report.append("Важность процесса: ").append(info.getImportance()).append("\n");
                report.append("Время: ").append(new java.text.SimpleDateFormat(
                    "dd.MM.yyyy HH:mm:ss", java.util.Locale.getDefault()
                ).format(new java.util.Date(timestamp))).append("\n");
                report.append("Android: ").append(android.os.Build.VERSION.RELEASE)
                    .append(" (API ").append(android.os.Build.VERSION.SDK_INT).append(")\n");
                report.append("Устройство: ").append(android.os.Build.MANUFACTURER)
                    .append(" ").append(android.os.Build.MODEL).append("\n");
                if (info.getDescription() != null && !info.getDescription().isEmpty()) {
                    report.append("Описание: ").append(info.getDescription()).append("\n");
                }

                try (java.io.InputStream input = info.getTraceInputStream()) {
                    if (input != null) {
                        java.io.ByteArrayOutputStream output = new java.io.ByteArrayOutputStream();
                        byte[] buffer = new byte[2048];
                        int count;
                        int total = 0;
                        while ((count = input.read(buffer)) != -1 && total < 8192) {
                            int accepted = Math.min(count, 8192 - total);
                            output.write(buffer, 0, accepted);
                            total += accepted;
                        }
                        String trace = output.toString("UTF-8").trim();
                        if (!trace.isEmpty()) {
                            report.append("\nТехническая трассировка:\n");
                            report.append(trace);
                        } else {
                            report.append("\nТрассировка недоступна.");
                        }
                    } else {
                        report.append("\nТрассировка недоступна.");
                    }
                } catch (Exception traceError) {
                    report.append("\nНе удалось прочитать трассировку: ").append(traceError.getClass().getSimpleName());
                }

                final String diagnosticText = report.toString();
                prefs.edit().putLong("last_shown_exit_timestamp", timestamp).apply();
                new android.app.AlertDialog.Builder(context)
                    .setTitle("Диагностика вылета игры")
                    .setMessage(diagnosticText)
                    .setPositiveButton("Копировать", (dialog, which) -> {
                        android.content.ClipboardManager clipboard =
                            (android.content.ClipboardManager) context.getSystemService(android.content.Context.CLIPBOARD_SERVICE);
                        if (clipboard != null) {
                            clipboard.setPrimaryClip(android.content.ClipData.newPlainText("RUSSIA RP crash report", diagnosticText));
                            android.widget.Toast.makeText(context, "Диагностика скопирована", android.widget.Toast.LENGTH_LONG).show();
                        }
                    })
                    .setNegativeButton("Закрыть", null)
                    .show();
                return true;
            }
        } catch (Exception error) {
            android.util.Log.e("RUSSIA-RP-DIAG", "Unable to read previous process exit reason", error);
        }
        return false;
    }

"""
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

if "private boolean showPreviousNativeCrashDiagnostic()" not in source:
    if anchor not in source:
        raise SystemExit("startGameTimer anchor not found for crash diagnostics")
    source = source.replace(anchor, crash_helper + anchor, 1)

if "showPreviousNativeCrashDiagnostic();" not in source:
    if anchor not in source:
        raise SystemExit("startGameTimer anchor not found for crash diagnostics call")
    source = source.replace(anchor, anchor + "\n        if (showPreviousNativeCrashDiagnostic()) return;", 1)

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

// Show the previous process termination report as soon as the launcher opens.
if "showPreviousNativeCrashDiagnostic();" not in source[source.find("public void onViewCreated"):source.find("private void installLrPanel")]:
    on_view_anchor = "        installLrPanel();"
    if on_view_anchor not in source:
        raise SystemExit("MainFragment onViewCreated installLrPanel anchor missing")
    source = source.replace(
        on_view_anchor,
        on_view_anchor + "\n        view.postDelayed(() -> { if (isAdded()) showPreviousNativeCrashDiagnostic(); }, 700L);",
        1,
    )

path.write_text(source, encoding="utf-8")
print("RUSSIA RP cache marker now enables the normal Samp launch flow.")
