# MONTH_READINESS — كل قطعة في الأيام الثلاثين القادمة

أُنشئ 2027-01-02T15:47Z من `python -m growth.inventory` (يُعاد بناؤه بعد كل حفظ).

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
| شورت | 92 | 92 | 92 | 92 | 0 | 0 | 38 |
| شورت إبداعي | 20 | 20 | 20 | 20 | 0 | 0 | 0 |
| وثائقي | 5 | 5 | 5 | 5 | 0 | 0 | 10 |
| مقتطف وثائقي | 17 | 17 | 17 | 17 | 1 | 0 | 0 |
| **المجموع** | 134 | 134 | 134 | 134 | 1 | 0 | 48 |

"اجتاز المراجعة" = فحوص آلية: فحص المحتوى، تطابق اللقطات مع النص، فحص الاستوديو (إطارات سوداء، المدة، الصوت، الترجمة)، الصوت الطبيعي، وفحوص الوثائقي/المقتطف. لا توجد مراجعة بشرية.

| موعد الأردن | UTC | النوع | المعرّف | الموضوع | الحالة | الملف النهائي | الروابط |
|---|---|---|---|---|---|---|---|
| السبت 02/01 17:10 | 02/01 14:10 | مقتطف وثائقي | d15-2-fact-human-body-incredible-machine | An Adult Skeleton Has 206 Bones | منشور | ready-media/d15-2-fact-human-body-incredible-machine.tar (sha256 14ddac4267) | [facebook](https://www.facebook.com/reel/1171004155568584/) [youtube](https://youtu.be/9_AnnWK1-tE) |
| الأحد 03/01 03:40 | 03/01 00:40 | شورت | 077-boomerang-nebula | The Coldest Place in the Universe | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/077-boomerang-nebula.tar (sha256 856d81beb0) | — |
| الأحد 03/01 05:40 | 03/01 02:40 | شورت | 078-earth-core-heat | Earth's Core Is as Hot as the Sun's Surface | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/078-earth-core-heat.tar (sha256 7635fdbea9) | — |
| الأحد 03/01 07:40 | 03/01 04:40 | شورت إبداعي | c041-milky-way-black-hole | Our Galaxy's Central Black Hole Weighs 4 Million Suns | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c041-milky-way-black-hole.tar (sha256 9c60f60480) | — |
| الأحد 03/01 11:10 | 03/01 08:10 | مقتطف وثائقي | d15-3-teaser-human-body-incredible-machine | The Human Body / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d15-3-teaser-human-body-incredible-machine.tar (sha256 f0457e09d3) | — |
| الأحد 03/01 15:40 | 03/01 12:40 | شورت إبداعي | c042-atoms-empty-space | Atoms Are Almost Entirely Empty Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c042-atoms-empty-space.tar (sha256 9a863c74e2) | — |
| الأحد 03/01 18:40 | 03/01 15:40 | شورت | 079-shorter-days | Days Used to Be Shorter | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/079-shorter-days.tar (sha256 8b4ebf8e89) | — |
| الاثنين 04/01 03:10 | 04/01 00:10 | وثائقي | 14-dinosaurs-what-fossils-reveal | Dinosaurs: What the Fossils Really Reveal | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/14-dinosaurs-what-fossils-reveal.tar (sha256 68694ed84c) | — |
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
| الاثنين 11/01 03:40 | 11/01 00:40 | شورت | 102-saturn-rings-thin | Saturn's Rings Are Thinner Than a Building | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/102-saturn-rings-thin.tar (sha256 e329632cec) | — |
| الاثنين 11/01 05:40 | 11/01 02:40 | شورت | 103-iss-16-sunrises | Astronauts See 16 Sunrises Every Day | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/103-iss-16-sunrises.tar (sha256 6ac1fb3f32) | — |
| الاثنين 11/01 07:40 | 11/01 04:40 | شورت إبداعي | c057-galactic-year | The Sun Takes About 230 Million Years to Circle the Galaxy | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c057-galactic-year.tar (sha256 89fa0e4219) | — |
| الاثنين 11/01 11:10 | 11/01 08:10 | مقتطف وثائقي | d18-3-teaser-scientific-discoveries | Eureka / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d18-3-teaser-scientific-discoveries.tar (sha256 91004fc3a7) | — |
| الاثنين 11/01 15:40 | 11/01 12:40 | شورت إبداعي | c058-concorde-speed | Concorde Flew at About Twice the Speed of Sound | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c058-concorde-speed.tar (sha256 5e7c233949) | — |
| الاثنين 11/01 18:40 | 11/01 15:40 | شورت | 104-red-blood-cells | Your Body Makes Millions of Blood Cells Every Second | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/104-red-blood-cells.tar (sha256 8fb8ec99af) | — |
| الاثنين 11/01 23:10 | 11/01 20:10 | وثائقي | 19-rainforests-wildest-jungles | Rainforest: Inside the Wildest Places on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/19-rainforests-wildest-jungles.tar (sha256 3461b6930b) | — |
| الثلاثاء 12/01 03:40 | 12/01 00:40 | شورت | 105-death-valley-heat | The Hottest Place Ever Measured on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/105-death-valley-heat.tar (sha256 9f30ce6099) | — |
| الثلاثاء 12/01 05:40 | 12/01 02:40 | شورت | 106-why-we-yawn | Scientists Still Don't Know Why We Yawn | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/106-why-we-yawn.tar (sha256 9b4eb64f9f) | — |
| الثلاثاء 12/01 07:40 | 12/01 04:40 | شورت إبداعي | c059-brain-neurons | Most of Your Brain Cells Are in the Small Part at the Back | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c059-brain-neurons.tar (sha256 c5b38ca58c) | — |
| الثلاثاء 12/01 08:55 | 12/01 05:55 | مقتطف وثائقي | d19-1-moment-rainforests-wildest-jungles | The Harpy Eagle Snatches Monkeys and Sloths Straight From the Branches | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d19-1-moment-rainforests-wildest-jungles.tar (sha256 0deb00fa4a) | — |
| الثلاثاء 12/01 15:40 | 12/01 12:40 | شورت إبداعي | c060-mercury-day-two-years | On Mercury, One Day Lasts 2 Years | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/c060-mercury-day-two-years.tar (sha256 aab7253fa5) | — |
| الثلاثاء 12/01 17:10 | 12/01 14:10 | مقتطف وثائقي | d19-2-fact-rainforests-wildest-jungles | A Rainforest Is Built in Layers | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d19-2-fact-rainforests-wildest-jungles.tar (sha256 d5a707df09) | — |
| الثلاثاء 12/01 18:40 | 12/01 15:40 | شورت | 107-penicillin-accident | The Accident That Saved Millions of Lives | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/107-penicillin-accident.tar (sha256 02d693b656) | — |
| الأربعاء 13/01 03:40 | 13/01 00:40 | شورت | 108-bees-air-conditioning | Honeybees Air-Condition Their Hive | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/108-bees-air-conditioning.tar (sha256 ecab509058) | — |
| الأربعاء 13/01 05:40 | 13/01 02:40 | شورت | 109-trex-stegosaurus-time | T. rex Lived Closer to Us Than to Stegosaurus | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/109-trex-stegosaurus-time.tar (sha256 54b5ca2d50) | — |
| الأربعاء 13/01 07:40 | 13/01 04:40 | شورت | 110-argentinosaurus | One of the Biggest Animals Ever to Walk the Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/110-argentinosaurus.tar (sha256 2a755be6de) | — |
| الأربعاء 13/01 11:10 | 13/01 08:10 | مقتطف وثائقي | d19-3-teaser-rainforests-wildest-jungles | Rainforest / Documentary Teaser | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/d19-3-teaser-rainforests-wildest-jungles.tar (sha256 8dc507edd7) | — |
| الأربعاء 13/01 15:40 | 13/01 12:40 | شورت | 111-velociraptor-size | Velociraptor Was the Size of a Turkey | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/111-velociraptor-size.tar (sha256 335c3ea457) | — |
| الأربعاء 13/01 18:40 | 13/01 15:40 | شورت | 112-trex-arms | T. Rex Arms Were Tiny but Strong | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/112-trex-arms.tar (sha256 405a53de8b) | — |
| الأربعاء 13/01 23:10 | 13/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 14/01 03:40 | 14/01 00:40 | شورت | 113-antarctic-dinosaurs | Dinosaurs Lived in Antarctica | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/113-antarctic-dinosaurs.tar (sha256 4b115bd10b) | — |
| الخميس 14/01 05:40 | 14/01 02:40 | شورت | 114-dinosaur-mummy | This Dinosaur Fossil Still Has Its Skin and Last Meal | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/114-dinosaur-mummy.tar (sha256 d303d51a6c) | — |
| الخميس 14/01 07:40 | 14/01 04:40 | شورت | 115-quetzalcoatlus | A Flying Reptile as Tall as a Giraffe | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/115-quetzalcoatlus.tar (sha256 b2fc69295b) | — |
| الخميس 14/01 15:40 | 14/01 12:40 | شورت | 116-dinosaur-cancer | Dinosaurs Got Cancer Too | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/116-dinosaur-cancer.tar (sha256 8c6e23150c) | — |
| الخميس 14/01 18:40 | 14/01 15:40 | شورت | 117-gastroliths | Some Dinosaurs Swallowed Stones | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/117-gastroliths.tar (sha256 93cbbe35a8) | — |
| الجمعة 15/01 03:40 | 15/01 00:40 | شورت | 118-box-jellyfish-eyes | This Jellyfish Has 24 Eyes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/118-box-jellyfish-eyes.tar (sha256 4182ed3e73) | — |
| الجمعة 15/01 05:40 | 15/01 02:40 | شورت | 119-flying-fish | Fish That Glide Through the Air | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/119-flying-fish.tar (sha256 bc7059cdf1) | — |
| الجمعة 15/01 07:40 | 15/01 04:40 | شورت | 120-seahorse-fathers | In Seahorses, the Fathers Give Birth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/120-seahorse-fathers.tar (sha256 fa7f2ae6e2) | — |
| الجمعة 15/01 15:40 | 15/01 12:40 | شورت | 121-seafloor-maps | We Have Better Maps of Mars Than Our Ocean Floor | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/121-seafloor-maps.tar (sha256 e44c7bc70b) | — |
| الجمعة 15/01 18:40 | 15/01 15:40 | شورت | 122-turtle-sand-temperature | Sand Temperature Decides If Turtles Are Boys or Girls | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/122-turtle-sand-temperature.tar (sha256 007cc285d8) | — |
| الجمعة 15/01 23:10 | 15/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 16/01 03:40 | 16/01 00:40 | شورت | 123-sunfish-eggs | This Fish Lays 300 Million Eggs | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/123-sunfish-eggs.tar (sha256 d52a8b14bf) | — |
| السبت 16/01 05:40 | 16/01 02:40 | شورت | 124-dolphin-half-sleep | Dolphins Sleep With Half Their Brain | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/124-dolphin-half-sleep.tar (sha256 180c97b10e) | — |
| السبت 16/01 07:40 | 16/01 04:40 | شورت | 125-pufferfish-sand-art | A Tiny Pufferfish Builds Giant Patterns in the Sand | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/125-pufferfish-sand-art.tar (sha256 033e917e3f) | — |
| السبت 16/01 15:40 | 16/01 12:40 | شورت | 126-taller-morning | You Are Taller in the Morning | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/126-taller-morning.tar (sha256 a34693348c) | — |
| السبت 16/01 18:40 | 16/01 15:40 | شورت | 127-earwax-genes | Your Earwax Type Is in Your Genes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/127-earwax-genes.tar (sha256 6430bed88e) | — |
| الأحد 17/01 03:40 | 17/01 00:40 | شورت | 128-hiccups | Why Do We Hiccup? Scientists Still Aren't Sure | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/128-hiccups.tar (sha256 76027db3d7) | — |
| الأحد 17/01 05:40 | 17/01 02:40 | شورت | 129-tickle-yourself | Why You Can't Tickle Yourself | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/129-tickle-yourself.tar (sha256 c492a57e70) | — |
| الأحد 17/01 07:40 | 17/01 04:40 | شورت | 130-upside-down-eyes | Your Eyes See the World Upside Down | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/130-upside-down-eyes.tar (sha256 6f0bc2fb06) | — |
| الأحد 17/01 15:40 | 17/01 12:40 | شورت | 131-tooth-enamel | The Hardest Thing in Your Body | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/131-tooth-enamel.tar (sha256 e0d7dcc458) | — |
| الأحد 17/01 18:40 | 17/01 15:40 | شورت | 132-babies-salt | Newborn Babies Can't Taste Salt | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/132-babies-salt.tar (sha256 ed21ba5c12) | — |
| الأحد 17/01 23:10 | 17/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 18/01 03:40 | 18/01 00:40 | شورت | 133-hair-follicles | You Are as Hairy as a Chimpanzee | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/133-hair-follicles.tar (sha256 ff1f913769) | — |
| الاثنين 18/01 05:40 | 18/01 02:40 | شورت | 134-catatumbo-lightning | The Place With the Most Lightning on Earth | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/134-catatumbo-lightning.tar (sha256 b9dae0e620) | — |
| الاثنين 18/01 07:40 | 18/01 04:40 | شورت | 135-denmark-strait-cataract | The World's Biggest Waterfall Is Underwater | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/135-denmark-strait-cataract.tar (sha256 03a15a8e9a) | — |
| الاثنين 18/01 15:40 | 18/01 12:40 | شورت | 136-brinicle | Brinicles: Icicles That Grow Down Into the Ocean | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/136-brinicle.tar (sha256 f283d4b16c) | — |
| الاثنين 18/01 18:40 | 18/01 15:40 | شورت | 137-rogue-waves | Sailors' Walls of Water Turned Out to Be Real | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/137-rogue-waves.tar (sha256 b2924050aa) | — |
| الثلاثاء 19/01 03:40 | 19/01 00:40 | شورت | 138-penitentes | Fields of Ice Spikes Taller Than People | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/138-penitentes.tar (sha256 c7148c8301) | — |
| الثلاثاء 19/01 05:40 | 19/01 02:40 | شورت | 139-boiling-river | This River Is Hot Enough to Cook an Animal | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/139-boiling-river.tar (sha256 9bf5b0d67e) | — |
| الثلاثاء 19/01 07:40 | 19/01 04:40 | شورت | 140-chimborazo | Everest Isn't the Closest Point to Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/140-chimborazo.tar (sha256 e239177480) | — |
| الثلاثاء 19/01 15:40 | 19/01 12:40 | شورت | 141-cat-purr | We Still Don't Fully Know Why Cats Purr | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/141-cat-purr.tar (sha256 9896073f7f) | — |
| الثلاثاء 19/01 18:40 | 19/01 15:40 | شورت | 142-fast-radio-bursts | Mysterious Flashes From Deep Space | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/142-fast-radio-bursts.tar (sha256 69f268b748) | — |
| الثلاثاء 19/01 23:10 | 19/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 20/01 03:40 | 20/01 00:40 | شورت | 143-wrinkly-fingers | Why Fingers Wrinkle in Water | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/143-wrinkly-fingers.tar (sha256 6209096ef9) | — |
| الأربعاء 20/01 05:40 | 20/01 02:40 | شورت | 144-tully-monster | The Tully Monster: An Animal Scientists Still Argue About | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/144-tully-monster.tar (sha256 ecc200c728) | — |
| الأربعاء 20/01 07:40 | 20/01 04:40 | شورت | 145-open-label-placebo | Placebos Can Work Even When You Know | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/145-open-label-placebo.tar (sha256 d01dac105e) | — |
| الأربعاء 20/01 15:40 | 20/01 12:40 | شورت | 146-sun-corona | The Sun's Atmosphere Is Hotter Than Its Surface | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/146-sun-corona.tar (sha256 e1f52bada6) | — |
| الأربعاء 20/01 18:40 | 20/01 15:40 | شورت | 147-microwave-chocolate | The Microwave Oven Was Invented by Accident | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/147-microwave-chocolate.tar (sha256 224fe46138) | — |
| الخميس 21/01 03:40 | 21/01 00:40 | شورت | 148-velcro-burrs | Velcro Was Inspired by a Dog Walk | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/148-velcro-burrs.tar (sha256 dbea980941) | — |
| الخميس 21/01 05:40 | 21/01 02:40 | شورت | 149-coelacanth | A Fish Thought Extinct for 66 Million Years | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/149-coelacanth.tar (sha256 fc105ee658) | — |
| الخميس 21/01 07:40 | 21/01 04:40 | شورت | 150-graphene-sticky-tape | A Nobel Prize Discovery Made With Sticky Tape | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/150-graphene-sticky-tape.tar (sha256 4c0a567fa6) | — |
| الخميس 21/01 15:40 | 21/01 12:40 | شورت | 151-super-glue | Super Glue Was a Failed Invention | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/151-super-glue.tar (sha256 8832f85e00) | — |
| الخميس 21/01 18:40 | 21/01 15:40 | شورت | 152-teflon-accident | Your Non-Stick Pan Began as a Failed Experiment | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/152-teflon-accident.tar (sha256 3b0c4670b8) | — |
| الخميس 21/01 23:10 | 21/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 22/01 03:40 | 22/01 00:40 | شورت | 153-kangaroo-rat | Kangaroo Rats Can Live Without Drinking Water | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/153-kangaroo-rat.tar (sha256 b6d7fe1701) | — |
| الجمعة 22/01 05:40 | 22/01 02:40 | شورت | 154-lungfish-cocoon | The Fish That Survives Years Without Water | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/154-lungfish-cocoon.tar (sha256 0ca70fed02) | — |
| الجمعة 22/01 07:40 | 22/01 04:40 | شورت | 155-hagfish-slime | When a Shark Bites a Hagfish, Its Mouth Fills With Slime | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/155-hagfish-slime.tar (sha256 8cb0660826) | — |
| الجمعة 22/01 15:40 | 22/01 12:40 | شورت | 156-opossum-plays-dead | When an Opossum Plays Dead, It Isn't Choosing To | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/156-opossum-plays-dead.tar (sha256 ccf2d294c1) | — |
| الجمعة 22/01 18:40 | 22/01 15:40 | شورت | 157-horned-lizard-blood | The Lizard That Squirts Blood From Its Eyes | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/157-horned-lizard-blood.tar (sha256 f0672b65c0) | — |
| السبت 23/01 03:40 | 23/01 00:40 | شورت | 158-bombardier-beetle | The Beetle That Fires Boiling Spray | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/158-bombardier-beetle.tar (sha256 65b54d57dd) | — |
| السبت 23/01 05:40 | 23/01 02:40 | شورت | 159-sea-cucumber-guts | The Animal That Throws Out Its Insides | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/159-sea-cucumber-guts.tar (sha256 4c0fa99718) | — |
| السبت 23/01 07:40 | 23/01 04:40 | شورت | 160-betelgeuse | A Star So Big It Would Swallow Mars | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/160-betelgeuse.tar (sha256 858434d6a8) | — |
| السبت 23/01 15:40 | 23/01 12:40 | شورت | 161-andromeda-collision | Our Galaxy Is on a Collision Course | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/161-andromeda-collision.tar (sha256 dbfa1a1d5a) | — |
| السبت 23/01 18:40 | 23/01 15:40 | شورت | 162-space-smell | Astronauts Say Space Smells Like Steak | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/162-space-smell.tar (sha256 b4d07c43a8) | — |
| السبت 23/01 23:10 | 23/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 24/01 03:40 | 24/01 00:40 | شورت | 163-comet-tails | A Comet's Tail Always Points Away From the Sun | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/163-comet-tails.tar (sha256 ebc01f044d) | — |
| الأحد 24/01 05:40 | 24/01 02:40 | شورت | 164-sun-losing-mass | The Sun Loses 4 Million Tonnes Every Second | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/164-sun-losing-mass.tar (sha256 24c9495f0b) | — |
| الأحد 24/01 07:40 | 24/01 04:40 | شورت | 165-iss-cost | The Most Expensive Object Ever Built | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/165-iss-cost.tar (sha256 53fac9c719) | — |
| الأحد 24/01 15:40 | 24/01 12:40 | شورت | 166-wombat-cube-poop | Wombats Make Cube-Shaped Poop | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/166-wombat-cube-poop.tar (sha256 f6d0c8cb2e) | — |
| الأحد 24/01 18:40 | 24/01 15:40 | شورت | 167-kola-superdeep-borehole | The Deepest Hole Humans Ever Dug | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/167-kola-superdeep-borehole.tar (sha256 73521b5253) | — |
| الاثنين 25/01 03:40 | 25/01 00:40 | شورت | 169-greenland-shark-age | The Greenland Shark Can Live for Centuries | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/169-greenland-shark-age.tar (sha256 b6978f5ee4) | — |
| الاثنين 25/01 05:40 | 25/01 02:40 | شورت | 170-naked-mole-rat-no-oxygen | Naked Mole-Rats Survive 18 Minutes With Zero Oxygen | ملف نهائي جاهز: اجتاز الفحص ومجدول | ready-media/170-naked-mole-rat-no-oxygen.tar (sha256 5b58fbec7a) | — |
| الاثنين 25/01 07:40 | 25/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 25/01 15:40 | 25/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 25/01 18:40 | 25/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 25/01 23:10 | 25/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الثلاثاء 26/01 03:40 | 26/01 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الثلاثاء 26/01 05:40 | 26/01 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الثلاثاء 26/01 07:40 | 26/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الثلاثاء 26/01 15:40 | 26/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الثلاثاء 26/01 18:40 | 26/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 27/01 03:40 | 27/01 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 27/01 05:40 | 27/01 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 27/01 07:40 | 27/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 27/01 15:40 | 27/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 27/01 18:40 | 27/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأربعاء 27/01 23:10 | 27/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 28/01 03:40 | 28/01 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 28/01 05:40 | 28/01 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 28/01 07:40 | 28/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 28/01 15:40 | 28/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الخميس 28/01 18:40 | 28/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 29/01 03:40 | 29/01 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 29/01 05:40 | 29/01 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 29/01 07:40 | 29/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 29/01 15:40 | 29/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 29/01 18:40 | 29/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الجمعة 29/01 23:10 | 29/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 30/01 03:40 | 30/01 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 30/01 05:40 | 30/01 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 30/01 07:40 | 30/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 30/01 15:40 | 30/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| السبت 30/01 18:40 | 30/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 31/01 03:40 | 31/01 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 31/01 05:40 | 31/01 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 31/01 07:40 | 31/01 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 31/01 15:40 | 31/01 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 31/01 18:40 | 31/01 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الأحد 31/01 23:10 | 31/01 20:10 | وثائقي | — | — documentary script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 01/02 03:40 | 01/02 00:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 01/02 05:40 | 01/02 02:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 01/02 07:40 | 01/02 04:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 01/02 15:40 | 01/02 12:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |
| الاثنين 01/02 18:40 | 01/02 15:40 | شورت | — | — script needed — | ناقص: يحتاج نصًا | — | — |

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
| 2026-12-19 04:40 | c011-fresh-water | Only About 2.5 Percent of Earth's Water Is Fresh | [رابط](https://youtu.be/VcJoCsDMm4M) | [رابط](https://www.instagram.com/reel/DhHfcWmAbAG/) | [رابط](https://www.facebook.com/reel/1039522652531985/) |
| 2026-12-19 06:10 | d07-1-moment-arctic-survivors | How Arctic Foxes Really Hunt | [رابط](https://youtu.be/FblKkiaJ5QM) | [رابط](https://www.instagram.com/reel/DhHpvrTtGri/) | [رابط](https://www.facebook.com/reel/974079285635887/) |
| 2026-12-19 12:40 | c012-tallest-tree | The Tallest Known Tree Is Taller Than the Statue of Liberty | [رابط](https://youtu.be/AnQIM3iPZxk) | failed | [رابط](https://www.facebook.com/reel/2395496064630503/) |
| 2026-12-19 15:40 | 028-banana-radioactive | Bananas Are Slightly Radioactive | [رابط](https://youtu.be/iq0nnfc9ILE) | [رابط](https://www.instagram.com/reel/DhIq_F1ARAL/) | [رابط](https://www.facebook.com/reel/1189210683550639/) |
| 2026-12-19 18:10 | d07-2-fact-arctic-survivors | Many Arctic Birds Do Not Stay for the Winter | [رابط](https://youtu.be/k-M-z6zyuEQ) | [رابط](https://www.instagram.com/reel/DhI8KK-BKUF/) | [رابط](https://www.facebook.com/reel/1675622220914198/) |
| 2026-12-20 00:40 | 029-stomach-acid-lining | Your Stomach Makes a New Lining Every Few Days | [رابط](https://youtu.be/veYBm2vL5ho) | [رابط](https://www.instagram.com/reel/DhJoxbkheLt/) | [رابط](https://www.facebook.com/reel/1153619174373965/) |
| 2026-12-20 02:40 | 030-space-silence | Space Is Completely Silent | [رابط](https://youtu.be/21WRdOzdQuM) | [رابط](https://www.instagram.com/reel/DhJ2gsxsQvp/) | [رابط](https://www.facebook.com/reel/1518737240224318/) |
| 2026-12-20 04:40 | c013-blue-sky | The Sky Is Blue Because Air Scatters Blue Light Most | [رابط](https://youtu.be/nX6CGEY2WPE) | [رابط](https://www.instagram.com/reel/DhKEPHdK4Jm/) | [رابط](https://www.facebook.com/reel/1475323634174979/) |
| 2026-12-20 11:25 | d07-3-teaser-arctic-survivors | Frozen Kingdom / Documentary Teaser | [رابط](https://youtu.be/Nw1z8Xc58s8) | [رابط](https://www.instagram.com/reel/DhKyl4IBw12/) | [رابط](https://www.facebook.com/reel/1150092700984296/) |
| 2026-12-20 12:40 | c014-space-station-basketball | On a Basketball-Sized Earth, the Space Station Orbits Under a Centimetre Up | [رابط](https://youtu.be/0zss-bqvA9A) | [رابط](https://www.instagram.com/reel/DhK7LauoJGs/) | [رابط](https://www.facebook.com/reel/2151053818885467/) |
| 2026-12-20 15:40 | 031-koala-sleep | Koalas Sleep Up to 20 Hours a Day | [رابط](https://youtu.be/jDg2ws-9R0M) | [رابط](https://www.instagram.com/reel/DhLPxPMzIS8/) | [رابط](https://www.facebook.com/reel/2201028677081373/) |
| 2026-12-20 16:12 | 08-volcanoes-earth-on-fire | Earth on Fire: The Power of Volcanoes | [رابط](https://youtu.be/_w2cdi_HCnw) | pending | pending |
| 2026-12-21 00:40 | 032-goldfish-memory-myth | Goldfish Don't Have 3-Second Memories | [رابط](https://youtu.be/5sq7ntFHchA) | [رابط](https://www.instagram.com/reel/DhMNk2uIxUh/) | [رابط](https://www.facebook.com/reel/3715448195273440/) |
| 2026-12-21 02:40 | 033-earth-speed | You're Moving 107,000 km/h Right Now | [رابط](https://youtu.be/U1HVLzJFoOQ) | [رابط](https://www.instagram.com/reel/DhMbTqSg3Qt/) | [رابط](https://www.facebook.com/reel/1005580285769431/) |
| 2026-12-21 04:40 | c015-moth-hearing | A Moth Can Hear Higher Pitches Than Any Other Animal Tested | [رابط](https://youtu.be/ac-_hI5Gsc0) | [رابط](https://www.instagram.com/reel/DhMpCg1iQZq/) | [رابط](https://www.facebook.com/reel/4528299890647162/) |
| 2026-12-21 05:55 | d08-1-moment-volcanoes-earth-on-fire | Sometimes an Underwater Volcano Grows Tall Enough to Break the Surface | [رابط](https://youtu.be/x6V_sQZKQ_o) | [رابط](https://www.instagram.com/reel/DhMxoP8KYz3/) | blocked |
| 2026-12-21 12:40 | c016-lung-surface | Your Lungs Hide About 480 Million Tiny Air Sacs | [رابط](https://youtu.be/bt1vbTCvcMQ) | [رابط](https://www.instagram.com/reel/DhNf98TS3So/) | [رابط](https://www.facebook.com/reel/1740310244429193/) |
| 2026-12-21 15:40 | 034-elephant-ground-hearing | Elephants Can Hear With Their Feet | [رابط](https://youtu.be/TrwIHubQ6dI) | [رابط](https://www.instagram.com/reel/DhN0kwvC8Nb/) | [رابط](https://www.facebook.com/reel/1847178976527157/) |
| 2026-12-22 00:40 | 040-frozen-frog | The Frog That Freezes Solid | [رابط](https://youtu.be/f_fEIrXpV-o) | [رابط](https://www.instagram.com/reel/DhOyXU5h8aN/) | [رابط](https://www.facebook.com/reel/1665496195591516/) |
| 2026-12-22 02:40 | 041-axolotl-regeneration | Axolotls Can Regrow Body Parts | [رابط](https://youtu.be/PdjUNrLfl8I) | [رابط](https://www.instagram.com/reel/DhPAGVbN_1M/) | [رابط](https://www.facebook.com/reel/29861391550122990/) |
| 2026-12-22 04:40 | c017-stubbed-toe | Why You Feel a Stubbed Toe Twice | [رابط](https://youtu.be/kTaUyC14Q9A) | [رابط](https://www.instagram.com/reel/DhPN1J6IsE8/) | blocked |
| 2026-12-22 08:10 | d08-3-teaser-volcanoes-earth-on-fire | Earth on Fire / Documentary Teaser | [رابط](https://youtu.be/LDKbfnFm3VU) | [رابط](https://www.instagram.com/reel/DhPl3RfxJKn/) | [رابط](https://www.facebook.com/reel/1746002566877073/) |
| 2026-12-22 12:40 | c018-virus-scale | 700 Flu Viruses Could Line Up Across One Human Hair | [رابط](https://youtu.be/U_viquKIFDU) | [رابط](https://www.instagram.com/reel/DhQEwg_T93y/) | [رابط](https://www.facebook.com/reel/2524060127999645/) |
| 2026-12-22 15:40 | 042-electric-eel | A Fish That Makes Its Own Electricity | [رابط](https://youtu.be/sNAsWLC_vhI) | [رابط](https://www.instagram.com/reel/DhQZXZIA7Cu/) | [رابط](https://www.facebook.com/reel/1495795902654208/) |
| 2026-12-22 20:11 | 10-coral-reefs-cities-under-the-sea | Cities Under the Sea: The Hidden Life of Coral Reefs | [رابط](https://youtu.be/vwvXx7hFzYQ) | pending | pending |
| 2026-12-23 00:40 | 043-chameleon-color | The Truth About Chameleon Colors | [رابط](https://youtu.be/swcp-OR_lKw) | [رابط](https://www.instagram.com/reel/DhRXKSTh59r/) | [رابط](https://www.facebook.com/reel/1183060907800092/) |
| 2026-12-23 02:40 | 044-lyrebird-mimic | The Bird That Mimics Machines | [رابط](https://youtu.be/DZTmjOCDG9g) | [رابط](https://www.instagram.com/reel/DhRk5CwNfgx/) | [رابط](https://www.facebook.com/reel/1736516468091468/) |
| 2026-12-23 04:40 | c019-lituya-bay-wave | A Wave in Alaska Reached 524 Metres Up a Mountain | [رابط](https://youtu.be/79ETu2b_5JA) | [رابط](https://www.instagram.com/reel/DhRyoMLB9bh/) | [رابط](https://www.facebook.com/reel/1702194371440615/) |
| 2026-12-23 06:10 | d10-1-moment-coral-reefs-cities-under-the-sea | Some Hunters Team Up Across Species | [رابط](https://youtu.be/jH2Qd11AZ3o) | [رابط](https://www.instagram.com/reel/DhR87jaOifs/) | [رابط](https://www.facebook.com/reel/1022650337104647/) |
| 2026-12-23 12:40 | c020-record-hailstone | The Biggest Hailstone on Record Was 20 Centimetres Wide | [رابط](https://youtu.be/Hyry_gO9fAQ) | [رابط](https://www.instagram.com/reel/DhSpjdYBTSZ/) | [رابط](https://www.facebook.com/reel/2001684904527208/) |
| 2026-12-23 15:40 | 045-brain-energy | Your Brain Runs on 20 Watts | [رابط](https://youtu.be/9lc3Ln2CxSA) | [رابط](https://www.instagram.com/reel/DhS-KOIB3EI/) | [رابط](https://www.facebook.com/reel/1505993711633478/) |
| 2026-12-23 18:10 | d10-2-fact-coral-reefs-cities-under-the-sea | Polyps Take Minerals From Seawater to Build Hard Skeletons of Limestone | [رابط](https://youtu.be/XvDRaaG-Iuw) | failed | [رابط](https://www.facebook.com/reel/1746824067058879/) |
| 2026-12-24 00:40 | 046-bone-remodeling | Your Bones Are Constantly Rebuilding | [رابط](https://youtu.be/Pz1WrGWvucg) | [رابط](https://www.instagram.com/reel/DhT7865zlK1/) | [رابط](https://www.facebook.com/reel/1216661797449482/) |
| 2026-12-24 02:40 | 047-eye-blind-spot | Why Your Brain Has a Blind Spot | [رابط](https://youtu.be/Z_TyTFPi2c0) | [رابط](https://www.instagram.com/reel/DhUJr8XJCIR/) | [رابط](https://www.facebook.com/reel/1221110450274040/) |
| 2026-12-24 04:40 | c021-coldest-air-vostok | Antarctica's Air Once Got Colder Than Dry Ice | [رابط](https://youtu.be/Wd_nd06HbXE) | [رابط](https://www.instagram.com/reel/DhUXatKxc-r/) | [رابط](https://www.facebook.com/reel/1834279117680126/) |
| 2026-12-24 11:25 | d10-3-teaser-coral-reefs-cities-under-the-sea | Cities Under the Sea / Documentary Teaser | [رابط](https://youtu.be/QVbtINJuPcg) | [رابط](https://www.instagram.com/reel/DhVFxMhM0RC/) | [رابط](https://www.facebook.com/reel/2703768396710423/) |
| 2026-12-24 12:40 | c022-how-gps-works | Your Phone Finds You by Timing Signals From Space | [رابط](https://youtu.be/60tQ0agPU9w) | failed | [رابط](https://www.facebook.com/reel/1186902733714123/) |
| 2026-12-24 15:40 | 048-dna-length | Your DNA Is Surprisingly Long | [رابط](https://youtu.be/2M-8s3f6Wlo) | [رابط](https://www.instagram.com/reel/DhVi84GhN8N/) | [رابط](https://www.facebook.com/reel/1484180786578076/) |
| 2026-12-24 16:11 | 09-masters-of-disguise | Masters of Disguise: The Secret Art of Animal Camouflage | [رابط](https://youtu.be/EnWAyeyPGcE) | pending | pending |
| 2026-12-25 00:40 | 050-mars-blue-sunset | Mars Has Blue Sunsets | [رابط](https://youtu.be/SDLtjjTdX6E) | [رابط](https://www.instagram.com/reel/DhWgwIgMPUw/) | [رابط](https://www.facebook.com/reel/1203770869000618/) |
| 2026-12-25 02:40 | 051-diamond-rain | It May Rain Diamonds on Other Planets | [رابط](https://youtu.be/jvIl2p5J7x8) | [رابط](https://www.instagram.com/reel/DhWuezoMf4H/) | [رابط](https://www.facebook.com/reel/1207371584967582/) |
| 2026-12-25 04:40 | c023-locating-earthquakes | How Scientists Find Where an Earthquake Started | [رابط](https://youtu.be/Pb3hlZdN0Ow) | [رابط](https://www.instagram.com/reel/DhW8NnIho3t/) | [رابط](https://www.facebook.com/reel/2367278734127323/) |
| 2026-12-25 05:55 | d09-1-moment-masters-of-disguise | The Orchid Mantis of Southeast Asia Looks Like a Pink and White Flower | [رابط](https://youtu.be/Kl4mrp4voqY) | [رابط](https://www.instagram.com/reel/DhXEzO1ByOy/) | [رابط](https://www.facebook.com/reel/1852829592712589/) |
| 2026-12-25 12:40 | c024-how-submarines-dive | A Submarine Sinks by Letting the Sea In | [رابط](https://youtu.be/6dHCmNdhtvo) | [رابط](https://www.instagram.com/reel/DhXzJUeubry/) | [رابط](https://www.facebook.com/reel/1611091324383237/) |
| 2026-12-25 14:10 | d09-2-fact-masters-of-disguise | The True Masters of Colour Change Live in the Sea | [رابط](https://youtu.be/PAeThSdlKDI) | [رابط](https://www.instagram.com/reel/DhX9czuPQCY/) | [رابط](https://www.facebook.com/reel/1477462497320923/) |
| 2026-12-25 15:40 | 052-moon-moving-away | The Moon Is Moving Away | [رابط](https://youtu.be/WxnfHRlL0LU) | [رابط](https://www.instagram.com/reel/DhYHvk4hRUF/) | [رابط](https://www.facebook.com/reel/1227097969990260/) |
| 2026-12-26 00:40 | 053-time-dilation | Time Moves Differently in Space | [رابط](https://youtu.be/etG4jbjbpKE) | [رابط](https://www.instagram.com/reel/DhZFizbhACS/) | [رابط](https://www.facebook.com/reel/2224387608152587/) |
| 2026-12-26 02:40 | 054-antarctica-desert | Antarctica Is a Desert | [رابط](https://youtu.be/UKwZHbxBr1U) | [رابط](https://www.instagram.com/reel/DhZTR5qKuzY/) | [رابط](https://www.facebook.com/reel/1076466078817623/) |
| 2026-12-26 04:40 | c025-earth-history-one-day | If Earth's History Were One Day, Humans Arrive 6 Seconds Before Midnight | [رابط](https://youtu.be/OCJGTy90Ahg) | [رابط](https://www.instagram.com/reel/DhZhAvghkCE/) | [رابط](https://www.facebook.com/reel/1257075687295177/) |
| 2026-12-26 08:10 | d09-3-teaser-masters-of-disguise | Masters of Disguise / Documentary Teaser | [رابط](https://youtu.be/UoiIpm99Zz4) | [رابط](https://www.instagram.com/reel/DhZ5CrXMlyO/) | [رابط](https://www.facebook.com/reel/1520592563344071/) |
| 2026-12-26 12:40 | c026-mars-gravity | On Mars You Would Weigh 38 Percent as Much | [رابط](https://youtu.be/kV5cGgPwEt4) | [رابط](https://www.instagram.com/reel/DhaX8yGo0A-/) | [رابط](https://www.facebook.com/reel/2151832992363586/) |
| 2026-12-26 15:40 | 055-water-triple-point | Water Can Boil and Freeze Together | [رابط](https://youtu.be/byKlqQweXDg) | [رابط](https://www.instagram.com/reel/DhasikqNX1r/) | [رابط](https://www.facebook.com/reel/2390025635132865/) |
| 2026-12-26 20:11 | 11-wild-weather | Wild Weather: The Science of Earth's Most Powerful Storms | [رابط](https://youtu.be/yf8KTC02q6k) | pending | pending |
| 2026-12-27 00:40 | 056-earth-magnetic-shield | The Earth Has a Hidden Magnetic Shield | [رابط](https://youtu.be/SeTZxGte5bo) | [رابط](https://www.instagram.com/reel/DhbqVrjB3s_/) | [رابط](https://www.facebook.com/reel/1913215893146827/) |
| 2026-12-27 02:40 | 057-roman-concrete | Ancient Romans Made Remarkable Concrete | [رابط](https://youtu.be/X9EHE5HsEt4) | [رابط](https://www.instagram.com/reel/Dhb4EmXNeaM/) | [رابط](https://www.facebook.com/reel/2136708560301886/) |
| 2026-12-27 04:40 | c027-weight-of-air | Every Square Metre Carries 10 Tonnes of Air | [رابط](https://youtu.be/DqJ3Rat1Spg) | [رابط](https://www.instagram.com/reel/DhcFzU0szy9/) | [رابط](https://www.facebook.com/reel/1834547691852216/) |
| 2026-12-27 06:10 | d11-1-moment-wild-weather | At Any Moment, Around 2,000 Thunderstorms Are Rumbling Somewhere on Earth | [رابط](https://youtu.be/wjJp02x-NBI) | [رابط](https://www.instagram.com/reel/DhcQG04yN_O/) | [رابط](https://www.facebook.com/reel/2077558792909174/) |
| 2026-12-27 12:40 | c028-ant-count | There Are About 20 Quadrillion Ants on Earth | [رابط](https://youtu.be/ZKkDtTMVXws) | [رابط](https://www.instagram.com/reel/Dhc8vLYTxFi/) | [رابط](https://www.facebook.com/reel/2628205957692741/) |
| 2026-12-27 15:40 | 058-underground-fungal-networks | Some Trees Share Resources Underground | [رابط](https://youtu.be/c9sQBVZcFlw) | failed | [رابط](https://www.facebook.com/reel/1526292806095319/) |
| 2026-12-27 18:10 | d11-2-fact-wild-weather | Lightning Can Travel Astonishing Distances | [رابط](https://youtu.be/FxjbPDaafbw) | [رابط](https://www.instagram.com/reel/DhdigKHgphD/) | [رابط](https://www.facebook.com/reel/1859038428571688/) |
| 2026-12-28 00:40 | 059-bee-waggle-dance | Bees Give Directions by Dancing | [رابط](https://youtu.be/bWtfz21ApOM) | [رابط](https://www.instagram.com/reel/DhePI1jo9H9/) | [رابط](https://www.facebook.com/reel/1171267588829892/) |
| 2026-12-28 02:40 | 060-bamboo-growth | This Plant Can Grow Almost a Meter a Day | [رابط](https://youtu.be/WJA3x7apXvo) | [رابط](https://www.instagram.com/reel/Dhec31EBT8L/) | [رابط](https://www.facebook.com/reel/2515416915652449/) |
| 2026-12-28 04:40 | c029-antarctic-ice | If Antarctica's Ice Melted, Seas Would Rise About 58 Metres | [رابط](https://youtu.be/upw5fporlwk) | [رابط](https://www.instagram.com/reel/DheqmT9x5kq/) | [رابط](https://www.facebook.com/reel/1508566001398434/) |
| 2026-12-28 11:25 | d11-3-teaser-wild-weather | Wild Weather / Documentary Teaser | [رابط](https://youtu.be/nvvwlKI20XU) | [رابط](https://www.instagram.com/reel/DhfY8pQi8FZ/) | [رابط](https://www.facebook.com/reel/1484236003333244/) |
| 2026-12-28 12:40 | c030-amazon-river-flow | Every Second the Amazon Pours 209,000 Tonnes of Water Into the Sea | [رابط](https://youtu.be/CUZmiBD4ISU) | [رابط](https://www.instagram.com/reel/DhfhiY2ISB0/) | [رابط](https://www.facebook.com/reel/1729705672151562/) |
| 2026-12-28 15:40 | 061-owl-neck | Owls Can't Move Their Eyes | [رابط](https://youtu.be/fPJ3nIy2H0s) | [رابط](https://www.instagram.com/reel/Dhf2Ii7tEVq/) | [رابط](https://www.facebook.com/reel/1524666136315266/) |
| 2026-12-28 16:12 | 13-the-moon | The Moon: Secrets of Our Closest Neighbour in Real NASA Images | [رابط](https://youtu.be/920SSP0biPw) | pending | pending |
| 2026-12-29 00:40 | 062-platypus-glow | Platypuses Glow Under UV Light | [رابط](https://youtu.be/ohnFhJwZHnA) | failed | [رابط](https://www.facebook.com/reel/1668692691662397/) |
| 2026-12-29 02:40 | 063-cats-sweet | Cats Can't Taste Sweet | [رابط](https://youtu.be/kL44ekBzfNs) | [رابط](https://www.instagram.com/reel/DhhBqOdBVGg/) | [رابط](https://www.facebook.com/reel/1723569362807007/) |
| 2026-12-29 04:40 | c031-oldest-tree | A Living Tree in California Is Older Than the Great Pyramid | [رابط](https://youtu.be/sY8pQDqQdFk) | [رابط](https://www.instagram.com/reel/DhhPZYgPhc6/) | [رابط](https://www.facebook.com/reel/1535368098489388/) |
| 2026-12-29 05:55 | d13-1-moment-the-moon | Look at the Moon Through Binoculars, and You Can See Its Scars | [رابط](https://youtu.be/OKBUjPqIYCM) | failed | [رابط](https://www.facebook.com/reel/1159155100272824/) |
| 2026-12-29 12:40 | c032-thundercloud-height | Some Thunderclouds Tower Twice as High as Everest | [رابط](https://youtu.be/QuUBheiWDes) | [رابط](https://www.instagram.com/reel/DhiGU9oOgz6/) | blocked |
| 2026-12-29 14:10 | d13-2-fact-the-moon | Many Living Things Keep Time by the Moon | [رابط](https://youtu.be/3rUZhhaMWr4) | [رابط](https://www.instagram.com/reel/DhiQoBfTAJ9/) | [رابط](https://www.facebook.com/reel/1519316666818730/) |
| 2026-12-29 15:40 | 064-dolphin-names | Dolphins Have Names | [رابط](https://youtu.be/wORlfAKx7dU) | [رابط](https://www.instagram.com/reel/Dhia7sWCvKz/) | [رابط](https://www.facebook.com/reel/1473478558297306/) |
| 2026-12-30 00:40 | 065-rats-laugh | Rats Laugh When You Tickle Them | [رابط](https://youtu.be/WTgCQqe5LsU) | failed | [رابط](https://www.facebook.com/reel/1204808198941238/) |
| 2026-12-30 02:40 | 066-pando-forest | One of the Largest Living Things Is a Forest | [رابط](https://youtu.be/U9Ks_2oAe6g) | [رابط](https://www.instagram.com/reel/DhjmdK2BAIk/) | blocked |
| 2026-12-30 04:40 | c033-ancient-starlight | You Can See Light That Left 2.5 Million Years Ago | [رابط](https://youtu.be/gxO0w5IIjD0) | [رابط](https://www.instagram.com/reel/Dhj0LyNhpgW/) | [رابط](https://www.facebook.com/reel/2691677794590580/) |
| 2026-12-30 08:10 | d13-3-teaser-the-moon | The Moon / Documentary Teaser | [رابط](https://youtu.be/FEXQYyOs5UM) | failed | [رابط](https://www.facebook.com/reel/1837756757331881/) |
| 2026-12-30 12:40 | c034-raindrop-shape | Raindrops Aren't Shaped Like Tears | [رابط](https://youtu.be/KUquU0eEElg) | failed | [رابط](https://www.facebook.com/reel/2269829817277991/) |
| 2026-12-30 15:40 | 067-olympus-mons | The Tallest Volcano in the Solar System | [رابط](https://youtu.be/OcctZOxJWPU) | [رابط](https://www.instagram.com/reel/Dhk_uRRMihO/) | [رابط](https://www.facebook.com/reel/1551704943444854/) |
| 2026-12-30 20:11 | 12-great-migrations | The Great Migrations: Epic Journeys of the Animal Kingdom | [رابط](https://youtu.be/tDYkC8QvK8Q) | pending | pending |
| 2026-12-31 00:40 | 068-great-red-spot | A Storm Bigger Than Earth | [رابط](https://youtu.be/2rQiGaUv7LY) | failed | [رابط](https://www.facebook.com/reel/1614925993995956/) |
| 2026-12-31 02:40 | 069-half-microbe | You're About Half Microbe | [رابط](https://youtu.be/ZqP-jvYha2Y) | failed | [رابط](https://www.facebook.com/reel/1894368235142667/) |
| 2026-12-31 04:40 | c035-insect-species | Most Insect Species Have Never Been Named | [رابط](https://youtu.be/2DzX4cZE5RY) | failed | [رابط](https://www.facebook.com/reel/1716781973522341/) |
| 2026-12-31 06:10 | d12-1-moment-great-migrations | Wildebeest Are Chasing Fresh Grass | [رابط](https://youtu.be/mCdcUiM7CGs) | [رابط](https://www.instagram.com/reel/DhmjSjYI_rz/) | [رابط](https://www.facebook.com/reel/1520730316686855/) |
| 2026-12-31 12:40 | c036-mantis-shrimp-colour | Mantis Shrimp Have 12 Colour Receptors but Struggle With Colours | [رابط](https://youtu.be/GQnfkAs3DhY) | failed | [رابط](https://www.facebook.com/reel/2151925425754069/) |
| 2026-12-31 15:40 | 070-glass-myth | Old Windows Don't Prove Glass Is Liquid | [رابط](https://youtu.be/L5-WEfJX678) | failed | [رابط](https://www.facebook.com/reel/4342364672721710/) |
| 2026-12-31 18:10 | d12-2-fact-great-migrations | On Christmas Island in the Indian Ocean, the Forest Floor Turns Red | [رابط](https://youtu.be/jvQ5Ps5Snrg) | failed | [رابط](https://www.facebook.com/reel/29341469978887001/) |
| 2027-01-01 00:40 | 071-bats-flight | The Only Mammals That Truly Fly | [رابط](https://youtu.be/P6trIPP0J10) | [رابط](https://www.instagram.com/reel/DhoiT2Nyk7T/) | [رابط](https://www.facebook.com/reel/1570948031591912/) |
| 2027-01-01 02:40 | 072-starfish-no-blood | Starfish Have No Blood | [رابط](https://youtu.be/AK_QbAFGQoE) | failed | [رابط](https://www.facebook.com/reel/1257290820567615/) |
| 2027-01-01 04:40 | c037-earth-layers | What You'd Pass Digging 6,371 Kilometres to Earth's Centre | [رابط](https://youtu.be/TRGE0EbhzM4) | failed | [رابط](https://www.facebook.com/reel/1187128967633365/) |
| 2027-01-01 11:25 | d12-3-teaser-great-migrations | The Great Migrations / Documentary Teaser | [رابط](https://youtu.be/j0TyxXeVh5o) | failed | [رابط](https://www.facebook.com/reel/3868159333323324/) |
| 2027-01-01 12:40 | c038-water-residence | Water Stays in the Air for Only About 9 Days | [رابط](https://youtu.be/REup8KE5YP4) | [رابط](https://www.instagram.com/reel/Dhp0tK2nX6b/) | [رابط](https://www.facebook.com/reel/1211340998215164/) |
| 2027-01-01 15:40 | 073-emperor-penguin-dive | Penguins Dive Deeper Than Submarines Once Did | [رابط](https://youtu.be/Nd46DSO0Khg) | failed | [رابط](https://www.facebook.com/reel/1199883516107092/) |
| 2027-01-01 16:18 | 15-human-body-incredible-machine | The Human Body: The Incredible Machine Inside You | [رابط](https://youtu.be/KsuzmtO1EeU) | pending | pending |
| 2027-01-02 00:40 | 074-strawberry-not-berry | Strawberries Aren't Berries | [رابط](https://youtu.be/3ClNpSnFY74) | [رابط](https://www.instagram.com/reel/DhrHGrqBFr0/) | [رابط](https://www.facebook.com/reel/2273326446934146/) |
| 2027-01-02 02:40 | 075-peregrine-falcon | The Fastest Animal on Earth | [رابط](https://youtu.be/44yLp6B97pI) | [رابط](https://www.instagram.com/reel/DhrU11glAvF/) | [رابط](https://www.facebook.com/reel/1383911407130501/) |
| 2027-01-02 04:40 | c039-highest-flying-birds | A Vulture Once Hit a Plane 11,300 Metres Up | [رابط](https://youtu.be/JyHSmJZ4qH0) | failed | [رابط](https://www.facebook.com/reel/1146236758417095/) |
| 2027-01-02 05:55 | d15-1-moment-human-body-incredible-machine | Your First Line of Defence Is Your Skin, Your Body's Largest Organ | [رابط](https://youtu.be/1guGzPqcJ_A) | [رابط](https://www.instagram.com/reel/DhrrKTfJ-6D/) | [رابط](https://www.facebook.com/reel/1943264650426489/) |
| 2027-01-02 12:40 | c040-venus-hotter-than-mercury | Venus Is Hotter Than Mercury, Though Farther From the Sun | [رابط](https://youtu.be/ueY2jRwh7Y0) | failed | [رابط](https://www.facebook.com/reel/1539106131560806/) |
| 2027-01-02 14:10 | d15-2-fact-human-body-incredible-machine | An Adult Skeleton Has 206 Bones | [رابط](https://youtu.be/9_AnnWK1-tE) | failed | [رابط](https://www.facebook.com/reel/1171004155568584/) |
| 2027-01-02 15:40 | 076-sound-in-water | Sound Travels 4 Times Faster in Water | [رابط](https://youtu.be/FX0yB_SWX30) | [رابط](https://www.instagram.com/reel/DhsuG5GgKcC/) | [رابط](https://www.facebook.com/reel/1793596045458557/) |
