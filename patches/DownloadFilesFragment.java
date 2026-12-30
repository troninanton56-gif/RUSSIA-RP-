package com.multirium.mobile.launcher.fragments;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Toast;

import androidx.constraintlayout.widget.ConstraintLayout;
import androidx.fragment.app.Fragment;

import com.multirium.mobile.R;
import com.multirium.mobile.databinding.LauncherDownloadBinding;
import com.liulishuo.filedownloader.BaseDownloadTask;
import com.liulishuo.filedownloader.FileDownloadSampleListener;
import com.liulishuo.filedownloader.FileDownloader;

import java.io.BufferedInputStream;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class DownloadFilesFragment extends Fragment {
    private static final String URL = "https://www.dropbox.com/scl/fi/tzdjzedfmca3se3v079zc/files.zip?rlkey=g2cioj3s153vj394aqpg7blxh&st=f0o3zmrk&dl=1";
    private static final String CACHE_ID = "dropbox-tzdjzedfmca3se3v079zc";
    private static final String CACHE_VERSION_FILE = ".russia-rp-cache.version";
    private static final long REQUIRED_FREE_BYTES = 3_500_000_000L;
    private LauncherDownloadBinding binding;

    @Override public View onCreateView(LayoutInflater inflater, ViewGroup container, Bundle state) {
        binding = LauncherDownloadBinding.inflate(inflater, container, false);
        configureWinterProgressBar();
        FileDownloader.setup(requireContext());
        startDownload();
        return binding.getRoot();
    }

    private void configureWinterProgressBar() {
        if (binding == null) return;

        // RoundCornerProgressBar draws its own rounded track and fill.
        // Use its public color setters instead of ProgressBar.setProgressDrawable(),
        // which this custom view does not implement.
        binding.progressBar.setProgressBackgroundColor(0xff10263f);
        binding.progressBar.setProgressColor(0xffa8e2ff);
        binding.progressBar.setMax(100f);
    }

    private static boolean hasRequiredContent(File root) {
        String[] required = {
            "scache.txt",
            "Textures/archives.dat",
            "Textures/lr_skins.astc_arc",
            "Textures/lr_cars.astc_arc",
            "Textures/lr_accessories.astc_arc",
            "Textures/lr_interiors.astc_arc",
            "Textures/lr_maps.astc_arc",
            "Textures/lr_maps02.astc_arc",
            "Textures/lr_lods.astc_arc",
            "Textures/lr_effects.astc_arc",
            "Textures/lr_gui.astc_arc",
            "Textures/lr_mobile.astc_arc",
            "Textures/lr_vinyls.astc_arc",
            "Textures/lr_island.astc_arc",
            "Textures/lr_radar.astc_arc",
            "audio/CONFIG/SOUNDINF.DAT",
            "anim/anim.img",
            "anim/ped.ifp",
            "data/HANDLING.CFG",
            "data/CARMODS.DAT",
            "data/VEHICLES.IDE",
            "data/outfit.dat",
            "data/ped_models.json",
            "data/vehicleAudioSettings.json"
        };
        for (String relative : required) {
            File file = new File(root, relative);
            if (!file.isFile() || file.length() == 0L) return false;
        }
        return hasCompleteAstcCatalog(root);
    }

    private static long u32le(byte[] b, int offset) {
        return ((long)b[offset] & 0xffL)
            | (((long)b[offset + 1] & 0xffL) << 8)
            | (((long)b[offset + 2] & 0xffL) << 16)
            | (((long)b[offset + 3] & 0xffL) << 24);
    }

    private static int u16le(byte[] b, int offset) {
        return (b[offset] & 0xff) | ((b[offset + 1] & 0xff) << 8);
    }

    // Validate every entry listed by the actual ASTC manifest, not just a
    // hard-coded subset of files. This mirrors AstcArchive::ReadIndex V3.
    private static boolean hasCompleteAstcCatalog(File root) {
        File manifest = new File(new File(root, "Textures"), "archives.dat");
        if (!manifest.isFile() || manifest.length() <= 0L || manifest.length() > 1024L * 1024L) return false;
        String rootPath;
        try { rootPath = root.getCanonicalPath() + File.separator; }
        catch (Exception e) { return false; }
        HashSet<String> seen = new HashSet<>();
        int archiveCount = 0;
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(new FileInputStream(manifest), "UTF-8"))) {
            String line;
            while ((line = reader.readLine()) != null) {
                line = line.trim();
                if (line.isEmpty() || line.startsWith("#") || line.startsWith(";") || line.startsWith("//")) continue;
                if (line.length() > 4096) return false;
                if (line.startsWith("\uFEFF")) line = line.substring(1).trim();
                if (line.length() > 4 && line.regionMatches(true, 0, "IMG", 0, 3)
                        && (line.charAt(3) == ' ' || line.charAt(3) == '\t')) line = line.substring(4).trim();
                if (line.length() >= 2 && line.charAt(0) == '"' && line.charAt(line.length() - 1) == '"')
                    line = line.substring(1, line.length() - 1);
                line = line.replace('\\', '/');
                if (line.isEmpty() || line.startsWith("/") || line.contains(":")) return false;
                String[] parts = line.split("/");
                for (String part : parts) if (part.equals("..") || part.isEmpty()) return false;
                if (!line.toLowerCase(Locale.US).endsWith(".astc_arc")) return false;
                if (!seen.add(line.toLowerCase(Locale.US)) || ++archiveCount > 128) return false;
                File archive = new File(root, line);
                if (!archive.getCanonicalPath().startsWith(rootPath) || !validateAstcArchive(archive)) return false;
            }
        } catch (Exception e) {
            return false;
        }
        return archiveCount > 0;
    }

    private static boolean validateAstcArchive(File archive) {
        if (!archive.isFile() || archive.length() < 16L) return false;
        try (java.io.RandomAccessFile file = new java.io.RandomAccessFile(archive, "r")) {
            byte[] header = new byte[16];
            file.readFully(header);
            byte[] signature = new byte[] {'A','S','T','C','A','R','C',0};
            if (!Arrays.equals(Arrays.copyOfRange(header, 0, 8), signature) || u32le(header, 8) != 3L)
                return false;
            long count = u32le(header, 12);
            long indexEnd = 16L + 52L * count;
            if (count == 0L || count > 1_000_000L || indexEnd > archive.length()) return false;
            ArrayList<long[]> ranges = new ArrayList<>((int)count);
            byte[] row = new byte[52];
            for (int i = 0; i < (int)count; i++) {
                file.readFully(row);
                int nameLength = 0;
                while (nameLength < 32 && row[nameLength] != 0) nameLength++;
                if (nameLength == 0) return false;
                long offset = u32le(row, 32);
                long size = u32le(row, 36);
                int width = u16le(row, 40);
                int height = u16le(row, 42);
                int blockX = row[44] & 0xff;
                int blockY = row[45] & 0xff;
                int mipCount = row[46] & 0xff;
                boolean animated = (row[47] & 1) != 0;
                int frames = u16le(row, 48);
                if (width == 0 || height == 0 || blockX != blockY
                        || (blockX != 8 && blockX != 10 && blockX != 12)
                        || mipCount > 16 || frames == 0 || (!animated && frames != 1)) return false;
                long expected = 0L;
                int levels = animated ? 1 : Math.max(1, mipCount);
                for (int level = 0; level < levels; level++) {
                    long w = Math.max(1, width >> level);
                    long h = Math.max(1, height >> level);
                    long levelBytes = ((w + blockX - 1) / blockX)
                        * ((h + blockY - 1) / blockY) * 16L;
                    expected += levelBytes;
                }
                if (animated) expected = frames * (2L + expected);
                long end = offset + size;
                if (size == 0L || expected != size || offset < indexEnd || end > archive.length()) return false;
                ranges.add(new long[] {offset, end});
            }
            Collections.sort(ranges, (a, b) -> Long.compare(a[0], b[0]));
            for (int i = 1; i < ranges.size(); i++)
                if (ranges.get(i)[0] < ranges.get(i - 1)[1]) return false;
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    public static boolean isValidInstalledCache(File root) {
        if (root == null) return false;
        File marker = new File(root, ".russia-rp-cache.sha256");
        return marker.isFile() && marker.length() > 0L && hasRequiredContent(root);
    }

    private boolean installed(File root) {
        return isValidInstalledCache(root);
    }

    private void configurePiterServer() {
        requireContext().getSharedPreferences("server_prefs", android.content.Context.MODE_PRIVATE)
            .edit()
            .putInt("serverId", 1)
            .putString("serverName", "Питер")
            .putString("ip", "178.130.53.117")
            .putString("port", "1609")
            .apply();
    }

    private void startDownload() {
        configurePiterServer();
        File root = requireContext().getExternalFilesDir(null);
        if (root == null) { fail("Не удалось открыть папку игры"); return; }
        if (installed(root)) {
            checkForCacheUpdate(root);
            return;
        }
        downloadCache(root, null);
    }

    // Check the published cache version before launching. If the version endpoint
    // is temporarily unavailable, keep the already validated local cache usable.
    private void checkForCacheUpdate(File root) {
        if (binding != null) binding.loadingText.setText("Проверяем обновления RUSSIA RP…");
        new Thread(() -> {
            String remoteVersion = fetchRemoteCacheVersion();
            File versionFile = new File(root, CACHE_VERSION_FILE);
            String installedVersion = readSmallText(versionFile);
            if (remoteVersion == null) {
                if (getActivity() != null) getActivity().runOnUiThread(() -> {
                    if (binding != null) binding.loadingText.setText("Сервер обновлений недоступен — запускаем установленный кеш");
                    openGame();
                });
                return;
            }
            if (remoteVersion.equals(installedVersion)) {
                if (getActivity() != null) getActivity().runOnUiThread(() -> {
                    if (binding != null) {
                        binding.loadingText.setText("Клиент и кеш RUSSIA RP обновлены");
                        binding.loadingPercent.setText("100%");
                        binding.progressBar.setProgress(100);
                    }
                    openGame();
                });
                return;
            }
            if (getActivity() != null) getActivity().runOnUiThread(() -> {
                if (binding != null) binding.loadingText.setText("Найдено обновление игровых файлов RUSSIA RP");
                downloadCache(root, remoteVersion);
            });
        }, "russia-rp-cache-version-check").start();
    }

    private static String fetchRemoteCacheVersion() {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection) new URL(URL).openConnection();
            connection.setRequestMethod("HEAD");
            connection.setInstanceFollowRedirects(true);
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(15000);
            connection.setRequestProperty("User-Agent", "RUSSIA-RP-Launcher/1.1");
            int status = connection.getResponseCode();
            if (status < 200 || status >= 400) return null;
            String etag = connection.getHeaderField("ETag");
            long length = connection.getContentLengthLong();
            if (etag == null || etag.trim().isEmpty()) return null;
            return etag.trim() + ":" + length;
        } catch (Exception ignored) {
            return null;
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    private static String readSmallText(File file) {
        if (!file.isFile() || file.length() <= 0L || file.length() > 4096L) return "";
        try (FileInputStream in = new FileInputStream(file)) {
            byte[] data = new byte[(int) file.length()];
            int count = in.read(data);
            return count <= 0 ? "" : new String(data, 0, count, "UTF-8").trim();
        } catch (Exception ignored) {
            return "";
        }
    }

    private void downloadCache(File root, String expectedVersion) {
        if (root.getUsableSpace() < REQUIRED_FREE_BYTES) {
            fail("Нужно минимум 3.5 ГБ свободного места");
            return;
        }
        File zip = new File(root, "russia-rp-files.zip");
        // Keep a partial download so FileDownloader can reuse its saved task state.
        binding.loadingText.setText("Подготовка загрузки кеша RUSSIA RP…");
        FileDownloader.getImpl().create(URL)
            .setPath(zip.getAbsolutePath())
            .setCallbackProgressTimes(100)
            .setMinIntervalUpdateSpeed(100)
            .setListener(new FileDownloadSampleListener() {
                @Override protected void progress(BaseDownloadTask task, int done, int total) {
                    if (binding == null || total <= 0) return;
                    int percent = (int)(done * 100L / total);
                    long left = Math.max(0L, (long)total - done);
                    binding.loadingText.setText(String.format(Locale.US,
                        "Скачано: %s / %s\nОсталось: %s · Скорость: %d КБ/с",
                        size(done), size(total), size(left), task.getSpeed()));
                    binding.loadingText.setTextSize(14);
                    binding.loadingText.setMaxLines(2);
                    binding.loadingPercent.setText(percent + "%");
                    binding.progressBar.setProgress(percent);
                }
                @Override protected void completed(BaseDownloadTask task) {
                    if (binding != null) {
                        binding.loadingText.setText("Проверка архива и установка кеша…");
                        binding.loadingPercent.setText("100%");
                    }
                    installAsync(zip, root, expectedVersion);
                }
                @Override protected void error(BaseDownloadTask task, Throwable error) {
                    fail("Ошибка загрузки кеша: " + (error == null ? "сеть недоступна" : error.getMessage()));
                }
            }).start();
    }

    private void installAsync(File zip, File root, String expectedVersion) {
        new Thread(() -> {
            File staging = new File(root, ".russia-rp-cache.installing");
            File backup = new File(root, ".russia-rp-cache.backup");
            try {
                if (!zip.isFile() || zip.length() == 0L) throw new Exception("Архив кеша пустой или не скачался");
                deleteTree(staging);
                if (!staging.mkdirs() && !staging.isDirectory()) throw new Exception("Не удалось создать папку установки");
                long extracted = 0L;
                byte[] buffer = new byte[64 * 1024];
                try (ZipInputStream in = new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))) {
                    ZipEntry entry;
                    while ((entry = in.getNextEntry()) != null) {
                        String name = entry.getName().replace('\\', '/');
                        if (!name.startsWith("files/")) throw new Exception("Неожиданная структура архива: " + name);
                        String relative = name.substring("files/".length());
                        if (relative.isEmpty()) { in.closeEntry(); continue; }
                        File out = new File(staging, relative);
                        String base = staging.getCanonicalPath() + File.separator;
                        if (!out.getCanonicalPath().startsWith(base)) throw new Exception("Недопустимый путь в архиве");
                        if (entry.isDirectory()) out.mkdirs();
                        else {
                            File parent = out.getParentFile();
                            if (parent != null) parent.mkdirs();
                            try (FileOutputStream stream = new FileOutputStream(out)) {
                                int n;
                                while ((n = in.read(buffer)) != -1) { stream.write(buffer, 0, n); extracted += n; }
                            }
                        }
                        in.closeEntry();
                    }
                }
                // The ZIP wrapper is "files/"; native code expects game folders at storage root.
                // Validate against the real files.zip layout (the archive has no models/ folder).
                if (!hasRequiredContent(staging)) {
                    throw new Exception("Архив кеша неполный: отсутствуют модели, текстуры или игровые настройки");
                }
                deleteTree(backup);
                if (!backup.mkdirs()) throw new Exception("Не удалось создать резервную папку");
                java.util.ArrayList<String> installedNames = new java.util.ArrayList<>();
                File[] staged = staging.listFiles();
                if (staged == null || staged.length == 0) throw new Exception("Архив кеша пустой");
                try {
                    for (File source : staged) {
                        File target = new File(root, source.getName());
                        File old = new File(backup, source.getName());
                        if (target.exists() && !target.renameTo(old)) {
                            throw new Exception("Не удалось сохранить старый файл: " + target.getName());
                        }
                        if (!source.renameTo(target)) {
                            if (old.exists()) old.renameTo(target);
                            throw new Exception("Не удалось установить: " + target.getName());
                        }
                        installedNames.add(source.getName());
                    }
                } catch (Exception installError) {
                    for (int i = installedNames.size() - 1; i >= 0; i--) {
                        String name = installedNames.get(i);
                        deleteTree(new File(root, name));
                        File old = new File(backup, name);
                        if (old.exists()) old.renameTo(new File(root, name));
                    }
                    throw installError;
                }
                File marker = new File(root, ".russia-rp-cache.sha256");
                try (FileOutputStream out = new FileOutputStream(marker)) {
                    out.write(sha256(zip).getBytes("US-ASCII"));
                }
                if (expectedVersion != null && !expectedVersion.isEmpty()) {
                    File versionFile = new File(root, CACHE_VERSION_FILE);
                    try (FileOutputStream out = new FileOutputStream(versionFile)) {
                        out.write(expectedVersion.getBytes("UTF-8"));
                    }
                }
                deleteTree(backup);
                deleteTree(staging);
                zip.delete();
                if (getActivity() != null) getActivity().runOnUiThread(() -> {
                    if (binding != null) {
                        binding.loadingText.setText("Кеш RUSSIA RP установлен");
                        binding.loadingPercent.setText("100%");
                        binding.progressBar.setProgress(100);
                    }
                    configurePiterServer();
                    openGame();
                });
            } catch (Exception e) {
                deleteTree(staging);
                // The download completed but failed archive/installation validation.
                // Discard it so the next attempt cannot mistake the bad ZIP for a complete one.
                if (zip.isFile()) zip.delete();
                if (getActivity() != null) getActivity().runOnUiThread(() -> fail("Не удалось установить кеш: " + e.getMessage()));
            }
        }, "russia-rp-cache-install").start();
    }

    private static String sha256(File file) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (FileInputStream in = new FileInputStream(file)) {
            byte[] buffer = new byte[128 * 1024];
            int n;
            while ((n = in.read(buffer)) != -1) digest.update(buffer, 0, n);
        }
        StringBuilder out = new StringBuilder();
        for (byte b : digest.digest()) out.append(String.format(Locale.US, "%02x", b & 0xff));
        return out.toString();
    }

    private static String size(long bytes) {
        if (bytes >= 1_000_000_000L) return String.format(Locale.US, "%.2f ГБ", bytes / 1_000_000_000.0);
        if (bytes >= 1_000_000L) return String.format(Locale.US, "%.1f МБ", bytes / 1_000_000.0);
        return String.format(Locale.US, "%.0f КБ", bytes / 1000.0);
    }

    private static void deleteTree(File file) {
        if (file == null || !file.exists()) return;
        if (file.isDirectory()) {
            File[] children = file.listFiles();
            if (children != null) for (File child : children) deleteTree(child);
        }
        file.delete();
    }

    private void fail(String message) {
        if (binding != null) binding.loadingText.setText(message);
        if (isAdded()) Toast.makeText(requireContext(), message, Toast.LENGTH_LONG).show();
    }

    private void openGame() {
        if (!isAdded() || getParentFragmentManager().isStateSaved()) return;
        com.multirium.mobile.launcher.Utils.prepareClientSettings(requireContext());
        getParentFragmentManager().beginTransaction()
            .replace(R.id.fragmentContainer, new MainFragment()).commit();
    }

    @Override public void onDestroyView() {
        binding = null;
        super.onDestroyView();
    }
}
