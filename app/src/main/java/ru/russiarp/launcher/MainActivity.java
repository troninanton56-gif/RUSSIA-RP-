package ru.russiarp.launcher;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.TextView;

public class MainActivity extends Activity {
    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }
    private TextView text(String value, int size, int color) {
        TextView t = new TextView(this);
        t.setText(value); t.setTextSize(size); t.setTextColor(color);
        return t;
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setSystemUiVisibility(5894 | 1024 | 512);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(dp(28), dp(24), dp(28), dp(24));
        root.setBackgroundColor(Color.rgb(13, 18, 27));

        TextView brand = text("RUSSIA RP", 34, Color.WHITE);
        brand.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        brand.setGravity(Gravity.CENTER);
        root.addView(brand);

        TextView subtitle = text("МОБИЛЬНЫЙ ИГРОВОЙ ЛАУНЧЕР", 12, Color.rgb(155, 169, 190));
        subtitle.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-1, -2);
        sp.topMargin = dp(8); sp.bottomMargin = dp(32); root.addView(subtitle, sp);

        TextView status = text("Лаунчер установлен. Игровой клиент пока не подключён.", 15, Color.rgb(215, 223, 235));
        status.setGravity(Gravity.CENTER);
        root.addView(status);

        TextView play = text("КЛИЕНТ БУДЕТ ПОДКЛЮЧЁН ПОЗЖЕ", 14, Color.WHITE);
        play.setGravity(Gravity.CENTER);
        play.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        play.setBackgroundColor(Color.rgb(42, 91, 150));
        LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(dp(360), dp(54));
        pp.topMargin = dp(26); root.addView(play, pp);

        TextView footer = text("ЭТАП 1 • БАЗОВЫЙ ЛАУНЧЕР", 11, Color.rgb(120, 136, 158));
        footer.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams fp = new LinearLayout.LayoutParams(-1, -2);
        fp.topMargin = dp(36); root.addView(footer, fp);
        setContentView(root);
    }
}
