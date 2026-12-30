"""400 more animations for moves/library.py (user, 2026-12-30: "500" = 100 for each body part). Same pose codes as there.
One line each:  name | held pose | step, step, ... | repeats | seconds per step | face"""

HEAD = """
nod_tiny||hn10,hn0|3|.12|happy
nod_slow||hn20,hn20,hn0|2|.32|neutral
nod_once_firm||hn28,hn28,hn0|1|.18|angry
nod_sleepy||hn18 hi5,hn4 hi5|3|.36|sleep
nod_excited||hn20,hn-12|7|.09|joy
nod_side_to_side||hn16 ht18,hn0 ht0,hn16 ht-18,hn0 ht0|2|.16|happy
nod_sad|hn22|hn32,hn22|3|.28|sad
nod_music||hn14 hi6,hn-2,hn14 hi-6,hn-2|3|.14|smug
shake_slow||ht26,ht26,ht-26,ht-26|2|.26|sad
shake_disappointed|hn18|ht16,ht-16|3|.30|sad
shake_tiny||ht7,ht-7|8|.07|worried
shake_wet_dog||ht38 hi14,ht-38 hi-14|7|.08|derp
shake_disgust|hn-6 ht-22|ht-34 hi8,ht-20 hi-4|4|.13|pain
shake_cant_believe|hn-8|ht20,ht-20,ht20,ht-20,ht0 hn14|1|.22|shock
shake_and_look_down||ht24,ht-24,ht20 hn10,hn34,hn34|1|.22|sad
tilt_cute||hi22 hn6,hi22 hn6,hi22 hn2|1|.32|blushing
tilt_puppy||hi30 ht8,hi30 ht8,hi-30 ht-8,hi-30 ht-8|1|.24|teary
tilt_creepy|hn10|hi12,hi24,hi38,hi38,hi38|1|.30|evil
tilt_snap||hi40,hi40,hi40,hi-40,hi-40,hi-40|1|.14|blank
tilt_thinking|hn-10|hi16 ht14,hi20 ht18,hi16 ht10|1|.40|neutral
tilt_listen||hi28 ht30,hi28 ht30,hi32 ht34|1|.36|sus
tilt_neck_crack||hi38,hi0,hi-38,hi0|1|.20|smug
tilt_rock||hi18,hi-18|4|.20|happy
tilt_unsure|hn8|hi12 ht-8,hi-12 ht8|3|.30|worried
look_left||ht58,ht58,ht58|1|.28|neutral
look_right||ht-58,ht-58,ht-58|1|.28|neutral
look_left_right_fast||ht45,ht-45|4|.13|worried
look_up_left||ht40 hn-28,ht40 hn-28,ht40 hn-28|1|.32|shock
look_up_right||ht-40 hn-28,ht-40 hn-28,ht-40 hn-28|1|.32|shock
look_at_feet||hn44,hn44,hn40 ht10,hn40 ht-10|1|.32|sus
look_far|hn-6|ht36,ht18,ht0,ht-18,ht-36|1|.26|neutral
look_up_fast||hn-34,hn-34,hn-34,hn-30|1|.16|shock
look_follow_fly||ht30 hn-20,ht10 hn-4,ht-20 hn-26,ht-34 hn8,ht6 hn-18|1|.22|derp
look_follow_bounce||hn20,hn-20|4|.18|happy
look_side_eye|ht24|hi-6,hi-9,hi-6|1|.34|sus
look_away_shy||ht-34 hn20,ht-34 hn20,ht-16 hn12,ht-34 hn22|1|.28|blushing
look_away_mad|hn-12|ht-52,ht-52,ht-52|1|.30|angry
look_over_glasses|hn24|hn28 hi6,hn24,hn28 hi6|1|.32|sus
look_clock||ht48 hn-22,ht48 hn-22,ht0,ht48 hn-22|1|.26|worried
look_both_ways||ht62,ht62,ht0,ht-62,ht-62,ht0,ht62|1|.22|neutral
search_ground|hn32|ht40,ht14,ht-14,ht-40|2|.18|worried
search_sky|hn-32|ht36,ht12,ht-12,ht-36|2|.20|shock
read_book|hn24|ht14,ht5,ht-5,ht-14|3|.13|neutral
read_sign|hn-14|ht20,ht7,ht-7,ht-20|2|.16|sus
watch_tennis||ht42,ht42,ht-42,ht-42|3|.15|neutral
watch_rocket||hn-4,hn-16,hn-28,hn-36,hn-38|1|.24|shock
watch_fall||hn-34,hn-14,hn12,hn40,hn40|1|.16|shock
double_blink||hn6,hn0,hn6,hn0,hn-8|1|.12|shock
triple_take||ht34,ht0,ht40,ht0,ht48 hn-10,ht48 hn-10|1|.17|shock
slow_turn_scared||ht12,ht26,ht42,ht60,ht60|1|.34|terror
snap_look_left||ht66,ht66,ht66,ht66,ht0|1|.13|terror
snap_look_up_scared||hn-34 ht12,hn-34 ht12,hn-34 ht-12,hn-34 ht-12|1|.18|terror
freeze_eyes|hn-4|ht3,ht-3|10|.05|terror
gasp_head||hn-22,hn-26,hn-24,hn-18|1|.16|shock
yawn_head||hn-14,hn-26 hi6,hn-30 hi8,hn-26,hn14|1|.32|sleep
snore|hn36 hi12|hn28,hn40|3|.42|sleep
wake_up_jolt|hn38|hn38,hn40,hn-16,hn-10 ht20,hn-10 ht-20|1|.20|shock
fight_sleep||hn22,hn-6,hn26 hi6,hn-8,hn34 hi8|1|.26|sleep
sniffle|hn14|hn2,hn14|5|.13|teary
cry_head|hn30|hn36 hi4,hn24 hi-4|6|.12|cry
sob_big|hn20|hn38,hn-6|4|.19|sob
hold_back_tears|hn-16|hi4,hi-4|6|.13|teary
laugh_silent|hn24|hn30,hn20|8|.08|joy
laugh_throw_back||hn-26,hn-34,hn-24,hn-34,hn-24,hn-34|1|.13|joy
snort||hn-10,hn12,hn-6,hn8|1|.13|grin
evil_laugh|hn-14|hn-28 hi8,hn-10 hi-8|5|.15|evil
evil_look_up||hn34,hn34,hn26,hn8,hn-6|1|.26|evil
growl|hn14|ht6 hn20,ht-6 hn14|7|.09|furious
roar||hn20,hn-32,hn-34 ht8,hn-34 ht-8,hn-34 ht8|1|.16|furious
bite||hn-16,hn24|3|.15|evil
chew|hn4|hn10 hi3,hn2 hi-3|6|.14|happy
drink||hn-12,hn-26,hn-32,hn-32,hn0|1|.24|happy
taste_yuck||hn12,hn12,hn-20 ht20,ht-24,ht24|1|.17|pain
smell_yummy|hn-18|hn-26 ht22 hi6,hn-14 ht0,hn-26 ht-22 hi-6,hn-14 ht0|1|.30|love
blow_candles||hn-20,hn-24,hn16,hn18,hn18|1|.20|happy
spit||hn-18,hn28,hn28,hn0|1|.13|pain
whistle_head|hn-12|ht16 hi6,ht-16 hi-6|3|.32|neutral
sing||hn-18 hi8,hn6 hi-8|4|.27|joy
sing_opera||hn-10,hn-28 ht16,hn-32,hn-28 ht-16|1|.34|joy
rap_head||hn18 ht12,hn-4 ht12,hn18 ht-12,hn-4 ht-12|3|.12|smug
"""

ARMS = """
wave_small|rs150 rr-18|rr-28,rr-8|4|.13|happy
wave_queen|rs148 rr-10|rw26,rw-26|4|.20|smug
wave_goodbye_sad|rs120 hn14|rr14,rr-4|3|.30|sad
wave_big_side||rr150,rr90|4|.16|joy
wave_down_low|rr30|rr52,rr22|4|.14|blushing
wave_left|ls166 lr-26|lr-46,lr-6|4|.14|happy
high_five_ready||rs160 rr-6,rs160 rr-6,rs120,rs160 rr-6|1|.22|joy
fist_bump||rs30,rs94 rw12,rs94 rw12,rs70|1|.18|smug
handshake|rs70 rw14|rs80,rs60|4|.12|happy
thumbs_up|rs92 rw18|rs98,rs92,rs92|1|.26|grin
finger_wag|rs118|rw18,rw-18|5|.13|angry
finger_guns|as84 aw6|as92,as80|3|.17|smug
count_one_two||rs100,rs100,ls100 rs100,ls100 rs100,as0|1|.26|neutral
point_left|ls4|ls90 lw-70,ls90 lw-70,ls90 lw-70|1|.28|neutral
point_right|rs4|rs90 rw-70,rs90 rw-70,rs90 rw-70|1|.28|neutral
point_down||rs40 rw10,rs56 rw10,rs40 rw10,rs56 rw10|1|.18|angry
point_behind||rs-40 rr20,rs-60 rr24,rs-40 rr20,rs-60 rr24|1|.18|shock
point_two_hands||as92 aw8,as98 aw8,as92 aw8|1|.26|shock
point_at_everyone|rs92|rw40,rw10,rw-20,rw-55|1|.24|angry
arms_up_slow||as40,as90,as140,as172 ar-14|1|.24|shock
hands_up_surrender||as168 ar-24,as168 ar-24,as164 ar-28,as168 ar-24|1|.24|terror
arms_wide_hug||ar84 as30,ar90 as30,ar84 as36|1|.30|love
hug_self|as74 aw64|as78,as70|3|.26|love
arms_crossed_tap|as74 aw60|rs84,rs74|6|.10|angry
hands_behind_back|as-34 aw26|as-30,as-36|2|.32|neutral
hands_on_hips_tap|ar30 as-6 aw24|ar38,ar30|4|.13|sus
hide_face|as142 aw34|as146,as138|3|.22|blushing
peekaboo||as142 aw34,as142 aw34,as150 ar-40 aw-10,as150 ar-40 aw-10|2|.24|joy
cover_eyes_peek|as140 aw32|rw32,rw0,rw0,rw32|1|.30|worried
shield_face||as120 aw40,as126 aw44,as116 aw40,as126 aw44|1|.15|terror
rub_eyes|as138 aw30|as144 aw26,as134 aw34|5|.12|sleep
wipe_tears||rs138 rw40,rs138 rw16,ls138 lw40,ls138 lw16|2|.16|cry
wipe_sweat||rs150 rw44,rs150 rw0,rs140 rw-24,rs30|1|.20|worried
scratch_head|rs164 rr8|rs170,rs156|6|.09|sus
scratch_belly|rs44 rw48|rs54,rs36|6|.11|happy
scratch_back|rs160 rr-10 ls-34 lw30|rs172,rs152|5|.12|derp
rub_belly|rs52 rw56|rs62 rw44,rs42 rw66|5|.14|happy
pat_head|rs170 rr10|rs178,rs160|4|.14|happy
pat_shoulder|rs92 rw24|rs100,rs84|3|.18|happy
brush_shoulder|rs104 rw74|rw90,rw60|3|.12|smug
fix_hair||as164 ar6,as172 ar10,as158 ar2,as168 ar8|2|.14|smug
brush_teeth|rs112 rw52|rw62,rw42|8|.07|neutral
comb_hair|ls10|rs172 rr2,rs150 rr10,rs128 rr16|3|.13|smug
put_on_hat||as60,as120,as172 ar8,as168 ar8,as40|1|.20|happy
eat_sandwich|as96 aw36|as122 aw44,as96 aw36|4|.18|happy
eat_popcorn|ls56 lw40|rs50 rw42,rs122 rw44|4|.15|shock
drink_cup||rs70 rw30,rs118 rw42,rs130 rw42,rs130 rw42,rs60|1|.22|happy
stir_pot|ls40 lw30|rs70 rw40,rs56 rw24,rs44 rw40,rs56 rw56|4|.11|neutral
chop_food|ls60 lw34|rs96 rw16,rs58 rw16|7|.08|neutral
flip_pancake|rs70 rw10|rs64,rs102,rs102,rs66|2|.15|happy
wash_window|rs120|rw30 rs130,rw-30 rs130,rw-30 rs96,rw30 rs96|3|.15|neutral
sweep_floor|as46 aw24|ls56 lw36 rs36 rw-6,ls36 lw-6 rs56 rw36|4|.20|neutral
paint_wall|rs100|rs150,rs62|4|.20|happy
hammer_nail|ls80 lw16|rs150,rs78 rw14|5|.13|angry
saw_wood|ls54 lw20|rs84 rw12,rs28 rw12|5|.13|neutral
dig_shovel||as40 aw26,as26 aw26,as110 aw10,as140 aw-6|2|.19|pain
steer_wheel|as84 aw14|ls100 rs68,ls68 rs100|3|.26|happy
steer_crazy|as84 aw14|ls122 rs48,ls48 rs122|6|.10|scream
honk_horn|ls80|rs96 rw20,rs70 rw20|4|.12|angry
play_piano|as66|ls74 lw22 rs60 rw-10,ls60 lw-10 rs74 rw22|5|.12|joy
play_violin|ls104 lw-20|rs100 rw66,rs84 rw30|4|.17|happy
play_trumpet|as104 aw34|rs110,rs100|6|.10|joy
play_maracas|as100|ls124 rs80,ls80 rs124|6|.09|joy
conduct_music||as120 ar10,as80 aw20,as130 ar30,as84 aw-10|2|.18|smug
take_photo|as112 aw26|as112,as112,rs118,as112|1|.24|happy
hold_phone|rs96 rw34|rs98,rs94|3|.26|neutral
phone_call|rs146 rr12 rw20|rs150,rs142|3|.26|talk
write_note|ls60 lw40|rs66 rw40,rs60 rw30,rs66 rw20,rs60 rw34|3|.10|neutral
cast_spell||rs-20 rr20,rs160 rr-10,rs96 rw30,rs96 rw-20,rs96 rw-20|1|.18|evil
hand_behind_back|rs-42 rw42|rs-42,rs-42,rs-44|1|.30|smug
wave_behind_back|rs-46|rw62 rr6,rw10 rr6|5|.12|smug
bang_glass|as128 aw6|ls158 rs112,ls112 rs158|6|.11|terror
crystal_ball|as70 aw12|ls82 lw24 rs58 rw0,ls58 lw0 rs82 rw24|4|.17|evil
"""

BODY = """
bow_deep||tp62 hn10,tp68 hn12,tp68 hn12,tp68 hn12|1|.34|neutral
bow_quick||tp28 hn12,tp0|2|.17|happy
bow_fancy||tp44 tr10 rs40 rw60 ls-30 lr30,tp48 tr10 rs40 rw60 ls-34 lr34,tp48 tr10 rs40 rw60 ls-34 lr34|1|.34|smug
bow_twice||tp40 hn12,tp40 hn12,tp6,tp40 hn12,tp40 hn12|1|.24|neutral
lean_left||tr-22,tr-26,tr-22|1|.34|neutral
lean_right||tr22,tr26,tr22|1|.34|neutral
lean_cool|tr-14 tp-10|hi8,hi12,hi8|1|.36|smug
lean_whisper||tp18 tr16 ht20 rs110 rw30,tp20 tr18 ht20 rs110 rw30,tp18 tr16 ht20 rs110 rw30|1|.32|sus
lean_sniff||tp24 hn-10,tp30 hn-18,tp24 hn-10,tp30 hn-18|1|.20|sus
lean_look_under||tp50 hn-6 ht0,tp54 hn-6 ht24,tp54 hn-6 ht-24|1|.32|sus
lean_over_edge||tp34 hn20 ar26,tp38 hn26 ar34,tp30 hn20 ar20|1|.30|terror
lean_circle||tp18,tr18,tp-14,tr-18|2|.22|dizzy
lean_away||tp-20 ht30 tr8,tp-24 ht34 tr10,tp-20 ht30 tr8|1|.32|pain
sway_slow||tr9,tr9,tr-9,tr-9|2|.30|love
sway_dizzy||tr16 tp10 hi12,tp-8 hi-6,tr-18 tp8 hi-14,tp-6|2|.24|dizzy
sway_music||tr8 tt10,tr-8 tt-10|5|.22|happy
sway_tree|as168 ar-24|tr18,tr-18|3|.34|happy
sway_boat|ar40|tr20 hi-14,tr-20 hi14|3|.30|pain
twist_slow||tt36,tt36,tt-36,tt-36|1|.32|neutral
twist_fast||tt26,tt-26|7|.09|joy
twist_look_back||tt48 ht40,tt48 ht40,tt48 ht40|1|.30|worried
twist_stretch|ar86|tt46,tt46,tt-46,tt-46|1|.30|neutral
twist_warmup|as72 aw58|tt34,tt-34|4|.17|neutral
twist_no|as74 aw60|tt20 ht-30,tt-20 ht30|4|.16|angry
twist_swim|as90|tt30 ls120 rs60,tt-30 ls60 rs120|4|.16|joy
shake_whole||tt10 hi8,tt-10 hi-8|10|.06|scream
shake_cold|tp12 hn10 as72 aw62|tt4,tt-4|14|.05|worried
shake_rage|tp10 ar18|tt6 hn14,tt-6 hn6|12|.055|furious
shake_off_water|ar30|tt28 ht-20,tt-28 ht20|7|.08|derp
shake_excited|as60 aw30|tt9 tr4,tt-9 tr-4|11|.06|joy
jelly_wobble||tr12 tt8,tr-12 tt-8|7|.10|derp
wiggle_worm||tr14 hi-18,tr-14 hi18|5|.13|joy
wiggle_happy|ar16|tr10 hi10,tr-10 hi-10|6|.12|happy
laugh_bend_over|tp34 as40 aw50|tp42 hn16,tp28 hn-6|5|.14|joy
laugh_side|tr12 as36 aw54|tp6 hn-18,tp-8 hn-28|6|.12|joy
laugh_shoulders|hn12|ar10 tp4,ar0 tp0|8|.09|grin
cry_bend|tp24 hn24 as136 aw34|tp30,tp20|5|.16|cry
cry_sway|hn26 tp10|tr8,tr-8|4|.26|sob
sigh_happy||tp-8 hn-10 ar8,tp-10 hn-14 ar10,tp6 hi12,tp4 hi14|1|.30|love
sigh_annoyed||tp-6 hn-24,tp-8 hn-30,tp12 hn16,tp12 hn16|1|.26|angry
breathe_deep||tp-10 ar14,tp-12 ar16,tp4 ar0,tp4 ar0|2|.32|neutral
breathe_fast||tp-4 ar6,tp4 ar0|8|.10|worried
breathe_meditate|as40 aw10|tp-6 hn-6,tp3 hn3|2|.48|sleep
breathe_relief||tp-12 hn-14,tp-12 hn-14,tp18 hn14 as16,tp14 hn10 as12|1|.28|happy
hiccup_big||tp-16 hn-24 z.35 ar24,tp0,,tp-16 hn-24 z.35 ar24,tp0,|1|.13|shock
burp||tp12 hn12,tp14 hn14,tp-8 hn-18,tp-8 hn-14|1|.20|derp
cough_bend||tp26 hn20,tp10,tp30 hn24,tp10,tp34 hn28|1|.15|pain
sneeze_big||tp-14 hn-22,tp-20 hn-30,tp44 hn34,tp44 hn34,tp10|1|.20|pain
throw_up_feeling|tp16 as44 aw56|tp24 hn14,tp14 hn2|4|.24|pain
stomach_ache|tp30 hn14 as42 aw58|tr6,tr-6|4|.20|pain
back_ache|tp28 rs-30 rw40|tp32 hn-10,tp24 hn4|3|.28|pain
got_hit_belly||tp38 hn-14 as50 aw40,tp42 hn-10 as50 aw40,tp34 hn4 as44 aw50|1|.20|pain
got_hit_side||tr30 hi24 ar30,tr24 hi14 ar24,tr-6,tr0|1|.16|pain
got_pushed_back||tp-26 hn14 as80,tp-22 hn8 as60,tp10,tp0|1|.17|shock
got_poked||tr-16 tp-6 hi-10,tr-12,tr4,tr0|1|.15|shock
got_shocked|ar50|tt12 tp-8,tt-12 tp6|9|.05|scream
got_tickled|as40 aw50|tr16 tp10,tr-16 tp-6|6|.10|joy
heavy_backpack|tp24 hn-10 as62 aw30|tr7,tr-7|4|.22|pain
carry_on_shoulder|ls150 lr-6 tr-10|tr-14,tr-8|3|.24|neutral
pull_back||tp-16 as90,tp-24 as96,tp-16 as90,tp-24 as96|1|.24|pain
push_forward|as92|tp18,tp28|4|.20|pain
peek_corner_left||tr-26 ht-16,tr-28 ht-20,tr-28 ht-20,tr0|1|.30|sus
peek_corner_right||tr26 ht16,tr28 ht20,tr28 ht20,tr0|1|.30|sus
peek_over|as70 aw10|tp-6 hn-20,tp-6 hn-20,tp16 hn10|1|.32|sus
duck_under||tp48 hn30,tp52 hn34,tp52 hn34,tp0|1|.20|worried
dodge_back||tp-32 hn-10 ar50,tp-34 hn-14 ar60,tp-20 ar30|1|.20|shock
dodge_fast||tr26,tr-26,tr26,tr-26|2|.13|scream
dodge_twist||tt44 tr14,tt44 tr14,tt-44 tr-14,tt-44 tr-14|1|.19|shock
stretch_side_left|ls176 lr-6|tr18,tr22,tr18|1|.32|neutral
stretch_side_right|rs176 rr-6|tr-18,tr-22,tr-18|1|.32|neutral
stretch_back||tp-24 as-40 hn-20,tp-28 as-46 hn-26,tp-24 as-40 hn-20|1|.34|sleep
touch_toes|as60|tp74 as84,tp80 as90,tp70 as80,tp80 as90|1|.24|pain
pose_model||tr12 tt20 rr30 rw22 hi-12,tr14 tt20 rr30 rw22 hi-14,tr-12 tt-20 lr30 lw22 hi12,tr-14 tt-20 lr30 lw22 hi14|1|.34|smug
pose_tough|tp-12 as74 aw60|hn-8 ht14,hn-10 ht0,hn-8 ht-14|1|.34|angry
pose_shy|tr6 hn18 as-24 aw24|tt14,tt-14|4|.22|blushing
pose_proud_slow||tp-8 ar14,tp-14 hn-10 ar24,tp-18 hn-14 ar30,tp-18 hn-14 ar30|1|.28|smug
melt||tp12 hn14,tp24 hn28 as20,tp36 hn40 as30,tp44 hn48 as38 tr6|1|.34|dizzy
droop_flower|as160 ar-20|tp4,tp18 as110,tp30 as60 hn24,tp36 as36 hn34|1|.32|sad
grow_tall|tp40 hn40|tp40,tp24 hn24,tp6 hn4,tp-10 hn-14|1|.26|happy
robot_bend||tp30,tp30,tp0,tr20,tr20,tp0|1|.20|blank
robot_turn||tt40,tt40,tt0,tt-40,tt-40,tt0|1|.20|blank
puppet_drop|ar60|tp-4,tp-4,tp34 hn36 ar10,tp30 hn34 ar6|1|.22|blank
belly_bump||tp6,tp-20 z.3,tp-6,tp6|2|.14|joy
wind_blown|as-40 ar30|tp24 hn-8,tp32 hn2|5|.13|scream
chicken_strut|ar36 aw24|tp16 hn-24,tp6 hn8|5|.14|derp
"""

LEGS = """
tap_fast||ns14,ns0|10|.07|angry
tap_side||nr16,nr0|6|.12|neutral
tap_front_side||ns24,ns0,nr24,nr0|2|.14|happy
tap_dance||ns20 mr4,ns0,ms20 nr4,ms0|4|.09|joy
tap_behind||ns-24,ns0|5|.13|smug
tap_toe_wait|ns12|nr10,nr-2|5|.14|sus
kick_low||ns-14,ns36,ns36,ns0|1|.14|angry
kick_high||ns-34 tp6,ns112 tp-18 as-20,ns112 tp-18 as-20,ns20,ns0|1|.14|furious
kick_left||ms-26,ms82 tp-10,ms82 tp-10,ms0|1|.15|angry
kick_double||ns80 tp-8,ns0,ms80 tp-8,ms0|1|.15|angry
kick_triple_fast||ns64,ns20|4|.10|furious
kick_ball||ns-40 tp8 ls40,ns66 tp-10 ls-20,ns50,ns0|1|.17|joy
kick_can|hn18|ns-18,ns34,ns0,ns0|2|.16|sad
kick_door||ns40 tp-6,ns94 tp-20,ns94 tp-20,ns0|1|.15|furious
kick_mule||ns10,ns-74 tp30 as40,ns-74 tp30 as40,ns0|1|.16|smug
kick_cross||nr-10 ns30,ns50 nr50 tr-10,ns0 nr40,ns0|1|.15|angry
kick_can_can||ns70 ls30,ns0,ns40 nr30,ns0,ms70 rs30,ms0,ms40 mr30,ms0|1|.13|joy
kick_swing_side||nr60 tr-10,nr-14|3|.22|neutral
kick_tiny||ns22,ns0,ms22,ms0|3|.10|happy
kick_shoe_off||ns44,ns10,ns60,ns60,ns0|1|.14|sus
stomp_one||ns62 tp-6,ns62 tp-6,ns0 tp6,ns0|1|.14|furious
stomp_fast||ns36,ns0,ms36,ms0|4|.07|furious
stomp_slow||ns60 tr-6,ns60 tr-6,ns0,ms60 tr6,ms60 tr6,ms0|1|.18|evil
stomp_giant|kr16|ns50 tr-14 ar30,ns0 ar30,ms50 tr14 ar30,ms0 ar30|1|.24|evil
stomp_bug||ns54 hn30,ns54 hn30,ns0 hn34,ns8 nr6 hn34,ns-8 nr6 hn34,ns0 hn34|1|.14|pain
march_high||ns88 ls60,ms88 rs60|3|.21|neutral
march_soft||ns30,ms30|5|.16|happy
march_wide|kr12|ns50 nr22,ms50 mr22|3|.20|smug
walk_backward_feel||ns-34 ms20,ms-34 ns20|4|.18|worried
walk_moonwalk|tp6|ns-30 ms6,ns4 ms-30|5|.18|smug
walk_treadmill||ns34 ms-30 rs-30 ls30,ms34 ns-30 rs30 ls-30|4|.19|neutral
run_knees_high|tp8|ns82 ls60 rs-30,ms82 rs60 ls-30|5|.10|angry
run_butt_kick|tp14|ns-66 rs30,ms-66 ls30|5|.10|pain
run_cartoon_start|tp-6|ns60 ms-50,ms60 ns-50|9|.06|scream
shuffle_left||mr26,mr0 nr8,mr26,mr0 nr8|2|.13|happy
shuffle_nervous||mr10 ns8,nr10 ms8|6|.10|worried
shuffle_dance||ns36 nr14,ns-20,ms36 mr14,ms-20|3|.11|joy
run_man_dance||ns56 ms-24,ns-10 ms10,ms56 ns-24,ms-10 ns10|2|.14|joy
charleston||ns48 ls-20 rs30,ns0,ns-44 ls30 rs-20,ns0|2|.15|joy
grapevine_step||mr30,mr0,nr-20 ns-14,nr0|2|.17|happy
cossack_dance|as76 aw60|ns78 tp-6,ms78 tp-6|5|.13|joy
ballet_point|ar70|nr40,nr44,nr30 ns30,nr0|1|.28|happy
ballet_leg_back|rs150 ls40 lr30|ns-50 tp16,ns-60 tp20,ns-50 tp16|1|.32|happy
ballet_second||kr26 ar60,kr30 ar80,kr4 ar30|1|.30|smug
tap_heel||ns30,ns26,ns30,ns0,ms30,ms26,ms30,ms0|1|.12|joy
split_front||ms60 ns-58,ms66 ns-64,ms66 ns-64,ms40 ns-38|1|.24|shock
split_wide||kr44,kr56 ar40,kr58 ar50,kr58 ar50|1|.24|shock
split_bounce|kr40|kr50,kr36|4|.15|joy
lunge_side||mr44 tr12,mr48 tr14,nr44 tr-12,nr48 tr-14|1|.28|neutral
lunge_switch||ms44 ns-40,ms0 ns0,ns44 ms-40,ms0 ns0|2|.17|pain
lunge_deep||ms62 ns-54 tp10,ms66 ns-58 tp14,ms62 ns-54 tp10|1|.32|angry
balance_wobble|ns40|tr10 ns50,tr-10 ns30|4|.14|worried
balance_back|ns-40 tp12 ar60|tr6,tr-6|4|.20|worried
balance_tightrope|ar86|ns22 ms-14 tr6,ms22 ns-14 tr-6|3|.26|terror
balance_flamingo|ns62|hi6,hi-6|2|.34|smug
balance_fall_save||ns50 tr14 ar60,ns40 tr20 ar90,ns30 tr-16 ar80,ns0 tr0|1|.18|shock
legs_together_wide||kr22,kr0|5|.12|happy
legs_cross_switch||mr-15 ms10 ns-8,mr0,nr-15 ns10 ms-8,nr0|2|.16|neutral
legs_scissor||ns30 ms-30,ms30 ns-30|5|.13|joy
legs_wiggle||mr10 nr-6,mr-6 nr10|6|.10|derp
legs_jelly|kr10|ns14 ms-14 tr4,ms14 ns-14 tr-4|8|.07|terror
legs_stiff_robot||ns34,ns0,ns0,ms34,ms0,ms0|1|.17|blank
legs_pigeon|kw26|tr4,tr-4|4|.17|blushing
legs_turn_out|kw-34|kr8,kr2|3|.20|derp
legs_twist_heels||kw26,kw-26|5|.13|joy
foot_shake_off||ns34 nr10,ns20 nr20|6|.08|pain
foot_stuck||ns-12 tp14,ns-18 tp20,ns-12 tp10,ns-20 tp22|1|.20|pain
foot_stuck_gum||ns24,ns4,ns28,ns4,ns40 tp-8|1|.18|sus
foot_hurt|ns46|ns52 hn24,ns44 hn24|5|.13|pain
foot_draw_circle||ns26,nr22,ns-20,nr0|2|.20|blushing
foot_drag|ns-24 tp8|ns-28,ns-16|3|.24|sad
foot_test_water||ns30 hn28,ns40 hn28,ns30 hn28,ns0,ns-8|1|.20|worried
foot_test_ice|ar40|ns28 nr4,ns28 nr-4,ns28 nr4,ns0|1|.20|worried
foot_slide_out||ns20,ns36 ms-20 ar50,ns48 ms-30 ar70,ns10|1|.19|shock
foot_scratch_leg|ns14 nr-8|ns22,ns4|5|.12|derp
step_over||ns56,ns60 nr6,ns20,ns0,ms-30,ms56,ms0|1|.18|neutral
step_on_stairs||ns52 tp8,ns52 tp8,ns0,ms52 tp8,ms52 tp8,ms0|1|.17|neutral
step_back_scared||ns-34 tp-8,ns-34 tp-8,ms-34 tp-8,ms-34 tp-8|1|.20|terror
step_forward_brave||ns40 tp4,ns24 ms-14,ns24 ms-14 tp-6|1|.26|angry
gotta_go_dance|mr-12 nr-12|ms16 ns-8 tr5,ns16 ms-8 tr-5|7|.09|worried
hot_floor||ns48,ns0 ms48,ms0 ns48,ns0 ms48|2|.11|scream
bunny_feet||ks14 z.35,z0,ks14 z.35,z0|2|.13|joy
crouch_start|ms40 ns-46 tp26 hn-20|tp30,tp26|2|.28|angry
pedal_bike|as76 tp10|ns60 ms-6,ns20 ms30,ms60 ns-6,ms20 ns30|3|.10|happy
skate_glide|tp12|nr34 ns-24 tr-8,nr0,mr34 ms-24 tr8,mr0|1|.26|joy
"""

FULL = """
spin_fast|ar70|y90,y180,y270,y360|2|.07|joy
spin_ballet|as166 ar6|y90,y180,y270,y360|2|.11|happy
spin_tornado|free ar90|y120 z.4,y240 z.9,y360 z.4|2|.11|scream
spin_dizzy_end||y180 ar60,y360 ar60,y360 tr16 hi18,y360 tr-16 hi-18,y360 tr8 hi10|1|.20|dizzy
spin_jump|free|tp10 as-30 y0,z1.8 y150 as150,z1.8 y270 as150,z0 y360 as40|1|.17|joy
spin_slow_sad|hn28 tp10|y120,y240,y360|1|.44|sad
turn_around_shock||tp-10 as40,y90,y180 as110 aw10,y180 as110 aw10,y360,y360|1|.18|terror
jump_small|free|tp6,z.7,z0|2|.14|happy
jump_star|free|tp12 as-30,z2.2 ar110 kr34,z2.2 ar110 kr34,z0 ar20,z0|1|.16|joy
jump_tuck|free|tp12 as-34,z2 ks70 as80,z2 ks76 as84,z0,z0|1|.16|shock
jump_split|free|tp12 as-34,z2.2 ms64 ns-60 as120,z2.2 ms64 ns-60 as120,z0,z0|1|.16|joy
jump_fist_up|free|tp12 rs-40,z2 rs174 rr-4 ns-26,z2 rs174 rr-4 ns-26,z0 rs60,z0|1|.16|joy
jump_side_side||x.9 z.6 tr8,x.9,x-.9 z.6 tr-8,x-.9|2|.13|joy
jump_forward_back||f.9 z.6 tp6,f.9,f-.9 z.6 tp-6,f-.9|2|.13|happy
jump_scared|free|tp0,z1.2 as150 ar-30 hn-10 kr16,z0 as104 aw30 hn6,as104 aw34 tp6,as104 aw34 tp6|1|.15|terror
jump_bunny|free as70 aw10|tp10 z0,z1 tp0,tp10 z0|3|.13|joy
jump_rope|ar30 as14|z.5 aw20,z0 aw-10|6|.11|happy
jump_heel_click|free|tp8,z1.6 nr36 mr-20 tr-14 ar50,z1.6 nr14 mr14 tr-10 ar50,z0,z0|1|.16|joy
jump_angry|free ar14 hn12|z.7,z0 tp10|5|.12|furious
hop_one_foot|ns44|z.6,z0|5|.13|happy
hop_hurt_foot|ns58 rs60 hn14|z.5 tr6,z0,z.5 tr-6,z0|2|.13|pain
dance_robot_wave||ls90,ls90 lr40,rs0 rr40,rs90,as0|2|.17|blank
dance_twist|as60 aw10|tt34 kw20 tr6,tt-34 kw-20 tr-6|5|.15|joy
dance_wave_arms||as150 ar-20 tr12,as90 tr12,as150 ar-20 tr-12,as90 tr-12|2|.20|joy
dance_monkey||ls140 rs50 tp10 ns14,ls50 rs140 tp-4 ms14|5|.15|joy
dance_chicken|aw30|ar50 tp12 hn-14,ar10 tp0 hn8|6|.12|derp
dance_hip_hop|tp8|ls80 rs-20 tr10 kr14,ls20 rs60 tr-10 kr20,ls-20 rs80 tr10 kr14,ls60 rs20 tr-10 kr20|2|.16|smug
dance_shoot|tp-4|ns54 ls60 rs-30,ns0 ls0 rs0,ns54 nr14 ls60 rs-30,ns0 ls0 rs0|3|.12|joy
dance_swipe_it||ls150 lr-20 rs120 rw60 tr-12,ls60 rs20 tr12|4|.17|smug
dance_egyptian||ls150 lw60 rs40 rw-60 ht40,ls40 lw-60 rs150 rw60 ht-40|3|.26|neutral
dance_country|ar30 aw24|ns40 tr-6,ns0 tr6,ms40 tr6,ms0 tr-6|2|.15|happy
dance_ballroom|ls96 lw-50 rs84 rw40|x.7 tr6 y30,x0 tr0 y0,x-.7 tr-6 y-30,x0 tr0 y0|1|.28|love
dance_rave|as164 ar-20|z.4 as172,z0 as140|6|.11|joy
dance_wiggle_down||tr14 kr10,tr-14 kr18,tr14 kr28,tr-14 kr36,tr14 kr28,tr-14 kr18|1|.16|joy
dance_kick_line|ar84|ns70 tp-6,ns0,ms70 tp-6,ms0|3|.13|joy
dance_shy|hn18 aw20|x.3 tr6 ar8,x-.3 tr-6 ar8|4|.22|blushing
dance_victory_pump||rs170 z.4 tr-6,rs110 tr0,ls170 z.4 tr6,ls110 tr0|3|.13|joy
dance_snake|as174 ar8|tr14 hi-20 x.3,tr-14 hi20 x-.3|4|.20|smug
dance_heart_hands|as168 ar22 aw20|tr10,tr-10|4|.22|love
flip_side|free ar60|tr10 z0,tr120 z2.2,tr250 z2.4,tr360 z0,tr360 ar20|1|.16|joy
flip_double|free|tp14 as-40,z3 tp240 as120,z3.6 tp480 as120,z0 tp720 as40,tp720|1|.20|joy
dive_forward|free|tp20 as-30,f1.4 z1.6 tp70 as170,f2.8 z.6 tp84 as176,f3.4 z0 tp86 as176,f3.4 z0 tp86 as176|1|.18|scream
belly_slide|free tp86 as174 hn-30|f0,f1.2,f2.2,f2.8|1|.18|joy
fly_superman|free|z.4 tp10 as40,z1.4 tp50 as120,z2 tp80 as176 hn-40,z2.2 tp82 as176 hn-40,z2 tp80 as176 hn-40|1|.26|smug
fly_bird|free tp40 hn-24|z1.6 ar100,z2.2 ar40|4|.18|happy
float_sleep|free tp-84|z1.6,z2|2|.44|sleep
hover_scared|free kr10|z.9 ns30 ms-30 ar80,z1.1 ms30 ns-30 ar60|6|.10|terror
lie_down_back|free|tp-30 as30,tp-70 as20,tp-88 ar30,tp-88 ar34,tp-88 ar30|1|.24|sleep
lie_snow_angel|free tp-88|ar80 kr26,ar10 kr2|3|.26|joy
lie_face_down|free|tp30 hn20,tp70 hn10,tp88,tp88,tp88|1|.20|sad
lie_side_pose|free|tr30,tr70 ls150 rs20,tr86 ls160 rs30 rr20,tr86 ls160 rs30 rr26,tr86 ls160 rs30 rr20|1|.26|smug
sit_ups|free ks0|tp-86 as150,tp-20 ks66 as90|4|.28|pain
plank_shake|free tp72 as78 hn-20|tr3,tr-3|12|.07|pain
burpee|free|tp0,tp70 as78,tp70 as78,tp14 as-20,z1.6 as170,z0|1|.19|pain
crawl|free tp64 hn-40|f.4 ls100 rs60 ms30 ns-10,f.8 ls60 rs100 ms-10 ns30,f1.2 ls100 rs60 ms30 ns-10,f1.6 ls60 rs100 ms-10 ns30|1|.22|worried
army_crawl|free tp84 hn-40|f.4 ls160 rs110 tr6,f.8 ls110 rs160 tr-6,f1.2 ls160 rs110 tr6,f1.6 ls110 rs160 tr-6|1|.22|angry
squat|as90|kr30 tp14,kr6 tp0|4|.24|pain
lift_weights|kr14|as60 aw10 tp20,as96 tp4,as168 ar-6 tp-6,as168 ar-6 tp-6,as60 aw10 tp14|1|.26|pain
boxing_dance|as80 aw34|x.3 tr6 ls104 lw10,x.3 tr6,x-.3 tr-6 rs104 rw10,x-.3 tr-6|3|.11|angry
uppercut||tp18 tr10 rs-20 as0,tp-14 rs160 rw20 z.5,tp-14 rs160 rw20 z.4,rs60|1|.17|furious
sword_swing|kr12|as160 aw10 tt24,as60 aw40 tt-34 tp14,as60 aw40 tt-34 tp14,as120 aw-10 tt20|2|.16|angry
bow_and_arrow|ls94 lw-30 tt-20|rs94 rw40,rs94 rw70 rr20,rs94 rw70 rr24,rs110 rw10|1|.28|angry
ninja_pose|ms30 ns-24 tp14|as90 aw40,ls150 rs60 rw30,ls150 rs60 rw30,ls60 rs150 rr-20|1|.24|angry
sneak_freeze||tp18 ns40 as66,tp18 ns0 as66,tp18 ms40 as66,tp0 as30 ht40,tp0 as30 ht40,tp0 as30 ht-40|1|.21|sus
slip_banana|free|ns40 tp-10,z1.2 tp-60 ks40 ar100,z.4 tp-84 ks30 ar90,z0 tp-88 ks10 ar60,tp-88 ks6 ar60|1|.15|scream
trip_recover||f.5 tp34 as100 ns-40,f1 tp40 as120 ms40,f1.3 tp12 ar70,f1.3 tp-8 ar40,f1.3|1|.17|shock
faint|free|tr8 hn-16 rs150 rw20,tr-10 hn-20 rs150 rw20,tp-40 hn-10,tp-88 ar40,tp-88 ar40|1|.24|dizzy
hit_by_wind|as-30 ar30|f-.4 tp30 hn10,f-.8 tp36 hn14,f-1.1 tp28,f-1.1 tp34 hn10|1|.22|scream
pushed_stumble||f-.7 tp-22 as80 ns-30,f-1.3 tp-16 as60 ms-30,f-1.6 tp8 ar40,f-1.6|1|.17|shock
electric_zap|free ar70 kr18|z.3 tt12 hn-20,z.1 tt-12 hn10|9|.055|scream
freeze_pop|free|tp0,as104 aw20 ns40 z.3 hn-10,as104 aw20 ns40 z0 hn-10,as104 aw20 ns40 z0 hn-10,as104 aw20 ns40 z0 hn-10|1|.18|shock
run_away_start|free|tp-14 as-40 ns50,y0 tp-14 as-40 ns50,y180 tp20 ls60 rs-40 ms50,y180 tp20 rs60 ls-40 ns50,y180 tp20 ls60 rs-40 ms50,y360|1|.14|terror
celebrate_wild||z.6 as170 ar-30 ht20,ar80 tr12,z.6 as170 ar-30 ht-20,ar80 tr-12|3|.12|joy
hug_jump|free|tp10 ar80 as40,z1 ar60 as80,z0 as84 aw40,tr8 as84 aw44,tr-8 as84 aw44|1|.18|love
airplane_run||x.8 y20 ar90 tr16 ns20,x0 y0 ar90 ms20,x-.8 y-20 ar90 tr-16 ns20,x0 y0 ar90 ms20|1|.24|joy
elephant|tp30 kr10|rs70 rw40 tr8 ns20,rs40 rw30 tr-8 ms20|4|.22|happy
gorilla|tp22 kr20 hn-16|ls60 lw60 rs100 rw20,ls100 lw20 rs60 rw60|6|.11|furious
penguin|ar26 as-6|tr12 ns10 y8,tr-12 ms10 y-8|5|.15|happy
frog_jump|free|kr34 tp34 as60,z1.6 f.9 tp10 kr10 as120,z0 f1.4 kr34 tp34 as60,z1.6 f.6 tp10 kr10 as120,z0 f0 kr34 tp34 as60|1|.19|derp
monster_scare||tp20 hn20 as30,tp24 hn26 as40,f.8 tp6 as158 ar-36 hn-14,f.8 tp10 as150 ar-30 hn-10,f.8 tp6 as158 ar-36 hn-14|1|.18|evil
"""


def load():
    out = {}
    for part, txt in (("head", HEAD), ("arms", ARMS), ("body", BODY), ("legs", LEGS), ("full", FULL)):
        for line in txt.strip().splitlines():
            if "|" not in line:
                continue
            name, held, steps, reps, dt, face = line.split("|")
            if name in out:
                raise ValueError("animation %r twice" % name)
            out[name] = (part, held, steps.split(","), int(reps), float(dt), face)
    return out
