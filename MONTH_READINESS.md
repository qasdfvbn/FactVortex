# MONTH_READINESS — كل قطعة في الأيام الثلاثين القادمة

أُنشئ 2026-12-13T20:41Z من `python -m growth.inventory` (يُعاد بناؤه بعد كل حفظ).

## دفعة التسليم الحالية

من الاثنين 14 ديسمبر 2026 الساعة 03:00 بالأردن (= 00:00 UTC) حتى الأربعاء 13 يناير 2027 الساعة 03:00 بالأردن (= 13 يناير 00:00 UTC، غير شامل)، أي 30 يوماً من 14/12/2026 إلى 12/01/2027.

| النوع | المطلوب | جاهز فعلاً (ملف نهائي محفوظ اجتاز الفحص، أو منشور) | المتبقي |
|---|---|---|---|
| شورت | 150 | 29 | 121 |
| وثائقي | 15 | 1 | 14 |
| مقتطف وثائقي | 45 | 4 | 41 |

التجهيز يكتمل عند وجود الملف النهائي لكل قطعة؛ النشر يبقى موزعاً على الجدول.

| النوع | نص جاهز | فيديو مُنتَج | اجتاز المراجعة | مجدول بملف نهائي | منشور | مخطط فقط | المتبقي للتجهيز |
|---|---|---|---|---|---|---|---|
| شورت | 150 | 29 | 29 | 29 | 0 | 0 | 121 |
| وثائقي | 15 | 1 | 1 | 1 | 0 | 0 | 14 |
| مقتطف وثائقي | 46 | 6 | 6 | 6 | 1 | 0 | 40 |
| **المجموع** | 211 | 36 | 36 | 36 | 1 | 0 | 175 |

"اجتاز المراجعة" = فحوص آلية: فحص المحتوى، تطابق اللقطات مع النص، فحص الاستوديو (إطارات سوداء، المدة، الصوت، الترجمة)، الصوت الطبيعي، وفحوص الوثائقي/المقتطف. لا توجد مراجعة بشرية.

| موعد الأردن | UTC | النوع | المعرّف | الموضوع | الحالة | الملف النهائي | الروابط |
|---|---|---|---|---|---|---|---|
| الأحد 13/12 23:40 | 13/12 20:40 | مقتطف وثائقي | d04-1-moment-savanna-predators | How Lions Really Hunt | منشور | — | [facebook](https://www.facebook.com/reel/1472397831730695/) [instagram](https://www.instagram.com/reel/Dg5wiU2N3Sa/) [youtube](https://youtu.be/jhzWLCqPRBo) |
| الاثنين 14/12 03:40 | 14/12 00:40 | شورت | 011-butterflies-taste-feet | Butterflies Taste With Their Feet | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/011-butterflies-taste-feet.tar (sha256 f6ef8e43ff) | — |
| الاثنين 14/12 05:40 | 14/12 02:40 | شورت | 012-oxford-aztecs | Oxford University Is Older Than the Aztecs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/012-oxford-aztecs.tar (sha256 ed74e2d8c5) | — |
| الاثنين 14/12 07:40 | 14/12 04:40 | شورت | 013-lightning-hotter-sun | Lightning Is Hotter Than the Sun | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/013-lightning-hotter-sun.tar (sha256 8da3535356) | — |
| الاثنين 14/12 11:30 | 14/12 08:30 | مقتطف وثائقي | d04-3-teaser-savanna-predators | Kings of the Savanna / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d04-3-teaser-savanna-predators.tar (sha256 ffe4c53930) | — |
| الاثنين 14/12 15:40 | 14/12 12:40 | شورت | 014-trees-vs-stars | There Are More Trees on Earth Than Stars in Our Galaxy | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/014-trees-vs-stars.tar (sha256 ebabe38b2a) | — |
| الاثنين 14/12 18:40 | 14/12 15:40 | شورت | 015-flamingo-flamboyance | A Group of Flamingos Is Called a Flamboyance | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/015-flamingo-flamboyance.tar (sha256 d1f6ee65bb) | — |
| الثلاثاء 15/12 03:10 | 15/12 00:10 | وثائقي | 05-planets-real-footage | A Journey Through the Solar System in Real NASA Images | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 15/12 03:40 | 15/12 00:40 | شورت | 016-everest-growing | Mount Everest Is Still Growing | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/016-everest-growing.tar (sha256 b468519d73) | — |
| الثلاثاء 15/12 05:40 | 15/12 02:40 | شورت | 017-eiffel-summer | The Eiffel Tower Grows in Summer | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/017-eiffel-summer.tar (sha256 ba1c48db11) | — |
| الثلاثاء 15/12 07:40 | 15/12 04:40 | شورت | 018-saturn-floats | Saturn Would Float in Water | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/018-saturn-floats.tar (sha256 3e0579cf38) | — |
| الثلاثاء 15/12 09:10 | 15/12 06:10 | مقتطف وثائقي | d05-1-moment-planets-real-footage | Our Moon Is the Only Other World Humans Have Walked on | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d05-1-moment-planets-real-footage.tar (sha256 caac10fb52) | — |
| الثلاثاء 15/12 15:40 | 15/12 12:40 | شورت | 019-blue-whale-heart | A Blue Whale's Heart Is the Size of a Car | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/019-blue-whale-heart.tar (sha256 35a6a77c7c) | — |
| الثلاثاء 15/12 18:40 | 15/12 15:40 | شورت | 020-pistol-shrimp | This Shrimp's Snap Is Almost as Hot as the Sun | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/020-pistol-shrimp.tar (sha256 ce0e04cee0) | — |
| الثلاثاء 15/12 21:10 | 15/12 18:10 | مقتطف وثائقي | d05-2-teaser-planets-real-footage | A Journey Through the Solar System in Real NASA Images / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 16/12 03:40 | 16/12 00:40 | شورت | 021-tardigrades-space | This Tiny Animal Survived Outer Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/021-tardigrades-space.tar (sha256 d675f2337a) | — |
| الأربعاء 16/12 05:40 | 16/12 02:40 | شورت | 022-phytoplankton-oxygen | Half Your Oxygen Comes From the Ocean | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/022-phytoplankton-oxygen.tar (sha256 c097446101) | — |
| الأربعاء 16/12 07:40 | 16/12 04:40 | شورت | 023-hummingbird-heart | A Hummingbird's Heart Beats 1,200 Times a Minute | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/023-hummingbird-heart.tar (sha256 527c65e5e8) | — |
| الأربعاء 16/12 15:40 | 16/12 12:40 | شورت | 024-sunlight-8-minutes | The Sunlight You See Is 8 Minutes Old | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/024-sunlight-8-minutes.tar (sha256 e5d1bcc8c3) | — |
| الأربعاء 16/12 18:40 | 16/12 15:40 | شورت | 025-mantis-shrimp-punch | This Shrimp Punches Like a Bullet | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/025-mantis-shrimp-punch.tar (sha256 1388002716) | — |
| الأربعاء 16/12 23:10 | 16/12 20:10 | وثائقي | 06-ocean-apex-predators | Apex Predators of the Ocean: Sharks, Orcas and the Hunters of the Deep | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/06-ocean-apex-predators.tar (sha256 567ca1c7be) | — |
| الخميس 17/12 03:40 | 17/12 00:40 | شورت | 026-great-wall-myth | You Can't See the Great Wall From Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/026-great-wall-myth.tar (sha256 ab64b3f698) | — |
| الخميس 17/12 05:40 | 17/12 02:40 | شورت | 027-sloth-breath | Sloths Can Hold Their Breath for 40 Minutes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/027-sloth-breath.tar (sha256 c1763595fd) | — |
| الخميس 17/12 07:40 | 17/12 04:40 | شورت | 028-banana-radioactive | Bananas Are Slightly Radioactive | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/028-banana-radioactive.tar (sha256 ccce47aa6a) | — |
| الخميس 17/12 08:55 | 17/12 05:55 | مقتطف وثائقي | d06-1-moment-ocean-apex-predators | The Great White's Senses Are Astonishing | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d06-1-moment-ocean-apex-predators.tar (sha256 0cb04691a6) | — |
| الخميس 17/12 15:40 | 17/12 12:40 | شورت | 029-stomach-acid-lining | Your Stomach Makes a New Lining Every Few Days | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/029-stomach-acid-lining.tar (sha256 6cf2a9be51) | — |
| الخميس 17/12 17:10 | 17/12 14:10 | مقتطف وثائقي | d06-2-fact-ocean-apex-predators | Where Sunlight Never Reaches, Many Hunters Make Their Own Light | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d06-2-fact-ocean-apex-predators.tar (sha256 a16246272d) | — |
| الخميس 17/12 18:40 | 17/12 15:40 | شورت | 030-space-silence | Space Is Completely Silent | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/030-space-silence.tar (sha256 8adf840f2f) | — |
| الجمعة 18/12 03:40 | 18/12 00:40 | شورت | 031-koala-sleep | Koalas Sleep Up to 20 Hours a Day | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/031-koala-sleep.tar (sha256 19e7a2cd88) | — |
| الجمعة 18/12 05:40 | 18/12 02:40 | شورت | 032-goldfish-memory-myth | Goldfish Don't Have 3-Second Memories | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/032-goldfish-memory-myth.tar (sha256 adfd28b14a) | — |
| الجمعة 18/12 07:40 | 18/12 04:40 | شورت | 033-earth-speed | You're Moving 107,000 km/h Right Now | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/033-earth-speed.tar (sha256 b6a4d6fb4c) | — |
| الجمعة 18/12 11:10 | 18/12 08:10 | مقتطف وثائقي | d06-3-teaser-ocean-apex-predators | Apex Predators of the Ocean / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 18/12 15:40 | 18/12 12:40 | شورت | 034-elephant-ground-hearing | Elephants Can Hear With Their Feet | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/034-elephant-ground-hearing.tar (sha256 288d0d6e26) | — |
| الجمعة 18/12 18:40 | 18/12 15:40 | شورت | 040-frozen-frog | The Frog That Freezes Solid | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/040-frozen-frog.tar (sha256 626e752bd1) | — |
| السبت 19/12 03:10 | 19/12 00:10 | وثائقي | 07-arctic-survivors | Frozen Kingdom: How Animals Survive the Arctic | نص جاهز (لا ملف بعد) | — | — |
| السبت 19/12 03:40 | 19/12 00:40 | شورت | 041-axolotl-regeneration | Axolotls Can Regrow Body Parts | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/041-axolotl-regeneration.tar (sha256 aeaf417e62) | — |
| السبت 19/12 05:40 | 19/12 02:40 | شورت | 042-electric-eel | A Fish That Makes Its Own Electricity | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/042-electric-eel.tar (sha256 e157dc4347) | — |
| السبت 19/12 07:40 | 19/12 04:40 | شورت | 043-chameleon-color | The Truth About Chameleon Colors | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/043-chameleon-color.tar (sha256 7be16adf3a) | — |
| السبت 19/12 09:10 | 19/12 06:10 | مقتطف وثائقي | d07-1-moment-arctic-survivors | How Arctic Foxes Really Hunt | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d07-1-moment-arctic-survivors.tar (sha256 7dbf039f3d) | — |
| السبت 19/12 15:40 | 19/12 12:40 | شورت | 044-lyrebird-mimic | The Bird That Mimics Machines | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/044-lyrebird-mimic.tar (sha256 6766750509) | — |
| السبت 19/12 18:40 | 19/12 15:40 | شورت | 045-brain-energy | Your Brain Runs on 20 Watts | نص جاهز (لا ملف بعد) | — | — |
| السبت 19/12 21:10 | 19/12 18:10 | مقتطف وثائقي | d07-2-fact-arctic-survivors | Many Arctic Birds Do Not Stay for the Winter | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 03:40 | 20/12 00:40 | شورت | 046-bone-remodeling | Your Bones Are Constantly Rebuilding | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 05:40 | 20/12 02:40 | شورت | 047-eye-blind-spot | Why Your Brain Has a Blind Spot | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 07:40 | 20/12 04:40 | شورت | 048-dna-length | Your DNA Is Surprisingly Long | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 14:25 | 20/12 11:25 | مقتطف وثائقي | d07-3-teaser-arctic-survivors | Frozen Kingdom / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 15:40 | 20/12 12:40 | شورت | 050-mars-blue-sunset | Mars Has Blue Sunsets | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 18:40 | 20/12 15:40 | شورت | 051-diamond-rain | It May Rain Diamonds on Other Planets | نص جاهز (لا ملف بعد) | — | — |
| الأحد 20/12 23:10 | 20/12 20:10 | وثائقي | 08-volcanoes-earth-on-fire | Earth on Fire: The Power of Volcanoes | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 03:40 | 21/12 00:40 | شورت | 052-moon-moving-away | The Moon Is Moving Away | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 05:40 | 21/12 02:40 | شورت | 053-time-dilation | Time Moves Differently in Space | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 07:40 | 21/12 04:40 | شورت | 054-antarctica-desert | Antarctica Is a Desert | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 08:55 | 21/12 05:55 | مقتطف وثائقي | d08-1-moment-volcanoes-earth-on-fire | Sometimes an Underwater Volcano Grows Tall Enough to Break the Surface | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 15:40 | 21/12 12:40 | شورت | 055-water-triple-point | Water Can Boil and Freeze Together | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 17:10 | 21/12 14:10 | مقتطف وثائقي | d08-2-teaser-volcanoes-earth-on-fire | Earth on Fire / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 17:10 | 21/12 14:10 | مقتطف وثائقي | d08-2-fact-volcanoes-earth-on-fire | Yellowstone's Last Giant Eruption Happened Around 630,000 Years Ago | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 21/12 18:40 | 21/12 15:40 | شورت | 056-earth-magnetic-shield | The Earth Has a Hidden Magnetic Shield | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 22/12 03:40 | 22/12 00:40 | شورت | 057-roman-concrete | Ancient Romans Made Remarkable Concrete | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 22/12 05:40 | 22/12 02:40 | شورت | 058-underground-fungal-networks | Some Trees Share Resources Underground | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 22/12 07:40 | 22/12 04:40 | شورت | 059-bee-waggle-dance | Bees Give Directions by Dancing | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 22/12 11:10 | 22/12 08:10 | مقتطف وثائقي | d08-3-teaser-volcanoes-earth-on-fire | Earth on Fire / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 22/12 15:40 | 22/12 12:40 | شورت | 060-bamboo-growth | This Plant Can Grow Almost a Meter a Day | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 22/12 18:40 | 22/12 15:40 | شورت | 061-owl-neck | Owls Can't Move Their Eyes | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 03:10 | 23/12 00:10 | وثائقي | 09-masters-of-disguise | Masters of Disguise: The Secret Art of Animal Camouflage | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 03:40 | 23/12 00:40 | شورت | 062-platypus-glow | Platypuses Glow Under UV Light | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 05:40 | 23/12 02:40 | شورت | 063-cats-sweet | Cats Can't Taste Sweet | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 07:40 | 23/12 04:40 | شورت | 064-dolphin-names | Dolphins Have Names | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 09:10 | 23/12 06:10 | مقتطف وثائقي | d10-1-moment-coral-reefs-cities-under-the-sea | Some Hunters Team Up Across Species | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 15:40 | 23/12 12:40 | شورت | 065-rats-laugh | Rats Laugh When You Tickle Them | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 18:40 | 23/12 15:40 | شورت | 066-pando-forest | One of the Largest Living Things Is a Forest | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 23/12 21:10 | 23/12 18:10 | مقتطف وثائقي | d10-2-fact-coral-reefs-cities-under-the-sea | Polyps Take Minerals From Seawater to Build Hard Skeletons of Limestone | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 03:40 | 24/12 00:40 | شورت | 067-olympus-mons | The Tallest Volcano in the Solar System | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 05:40 | 24/12 02:40 | شورت | 068-great-red-spot | A Storm Bigger Than Earth | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 07:40 | 24/12 04:40 | شورت | 069-half-microbe | You're About Half Microbe | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 14:25 | 24/12 11:25 | مقتطف وثائقي | d10-3-teaser-coral-reefs-cities-under-the-sea | Cities Under the Sea / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 15:40 | 24/12 12:40 | شورت | 070-glass-myth | Old Windows Don't Prove Glass Is Liquid | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 18:40 | 24/12 15:40 | شورت | 071-bats-flight | The Only Mammals That Truly Fly | نص جاهز (لا ملف بعد) | — | — |
| الخميس 24/12 23:10 | 24/12 20:10 | وثائقي | 10-coral-reefs-cities-under-the-sea | Cities Under the Sea: The Hidden Life of Coral Reefs | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 03:40 | 25/12 00:40 | شورت | 072-starfish-no-blood | Starfish Have No Blood | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 05:40 | 25/12 02:40 | شورت | 073-emperor-penguin-dive | Penguins Dive Deeper Than Submarines Once Did | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 07:40 | 25/12 04:40 | شورت | 074-strawberry-not-berry | Strawberries Aren't Berries | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 08:55 | 25/12 05:55 | مقتطف وثائقي | d09-1-moment-masters-of-disguise | The Orchid Mantis of Southeast Asia Looks Like a Pink and White Flower | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 15:40 | 25/12 12:40 | شورت | 075-peregrine-falcon | The Fastest Animal on Earth | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 17:10 | 25/12 14:10 | مقتطف وثائقي | d09-2-fact-masters-of-disguise | The True Masters of Colour Change Live in the Sea | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 25/12 18:40 | 25/12 15:40 | شورت | 076-sound-in-water | Sound Travels 4 Times Faster in Water | نص جاهز (لا ملف بعد) | — | — |
| السبت 26/12 03:40 | 26/12 00:40 | شورت | 077-boomerang-nebula | The Coldest Place in the Universe | نص جاهز (لا ملف بعد) | — | — |
| السبت 26/12 05:40 | 26/12 02:40 | شورت | 078-earth-core-heat | Earth's Core Is as Hot as the Sun's Surface | نص جاهز (لا ملف بعد) | — | — |
| السبت 26/12 07:40 | 26/12 04:40 | شورت | 079-shorter-days | Days Used to Be Shorter | نص جاهز (لا ملف بعد) | — | — |
| السبت 26/12 11:10 | 26/12 08:10 | مقتطف وثائقي | d09-3-teaser-masters-of-disguise | Masters of Disguise / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| السبت 26/12 15:40 | 26/12 12:40 | شورت | 080-hippo-sunscreen | Hippos Make Their Own Sunscreen | نص جاهز (لا ملف بعد) | — | — |
| السبت 26/12 18:40 | 26/12 15:40 | شورت | 081-orca-dialects | Orca Families Speak Their Own Dialects | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 03:10 | 27/12 00:10 | وثائقي | 11-wild-weather | Wild Weather: The Science of Earth's Most Powerful Storms | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 03:40 | 27/12 00:40 | شورت | 082-turtle-magnetic-map | Sea Turtles Navigate With Earth's Magnetic Field | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 05:40 | 27/12 02:40 | شورت | 083-arctic-tern-migration | The Bird That Flies to the Moon and Back | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 07:40 | 27/12 04:40 | شورت | 084-humpback-bubble-net | Humpback Whales Hunt With Nets Made of Bubbles | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 09:10 | 27/12 06:10 | مقتطف وثائقي | d11-1-moment-wild-weather | At Any Moment, Around 2,000 Thunderstorms Are Rumbling Somewhere on Earth | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 15:40 | 27/12 12:40 | شورت | 085-europa-ocean | This Moon May Hold More Water Than Earth | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 18:40 | 27/12 15:40 | شورت | 086-birds-are-dinosaurs | Birds Are Living Dinosaurs | نص جاهز (لا ملف بعد) | — | — |
| الأحد 27/12 21:10 | 27/12 18:10 | مقتطف وثائقي | d11-2-fact-wild-weather | Lightning Can Travel Astonishing Distances | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 03:40 | 28/12 00:40 | شورت | 087-aurora-colours | Why Auroras Glow Green and Red | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 05:40 | 28/12 02:40 | شورت | 088-glowing-waves | Why Some Beaches Glow Blue at Night | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 07:40 | 28/12 04:40 | شورت | 089-sahara-feeds-amazon | The Sahara Desert Fertilises the Amazon | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 14:25 | 28/12 11:25 | مقتطف وثائقي | d11-3-teaser-wild-weather | Wild Weather / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 15:40 | 28/12 12:40 | شورت | 090-archerfish-spit | The Fish That Shoots Insects Out of the Air | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 18:40 | 28/12 15:40 | شورت | 091-camel-hump-fat | A Camel's Hump Is Full of Fat, Not Water | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 28/12 23:10 | 28/12 20:10 | وثائقي | 12-great-migrations | The Great Migrations: Epic Journeys of the Animal Kingdom | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 03:40 | 29/12 00:40 | شورت | 092-sea-otter-fur | Sea Otters Have the Densest Fur of Any Animal | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 05:40 | 29/12 02:40 | شورت | 093-owl-silent-flight | How Owls Fly in Total Silence | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 07:40 | 29/12 04:40 | شورت | 094-penguin-pebbles | Some Penguins Propose With Pebbles | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 08:55 | 29/12 05:55 | مقتطف وثائقي | d13-1-moment-the-moon | Look at the Moon Through Binoculars, and You Can See Its Scars | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 15:40 | 29/12 12:40 | شورت | 095-ostrich-eye-brain | An Ostrich's Eye Is Bigger Than Its Brain | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 17:10 | 29/12 14:10 | مقتطف وثائقي | d13-2-fact-the-moon | Many Living Things Keep Time by the Moon | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 29/12 18:40 | 29/12 15:40 | شورت | 096-dragonfly-hunters | Dragonflies Catch Almost Every Prey They Chase | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 30/12 03:40 | 30/12 00:40 | شورت | 097-woodpecker-tongue | A Woodpecker's Tongue Wraps Around Its Skull | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 30/12 05:40 | 30/12 02:40 | شورت | 098-lightning-every-second | Lightning Flashes About 44 Times Every Second | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 30/12 07:40 | 30/12 04:40 | شورت | 099-jellyfish-older-dinosaurs | Jellyfish Are Older Than Dinosaurs | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 30/12 11:10 | 30/12 08:10 | مقتطف وثائقي | d13-3-teaser-the-moon | The Moon / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 30/12 15:40 | 30/12 12:40 | شورت | 100-mariana-pressure | The Crushing Pressure at the Bottom of the Ocean | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 30/12 18:40 | 30/12 15:40 | شورت | 101-great-barrier-reef | The Largest Structure Built by Living Things | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 03:10 | 31/12 00:10 | وثائقي | 13-the-moon | The Moon: Secrets of Our Closest Neighbour in Real NASA Images | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 03:40 | 31/12 00:40 | شورت | 102-saturn-rings-thin | Saturn's Rings Are Thinner Than a Building | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 05:40 | 31/12 02:40 | شورت | 103-iss-16-sunrises | Astronauts See 16 Sunrises Every Day | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 07:40 | 31/12 04:40 | شورت | 104-red-blood-cells | Your Body Makes Millions of Blood Cells Every Second | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 09:10 | 31/12 06:10 | مقتطف وثائقي | d12-1-moment-great-migrations | Wildebeest Are Chasing Fresh Grass | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 15:40 | 31/12 12:40 | شورت | 105-death-valley-heat | The Hottest Place Ever Measured on Earth | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 18:40 | 31/12 15:40 | شورت | 106-why-we-yawn | Scientists Still Don't Know Why We Yawn | نص جاهز (لا ملف بعد) | — | — |
| الخميس 31/12 21:10 | 31/12 18:10 | مقتطف وثائقي | d12-2-fact-great-migrations | On Christmas Island in the Indian Ocean, the Forest Floor Turns Red | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 03:40 | 01/01 00:40 | شورت | 107-penicillin-accident | The Accident That Saved Millions of Lives | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 05:40 | 01/01 02:40 | شورت | 108-bees-air-conditioning | Honeybees Air-Condition Their Hive | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 07:40 | 01/01 04:40 | شورت | 109-trex-stegosaurus-time | T. rex Lived Closer to Us Than to Stegosaurus | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 14:25 | 01/01 11:25 | مقتطف وثائقي | d12-3-teaser-great-migrations | The Great Migrations / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 15:40 | 01/01 12:40 | شورت | 110-argentinosaurus | One of the Biggest Animals Ever to Walk the Earth | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 18:40 | 01/01 15:40 | شورت | 111-velociraptor-size | Velociraptor Was the Size of a Turkey | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 01/01 23:10 | 01/01 20:10 | وثائقي | 14-dinosaurs-what-fossils-reveal | Dinosaurs: What the Fossils Really Reveal | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 03:40 | 02/01 00:40 | شورت | 112-trex-arms | T. Rex Arms Were Tiny but Strong | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 05:40 | 02/01 02:40 | شورت | 113-antarctic-dinosaurs | Dinosaurs Lived in Antarctica | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 07:40 | 02/01 04:40 | شورت | 114-dinosaur-mummy | This Dinosaur Fossil Still Has Its Skin and Last Meal | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 08:55 | 02/01 05:55 | مقتطف وثائقي | d15-1-moment-human-body-incredible-machine | Your First Line of Defence Is Your Skin, Your Body's Largest Organ | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 15:40 | 02/01 12:40 | شورت | 115-quetzalcoatlus | A Flying Reptile as Tall as a Giraffe | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 17:10 | 02/01 14:10 | مقتطف وثائقي | d15-2-fact-human-body-incredible-machine | An Adult Skeleton Has 206 Bones | نص جاهز (لا ملف بعد) | — | — |
| السبت 02/01 18:40 | 02/01 15:40 | شورت | 116-dinosaur-cancer | Dinosaurs Got Cancer Too | نص جاهز (لا ملف بعد) | — | — |
| الأحد 03/01 03:40 | 03/01 00:40 | شورت | 117-gastroliths | Some Dinosaurs Swallowed Stones | نص جاهز (لا ملف بعد) | — | — |
| الأحد 03/01 05:40 | 03/01 02:40 | شورت | 118-box-jellyfish-eyes | This Jellyfish Has 24 Eyes | نص جاهز (لا ملف بعد) | — | — |
| الأحد 03/01 07:40 | 03/01 04:40 | شورت | 119-flying-fish | Fish That Glide Through the Air | نص جاهز (لا ملف بعد) | — | — |
| الأحد 03/01 11:10 | 03/01 08:10 | مقتطف وثائقي | d15-3-teaser-human-body-incredible-machine | The Human Body / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الأحد 03/01 15:40 | 03/01 12:40 | شورت | 120-seahorse-fathers | In Seahorses, the Fathers Give Birth | نص جاهز (لا ملف بعد) | — | — |
| الأحد 03/01 18:40 | 03/01 15:40 | شورت | 121-seafloor-maps | We Have Better Maps of Mars Than Our Ocean Floor | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 03:10 | 04/01 00:10 | وثائقي | 15-human-body-incredible-machine | The Human Body: The Incredible Machine Inside You | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 03:40 | 04/01 00:40 | شورت | 122-turtle-sand-temperature | Sand Temperature Decides If Turtles Are Boys or Girls | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 05:40 | 04/01 02:40 | شورت | 123-sunfish-eggs | This Fish Lays 300 Million Eggs | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 07:40 | 04/01 04:40 | شورت | 124-dolphin-half-sleep | Dolphins Sleep With Half Their Brain | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 09:10 | 04/01 06:10 | مقتطف وثائقي | d14-1-moment-dinosaurs-what-fossils-reveal | Not Every Dinosaur Was Huge | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 15:40 | 04/01 12:40 | شورت | 125-pufferfish-sand-art | A Tiny Pufferfish Builds Giant Patterns in the Sand | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 18:40 | 04/01 15:40 | شورت | 126-taller-morning | You Are Taller in the Morning | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 04/01 21:10 | 04/01 18:10 | مقتطف وثائقي | d14-2-fact-dinosaurs-what-fossils-reveal | Since Then, Feathers Have Been Found on Many Kinds of Dinosaurs | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 03:40 | 05/01 00:40 | شورت | 127-earwax-genes | Your Earwax Type Is in Your Genes | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 05:40 | 05/01 02:40 | شورت | 128-hiccups | Why Do We Hiccup? Scientists Still Aren't Sure | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 07:40 | 05/01 04:40 | شورت | 129-tickle-yourself | Why You Can't Tickle Yourself | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 14:25 | 05/01 11:25 | مقتطف وثائقي | d14-3-teaser-dinosaurs-what-fossils-reveal | Dinosaurs / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 15:40 | 05/01 12:40 | شورت | 130-upside-down-eyes | Your Eyes See the World Upside Down | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 18:40 | 05/01 15:40 | شورت | 131-tooth-enamel | The Hardest Thing in Your Body | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 05/01 23:10 | 05/01 20:10 | وثائقي | 16-strange-science | Strange Science: Nature's Weirdest Phenomena Explained | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 03:40 | 06/01 00:40 | شورت | 132-babies-salt | Newborn Babies Can't Taste Salt | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 05:40 | 06/01 02:40 | شورت | 133-hair-follicles | You Are as Hairy as a Chimpanzee | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 07:40 | 06/01 04:40 | شورت | 134-catatumbo-lightning | The Place With the Most Lightning on Earth | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 08:55 | 06/01 05:55 | مقتطف وثائقي | d16-1-moment-strange-science | Soil Bacteria Make the Smell of Rain on Purpose | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 15:40 | 06/01 12:40 | شورت | 135-denmark-strait-cataract | The World's Biggest Waterfall Is Underwater | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 17:10 | 06/01 14:10 | مقتطف وثائقي | d16-2-fact-strange-science | Hair Ice Puzzled Scientists for a Century | نص جاهز (لا ملف بعد) | — | — |
| الأربعاء 06/01 18:40 | 06/01 15:40 | شورت | 136-brinicle | Brinicles: Icicles That Grow Down Into the Ocean | نص جاهز (لا ملف بعد) | — | — |
| الخميس 07/01 03:40 | 07/01 00:40 | شورت | 137-rogue-waves | Sailors' Walls of Water Turned Out to Be Real | نص جاهز (لا ملف بعد) | — | — |
| الخميس 07/01 05:40 | 07/01 02:40 | شورت | 138-penitentes | Fields of Ice Spikes Taller Than People | نص جاهز (لا ملف بعد) | — | — |
| الخميس 07/01 07:40 | 07/01 04:40 | شورت | 139-boiling-river | This River Is Hot Enough to Cook an Animal | نص جاهز (لا ملف بعد) | — | — |
| الخميس 07/01 11:10 | 07/01 08:10 | مقتطف وثائقي | d16-3-teaser-strange-science | Strange Science / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الخميس 07/01 15:40 | 07/01 12:40 | شورت | 140-chimborazo | Everest Isn't the Closest Point to Space | نص جاهز (لا ملف بعد) | — | — |
| الخميس 07/01 18:40 | 07/01 15:40 | شورت | 141-cat-purr | We Still Don't Fully Know Why Cats Purr | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 03:10 | 08/01 00:10 | وثائقي | 17-scientific-mysteries | Unsolved: The Biggest Mysteries Science Still Can't Explain | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 03:40 | 08/01 00:40 | شورت | 142-fast-radio-bursts | Mysterious Flashes From Deep Space | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 05:40 | 08/01 02:40 | شورت | 143-wrinkly-fingers | Why Fingers Wrinkle in Water | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 07:40 | 08/01 04:40 | شورت | 144-tully-monster | The Tully Monster: An Animal Scientists Still Argue About | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 09:10 | 08/01 06:10 | مقتطف وثائقي | d17-1-moment-scientific-mysteries | The Brain Clears Away Waste Much Faster During Sleep than When Awake | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 15:40 | 08/01 12:40 | شورت | 145-open-label-placebo | Placebos Can Work Even When You Know | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 18:40 | 08/01 15:40 | شورت | 146-sun-corona | The Sun's Atmosphere Is Hotter Than Its Surface | نص جاهز (لا ملف بعد) | — | — |
| الجمعة 08/01 21:10 | 08/01 18:10 | مقتطف وثائقي | d17-2-fact-scientific-mysteries | Many Scientists Doubted That Ball Lightning Was Real | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 03:40 | 09/01 00:40 | شورت | 147-microwave-chocolate | The Microwave Oven Was Invented by Accident | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 05:40 | 09/01 02:40 | شورت | 148-velcro-burrs | Velcro Was Inspired by a Dog Walk | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 07:40 | 09/01 04:40 | شورت | 149-coelacanth | A Fish Thought Extinct for 66 Million Years | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 14:25 | 09/01 11:25 | مقتطف وثائقي | d17-3-teaser-scientific-mysteries | Unsolved / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 15:40 | 09/01 12:40 | شورت | 150-graphene-sticky-tape | A Nobel Prize Discovery Made With Sticky Tape | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 18:40 | 09/01 15:40 | شورت | 151-super-glue | Super Glue Was a Failed Invention | نص جاهز (لا ملف بعد) | — | — |
| السبت 09/01 23:10 | 09/01 20:10 | وثائقي | 18-scientific-discoveries | Eureka: Discoveries That Changed How We See the Universe | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 03:40 | 10/01 00:40 | شورت | 152-teflon-accident | Your Non-Stick Pan Began as a Failed Experiment | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 05:40 | 10/01 02:40 | شورت | 153-kangaroo-rat | Kangaroo Rats Can Live Without Drinking Water | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 07:40 | 10/01 04:40 | شورت | 154-lungfish-cocoon | The Fish That Survives Years Without Water | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 08:55 | 10/01 05:55 | مقتطف وثائقي | d18-1-moment-scientific-discoveries | Smallpox Was One of the Deadliest Diseases in Human History | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 15:40 | 10/01 12:40 | شورت | 155-hagfish-slime | When a Shark Bites a Hagfish, Its Mouth Fills With Slime | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 17:10 | 10/01 14:10 | مقتطف وثائقي | d18-2-fact-scientific-discoveries | Until 1995, Nobody Knew for Sure Whether Other Stars Had Planets Like Ours | نص جاهز (لا ملف بعد) | — | — |
| الأحد 10/01 18:40 | 10/01 15:40 | شورت | 156-opossum-plays-dead | When an Opossum Plays Dead, It Isn't Choosing To | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 03:40 | 11/01 00:40 | شورت | 157-horned-lizard-blood | The Lizard That Squirts Blood From Its Eyes | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 05:40 | 11/01 02:40 | شورت | 158-bombardier-beetle | The Beetle That Fires Boiling Spray | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 07:40 | 11/01 04:40 | شورت | 159-sea-cucumber-guts | The Animal That Throws Out Its Insides | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 11:10 | 11/01 08:10 | مقتطف وثائقي | d18-3-teaser-scientific-discoveries | Eureka / Documentary Teaser | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 15:40 | 11/01 12:40 | شورت | 160-betelgeuse | A Star So Big It Would Swallow Mars | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 18:40 | 11/01 15:40 | شورت | 161-andromeda-collision | Our Galaxy Is on a Collision Course | نص جاهز (لا ملف بعد) | — | — |
| الاثنين 11/01 23:10 | 11/01 20:10 | وثائقي | 19-rainforests-wildest-jungles | Rainforest: Inside the Wildest Places on Earth | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 03:40 | 12/01 00:40 | شورت | 162-space-smell | Astronauts Say Space Smells Like Steak | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 05:40 | 12/01 02:40 | شورت | 163-comet-tails | A Comet's Tail Always Points Away From the Sun | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 07:40 | 12/01 04:40 | شورت | 164-sun-losing-mass | The Sun Loses 4 Million Tonnes Every Second | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 08:55 | 12/01 05:55 | مقتطف وثائقي | d19-1-moment-rainforests-wildest-jungles | The Harpy Eagle Snatches Monkeys and Sloths Straight From the Branches | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 15:40 | 12/01 12:40 | شورت | 165-iss-cost | The Most Expensive Object Ever Built | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 17:10 | 12/01 14:10 | مقتطف وثائقي | d19-2-fact-rainforests-wildest-jungles | A Rainforest Is Built in Layers | نص جاهز (لا ملف بعد) | — | — |
| الثلاثاء 12/01 18:40 | 12/01 15:40 | شورت | 166-wombat-cube-poop | Wombats Make Cube-Shaped Poop | نص جاهز (لا ملف بعد) | — | — |

## منشور منذ 2026-12-13 (روابط مؤكدة من سجل النشر)

| وقت النشر UTC | المعرّف | العنوان | يوتيوب | إنستغرام | فيسبوك |
|---|---|---|---|---|---|
| 2026-12-13 00:40 | 038-crow-human-faces | Crows Remember Human Faces | [رابط](https://youtu.be/DKttiksv_hk) | [رابط](https://www.instagram.com/reel/Dg3nNN6uFr9/) | [رابط](https://www.facebook.com/reel/4315288725428287/) |
| 2026-12-13 02:40 | 039-gecko-feet | How Geckos Walk on Ceilings | [رابط](https://youtu.be/nL_JmYGsgvQ) | [رابط](https://www.instagram.com/reel/Dg308f_q_s7/) | [رابط](https://www.facebook.com/reel/1171226898822502/) |
| 2026-12-13 14:25 | d04-2-fact-savanna-predators | Crocodilians Have the Strongest Bite Ever Measured in a Living Animal | [رابط](https://youtu.be/7uBciYiPLBs) | [رابط](https://www.instagram.com/reel/Dg5H5QwOEhy/) | [رابط](https://www.facebook.com/reel/1842074717003984/) |
| 2026-12-13 15:40 | 010-cloud-weight | A Cloud Weighs More Than 100 Elephants | [رابط](https://youtu.be/oeCQWDtVOQI) | [رابط](https://www.instagram.com/reel/Dg5ONq9K2fh/) | [رابط](https://www.facebook.com/reel/2788979144855236/) |
| 2026-12-13 20:40 | d04-1-moment-savanna-predators | How Lions Really Hunt | [رابط](https://youtu.be/jhzWLCqPRBo) | [رابط](https://www.instagram.com/reel/Dg5wiU2N3Sa/) | [رابط](https://www.facebook.com/reel/1472397831730695/) |
