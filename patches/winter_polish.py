from pathlib import Path
import math
import random
import struct
import wave

APP = Path("client-source/сурсы/app")
MAIN = APP / "src/main"
JAVA = MAIN / "java/com/multirium/mobile"
RES = MAIN / "res"


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count} in {path}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


# Put the R-crown emblem directly in the main screen's server panel, replacing
# the small gold dot in the background artwork, and make room for the label.
main_layout = RES / "layout/lr40_launcher_main.xml"
replace_once(
    main_layout,
    '''  <View android:id="@+id/lr40_server_panel" android:layout_width="454px" android:layout_height="89px" android:layout_marginLeft="1322px" android:layout_marginTop="519px" android:layout_gravity="top|left" android:clickable="true" android:focusable="true" android:background="@drawable/lr40_lr_server_panel" />''',
    '''  <View android:id="@+id/lr40_server_panel" android:layout_width="454px" android:layout_height="89px" android:layout_marginLeft="1322px" android:layout_marginTop="519px" android:layout_gravity="top|left" android:clickable="true" android:focusable="true" android:background="@drawable/lr40_lr_server_panel" />
  <ImageView android:id="@+id/lr40_server_logo" android:layout_width="36px" android:layout_height="36px" android:layout_marginLeft="1330px" android:layout_marginTop="545px" android:layout_gravity="top|left" android:src="@drawable/russia_rp_logo" android:scaleType="fitCenter" android:contentDescription="Логотип RUSSIA RP" />''',
    "Main screen server emblem",
)
replace_once(
    main_layout,
    'android:id="@+id/lr40_server_caption" android:layout_width="235px" android:layout_height="31px" android:layout_marginLeft="1341px"',
    'android:id="@+id/lr40_server_caption" android:layout_width="235px" android:layout_height="31px" android:layout_marginLeft="1375px"',
    "Main screen server caption spacing",
)
replace_once(
    main_layout,
    'android:id="@+id/lr40_server_name" android:layout_width="295px" android:layout_height="46px" android:layout_marginLeft="1341px"',
    'android:id="@+id/lr40_server_name" android:layout_width="255px" android:layout_height="46px" android:layout_marginLeft="1375px"',
    "Main screen server name spacing",
)

# Generate an original nostalgic 80s-style winter synth-pop instrumental.
# It deliberately uses a new melody and arrangement rather than copying any commercial song.
raw = RES / "raw"
raw.mkdir(parents=True, exist_ok=True)
out = raw / "russia_winter_theme.wav"
from array import array

sample_rate = 22050
bpm = 112.0
beat = 60.0 / bpm
bars = 28
duration = beat * 4.0 * bars
total = int(sample_rate * duration)
mix = array("f", [0.0]) * total

# Gmaj9 -> Em7 -> Cadd9 -> D6/9. A warm, open progression for a new melody.
progressions = [
    {"root": 98.00, "chord": (196.00, 246.94, 293.66, 392.00)},
    {"root": 73.42, "chord": (146.83, 185.00, 220.00, 293.66)},
    {"root": 82.41, "chord": (164.81, 196.00, 246.94, 329.63)},
    {"root": 65.41, "chord": (130.81, 164.81, 196.00, 261.63)},
]
melodies = [
    (79, 83, 86, 91, 88, 86, 83, 79),
    (78, 81, 85, 90, 88, 85, 81, 78),
    (76, 79, 83, 88, 86, 83, 79, 76),
    (76, 79, 84, 88, 86, 84, 79, 76),
]
rng = random.Random(20261224)

# Slow, detuned analog-style pad with a gentle swell at each chord change.
for i in range(total):
    t = i / sample_rate
    bar = min(bars - 1, int(t / (4.0 * beat)))
    bar_pos = (t / (4.0 * beat)) % 1.0
    attack = min(1.0, t % (4.0 * beat) / 0.48)
    release = min(1.0, (4.0 * beat - (t % (4.0 * beat))) / 0.34)
    envelope = min(attack, release)
    chord = progressions[bar % 4]["chord"]
    pad = 0.0
    for voice, freq in enumerate(chord):
        base = 0.012 if voice < 3 else 0.009
        pad += base * math.sin(2.0 * math.pi * freq * t)
        pad += base * 0.42 * math.sin(2.0 * math.pi * (freq * 1.003) * t + 0.22)
        pad += base * 0.16 * math.sin(2.0 * math.pi * (freq * 2.0) * t)
    mix[i] += pad * (0.68 + 0.32 * envelope) * (0.94 + 0.06 * math.sin(2.0 * math.pi * 0.16 * t))

def add_pluck(start_time, frequency, duration_s=0.42, amplitude=0.055, decay=5.0, bell=False):
    first = max(0, int(start_time * sample_rate))
    last = min(total, int((start_time + duration_s) * sample_rate))
    for index in range(first, last):
        age = (index / sample_rate) - start_time
        env = (1.0 - math.exp(-age * 80.0)) * math.exp(-age * decay)
        tone = math.sin(2.0 * math.pi * frequency * age)
        tone += 0.32 * math.sin(2.0 * math.pi * frequency * 2.0 * age)
        tone += (0.15 if bell else 0.07) * math.sin(2.0 * math.pi * frequency * 3.01 * age)
        if bell:
            tone += 0.06 * math.sin(2.0 * math.pi * frequency * 5.2 * age)
        mix[index] += amplitude * env * tone

def add_bass(start_time, frequency):
    first = max(0, int(start_time * sample_rate))
    last = min(total, first + int(0.34 * sample_rate))
    for index in range(first, last):
        age = (index - first) / sample_rate
        env = math.exp(-age * 5.8)
        phase = 2.0 * math.pi * (frequency * age - 8.0 * age * age)
        mix[index] += 0.080 * env * (math.sin(phase) + 0.22 * math.sin(2.0 * phase))

def add_kick(start_time):
    first = max(0, int(start_time * sample_rate))
    last = min(total, first + int(0.19 * sample_rate))
    for index in range(first, last):
        age = (index - first) / sample_rate
        freq = 105.0 - 57.0 * min(1.0, age / 0.19)
        mix[index] += 0.12 * math.exp(-age * 21.0) * math.sin(2.0 * math.pi * freq * age)

def add_snare(start_time):
    first = max(0, int(start_time * sample_rate))
    last = min(total, first + int(0.15 * sample_rate))
    for index in range(first, last):
        age = (index - first) / sample_rate
        noise = rng.random() * 2.0 - 1.0
        body = math.sin(2.0 * math.pi * 185.0 * age)
        mix[index] += 0.043 * math.exp(-age * 22.0) * (0.82 * noise + 0.18 * body)

def add_hat(start_time, amplitude=0.013):
    first = max(0, int(start_time * sample_rate))
    last = min(total, first + int(0.045 * sample_rate))
    for index in range(first, last):
        age = (index - first) / sample_rate
        noise = rng.random() * 2.0 - 1.0
        mix[index] += amplitude * math.exp(-age * 70.0) * noise

for bar in range(bars):
    chord = progressions[bar % 4]
    bar_start = bar * 4.0 * beat
    phrase = melodies[bar % 4]
    # Original bell hook: short eighth-note phrases with breathing space.
    for step, midi in enumerate(phrase):
        freq = 440.0 * (2.0 ** ((midi - 69) / 12.0))
        start_time = bar_start + step * 0.5 * beat
        add_pluck(start_time, freq, 0.34, 0.055, 5.6, True)
        if step in (0, 2, 4, 6):
            add_pluck(start_time + 0.23 * beat, freq * 2.0, 0.19, 0.014, 8.5, True)
    for beat_index in range(4):
        t = bar_start + beat_index * beat
        bass_freq = chord["root"] * (1.0 if beat_index in (0, 2) else 1.5)
        add_bass(t, bass_freq)
        if beat_index in (0, 2):
            add_kick(t)
        else:
            add_snare(t)
        add_hat(t + 0.5 * beat, 0.013)
    # A subtle sleigh-bell-like shimmer at the end of each second beat.
    add_pluck(bar_start + 3.5 * beat, 1760.0, 0.19, 0.010, 10.0, True)

# Soft stereo-like reflections are mixed back into the mono source as gentle echo.
echo_a = int(0.23 * sample_rate)
echo_b = int(0.47 * sample_rate)
for i in range(total):
    value = mix[i]
    if i >= echo_a:
        value += mix[i - echo_a] * 0.13
    if i >= echo_b:
        value += mix[i - echo_b] * 0.07
    mix[i] = value

peak = max(abs(value) for value in mix) or 1.0
gain = 0.78 / peak
frames = bytearray()
fade_samples = int(0.8 * sample_rate)
for i, value in enumerate(mix):
    fade = min(1.0, i / max(1, fade_samples), (total - 1 - i) / max(1, fade_samples))
    scaled = max(-0.88, min(0.88, value * gain * fade))
    frames.extend(struct.pack("<h", int(scaled * 32767)))
with wave.open(str(out), "wb") as audio:
    audio.setnchannels(1)
    audio.setsampwidth(2)
    audio.setframerate(sample_rate)
    audio.writeframes(frames)

# Main and loading screens use the new winter theme. The slots screen gets its
# own media surface too, so pressing Play does not cut the music or snowfall.
panel = JAVA / "launcher/LrLauncherPanel.java"
replace_once(
    panel,
    "private final LrMediaBackground media;",
    "private final LrMediaBackground media,slotsMedia;",
    "Slots media field",
)
replace_once(
    panel,
    "media=new LrMediaBackground(a,R.drawable.russia_winter_scene,0,R.raw.liverussia_music_launcher);",
    "media=new LrMediaBackground(a,R.drawable.russia_winter_scene,0,R.raw.russia_winter_theme);\n        slotsMedia=new LrMediaBackground(a,R.drawable.russia_winter_scene,0,R.raw.russia_winter_theme);",
    "Winter soundtrack for launcher and slots",
)
replace_once(
    panel,
    "((FrameLayout)slots).addView(new LrSnowfallOverlay(a),1,new LayoutParams(-1,-1));",
    "((FrameLayout)slots).addView(slotsMedia,1,new LayoutParams(-1,-1));",
    "Winter media on character selection",
)
replace_once(
    panel,
    "public void setPlaybackAllowed(boolean yes){playbackAllowed=yes;media.setPlaybackAllowed(yes&&!slotsVisible&&!busy);}",
    "public void setPlaybackAllowed(boolean yes){playbackAllowed=yes;media.setPlaybackAllowed(yes&&!slotsVisible&&!busy);slotsMedia.setPlaybackAllowed(yes&&slotsVisible&&!busy);}",
    "Separate playback for home and slots",
)
replace_once(
    panel,
    "wire(home,new int[]{R.id.lr40_server_panel,R.id.lr40_server_caption,R.id.lr40_server_name,R.id.lr40_server_change},host::server);",
    "wire(home,new int[]{R.id.lr40_server_panel,R.id.lr40_server_logo,R.id.lr40_server_caption,R.id.lr40_server_name,R.id.lr40_server_change},host::server);",
    "Server logo click target",
)

loading = JAVA / "gui/LoadingScreen.kt"
loading_text = loading.read_text(encoding="utf-8")
loading_text = loading_text.replace("R.raw.liverussia_music_launcher", "R.raw.russia_winter_theme")
loading.write_text(loading_text, encoding="utf-8")

print("Main server-panel R-crown emblem and original winter soundtrack installed.")
