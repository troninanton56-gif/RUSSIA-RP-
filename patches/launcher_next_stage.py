from pathlib import Path

APP = Path("client-source/сурсы/app")
MAIN = APP / "src/main"
JAVA = MAIN / "java/com/multirium/mobile"


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count} in {path}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


# Raise the action buttons without changing their controller-facing IDs.
main_layout = MAIN / "res/layout/lr40_launcher_main.xml"
main_text = main_layout.read_text(encoding="utf-8")
for old, new, label in (
    ('android:id="@+id/lr40_play_bg"\n        android:layout_width="500px" android:layout_height="125px"\n        android:layout_marginLeft="385px" android:layout_marginTop="710px"',
     'android:id="@+id/lr40_play_bg"\n        android:layout_width="500px" android:layout_height="125px"\n        android:layout_marginLeft="385px" android:layout_marginTop="680px"', "Play background"),
    ('android:id="@+id/lr40_play_circle"\n        android:layout_width="74px" android:layout_height="74px"\n        android:layout_marginLeft="415px" android:layout_marginTop="735px"',
     'android:id="@+id/lr40_play_circle"\n        android:layout_width="74px" android:layout_height="74px"\n        android:layout_marginLeft="415px" android:layout_marginTop="705px"', "Play circle"),
    ('android:id="@+id/lr40_play_icon"\n        android:layout_width="64px" android:layout_height="64px"\n        android:layout_marginLeft="420px" android:layout_marginTop="740px"',
     'android:id="@+id/lr40_play_icon"\n        android:layout_width="64px" android:layout_height="64px"\n        android:layout_marginLeft="420px" android:layout_marginTop="710px"', "Play icon"),
    ('android:id="@+id/lr40_play_label"\n        android:layout_width="340px" android:layout_height="118px"\n        android:layout_marginLeft="510px" android:layout_marginTop="713px"',
     'android:id="@+id/lr40_play_label"\n        android:layout_width="340px" android:layout_height="118px"\n        android:layout_marginLeft="510px" android:layout_marginTop="683px"', "Play label"),
):
    if old in main_text:
        main_text = main_text.replace(old, new, 1)
    elif new not in main_text:
        raise SystemExit(f"{label}: expected layout anchor not found")
main_layout.write_text(main_text, encoding="utf-8")

slots_layout = MAIN / "res/layout/lr40_launcher_slots.xml"
slots_text = slots_layout.read_text(encoding="utf-8")
if 'android:layout_marginTop="815px"' in slots_text:
    if slots_text.count('android:layout_marginTop="815px"') != 2:
        raise SystemExit("Character action button anchors changed; refusing a blind move")
    slots_text = slots_text.replace('android:layout_marginTop="815px"', 'android:layout_marginTop="740px"')
slots_text = slots_text.replace('android:text="ПРОДОЛЖИТЬ"', 'android:text="ИГРАТЬ"', 1)
slots_layout.write_text(slots_text, encoding="utf-8")

# Add a pinned, selectable RUSSIA RP server card to the native server chooser.
server_fragment = JAVA / "launcher/fragments/ServerSelectionFragment.kt"
anchor = "        b.serversAllRc.layoutManager = GridLayoutManager(requireContext(), 4)"
pin_code = r"""
        // Locally configured RUSSIA RP server. The game endpoint is also patched
        // in native main.cpp; this card makes the same endpoint visible/selectable.
        run {
            val parent = b.serversAllRc.parent as? android.view.ViewGroup
            if (parent != null && parent.findViewWithTag<android.widget.TextView>("russia-piter-server-pin") == null) {
                val density = resources.displayMetrics.density
                val dp: (Int) -> Int = { value -> (value * density + 0.5f).toInt() }
                val pin = android.widget.TextView(requireContext()).apply {
                    tag = "russia-piter-server-pin"
                    text = "НАШ СЕРВЕР  •  ПИТЕР\n178.130.53.117:1609  ·  НАЖМИТЕ, ЧТОБЫ ВЫБРАТЬ"
                    textSize = 14f
                    setTextColor(0xFFFFF4E6.toInt())
                    typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.BOLD)
                    gravity = android.view.Gravity.CENTER_VERTICAL
                    setPadding(dp(18), 0, dp(18), 0)
                    background = android.graphics.drawable.GradientDrawable().apply {
                        setColor(0xEE10243D.toInt())
                        cornerRadius = dp(16).toFloat()
                        setStroke(dp(1), 0xFF79BCEB.toInt())
                    }
                    setOnClickListener {
                        requireContext().getSharedPreferences("server_prefs", android.content.Context.MODE_PRIVATE)
                            .edit()
                            .putInt("serverId", 1)
                            .putString("serverName", "Питер")
                            .putString("ip", "178.130.53.117")
                            .putString("port", "1609")
                            .apply()
                        text = "✓  ВЫБРАН НАШ СЕРВЕР  •  ПИТЕР\n178.130.53.117:1609"
                        android.widget.Toast.makeText(requireContext(), "Выбран сервер RUSSIA RP — Питер", android.widget.Toast.LENGTH_SHORT).show()
                    }
                }
                when (parent) {
                    is androidx.constraintlayout.widget.ConstraintLayout -> {
                        val lp = androidx.constraintlayout.widget.ConstraintLayout.LayoutParams(0, dp(72))
                        lp.startToStart = androidx.constraintlayout.widget.ConstraintLayout.LayoutParams.PARENT_ID
                        lp.endToEnd = androidx.constraintlayout.widget.ConstraintLayout.LayoutParams.PARENT_ID
                        lp.topToTop = androidx.constraintlayout.widget.ConstraintLayout.LayoutParams.PARENT_ID
                        lp.marginStart = dp(16)
                        lp.marginEnd = dp(16)
                        lp.topMargin = dp(82)
                        parent.addView(pin, lp)
                        val listLp = b.serversAllRc.layoutParams
                        if (listLp is androidx.constraintlayout.widget.ConstraintLayout.LayoutParams) {
                            listLp.topMargin += dp(78)
                            b.serversAllRc.layoutParams = listLp
                        }
                    }
                    is android.widget.FrameLayout -> {
                        val lp = android.widget.FrameLayout.LayoutParams(-1, dp(72), android.view.Gravity.TOP)
                        lp.leftMargin = dp(16)
                        lp.rightMargin = dp(16)
                        lp.topMargin = dp(82)
                        parent.addView(pin, lp)
                        b.serversAllRc.setPadding(
                            b.serversAllRc.paddingLeft,
                            b.serversAllRc.paddingTop + dp(78),
                            b.serversAllRc.paddingRight,
                            b.serversAllRc.paddingBottom
                        )
                    }
                    is android.widget.LinearLayout -> {
                        val index = parent.indexOfChild(b.serversAllRc).coerceAtLeast(0)
                        parent.addView(pin, index, android.widget.LinearLayout.LayoutParams(-1, dp(72)))
                    }
                }
            }
        }
"""
server_text = server_fragment.read_text(encoding="utf-8")
if "russia-piter-server-pin" not in server_text:
    replace_once(server_fragment, anchor, anchor + "\n" + pin_code, "Pinned Piter server card")

# Restyle the existing download screen while preserving its progress callbacks and binding IDs.
download = JAVA / "launcher/fragments/DownloadFilesFragment.java"
download_text = download.read_text(encoding="utf-8")
old_method = """    private void configureWinterProgressBar() {
        if (binding == null) return;

        // RoundCornerProgressBar draws its own rounded track and fill.
        // Use its public color setters instead of ProgressBar.setProgressDrawable(),
        // which this custom view does not implement.
        binding.progressBar.setProgressBackgroundColor(0xff10263f);
        binding.progressBar.setProgressColor(0xffa8e2ff);
        binding.progressBar.setMax(100f);
    }"""
new_method = """    private void configureWinterProgressBar() {
        if (binding == null) return;

        ConstraintLayout root = binding.getRoot();
        root.setBackgroundResource(R.drawable.russia_winter_scene);

        android.widget.ImageView winterBackground = new android.widget.ImageView(requireContext());
        winterBackground.setImageResource(R.drawable.russia_winter_scene);
        winterBackground.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
        root.addView(winterBackground, 0,
            new ConstraintLayout.LayoutParams(-1, -1));

        View shade = new View(requireContext());
        shade.setBackgroundColor(0x99061120);
        root.addView(shade, 1, new ConstraintLayout.LayoutParams(-1, -1));

        com.multirium.mobile.launcher.LrSnowfallOverlay snow =
            new com.multirium.mobile.launcher.LrSnowfallOverlay(requireContext());
        root.addView(snow, 2, new ConstraintLayout.LayoutParams(-1, -1));

        android.widget.TextView title = new android.widget.TextView(requireContext());
        title.setId(View.generateViewId());
        title.setText("RUSSIA RP");
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(32f);
        title.setTypeface(android.graphics.Typeface.create("sans-serif-black", android.graphics.Typeface.BOLD));
        title.setGravity(android.view.Gravity.CENTER);
        ConstraintLayout.LayoutParams titleParams =
            new ConstraintLayout.LayoutParams(0, dp(54));
        titleParams.startToStart = ConstraintLayout.LayoutParams.PARENT_ID;
        titleParams.endToEnd = ConstraintLayout.LayoutParams.PARENT_ID;
        titleParams.topToTop = ConstraintLayout.LayoutParams.PARENT_ID;
        titleParams.topMargin = dp(58);
        root.addView(title, titleParams);

        android.widget.TextView subtitle = new android.widget.TextView(requireContext());
        subtitle.setText("ЗИМНЕЕ ОБНОВЛЕНИЕ  •  ПОДГОТОВКА ФАЙЛОВ");
        subtitle.setTextColor(0xFFD8E9FA);
        subtitle.setTextSize(13f);
        subtitle.setTypeface(android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.BOLD));
        subtitle.setGravity(android.view.Gravity.CENTER);
        ConstraintLayout.LayoutParams subtitleParams =
            new ConstraintLayout.LayoutParams(0, dp(38));
        subtitleParams.startToStart = ConstraintLayout.LayoutParams.PARENT_ID;
        subtitleParams.endToEnd = ConstraintLayout.LayoutParams.PARENT_ID;
        subtitleParams.topToBottom = title.getId();
        subtitleParams.topMargin = dp(2);
        root.addView(subtitle, subtitleParams);

        android.widget.TextView footer = new android.widget.TextView(requireContext());
        footer.setText("ЗАГРУЗКА  •  ПРОВЕРКА  •  УСТАНОВКА");
        footer.setTextColor(0xFFB8D7F2);
        footer.setTextSize(11f);
        footer.setGravity(android.view.Gravity.CENTER);
        ConstraintLayout.LayoutParams footerParams =
            new ConstraintLayout.LayoutParams(0, dp(30));
        footerParams.startToStart = ConstraintLayout.LayoutParams.PARENT_ID;
        footerParams.endToEnd = ConstraintLayout.LayoutParams.PARENT_ID;
        footerParams.bottomToBottom = ConstraintLayout.LayoutParams.PARENT_ID;
        footerParams.bottomMargin = dp(20);
        root.addView(footer, footerParams);

        binding.loadingText.setTextColor(0xFFFFFFFF);
        binding.loadingText.setTextSize(15f);
        binding.loadingText.setGravity(android.view.Gravity.CENTER);
        binding.loadingText.setTypeface(android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL));
        binding.loadingText.setMaxLines(3);
        binding.loadingPercent.setTextColor(0xFFFFB64A);
        binding.loadingPercent.setTextSize(25f);
        binding.loadingPercent.setTypeface(android.graphics.Typeface.create("sans-serif-black", android.graphics.Typeface.BOLD));

        // RoundCornerProgressBar exposes its own public color setters.
        binding.progressBar.setProgressBackgroundColor(0xff10263f);
        binding.progressBar.setProgressColor(0xffa8e2ff);
        binding.progressBar.setMax(100f);
    }

    private int dp(int value) {
        return (int)(value * getResources().getDisplayMetrics().density + 0.5f);
    }"""
if old_method in download_text:
    download_text = download_text.replace(old_method, new_method, 1)
elif new_method not in download_text:
    raise SystemExit("Download screen styling anchor changed; refusing a blind rewrite")
download.write_text(download_text, encoding="utf-8")

print("Character action buttons raised, Piter pinned in server selection, and downloader restyled with winter artwork/snowfall.")
