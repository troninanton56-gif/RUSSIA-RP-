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
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class DownloadFilesFragment extends Fragment {
    private static final String URL = "https://www.dropbox.com/scl/fi/tzdjzedfmca3se3v079zc/files.zip?rlkey=g2cioj3s153vj394aqpg7blxh&st=f0o3zmrk&dl=1";
    private static final String CACHE_ID = "dropbox-tzdjzedfmca3se3v079zc";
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
        android.graphics.drawable.GradientDrawable track =
            new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                new int[] { 0xff10263f, 0xff1d4264, 0xff10263f });
        track.setCornerRadius(32f);
        android.graphics.drawable.GradientDrawable fill =
            new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                new int[] { 0xffb9e8ff, 0xfff4fbff, 0xff77bce8 });
        fill.setCornerRadius(32f);
        android.graphics.drawable.ClipDrawable clipped =
            new android.graphics.drawable.ClipDrawable(fill, android.view.Gravity.LEFT,
                android.graphics.drawable.ClipDrawable.HORIZONTAL);
        android.graphics.drawable.LayerDrawable layers =
            new android.graphics.drawable.LayerDrawable(
                new android.graphics.drawable.Drawable[] { track, clipped });
        layers.setId(0, android.R.id.background);
        layers.setId(1, android.R.id.progress);
        binding.progressBar.setProgressDrawable(layers);
        binding.progressBar.setMax(100);
    }

    private boolean hasRequiredContent(File root) {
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
        return true;
    }

    private boolean installed(File root) {
        File marker = new File(root, ".russia-rp-cache.sha256");
        return marker.isFile() && marker.length() > 0L && hasRequiredContent(root);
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
            binding.loadingText.setText("Кеш RUSSIA RP уже установлен");
            binding.loadingPercent.setText("100%");
            binding.progressBar.setProgress(100);
            openGame();
            return;
        }
        if (root.getUsableSpace() < REQUIRED_FREE_BYTES) {
            fail("Нужно минимум 3 ГБ свободного места");
            return;
        }

        File zip = new File(root, "russia-rp-files.zip");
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
                    installAsync(zip, root);
                }
                @Override protected void error(BaseDownloadTask task, Throwable error) {
                    fail("Ошибка загрузки кеша: " + (error == null ? "сеть недоступна" : error.getMessage()));
                }
            }).start();
    }

    private void installAsync(File zip, File root) {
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
                    out.write(CACHE_ID.getBytes("UTF-8"));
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
