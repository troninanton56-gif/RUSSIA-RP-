package ru.russiarp.launcher;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/**
 * RUSSIA RP Android launcher UI shell.
 *
 * This screen intentionally does not fake account authentication, server
 * telemetry, character data, or game installation. Those require the
 * production account API and native-client integration.
 */
public class MainActivity extends Activity {
    private static final int BG = Color.rgb(9, 13, 23);
    private static final int PANEL = Color.rgb(19, 25, 39);
    private static final int PANEL_2 = Color.rgb(25, 33, 50);
    private static final int ORANGE = Color.rgb(255, 133, 16);
    private static final int WHITE = Color.rgb(244, 247, 252);
    private static final int MUTED = Color.rgb(157, 170, 190);
    private String selectedServer = "Питер";
    private String selectedCharacter = "Antoxa_Gromov";
    private String currentPage = "Главная";
    private LinearLayout content;
    private LinearLayout nav;
    private TextView serverValue;

    private int dp(float v) {
        return (int)(v * getResources().getDisplayMetrics().density + 0.5f);
    }

    private GradientDrawable shape(int color, int radius, int strokeColor) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radius));
        if (strokeColor != 0) d.setStroke(dp(1), strokeColor);
        return d;
    }

    private TextView label(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER_VERTICAL);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private LinearLayout column() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        return l;
    }

    private LinearLayout row() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.HORIZONTAL);
        l.setGravity(Gravity.CENTER_VERTICAL);
        return l;
    }

    private LinearLayout.LayoutParams lp(int w, int h) {
        return new LinearLayout.LayoutParams(w < 0 ? w : dp(w), h < 0 ? h : dp(h));
    }

    private TextView pill(String value, int color) {
        TextView t = label(value, 12, color, true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(dp(13), dp(7), dp(13), dp(7));
        t.setBackground(shape(PANEL_2, 30, Color.rgb(53, 65, 85)));
        return t;
    }

    private TextView action(String value, boolean primary) {
        TextView t = label(value, 14, WHITE, true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(dp(18), 0, dp(18), 0);
        t.setBackground(shape(primary ? ORANGE : PANEL_2, 12,
                primary ? 0 : Color.rgb(61, 73, 94)));
        t.setElevation(primary ? dp(5) : 0);
        return t;
    }

    private LinearLayout card() {
        LinearLayout c = column();
        c.setPadding(dp(18), dp(16), dp(18), dp(16));
        c.setBackground(shape(PANEL, 16, Color.rgb(42, 53, 73)));
        return c;
    }

    private void addGap(LinearLayout parent, int height) {
        parent.addView(new View(this), lp(1, height));
    }

    private void addLine(LinearLayout parent) {
        View v = new View(this);
        v.setBackgroundColor(Color.rgb(43, 53, 70));
        parent.addView(v, lp(-1, 1));
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
                View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        buildShell();
        showPage("Главная");
    }

    private void buildShell() {
        LinearLayout root = row();
        root.setBackgroundColor(BG);

        LinearLayout sidebar = column();
        sidebar.setPadding(dp(16), dp(18), dp(12), dp(14));
        sidebar.setBackgroundColor(Color.rgb(12, 17, 28));
        root.addView(sidebar, lp(190, -1));

        TextView logo = label("♜  RUSSIA RP", 22, WHITE, true);
        sidebar.addView(logo, lp(-1, 48));
        TextView sub = label("МОБИЛЬНЫЙ ПРОЕКТ", 9, MUTED, true);
        sub.setPadding(dp(3), 0, 0, 0);
        sidebar.addView(sub, lp(-1, 24));
        addGap(sidebar, 24);

        nav = column();
        sidebar.addView(nav, lp(-1, 0));
        LinearLayout.LayoutParams navParams = (LinearLayout.LayoutParams) nav.getLayoutParams();
        navParams.weight = 1;
        nav.setLayoutParams(navParams);

        TextView status = label("●  Лаунчер готов", 11, Color.rgb(83, 207, 123), true);
        sidebar.addView(status, lp(-1, 28));

        LinearLayout main = column();
        main.setPadding(dp(22), dp(16), dp(22), dp(16));
        root.addView(main, new LinearLayout.LayoutParams(0, -1, 1));

        LinearLayout top = row();
        TextView crumb = label("RUSSIA RP   /   ANDROID", 11, MUTED, true);
        top.addView(crumb, new LinearLayout.LayoutParams(0, dp(38), 1));
        TextView profile = pill("●  Antoxa_Gromov  ▾", WHITE);
        profile.setOnClickListener(v -> showPage("Профиль"));
        top.addView(profile, lp(-2, 38));
        main.addView(top, lp(-1, 42));
        addGap(main, 10);

        content = column();
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setClipToPadding(false);
        scroll.addView(content);
        main.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));

        String[] pages = {"Главная", "Профиль", "Настройки", "Новости", "Поддержка"};
        String[] icons = {"⌂", "◉", "⚙", "▤", "◌"};
        for (int i = 0; i < pages.length; i++) {
            final String page = pages[i];
            TextView item = label(icons[i] + "   " + page, 14, MUTED, true);
            item.setPadding(dp(12), 0, dp(8), 0);
            item.setBackground(shape(Color.TRANSPARENT, 10, 0));
            item.setOnClickListener(v -> showPage(page));
            nav.addView(item, lp(-1, 44));
        }
        setContentView(root);
    }

    private void refreshNav() {
        if (nav == null) return;
        String[] pages = {"Главная", "Профиль", "Настройки", "Новости", "Поддержка"};
        String[] icons = {"⌂", "◉", "⚙", "▤", "◌"};
        nav.removeAllViews();
        for (int i = 0; i < pages.length; i++) {
            final String page = pages[i];
            boolean active = page.equals(currentPage);
            TextView item = label(icons[i] + "   " + page, 14,
                    active ? WHITE : MUTED, true);
            item.setPadding(dp(12), 0, dp(8), 0);
            item.setBackground(shape(active ? Color.rgb(55, 37, 23) : Color.TRANSPARENT,
                    10, active ? Color.rgb(126, 74, 30) : 0));
            item.setOnClickListener(v -> showPage(page));
            LinearLayout.LayoutParams p = lp(-1, 44);
            p.bottomMargin = dp(5);
            nav.addView(item, p);
        }
    }

    private void showPage(String page) {
        currentPage = page;
        refreshNav();
        content.removeAllViews();
        if ("Главная".equals(page)) showHome();
        else if ("Профиль".equals(page)) showProfile();
        else if ("Настройки".equals(page)) showSettings();
        else if ("Новости".equals(page)) showNews();
        else showSupport();
    }

    private void showHome() {
        TextView eyebrow = label("ДОБРО ПОЖАЛОВАТЬ В", 11, ORANGE, true);
        content.addView(eyebrow, lp(-1, 24));
        TextView title = label("RUSSIA RP", 38, WHITE, true);
        title.setTypeface(Typeface.create("sans-serif-black", Typeface.BOLD_ITALIC));
        content.addView(title, lp(-1, 48));
        TextView subtitle = label("ТВОЙ ГОРОД. ТВОИ ВОЗМОЖНОСТИ.", 12, MUTED, true);
        content.addView(subtitle, lp(-1, 26));
        addGap(content, 12);

        LinearLayout stats = row();
        stats.addView(statCard("СЕРВЕР", selectedServer, "Выбран"), new LinearLayout.LayoutParams(0, dp(76), 1));
        View gap = new View(this);
        stats.addView(gap, lp(10, 1));
        stats.addView(statCard("ВЕРСИЯ", "Android", "Клиент"), new LinearLayout.LayoutParams(0, dp(76), 1));
        View gap2 = new View(this);
        stats.addView(gap2, lp(10, 1));
        stats.addView(statCard("АККАУНТ", selectedCharacter, "Локальный профиль"), new LinearLayout.LayoutParams(0, dp(76), 1));
        content.addView(stats, lp(-1, 76));
        addGap(content, 16);

        LinearLayout middle = row();
        LinearLayout playCard = card();
        playCard.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{Color.rgb(31, 48, 73), Color.rgb(17, 25, 40)}));
        playCard.addView(label("ГОТОВ К ИГРЕ?", 11, ORANGE, true), lp(-1, 24));
        TextView playTitle = label("Продолжить в городе", 23, WHITE, true);
        playCard.addView(playTitle, lp(-1, 38));
        TextView playDesc = label("Выбери сервер и персонажа, чтобы подготовить запуск.", 12, MUTED, false);
        playCard.addView(playDesc, lp(-1, 42));
        addGap(playCard, 6);
        TextView play = action("▶   ИГРАТЬ", true);
        playCard.addView(play, lp(190, 48));
        play.setOnClickListener(v -> showClientNotice());
        middle.addView(playCard, new LinearLayout.LayoutParams(0, dp(205), 3));

        View spacer = new View(this);
        middle.addView(spacer, lp(12, 1));

        LinearLayout right = card();
        right.addView(label("НОВОСТИ ПРОЕКТА", 15, WHITE, true), lp(-1, 30));
        addGap(right, 8);
        right.addView(label("Зимнее обновление", 17, WHITE, true), lp(-1, 30));
        right.addView(label("Новые события, улучшения интерфейса и новости сервера появятся здесь.", 12, MUTED, false), lp(-1, 66));
        TextView all = label("Все новости  →", 12, ORANGE, true);
        right.addView(all, lp(-1, 28));
        all.setOnClickListener(v -> showPage("Новости"));
        middle.addView(right, new LinearLayout.LayoutParams(0, dp(205), 2));
        content.addView(middle, lp(-1, 205));
        addGap(content, 14);

        LinearLayout bottom = row();
        LinearLayout server = card();
        server.addView(label("ВЫБРАННЫЙ СЕРВЕР", 10, MUTED, true), lp(-1, 22));
        server.addView(label("Питер", 18, WHITE, true), lp(-1, 30));
        server.addView(label("178.130.53.117:1609", 12, MUTED, false), lp(-1, 24));
        TextView choose = action("ВЫБРАТЬ СЕРВЕР  ▾", false);
        server.addView(choose, lp(-1, 42));
        choose.setOnClickListener(v -> chooseServer());
        bottom.addView(server, new LinearLayout.LayoutParams(0, dp(155), 1));

        View g = new View(this);
        bottom.addView(g, lp(12, 1));
        LinearLayout character = card();
        character.addView(label("ПЕРСОНАЖ", 10, MUTED, true), lp(-1, 22));
        character.addView(label(selectedCharacter, 18, WHITE, true), lp(-1, 30));
        character.addView(label("Слот 1  •  Выбран", 12, Color.rgb(93, 207, 133), true), lp(-1, 24));
        TextView select = action("ВЫБРАТЬ ПЕРСОНАЖА", false);
        character.addView(select, lp(-1, 42));
        select.setOnClickListener(v -> showCharacters());
        bottom.addView(character, new LinearLayout.LayoutParams(0, dp(155), 1));
        content.addView(bottom, lp(-1, 155));
        addGap(content, 12);
        content.addView(label("Статус: интерфейс готов • Подключение к аккаунту и игровому клиенту требует серверного API",
                10, MUTED, false), lp(-1, 30));
    }

    private LinearLayout statCard(String title, String value, String note) {
        LinearLayout c = card();
        c.addView(label(title, 9, MUTED, true), lp(-1, 18));
        c.addView(label(value, 16, WHITE, true), lp(-1, 27));
        c.addView(label(note, 10, MUTED, false), lp(-1, 17));
        return c;
    }

    private void showCharacters() {
        content.removeAllViews();
        content.addView(label("ВЫБОР ПЕРСОНАЖА", 12, ORANGE, true), lp(-1, 28));
        content.addView(label("Выбери слот для продолжения", 25, WHITE, true), lp(-1, 42));
        addGap(content, 14);
        LinearLayout slots = row();
        for (int i = 1; i <= 3; i++) {
            final int slot = i;
            LinearLayout c = card();
            c.addView(label(i == 1 ? "●  ВЫБРАН" : "+  СВОБОДНЫЙ СЛОТ", 11,
                    i == 1 ? Color.rgb(93, 207, 133) : MUTED, true), lp(-1, 25));
            c.addView(label(i == 1 ? selectedCharacter : "Создать персонажа", 18, WHITE, true), lp(-1, 42));
            c.addView(label(i == 1 ? "Слот 1" : "Слот " + i, 12, MUTED, false), lp(-1, 24));
            TextView choose = action(i == 1 ? "ВЫБРАН" : "ВЫБРАТЬ", i == 1);
            c.addView(choose, lp(-1, 42));
            choose.setOnClickListener(v -> {
                if (slot == 1) {
                    selectedCharacter = "Antoxa_Gromov";
                    showPage("Главная");
                } else {
                    new AlertDialog.Builder(this).setTitle("Свободный слот")
                            .setMessage("Создание персонажа станет доступно после подключения API аккаунтов.")
                            .setPositiveButton("Понятно", null).show();
                }
            });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, dp(170), 1);
            if (i > 1) p.leftMargin = dp(10);
            slots.addView(c, p);
        }
        content.addView(slots, lp(-1, 170));
        addGap(content, 16);
        TextView back = action("←  НАЗАД", false);
        content.addView(back, lp(150, 44));
        back.setOnClickListener(v -> showPage("Главная"));
    }

    private void showProfile() {
        pageTitle("ПРОФИЛЬ", "Управление игровым аккаунтом");
        LinearLayout c = card();
        c.addView(label("Antoxa_Gromov", 22, WHITE, true), lp(-1, 38));
        c.addView(label("Игровой аккаунт не подключён к API лаунчера.", 13, MUTED, false), lp(-1, 32));
        addGap(c, 8);
        TextView login = action("АВТОРИЗАЦИЯ", true);
        c.addView(login, lp(190, 46));
        login.setOnClickListener(v -> showLogin());
        content.addView(c, lp(-1, 150));
    }

    private void showLogin() {
        content.removeAllViews();
        pageTitle("АВТОРИЗАЦИЯ", "Войдите в свой аккаунт");
        LinearLayout c = card();
        c.addView(label("Логин", 12, MUTED, true), lp(-1, 24));
        EditText username = new EditText(this);
        username.setSingleLine(true);
        username.setTextColor(WHITE);
        username.setHintTextColor(MUTED);
        username.setHint("Имя аккаунта");
        username.setText(selectedCharacter);
        username.setPadding(dp(12), 0, dp(12), 0);
        username.setBackground(shape(PANEL_2, 10, Color.rgb(59, 71, 92)));
        c.addView(username, lp(-1, 48));
        addGap(c, 12);
        c.addView(label("Пароль", 12, MUTED, true), lp(-1, 24));
        EditText password = new EditText(this);
        password.setSingleLine(true);
        password.setTextColor(WHITE);
        password.setHintTextColor(MUTED);
        password.setHint("Введите пароль");
        password.setInputType(129);
        password.setPadding(dp(12), 0, dp(12), 0);
        password.setBackground(shape(PANEL_2, 10, Color.rgb(59, 71, 92)));
        c.addView(password, lp(-1, 48));
        addGap(c, 16);
        TextView signIn = action("ВОЙТИ", true);
        c.addView(signIn, lp(180, 46));
        signIn.setOnClickListener(v -> new AlertDialog.Builder(this)
                .setTitle("Авторизация пока не подключена")
                .setMessage("Форма интерфейса готова, но безопасный вход требует API авторизации проекта. Пароль никуда не отправлялся и не сохранялся.")
                .setPositiveButton("Понятно", null).show());
        content.addView(c, lp(-1, 250));
        addGap(content, 12);
        TextView back = action("←  НАЗАД", false);
        content.addView(back, lp(140, 44));
        back.setOnClickListener(v -> showPage("Профиль"));
    }

    private void showSettings() {
        pageTitle("НАСТРОЙКИ", "Настрой интерфейс лаунчера");
        LinearLayout c = card();
        settingRow(c, "Анимация интерфейса", "Визуальный эффект для экранов");
        addLine(c);
        settingRow(c, "Уведомления", "Новости и сообщения проекта");
        addLine(c);
        settingRow(c, "Качество фона", "Адаптация под производительность устройства");
        content.addView(c, lp(-1, 190));
    }

    private void settingRow(LinearLayout parent, String title, String desc) {
        parent.addView(label(title, 14, WHITE, true), lp(-1, 27));
        parent.addView(label(desc, 11, MUTED, false), lp(-1, 23));
        addGap(parent, 8);
    }

    private void showNews() {
        pageTitle("НОВОСТИ ПРОЕКТА", "Обновления и объявления RUSSIA RP");
        LinearLayout c = card();
        c.addView(pill("ОБНОВЛЕНИЕ", ORANGE), lp(125, 30));
        addGap(c, 10);
        c.addView(label("Зимнее обновление", 21, WHITE, true), lp(-1, 36));
        c.addView(label("Здесь будут отображаться новости проекта. Для реальной ленты потребуется подключить источник новостей или API сайта.", 13, MUTED, false), lp(-1, 70));
        content.addView(c, lp(-1, 170));
    }

    private void showSupport() {
        pageTitle("ПОДДЕРЖКА", "Помощь по лаунчеру и игровому аккаунту");
        LinearLayout c = card();
        c.addView(label("Нужна помощь?", 21, WHITE, true), lp(-1, 36));
        c.addView(label("Подключите официальный сайт или Telegram поддержки в настройках проекта. В этой версии внешние ссылки не выдумываются.", 13, MUTED, false), lp(-1, 72));
        content.addView(c, lp(-1, 145));
    }

    private void pageTitle(String title, String subtitle) {
        content.addView(label(title, 12, ORANGE, true), lp(-1, 26));
        content.addView(label(title, 28, WHITE, true), lp(-1, 42));
        content.addView(label(subtitle, 13, MUTED, false), lp(-1, 30));
        addGap(content, 12);
    }

    private void chooseServer() {
        String[] servers = {"Питер  •  178.130.53.117:1609"};
        new AlertDialog.Builder(this).setTitle("Выбрать сервер")
                .setItems(servers, (dialog, which) -> {
                    selectedServer = "Питер";
                    showPage("Главная");
                }).show();
    }

    private void showClientNotice() {
        new AlertDialog.Builder(this)
                .setTitle("Игровой клиент")
                .setMessage("Экран лаунчера обновлён. Для реального запуска игры необходимо связать кнопку с установленным нативным клиентом и проверить наличие игрового кеша.")
                .setPositiveButton("Понятно", null).show();
    }
}
