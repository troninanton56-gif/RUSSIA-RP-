from pathlib import Path

APP = Path("client-source/сурсы/app")
MAIN = APP / "src/main"
JAVA = MAIN / "java/com/multirium/mobile/launcher"
RES = MAIN / "res"


def write(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value.strip() + "\n", encoding="utf-8")


# The original launcher uses absolute reference-pixel coordinates inside
# LrScaledLayout. Keep every controller-facing view ID intact.
drawables = {
    "russia_launcher_sidebar.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#E90A1220"/>
    <stroke android:width="2px" android:color="#42566E8D"/>
</shape>""",
    "russia_launcher_card.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#D9162236"/>
    <corners android:radius="22px"/>
    <stroke android:width="2px" android:color="#665C7394"/>
</shape>""",
    "russia_launcher_card_active.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#E51A2638"/>
    <corners android:radius="22px"/>
    <stroke android:width="4px" android:color="#FFFF981C"/>
</shape>""",
    "russia_launcher_card_idle.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#D7101A2B"/>
    <corners android:radius="22px"/>
    <stroke android:width="2px" android:color="#995A6D89"/>
</shape>""",
    "russia_launcher_primary.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="0" android:startColor="#FFFF9B18" android:endColor="#FFFF6500"/>
    <corners android:radius="24px"/>
    <stroke android:width="2px" android:color="#FFFFB04A"/>
</shape>""",
    "russia_launcher_server.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="0" android:startColor="#E51B2A40" android:endColor="#E50B1425"/>
    <corners android:radius="20px"/>
    <stroke android:width="2px" android:color="#887E91AA"/>
</shape>""",
    "russia_launcher_circle.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <gradient android:angle="0" android:startColor="#FFFFA326" android:endColor="#FFFF6800"/>
    <stroke android:width="2px" android:color="#FFFFC06B"/>
</shape>""",
    "russia_launcher_number_active.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#FFFF9418"/>
    <stroke android:width="3px" android:color="#FFFFD19A"/>
</shape>""",
    "russia_launcher_number_idle.xml": """<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#E51A2638"/>
    <stroke android:width="2px" android:color="#AA71829B"/>
</shape>""",
}
for name, xml in drawables.items():
    write(RES / "drawable" / name, xml)


main_layout = r"""<?xml version="1.0" encoding="utf-8"?>
<com.multirium.mobile.launcher.LrScaledLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:layoutDirection="ltr"
    android:clipChildren="false"
    android:clipToPadding="false"
    android:clickable="true"
    android:focusableInTouchMode="true"
    android:background="#09111F">

    <!-- Darken the existing photographic winter background without replacing it. -->
    <View android:layout_width="match_parent" android:layout_height="match_parent"
        android:background="#57040A13"/>

    <View android:id="@+id/russia_launcher_sidebar"
        android:layout_width="326px" android:layout_height="match_parent"
        android:layout_marginLeft="0px" android:layout_marginTop="0px"
        android:background="@drawable/russia_launcher_sidebar"/>
    <View android:layout_width="5px" android:layout_height="match_parent"
        android:layout_marginLeft="325px" android:background="#FFFF8C12"/>

    <ImageView android:id="@+id/russia_launcher_logo"
        android:layout_width="65px" android:layout_height="65px"
        android:layout_marginLeft="28px" android:layout_marginTop="29px"
        android:src="@drawable/russia_rp_logo" android:scaleType="fitCenter"
        android:contentDescription="RUSSIA RP"/>
    <TextView android:layout_width="220px" android:layout_height="48px"
        android:layout_marginLeft="104px" android:layout_marginTop="29px"
        android:text="RUSSIA" android:textSize="39px" android:textColor="#FFFFFFFF"
        android:fontFamily="sans-serif-black" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <TextView android:layout_width="220px" android:layout_height="39px"
        android:layout_marginLeft="104px" android:layout_marginTop="68px"
        android:text="RP  •  МОБИЛЬНЫЙ ПРОЕКТ" android:textSize="16px"
        android:textColor="#FFFF951B" android:fontFamily="sans-serif"
        android:textStyle="bold" android:gravity="center_vertical"
        android:includeFontPadding="false"/>
    <View android:layout_width="265px" android:layout_height="2px"
        android:layout_marginLeft="28px" android:layout_marginTop="124px"
        android:background="#446F819B"/>

    <TextView android:id="@+id/russia_nav_home"
        android:layout_width="270px" android:layout_height="63px"
        android:layout_marginLeft="24px" android:layout_marginTop="159px"
        android:background="@drawable/russia_launcher_server"
        android:text="⌂     Главная" android:textSize="25px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical" android:paddingLeft="22px"
        android:includeFontPadding="false"/>
    <TextView android:id="@+id/russia_nav_profile"
        android:layout_width="270px" android:layout_height="63px"
        android:layout_marginLeft="24px" android:layout_marginTop="233px"
        android:text="◉     Профиль" android:textSize="24px"
        android:textColor="#FFE1E7F0" android:textStyle="bold"
        android:gravity="center_vertical" android:paddingLeft="22px"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/russia_nav_settings"
        android:layout_width="270px" android:layout_height="63px"
        android:layout_marginLeft="24px" android:layout_marginTop="307px"
        android:text="⚙     Настройки" android:textSize="24px"
        android:textColor="#FFE1E7F0" android:textStyle="bold"
        android:gravity="center_vertical" android:paddingLeft="22px"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/russia_nav_news"
        android:layout_width="270px" android:layout_height="63px"
        android:layout_marginLeft="24px" android:layout_marginTop="381px"
        android:text="▤     Новости" android:textSize="24px"
        android:textColor="#FFE1E7F0" android:textStyle="bold"
        android:gravity="center_vertical" android:paddingLeft="22px"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/russia_nav_support"
        android:layout_width="270px" android:layout_height="63px"
        android:layout_marginLeft="24px" android:layout_marginTop="455px"
        android:text="◌     Поддержка" android:textSize="24px"
        android:textColor="#FFE1E7F0" android:textStyle="bold"
        android:gravity="center_vertical" android:paddingLeft="22px"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>

    <View android:layout_width="265px" android:layout_height="2px"
        android:layout_marginLeft="28px" android:layout_marginTop="850px"
        android:background="#446F819B"/>
    <TextView android:layout_width="260px" android:layout_height="36px"
        android:layout_marginLeft="32px" android:layout_marginTop="874px"
        android:text="СООБЩЕСТВО RUSSIA RP" android:textSize="16px"
        android:textColor="#FF9EADC1" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <ImageView android:id="@+id/lr40_social_tg"
        android:layout_width="52px" android:layout_height="52px"
        android:layout_marginLeft="30px" android:layout_marginTop="920px"
        android:src="@drawable/lr40_launcher_main_tg_button"
        android:scaleType="fitCenter" android:contentDescription="Telegram"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_social_vk"
        android:layout_width="52px" android:layout_height="52px"
        android:layout_marginLeft="94px" android:layout_marginTop="920px"
        android:src="@drawable/lr40_launcher_main_vk_button"
        android:scaleType="fitCenter" android:contentDescription="ВКонтакте"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_social_yt"
        android:layout_width="52px" android:layout_height="52px"
        android:layout_marginLeft="158px" android:layout_marginTop="920px"
        android:src="@drawable/lr40_launcher_main_yt_button"
        android:scaleType="fitCenter" android:contentDescription="YouTube"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_social_ds"
        android:layout_width="52px" android:layout_height="52px"
        android:layout_marginLeft="222px" android:layout_marginTop="920px"
        android:src="@drawable/lr40_launcher_main_ds_button"
        android:scaleType="fitCenter" android:contentDescription="Discord"
        android:clickable="true" android:focusable="true"/>
    <TextView android:layout_width="250px" android:layout_height="30px"
        android:layout_marginLeft="31px" android:layout_marginTop="994px"
        android:text="●  ЛАУНЧЕР ГОТОВ" android:textSize="16px"
        android:textColor="#FF74D28C" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>

    <TextView android:layout_width="920px" android:layout_height="42px"
        android:layout_marginLeft="385px" android:layout_marginTop="197px"
        android:text="ТВОЙ ГОРОД. ТВОИ ВОЗМОЖНОСТИ."
        android:textSize="25px" android:textColor="#FFE9EEF7"
        android:fontFamily="sans-serif" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <TextView android:layout_width="910px" android:layout_height="100px"
        android:layout_marginLeft="376px" android:layout_marginTop="240px"
        android:text="RUSSIA" android:textSize="91px"
        android:textColor="#FFFFFFFF" android:fontFamily="sans-serif-black"
        android:textStyle="bold" android:gravity="center_vertical"
        android:includeFontPadding="false"/>
    <TextView android:layout_width="190px" android:layout_height="100px"
        android:layout_marginLeft="720px" android:layout_marginTop="240px"
        android:text="RP" android:textSize="91px"
        android:textColor="#FFFF8C12" android:fontFamily="sans-serif-black"
        android:textStyle="bold" android:gravity="center_vertical"
        android:includeFontPadding="false"/>
    <View android:layout_width="600px" android:layout_height="5px"
        android:layout_marginLeft="385px" android:layout_marginTop="358px"
        android:background="#FFFF8912"/>

    <View android:layout_width="240px" android:layout_height="105px"
        android:layout_marginLeft="385px" android:layout_marginTop="408px"
        android:background="@drawable/russia_launcher_card"/>
    <TextView android:layout_width="205px" android:layout_height="28px"
        android:layout_marginLeft="404px" android:layout_marginTop="423px"
        android:text="ВАШ СЕРВЕР" android:textSize="16px"
        android:textColor="#FF9BAAC0" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <TextView android:layout_width="205px" android:layout_height="42px"
        android:layout_marginLeft="404px" android:layout_marginTop="458px"
        android:text="ПИТЕР" android:textSize="30px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>

    <View android:layout_width="240px" android:layout_height="105px"
        android:layout_marginLeft="645px" android:layout_marginTop="408px"
        android:background="@drawable/russia_launcher_card"/>
    <TextView android:layout_width="205px" android:layout_height="28px"
        android:layout_marginLeft="664px" android:layout_marginTop="423px"
        android:text="ПЛАТФОРМА" android:textSize="16px"
        android:textColor="#FF9BAAC0" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <TextView android:layout_width="205px" android:layout_height="42px"
        android:layout_marginLeft="664px" android:layout_marginTop="458px"
        android:text="ANDROID" android:textSize="30px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>

    <View android:layout_width="240px" android:layout_height="105px"
        android:layout_marginLeft="905px" android:layout_marginTop="408px"
        android:background="@drawable/russia_launcher_card"/>
    <TextView android:layout_width="205px" android:layout_height="28px"
        android:layout_marginLeft="924px" android:layout_marginTop="423px"
        android:text="ПЕРСОНАЖИ" android:textSize="16px"
        android:textColor="#FF9BAAC0" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <TextView android:layout_width="205px" android:layout_height="42px"
        android:layout_marginLeft="924px" android:layout_marginTop="458px"
        android:text="3 СЛОТА" android:textSize="30px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>

    <View android:id="@+id/lr40_server_panel"
        android:layout_width="500px" android:layout_height="116px"
        android:layout_marginLeft="385px" android:layout_marginTop="555px"
        android:background="@drawable/russia_launcher_server"
        android:clickable="true" android:focusable="true"/>
    <!-- Controller compatibility target: keep the original server-logo view ID. -->
    <View android:id="@+id/lr40_server_logo"
        android:layout_width="1px" android:layout_height="1px"
        android:layout_marginLeft="385px" android:layout_marginTop="555px"
        android:background="@android:color/transparent"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_server_caption"
        android:layout_width="280px" android:layout_height="30px"
        android:layout_marginLeft="410px" android:layout_marginTop="569px"
        android:text="ВЫБРАННЫЙ СЕРВЕР" android:textSize="17px"
        android:textColor="#FFB5C0D0" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_server_name"
        android:layout_width="330px" android:layout_height="47px"
        android:layout_marginLeft="410px" android:layout_marginTop="608px"
        android:text="ПИТЕР" android:textSize="33px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"
        android:singleLine="true" android:ellipsize="end"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_server_change"
        android:layout_width="130px" android:layout_height="58px"
        android:layout_marginLeft="735px" android:layout_marginTop="585px"
        android:text="СМЕНИТЬ ›" android:textSize="19px"
        android:textColor="#FFFFA12C" android:textStyle="bold"
        android:gravity="center" android:includeFontPadding="false"
        android:clickable="true" android:focusable="true"/>

    <View android:id="@+id/lr40_play_bg"
        android:layout_width="500px" android:layout_height="125px"
        android:layout_marginLeft="385px" android:layout_marginTop="710px"
        android:background="@drawable/russia_launcher_primary"
        android:clickable="true" android:focusable="true"/>
    <View android:id="@+id/lr40_play_circle"
        android:layout_width="74px" android:layout_height="74px"
        android:layout_marginLeft="415px" android:layout_marginTop="735px"
        android:background="@drawable/russia_launcher_circle"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_play_icon"
        android:layout_width="64px" android:layout_height="64px"
        android:layout_marginLeft="420px" android:layout_marginTop="740px"
        android:src="@drawable/lr40_launcher_main_play_button_icon"
        android:scaleType="fitCenter" android:contentDescription="Играть"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_play_label"
        android:layout_width="340px" android:layout_height="118px"
        android:layout_marginLeft="510px" android:layout_marginTop="713px"
        android:text="ИГРАТЬ" android:textSize="59px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:fontFamily="sans-serif-black" android:gravity="center"
        android:includeFontPadding="false" android:singleLine="true"
        android:clickable="true" android:focusable="true"/>

    <View android:layout_width="550px" android:layout_height="440px"
        android:layout_marginLeft="1300px" android:layout_marginTop="365px"
        android:background="@drawable/russia_launcher_card"/>
    <TextView android:layout_width="500px" android:layout_height="56px"
        android:layout_marginLeft="1330px" android:layout_marginTop="389px"
        android:text="▸   НОВОСТИ ПРОЕКТА" android:textSize="25px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <View android:layout_width="490px" android:layout_height="3px"
        android:layout_marginLeft="1330px" android:layout_marginTop="450px"
        android:background="#66A3B4CC"/>
    <TextView android:layout_width="490px" android:layout_height="56px"
        android:layout_marginLeft="1330px" android:layout_marginTop="478px"
        android:text="ОБНОВЛЕНИЯ RUSSIA RP" android:textSize="24px"
        android:textColor="#FFFFA12C" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <TextView android:layout_width="490px" android:layout_height="125px"
        android:layout_marginLeft="1330px" android:layout_marginTop="545px"
        android:text="Следите за новостями сервера, событиями и обновлениями в официальных сообществах проекта."
        android:textSize="21px" android:textColor="#FFE0E7F1"
        android:gravity="top|left" android:lineSpacingExtra="7px"
        android:includeFontPadding="false"/>
    <TextView android:layout_width="490px" android:layout_height="53px"
        android:layout_marginLeft="1330px" android:layout_marginTop="714px"
        android:text="Новости и поддержка  →" android:textSize="20px"
        android:textColor="#FFFFA12C" android:textStyle="bold"
        android:gravity="center_vertical" android:includeFontPadding="false"/>

    <!-- Existing profile action and dynamic nickname are retained for the controller. -->
    <View android:id="@+id/lr40_user_bg"
        android:layout_width="345px" android:layout_height="76px"
        android:layout_marginLeft="1515px" android:layout_marginTop="39px"
        android:background="@drawable/russia_launcher_server"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_user_icon"
        android:layout_width="52px" android:layout_height="52px"
        android:layout_marginLeft="1530px" android:layout_marginTop="51px"
        android:src="@drawable/lr40_launcher_main_user_icon"
        android:scaleType="fitCenter" android:contentDescription="Профиль"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_user_name"
        android:layout_width="255px" android:layout_height="70px"
        android:layout_marginLeft="1595px" android:layout_marginTop="42px"
        android:text="ПРОФИЛЬ" android:textSize="23px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center_vertical|left" android:includeFontPadding="false"
        android:singleLine="true" android:ellipsize="end"
        android:clickable="true" android:focusable="true"/>
</com.multirium.mobile.launcher.LrScaledLayout>"""


slots_layout = r"""<?xml version="1.0" encoding="utf-8"?>
<com.multirium.mobile.launcher.LrScaledLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:layoutDirection="ltr"
    android:clipChildren="false"
    android:clipToPadding="false"
    android:clickable="true"
    android:focusableInTouchMode="true"
    android:background="#09111F">

    <ImageView android:layout_width="match_parent" android:layout_height="match_parent"
        android:src="@drawable/russia_winter_scene" android:scaleType="centerCrop"
        android:contentDescription="@null" android:clickable="false"/>
    <View android:layout_width="match_parent" android:layout_height="match_parent"
        android:background="#82050A14"/>

    <View android:layout_width="1920px" android:layout_height="145px"
        android:layout_marginLeft="0px" android:layout_marginTop="0px"
        android:background="#D90A1220"/>
    <ImageView android:id="@+id/lr40_slots_back"
        android:layout_width="76px" android:layout_height="76px"
        android:layout_marginLeft="46px" android:layout_marginTop="43px"
        android:src="@drawable/lr40_launcher_select_server_back_button"
        android:scaleType="fitCenter" android:contentDescription="Назад"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_slots_title"
        android:layout_width="1250px" android:layout_height="86px"
        android:layout_marginLeft="148px" android:layout_marginTop="39px"
        android:text="ВЫБОР ПЕРСОНАЖА" android:textSize="62px"
        android:textColor="#FFFFFFFF" android:fontFamily="sans-serif-black"
        android:textStyle="bold" android:gravity="center_vertical"
        android:includeFontPadding="false"/>
    <TextView android:layout_width="690px" android:layout_height="54px"
        android:layout_marginLeft="150px" android:layout_marginTop="125px"
        android:text="Выберите персонажа, чтобы продолжить"
        android:textSize="23px" android:textColor="#FFB8C5D8"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <View android:id="@+id/lr40_slots_divider"
        android:layout_width="1730px" android:layout_height="3px"
        android:layout_marginLeft="80px" android:layout_marginTop="188px"
        android:background="#668D9EB5"/>

    <ImageView android:id="@+id/lr40_card0"
        android:layout_width="340px" android:layout_height="455px"
        android:layout_marginLeft="345px" android:layout_marginTop="275px"
        android:src="@drawable/russia_launcher_card_active"
        android:scaleType="fitXY" android:contentDescription="Персонаж 1"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_avatar0"
        android:layout_width="200px" android:layout_height="245px"
        android:layout_marginLeft="415px" android:layout_marginTop="322px"
        android:src="@drawable/lr40_launcher_select_char_item_char"
        android:scaleType="fitCenter" android:contentDescription="Персонаж"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_num_bg0"
        android:layout_width="84px" android:layout_height="84px"
        android:layout_marginLeft="605px" android:layout_marginTop="245px"
        android:src="@drawable/russia_launcher_number_active"
        android:scaleType="fitCenter" android:contentDescription="Слот 1"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_num0"
        android:layout_width="84px" android:layout_height="84px"
        android:layout_marginLeft="605px" android:layout_marginTop="245px"
        android:text="1" android:textSize="34px" android:textColor="#FFFFFFFF"
        android:textStyle="bold" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/lr40_name0"
        android:layout_width="320px" android:layout_height="58px"
        android:layout_marginLeft="355px" android:layout_marginTop="595px"
        android:text="Создать персонажа" android:textSize="25px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center" android:includeFontPadding="false"
        android:singleLine="true" android:ellipsize="end"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_level0"
        android:layout_width="320px" android:layout_height="45px"
        android:layout_marginLeft="355px" android:layout_marginTop="650px"
        android:text="Слот 1" android:textSize="20px"
        android:textColor="#FFFFB15A" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>

    <ImageView android:id="@+id/lr40_card1"
        android:layout_width="340px" android:layout_height="455px"
        android:layout_marginLeft="790px" android:layout_marginTop="275px"
        android:src="@drawable/russia_launcher_card_idle"
        android:scaleType="fitXY" android:contentDescription="Персонаж 2"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_avatar1"
        android:layout_width="200px" android:layout_height="245px"
        android:layout_marginLeft="860px" android:layout_marginTop="322px"
        android:src="@drawable/lr40_launcher_select_char_item_char"
        android:scaleType="fitCenter" android:contentDescription="Персонаж"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_num_bg1"
        android:layout_width="84px" android:layout_height="84px"
        android:layout_marginLeft="1050px" android:layout_marginTop="245px"
        android:src="@drawable/russia_launcher_number_idle"
        android:scaleType="fitCenter" android:contentDescription="Слот 2"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_num1"
        android:layout_width="84px" android:layout_height="84px"
        android:layout_marginLeft="1050px" android:layout_marginTop="245px"
        android:text="+" android:textSize="36px" android:textColor="#FFFFFFFF"
        android:textStyle="bold" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/lr40_name1"
        android:layout_width="320px" android:layout_height="58px"
        android:layout_marginLeft="800px" android:layout_marginTop="595px"
        android:text="Создать персонажа" android:textSize="25px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center" android:includeFontPadding="false"
        android:singleLine="true" android:ellipsize="end"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_level1"
        android:layout_width="320px" android:layout_height="45px"
        android:layout_marginLeft="800px" android:layout_marginTop="650px"
        android:text="Свободный слот" android:textSize="20px"
        android:textColor="#FF9BAAC0" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>

    <ImageView android:id="@+id/lr40_card2"
        android:layout_width="340px" android:layout_height="455px"
        android:layout_marginLeft="1235px" android:layout_marginTop="275px"
        android:src="@drawable/russia_launcher_card_idle"
        android:scaleType="fitXY" android:contentDescription="Персонаж 3"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_avatar2"
        android:layout_width="200px" android:layout_height="245px"
        android:layout_marginLeft="1305px" android:layout_marginTop="322px"
        android:src="@drawable/lr40_launcher_select_char_item_char"
        android:scaleType="fitCenter" android:contentDescription="Персонаж"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr40_num_bg2"
        android:layout_width="84px" android:layout_height="84px"
        android:layout_marginLeft="1495px" android:layout_marginTop="245px"
        android:src="@drawable/russia_launcher_number_idle"
        android:scaleType="fitCenter" android:contentDescription="Слот 3"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_num2"
        android:layout_width="84px" android:layout_height="84px"
        android:layout_marginLeft="1495px" android:layout_marginTop="245px"
        android:text="+" android:textSize="36px" android:textColor="#FFFFFFFF"
        android:textStyle="bold" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/lr40_name2"
        android:layout_width="320px" android:layout_height="58px"
        android:layout_marginLeft="1245px" android:layout_marginTop="595px"
        android:text="Создать персонажа" android:textSize="25px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:gravity="center" android:includeFontPadding="false"
        android:singleLine="true" android:ellipsize="end"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_level2"
        android:layout_width="320px" android:layout_height="45px"
        android:layout_marginLeft="1245px" android:layout_marginTop="650px"
        android:text="Свободный слот" android:textSize="20px"
        android:textColor="#FF9BAAC0" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>

    <View android:id="@+id/lr40_continue_char_bg"
        android:layout_width="370px" android:layout_height="90px"
        android:layout_marginLeft="775px" android:layout_marginTop="815px"
        android:background="@drawable/russia_launcher_primary"
        android:clickable="true" android:focusable="true"/>
    <TextView android:id="@+id/lr40_continue_char"
        android:layout_width="370px" android:layout_height="90px"
        android:layout_marginLeft="775px" android:layout_marginTop="815px"
        android:text="ПРОДОЛЖИТЬ" android:textSize="31px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:fontFamily="sans-serif-black" android:gravity="center"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
</com.multirium.mobile.launcher.LrScaledLayout>"""


account_layout = r"""<?xml version="1.0" encoding="utf-8"?>
<com.multirium.mobile.launcher.LrScaledLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:layoutDirection="ltr"
    android:background="#09111F"
    android:clickable="true"
    android:focusableInTouchMode="true"
    android:clipChildren="false">

    <ImageView android:id="@+id/lr41_account_bg"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:src="@drawable/russia_winter_scene" android:scaleType="centerCrop"
        android:contentDescription="@null"/>
    <View android:id="@+id/lr41_account_dimmer"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:background="#85050A14"/>
    <View android:id="@+id/lr41_account_sidebar"
        android:layout_width="455px" android:layout_height="match_parent"
        android:background="@drawable/russia_launcher_sidebar"/>
    <View android:id="@+id/lr41_account_divider"
        android:layout_width="3px" android:layout_height="match_parent"
        android:layout_marginLeft="454px" android:background="#66FF951A"/>

    <ImageView android:id="@+id/lr41_account_back"
        android:layout_width="54px" android:layout_height="54px"
        android:layout_marginLeft="42px" android:layout_marginTop="44px"
        android:src="@drawable/lr41_ic_back" android:scaleType="fitCenter"
        android:contentDescription="Назад" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/lr41_account_title"
        android:layout_width="330px" android:layout_height="72px"
        android:layout_marginLeft="112px" android:layout_marginTop="38px"
        android:text="ПРОФИЛЬ" android:textSize="37px"
        android:textColor="#FFFFFFFF" android:textStyle="bold"
        android:fontFamily="sans-serif-black" android:gravity="center_vertical"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>

    <ImageView android:layout_width="82px" android:layout_height="82px"
        android:layout_marginLeft="183px" android:layout_marginTop="230px"
        android:src="@drawable/russia_rp_logo" android:scaleType="fitCenter"
        android:contentDescription="RUSSIA RP"/>
    <TextView android:layout_width="365px" android:layout_height="62px"
        android:layout_marginLeft="45px" android:layout_marginTop="332px"
        android:text="RUSSIA RP" android:textSize="36px"
        android:textColor="#FFFFFFFF" android:fontFamily="sans-serif-black"
        android:textStyle="bold" android:gravity="center"
        android:includeFontPadding="false"/>
    <TextView android:layout_width="375px" android:layout_height="55px"
        android:layout_marginLeft="40px" android:layout_marginTop="390px"
        android:text="УПРАВЛЕНИЕ АККАУНТОМ" android:textSize="17px"
        android:textColor="#FFFFA12C" android:textStyle="bold"
        android:gravity="center" android:includeFontPadding="false"/>

    <View android:id="@+id/lr41_account_sep"
        android:layout_width="390px" android:layout_height="2px"
        android:layout_marginLeft="32px" android:layout_marginTop="785px"
        android:background="#556C849E"/>
    <View android:id="@+id/lr41_account_delete"
        android:layout_width="410px" android:layout_height="67px"
        android:layout_marginLeft="23px" android:layout_marginTop="812px"
        android:background="@android:color/transparent"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr41_delete_icon"
        android:layout_width="34px" android:layout_height="34px"
        android:layout_marginLeft="48px" android:layout_marginTop="829px"
        android:src="@drawable/lr41_ic_delete" android:scaleType="fitCenter"
        android:contentDescription="Очистить слот" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/lr41_delete_label"
        android:layout_width="325px" android:layout_height="67px"
        android:layout_marginLeft="103px" android:layout_marginTop="812px"
        android:text="Очистить слот" android:textSize="24px"
        android:textColor="#FFFFB0A5" android:gravity="center_vertical"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>
    <View android:id="@+id/lr41_account_logout"
        android:layout_width="410px" android:layout_height="67px"
        android:layout_marginLeft="23px" android:layout_marginTop="886px"
        android:background="@android:color/transparent"
        android:clickable="true" android:focusable="true"/>
    <ImageView android:id="@+id/lr41_logout_icon"
        android:layout_width="34px" android:layout_height="34px"
        android:layout_marginLeft="48px" android:layout_marginTop="903px"
        android:src="@drawable/lr41_ic_logout" android:scaleType="fitCenter"
        android:contentDescription="Выйти" android:clickable="true"
        android:focusable="true"/>
    <TextView android:id="@+id/lr41_logout_label"
        android:layout_width="325px" android:layout_height="67px"
        android:layout_marginLeft="103px" android:layout_marginTop="886px"
        android:text="Выйти из аккаунта" android:textSize="24px"
        android:textColor="#FFFFFFFF" android:gravity="center_vertical"
        android:includeFontPadding="false" android:clickable="true"
        android:focusable="true"/>

    <TextView android:id="@+id/lr41_account_heading"
        android:layout_width="1120px" android:layout_height="76px"
        android:layout_marginLeft="550px" android:layout_marginTop="200px"
        android:text="ТВОЙ АККАУНТ" android:textSize="46px"
        android:textColor="#FFFFFFFF" android:fontFamily="sans-serif-black"
        android:textStyle="bold" android:gravity="center_vertical"
        android:includeFontPadding="false"/>
    <TextView android:id="@+id/lr41_account_caption"
        android:layout_width="1120px" android:layout_height="60px"
        android:layout_marginLeft="550px" android:layout_marginTop="282px"
        android:text="Выбранный персонаж и состояние профиля"
        android:textSize="25px" android:textColor="#FFB8C5D8"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
    <View android:id="@+id/lr41_account_info"
        android:layout_width="1120px" android:layout_height="112px"
        android:layout_marginLeft="550px" android:layout_marginTop="375px"
        android:background="@drawable/russia_launcher_server"/>
    <TextView android:id="@+id/lr41_account_nick"
        android:layout_width="1060px" android:layout_height="112px"
        android:layout_marginLeft="580px" android:layout_marginTop="375px"
        android:text="" android:textSize="34px" android:textColor="#FFFFFFFF"
        android:textStyle="bold" android:gravity="center_vertical|left"
        android:includeFontPadding="false" android:singleLine="true"
        android:ellipsize="end"/>
    <TextView android:layout_width="1120px" android:layout_height="70px"
        android:layout_marginLeft="550px" android:layout_marginTop="515px"
        android:text="Управляйте выбранным игровым профилем."
        android:textSize="22px" android:textColor="#FFE1E8F2"
        android:gravity="center_vertical" android:includeFontPadding="false"/>
</com.multirium.mobile.launcher.LrScaledLayout>"""


write(RES / "layout/lr40_launcher_main.xml", main_layout)
write(RES / "layout/lr40_launcher_slots.xml", slots_layout)
write(RES / "layout/lr41_launcher_account.xml", account_layout)


# Keep the existing real launcher controllers. The new sidebar items route to
# the already-wired profile/community links or to Android's real app settings.
panel = JAVA / "LrLauncherPanel.java"
text = panel.read_text(encoding="utf-8")

if "import android.content.Intent;" not in text:
    text = text.replace("import android.app.Activity;\n", "import android.app.Activity;\nimport android.content.Intent;\nimport android.net.Uri;\nimport android.provider.Settings;\n", 1)

anchor = '        wire(home,new int[]{R.id.lr40_social_yt},()->host.social("yt"));wire(home,new int[]{R.id.lr40_social_ds},()->host.social("ds"));\n'
if "R.id.russia_nav_profile" not in text:
    if text.count(anchor) != 1:
        raise SystemExit("Launcher sidebar wiring anchor changed; refusing a blind edit")
    insert = anchor + """        wire(home,new int[]{R.id.russia_nav_home},this::showHome);
        wire(home,new int[]{R.id.russia_nav_profile},this::showAccount);
        wire(home,new int[]{R.id.russia_nav_news},()->host.social("vk"));
        wire(home,new int[]{R.id.russia_nav_support},()->host.social("tg"));
        wire(home,new int[]{R.id.russia_nav_settings},()->{
            Intent intent=new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
            intent.setData(Uri.parse("package:"+a.getPackageName()));
            a.startActivity(intent);
        });
"""
    text = text.replace(anchor, insert, 1)

# Refresh selected/idle slot artwork with the new orange-and-navy design.
for old, new in (
    ("R.drawable.lr40_launcher_select_char_item_bg_active", "R.drawable.russia_launcher_card_active"),
    ("R.drawable.lr40_launcher_select_char_item_bg_unactive", "R.drawable.russia_launcher_card_idle"),
    ("R.drawable.lr40_launcher_select_char_num_bg_active", "R.drawable.russia_launcher_number_active"),
    ("R.drawable.lr40_launcher_select_char_num_bg_inactive", "R.drawable.russia_launcher_number_idle"),
):
    text = text.replace(old, new)

panel.write_text(text, encoding="utf-8")

# Fail early if any controller-facing IDs have been lost during the redesign.
required = {
    "lr40_launcher_main.xml": [
        "lr40_user_bg", "lr40_user_icon", "lr40_user_name",
        "lr40_social_tg", "lr40_social_vk", "lr40_social_yt", "lr40_social_ds",
        "lr40_server_panel", "lr40_server_logo", "lr40_server_caption", "lr40_server_name", "lr40_server_change",
        "lr40_play_bg", "lr40_play_circle", "lr40_play_icon", "lr40_play_label",
        "russia_nav_home", "russia_nav_profile", "russia_nav_settings",
        "russia_nav_news", "russia_nav_support",
    ],
    "lr40_launcher_slots.xml": [
        "lr40_slots_back", "lr40_slots_title",
        "lr40_card0", "lr40_card1", "lr40_card2",
        "lr40_avatar0", "lr40_avatar1", "lr40_avatar2",
        "lr40_num_bg0", "lr40_num_bg1", "lr40_num_bg2",
        "lr40_num0", "lr40_num1", "lr40_num2",
        "lr40_name0", "lr40_name1", "lr40_name2",
        "lr40_level0", "lr40_level1", "lr40_level2",
        "lr40_continue_char_bg", "lr40_continue_char",
    ],
    "lr41_launcher_account.xml": [
        "lr41_account_back", "lr41_account_title", "lr41_account_logout",
        "lr41_logout_icon", "lr41_logout_label", "lr41_account_delete",
        "lr41_delete_icon", "lr41_delete_label", "lr41_account_heading",
        "lr41_account_caption", "lr41_account_info", "lr41_account_nick",
    ],
}
for filename, ids in required.items():
    source = (RES / "layout" / filename).read_text(encoding="utf-8")
    missing = [view_id for view_id in ids if f'@+id/{view_id}' not in source]
    if missing:
        raise SystemExit(f"{filename}: required controller IDs missing: {missing}")

print("Redesigned the original RUSSIA RP home, character slots and profile screens.")
print("Preserved all existing controller IDs, slot selection, profile/logout, social, server selection and Play actions.")
