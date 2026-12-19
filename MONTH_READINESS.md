# MONTH_READINESS — كل قطعة في الأيام الثلاثين القادمة

أُنشئ 2026-12-19T02:46Z من `python -m growth.inventory` (يُعاد بناؤه بعد كل حفظ).

## دفعة التسليم الحالية

من الاثنين 14 ديسمبر 2026 الساعة 03:00 بالأردن (= 00:00 UTC) حتى الأربعاء 13 يناير 2027 الساعة 03:00 بالأردن (= 13 يناير 00:00 UTC، غير شامل)، أي 30 يوماً من 14/12/2026 إلى 12/01/2027.

| النوع | المطلوب | جاهز فعلاً (ملف نهائي محفوظ اجتاز الفحص، أو منشور) | المتبقي |
|---|---|---|---|
| شورت | 90 | 90 | 0 |
| شورت إبداعي | 60 | 60 | 0 |
| وثائقي | 15 | 15 | 0 |
| مقتطف وثائقي | 45 | 46 | 0 |

التجهيز يكتمل عند وجود الملف النهائي لكل قطعة؛ النشر يبقى موزعاً على الجدول.

| النوع | نص جاهز | فيديو مُنتَج | اجتاز المراجعة | مجدول بملف نهائي | منشور | مخطط فقط | المتبقي للتجهيز |
|---|---|---|---|---|---|---|---|
| شورت | 100 | 100 | 100 | 100 | 0 | 0 | 0 |
| شورت إبداعي | 50 | 50 | 50 | 50 | 0 | 0 | 0 |
| وثائقي | 12 | 12 | 12 | 12 | 0 | 0 | 3 |
| مقتطف وثائقي | 40 | 40 | 40 | 40 | 0 | 0 | 0 |
| **المجموع** | 202 | 202 | 202 | 202 | 0 | 0 | 3 |

"اجتاز المراجعة" = فحوص آلية: فحص المحتوى، تطابق اللقطات مع النص، فحص الاستوديو (إطارات سوداء، المدة، الصوت، الترجمة)، الصوت الطبيعي، وفحوص الوثائقي/المقتطف. لا توجد مراجعة بشرية.

| موعد الأردن | UTC | النوع | المعرّف | الموضوع | الحالة | الملف النهائي | الروابط |
|---|---|---|---|---|---|---|---|
| السبت 19/12 07:40 | 19/12 04:40 | شورت إبداعي | c011-fresh-water | Only About 2.5 Percent of Earth's Water Is Fresh | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c011-fresh-water.tar (sha256 bd0e9c2347) | — |
| السبت 19/12 09:10 | 19/12 06:10 | مقتطف وثائقي | d07-1-moment-arctic-survivors | How Arctic Foxes Really Hunt | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d07-1-moment-arctic-survivors.tar (sha256 7dbf039f3d) | — |
| السبت 19/12 15:40 | 19/12 12:40 | شورت إبداعي | c012-tallest-tree | The Tallest Known Tree Is Taller Than the Statue of Liberty | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c012-tallest-tree.tar (sha256 d8c0db74d7) | — |
| السبت 19/12 18:40 | 19/12 15:40 | شورت | 028-banana-radioactive | Bananas Are Slightly Radioactive | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/028-banana-radioactive.tar (sha256 ccce47aa6a) | — |
| السبت 19/12 21:10 | 19/12 18:10 | مقتطف وثائقي | d07-2-fact-arctic-survivors | Many Arctic Birds Do Not Stay for the Winter | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d07-2-fact-arctic-survivors.tar (sha256 a94ffe292d) | — |
| الأحد 20/12 03:40 | 20/12 00:40 | شورت | 029-stomach-acid-lining | Your Stomach Makes a New Lining Every Few Days | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/029-stomach-acid-lining.tar (sha256 6cf2a9be51) | — |
| الأحد 20/12 05:40 | 20/12 02:40 | شورت | 030-space-silence | Space Is Completely Silent | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/030-space-silence.tar (sha256 8adf840f2f) | — |
| الأحد 20/12 07:40 | 20/12 04:40 | شورت إبداعي | c013-blue-sky | The Sky Is Blue Because Air Scatters Blue Light Most | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c013-blue-sky.tar (sha256 94eaa9a08c) | — |
| الأحد 20/12 14:25 | 20/12 11:25 | مقتطف وثائقي | d07-3-teaser-arctic-survivors | Frozen Kingdom / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d07-3-teaser-arctic-survivors.tar (sha256 5ad755c3bf) | — |
| الأحد 20/12 15:40 | 20/12 12:40 | شورت إبداعي | c014-space-station-basketball | On a Basketball-Sized Earth, the Space Station Orbits Under a Centimetre Up | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c014-space-station-basketball.tar (sha256 7b6ad998bf) | — |
| الأحد 20/12 18:40 | 20/12 15:40 | شورت | 031-koala-sleep | Koalas Sleep Up to 20 Hours a Day | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/031-koala-sleep.tar (sha256 19e7a2cd88) | — |
| الأحد 20/12 23:10 | 20/12 20:10 | وثائقي | 08-volcanoes-earth-on-fire | Earth on Fire: The Power of Volcanoes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/08-volcanoes-earth-on-fire.tar (sha256 01fc8ad915) | — |
| الاثنين 21/12 03:40 | 21/12 00:40 | شورت | 032-goldfish-memory-myth | Goldfish Don't Have 3-Second Memories | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/032-goldfish-memory-myth.tar (sha256 adfd28b14a) | — |
| الاثنين 21/12 05:40 | 21/12 02:40 | شورت | 033-earth-speed | You're Moving 107,000 km/h Right Now | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/033-earth-speed.tar (sha256 b6a4d6fb4c) | — |
| الاثنين 21/12 07:40 | 21/12 04:40 | شورت إبداعي | c015-moth-hearing | A Moth Can Hear Higher Pitches Than Any Other Animal Tested | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c015-moth-hearing.tar (sha256 dadf8d2259) | — |
| الاثنين 21/12 08:55 | 21/12 05:55 | مقتطف وثائقي | d08-1-moment-volcanoes-earth-on-fire | Sometimes an Underwater Volcano Grows Tall Enough to Break the Surface | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d08-1-moment-volcanoes-earth-on-fire.tar (sha256 5e9c8cdf36) | — |
| الاثنين 21/12 15:40 | 21/12 12:40 | شورت إبداعي | c016-lung-surface | Your Lungs Hide About 480 Million Tiny Air Sacs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c016-lung-surface.tar (sha256 323250bd0d) | — |
| الاثنين 21/12 17:10 | 21/12 14:10 | مقتطف وثائقي | d08-2-teaser-volcanoes-earth-on-fire | Earth on Fire / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d08-2-teaser-volcanoes-earth-on-fire.tar (sha256 d00536451f) | — |
| الاثنين 21/12 17:10 | 21/12 14:10 | مقتطف وثائقي | d08-2-fact-volcanoes-earth-on-fire | Yellowstone's Last Giant Eruption Happened Around 630,000 Years Ago | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d08-2-fact-volcanoes-earth-on-fire.tar (sha256 2f6f9fb4ce) | — |
| الاثنين 21/12 18:40 | 21/12 15:40 | شورت | 034-elephant-ground-hearing | Elephants Can Hear With Their Feet | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/034-elephant-ground-hearing.tar (sha256 288d0d6e26) | — |
| الثلاثاء 22/12 03:40 | 22/12 00:40 | شورت | 040-frozen-frog | The Frog That Freezes Solid | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/040-frozen-frog.tar (sha256 626e752bd1) | — |
| الثلاثاء 22/12 05:40 | 22/12 02:40 | شورت | 041-axolotl-regeneration | Axolotls Can Regrow Body Parts | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/041-axolotl-regeneration.tar (sha256 aeaf417e62) | — |
| الثلاثاء 22/12 07:40 | 22/12 04:40 | شورت إبداعي | c017-stubbed-toe | Why You Feel a Stubbed Toe Twice | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c017-stubbed-toe.tar (sha256 efbd12dfe4) | — |
| الثلاثاء 22/12 11:10 | 22/12 08:10 | مقتطف وثائقي | d08-3-teaser-volcanoes-earth-on-fire | Earth on Fire / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d08-3-teaser-volcanoes-earth-on-fire.tar (sha256 98f0a52705) | — |
| الثلاثاء 22/12 15:40 | 22/12 12:40 | شورت إبداعي | c018-virus-scale | 700 Flu Viruses Could Line Up Across One Human Hair | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c018-virus-scale.tar (sha256 e4e18add8e) | — |
| الثلاثاء 22/12 18:40 | 22/12 15:40 | شورت | 042-electric-eel | A Fish That Makes Its Own Electricity | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/042-electric-eel.tar (sha256 e157dc4347) | — |
| الأربعاء 23/12 03:10 | 23/12 00:10 | وثائقي | 09-masters-of-disguise | Masters of Disguise: The Secret Art of Animal Camouflage | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/09-masters-of-disguise.tar (sha256 266a1fc897) | — |
| الأربعاء 23/12 03:40 | 23/12 00:40 | شورت | 043-chameleon-color | The Truth About Chameleon Colors | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/043-chameleon-color.tar (sha256 7be16adf3a) | — |
| الأربعاء 23/12 05:40 | 23/12 02:40 | شورت | 044-lyrebird-mimic | The Bird That Mimics Machines | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/044-lyrebird-mimic.tar (sha256 6766750509) | — |
| الأربعاء 23/12 07:40 | 23/12 04:40 | شورت إبداعي | c019-lituya-bay-wave | A Wave in Alaska Reached 524 Metres Up a Mountain | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c019-lituya-bay-wave.tar (sha256 ee042f084b) | — |
| الأربعاء 23/12 09:10 | 23/12 06:10 | مقتطف وثائقي | d10-1-moment-coral-reefs-cities-under-the-sea | Some Hunters Team Up Across Species | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d10-1-moment-coral-reefs-cities-under-the-sea.tar (sha256 4b9679e9b6) | — |
| الأربعاء 23/12 15:40 | 23/12 12:40 | شورت إبداعي | c020-record-hailstone | The Biggest Hailstone on Record Was 20 Centimetres Wide | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c020-record-hailstone.tar (sha256 3bc9e9bf90) | — |
| الأربعاء 23/12 18:40 | 23/12 15:40 | شورت | 045-brain-energy | Your Brain Runs on 20 Watts | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/045-brain-energy.tar (sha256 150ede29c8) | — |
| الأربعاء 23/12 21:10 | 23/12 18:10 | مقتطف وثائقي | d10-2-fact-coral-reefs-cities-under-the-sea | Polyps Take Minerals From Seawater to Build Hard Skeletons of Limestone | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d10-2-fact-coral-reefs-cities-under-the-sea.tar (sha256 1d077c0c8e) | — |
| الخميس 24/12 03:40 | 24/12 00:40 | شورت | 046-bone-remodeling | Your Bones Are Constantly Rebuilding | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/046-bone-remodeling.tar (sha256 95bc039ff2) | — |
| الخميس 24/12 05:40 | 24/12 02:40 | شورت | 047-eye-blind-spot | Why Your Brain Has a Blind Spot | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/047-eye-blind-spot.tar (sha256 1b9dd46884) | — |
| الخميس 24/12 07:40 | 24/12 04:40 | شورت إبداعي | c021-coldest-air-vostok | Antarctica's Air Once Got Colder Than Dry Ice | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c021-coldest-air-vostok.tar (sha256 736e091abf) | — |
| الخميس 24/12 14:25 | 24/12 11:25 | مقتطف وثائقي | d10-3-teaser-coral-reefs-cities-under-the-sea | Cities Under the Sea / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d10-3-teaser-coral-reefs-cities-under-the-sea.tar (sha256 5e291d29c1) | — |
| الخميس 24/12 15:40 | 24/12 12:40 | شورت إبداعي | c022-how-gps-works | Your Phone Finds You by Timing Signals From Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c022-how-gps-works.tar (sha256 2f284a9904) | — |
| الخميس 24/12 18:40 | 24/12 15:40 | شورت | 048-dna-length | Your DNA Is Surprisingly Long | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/048-dna-length.tar (sha256 044c62ce6b) | — |
| الخميس 24/12 23:10 | 24/12 20:10 | وثائقي | 10-coral-reefs-cities-under-the-sea | Cities Under the Sea: The Hidden Life of Coral Reefs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/10-coral-reefs-cities-under-the-sea.tar (sha256 9a50ef0059) | — |
| الجمعة 25/12 03:40 | 25/12 00:40 | شورت | 050-mars-blue-sunset | Mars Has Blue Sunsets | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/050-mars-blue-sunset.tar (sha256 c5cff52822) | — |
| الجمعة 25/12 05:40 | 25/12 02:40 | شورت | 051-diamond-rain | It May Rain Diamonds on Other Planets | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/051-diamond-rain.tar (sha256 8d9aaee090) | — |
| الجمعة 25/12 07:40 | 25/12 04:40 | شورت إبداعي | c023-locating-earthquakes | How Scientists Find Where an Earthquake Started | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c023-locating-earthquakes.tar (sha256 127abdaab1) | — |
| الجمعة 25/12 08:55 | 25/12 05:55 | مقتطف وثائقي | d09-1-moment-masters-of-disguise | The Orchid Mantis of Southeast Asia Looks Like a Pink and White Flower | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d09-1-moment-masters-of-disguise.tar (sha256 1313d1b181) | — |
| الجمعة 25/12 15:40 | 25/12 12:40 | شورت إبداعي | c024-how-submarines-dive | A Submarine Sinks by Letting the Sea In | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c024-how-submarines-dive.tar (sha256 e08574bd75) | — |
| الجمعة 25/12 17:10 | 25/12 14:10 | مقتطف وثائقي | d09-2-fact-masters-of-disguise | The True Masters of Colour Change Live in the Sea | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d09-2-fact-masters-of-disguise.tar (sha256 332efd12d6) | — |
| الجمعة 25/12 18:40 | 25/12 15:40 | شورت | 052-moon-moving-away | The Moon Is Moving Away | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/052-moon-moving-away.tar (sha256 b91bec8588) | — |
| السبت 26/12 03:40 | 26/12 00:40 | شورت | 053-time-dilation | Time Moves Differently in Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/053-time-dilation.tar (sha256 3a26efb9e6) | — |
| السبت 26/12 05:40 | 26/12 02:40 | شورت | 054-antarctica-desert | Antarctica Is a Desert | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/054-antarctica-desert.tar (sha256 523f70ff4d) | — |
| السبت 26/12 07:40 | 26/12 04:40 | شورت إبداعي | c025-earth-history-one-day | If Earth's History Were One Day, Humans Arrive 6 Seconds Before Midnight | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c025-earth-history-one-day.tar (sha256 db91dee24f) | — |
| السبت 26/12 11:10 | 26/12 08:10 | مقتطف وثائقي | d09-3-teaser-masters-of-disguise | Masters of Disguise / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d09-3-teaser-masters-of-disguise.tar (sha256 3cccf607d8) | — |
| السبت 26/12 15:40 | 26/12 12:40 | شورت إبداعي | c026-mars-gravity | On Mars You Would Weigh 38 Percent as Much | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c026-mars-gravity.tar (sha256 52281d794e) | — |
| السبت 26/12 18:40 | 26/12 15:40 | شورت | 055-water-triple-point | Water Can Boil and Freeze Together | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/055-water-triple-point.tar (sha256 2e92c50f0c) | — |
| الأحد 27/12 03:10 | 27/12 00:10 | وثائقي | 11-wild-weather | Wild Weather: The Science of Earth's Most Powerful Storms | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/11-wild-weather.tar (sha256 3630368fa7) | — |
| الأحد 27/12 03:40 | 27/12 00:40 | شورت | 056-earth-magnetic-shield | The Earth Has a Hidden Magnetic Shield | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/056-earth-magnetic-shield.tar (sha256 9b4870b472) | — |
| الأحد 27/12 05:40 | 27/12 02:40 | شورت | 057-roman-concrete | Ancient Romans Made Remarkable Concrete | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/057-roman-concrete.tar (sha256 99efea115d) | — |
| الأحد 27/12 07:40 | 27/12 04:40 | شورت إبداعي | c027-weight-of-air | Every Square Metre Carries 10 Tonnes of Air | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c027-weight-of-air.tar (sha256 2690253ea1) | — |
| الأحد 27/12 09:10 | 27/12 06:10 | مقتطف وثائقي | d11-1-moment-wild-weather | At Any Moment, Around 2,000 Thunderstorms Are Rumbling Somewhere on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d11-1-moment-wild-weather.tar (sha256 1980bbc33c) | — |
| الأحد 27/12 15:40 | 27/12 12:40 | شورت إبداعي | c028-ant-count | There Are About 20 Quadrillion Ants on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c028-ant-count.tar (sha256 8cb54a5756) | — |
| الأحد 27/12 18:40 | 27/12 15:40 | شورت | 058-underground-fungal-networks | Some Trees Share Resources Underground | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/058-underground-fungal-networks.tar (sha256 77bdf8c901) | — |
| الأحد 27/12 21:10 | 27/12 18:10 | مقتطف وثائقي | d11-2-fact-wild-weather | Lightning Can Travel Astonishing Distances | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d11-2-fact-wild-weather.tar (sha256 5350b7abeb) | — |
| الاثنين 28/12 03:40 | 28/12 00:40 | شورت | 059-bee-waggle-dance | Bees Give Directions by Dancing | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/059-bee-waggle-dance.tar (sha256 2df801a7dd) | — |
| الاثنين 28/12 05:40 | 28/12 02:40 | شورت | 060-bamboo-growth | This Plant Can Grow Almost a Meter a Day | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/060-bamboo-growth.tar (sha256 44ae1e2043) | — |
| الاثنين 28/12 07:40 | 28/12 04:40 | شورت إبداعي | c029-antarctic-ice | If Antarctica's Ice Melted, Seas Would Rise About 58 Metres | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c029-antarctic-ice.tar (sha256 36d1f11487) | — |
| الاثنين 28/12 14:25 | 28/12 11:25 | مقتطف وثائقي | d11-3-teaser-wild-weather | Wild Weather / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d11-3-teaser-wild-weather.tar (sha256 5d15582b13) | — |
| الاثنين 28/12 15:40 | 28/12 12:40 | شورت إبداعي | c030-amazon-river-flow | Every Second the Amazon Pours 209,000 Tonnes of Water Into the Sea | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c030-amazon-river-flow.tar (sha256 6276563a6a) | — |
| الاثنين 28/12 18:40 | 28/12 15:40 | شورت | 061-owl-neck | Owls Can't Move Their Eyes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/061-owl-neck.tar (sha256 91fa56e4c9) | — |
| الاثنين 28/12 23:10 | 28/12 20:10 | وثائقي | 12-great-migrations | The Great Migrations: Epic Journeys of the Animal Kingdom | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/12-great-migrations.tar (sha256 01682417e4) | — |
| الثلاثاء 29/12 03:40 | 29/12 00:40 | شورت | 062-platypus-glow | Platypuses Glow Under UV Light | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/062-platypus-glow.tar (sha256 c5a947ad72) | — |
| الثلاثاء 29/12 05:40 | 29/12 02:40 | شورت | 063-cats-sweet | Cats Can't Taste Sweet | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/063-cats-sweet.tar (sha256 0672d8579d) | — |
| الثلاثاء 29/12 07:40 | 29/12 04:40 | شورت إبداعي | c031-oldest-tree | A Living Tree in California Is Older Than the Great Pyramid | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c031-oldest-tree.tar (sha256 ed67612c6d) | — |
| الثلاثاء 29/12 08:55 | 29/12 05:55 | مقتطف وثائقي | d13-1-moment-the-moon | Look at the Moon Through Binoculars, and You Can See Its Scars | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d13-1-moment-the-moon.tar (sha256 e818a4be6c) | — |
| الثلاثاء 29/12 15:40 | 29/12 12:40 | شورت إبداعي | c032-thundercloud-height | Some Thunderclouds Tower Twice as High as Everest | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c032-thundercloud-height.tar (sha256 6b04656332) | — |
| الثلاثاء 29/12 17:10 | 29/12 14:10 | مقتطف وثائقي | d13-2-fact-the-moon | Many Living Things Keep Time by the Moon | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d13-2-fact-the-moon.tar (sha256 e60f29e720) | — |
| الثلاثاء 29/12 18:40 | 29/12 15:40 | شورت | 064-dolphin-names | Dolphins Have Names | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/064-dolphin-names.tar (sha256 80670aa85c) | — |
| الأربعاء 30/12 03:40 | 30/12 00:40 | شورت | 065-rats-laugh | Rats Laugh When You Tickle Them | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/065-rats-laugh.tar (sha256 8270b353f0) | — |
| الأربعاء 30/12 05:40 | 30/12 02:40 | شورت | 066-pando-forest | One of the Largest Living Things Is a Forest | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/066-pando-forest.tar (sha256 de11ae25bf) | — |
| الأربعاء 30/12 07:40 | 30/12 04:40 | شورت إبداعي | c033-ancient-starlight | You Can See Light That Left 2.5 Million Years Ago | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c033-ancient-starlight.tar (sha256 872a4e9dbe) | — |
| الأربعاء 30/12 11:10 | 30/12 08:10 | مقتطف وثائقي | d13-3-teaser-the-moon | The Moon / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d13-3-teaser-the-moon.tar (sha256 a4cc3849f7) | — |
| الأربعاء 30/12 15:40 | 30/12 12:40 | شورت إبداعي | c034-raindrop-shape | Raindrops Aren't Shaped Like Tears | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c034-raindrop-shape.tar (sha256 bc65892abb) | — |
| الأربعاء 30/12 18:40 | 30/12 15:40 | شورت | 067-olympus-mons | The Tallest Volcano in the Solar System | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/067-olympus-mons.tar (sha256 30c9174f36) | — |
| الخميس 31/12 03:10 | 31/12 00:10 | وثائقي | 13-the-moon | The Moon: Secrets of Our Closest Neighbour in Real NASA Images | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/13-the-moon.tar (sha256 0f538eb819) | — |
| الخميس 31/12 03:40 | 31/12 00:40 | شورت | 068-great-red-spot | A Storm Bigger Than Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/068-great-red-spot.tar (sha256 0737f438c7) | — |
| الخميس 31/12 05:40 | 31/12 02:40 | شورت | 069-half-microbe | You're About Half Microbe | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/069-half-microbe.tar (sha256 09e459cf4c) | — |
| الخميس 31/12 07:40 | 31/12 04:40 | شورت إبداعي | c035-insect-species | Most Insect Species Have Never Been Named | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c035-insect-species.tar (sha256 fce2b013ee) | — |
| الخميس 31/12 09:10 | 31/12 06:10 | مقتطف وثائقي | d12-1-moment-great-migrations | Wildebeest Are Chasing Fresh Grass | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d12-1-moment-great-migrations.tar (sha256 4caea1448d) | — |
| الخميس 31/12 15:40 | 31/12 12:40 | شورت إبداعي | c036-mantis-shrimp-colour | Mantis Shrimp Have 12 Colour Receptors but Struggle With Colours | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c036-mantis-shrimp-colour.tar (sha256 cf0f5f2d89) | — |
| الخميس 31/12 18:40 | 31/12 15:40 | شورت | 070-glass-myth | Old Windows Don't Prove Glass Is Liquid | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/070-glass-myth.tar (sha256 5fa6f7faff) | — |
| الخميس 31/12 21:10 | 31/12 18:10 | مقتطف وثائقي | d12-2-fact-great-migrations | On Christmas Island in the Indian Ocean, the Forest Floor Turns Red | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d12-2-fact-great-migrations.tar (sha256 ef72f33f35) | — |
| الجمعة 01/01 03:40 | 01/01 00:40 | شورت | 071-bats-flight | The Only Mammals That Truly Fly | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/071-bats-flight.tar (sha256 8cab75ae7c) | — |
| الجمعة 01/01 05:40 | 01/01 02:40 | شورت | 072-starfish-no-blood | Starfish Have No Blood | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/072-starfish-no-blood.tar (sha256 d02ce45ffa) | — |
| الجمعة 01/01 07:40 | 01/01 04:40 | شورت إبداعي | c037-earth-layers | What You'd Pass Digging 6,371 Kilometres to Earth's Centre | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c037-earth-layers.tar (sha256 ea00ddc984) | — |
| الجمعة 01/01 14:25 | 01/01 11:25 | مقتطف وثائقي | d12-3-teaser-great-migrations | The Great Migrations / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d12-3-teaser-great-migrations.tar (sha256 08e566156d) | — |
| الجمعة 01/01 15:40 | 01/01 12:40 | شورت إبداعي | c038-water-residence | Water Stays in the Air for Only About 9 Days | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c038-water-residence.tar (sha256 8480514e06) | — |
| الجمعة 01/01 18:40 | 01/01 15:40 | شورت | 073-emperor-penguin-dive | Penguins Dive Deeper Than Submarines Once Did | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/073-emperor-penguin-dive.tar (sha256 55f2a9d395) | — |
| الجمعة 01/01 23:10 | 01/01 20:10 | وثائقي | 14-dinosaurs-what-fossils-reveal | Dinosaurs: What the Fossils Really Reveal | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/14-dinosaurs-what-fossils-reveal.tar (sha256 68694ed84c) | — |
| السبت 02/01 03:40 | 02/01 00:40 | شورت | 074-strawberry-not-berry | Strawberries Aren't Berries | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/074-strawberry-not-berry.tar (sha256 5e2f403ab2) | — |
| السبت 02/01 05:40 | 02/01 02:40 | شورت | 075-peregrine-falcon | The Fastest Animal on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/075-peregrine-falcon.tar (sha256 928085c868) | — |
| السبت 02/01 07:40 | 02/01 04:40 | شورت إبداعي | c039-highest-flying-birds | A Vulture Once Hit a Plane 11,300 Metres Up | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c039-highest-flying-birds.tar (sha256 3509af177b) | — |
| السبت 02/01 08:55 | 02/01 05:55 | مقتطف وثائقي | d15-1-moment-human-body-incredible-machine | Your First Line of Defence Is Your Skin, Your Body's Largest Organ | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d15-1-moment-human-body-incredible-machine.tar (sha256 f1edab4a3d) | — |
| السبت 02/01 15:40 | 02/01 12:40 | شورت إبداعي | c040-venus-hotter-than-mercury | Venus Is Hotter Than Mercury, Though Farther From the Sun | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c040-venus-hotter-than-mercury.tar (sha256 a073e97102) | — |
| السبت 02/01 17:10 | 02/01 14:10 | مقتطف وثائقي | d15-2-fact-human-body-incredible-machine | An Adult Skeleton Has 206 Bones | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d15-2-fact-human-body-incredible-machine.tar (sha256 14ddac4267) | — |
| السبت 02/01 18:40 | 02/01 15:40 | شورت | 076-sound-in-water | Sound Travels 4 Times Faster in Water | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/076-sound-in-water.tar (sha256 a86c834fa1) | — |
| الأحد 03/01 03:40 | 03/01 00:40 | شورت | 077-boomerang-nebula | The Coldest Place in the Universe | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/077-boomerang-nebula.tar (sha256 856d81beb0) | — |
| الأحد 03/01 05:40 | 03/01 02:40 | شورت | 078-earth-core-heat | Earth's Core Is as Hot as the Sun's Surface | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/078-earth-core-heat.tar (sha256 7635fdbea9) | — |
| الأحد 03/01 07:40 | 03/01 04:40 | شورت إبداعي | c041-milky-way-black-hole | Our Galaxy's Central Black Hole Weighs 4 Million Suns | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c041-milky-way-black-hole.tar (sha256 9c60f60480) | — |
| الأحد 03/01 11:10 | 03/01 08:10 | مقتطف وثائقي | d15-3-teaser-human-body-incredible-machine | The Human Body / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d15-3-teaser-human-body-incredible-machine.tar (sha256 f0457e09d3) | — |
| الأحد 03/01 15:40 | 03/01 12:40 | شورت إبداعي | c042-atoms-empty-space | Atoms Are Almost Entirely Empty Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c042-atoms-empty-space.tar (sha256 9a863c74e2) | — |
| الأحد 03/01 18:40 | 03/01 15:40 | شورت | 079-shorter-days | Days Used to Be Shorter | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/079-shorter-days.tar (sha256 8b4ebf8e89) | — |
| الاثنين 04/01 03:10 | 04/01 00:10 | وثائقي | 15-human-body-incredible-machine | The Human Body: The Incredible Machine Inside You | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/15-human-body-incredible-machine.tar (sha256 58cc7d29a0) | — |
| الاثنين 04/01 03:40 | 04/01 00:40 | شورت | 080-hippo-sunscreen | Hippos Make Their Own Sunscreen | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/080-hippo-sunscreen.tar (sha256 0002b8c064) | — |
| الاثنين 04/01 05:40 | 04/01 02:40 | شورت | 081-orca-dialects | Orca Families Speak Their Own Dialects | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/081-orca-dialects.tar (sha256 6445c71c09) | — |
| الاثنين 04/01 07:40 | 04/01 04:40 | شورت إبداعي | c043-why-ice-floats | Ice Floats Because Water Expands When It Freezes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c043-why-ice-floats.tar (sha256 264fd4b389) | — |
| الاثنين 04/01 09:10 | 04/01 06:10 | مقتطف وثائقي | d14-1-moment-dinosaurs-what-fossils-reveal | Not Every Dinosaur Was Huge | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d14-1-moment-dinosaurs-what-fossils-reveal.tar (sha256 e45be64138) | — |
| الاثنين 04/01 15:40 | 04/01 12:40 | شورت إبداعي | c044-flying-on-titan | On Saturn's Moon Titan, You Could Fly by Flapping Wings | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c044-flying-on-titan.tar (sha256 8d72aa4255) | — |
| الاثنين 04/01 18:40 | 04/01 15:40 | شورت | 082-turtle-magnetic-map | Sea Turtles Navigate With Earth's Magnetic Field | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/082-turtle-magnetic-map.tar (sha256 87c125923a) | — |
| الاثنين 04/01 21:10 | 04/01 18:10 | مقتطف وثائقي | d14-2-fact-dinosaurs-what-fossils-reveal | Since Then, Feathers Have Been Found on Many Kinds of Dinosaurs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d14-2-fact-dinosaurs-what-fossils-reveal.tar (sha256 d04643395a) | — |
| الثلاثاء 05/01 03:40 | 05/01 00:40 | شورت | 083-arctic-tern-migration | The Bird That Flies to the Moon and Back | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/083-arctic-tern-migration.tar (sha256 5bc48d0ca5) | — |
| الثلاثاء 05/01 05:40 | 05/01 02:40 | شورت | 084-humpback-bubble-net | Humpback Whales Hunt With Nets Made of Bubbles | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/084-humpback-bubble-net.tar (sha256 3114d99ebc) | — |
| الثلاثاء 05/01 07:40 | 05/01 04:40 | شورت إبداعي | c045-moon-one-face | We Only Ever See One Side of the Moon | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c045-moon-one-face.tar (sha256 3577488b0c) | — |
| الثلاثاء 05/01 14:25 | 05/01 11:25 | مقتطف وثائقي | d14-3-teaser-dinosaurs-what-fossils-reveal | Dinosaurs / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d14-3-teaser-dinosaurs-what-fossils-reveal.tar (sha256 026a8ecb9c) | — |
| الثلاثاء 05/01 15:40 | 05/01 12:40 | شورت إبداعي | c046-sun-energy-journey | Energy From the Sun's Core Takes Thousands of Years to Escape | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c046-sun-energy-journey.tar (sha256 8cd0854079) | — |
| الثلاثاء 05/01 18:40 | 05/01 15:40 | شورت | 085-europa-ocean | This Moon May Hold More Water Than Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/085-europa-ocean.tar (sha256 9eff78b2f7) | — |
| الثلاثاء 05/01 23:10 | 05/01 20:10 | وثائقي | 16-strange-science | Strange Science: Nature's Weirdest Phenomena Explained | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/16-strange-science.tar (sha256 acf7ef3de1) | — |
| الأربعاء 06/01 03:40 | 06/01 00:40 | شورت | 086-birds-are-dinosaurs | Birds Are Living Dinosaurs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/086-birds-are-dinosaurs.tar (sha256 865576d344) | — |
| الأربعاء 06/01 05:40 | 06/01 02:40 | شورت | 087-aurora-colours | Why Auroras Glow Green and Red | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/087-aurora-colours.tar (sha256 9bfa84e6a1) | — |
| الأربعاء 06/01 07:40 | 06/01 04:40 | شورت إبداعي | c047-dog-nose | A Dog's Nose Has Up to 300 Million Scent Receptors | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c047-dog-nose.tar (sha256 c469a14580) | — |
| الأربعاء 06/01 08:55 | 06/01 05:55 | مقتطف وثائقي | d16-1-moment-strange-science | Soil Bacteria Make the Smell of Rain on Purpose | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d16-1-moment-strange-science.tar (sha256 c1367d15f0) | — |
| الأربعاء 06/01 15:40 | 06/01 12:40 | شورت إبداعي | c048-distance-to-horizon | The Horizon Is Less Than 5 Kilometres Away | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c048-distance-to-horizon.tar (sha256 0d11a260b7) | — |
| الأربعاء 06/01 17:10 | 06/01 14:10 | مقتطف وثائقي | d16-2-fact-strange-science | Hair Ice Puzzled Scientists for a Century | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d16-2-fact-strange-science.tar (sha256 e701d10f18) | — |
| الأربعاء 06/01 18:40 | 06/01 15:40 | شورت | 088-glowing-waves | Why Some Beaches Glow Blue at Night | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/088-glowing-waves.tar (sha256 1939c38f7a) | — |
| الخميس 07/01 03:40 | 07/01 00:40 | شورت | 089-sahara-feeds-amazon | The Sahara Desert Fertilises the Amazon | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/089-sahara-feeds-amazon.tar (sha256 1cb118a328) | — |
| الخميس 07/01 05:40 | 07/01 02:40 | شورت | 090-archerfish-spit | The Fish That Shoots Insects Out of the Air | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/090-archerfish-spit.tar (sha256 198b943b4f) | — |
| الخميس 07/01 07:40 | 07/01 04:40 | شورت إبداعي | c049-onions-tears | Onions Make You Cry With a Chemical Defence | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c049-onions-tears.tar (sha256 1173d0d61b) | — |
| الخميس 07/01 11:10 | 07/01 08:10 | مقتطف وثائقي | d16-3-teaser-strange-science | Strange Science / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d16-3-teaser-strange-science.tar (sha256 5eb7116fd0) | — |
| الخميس 07/01 15:40 | 07/01 12:40 | شورت إبداعي | c050-rainbows-are-circles | Every Rainbow Is Actually a Circle | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c050-rainbows-are-circles.tar (sha256 2369490789) | — |
| الخميس 07/01 18:40 | 07/01 15:40 | شورت | 091-camel-hump-fat | A Camel's Hump Is Full of Fat, Not Water | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/091-camel-hump-fat.tar (sha256 c9c72339bd) | — |
| الجمعة 08/01 03:10 | 08/01 00:10 | وثائقي | 17-scientific-mysteries | Unsolved: The Biggest Mysteries Science Still Can't Explain | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/17-scientific-mysteries.tar (sha256 81dee7b86d) | — |
| الجمعة 08/01 03:40 | 08/01 00:40 | شورت | 092-sea-otter-fur | Sea Otters Have the Densest Fur of Any Animal | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/092-sea-otter-fur.tar (sha256 0429a8d4dd) | — |
| الجمعة 08/01 05:40 | 08/01 02:40 | شورت | 093-owl-silent-flight | How Owls Fly in Total Silence | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/093-owl-silent-flight.tar (sha256 152391b3a3) | — |
| الجمعة 08/01 07:40 | 08/01 04:40 | شورت إبداعي | c051-bay-of-fundy-tides | Tides in Canada's Bay of Fundy Rise Up to 16 Metres | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c051-bay-of-fundy-tides.tar (sha256 821312ed9b) | — |
| الجمعة 08/01 09:10 | 08/01 06:10 | مقتطف وثائقي | d17-1-moment-scientific-mysteries | The Brain Clears Away Waste Much Faster During Sleep than When Awake | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d17-1-moment-scientific-mysteries.tar (sha256 51f547c513) | — |
| الجمعة 08/01 15:40 | 08/01 12:40 | شورت إبداعي | c052-asteroid-belt-empty | The Asteroid Belt Is Mostly Empty Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c052-asteroid-belt-empty.tar (sha256 96ce81540a) | — |
| الجمعة 08/01 18:40 | 08/01 15:40 | شورت | 094-penguin-pebbles | Some Penguins Propose With Pebbles | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/094-penguin-pebbles.tar (sha256 6687732bd9) | — |
| الجمعة 08/01 21:10 | 08/01 18:10 | مقتطف وثائقي | d17-2-fact-scientific-mysteries | Many Scientists Doubted That Ball Lightning Was Real | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d17-2-fact-scientific-mysteries.tar (sha256 8be7c3ce23) | — |
| السبت 09/01 03:40 | 09/01 00:40 | شورت | 095-ostrich-eye-brain | An Ostrich's Eye Is Bigger Than Its Brain | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/095-ostrich-eye-brain.tar (sha256 f7c6fe4d07) | — |
| السبت 09/01 05:40 | 09/01 02:40 | شورت | 096-dragonfly-hunters | Dragonflies Catch Almost Every Prey They Chase | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/096-dragonfly-hunters.tar (sha256 6830627510) | — |
| السبت 09/01 07:40 | 09/01 04:40 | شورت إبداعي | c053-hair-nail-growth | Your Fingernails Grow About Twice as Fast as Your Toenails | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c053-hair-nail-growth.tar (sha256 18ff6c8755) | — |
| السبت 09/01 14:25 | 09/01 11:25 | مقتطف وثائقي | d17-3-teaser-scientific-mysteries | Unsolved / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d17-3-teaser-scientific-mysteries.tar (sha256 7a83a87e2e) | — |
| السبت 09/01 15:40 | 09/01 12:40 | شورت إبداعي | c054-earth-closest-in-january | Earth Is Closest to the Sun in January | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c054-earth-closest-in-january.tar (sha256 ac1c2416f1) | — |
| السبت 09/01 18:40 | 09/01 15:40 | شورت | 097-woodpecker-tongue | A Woodpecker's Tongue Wraps Around Its Skull | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/097-woodpecker-tongue.tar (sha256 1052151284) | — |
| السبت 09/01 23:10 | 09/01 20:10 | وثائقي | 18-scientific-discoveries | Eureka: Discoveries That Changed How We See the Universe | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/18-scientific-discoveries.tar (sha256 a44d4aad5e) | — |
| الأحد 10/01 03:40 | 10/01 00:40 | شورت | 098-lightning-every-second | Lightning Flashes About 44 Times Every Second | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/098-lightning-every-second.tar (sha256 26d5bc7707) | — |
| الأحد 10/01 05:40 | 10/01 02:40 | شورت | 099-jellyfish-older-dinosaurs | Jellyfish Are Older Than Dinosaurs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/099-jellyfish-older-dinosaurs.tar (sha256 41ea3d2fcc) | — |
| الأحد 10/01 07:40 | 10/01 04:40 | شورت إبداعي | c055-snowflake-six-sides | Every Snowflake Has 6 Sides Because of Water Itself | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c055-snowflake-six-sides.tar (sha256 4a4431943f) | — |
| الأحد 10/01 08:55 | 10/01 05:55 | مقتطف وثائقي | d18-1-moment-scientific-discoveries | Smallpox Was One of the Deadliest Diseases in Human History | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d18-1-moment-scientific-discoveries.tar (sha256 dca2790408) | — |
| الأحد 10/01 15:40 | 10/01 12:40 | شورت إبداعي | c056-fastest-glacier | A Greenland Glacier Once Moved 46 Metres a Day | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c056-fastest-glacier.tar (sha256 4c887f50c9) | — |
| الأحد 10/01 17:10 | 10/01 14:10 | مقتطف وثائقي | d18-2-fact-scientific-discoveries | Until 1995, Nobody Knew for Sure Whether Other Stars Had Planets Like Ours | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d18-2-fact-scientific-discoveries.tar (sha256 0c37b7c5e3) | — |
| الأحد 10/01 18:40 | 10/01 15:40 | شورت | 100-mariana-pressure | The Crushing Pressure at the Bottom of the Ocean | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/100-mariana-pressure.tar (sha256 989674414e) | — |
| الاثنين 11/01 03:40 | 11/01 00:40 | شورت | 101-great-barrier-reef | The Largest Structure Built by Living Things | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/101-great-barrier-reef.tar (sha256 ccf962af08) | — |
| الاثنين 11/01 05:40 | 11/01 02:40 | شورت | 102-saturn-rings-thin | Saturn's Rings Are Thinner Than a Building | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/102-saturn-rings-thin.tar (sha256 e329632cec) | — |
| الاثنين 11/01 07:40 | 11/01 04:40 | شورت إبداعي | c057-galactic-year | The Sun Takes About 230 Million Years to Circle the Galaxy | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c057-galactic-year.tar (sha256 89fa0e4219) | — |
| الاثنين 11/01 11:10 | 11/01 08:10 | مقتطف وثائقي | d18-3-teaser-scientific-discoveries | Eureka / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d18-3-teaser-scientific-discoveries.tar (sha256 91004fc3a7) | — |
| الاثنين 11/01 15:40 | 11/01 12:40 | شورت إبداعي | c058-concorde-speed | Concorde Flew at About Twice the Speed of Sound | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c058-concorde-speed.tar (sha256 5e7c233949) | — |
| الاثنين 11/01 18:40 | 11/01 15:40 | شورت | 103-iss-16-sunrises | Astronauts See 16 Sunrises Every Day | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/103-iss-16-sunrises.tar (sha256 6ac1fb3f32) | — |
| الاثنين 11/01 23:10 | 11/01 20:10 | وثائقي | 19-rainforests-wildest-jungles | Rainforest: Inside the Wildest Places on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/19-rainforests-wildest-jungles.tar (sha256 3461b6930b) | — |
| الثلاثاء 12/01 03:40 | 12/01 00:40 | شورت | 104-red-blood-cells | Your Body Makes Millions of Blood Cells Every Second | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/104-red-blood-cells.tar (sha256 8fb8ec99af) | — |
| الثلاثاء 12/01 05:40 | 12/01 02:40 | شورت | 105-death-valley-heat | The Hottest Place Ever Measured on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/105-death-valley-heat.tar (sha256 9f30ce6099) | — |
| الثلاثاء 12/01 07:40 | 12/01 04:40 | شورت إبداعي | c059-brain-neurons | Most of Your Brain Cells Are in the Small Part at the Back | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c059-brain-neurons.tar (sha256 c5b38ca58c) | — |
| الثلاثاء 12/01 08:55 | 12/01 05:55 | مقتطف وثائقي | d19-1-moment-rainforests-wildest-jungles | The Harpy Eagle Snatches Monkeys and Sloths Straight From the Branches | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d19-1-moment-rainforests-wildest-jungles.tar (sha256 0deb00fa4a) | — |
| الثلاثاء 12/01 15:40 | 12/01 12:40 | شورت إبداعي | c060-mercury-day-two-years | On Mercury, One Day Lasts 2 Years | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c060-mercury-day-two-years.tar (sha256 aab7253fa5) | — |
| الثلاثاء 12/01 17:10 | 12/01 14:10 | مقتطف وثائقي | d19-2-fact-rainforests-wildest-jungles | A Rainforest Is Built in Layers | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d19-2-fact-rainforests-wildest-jungles.tar (sha256 d5a707df09) | — |
| الثلاثاء 12/01 18:40 | 12/01 15:40 | شورت | 106-why-we-yawn | Scientists Still Don't Know Why We Yawn | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/106-why-we-yawn.tar (sha256 9b4eb64f9f) | — |
| الأربعاء 13/01 03:40 | 13/01 00:40 | شورت | 107-penicillin-accident | The Accident That Saved Millions of Lives | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/107-penicillin-accident.tar (sha256 02d693b656) | — |
| الأربعاء 13/01 05:40 | 13/01 02:40 | شورت | 108-bees-air-conditioning | Honeybees Air-Condition Their Hive | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/108-bees-air-conditioning.tar (sha256 ecab509058) | — |
| الأربعاء 13/01 07:40 | 13/01 04:40 | شورت | 109-trex-stegosaurus-time | T. rex Lived Closer to Us Than to Stegosaurus | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/109-trex-stegosaurus-time.tar (sha256 54b5ca2d50) | — |
| الأربعاء 13/01 11:10 | 13/01 08:10 | مقتطف وثائقي | d19-3-teaser-rainforests-wildest-jungles | Rainforest / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d19-3-teaser-rainforests-wildest-jungles.tar (sha256 8dc507edd7) | — |
| الأربعاء 13/01 15:40 | 13/01 12:40 | شورت | 110-argentinosaurus | One of the Biggest Animals Ever to Walk the Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/110-argentinosaurus.tar (sha256 2a755be6de) | — |
| الأربعاء 13/01 18:40 | 13/01 15:40 | شورت | 111-velociraptor-size | Velociraptor Was the Size of a Turkey | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/111-velociraptor-size.tar (sha256 335c3ea457) | — |
| الأربعاء 13/01 23:10 | 13/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 14/01 03:40 | 14/01 00:40 | شورت | 112-trex-arms | T. Rex Arms Were Tiny but Strong | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/112-trex-arms.tar (sha256 405a53de8b) | — |
| الخميس 14/01 05:40 | 14/01 02:40 | شورت | 113-antarctic-dinosaurs | Dinosaurs Lived in Antarctica | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/113-antarctic-dinosaurs.tar (sha256 4b115bd10b) | — |
| الخميس 14/01 07:40 | 14/01 04:40 | شورت | 114-dinosaur-mummy | This Dinosaur Fossil Still Has Its Skin and Last Meal | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/114-dinosaur-mummy.tar (sha256 d303d51a6c) | — |
| الخميس 14/01 15:40 | 14/01 12:40 | شورت | 115-quetzalcoatlus | A Flying Reptile as Tall as a Giraffe | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/115-quetzalcoatlus.tar (sha256 b2fc69295b) | — |
| الخميس 14/01 18:40 | 14/01 15:40 | شورت | 116-dinosaur-cancer | Dinosaurs Got Cancer Too | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/116-dinosaur-cancer.tar (sha256 8c6e23150c) | — |
| الجمعة 15/01 03:40 | 15/01 00:40 | شورت | 117-gastroliths | Some Dinosaurs Swallowed Stones | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/117-gastroliths.tar (sha256 93cbbe35a8) | — |
| الجمعة 15/01 05:40 | 15/01 02:40 | شورت | 118-box-jellyfish-eyes | This Jellyfish Has 24 Eyes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/118-box-jellyfish-eyes.tar (sha256 4182ed3e73) | — |
| الجمعة 15/01 07:40 | 15/01 04:40 | شورت | 119-flying-fish | Fish That Glide Through the Air | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/119-flying-fish.tar (sha256 bc7059cdf1) | — |
| الجمعة 15/01 15:40 | 15/01 12:40 | شورت | 120-seahorse-fathers | In Seahorses, the Fathers Give Birth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/120-seahorse-fathers.tar (sha256 fa7f2ae6e2) | — |
| الجمعة 15/01 18:40 | 15/01 15:40 | شورت | 121-seafloor-maps | We Have Better Maps of Mars Than Our Ocean Floor | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/121-seafloor-maps.tar (sha256 e44c7bc70b) | — |
| الجمعة 15/01 23:10 | 15/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 16/01 03:40 | 16/01 00:40 | شورت | 122-turtle-sand-temperature | Sand Temperature Decides If Turtles Are Boys or Girls | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/122-turtle-sand-temperature.tar (sha256 007cc285d8) | — |
| السبت 16/01 05:40 | 16/01 02:40 | شورت | 123-sunfish-eggs | This Fish Lays 300 Million Eggs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/123-sunfish-eggs.tar (sha256 d52a8b14bf) | — |
| السبت 16/01 07:40 | 16/01 04:40 | شورت | 124-dolphin-half-sleep | Dolphins Sleep With Half Their Brain | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/124-dolphin-half-sleep.tar (sha256 180c97b10e) | — |
| السبت 16/01 15:40 | 16/01 12:40 | شورت | 125-pufferfish-sand-art | A Tiny Pufferfish Builds Giant Patterns in the Sand | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/125-pufferfish-sand-art.tar (sha256 033e917e3f) | — |
| السبت 16/01 18:40 | 16/01 15:40 | شورت | 126-taller-morning | You Are Taller in the Morning | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/126-taller-morning.tar (sha256 a34693348c) | — |
| الأحد 17/01 03:40 | 17/01 00:40 | شورت | 127-earwax-genes | Your Earwax Type Is in Your Genes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/127-earwax-genes.tar (sha256 6430bed88e) | — |
| الأحد 17/01 05:40 | 17/01 02:40 | شورت | 128-hiccups | Why Do We Hiccup? Scientists Still Aren't Sure | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/128-hiccups.tar (sha256 76027db3d7) | — |
| الأحد 17/01 07:40 | 17/01 04:40 | شورت | 129-tickle-yourself | Why You Can't Tickle Yourself | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/129-tickle-yourself.tar (sha256 c492a57e70) | — |
| الأحد 17/01 15:40 | 17/01 12:40 | شورت | 130-upside-down-eyes | Your Eyes See the World Upside Down | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/130-upside-down-eyes.tar (sha256 6f0bc2fb06) | — |
| الأحد 17/01 18:40 | 17/01 15:40 | شورت | 131-tooth-enamel | The Hardest Thing in Your Body | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/131-tooth-enamel.tar (sha256 e0d7dcc458) | — |
| الأحد 17/01 23:10 | 17/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 18/01 03:40 | 18/01 00:40 | شورت | 132-babies-salt | Newborn Babies Can't Taste Salt | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/132-babies-salt.tar (sha256 ed21ba5c12) | — |
| الاثنين 18/01 05:40 | 18/01 02:40 | شورت | 133-hair-follicles | You Are as Hairy as a Chimpanzee | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/133-hair-follicles.tar (sha256 ff1f913769) | — |

## منشور منذ 2026-12-13 (روابط مؤكدة من سجل النشر)

| وقت النشر UTC | المعرّف | العنوان | يوتيوب | إنستغرام | فيسبوك |
|---|---|---|---|---|---|
| 2026-12-13 00:40 | 038-crow-human-faces | Crows Remember Human Faces | [رابط](https://youtu.be/DKttiksv_hk) | [رابط](https://www.instagram.com/reel/Dg3nNN6uFr9/) | [رابط](https://www.facebook.com/reel/4315288725428287/) |
| 2026-12-13 02:40 | 039-gecko-feet | How Geckos Walk on Ceilings | [رابط](https://youtu.be/nL_JmYGsgvQ) | [رابط](https://www.instagram.com/reel/Dg308f_q_s7/) | [رابط](https://www.facebook.com/reel/1171226898822502/) |
| 2026-12-13 14:25 | d04-2-fact-savanna-predators | Crocodilians Have the Strongest Bite Ever Measured in a Living Animal | [رابط](https://youtu.be/7uBciYiPLBs) | [رابط](https://www.instagram.com/reel/Dg5H5QwOEhy/) | [رابط](https://www.facebook.com/reel/1842074717003984/) |
| 2026-12-13 15:40 | 010-cloud-weight | A Cloud Weighs More Than 100 Elephants | [رابط](https://youtu.be/oeCQWDtVOQI) | [رابط](https://www.instagram.com/reel/Dg5ONq9K2fh/) | [رابط](https://www.facebook.com/reel/2788979144855236/) |
| 2026-12-13 20:40 | d04-1-moment-savanna-predators | How Lions Really Hunt | [رابط](https://youtu.be/jhzWLCqPRBo) | [رابط](https://www.instagram.com/reel/Dg5wiU2N3Sa/) | [رابط](https://www.facebook.com/reel/1472397831730695/) |
| 2026-12-14 00:40 | 011-butterflies-taste-feet | Butterflies Taste With Their Feet | [رابط](https://youtu.be/JZb81Rmzq-M) | [رابط](https://www.instagram.com/reel/Dg6MAgkvTWZ/) | [رابط](https://www.facebook.com/reel/1156706693605283/) |
| 2026-12-14 02:40 | 012-oxford-aztecs | Oxford University Is Older Than the Aztecs | [رابط](https://youtu.be/EN8x2b7bOUU) | [رابط](https://www.instagram.com/reel/Dg6ZvQXqq17/) | [رابط](https://www.facebook.com/reel/2043774269929969/) |
| 2026-12-14 04:40 | c001-bat-echolocation | How Bats Hunt in Total Darkness Using Echoes | [رابط](https://youtu.be/NALg4j0flDk) | failed | blocked |
| 2026-12-14 08:30 | d04-3-teaser-savanna-predators | Kings of the Savanna / Documentary Teaser | [رابط](https://youtu.be/JWq91Qe_yfs) | [رابط](https://www.instagram.com/reel/Dg7By7fTemO/) | [رابط](https://www.facebook.com/reel/1187512397117647/) |
| 2026-12-14 12:40 | c002-sun-size | About 1.3 Million Earths Could Fit Inside the Sun | [رابط](https://youtu.be/IBbQ-au5ICM) | [رابط](https://www.instagram.com/reel/Dg7eaMNI5nn/) | [رابط](https://www.facebook.com/reel/29507388752261267/) |
| 2026-12-14 15:40 | 013-lightning-hotter-sun | Lightning Is Hotter Than the Sun | [رابط](https://youtu.be/byXt2a82oAE) | [رابط](https://www.instagram.com/reel/Dg7y__mvJfn/) | [رابط](https://www.facebook.com/reel/1194963819890746/) |
| 2026-12-14 20:11 | 05-planets-real-footage | A Journey Through the Solar System in Real NASA Images | [رابط](https://youtu.be/PWy0uJgmvNQ) | pending | pending |
| 2026-12-15 00:40 | 014-trees-vs-stars | There Are More Trees on Earth Than Stars in Our Galaxy | [رابط](https://youtu.be/jNFASt2Q_fE) | [رابط](https://www.instagram.com/reel/Dg8wzTFBiMI/) | blocked |
| 2026-12-15 02:40 | 015-flamingo-flamboyance | A Group of Flamingos Is Called a Flamboyance | [رابط](https://youtu.be/w0Hk5fjUnwc) | failed | [رابط](https://www.facebook.com/reel/1037565948717032/) |
| 2026-12-15 04:40 | c003-light-travel-time | Light From Neptune Takes About 4 Hours to Reach Us | [رابط](https://youtu.be/9gZWcURHz0o) | [رابط](https://www.instagram.com/reel/Dg9MRM1MUq2/) | [رابط](https://www.facebook.com/reel/1182858814241351/) |
| 2026-12-15 06:10 | d05-1-moment-planets-real-footage | Our Moon Is the Only Other World Humans Have Walked on | [رابط](https://youtu.be/QTXb667-T2A) | [رابط](https://www.instagram.com/reel/Dg9WkNoOSoP/) | [رابط](https://www.facebook.com/reel/2633134557189186/) |
| 2026-12-15 12:40 | c004-atmosphere-layers | Three Quarters of Earth's Air Is in Its Lowest Layer | [رابط](https://youtu.be/HZupMLh2Ns4) | failed | [رابط](https://www.facebook.com/reel/2617080632137135/) |
| 2026-12-15 15:40 | 016-everest-growing | Mount Everest Is Still Growing | [رابط](https://youtu.be/-GUyFJGyoIY) | [رابط](https://www.instagram.com/reel/Dg-XztQidVD/) | [رابط](https://www.facebook.com/reel/1205464301907338/) |
| 2026-12-15 18:10 | d05-2-fact-planets-real-footage | Far Beyond Saturn Are the Ice Giants, Uranus and Neptune | [رابط](https://youtu.be/TSp8PmXmblI) | [رابط](https://www.instagram.com/reel/Dg-o9utO1Jq/) | [رابط](https://www.facebook.com/reel/1936341584166165/) |
| 2026-12-16 00:40 | 017-eiffel-summer | The Eiffel Tower Grows in Summer | [رابط](https://youtu.be/M2dEiqa9cfg) | [رابط](https://www.instagram.com/reel/Dg_VmZoPJQv/) | [رابط](https://www.facebook.com/reel/4161085590695480/) |
| 2026-12-16 02:40 | 018-saturn-floats | Saturn Would Float in Water | [رابط](https://youtu.be/dwiYKji5Q3s) | [رابط](https://www.instagram.com/reel/Dg_jVFCz5kD/) | [رابط](https://www.facebook.com/reel/1842894186746420/) |
| 2026-12-16 04:40 | c005-ocean-zones | Below 1,000 Metres the Ocean Gets No Sunlight | [رابط](https://youtu.be/_D7tRjv5iN0) | [رابط](https://www.instagram.com/reel/Dg_xD0Ch5g1/) | [رابط](https://www.facebook.com/reel/1902728700762451/) |
| 2026-12-16 11:25 | d05-3-teaser-planets-real-footage | A Journey Through the Solar System in Real NASA Images / Documentary Teaser | [رابط](https://youtu.be/RiY73rYo8Us) | [رابط](https://www.instagram.com/reel/DhAfaVbp5QI/) | [رابط](https://www.facebook.com/reel/1168784932678318/) |
| 2026-12-16 12:40 | c006-heart-pump | Your Heart Pumps About 7,500 Litres of Blood a Day | [رابط](https://youtu.be/tTkFSC93Ov8) | [رابط](https://www.instagram.com/reel/DhAn_cTg79S/) | [رابط](https://www.facebook.com/reel/1696547995545725/) |
| 2026-12-16 15:40 | 019-blue-whale-heart | A Blue Whale's Heart Is the Size of a Car | [رابط](https://youtu.be/CuPBBc-sfa8) | [رابط](https://www.instagram.com/reel/DhA8l_Lx4a1/) | [رابط](https://www.facebook.com/reel/1854786565765948/) |
| 2026-12-16 16:11 | 06-ocean-apex-predators | Apex Predators of the Ocean: Sharks, Orcas and the Hunters of the Deep | [رابط](https://youtu.be/OM_-6SNcU4U) | pending | pending |
| 2026-12-17 00:40 | 020-pistol-shrimp | This Shrimp's Snap Is Almost as Hot as the Sun | [رابط](https://youtu.be/ZNt-cYt17F8) | [رابط](https://www.instagram.com/reel/DhB6ZIlJ7nG/) | [رابط](https://www.facebook.com/reel/1523241336417887/) |
| 2026-12-17 02:40 | 021-tardigrades-space | This Tiny Animal Survived Outer Space | [رابط](https://youtu.be/ZfbXWsvJUMM) | [رابط](https://www.instagram.com/reel/DhCIHw8Bk5Z/) | [رابط](https://www.facebook.com/reel/1876391820170884/) |
| 2026-12-17 04:40 | c007-blood-vessel-length | Your Blood Vessels Could Circle Earth 2.5 Times | [رابط](https://youtu.be/KbU_8ZncpAA) | [رابط](https://www.instagram.com/reel/DhCV2q_hLsL/) | [رابط](https://www.facebook.com/reel/2404921090291769/) |
| 2026-12-17 05:55 | d06-1-moment-ocean-apex-predators | The Great White's Senses Are Astonishing | [رابط](https://youtu.be/ZMK03TRvrnM) | [رابط](https://www.instagram.com/reel/DhCecFozywI/) | [رابط](https://www.facebook.com/reel/1058861963912164/) |
| 2026-12-17 12:40 | c008-planets-between-earth-moon | Every Planet Could Fit Between Earth and the Moon | [رابط](https://youtu.be/xV__Rk6zuJU) | [رابط](https://www.instagram.com/reel/DhDMyT2TW-u/) | [رابط](https://www.facebook.com/reel/1169417155628392/) |
| 2026-12-17 14:10 | d06-2-fact-ocean-apex-predators | Where Sunlight Never Reaches, Many Hunters Make Their Own Light | [رابط](https://youtu.be/281IPmCZQcc) | [رابط](https://www.instagram.com/reel/DhDXFxGhlsP/) | [رابط](https://www.facebook.com/reel/2028979861397732/) |
| 2026-12-17 15:40 | 022-phytoplankton-oxygen | Half Your Oxygen Comes From the Ocean | [رابط](https://youtu.be/KY9llbz1KhE) | [رابط](https://www.instagram.com/reel/DhDhZ3kzRHi/) | [رابط](https://www.facebook.com/reel/1557088346247201/) |
| 2026-12-18 00:40 | 023-hummingbird-heart | A Hummingbird's Heart Beats 1,200 Times a Minute | [رابط](https://youtu.be/5XwW_UIaFJY) | [رابط](https://www.instagram.com/reel/DhEfMSzuroW/) | [رابط](https://www.facebook.com/reel/1862050894993931/) |
| 2026-12-18 02:40 | 024-sunlight-8-minutes | The Sunlight You See Is 8 Minutes Old | [رابط](https://youtu.be/fAqRDLXgSSA) | [رابط](https://www.instagram.com/reel/DhEs63YhjM-/) | [رابط](https://www.facebook.com/reel/2330916757475858/) |
| 2026-12-18 04:40 | c009-plates-fingernails | The Atlantic Ocean Widens About as Fast as Fingernails Grow | [رابط](https://youtu.be/bXP6iW37Jn0) | [رابط](https://www.instagram.com/reel/DhE6pc8Pbbf/) | [رابط](https://www.facebook.com/reel/1042374868212628/) |
| 2026-12-18 08:10 | d06-3-teaser-ocean-apex-predators | Apex Predators of the Ocean / Documentary Teaser | [رابط](https://youtu.be/HkI7ribouec) | [رابط](https://www.instagram.com/reel/DhFSsLvuyBU/) | [رابط](https://www.facebook.com/reel/4253578024946000/) |
| 2026-12-18 12:40 | c010-hurricane-eye | The Calmest Place in a Hurricane Is Its Centre | [رابط](https://youtu.be/vRMVKumBUls) | [رابط](https://www.instagram.com/reel/DhFxlODsdyQ/) | [رابط](https://www.facebook.com/reel/2044824756922007/) |
| 2026-12-18 15:40 | 025-mantis-shrimp-punch | This Shrimp Punches Like a Bullet | [رابط](https://youtu.be/Muix_K-rbZo) | failed | [رابط](https://www.facebook.com/reel/2180618286176636/) |
| 2026-12-18 20:11 | 07-arctic-survivors | Frozen Kingdom: How Animals Survive the Arctic | [رابط](https://youtu.be/QDOTh4uiL6E) | pending | pending |
| 2026-12-19 00:40 | 026-great-wall-myth | You Can't See the Great Wall From Space | [رابط](https://youtu.be/SxDoJByW_B4) | [رابط](https://www.instagram.com/reel/DhHD-fzh6Qt/) | [رابط](https://www.facebook.com/reel/2307828990075159/) |
| 2026-12-19 02:40 | 027-sloth-breath | Sloths Can Hold Their Breath for 40 Minutes | [رابط](https://youtu.be/JR-gtHn1RYo) | [رابط](https://www.instagram.com/reel/DhHRtomOykA/) | [رابط](https://www.facebook.com/reel/2149908915887678/) |
