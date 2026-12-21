# v0 profile: PowerWash raw logs (aggregates only)

Tables finished: 16/16. Not finished: none. Codebook/extras finished: yes.

## 1. Files, header vs schema, columns

| file | MB | rows | cols | header vs schema.sql | newline check | secs |
|---|---|---|---|---|---|---|
| demographics | 0.7 | 11,080 | 9 | match | PASS (newlines 11,081, expected 11,080) | 0.2 |
| exited_game | 12.1 | 105,869 | 10 | match | PASS (newlines 105,870, expected 105,869) | 1.5 |
| game_saved | 1,138.7 | 8,482,454 | 17 | match | PASS (newlines 8,482,455, expected 8,482,454) | 101.9 |
| item_purchased | 39.7 | 306,975 | 8 | match | PASS (newlines 306,976, expected 306,975) | 3.0 |
| job_completed | 23.6 | 155,100 | 10 | match | PASS (newlines 155,101, expected 155,100) | 2.0 |
| job_exited | 36.6 | 240,417 | 11 | match | PASS (newlines 240,418, expected 240,417) | 3.1 |
| job_resumed | 7.0 | 67,682 | 9 | match | PASS (newlines 67,683, expected 67,682) | 0.8 |
| job_started | 18.4 | 176,824 | 8 | match | PASS (newlines 176,825, expected 176,824) | 2.0 |
| mood_reported | 3.7 | 24,107 | 13 | match | PASS (newlines 24,108, expected 24,107) | 0.4 |
| player_logged_in | 7.1 | 113,004 | 4 | match | PASS (newlines 113,005, expected 113,004) | 0.9 |
| study_prompt_answered | 127.8 | 702,209 | 13 | match | PASS (newlines 702,210, expected 702,209) | 10.1 |
| study_reward_claimed | 2.2 | 17,126 | 13 | match | PASS (newlines 17,127, expected 17,126) | 0.3 |
| study_reward_unlocked | 1.6 | 9,623 | 13 | match | PASS (newlines 9,624, expected 9,623) | 0.2 |
| subtask_completed | 3,701.6 | 14,376,699 | 12 | match | PASS (newlines 14,376,700, expected 14,376,699) | 218.1 |
| task_completed | 54.7 | 212,818 | 13 | match | PASS (newlines 212,819, expected 212,818) | 3.4 |
| update_current_state | 2,984.9 | 12,710,590 | 16 | match | PASS (newlines 12,710,591, expected 12,710,590) | 207.8 |

### 1.1 demographics

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 11080 | `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1; `<pid>`=1 |  |
| responses | INTEGER | int | 9.368 | 469 | min 1, p50~44, max 3140 | >1 9,418 |
| logins | INTEGER | int | 0.0 | 134 | min 1, p50~5, max 274 | >1 8,248 |
| first_login | TIMESTAMP | string | 0.0 | 11038 | `2022-08-19 04:58:25`=2; `2022-08-19 00:44:04`=2; `2022-08-20 13:47:42`=2; `2022-08-20 02:45:42`=2; `2022-08-22 16:48:49`=2; `2022-08-18 21:28:16`=2; `2023-02-01 02:46:01`=2; `2023-01-06 15:00:41`=2; `2022-08-18 23:10:03`=2; `2022-08-19 03:25:29`=2 |  |
| last_login | TIMESTAMP | string | 25.56 | 8241 | `2023-01-31 17:31:09`=2; `2023-02-02 03:12:56`=2; `2023-02-03 21:48:34`=2; `2023-01-31 19:47:49`=2; `2023-01-31 18:04:52`=2; `2023-01-31 17:51:07`=2; `2023-02-06 01:38:46`=2; `2023-01-31 23:16:34`=1; `2023-03-04 12:33:53`=1; `2022-09-16 23:31:56`=1 |  |
| country | VARCHAR | string | 3.7 | 39 | `USA`=5,978; `UK`=1,074; `Canada`=576; `Germany`=531; `Australia`=403; `France`=292; `Netherlands`=192; `Japan`=160; `Sweden`=125; `South Korea`=122; `Denmark`=91; `Poland`=81; `Belgium`=74; `Brazil`=73; `Finland`=72; `Russia`=69; `New Zealand`=64; `China`=59; `Singapore`=53; `Norway`=47; `Switzerland`=44; `Ireland`=44; `Taiwan`=43; `Austria`=43; `Czech Republic`=38; `South Africa`=35; `Spain`=32; `Argentina`=32; `Philippines`=30; `Malaysia`=29; `Italy`=25; `Hungary`=23; `Romania`=21; `Ukraine`=18; `Portugal`=18; `Israel`=17; `Mexico`=16; `Iceland`=13; `Thailand`=13 |  |
| age | INTEGER | int | 1.047 | 59 | min 18, p50~26, max 118 | >1 10,964 |
| gender | VARCHAR | string | 0.56 | 60 | `Male`=6,086; `Female`=3,190; `Non-binary`=862; `Transgender`=389; `Prefer not to say`=125; `Other`=86; `Non-binary,Transgender`=40; `Transgender,Female`=36; `Female,Transgender`=27; `Transgender,Male`=24 |  |
| n_demographics | INTEGER | int | 0.0 | 7 | min 1, p50~1, max 16 | >1 247 |

### 1.2 exited_game

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 10834 | `<pid>`=269; `<pid>`=220; `<pid>`=210; `<pid>`=202; `<pid>`=199; `<pid>`=196; `<pid>`=193; `<pid>`=186; `<pid>`=178; `<pid>`=177 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `exited_game`=105,869 |  |
| Time | TIMESTAMP | datetime | 0.0 | 105104 | `2022-09-02 20:56:39`=3; `2022-09-20 17:51:21`=3; `2022-08-22 13:57:05`=2; `2022-08-20 22:22:45`=2; `2022-08-22 22:07:41`=2; `2022-08-21 00:52:58`=2; `2022-08-19 22:47:30`=2; `2022-09-23 23:48:42`=2; `2022-10-19 23:35:17`=2; `2022-10-22 16:39:18`=2 | range 2022-08-18 06:34:51 .. 2023-03-31 13:58:05, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 105171 | `2022-08-22 05:53:14`=3; `2022-08-21 19:57:00`=3; `2022-08-19 02:04:10`=3; `2022-08-20 00:09:11`=3; `2022-08-21 06:35:21`=3; `2023-01-31 17:26:35`=3; `2022-09-26 13:41:25`=2; `2022-08-31 20:01:03`=2; `2022-08-19 23:41:21`=2; `2022-08-21 05:52:58`=2 | range 2022-08-18 13:16:05 .. 2023-03-31 06:23:29, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 7.262 | 39 | min 0, p50~0.342105, max 1 |  |
| CurrentCreditAmount | DOUBLE | float | 0.013 | 45865 | min 0, p50~1336.5, max 9.99999e+09 | >1 103,697 |
| CurrentGameMode | VARCHAR | string | 0.013 | 5 | `Career`=84,782; `None`=7,674; `FreePlay`=7,015; `Special`=5,804; `Challenge`=580 |  |
| CurrentJobName | VARCHAR | string | 7.262 | 60 | `RECREATIONGROUND_PLAYGROUND`=9,774; `SUBURBIA_DETACHEDHOUSE`=6,675; `RESIDENTIALSMALL_BACKYARD`=6,546; `RECREATIONGROUND_SKATEPARK`=6,057; `FIRESTATION_FIRESTATION`=5,552; `RESIDENTIALSMALL_BUNGALOW`=5,057; `SEATEMPLE`=4,712; `SUBWAY_SUBWAYPLATFORM`=4,486; `NATIONALPARK_TREEHOUSE`=3,902; `NATIONALPARK_STORYBOOKHOUSE`=3,195 |  |
| CurrentSessionLength | INTEGER | int | 0.013 | 1077 | min -614, p50~54, max 7310 | negative 5; >1 97,789 |
| LevelProgressionAmount | DOUBLE | float | 7.381 | 68138 | min 0, p50~0.610603, max 1 |  |

### 1.3 game_saved

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 7725 | `<pid>`=43,653; `<pid>`=20,968; `<pid>`=19,436; `<pid>`=19,116; `<pid>`=18,630; `<pid>`=17,587; `<pid>`=15,514; `<pid>`=14,684; `<pid>`=14,531; `<pid>`=14,153 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `game_saved`=8,482,454 |  |
| Time | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 05:35:47 .. 2023-02-03 09:59:20, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 13:08:56 .. 2023-02-03 14:59:20, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 0.0 | 39 | min 0, p50~0.236842, max 1 |  |
| CrouchState | VARCHAR | all-null | 100.0 | 0 | - |  |
| CumulativeTimeSpentInLevel | VARCHAR | all-null | 100.0 | 0 | - |  |
| CurrentCreditAmount | DOUBLE | float | 0.0 | >200000 | min 0, p50~1204.27, max 3.42342e+10 | >1 8,468,401 |
| CurrentExtension | VARCHAR | all-null | 100.0 | 0 | - |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=7,604,436; `Special`=437,191; `FreePlay`=416,478; `Challenge`=24,349 |  |
| CurrentJobName | VARCHAR | string | 0.0 | 60 | `RECREATIONGROUND_PLAYGROUND`=1,122,925; `RESIDENTIALSMALL_BACKYARD`=879,261; `SUBURBIA_DETACHEDHOUSE`=609,195; `RECREATIONGROUND_SKATEPARK`=565,403; `RESIDENTIALSMALL_BUNGALOW`=541,274; `FIRESTATION_FIRESTATION`=501,829; `SEATEMPLE`=356,430; `SUBWAY_SUBWAYPLATFORM`=328,408; `NATIONALPARK_TREEHOUSE`=326,907; `NATIONALPARK_STORYBOOKHOUSE`=296,544 |  |
| CurrentNozzle | VARCHAR | all-null | 100.0 | 0 | - |  |
| CurrentPosition | VARCHAR | all-null | 100.0 | 0 | - |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 1957 | min -1446, p50~54, max 7309 | negative 10; >1 8,361,829 |
| CurrentWasher | VARCHAR | all-null | 100.0 | 0 | - |  |
| LastTaskCompleted | VARCHAR | string | 42.724 | 51 | `WASH_PWVan`=721,686; `WASH_DirtBike`=321,447; `WASH_GolfCart`=306,516; `WASH_VintageCar`=213,460; `WASH_Roundabout`=172,871; `WASH_DetachedHouse`=168,774; `WASH_Stegoslide`=155,417; `WASH_SUV`=136,590; `WASH_PlaygroundFloor`=132,820; `WASH_ShoeHouse`=129,681 |  |
| LevelProgressionAmount | DOUBLE | float | 0.001 | >200000 | min 0, p50~0.522322, max 1 |  |

### 1.4 item_purchased

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 7737 | `<pid>`=801; `<pid>`=710; `<pid>`=675; `<pid>`=652; `<pid>`=580; `<pid>`=550; `<pid>`=542; `<pid>`=509; `<pid>`=442; `<pid>`=423 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `item_purchased`=306,975 |  |
| Time | TIMESTAMP | datetime | 0.0 | 148981 | `2023-02-05 14:18:44`=54; `2023-02-05 14:59:44`=53; `2022-10-13 10:24:40`=52; `2022-08-24 19:54:41`=48; `2023-02-02 20:45:53`=47; `2022-09-08 22:12:47`=46; `2022-09-09 23:30:22`=46; `2023-03-25 09:37:11`=46; `2022-10-13 13:30:18`=46; `2023-02-05 14:59:45`=45 | range 2022-08-18 05:44:45 .. 2023-03-29 02:40:07, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 149118 | `2023-02-05 14:18:44`=54; `2023-02-05 14:59:44`=53; `2022-10-13 14:24:40`=52; `2022-08-25 00:54:41`=50; `2023-02-03 02:45:53`=47; `2022-09-09 05:12:47`=46; `2022-09-09 21:30:22`=46; `2023-03-25 07:37:11`=46; `2022-10-13 17:30:18`=46; `2023-02-05 14:59:45`=45 | range 2022-08-18 13:26:37 .. 2023-03-29 00:38:56, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 3.164 | 39 | min 0, p50~0.5, max 1 |  |
| CurrentCreditAmount | DOUBLE | float | 0.0 | 109240 | min 0, p50~1271, max 3.42342e+10 | >1 305,372 |
| CurrentJobName | VARCHAR | string | 3.164 | 56 | `SEATEMPLE`=23,893; `RESIDENTIALSMALL_BACKYARD`=19,318; `SUBWAY_SUBWAYPLATFORM`=18,441; `RESIDENTIALSMALL_BUNGALOW`=14,027; `RECREATIONGROUND_PLAYGROUND`=13,318; `SUBURBIA_DETACHEDHOUSE`=13,236; `FIRESTATION_FIRESTATION`=11,673; `RECREATIONGROUND_SKATEPARK`=11,200; `SUBURBIA_VINTAGECAR`=10,327; `MANSION_FRONT`=8,450 |  |
| LastItemPurchased | VARCHAR | string | 0.0 | 92 | `CLEANINGLIQUID_METAL_NAME`=44,229; `CLEANINGLIQUID_UNIVERSAL_NAME`=41,098; `CLEANINGLIQUID_STONE_NAME`=30,055; `CLEANINGLIQUID_WOOD_NAME`=27,077; `CLEANINGLIQUID_PLASTIC_NAME`=20,401; `CLEANINGLIQUID_GLASS_NAME`=19,101; `POWERWASHER_BRANDB_MEDIUM_NAME`=6,009; `EXTENSION_BRANDA_LIGHT_LONG_NAME`=5,059; `EXTENSION_BRANDA_LIGHT_SHORT_NAME`=4,928; `POWERWASHER_BRANDA_HEAVY_NAME`=4,633 |  |

### 1.5 job_completed

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 10105 | `<pid>`=566; `<pid>`=319; `<pid>`=315; `<pid>`=282; `<pid>`=274; `<pid>`=241; `<pid>`=217; `<pid>`=217; `<pid>`=213; `<pid>`=207 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `job_completed`=155,100 |  |
| Time | TIMESTAMP | datetime | 0.0 | 152033 | `2022-09-03 14:19:04`=152; `2022-09-03 14:19:05`=101; `2022-09-03 13:36:44`=96; `2022-09-03 14:00:11`=84; `2022-08-20 07:00:28`=72; `2022-09-03 14:00:12`=61; `2022-09-03 13:45:22`=48; `2022-09-03 14:19:06`=48; `2022-10-28 17:55:52`=44; `2022-09-03 14:00:10`=41 | range 2022-08-18 05:41:53 .. 2023-03-29 03:20:06, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 152431 | `2022-09-03 12:19:04`=152; `2022-09-03 12:19:05`=101; `2022-09-03 11:36:44`=96; `2022-09-03 12:00:11`=84; `2022-08-20 11:00:28`=72; `2022-09-03 12:00:12`=61; `2022-09-03 11:45:22`=48; `2022-09-03 12:19:06`=48; `2022-10-28 15:55:52`=44; `2022-09-03 12:00:10`=41 | range 2022-08-18 13:11:53 .. 2023-03-29 00:27:32, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 0.0 | 39 | min 0, p50~0.315789, max 1 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=135,649; `FreePlay`=10,925; `Special`=5,120; `Challenge`=3,406 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 1206 | min -4, p50~59, max 7309 | negative 2; >1 154,524 |
| LastJobCompleted | VARCHAR | string | 0.0 | 60 | `HOME_VAN`=11,532; `RESIDENTIALSMALL_BACKYARD`=8,817; `HOME_DIRTBIKE`=8,081; `RESIDENTIALSMALL_BUNGALOW`=7,508; `RECREATIONGROUND_PLAYGROUND`=6,451; `HOME_GOLFCART`=6,298; `SUBURBIA_DETACHEDHOUSE`=6,019; `NATIONALPARK_SHOEHOUSE`=5,500; `SUBURBIA_VINTAGECAR`=5,238; `RECREATIONGROUND_SKATEPARK`=5,078 |  |
| LastSubtaskCompleted | VARCHAR | string | 0.001 | 5912 | `WASH_PWVan.WASH_PWVan.PowerWashVan`=3,790; `WASH_GolfCart.WASH_GolfCart.Canopy`=1,478; `WASH_SeaTemple.WASH_SeaTemple.PyramidionGem`=1,473; `PowerWashVan`=1,203; `WASH_PennyFarthing.WASH_PennyFarthing.HandleBars`=1,160; `WASH_DirtBike.WASH_DirtBike.Engine`=1,137; `WASH_Bungalow.WASH_Bungalow.RoofBungalow`=1,035; `WASH_SkatePark.WASH_SkatePark.wall_21`=987; `WASH_AlienHatch.WASH_AlienHatch.AlienHatch`=964; `WASH_SkatePark.WASH_SkatePark.SkateParkFloor`=941 |  |
| LastTaskCompleted | VARCHAR | string | 0.111 | 51 | `WASH_PWVan`=12,504; `WASH_Backyard`=9,086; `WASH_DirtBike`=8,821; `WASH_Bungalow`=7,702; `WASH_GolfCart`=6,807; `WASH_DetachedHouse`=6,024; `WASH_ShoeHouse`=5,498; `WASH_VintageCar`=5,399; `WASH_SkatePark`=5,077; `WASH_MotorbikeSidecar`=4,854 |  |

### 1.6 job_exited

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 10478 | `<pid>`=438; `<pid>`=435; `<pid>`=379; `<pid>`=377; `<pid>`=350; `<pid>`=320; `<pid>`=318; `<pid>`=298; `<pid>`=290; `<pid>`=286 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `job_exited`=240,417 |  |
| Time | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 05:45:37 .. 2023-03-29 09:44:28, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 13:12:00 .. 2023-03-29 02:14:02, outside 2022-2023: 0 |
| CurrentCreditAmount | DOUBLE | float | 0.0 | 75351 | min 0, p50~1419.88, max 1e+10 | >1 239,646 |
| CurrentGameMode | VARCHAR | string | 0.0 | 5 | `Career`=206,468; `FreePlay`=18,885; `Special`=10,289; `Challenge`=4,519; `None`=256 |  |
| CurrentJobName | VARCHAR | string | 0.106 | 60 | `RECREATIONGROUND_PLAYGROUND`=17,577; `RESIDENTIALSMALL_BACKYARD`=17,167; `SUBURBIA_DETACHEDHOUSE`=12,768; `RESIDENTIALSMALL_BUNGALOW`=12,312; `RECREATIONGROUND_SKATEPARK`=11,700; `FIRESTATION_FIRESTATION`=10,400; `HOME_DIRTBIKE`=8,335; `NATIONALPARK_STORYBOOKHOUSE`=7,451; `NATIONALPARK_SHOEHOUSE`=7,099; `SUBWAY_SUBWAYPLATFORM`=6,601 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 1322 | min -614, p50~58, max 7310 | negative 10; >1 236,646 |
| LastSubtaskCompleted | VARCHAR | string | 2.412 | 7637 | `WASH_PWVan.WASH_PWVan.PowerWashVan`=3,912; `WASH_GolfCart.WASH_GolfCart.Canopy`=1,524; `PowerWashVan`=1,243; `WASH_DirtBike.WASH_DirtBike.Engine`=1,205; `WASH_PennyFarthing.WASH_PennyFarthing.HandleBars`=1,177; `WASH_Bungalow.WASH_Bungalow.RoofBungalow`=1,109; `WASH_SkatePark.WASH_SkatePark.wall_21`=1,043; `WASH_SkatePark.WASH_SkatePark.SkateParkFloor`=1,028; `WASH_AlienHatch.WASH_AlienHatch.AlienHatch`=1,008; `WASH_ShoeHouse.WASH_ShoeHouse.Sole`=955 |  |
| LastTaskCompleted | VARCHAR | string | 17.094 | 51 | `WASH_PWVan`=17,339; `WASH_DirtBike`=11,289; `WASH_Backyard`=9,882; `WASH_GolfCart`=9,696; `WASH_Bungalow`=8,910; `WASH_DetachedHouse`=7,712; `WASH_VintageCar`=7,520; `WASH_ShoeHouse`=6,755; `WASH_MotorbikeSidecar`=5,871; `WASH_SUV`=5,763 |  |
| LevelProgressionAmount | DOUBLE | float | 6.715 | 76682 | min 0, p50~0, max 1 |  |

### 1.7 job_resumed

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 7140 | `<pid>`=154; `<pid>`=136; `<pid>`=133; `<pid>`=129; `<pid>`=119; `<pid>`=114; `<pid>`=109; `<pid>`=108; `<pid>`=102; `<pid>`=100 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `job_resumed`=67,682 |  |
| Time | TIMESTAMP | datetime | 0.0 | 67365 | `2022-08-28 10:50:26`=2; `2022-08-30 11:44:43`=2; `2022-09-02 13:20:00`=2; `2022-09-17 14:48:43`=2; `2023-03-22 22:08:27`=2; `2022-08-19 14:08:07`=2; `2022-08-22 15:50:16`=2; `2022-10-16 21:09:26`=2; `2023-02-16 17:12:46`=2; `2022-08-19 21:41:18`=2 | range 2022-08-18 08:09:16 .. 2023-03-29 00:36:57, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 67412 | `2022-08-19 23:20:44`=2; `2022-09-16 23:32:18`=2; `2022-09-02 12:20:00`=2; `2022-09-01 00:34:47`=2; `2022-08-21 15:24:05`=2; `2022-09-17 18:48:43`=2; `2022-08-22 20:32:11`=2; `2023-03-22 21:08:27`=2; `2022-08-23 17:49:42`=2; `2022-08-21 23:50:19`=2 | range 2022-08-18 13:23:09 .. 2023-03-28 20:00:07, outside 2022-2023: 0 |
| CurrentGameMode | VARCHAR | string | 0.0 | 1 | `Career`=67,682 |  |
| CurrentJobName | VARCHAR | string | 0.0 | 38 | `RECREATIONGROUND_PLAYGROUND`=8,927; `SUBURBIA_DETACHEDHOUSE`=5,645; `RECREATIONGROUND_SKATEPARK`=5,431; `FIRESTATION_FIRESTATION`=5,101; `SUBWAY_SUBWAYPLATFORM`=3,991; `RESIDENTIALSMALL_BACKYARD`=3,948; `SEATEMPLE`=3,774; `NATIONALPARK_TREEHOUSE`=3,418; `RESIDENTIALSMALL_BUNGALOW`=3,248; `NATIONALPARK_STORYBOOKHOUSE`=2,566; `FAIRGROUND_BIGWHEEL`=1,956; `COUNTRYSIDE_TEMPLE`=1,934; `FAIRGROUND_MERRYGOROUND`=1,934; `NATIONALPARK_SHOEHOUSE`=1,821; `FAIRGROUND_HELTERSKELTER`=1,477; `SUBWAY_SUBWAYWASHROOM`=1,467; `MARINA_FISHINGBOAT`=1,353; `FIRESTATION_FIREHELICOPTER`=1,136; `AIRPORT_PRIVATEJET`=1,009; `SUBURBIA_CAMPERVAN`=932; `FIRESTATION_FIRETRUCK`=730; `FAIRGROUND_FORTUNETELLERCARAVAN`=693; `SUBURBIA_VINTAGECAR`=693; `MANSION_FRONT`=646; `DESERT_ANCIENTSTATUE`=580; `HOME_DRILL`=461; `HANGAR_MONSTERTRUCK`=459; `MANSION_FROLICBOAT`=444; `DESERT_ANCIENTHAND`=425; `HOME_VAN`=340; `DESERT_UFO`=297; `HANGAR_STUNTPLANE`=224; `RESIDENTIALSMALL_RACINGCAR`=194; `HOME_DIRTBIKE`=123; `HOME_MOTORBIKESIDECAR`=112; `HOME_GOLFCART`=100; `HOME_PENNYFARTHING`=54; `HOME_SUV`=39 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 484 | min 0, p50~0, max 1345 | >1 12,247 |
| LastJobCompleted | VARCHAR | string | 91.648 | 55 | `HOME_GOLFCART`=591; `HOME_DIRTBIKE`=445; `MARS_MARSROVER`=410; `HOME_MOTORBIKESIDECAR`=328; `SUBURBIA_VINTAGECAR`=296; `RESIDENTIALSMALL_RACINGCAR`=274; `HOME_PENNYFARTHING`=259; `RESIDENTIALSMALL_BUNGALOW`=247; `HOME_VAN`=246; `NATIONALPARK_SHOEHOUSE`=230 |  |
| LevelProgressionAmount | DOUBLE | float | 0.0 | 63129 | min 0, p50~0.424172, max 1 |  |

### 1.8 job_started

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 10489 | `<pid>`=418; `<pid>`=396; `<pid>`=368; `<pid>`=309; `<pid>`=303; `<pid>`=284; `<pid>`=271; `<pid>`=264; `<pid>`=263; `<pid>`=260 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `job_started`=176,824 |  |
| Time | TIMESTAMP | datetime | 0.0 | 174003 | `2022-08-25 01:33:10`=4; `2022-08-24 20:52:17`=4; `2023-02-03 21:37:08`=3; `2022-08-25 16:41:29`=3; `2022-09-06 22:31:28`=3; `2022-08-21 20:16:13`=3; `2022-08-20 18:18:32`=3; `2022-08-19 21:46:10`=3; `2022-08-21 17:12:34`=3; `2022-09-04 16:08:46`=3 | range 2022-08-18 05:35:28 .. 2023-03-29 03:20:29, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 174502 | `2022-08-28 21:23:36`=3; `2022-08-19 11:07:31`=3; `2022-08-22 13:43:44`=3; `2022-08-19 01:59:29`=3; `2022-08-24 02:08:41`=3; `2022-09-18 01:46:52`=3; `2022-08-18 20:50:18`=3; `2022-08-19 20:32:41`=3; `2022-09-03 00:41:03`=3; `2022-08-30 19:29:52`=3 | range 2022-08-18 13:08:21 .. 2023-03-29 00:33:56, outside 2022-2023: 0 |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=141,722; `FreePlay`=19,393; `Special`=11,153; `Challenge`=4,556 |  |
| CurrentJobName | VARCHAR | string | 0.0 | 60 | `HOME_VAN`=13,088; `RESIDENTIALSMALL_BACKYARD`=11,077; `RESIDENTIALSMALL_BUNGALOW`=8,358; `HOME_DIRTBIKE`=8,209; `RECREATIONGROUND_PLAYGROUND`=8,097; `SUBURBIA_DETACHEDHOUSE`=6,594; `HOME_GOLFCART`=6,394; `RECREATIONGROUND_SKATEPARK`=5,947; `NATIONALPARK_SHOEHOUSE`=5,692; `SUBURBIA_VINTAGECAR`=5,420 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 1192 | min -26, p50~36, max 7232 | negative 8; >1 139,453 |
| LastJobCompleted | VARCHAR | string | 27.517 | 60 | `HOME_VAN`=11,004; `RESIDENTIALSMALL_BACKYARD`=7,200; `HOME_DIRTBIKE`=6,909; `RESIDENTIALSMALL_BUNGALOW`=6,098; `RECREATIONGROUND_PLAYGROUND`=5,301; `HOME_GOLFCART`=5,179; `NATIONALPARK_SHOEHOUSE`=4,920; `SUBURBIA_DETACHEDHOUSE`=4,739; `SUBURBIA_VINTAGECAR`=4,219; `RECREATIONGROUND_SKATEPARK`=4,034 |  |

### 1.9 mood_reported

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 5851 | `<pid>`=77; `<pid>`=73; `<pid>`=72; `<pid>`=59; `<pid>`=58; `<pid>`=56; `<pid>`=55; `<pid>`=51; `<pid>`=51; `<pid>`=48 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `mood_reported`=24,107 |  |
| Time | TIMESTAMP | datetime | 0.0 | 23975 | `2022-08-21 20:00:54`=3; `2022-08-18 14:58:16`=3; `2022-08-18 12:39:34`=3; `2022-08-19 13:14:45`=2; `2022-08-20 21:00:07`=2; `2022-08-19 22:34:51`=2; `2022-08-20 20:09:05`=2; `2022-08-18 17:47:31`=2; `2022-08-28 17:51:17`=2; `2022-08-18 17:15:20`=2 | range 2022-08-18 05:42:31 .. 2023-03-28 22:54:46, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 23972 | `2022-08-25 22:06:29`=3; `2022-08-19 18:14:45`=2; `2022-08-19 21:15:25`=2; `2022-08-21 01:09:05`=2; `2022-08-18 20:19:24`=2; `2022-08-27 13:46:31`=2; `2022-08-22 13:37:39`=2; `2022-08-18 22:30:58`=2; `2022-08-18 21:15:20`=2; `2022-08-19 02:04:11`=2 | range 2022-08-18 13:09:48 .. 2023-03-28 21:54:46, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 18.816 | 39 | min 0, p50~0.105263, max 1 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 5 | `Career`=18,495; `None`=4,536; `Special`=796; `FreePlay`=255; `Challenge`=25 |  |
| CurrentJobName | VARCHAR | string | 18.816 | 53 | `RESIDENTIALSMALL_BACKYARD`=2,883; `HOME_VAN`=2,801; `RECREATIONGROUND_PLAYGROUND`=2,770; `RESIDENTIALSMALL_BUNGALOW`=1,751; `SUBURBIA_DETACHEDHOUSE`=1,656; `RECREATIONGROUND_SKATEPARK`=1,323; `FIRESTATION_FIRESTATION`=946; `NATIONALPARK_STORYBOOKHOUSE`=677; `NATIONALPARK_SHOEHOUSE`=595; `HOME_DIRTBIKE`=456 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 658 | min -11, p50~34, max 2207 | negative 1; >1 19,692 |
| LastSubtaskCompleted | VARCHAR | string | 24.035 | 3327 | `WASH_PWVan.WASH_PWVan.PowerWashVan`=472; `PowerWashVan`=227; `WASH_PWVan.WASH_PWVan.Bumper_0`=140; `WASH_PWVan.WASH_PWVan.WingMirror_0`=102; `WASH_PWVan.WASH_PWVan.Window_1`=99; `WASH_Bungalow.WASH_Bungalow.RoofBungalow`=97; `WASH_PWVan.WASH_PWVan.WingMirror_1`=94; `Window_1`=84; `WingMirror_0`=77; `WASH_PWVan.WASH_PWVan.Windscreen`=76 |  |
| LastTaskCompleted | VARCHAR | string | 41.739 | 51 | `WASH_PWVan`=3,081; `WASH_Backyard`=1,124; `WASH_DirtBike`=948; `WASH_Bungalow`=860; `WASH_GolfCart`=807; `WASH_DetachedHouse`=653; `WASH_VintageCar`=589; `WASH_ShoeHouse`=459; `WASH_ClimbingFrame`=388; `WASH_PlaygroundFloor`=361 |  |
| LevelProgressionAmount | DOUBLE | float | 18.841 | 11510 | min 0, p50~0.742698, max 1 |  |
| LastStudyPromptType | VARCHAR | string | 0.0 | 1 | `Wellbeing`=24,107 |  |
| response | DOUBLE | float | 0.0 | 958 | min 1, p50~789.5, max 1000 | >1 23,991 |

### 1.10 player_logged_in

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 11080 | `<pid>`=274; `<pid>`=245; `<pid>`=221; `<pid>`=217; `<pid>`=211; `<pid>`=210; `<pid>`=206; `<pid>`=201; `<pid>`=195; `<pid>`=189 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `player_logged_in`=113,004 |  |
| Time | TIMESTAMP | datetime | 0.0 | 112099 | `2022-08-23 10:30:02`=3; `2022-09-03 16:51:29`=3; `2022-09-11 14:30:14`=3; `2022-08-25 15:32:13`=3; `2022-08-22 20:01:53`=3; `2022-08-18 23:08:45`=3; `2022-08-22 17:38:45`=3; `2022-08-19 20:55:53`=3; `2023-02-01 18:16:13`=2; `2022-08-20 19:59:24`=2 | range 2022-08-18 05:32:03 .. 2023-03-31 13:57:34, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 112228 | `2022-08-23 23:56:54`=3; `2022-08-24 23:52:58`=3; `2023-01-31 18:39:24`=3; `2022-08-18 21:58:17`=3; `2022-08-18 17:26:46`=3; `2022-08-18 23:38:17`=2; `2022-08-23 09:37:24`=2; `2022-10-01 02:34:49`=2; `2022-10-21 20:28:24`=2; `2023-02-12 06:18:50`=2 | range 2022-08-18 13:06:56 .. 2023-03-31 06:23:01, outside 2022-2023: 0 |

### 1.11 study_prompt_answered

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 9622 | `<pid>`=3,158; `<pid>`=1,821; `<pid>`=1,703; `<pid>`=1,496; `<pid>`=1,482; `<pid>`=1,085; `<pid>`=1,067; `<pid>`=1,050; `<pid>`=1,042; `<pid>`=1,014 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `study_prompt_answered`=702,209 |  |
| Time | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 05:41:20 .. 2023-03-29 03:26:15, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 13:15:17 .. 2023-03-29 00:41:26, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 3.452 | 39 | min 0, p50~0.394737, max 1 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=605,444; `FreePlay`=36,579; `Special`=35,946; `None`=24,240 |  |
| CurrentJobName | VARCHAR | string | 3.452 | 42 | `RECREATIONGROUND_PLAYGROUND`=72,483; `RESIDENTIALSMALL_BACKYARD`=49,767; `RECREATIONGROUND_SKATEPARK`=47,153; `SUBURBIA_DETACHEDHOUSE`=46,648; `FIRESTATION_FIRESTATION`=45,288; `SEATEMPLE`=34,720; `SUBWAY_SUBWAYPLATFORM`=32,503; `RESIDENTIALSMALL_BUNGALOW`=31,516; `NATIONALPARK_TREEHOUSE`=30,866; `NATIONALPARK_STORYBOOKHOUSE`=26,619; `NATIONALPARK_SHOEHOUSE`=18,374; `COUNTRYSIDE_TEMPLE`=16,959; `FAIRGROUND_MERRYGOROUND`=16,900; `FAIRGROUND_BIGWHEEL`=15,587; `SUBWAY_SUBWAYWASHROOM`=15,097; `FAIRGROUND_HELTERSKELTER`=14,681; `RECREATIONGROUND_MINIGOLF`=14,470; `RECREATIONGROUND_FOUNTAIN`=13,740; `MARINA_FISHINGBOAT`=12,867; `FIRESTATION_FIREHELICOPTER`=12,189; `SUBURBIA_CAMPERVAN`=10,524; `AIRPORT_PRIVATEJET`=9,128; `FIRESTATION_FIRETRUCK`=8,974; `SUBURBIA_VINTAGECAR`=8,088; `FAIRGROUND_FORTUNETELLERCARAVAN`=8,056; `DESERT_ANCIENTSTATUE`=7,029; `DESERT_ANCIENTHAND`=6,335; `DESERT_STEAMLOCOMOTIVE`=5,962; `MANSION_FROLICBOAT`=5,706; `HANGAR_MONSTERTRUCK`=5,441; `MANSION_FRONT`=5,439; `DESERT_UFO`=4,622; `HOME_DRILL`=4,405; `HOME_VAN`=4,403; `RESIDENTIALSMALL_RACINGCAR`=3,659; `HANGAR_STUNTPLANE`=2,632; `HOME_MOTORBIKESIDECAR`=1,806; `MARS_MARSROVER`=1,774; `HOME_DIRTBIKE`=1,680; `HOME_GOLFCART`=1,391; `HOME_SUV`=1,277; `HOME_PENNYFARTHING`=1,211 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 1504 | min -26, p50~44, max 7309 | negative 7; >1 678,978 |
| LastSubtaskCompleted | VARCHAR | string | 4.338 | 8288 | `WASH_Bungalow.WASH_Bungalow.Chimney`=1,812; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorYellowCircle_2`=1,321; `WASH_DetachedHouse.WASH_AmericanHouse.ChimneyTop`=1,292; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorYellowCircle_1`=1,196; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorGreenCircle`=1,140; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorEdge`=1,133; `Chimney`=1,106; `WASH_SkatePark.WASH_SkatePark.GalleryFloor`=1,072; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorYellow_1`=1,062; `Bench`=1,057 |  |
| LastTaskCompleted | VARCHAR | string | 49.157 | 51 | `WASH_PWVan`=39,691; `WASH_GolfCart`=20,489; `WASH_VintageCar`=17,086; `WASH_DirtBike`=16,495; `WASH_DetachedHouse`=12,852; `WASH_SUV`=11,615; `WASH_Roundabout`=10,376; `WASH_ShoeHouse`=10,184; `WASH_Stegoslide`=9,533; `WASH_Drill`=9,489 |  |
| LevelProgressionAmount | DOUBLE | float | 3.452 | >200000 | min 0, p50~0.546749, max 1 |  |
| LastStudyPromptType | VARCHAR | string | 0.0 | 6 | `Wellbeing`=177,802; `Enjoyment`=154,152; `Focus`=153,453; `Autonomy`=72,529; `Immersion`=72,298; `Competence`=71,975 |  |
| response | DOUBLE | float | 4.083 | 1000 | min 1, p50~851, max 1000 | >1 672,126 |

### 1.12 study_reward_claimed

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 3926 | `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5; `<pid>`=5 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `study_reward_claimed`=17,126 |  |
| Time | TIMESTAMP | datetime | 0.0 | 15433 | `2023-01-31 11:31:30`=4; `2023-02-17 09:25:45`=4; `2023-02-03 17:00:47`=4; `2023-01-31 20:28:36`=4; `2023-01-31 12:59:25`=4; `2023-01-31 14:47:22`=4; `2023-01-31 22:40:27`=4; `2023-01-31 18:15:08`=4; `2023-01-31 23:06:38`=3; `2023-01-31 11:31:29`=3 | range 2023-01-31 09:20:45 .. 2023-03-30 22:06:52, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 15434 | `2023-01-31 18:31:01`=5; `2023-01-31 17:31:30`=4; `2023-02-17 17:25:45`=4; `2023-02-01 04:01:51`=4; `2023-02-03 22:00:47`=4; `2023-01-31 20:10:20`=4; `2023-02-03 01:49:02`=4; `2023-01-31 23:15:08`=4; `2023-02-01 04:06:38`=3; `2023-01-31 17:31:29`=3 | range 2023-01-31 17:13:21 .. 2023-03-31 02:06:52, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 55.512 | 39 | min 0, p50~0.184211, max 1 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 5 | `None`=9,507; `Career`=7,222; `Special`=270; `FreePlay`=122; `Challenge`=5 |  |
| CurrentJobName | VARCHAR | string | 55.512 | 43 | `RECREATIONGROUND_PLAYGROUND`=1,363; `SUBURBIA_DETACHEDHOUSE`=984; `RECREATIONGROUND_SKATEPARK`=937; `FIRESTATION_FIRESTATION`=794; `RESIDENTIALSMALL_BUNGALOW`=584; `NATIONALPARK_STORYBOOKHOUSE`=495; `NATIONALPARK_SHOEHOUSE`=446; `SUBURBIA_VINTAGECAR`=231; `SUBURBIA_CAMPERVAN`=157; `FIRESTATION_FIRETRUCK`=144; `FIRESTATION_FIREHELICOPTER`=144; `HOME_GOLFCART`=143; `FAIRGROUND_MERRYGOROUND`=120; `RESIDENTIALSMALL_RACINGCAR`=111; `RECREATIONGROUND_MINIGOLF`=101; `RECREATIONGROUND_FOUNTAIN`=99; `NATIONALPARK_TREEHOUSE`=87; `HOME_MOTORBIKESIDECAR`=79; `MANSION_FRONT`=71; `HOME_SUV`=70; `RESIDENTIALSMALL_BACKYARD`=68; `DESERT_STEAMLOCOMOTIVE`=44; `COUNTRYSIDE_TEMPLE`=39; `HOME_PENNYFARTHING`=36; `SUBWAY_SUBWAYWASHROOM`=30; `HOME_DRILL`=29; `HOME_DIRTBIKE`=29; `SEATEMPLE`=27; `MARS_MARSROVER`=26; `SUBWAY_SUBWAYPLATFORM`=25; `HOME_VAN`=20; `FAIRGROUND_HELTERSKELTER`=13; `FAIRGROUND_BIGWHEEL`=12; `DESERT_ANCIENTHAND`=10; `AIRPORT_PRIVATEJET`=10; `MANSION_FROLICBOAT`=9; `DESERT_ANCIENTSTATUE`=8; `HANGAR_MONSTERTRUCK`=6; `MARINA_FISHINGBOAT`=5; `FAIRGROUND_FORTUNETELLERCARAVAN`=5; `WATER_HOME_VAN`=4; `DESERT_UFO`=3; `TIME_HOME_DIRTBIKE`=1 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 583 | min 0, p50~1, max 1439 | >1 8,066 |
| LastStudyPromptType | VARCHAR | string | 41.457 | 6 | `Wellbeing`=3,712; `Competence`=1,281; `Focus`=1,272; `Enjoyment`=1,266; `Immersion`=1,257; `Autonomy`=1,238 |  |
| LastSubtaskCompleted | VARCHAR | string | 55.781 | 1387 | `wall_21`=91; `SkateParkFloor`=80; `TowerTrim_4`=70; `Bench`=68; `Sole`=65; `WoodenTrim_14`=64; `Chimney`=61; `RoofBungalow`=59; `Gutter_3`=59; `Driveway`=56 |  |
| LastTaskCompleted | VARCHAR | string | 64.551 | 51 | `WASH_DetachedHouse`=528; `WASH_VintageCar`=467; `WASH_GolfCart`=446; `WASH_Bungalow`=392; `WASH_ShoeHouse`=363; `WASH_SkatePark`=291; `WASH_StoryBookCottage`=283; `WASH_ClimbingFrame`=280; `WASH_SUV`=268; `WASH_FireStation`=203 |  |
| LevelProgressionAmount | DOUBLE | float | 55.512 | 4648 | min 0, p50~0.802175, max 1 |  |
| RewardId | VARCHAR | int | 0.0 | 5 | min -2.00773e+09, p50~-2.00773e+09, max 1.20765e+09 | negative 14,040; >1 3,086 |

### 1.13 study_reward_unlocked

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 2340 | `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15; `<pid>`=15 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `study_reward_unlocked`=9,623 |  |
| Time | TIMESTAMP | datetime | 0.0 | 9006 | `2023-02-01 14:23:15`=5; `2023-02-13 10:10:31`=5; `2023-02-07 18:56:15`=5; `2023-02-13 15:01:56`=5; `2023-03-14 23:49:31`=5; `2023-02-13 21:20:34`=5; `2023-02-01 09:53:05`=4; `2023-02-28 22:40:40`=4; `2023-02-13 23:53:45`=4; `2023-02-04 17:15:39`=4 | range 2023-01-31 11:52:22 .. 2023-03-29 17:45:07, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | 9013 | `2023-02-01 22:23:15`=5; `2023-02-13 09:10:31`=5; `2023-02-07 23:56:15`=5; `2023-02-13 20:01:56`=5; `2023-03-15 03:49:31`=5; `2023-02-14 02:20:34`=5; `2023-02-01 08:53:05`=4; `2023-03-01 02:40:40`=4; `2023-02-14 02:53:45`=4; `2023-02-04 17:15:39`=4 | range 2023-01-31 17:38:39 .. 2023-03-29 14:45:07, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 4.25 | 37 | min 0, p50~0.184211, max 1 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=8,764; `None`=409; `Special`=323; `FreePlay`=127 |  |
| CurrentJobName | VARCHAR | string | 4.25 | 41 | `RECREATIONGROUND_PLAYGROUND`=1,963; `SUBURBIA_DETACHEDHOUSE`=1,277; `RECREATIONGROUND_SKATEPARK`=1,162; `FIRESTATION_FIRESTATION`=1,006; `RESIDENTIALSMALL_BUNGALOW`=768; `NATIONALPARK_STORYBOOKHOUSE`=636; `NATIONALPARK_SHOEHOUSE`=551; `SUBURBIA_VINTAGECAR`=215; `FIRESTATION_FIRETRUCK`=169; `SUBURBIA_CAMPERVAN`=157; `FAIRGROUND_MERRYGOROUND`=152; `FIRESTATION_FIREHELICOPTER`=144; `RECREATIONGROUND_FOUNTAIN`=122; `RECREATIONGROUND_MINIGOLF`=118; `RESIDENTIALSMALL_BACKYARD`=113; `NATIONALPARK_TREEHOUSE`=87; `RESIDENTIALSMALL_RACINGCAR`=71; `DESERT_STEAMLOCOMOTIVE`=59; `MANSION_FRONT`=59; `HOME_MOTORBIKESIDECAR`=47; `HOME_SUV`=32; `SUBWAY_SUBWAYWASHROOM`=30; `COUNTRYSIDE_TEMPLE`=27; `SEATEMPLE`=26; `HOME_GOLFCART`=26; `HOME_DIRTBIKE`=25; `MARS_MARSROVER`=24; `SUBWAY_SUBWAYPLATFORM`=23; `HOME_VAN`=19; `HOME_DRILL`=18; `FAIRGROUND_BIGWHEEL`=15; `HOME_PENNYFARTHING`=14; `FAIRGROUND_HELTERSKELTER`=13; `AIRPORT_PRIVATEJET`=11; `DESERT_ANCIENTSTATUE`=11; `HANGAR_MONSTERTRUCK`=7; `DESERT_ANCIENTHAND`=5; `FAIRGROUND_FORTUNETELLERCARAVAN`=4; `MARINA_FISHINGBOAT`=4; `MANSION_FROLICBOAT`=2; `DESERT_UFO`=2 |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 573 | min 0, p50~55, max 1435 | >1 9,200 |
| LastStudyPromptType | VARCHAR | string | 10.122 | 6 | `Wellbeing`=1,659; `Autonomy`=1,469; `Enjoyment`=1,394; `Immersion`=1,389; `Focus`=1,371; `Competence`=1,367 |  |
| LastSubtaskCompleted | VARCHAR | string | 5.03 | 1536 | `Bench`=115; `Chimney`=97; `Gutter_3`=79; `Wall_00`=72; `Bin`=61; `Gutter_0`=61; `FloorYellowCircle_2`=60; `Gutter_1`=59; `FloorGreenCircle`=57; `FloorYellowCircle_1`=50 |  |
| LastTaskCompleted | VARCHAR | string | 38.751 | 50 | `WASH_GolfCart`=607; `WASH_VintageCar`=533; `WASH_DetachedHouse`=407; `WASH_DirtBike`=348; `WASH_SUV`=303; `WASH_Roundabout`=297; `WASH_MotorbikeSidecar`=277; `WASH_ShoeHouse`=276; `WASH_Stegoslide`=255; `WASH_Bench_02`=189; `WASH_Bungalow`=186; `WASH_PlaygroundFloor`=180; `WASH_StoryBookCottage`=163; `WASH_80sRacingCar`=146; `WASH_Bench`=136; `WASH_SkatePark`=126; `WASH_FireTruck`=120; `WASH_Bench_01`=117; `WASH_CamperVan`=111; `WASH_Mansion`=108; `WASH_ClimbingFrame`=96; `WASH_PWVan`=94; `WASH_Bin`=89; `WASH_Bin_01`=87; `WASH_PennyFarthing`=82; `WASH_Backyard`=82; `WASH_FireStation`=73; `WASH_MarsRover`=66; `WASH_FireHelicopter`=66; `WASH_AlienHatch`=55; `WASH_Drill`=45; `WASH_MerryGoRound`=34; `WASH_Temple`=21; `WASH_SteamLocomotive`=18; `WASH_Fountain`=12; `WASH_MonsterTruck`=12; `WASH_SubwayWashroom`=10; `WASH_HelterSkelter`=10; `WASH_FortuneTellerCaravan`=8; `WASH_UFO`=7; `WASHABLE`=6; `WASH_TreeHouse`=6; `WASH_BigWheel_01`=6; `WASH_AncientHand`=5; `WASH_StuntPlane`=5; `WASH_FrolicBoat`=4; `WASH_SeaTemple`=4; `WASH_SubwayPlatform`=3; `WASH_Marina_FishingBoat`=2; `WASH_PrivateJet`=1 |  |
| LevelProgressionAmount | DOUBLE | float | 4.25 | 8594 | min 0, p50~0.543607, max 1 |  |
| RewardId | VARCHAR | int | 0.0 | 5 | min -2.00773e+09, p50~-2.00773e+09, max 1.20765e+09 | negative 8,030; >1 1,593 |

### 1.14 subtask_completed

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 10432 | `<pid>`=45,215; `<pid>`=37,867; `<pid>`=31,893; `<pid>`=27,857; `<pid>`=27,364; `<pid>`=23,517; `<pid>`=20,735; `<pid>`=20,716; `<pid>`=20,014; `<pid>`=19,548 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `subtask_completed`=14,376,699 |  |
| Time | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 05:35:38 .. 2023-03-29 03:29:09, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 13:08:49 .. 2023-03-29 00:45:55, outside 2022-2023: 0 |
| CrouchState | VARCHAR | string | 0.0 | 3 | `Standing`=11,584,361; `Laying`=1,953,124; `Crouching`=839,177 |  |
| CurrentExtension | VARCHAR | string | 0.0 | 16 | `EXTENSION_BRANDA_PROFESSIONAL_STUBBY_NAME`=2,532,242; `EXTENSION_BRANDA_LIGHT_STUBBY_NAME`=2,365,869; `EXTENSION_BRANDA_HEAVY_STUBBY_NAME`=2,117,826; `EXTENSION_BRANDB_MEDIUM_STUBBY_NAME`=1,636,921; `EXTENSION_BRANDA_PROFESSIONAL_SHORT_NAME`=1,110,532; `EXTENSION_BRANDA_HEAVY_SHORT_NAME`=889,751; `EXTENSION_BRANDA_HEAVY_LONG_NAME`=700,387; `EXTENSION_BRANDB_MEDIUM_SHORT_NAME`=650,956; `EXTENSION_BRANDA_PROFESSIONAL_LONG_NAME`=517,622; `EXTENSION_BRANDA_PROFESSIONAL_EXTRALONG_NAME`=465,660; `EXTENSION_BRANDB_MEDIUM_LONG_NAME`=460,138; `EXTENSION_BRANDA_LIGHT_SHORT_NAME`=357,289; `EXTENSION_BRANDA_HEAVY_EXTRALONG_NAME`=263,822; `EXTENSION_BRANDA_LIGHT_LONG_NAME`=254,837; `EXTENSION_BRANDB_MEDIUM_EXTRALONG_NAME`=32,616; `EXTENSION_BRANDA_LIGHT_EXTRALONG_NAME`=20,194 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=12,357,308; `FreePlay`=1,082,354; `Special`=781,335; `Challenge`=155,702 |  |
| CurrentNozzle | VARCHAR | string | 0.0 | 25 | `NOZZLE_BRANDA_PROFESSIONAL_15DEGREE_NAME`=2,702,433; `NOZZLE_BRANDA_HEAVY_15DEGREE_NAME`=2,676,399; `NOZZLE_BRANDA_LIGHT_15DEGREE_NAME`=2,136,121; `NOZZLE_BRANDB_MEDIUM_15DEGREE_NAME`=1,867,084; `NOZZLE_BRANDA_PROFESSIONAL_25DEGREE_NAME`=693,946; `NOZZLE_BRANDA_PROFESSIONAL_TRIPLE_NAME`=693,771; `NOZZLE_BRANDA_HEAVY_25DEGREE_NAME`=621,168; `NOZZLE_BRANDB_MEDIUM_25DEGREE_NAME`=465,585; `NOZZLE_BRANDA_LIGHT_25DEGREE_NAME`=349,314; `NOZZLE_BRANDA_HEAVY_0DEGREE_NAME`=255,029; `NOZZLE_BRANDA_PROFESSIONAL_40DEGREE_NAME`=241,689; `NOZZLE_BRANDA_LIGHT_0DEGREE_NAME`=237,388; `NOZZLE_BRANDA_HEAVY_TURBO_NAME`=200,824; `NOZZLE_BRANDA_LIGHT_40DEGREE_NAME`=176,680; `NOZZLE_BRANDB_MEDIUM_0DEGREE_NAME`=152,101; `NOZZLE_BRANDA_HEAVY_40DEGREE_NAME`=134,836; `NOZZLE_BRANDB_MEDIUM_40DEGREE_NAME`=122,020; `NOZZLE_BRANDB_MEDIUM_TURBO_NAME`=120,449; `NOZZLE_BRANDA_PROFESSIONAL_SOAP_NAME`=116,180; `NOZZLE_BRANDA_PROFESSIONAL_0DEGREE_NAME`=105,265; `NOZZLE_BRANDA_HEAVY_SOAP_NAME`=83,530; `NOZZLE_BRANDA_PROFESSIONAL_TURBO_NAME`=72,747; `NOZZLE_BRANDB_MEDIUM_SOAP_NAME`=53,392; `NOZZLE_BRANDA_LIGHT_SOAP_NAME`=50,662; `NOZZLE_BRANDA_LIGHT_TURBO_NAME`=48,049 |  |
| CurrentPosition | VARCHAR | string | 0.0 | >200000 | - |  |
| CurrentWasher | VARCHAR | string | 0.0 | 4 | `POWERWASHER_BRANDA_PROFESSIONAL_NAME`=4,626,031; `POWERWASHER_BRANDA_HEAVY_NAME`=3,971,786; `POWERWASHER_BRANDA_LIGHT_NAME`=2,998,214; `POWERWASHER_BRANDB_MEDIUM_NAME`=2,780,631 |  |
| LastSubtaskCompleted | VARCHAR | string | 0.0 | 8298 | `Window_0`=23,852; `Window_1`=23,836; `Window_3`=20,951; `Window_2`=20,901; `Window_4`=17,706; `Tyre_0`=17,459; `Tyre_1`=17,457; `Window_5`=16,036; `Tyre_2`=14,945; `Door_0`=14,731 |  |
| LevelProgressionAmount | DOUBLE | float | 0.0 | >200000 | min 1.87647e-07, p50~0.620067, max 1 |  |

### 1.15 task_completed

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 10107 | `<pid>`=574; `<pid>`=437; `<pid>`=429; `<pid>`=425; `<pid>`=369; `<pid>`=349; `<pid>`=349; `<pid>`=277; `<pid>`=264; `<pid>`=256 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `task_completed`=212,818 |  |
| Time | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 05:41:53 .. 2023-03-29 03:20:06, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2022-08-18 13:11:53 .. 2023-03-29 00:27:32, outside 2022-2023: 0 |
| CrouchState | VARCHAR | string | 0.0 | 3 | `Standing`=144,747; `Laying`=54,917; `Crouching`=13,153 |  |
| CurrentExtension | VARCHAR | string | 0.0 | 16 | `EXTENSION_BRANDA_LIGHT_STUBBY_NAME`=56,040; `EXTENSION_BRANDB_MEDIUM_STUBBY_NAME`=38,884; `EXTENSION_BRANDA_HEAVY_STUBBY_NAME`=25,465; `EXTENSION_BRANDA_PROFESSIONAL_STUBBY_NAME`=23,460; `EXTENSION_BRANDB_MEDIUM_SHORT_NAME`=12,712; `EXTENSION_BRANDA_LIGHT_SHORT_NAME`=9,740; `EXTENSION_BRANDA_PROFESSIONAL_SHORT_NAME`=9,694; `EXTENSION_BRANDA_HEAVY_SHORT_NAME`=9,088; `EXTENSION_BRANDB_MEDIUM_LONG_NAME`=6,196; `EXTENSION_BRANDA_HEAVY_LONG_NAME`=6,131; `EXTENSION_BRANDA_LIGHT_LONG_NAME`=5,683; `EXTENSION_BRANDA_PROFESSIONAL_EXTRALONG_NAME`=3,504; `EXTENSION_BRANDA_PROFESSIONAL_LONG_NAME`=3,284; `EXTENSION_BRANDA_HEAVY_EXTRALONG_NAME`=2,367; `EXTENSION_BRANDA_LIGHT_EXTRALONG_NAME`=356; `EXTENSION_BRANDB_MEDIUM_EXTRALONG_NAME`=213 |  |
| CurrentGameMode | VARCHAR | string | 0.0 | 4 | `Career`=187,597; `FreePlay`=14,585; `Special`=7,671; `Challenge`=2,965 |  |
| CurrentNozzle | VARCHAR | string | 0.0 | 25 | `NOZZLE_BRANDA_LIGHT_15DEGREE_NAME`=52,120; `NOZZLE_BRANDB_MEDIUM_15DEGREE_NAME`=37,873; `NOZZLE_BRANDA_HEAVY_15DEGREE_NAME`=24,405; `NOZZLE_BRANDA_PROFESSIONAL_15DEGREE_NAME`=21,010; `NOZZLE_BRANDB_MEDIUM_25DEGREE_NAME`=12,055; `NOZZLE_BRANDA_LIGHT_25DEGREE_NAME`=8,527; `NOZZLE_BRANDA_PROFESSIONAL_TRIPLE_NAME`=7,668; `NOZZLE_BRANDA_HEAVY_0DEGREE_NAME`=7,284; `NOZZLE_BRANDA_LIGHT_0DEGREE_NAME`=6,022; `NOZZLE_BRANDA_HEAVY_TURBO_NAME`=4,824; `NOZZLE_BRANDA_PROFESSIONAL_25DEGREE_NAME`=4,793; `NOZZLE_BRANDA_HEAVY_25DEGREE_NAME`=4,229; `NOZZLE_BRANDA_LIGHT_40DEGREE_NAME`=3,332; `NOZZLE_BRANDB_MEDIUM_0DEGREE_NAME`=3,137; `NOZZLE_BRANDA_PROFESSIONAL_40DEGREE_NAME`=2,476; `NOZZLE_BRANDB_MEDIUM_40DEGREE_NAME`=2,242; `NOZZLE_BRANDB_MEDIUM_TURBO_NAME`=2,011; `NOZZLE_BRANDA_PROFESSIONAL_0DEGREE_NAME`=1,558; `NOZZLE_BRANDA_PROFESSIONAL_TURBO_NAME`=1,315; `NOZZLE_BRANDA_HEAVY_40DEGREE_NAME`=1,242; `NOZZLE_BRANDA_LIGHT_TURBO_NAME`=1,122; `NOZZLE_BRANDA_PROFESSIONAL_SOAP_NAME`=1,122; `NOZZLE_BRANDA_HEAVY_SOAP_NAME`=1,067; `NOZZLE_BRANDA_LIGHT_SOAP_NAME`=696; `NOZZLE_BRANDB_MEDIUM_SOAP_NAME`=687 |  |
| CurrentPosition | VARCHAR | string | 0.0 | >200000 | - |  |
| CurrentWasher | VARCHAR | string | 0.0 | 4 | `POWERWASHER_BRANDA_LIGHT_NAME`=71,819; `POWERWASHER_BRANDB_MEDIUM_NAME`=58,005; `POWERWASHER_BRANDA_HEAVY_NAME`=43,051; `POWERWASHER_BRANDA_PROFESSIONAL_NAME`=39,942 |  |
| LastSubtaskCompleted | VARCHAR | string | 0.0 | 5925 | `Bench`=6,068; `WASH_Bench_01.WASH_Bench.Bench`=5,048; `WASH_Bin_01.WASH_Bin.Bin`=5,027; `WASH_Bench.WASH_Bench.Bench`=5,015; `WASH_Bin.WASH_Bin.Bin`=4,972; `WASH_Bench_02.WASH_Bench.Bench`=4,955; `WASH_Stegoslide.WASH_Stegoslide.Stegoslide`=4,912; `Bin`=4,047; `WASH_PWVan.WASH_PWVan.PowerWashVan`=3,787; `WASH_Roundabout.WASH_Roundabout.RoundaboutSeat`=2,470 |  |
| LastTaskCompleted | VARCHAR | string | 0.0 | 51 | `WASH_PWVan`=12,416; `WASH_Backyard`=9,079; `WASH_DirtBike`=8,689; `WASH_Bungalow`=7,695; `WASH_Bench_01`=7,084; `WASH_Bin_01`=7,059; `WASH_Bench`=7,031; `WASH_Bin`=6,987; `WASH_Roundabout`=6,986; `WASH_Bench_02`=6,971 |  |
| LevelProgressionAmount | DOUBLE | float | 0.0 | 49250 | min 1.70104e-05, p50~1, max 1 |  |

### 1.16 update_current_state

| column | declared | inferred | null % | distinct | top values / numeric | notes |
|---|---|---|---|---|---|---|
| pid | VARCHAR | string | 0.0 | 3939 | `<pid>`=63,778; `<pid>`=60,899; `<pid>`=48,726; `<pid>`=46,015; `<pid>`=43,981; `<pid>`=38,575; `<pid>`=38,515; `<pid>`=37,449; `<pid>`=34,617; `<pid>`=32,618 |  |
| EventName | VARCHAR | string | 0.0 | 1 | `update_current_state`=12,710,590 |  |
| Time | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2023-01-31 09:34:04 .. 2023-03-29 09:44:33, outside 2022-2023: 0 |
| Time_utc | TIMESTAMP | datetime | 0.0 | >200000 | - | range 2023-01-31 17:22:14 .. 2023-03-29 02:13:59, outside 2022-2023: 0 |
| CampaignProgressionAmount | DOUBLE | float | 0.0 | 39 | min 0, p50~0.236842, max 1 |  |
| CrouchState | VARCHAR | string | 16.322 | 3 | `Standing`=9,015,745; `Laying`=1,023,577; `Crouching`=596,622 |  |
| CumulativeTimeSpentInLevel | VARCHAR | float | 0.002 | >200000 | min 0, p50~1466.43, max 206547 | >1 12,619,664 |
| CurrentCreditAmount | DOUBLE | float | 0.0 | >200000 | min 0, p50~1135, max 1e+09 | >1 12,688,847 |
| CurrentExtension | VARCHAR | string | 16.322 | 16 | `EXTENSION_BRANDA_LIGHT_STUBBY_NAME`=1,875,285; `EXTENSION_BRANDB_MEDIUM_STUBBY_NAME`=1,874,830; `EXTENSION_BRANDA_HEAVY_STUBBY_NAME`=1,507,021; `EXTENSION_BRANDA_PROFESSIONAL_STUBBY_NAME`=992,078; `EXTENSION_BRANDB_MEDIUM_SHORT_NAME`=804,009; `EXTENSION_BRANDA_HEAVY_SHORT_NAME`=632,361; `EXTENSION_BRANDA_PROFESSIONAL_SHORT_NAME`=587,730; `EXTENSION_BRANDB_MEDIUM_LONG_NAME`=530,049; `EXTENSION_BRANDA_HEAVY_LONG_NAME`=494,443; `EXTENSION_BRANDA_LIGHT_SHORT_NAME`=357,481; `EXTENSION_BRANDA_PROFESSIONAL_LONG_NAME`=297,501; `EXTENSION_BRANDA_LIGHT_LONG_NAME`=265,609; `EXTENSION_BRANDA_PROFESSIONAL_EXTRALONG_NAME`=255,835; `EXTENSION_BRANDA_HEAVY_EXTRALONG_NAME`=128,490; `EXTENSION_BRANDB_MEDIUM_EXTRALONG_NAME`=17,468; `EXTENSION_BRANDA_LIGHT_EXTRALONG_NAME`=15,754 |  |
| CurrentNozzle | VARCHAR | string | 16.322 | 25 | `NOZZLE_BRANDB_MEDIUM_15DEGREE_NAME`=2,197,834; `NOZZLE_BRANDA_LIGHT_15DEGREE_NAME`=1,858,028; `NOZZLE_BRANDA_HEAVY_15DEGREE_NAME`=1,835,934; `NOZZLE_BRANDA_PROFESSIONAL_15DEGREE_NAME`=1,358,501; `NOZZLE_BRANDB_MEDIUM_25DEGREE_NAME`=645,431; `NOZZLE_BRANDA_HEAVY_25DEGREE_NAME`=478,782; `NOZZLE_BRANDA_PROFESSIONAL_25DEGREE_NAME`=371,365; `NOZZLE_BRANDA_LIGHT_25DEGREE_NAME`=348,641; `NOZZLE_BRANDA_PROFESSIONAL_TRIPLE_NAME`=182,566; `NOZZLE_BRANDA_HEAVY_0DEGREE_NAME`=180,970; `NOZZLE_BRANDA_LIGHT_0DEGREE_NAME`=177,793; `NOZZLE_BRANDB_MEDIUM_0DEGREE_NAME`=140,238; `NOZZLE_BRANDB_MEDIUM_40DEGREE_NAME`=128,394; `NOZZLE_BRANDA_HEAVY_TURBO_NAME`=122,415; `NOZZLE_BRANDA_HEAVY_40DEGREE_NAME`=116,952; `NOZZLE_BRANDA_PROFESSIONAL_40DEGREE_NAME`=110,059; `NOZZLE_BRANDB_MEDIUM_TURBO_NAME`=89,227; `NOZZLE_BRANDA_LIGHT_40DEGREE_NAME`=73,069; `NOZZLE_BRANDA_PROFESSIONAL_0DEGREE_NAME`=42,824; `NOZZLE_BRANDA_LIGHT_TURBO_NAME`=37,100; `NOZZLE_BRANDA_PROFESSIONAL_TURBO_NAME`=34,993; `NOZZLE_BRANDA_PROFESSIONAL_SOAP_NAME`=32,836; `NOZZLE_BRANDA_HEAVY_SOAP_NAME`=27,262; `NOZZLE_BRANDB_MEDIUM_SOAP_NAME`=25,232; `NOZZLE_BRANDA_LIGHT_SOAP_NAME`=19,498 |  |
| CurrentPosition | VARCHAR | string | 16.322 | >200000 | - |  |
| CurrentSessionLength | INTEGER | int | 0.0 | 1841 | min -615, p50~72, max 1803 | negative 1,659; >1 12,586,256 |
| CurrentWasher | VARCHAR | string | 16.322 | 4 | `POWERWASHER_BRANDB_MEDIUM_NAME`=3,226,356; `POWERWASHER_BRANDA_HEAVY_NAME`=2,762,315; `POWERWASHER_BRANDA_LIGHT_NAME`=2,514,129; `POWERWASHER_BRANDA_PROFESSIONAL_NAME`=2,133,144 |  |
| IsIdleInGame | BOOLEAN | bool | 0.0 | 2 | `false`=11,450,710; `true`=1,259,880 |  |
| IsInMenu | BOOLEAN | bool | 0.0 | 2 | `false`=10,717,973; `true`=1,992,617 |  |
| LevelProgressionAmount | DOUBLE | float | 0.002 | >200000 | min 0, p50~0.539693, max 1 |  |

## 2. Players, time range, duplicates, offsets

| file | distinct pid | pid not in demographics | demographics pid not in file | Time min .. max | outside 2022-2023 | unparsed Time | exact dup rows | dup (pid,Time,EventName) rows | Time_utc-Time offset top (h) |
|---|---|---|---|---|---|---|---|---|---|
| demographics | 11,080 | 0 | 0 | no Time col | - | - | 0 | - |  (distinct >cap) |
| exited_game | 10,834 | 0 | 246 | 2022-08-18 06:34:51 .. 2023-03-31 13:58:05 | 0 | 0 | 1 | 1 | 5.0:22,227, 4.0:21,616, -1.0:12,321, -2.0:12,195, 7.0:11,239 (distinct 28) |
| game_saved | 7,725 | 0 | 3,355 | 2022-08-18 05:35:47 .. 2023-02-03 09:59:20 | 0 | 0 | 0 | 0 | 4.0:2,158,274, 5.0:1,586,943, -2.0:1,239,790, 7.0:1,073,370, -1.0:856,017 (distinct 27) |
| item_purchased | 7,737 | 0 | 3,343 | 2022-08-18 05:44:45 .. 2023-03-29 02:40:07 | 0 | 0 | 822 | 156196 | 5.0:63,333, 4.0:61,054, -1.0:38,785, -2.0:35,825, 6.0:29,969 (distinct 28) |
| job_completed | 10,105 | 0 | 975 | 2022-08-18 05:41:53 .. 2023-03-29 03:20:06 | 0 | 0 | 212 | 927 | 5.0:30,879, 4.0:30,785, -2.0:19,512, -1.0:18,247, 7.0:15,805 (distinct 28) |
| job_exited | 10,478 | 0 | 602 | 2022-08-18 05:45:37 .. 2023-03-29 09:44:28 | 0 | 0 | 0 | 1 | 4.0:48,880, 5.0:48,819, -2.0:28,791, -1.0:28,053, 7.0:24,818 (distinct 28) |
| job_resumed | 7,140 | 0 | 3,940 | 2022-08-18 08:09:16 .. 2023-03-29 00:36:57 | 0 | 0 | 0 | 0 | 5.0:14,125, 4.0:14,116, -2.0:8,037, -1.0:7,798, 7.0:7,176 (distinct 28) |
| job_started | 10,489 | 0 | 591 | 2022-08-18 05:35:28 .. 2023-03-29 03:20:29 | 0 | 0 | 0 | 1 | 4.0:35,510, 5.0:35,478, -2.0:21,256, -1.0:20,711, 7.0:18,014 (distinct 28) |
| mood_reported | 5,851 | 0 | 5,229 | 2022-08-18 05:42:31 .. 2023-03-28 22:54:46 | 0 | 0 | 2 | 2 | 4.0:4,748, 5.0:4,608, -1.0:3,416, 7.0:2,389, -2.0:2,375 (distinct 28) |
| player_logged_in | 11,080 | 0 | 0 | 2022-08-18 05:32:03 .. 2023-03-31 13:57:34 | 0 | 0 | 0 | 0 | 4.0:23,454, 5.0:23,222, -2.0:13,698, -1.0:13,071, 7.0:11,783 (distinct 29) |
| study_prompt_answered | 9,622 | 0 | 1,458 | 2022-08-18 05:41:20 .. 2023-03-29 03:26:15 | 0 | 0 | 0 | 0 | 5.0:144,342, 4.0:143,466, -1.0:80,816, -2.0:79,411, 7.0:78,644 (distinct 28) |
| study_reward_claimed | 3,926 | 0 | 7,154 | 2023-01-31 09:20:45 .. 2023-03-30 22:06:52 | 0 | 0 | 0 | 1562 | 5.0:4,570, 6.0:2,798, -1.0:2,542, 8.0:1,579, 0.0:1,529 (distinct 28) |
| study_reward_unlocked | 2,340 | 0 | 8,740 | 2023-01-31 11:52:22 .. 2023-03-29 17:45:07 | 0 | 0 | 0 | 599 | 5.0:2,424, 6.0:1,533, -1.0:1,438, 0.0:940, 8.0:890 (distinct 28) |
| subtask_completed | 10,432 | 0 | 648 | 2022-08-18 05:35:38 .. 2023-03-29 03:29:09 | 0 | 0 | 1,337 | 1149627 | 5.0:2,869,226, 4.0:2,867,084, -2.0:1,764,990, -1.0:1,698,868, 7.0:1,491,455 (distinct 28) |
| task_completed | 10,107 | 0 | 973 | 2022-08-18 05:41:53 .. 2023-03-29 03:20:06 | 0 | 0 | 227 | 1122 | 5.0:42,784, 4.0:42,213, -2.0:25,988, -1.0:25,088, 7.0:21,583 (distinct 28) |
| update_current_state | 3,939 | 0 | 7,141 | 2023-01-31 09:34:04 .. 2023-03-29 09:44:33 | 0 | 0 | 403 | 2234 | 5.0:3,346,679, 6.0:1,949,478, -1.0:1,935,660, 0.0:1,167,648, 8.0:1,135,921 (distinct 28) |

Note: 'pid not in demographics' counts distinct pids. Dup counts = rows minus distinct rows.

## 3. Content keys

### 3a. Vocabulary: job_started.CurrentJobName (rows, players)

| job | rows | players |
|---|---|---|
| HOME_VAN | 13,088 | 10,258 |
| RESIDENTIALSMALL_BACKYARD | 11,077 | 9,462 |
| RESIDENTIALSMALL_BUNGALOW | 8,358 | 7,180 |
| HOME_DIRTBIKE | 8,209 | 7,527 |
| RECREATIONGROUND_PLAYGROUND | 8,097 | 6,827 |
| SUBURBIA_DETACHEDHOUSE | 6,594 | 5,763 |
| HOME_GOLFCART | 6,394 | 5,814 |
| RECREATIONGROUND_SKATEPARK | 5,947 | 4,935 |
| NATIONALPARK_SHOEHOUSE | 5,692 | 5,120 |
| SUBURBIA_VINTAGECAR | 5,420 | 4,904 |
| FIRESTATION_FIRESTATION | 5,154 | 4,363 |
| NATIONALPARK_STORYBOOKHOUSE | 4,831 | 4,402 |
| HOME_MOTORBIKESIDECAR | 4,640 | 4,392 |
| HOME_SUV | 4,385 | 3,846 |
| RESIDENTIALSMALL_RACINGCAR | 4,277 | 3,728 |
| FIRESTATION_FIRETRUCK | 4,129 | 3,586 |
| HOME_PENNYFARTHING | 3,969 | 3,482 |
| SUBURBIA_CAMPERVAN | 3,815 | 3,395 |
| FIRESTATION_FIREHELICOPTER | 3,471 | 3,125 |
| MARS_MARSROVER | 3,215 | 2,401 |
| FAIRGROUND_MERRYGOROUND | 3,175 | 2,764 |
| MANSION_FRONT | 3,093 | 2,891 |
| RECREATIONGROUND_MINIGOLF | 3,066 | 1,055 |
| RECREATIONGROUND_FOUNTAIN | 3,022 | 1,136 |
| NATIONALPARK_TREEHOUSE | 2,943 | 2,397 |
| SUBWAY_SUBWAYWASHROOM | 2,826 | 2,122 |
| COUNTRYSIDE_TEMPLE | 2,759 | 2,278 |
| HOME_DRILL | 2,756 | 2,482 |
| SUBWAY_SUBWAYPLATFORM | 2,471 | 1,714 |
| FAIRGROUND_HELTERSKELTER | 2,438 | 2,001 |
| AIRPORT_PRIVATEJET | 2,265 | 1,924 |
| SEATEMPLE | 2,218 | 1,354 |
| FAIRGROUND_BIGWHEEL | 2,113 | 1,803 |
| HANGAR_MONSTERTRUCK | 2,087 | 1,842 |
| MANSION_FROLICBOAT | 2,055 | 1,868 |
| DESERT_STEAMLOCOMOTIVE | 1,850 | 1,127 |
| DESERT_ANCIENTHAND | 1,838 | 1,494 |
| DESERT_ANCIENTSTATUE | 1,806 | 1,538 |
| FAIRGROUND_FORTUNETELLERCARAVAN | 1,770 | 1,582 |
| MARINA_FISHINGBOAT | 1,754 | 1,468 |
| HANGAR_STUNTPLANE | 1,683 | 1,511 |
| DESERT_UFO | 1,518 | 1,390 |
| TIME_HOME_DIRTBIKE | 874 | 298 |
| TIME_HOME_VAN | 768 | 396 |
| WATER_HOME_VAN | 415 | 284 |
| WATER_HOME_DIRTBIKE | 361 | 186 |
| TIME_HOME_GOLFCART | 346 | 225 |
| WATER_HOME_GOLFCART | 305 | 144 |
| TIME_RESIDENTIALSMALL_BACKYARD | 300 | 204 |
| TIME_HOME_MOTORBIKESIDECAR | 291 | 138 |
| TIME_RESIDENTIALSMALL_BUNGALOW | 158 | 132 |
| TIME_SUBURBIA_VINTAGECAR | 148 | 100 |
| WATER_RESIDENTIALSMALL_BACKYARD | 116 | 94 |
| TIME_FIRESTATION_FIRETRUCK | 101 | 69 |
| WATER_RESIDENTIALSMALL_BUNGALOW | 81 | 70 |
| WATER_HOME_MOTORBIKESIDECAR | 75 | 68 |
| WATER_FIRESTATION_FIRETRUCK | 71 | 50 |
| WATER_SUBURBIA_VINTAGECAR | 71 | 56 |
| TIME_AIRPORT_STUNTPLANE | 49 | 41 |
| WATER_AIRPORT_STUNTPLANE | 26 | 26 |

### 3b. job_completed.LastJobCompleted (rows, players)

| job | rows | players |
|---|---|---|
| HOME_VAN | 11,532 | 9,942 |
| RESIDENTIALSMALL_BACKYARD | 8,817 | 8,049 |
| HOME_DIRTBIKE | 8,081 | 7,501 |
| RESIDENTIALSMALL_BUNGALOW | 7,508 | 6,627 |
| RECREATIONGROUND_PLAYGROUND | 6,451 | 5,909 |
| HOME_GOLFCART | 6,298 | 5,798 |
| SUBURBIA_DETACHEDHOUSE | 6,019 | 5,338 |
| NATIONALPARK_SHOEHOUSE | 5,500 | 5,016 |
| SUBURBIA_VINTAGECAR | 5,238 | 4,843 |
| RECREATIONGROUND_SKATEPARK | 5,078 | 4,515 |
| HOME_MOTORBIKESIDECAR | 4,621 | 4,387 |
| NATIONALPARK_STORYBOOKHOUSE | 4,495 | 4,155 |
| HOME_SUV | 4,345 | 3,843 |
| FIRESTATION_FIRESTATION | 4,307 | 3,850 |
| RESIDENTIALSMALL_RACINGCAR | 4,190 | 3,699 |
| FIRESTATION_FIRETRUCK | 3,877 | 3,489 |
| HOME_PENNYFARTHING | 3,744 | 3,466 |
| SUBURBIA_CAMPERVAN | 3,675 | 3,293 |
| FIRESTATION_FIREHELICOPTER | 3,363 | 2,980 |
| MANSION_FRONT | 2,991 | 2,814 |
| FAIRGROUND_MERRYGOROUND | 2,840 | 2,555 |
| HOME_DRILL | 2,751 | 2,445 |
| MARS_MARSROVER | 2,517 | 2,176 |
| COUNTRYSIDE_TEMPLE | 2,499 | 2,171 |
| SUBWAY_SUBWAYWASHROOM | 2,498 | 2,053 |
| NATIONALPARK_TREEHOUSE | 2,424 | 2,180 |
| FAIRGROUND_HELTERSKELTER | 2,128 | 1,944 |
| AIRPORT_PRIVATEJET | 2,053 | 1,884 |
| MANSION_FROLICBOAT | 2,013 | 1,853 |
| HANGAR_MONSTERTRUCK | 1,977 | 1,816 |
| FAIRGROUND_FORTUNETELLERCARAVAN | 1,959 | 1,547 |
| FAIRGROUND_BIGWHEEL | 1,891 | 1,721 |
| SUBWAY_SUBWAYPLATFORM | 1,833 | 1,571 |
| DESERT_ANCIENTHAND | 1,701 | 1,473 |
| DESERT_ANCIENTSTATUE | 1,681 | 1,521 |
| HANGAR_STUNTPLANE | 1,657 | 1,501 |
| MARINA_FISHINGBOAT | 1,565 | 1,404 |
| DESERT_UFO | 1,501 | 1,373 |
| SEATEMPLE | 1,473 | 1,242 |
| DESERT_STEAMLOCOMOTIVE | 951 | 833 |
| RECREATIONGROUND_MINIGOLF | 854 | 687 |
| RECREATIONGROUND_FOUNTAIN | 798 | 716 |
| TIME_HOME_DIRTBIKE | 708 | 283 |
| TIME_HOME_VAN | 598 | 362 |
| TIME_HOME_GOLFCART | 325 | 223 |
| WATER_HOME_VAN | 305 | 241 |
| WATER_HOME_DIRTBIKE | 213 | 148 |
| TIME_HOME_MOTORBIKESIDECAR | 193 | 124 |
| TIME_RESIDENTIALSMALL_BACKYARD | 192 | 161 |
| WATER_HOME_GOLFCART | 185 | 114 |
| TIME_RESIDENTIALSMALL_BUNGALOW | 128 | 119 |
| TIME_SUBURBIA_VINTAGECAR | 117 | 85 |
| WATER_RESIDENTIALSMALL_BACKYARD | 79 | 71 |
| TIME_FIRESTATION_FIRETRUCK | 76 | 61 |
| WATER_HOME_MOTORBIKESIDECAR | 62 | 59 |
| WATER_RESIDENTIALSMALL_BUNGALOW | 60 | 57 |
| WATER_SUBURBIA_VINTAGECAR | 55 | 51 |
| WATER_FIRESTATION_FIRETRUCK | 49 | 43 |
| TIME_AIRPORT_STUNTPLANE | 37 | 32 |
| WATER_AIRPORT_STUNTPLANE | 24 | 24 |

### 3c. Set differences between vocabularies

- started-exited: 0 []
- exited-started: 0 []
- started-resumed: 22 ['DESERT_STEAMLOCOMOTIVE', 'MARS_MARSROVER', 'RECREATIONGROUND_FOUNTAIN', 'RECREATIONGROUND_MINIGOLF', 'TIME_AIRPORT_STUNTPLANE', 'TIME_FIRESTATION_FIRETRUCK', 'TIME_HOME_DIRTBIKE', 'TIME_HOME_GOLFCART', 'TIME_HOME_MOTORBIKESIDECAR', 'TIME_HOME_VAN', 'TIME_RESIDENTIALSMALL_BACKYARD', 'TIME_RESIDENTIALSMALL_BUNGALOW', 'TIME_SUBURBIA_VINTAGECAR', 'WATER_AIRPORT_STUNTPLANE', 'WATER_FIRESTATION_FIRETRUCK', 'WATER_HOME_DIRTBIKE', 'WATER_HOME_GOLFCART', 'WATER_HOME_MOTORBIKESIDECAR', 'WATER_HOME_VAN', 'WATER_RESIDENTIALSMALL_BACKYARD', 'WATER_RESIDENTIALSMALL_BUNGALOW', 'WATER_SUBURBIA_VINTAGECAR']
- resumed-started: 0 []
- started-completed: 0 []
- completed-started: 0 []

### 3d. CurrentGameMode values per file

- exited_game: distinct 5; `Career`=84,782; `None`=7,674; `FreePlay`=7,015; `Special`=5,804; `Challenge`=580
- game_saved: distinct 4; `Career`=7,604,436; `Special`=437,191; `FreePlay`=416,478; `Challenge`=24,349
- job_completed: distinct 4; `Career`=135,649; `FreePlay`=10,925; `Special`=5,120; `Challenge`=3,406
- job_exited: distinct 5; `Career`=206,468; `FreePlay`=18,885; `Special`=10,289; `Challenge`=4,519; `None`=256
- job_resumed: distinct 1; `Career`=67,682
- job_started: distinct 4; `Career`=141,722; `FreePlay`=19,393; `Special`=11,153; `Challenge`=4,556
- mood_reported: distinct 5; `Career`=18,495; `None`=4,536; `Special`=796; `FreePlay`=255; `Challenge`=25
- study_prompt_answered: distinct 4; `Career`=605,444; `FreePlay`=36,579; `Special`=35,946; `None`=24,240
- study_reward_claimed: distinct 5; `None`=9,507; `Career`=7,222; `Special`=270; `FreePlay`=122; `Challenge`=5
- study_reward_unlocked: distinct 4; `Career`=8,764; `None`=409; `Special`=323; `FreePlay`=127
- subtask_completed: distinct 4; `Career`=12,357,308; `FreePlay`=1,082,354; `Special`=781,335; `Challenge`=155,702
- task_completed: distinct 4; `Career`=187,597; `FreePlay`=14,585; `Special`=7,671; `Challenge`=2,965

### 3e. LastTaskCompleted / LastSubtaskCompleted distinct counts

- game_saved.LastTaskCompleted: distinct 51; top10: `WASH_PWVan`=721,686; `WASH_DirtBike`=321,447; `WASH_GolfCart`=306,516; `WASH_VintageCar`=213,460; `WASH_Roundabout`=172,871; `WASH_DetachedHouse`=168,774; `WASH_Stegoslide`=155,417; `WASH_SUV`=136,590; `WASH_PlaygroundFloor`=132,820; `WASH_ShoeHouse`=129,681
- job_completed.LastSubtaskCompleted: distinct 5912; top10: `WASH_PWVan.WASH_PWVan.PowerWashVan`=3,790; `WASH_GolfCart.WASH_GolfCart.Canopy`=1,478; `WASH_SeaTemple.WASH_SeaTemple.PyramidionGem`=1,473; `PowerWashVan`=1,203; `WASH_PennyFarthing.WASH_PennyFarthing.HandleBars`=1,160; `WASH_DirtBike.WASH_DirtBike.Engine`=1,137; `WASH_Bungalow.WASH_Bungalow.RoofBungalow`=1,035; `WASH_SkatePark.WASH_SkatePark.wall_21`=987; `WASH_AlienHatch.WASH_AlienHatch.AlienHatch`=964; `WASH_SkatePark.WASH_SkatePark.SkateParkFloor`=941
- job_completed.LastTaskCompleted: distinct 51; top10: `WASH_PWVan`=12,504; `WASH_Backyard`=9,086; `WASH_DirtBike`=8,821; `WASH_Bungalow`=7,702; `WASH_GolfCart`=6,807; `WASH_DetachedHouse`=6,024; `WASH_ShoeHouse`=5,498; `WASH_VintageCar`=5,399; `WASH_SkatePark`=5,077; `WASH_MotorbikeSidecar`=4,854
- job_exited.LastSubtaskCompleted: distinct 7637; top10: `WASH_PWVan.WASH_PWVan.PowerWashVan`=3,912; `WASH_GolfCart.WASH_GolfCart.Canopy`=1,524; `PowerWashVan`=1,243; `WASH_DirtBike.WASH_DirtBike.Engine`=1,205; `WASH_PennyFarthing.WASH_PennyFarthing.HandleBars`=1,177; `WASH_Bungalow.WASH_Bungalow.RoofBungalow`=1,109; `WASH_SkatePark.WASH_SkatePark.wall_21`=1,043; `WASH_SkatePark.WASH_SkatePark.SkateParkFloor`=1,028; `WASH_AlienHatch.WASH_AlienHatch.AlienHatch`=1,008; `WASH_ShoeHouse.WASH_ShoeHouse.Sole`=955
- job_exited.LastTaskCompleted: distinct 51; top10: `WASH_PWVan`=17,339; `WASH_DirtBike`=11,289; `WASH_Backyard`=9,882; `WASH_GolfCart`=9,696; `WASH_Bungalow`=8,910; `WASH_DetachedHouse`=7,712; `WASH_VintageCar`=7,520; `WASH_ShoeHouse`=6,755; `WASH_MotorbikeSidecar`=5,871; `WASH_SUV`=5,763
- mood_reported.LastSubtaskCompleted: distinct 3327; top10: `WASH_PWVan.WASH_PWVan.PowerWashVan`=472; `PowerWashVan`=227; `WASH_PWVan.WASH_PWVan.Bumper_0`=140; `WASH_PWVan.WASH_PWVan.WingMirror_0`=102; `WASH_PWVan.WASH_PWVan.Window_1`=99; `WASH_Bungalow.WASH_Bungalow.RoofBungalow`=97; `WASH_PWVan.WASH_PWVan.WingMirror_1`=94; `Window_1`=84; `WingMirror_0`=77; `WASH_PWVan.WASH_PWVan.Windscreen`=76
- mood_reported.LastTaskCompleted: distinct 51; top10: `WASH_PWVan`=3,081; `WASH_Backyard`=1,124; `WASH_DirtBike`=948; `WASH_Bungalow`=860; `WASH_GolfCart`=807; `WASH_DetachedHouse`=653; `WASH_VintageCar`=589; `WASH_ShoeHouse`=459; `WASH_ClimbingFrame`=388; `WASH_PlaygroundFloor`=361
- study_prompt_answered.LastSubtaskCompleted: distinct 8288; top10: `WASH_Bungalow.WASH_Bungalow.Chimney`=1,812; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorYellowCircle_2`=1,321; `WASH_DetachedHouse.WASH_AmericanHouse.ChimneyTop`=1,292; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorYellowCircle_1`=1,196; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorGreenCircle`=1,140; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorEdge`=1,133; `Chimney`=1,106; `WASH_SkatePark.WASH_SkatePark.GalleryFloor`=1,072; `WASH_PlaygroundFloor.WASH_PlaygroundFloor.FloorYellow_1`=1,062; `Bench`=1,057
- study_prompt_answered.LastTaskCompleted: distinct 51; top10: `WASH_PWVan`=39,691; `WASH_GolfCart`=20,489; `WASH_VintageCar`=17,086; `WASH_DirtBike`=16,495; `WASH_DetachedHouse`=12,852; `WASH_SUV`=11,615; `WASH_Roundabout`=10,376; `WASH_ShoeHouse`=10,184; `WASH_Stegoslide`=9,533; `WASH_Drill`=9,489
- study_reward_claimed.LastSubtaskCompleted: distinct 1387; top10: `wall_21`=91; `SkateParkFloor`=80; `TowerTrim_4`=70; `Bench`=68; `Sole`=65; `WoodenTrim_14`=64; `Chimney`=61; `RoofBungalow`=59; `Gutter_3`=59; `Driveway`=56
- study_reward_claimed.LastTaskCompleted: distinct 51; top10: `WASH_DetachedHouse`=528; `WASH_VintageCar`=467; `WASH_GolfCart`=446; `WASH_Bungalow`=392; `WASH_ShoeHouse`=363; `WASH_SkatePark`=291; `WASH_StoryBookCottage`=283; `WASH_ClimbingFrame`=280; `WASH_SUV`=268; `WASH_FireStation`=203
- study_reward_unlocked.LastSubtaskCompleted: distinct 1536; top10: `Bench`=115; `Chimney`=97; `Gutter_3`=79; `Wall_00`=72; `Bin`=61; `Gutter_0`=61; `FloorYellowCircle_2`=60; `Gutter_1`=59; `FloorGreenCircle`=57; `FloorYellowCircle_1`=50
- study_reward_unlocked.LastTaskCompleted: distinct 50; top10: `WASH_GolfCart`=607; `WASH_VintageCar`=533; `WASH_DetachedHouse`=407; `WASH_DirtBike`=348; `WASH_SUV`=303; `WASH_Roundabout`=297; `WASH_MotorbikeSidecar`=277; `WASH_ShoeHouse`=276; `WASH_Stegoslide`=255; `WASH_Bench_02`=189
- subtask_completed.LastSubtaskCompleted: distinct 8298; top10: `Window_0`=23,852; `Window_1`=23,836; `Window_3`=20,951; `Window_2`=20,901; `Window_4`=17,706; `Tyre_0`=17,459; `Tyre_1`=17,457; `Window_5`=16,036; `Tyre_2`=14,945; `Door_0`=14,731
- task_completed.LastSubtaskCompleted: distinct 5925; top10: `Bench`=6,068; `WASH_Bench_01.WASH_Bench.Bench`=5,048; `WASH_Bin_01.WASH_Bin.Bin`=5,027; `WASH_Bench.WASH_Bench.Bench`=5,015; `WASH_Bin.WASH_Bin.Bin`=4,972; `WASH_Bench_02.WASH_Bench.Bench`=4,955; `WASH_Stegoslide.WASH_Stegoslide.Stegoslide`=4,912; `Bin`=4,047; `WASH_PWVan.WASH_PWVan.PowerWashVan`=3,787; `WASH_Roundabout.WASH_Roundabout.RoundaboutSeat`=2,470
- task_completed.LastTaskCompleted: distinct 51; top10: `WASH_PWVan`=12,416; `WASH_Backyard`=9,079; `WASH_DirtBike`=8,689; `WASH_Bungalow`=7,695; `WASH_Bench_01`=7,084; `WASH_Bin_01`=7,059; `WASH_Bench`=7,031; `WASH_Bin`=6,987; `WASH_Roundabout`=6,986; `WASH_Bench_02`=6,971

### 3f. Per job linking (pairs = pid x job)

Pairs: started 146,832, completed 138,438, both 138,040, started-no-completed 8,792 (players 7,180), completed-no-started 398 (players 342).
job_completed rows: 155,100; with no same-pid job_started 398; same-pid start at or before completion 154,646; start after completion 56.

| job | started rows | started players | completed players | start-no-complete players | complete-no-start players | exited rows | exits/start |
|---|---|---|---|---|---|---|---|
| AIRPORT_PRIVATEJET | 2,265 | 1,924 | 1,884 | 46 | 6 | 3,326 | 1.468 |
| COUNTRYSIDE_TEMPLE | 2,759 | 2,278 | 2,171 | 119 | 12 | 4,713 | 1.708 |
| DESERT_ANCIENTHAND | 1,838 | 1,494 | 1,473 | 23 | 2 | 2,393 | 1.302 |
| DESERT_ANCIENTSTATUE | 1,806 | 1,538 | 1,521 | 22 | 5 | 2,327 | 1.288 |
| DESERT_STEAMLOCOMOTIVE | 1,850 | 1,127 | 833 | 294 | 0 | 1,911 | 1.033 |
| DESERT_UFO | 1,518 | 1,390 | 1,373 | 20 | 3 | 1,846 | 1.216 |
| FAIRGROUND_BIGWHEEL | 2,113 | 1,803 | 1,721 | 92 | 10 | 4,064 | 1.923 |
| FAIRGROUND_FORTUNETELLERCARAVAN | 1,770 | 1,582 | 1,547 | 40 | 5 | 2,471 | 1.396 |
| FAIRGROUND_HELTERSKELTER | 2,438 | 2,001 | 1,944 | 66 | 9 | 3,864 | 1.585 |
| FAIRGROUND_MERRYGOROUND | 3,175 | 2,764 | 2,555 | 215 | 6 | 5,137 | 1.618 |
| FIRESTATION_FIREHELICOPTER | 3,471 | 3,125 | 2,980 | 159 | 14 | 4,556 | 1.313 |
| FIRESTATION_FIRESTATION | 5,154 | 4,363 | 3,850 | 527 | 14 | 10,400 | 2.018 |
| FIRESTATION_FIRETRUCK | 4,129 | 3,586 | 3,489 | 101 | 4 | 4,826 | 1.169 |
| HANGAR_MONSTERTRUCK | 2,087 | 1,842 | 1,816 | 31 | 5 | 2,668 | 1.278 |
| HANGAR_STUNTPLANE | 1,683 | 1,511 | 1,501 | 12 | 2 | 1,907 | 1.133 |
| HOME_DIRTBIKE | 8,209 | 7,527 | 7,501 | 35 | 9 | 8,335 | 1.015 |
| HOME_DRILL | 2,756 | 2,482 | 2,445 | 42 | 5 | 3,390 | 1.23 |
| HOME_GOLFCART | 6,394 | 5,814 | 5,798 | 20 | 4 | 6,515 | 1.019 |
| HOME_MOTORBIKESIDECAR | 4,640 | 4,392 | 4,387 | 16 | 11 | 4,699 | 1.013 |
| HOME_PENNYFARTHING | 3,969 | 3,482 | 3,466 | 18 | 2 | 4,124 | 1.039 |
| HOME_SUV | 4,385 | 3,846 | 3,843 | 8 | 5 | 4,587 | 1.046 |
| HOME_VAN | 13,088 | 10,258 | 9,942 | 341 | 25 | 4,098 | 0.313 |
| MANSION_FROLICBOAT | 2,055 | 1,868 | 1,853 | 18 | 3 | 2,425 | 1.18 |
| MANSION_FRONT | 3,093 | 2,891 | 2,814 | 83 | 6 | 3,968 | 1.283 |
| MARINA_FISHINGBOAT | 1,754 | 1,468 | 1,404 | 73 | 9 | 3,089 | 1.761 |
| MARS_MARSROVER | 3,215 | 2,401 | 2,176 | 228 | 3 | 2,148 | 0.668 |
| NATIONALPARK_SHOEHOUSE | 5,692 | 5,120 | 5,016 | 121 | 17 | 7,099 | 1.247 |
| NATIONALPARK_STORYBOOKHOUSE | 4,831 | 4,402 | 4,155 | 262 | 15 | 7,451 | 1.542 |
| NATIONALPARK_TREEHOUSE | 2,943 | 2,397 | 2,180 | 231 | 14 | 6,582 | 2.236 |
| RECREATIONGROUND_FOUNTAIN | 3,022 | 1,136 | 716 | 420 | 0 | 3,116 | 1.031 |
| RECREATIONGROUND_MINIGOLF | 3,066 | 1,055 | 687 | 368 | 0 | 3,114 | 1.016 |
| RECREATIONGROUND_PLAYGROUND | 8,097 | 6,827 | 5,909 | 943 | 25 | 17,577 | 2.171 |
| RECREATIONGROUND_SKATEPARK | 5,947 | 4,935 | 4,515 | 440 | 20 | 11,700 | 1.967 |
| RESIDENTIALSMALL_BACKYARD | 11,077 | 9,462 | 8,049 | 1,434 | 21 | 17,167 | 1.55 |
| RESIDENTIALSMALL_BUNGALOW | 8,358 | 7,180 | 6,627 | 574 | 21 | 12,312 | 1.473 |
| RESIDENTIALSMALL_RACINGCAR | 4,277 | 3,728 | 3,699 | 35 | 6 | 4,592 | 1.074 |
| SEATEMPLE | 2,218 | 1,354 | 1,242 | 121 | 9 | 5,822 | 2.625 |
| SUBURBIA_CAMPERVAN | 3,815 | 3,395 | 3,293 | 111 | 9 | 5,227 | 1.37 |
| SUBURBIA_DETACHEDHOUSE | 6,594 | 5,763 | 5,338 | 453 | 28 | 12,768 | 1.936 |
| SUBURBIA_VINTAGECAR | 5,420 | 4,904 | 4,843 | 73 | 12 | 6,342 | 1.17 |
| SUBWAY_SUBWAYPLATFORM | 2,471 | 1,714 | 1,571 | 157 | 14 | 6,601 | 2.671 |
| SUBWAY_SUBWAYWASHROOM | 2,826 | 2,122 | 2,053 | 76 | 7 | 4,385 | 1.552 |
| TIME_AIRPORT_STUNTPLANE | 49 | 41 | 32 | 9 | 0 | 54 | 1.102 |
| TIME_FIRESTATION_FIRETRUCK | 101 | 69 | 61 | 8 | 0 | 111 | 1.099 |
| TIME_HOME_DIRTBIKE | 874 | 298 | 283 | 15 | 0 | 857 | 0.981 |
| TIME_HOME_GOLFCART | 346 | 225 | 223 | 2 | 0 | 347 | 1.003 |
| TIME_HOME_MOTORBIKESIDECAR | 291 | 138 | 124 | 14 | 0 | 313 | 1.076 |
| TIME_HOME_VAN | 768 | 396 | 362 | 35 | 1 | 718 | 0.935 |
| TIME_RESIDENTIALSMALL_BACKYARD | 300 | 204 | 161 | 43 | 0 | 285 | 0.95 |
| TIME_RESIDENTIALSMALL_BUNGALOW | 158 | 132 | 119 | 13 | 0 | 169 | 1.07 |
| TIME_SUBURBIA_VINTAGECAR | 148 | 100 | 85 | 15 | 0 | 164 | 1.108 |
| WATER_AIRPORT_STUNTPLANE | 26 | 26 | 24 | 2 | 0 | 30 | 1.154 |
| WATER_FIRESTATION_FIRETRUCK | 71 | 50 | 43 | 7 | 0 | 75 | 1.056 |
| WATER_HOME_DIRTBIKE | 361 | 186 | 148 | 38 | 0 | 341 | 0.945 |
| WATER_HOME_GOLFCART | 305 | 144 | 114 | 30 | 0 | 306 | 1.003 |
| WATER_HOME_MOTORBIKESIDECAR | 75 | 68 | 59 | 9 | 0 | 78 | 1.04 |
| WATER_HOME_VAN | 415 | 284 | 241 | 43 | 0 | 384 | 0.925 |
| WATER_RESIDENTIALSMALL_BACKYARD | 116 | 94 | 71 | 23 | 0 | 114 | 0.983 |
| WATER_RESIDENTIALSMALL_BUNGALOW | 81 | 70 | 57 | 13 | 0 | 95 | 1.173 |
| WATER_SUBURBIA_VINTAGECAR | 71 | 56 | 51 | 5 | 0 | 78 | 1.099 |

### 4. Job identifier on state tables (sample 1%, nearest preceding job_started/resumed by Time, same pid)

| table | sample rows | matched share | gap p50 min | gap p90 min | gap >60 min share |
|---|---|---|---|---|---|
| update_current_state | 127,106 | 0.9999 | 31.03 | 135.93 | 0.2842 |
| subtask_completed | 143,767 | 0.9999 | 18.08 | 75.58 | 0.1478 |
| game_saved | 84,825 | 1.0 | 24.73 | 91.93 | 0.2 |
| task_completed | 2,128 | 1.0 | 20.06 | 84.89 | 0.172 |

Schema check: update_current_state, subtask_completed, game_saved and task_completed have no CurrentJobName column in the header (see section 1).

## 5. demographics

rows 11,080, distinct pid 11,080, duplicate pid rows 0, last_before_first 0, age outside 0-120 0
- nulls: responses=1,038, last_login=2,832, country=410, age=116, gender=62
- responses: min 1, p50 44, max 3140, nonnumeric 0
- logins: min 1, p50 5, max 274, nonnumeric 0
- age: min 18, p50 27, max 118, nonnumeric 0
- n_demographics: min 1, p50 1, max 16, nonnumeric 0
- first_login: 2022-08-18 13:06:56 .. 2023-03-28 15:54:12, unparsed 0
- last_login: 2022-08-18 14:50:31 .. 2023-03-31 06:23:01, unparsed 0
- gender: distinct 60; `Male`=6,086; `Female`=3,190; `Non-binary`=862; `Transgender`=389; `Prefer not to say`=125; `Other`=86; `Non-binary,Transgender`=40; `Transgender,Female`=36; `Female,Transgender`=27; `Transgender,Male`=24
- country: distinct 39; `USA`=5,978; `UK`=1,074; `Canada`=576; `Germany`=531; `Australia`=403; `France`=292; `Netherlands`=192; `Japan`=160; `Sweden`=125; `South Korea`=122

## 6. codebook.xlsx

- sheet `Info`: shape 8 rows x 3 cols; row0: ['Table', 'Description', 'Notes']
- sheet `Definitions`: shape 14 rows x 2 cols; row0: ['Term', 'Definition']
- sheet `Events-original`: shape 240 rows x 5 cols; row0: ['EventName', 'Version', 'Variable', 'Description', 'Notes']
- sheet `Events`: shape 123 rows x 2 cols; row0: ['EventName', 'Variable']
- sheet `Variables`: shape 24 rows x 4 cols; row0: ['Variable Name', 'Description', 'Values', 'Notes']
- sheet `Levels`: shape 65 rows x 3 cols; row0: ['Level Names', 'Level IDs', 'Notes']
- sheet `Washers`: shape 5 rows x 3 cols; row0: ['Washer Types', 'Description', 'Notes']
- sheet `Nozzles`: shape 26 rows x 3 cols; row0: ['Nozzle Types', 'Description', 'Notes']
- sheet `Extensions`: shape 17 rows x 3 cols; row0: ['Extension Types', 'Description', 'Notes']
- CSV columns in codebook cells: ['CampaignProgressionAmount', 'CrouchState', 'CumulativeTimeSpentInLevel', 'CurrentCreditAmount', 'CurrentExtension', 'CurrentGameMode', 'CurrentJobName', 'CurrentNozzle', 'CurrentPosition', 'CurrentSessionLength', 'CurrentWasher', 'EventName', 'IsIdleInGame', 'IsInMenu', 'LastItemPurchased', 'LastJobCompleted', 'LastStudyPromptType', 'LastSubtaskCompleted', 'LastTaskCompleted', 'LevelProgressionAmount', 'RewardId']
- CSV columns not in codebook: ['Time', 'Time_utc', 'age', 'country', 'first_login', 'gender', 'last_login', 'logins', 'n_demographics', 'pid', 'response', 'responses']

## 7. Odd values

- demographics.first_login: declared TIMESTAMP but inferred string
- demographics.last_login: declared TIMESTAMP but inferred string
- exited_game.CurrentSessionLength: negative 5
- game_saved.CurrentSessionLength: negative 10
- job_completed.CurrentSessionLength: negative 2
- job_exited.CurrentSessionLength: negative 10
- job_started.CurrentSessionLength: negative 8
- mood_reported.CurrentSessionLength: negative 1
- study_prompt_answered.CurrentSessionLength: negative 7
- study_reward_claimed.RewardId: negative 14,040; declared VARCHAR but inferred int
- study_reward_unlocked.RewardId: negative 8,030; declared VARCHAR but inferred int
- update_current_state.CumulativeTimeSpentInLevel: declared VARCHAR but inferred float
- update_current_state.CurrentSessionLength: negative 1,659

## Run info

| file | seconds | rows | chunks |
|---|---|---|---|
| demographics | 0.2 | 11080 | 1 |
| exited_game | 1.5 | 105869 | 1 |
| game_saved | 101.9 | 8482454 | 17 |
| item_purchased | 3.0 | 306975 | 1 |
| job_completed | 2.0 | 155100 | 1 |
| job_exited | 3.1 | 240417 | 1 |
| job_resumed | 0.8 | 67682 | 1 |
| job_started | 2.0 | 176824 | 1 |
| mood_reported | 0.4 | 24107 | 1 |
| player_logged_in | 0.9 | 113004 | 1 |
| study_prompt_answered | 10.1 | 702209 | 2 |
| study_reward_claimed | 0.3 | 17126 | 1 |
| study_reward_unlocked | 0.2 | 9623 | 1 |
| subtask_completed | 218.1 | 14376699 | 29 |
| task_completed | 3.4 | 212818 | 1 |
| update_current_state | 207.8 | 12710590 | 26 |

Capped lists: distinct counts above 200,000 are not tracked (shown as '>200000', no top values). Numeric p50 is from a per-chunk sample of up to 2,000 values per column (not exact). Dup and newline checks use exact hashing / newline counts.
Skipped: none (all 16 CSVs are profiled; codebook read; schema.sql parsed).
