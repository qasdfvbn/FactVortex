"""Owner's expansion pack (24 Shorts, ids 035-058) -> content/queue/*.json.

Each narration is split into sentence beats; scene prompts come from the pack's animation
notes plus the sentence. 035 (octopus) is produced by the cinematic engine instead
(content/cinematic/), and 049 (Venus day) is held because Short 003 already covered it."""
import json
import re
from pathlib import Path

Q = Path(__file__).parent / "queue"
HOLD = {"049-venus-rotation": "duplicate of published 003-venus-day",
        "035-octopus-three-hearts": "made by the cinematic engine (content/cinematic/)"}

P = [
("036-jellyfish-no-brain", "The Animal Without a Brain", "NO BRAIN. STILL ALIVE.", "a glowing translucent jellyfish",
 "This animal has no heart, no bones, and no centralized brain. Yet jellyfish have survived for hundreds of millions of years. Instead of a brain, they use networks of nerves to detect changes around them and coordinate movement. Their bodies pulse to move through the ocean. Some species can even detect light. Life doesn't always need a brain to be extraordinary.",
 "Pulsating jellyfish, moving tentacles, transparent anatomy, glowing nerve network, light detection.", "Smithsonian Ocean: Jellyfish and Comb Jellies"),
("037-immortal-jellyfish", "The Jellyfish That Reverses Aging", "REVERSE AGING", "a tiny transparent jellyfish with a red core",
 "What if growing old wasn't permanent? A tiny jellyfish called Turritopsis dohrnii can reverse part of its life cycle. Under certain conditions, an adult transforms back into an earlier stage called a polyp. From there, it can produce new jellyfish. It can still die from disease or predators, but its unusual ability challenges everything we expect about aging.",
 "Adult jellyfish transforming into a polyp, cellular reorganization, new jellyfish emerging.", "American Museum of Natural History: The Immortal Jellyfish"),
("038-crow-human-faces", "Crows Remember Human Faces", "IT REMEMBERS YOU", "a clever glossy black crow",
 "A crow might remember your face for years. Researchers discovered that American crows can recognize people associated with danger. Even more surprising, other crows can learn about those people through social interactions. The information spreads beyond the birds that experienced the original threat. So when a crow watches you, it may be doing much more than looking for food.",
 "Crow head tracking, human silhouettes, memory visualization, flock communication.", "University of Washington: Marzluff et al., crows and human faces (2010, 2012)"),
("039-gecko-feet", "How Geckos Walk on Ceilings", "DEFYING GRAVITY", "a bright green gecko with big eyes",
 "A gecko can run across a ceiling without glue or suction cups. Its secret is hidden inside its toes. Millions of microscopic hair-like structures get extremely close to surfaces, creating tiny molecular attractions. Individually, these forces are weak. Together, they're strong enough to support the gecko's weight. Nature invented an extraordinary adhesive long before humans did.",
 "Gecko climbing, microscopic toe structures, molecular attraction, ceiling movement.", "Autumn et al. (2000, 2002), Nature/PNAS: gecko setae and van der Waals adhesion"),
("040-frozen-frog", "The Frog That Freezes Solid", "FROZEN ALIVE", "a small brown wood frog",
 "During winter, a wood frog can survive with much of the water in its body frozen. Its heart stops beating, and it stops breathing. Special substances, including glucose, help protect its cells from freezing damage. When temperatures rise, the ice melts, its heart starts again, and the frog returns to normal activity. For this animal, winter is an incredible biological shutdown.",
 "Snowfall, ice forming, protected cells, heartbeat stopping and restarting.", "National Park Service: Wood Frog (Denali)"),
("041-axolotl-regeneration", "Axolotls Can Regrow Body Parts", "REGROWS LIMBS", "a smiling pink axolotl with feathery gills",
 "Imagine losing an arm and growing it back. Axolotls can regenerate entire limbs, including bones, muscles, nerves, and skin. After an injury, cells gather near the damaged area and form a structure called a blastema. These cells help rebuild the missing limb. Scientists study axolotls because their remarkable biology could reveal new secrets about healing.",
 "Axolotl swimming, non-graphic limb regeneration, cell growth, reconstructed limb.", "National Institutes of Health: axolotl limb regeneration research"),
("042-electric-eel", "A Fish That Makes Its Own Electricity", "LIVING BATTERY", "a long dark electric eel crackling with blue sparks",
 "An electric eel is basically a swimming battery. Specialized cells called electrocytes work together to generate powerful electrical discharges. Some species can produce more than 800 volts. The electricity helps them hunt, defend themselves, and sense their surroundings. Thousands of tiny biological batteries working together inside one extraordinary animal.",
 "Electric eel swimming, electrocytes activating, electrical field spreading through water.", "de Santana et al. (2019), Nature Communications: Electrophorus voltai, 860 V; Smithsonian National Zoo"),
("043-chameleon-color", "The Truth About Chameleon Colors", "NOT JUST CAMOUFLAGE", "a colorful panther chameleon",
 "Chameleons don't change color only to hide. They also use color to communicate, respond to temperature, and display their physical condition. In some species, microscopic crystals in their skin change how light is reflected. By adjusting the spacing between those crystals, the animal can produce different colors. It's not just camouflage. It's living optical technology.",
 "Walking chameleon, shifting colors, microscopic crystal lattice, reflected wavelengths.", "Teyssier et al. (2015), Nature Communications, University of Geneva: photonic crystals in chameleons"),
("044-lyrebird-mimic", "The Bird That Mimics Machines", "NATURE'S SOUND RECORDER", "a superb lyrebird with a lace-like tail",
 "The superb lyrebird can imitate an astonishing variety of sounds. Its vocal abilities allow it to reproduce the calls of other birds with incredible accuracy. Some captive individuals have even copied human-made sounds. Male lyrebirds combine these vocal performances with elaborate dances to attract mates. Imagine a bird that turns its entire environment into a musical performance.",
 "Lyrebird dancing, tail spreading, animated sound waves, visual sound comparisons.", "Australian Museum: Superb Lyrebird"),
("045-brain-energy", "Your Brain Runs on 20 Watts", "ONLY 20 WATTS", "a glowing friendly cartoon human brain",
 "Your brain performs an incredible amount of work using roughly 20 watts of power. That's comparable to a small light bulb. Billions of neurons communicate through electrical and chemical signals, allowing you to think, move, remember, and dream. Yet the brain consumes a surprisingly large share of your body's resting energy. You're carrying one of nature's most remarkable information-processing systems inside your skull.",
 "Transparent head, neurons firing, light bulb comparison, energy flow.", "Raichle & Gusnard (2002), PNAS: appraising the brain's energy budget (~20% of resting energy, ~20 W)"),
("046-bone-remodeling", "Your Bones Are Constantly Rebuilding", "LIVING SKELETON", "a friendly cartoon skeleton",
 "Your skeleton isn't a permanent structure. It's alive and constantly rebuilding itself. Specialized cells called osteoclasts remove old bone, while osteoblasts build new bone in its place. This process helps repair microscopic damage and adapt your skeleton to physical stress. The bones supporting you today are continually changing, even when you're standing completely still.",
 "Human skeleton, microscopic bone structure, animated bone-remodeling cells.", "NIH National Institute of Arthritis and Musculoskeletal and Skin Diseases: bone remodeling"),
("047-eye-blind-spot", "Why Your Brain Has a Blind Spot", "YOU CAN'T SEE THIS", "a big cartoon human eye",
 "There's a small part of your visual field that you physically cannot see. It's where the optic nerve leaves your eye, and there are no light-detecting cells there. Normally, your brain fills in the missing information using surrounding details and input from your other eye. Your vision feels complete, even though part of the picture is missing.",
 "Eye cross-section, optic nerve, blind spot demonstration, brain filling visual gap.", "National Eye Institute: How the eyes work"),
("048-dna-length", "Your DNA Is Surprisingly Long", "2 METERS INSIDE A CELL", "a glowing DNA double helix",
 "Inside most of your body's nucleated cells is roughly two meters of DNA. But the nucleus holding it is only a few micrometers across. DNA fits because it wraps around proteins and folds into highly organized structures. It's an extraordinary system for packing biological information into a microscopic space. Your cells are tiny, but the instructions inside them are enormous.",
 "Cell zoom, nucleus, chromosome unfolding, DNA wrapping around histones.", "National Human Genome Research Institute: Chromatin; Histone"),
("049-venus-rotation", "Venus Has an Extremely Long Day", "DAY LONGER THAN YEAR", "a small astronaut",
 "Venus takes about 243 Earth days to complete one rotation relative to the stars.", "Venus rotating.", "NASA Venus Facts"),
("050-mars-blue-sunset", "Mars Has Blue Sunsets", "BLUE SUNSET", "a small rover on Mars",
 "On Earth, sunsets often turn red and orange. But on Mars, the sky near the setting Sun can appear blue. Fine dust in the Martian atmosphere scatters light differently from Earth's atmosphere. NASA rovers have photographed this strange phenomenon from the surface. On another planet, even something as familiar as a sunset becomes completely alien.",
 "Martian landscape, descending Sun, atmospheric dust, blue light scattering.", "NASA: Curiosity and Perseverance blue sunsets on Mars"),
("051-diamond-rain", "It May Rain Diamonds on Other Planets", "DIAMOND RAIN?", "the ice giant planet Neptune",
 "Deep inside planets like Neptune and Uranus, diamonds might form under extreme pressure. Laboratory experiments suggest that carbon-rich materials can separate and produce tiny diamonds under conditions similar to those inside ice giants. These diamonds could sink deeper into the planets. Scientists are still investigating the idea, but the weather inside distant worlds may be stranger than anything on Earth.",
 "Ice giant cutaway, compression, carbon atoms forming crystals, hypothetical diamond descent.", "SLAC National Accelerator Laboratory: diamond rain experiments (Kraus et al. 2017; He et al. 2022)"),
("052-moon-moving-away", "The Moon Is Moving Away", "GOODBYE MOON", "the Moon and the Earth",
 "The Moon is slowly moving away from Earth at about 3.8 centimeters every year. Scientists measure this using laser pulses reflected by equipment left on the lunar surface. The movement is connected to gravitational interactions between Earth and the Moon, especially tides. You won't notice the difference in your lifetime, but over millions of years, the Earth-Moon system changes dramatically.",
 "Earth tides, lunar orbit expanding, laser ranging, animated timeline.", "NASA: Lunar Laser Ranging; Apollo retroreflectors"),
("053-time-dilation", "Time Moves Differently in Space", "TIME IS NOT CONSTANT", "a GPS satellite orbiting Earth with a glowing clock",
 "Time doesn't pass at exactly the same rate everywhere. According to Einstein's relativity, motion and gravity affect how quickly clocks tick. GPS satellites experience both effects, and their clocks must be corrected to keep navigation accurate. Without relativity, the technology guiding your everyday journeys would gradually become unreliable. Time is stranger than it seems.",
 "Earth and satellites, synchronized clocks diverging, spacetime visualization.", "NIST: time and relativity; Ashby (2003), Living Reviews in Relativity: Relativity in GPS"),
("054-antarctica-desert", "Antarctica Is a Desert", "WORLD'S BIGGEST DESERT", "a penguin standing on a vast ice sheet",
 "The largest desert on Earth isn't the Sahara. It's Antarctica. Deserts are defined by how little precipitation they receive, not how hot they are. Much of Antarctica gets extremely little snowfall each year. Despite containing enormous amounts of frozen water, it's one of the driest places on the planet. A desert made of ice.",
 "Sahara transforming into Antarctica, precipitation comparison, ice sheet aerial view.", "British Antarctic Survey: Antarctic climate"),
("055-water-triple-point", "Water Can Boil and Freeze Together", "BOIL AND FREEZE", "a glass chamber with ice, water and vapor",
 "Under very specific conditions, solid ice, liquid water, and water vapor can coexist in equilibrium. Scientists call this the triple point. It happens at a particular combination of temperature and pressure. Change those conditions, and one state becomes more stable than the others. Something as ordinary as water can reveal some extraordinary physics.",
 "Transparent vacuum chamber, ice crystals, liquid bubbles, animated phase diagram.", "NIST: triple point of water (0.01 °C, 611.657 Pa)"),
("056-earth-magnetic-shield", "The Earth Has a Hidden Magnetic Shield", "INVISIBLE SHIELD", "planet Earth with glowing magnetic field lines",
 "Earth is surrounded by an invisible magnetic field that helps protect us from charged particles coming from the Sun. When some of these particles interact with gases in our upper atmosphere, they produce beautiful auroras. The magnetic field is generated mainly by moving electrically conductive material inside Earth's outer core. Our planet has a natural shield powered from within.",
 "Earth cutaway, flowing outer core, magnetic field lines, solar particles, auroras.", "NASA: Earth's magnetosphere"),
("057-roman-concrete", "Ancient Romans Made Remarkable Concrete", "2,000 YEARS STRONG", "an ancient Roman builder",
 "Some ancient Roman concrete structures have survived for nearly two thousand years. Researchers studying certain Roman concrete mixtures discovered lime-rich fragments that may help seal cracks when water enters. Modern experiments suggest this process could inspire more durable construction materials. An ancient building technique may still have something to teach modern engineers.",
 "Roman architecture, concrete cross-section, crack formation, mineral growth sealing cracks.", "Seymour et al. (2023), Science Advances (MIT): hot mixing and self-healing Roman concrete"),
("058-underground-fungal-networks", "Some Trees Share Resources Underground", "HIDDEN FOREST NETWORK", "an old oak tree with glowing roots",
 "Beneath a forest floor, fungal threads can connect with the roots of multiple plants. These partnerships are called mycorrhizae. Fungi can help plants obtain nutrients, while plants provide carbon compounds made through photosynthesis. Researchers are still investigating how much material moves between connected plants. Beneath the trees, an entire hidden ecosystem is at work.",
 "Forest camera descending underground, roots, growing fungal threads, nutrient exchange.", "Karst et al. (2023), Nature Ecology & Evolution: positive citation bias and overinterpreted results in common mycorrhizal network research"),
]


def beats(text, animation, thumb):
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    hints = [h.strip() for h in animation.rstrip(".").split(",")]
    out = []
    for i, s in enumerate(sents):
        num = re.search(r"\d[\d,.]*\s+[A-Za-z]+", s)
        words = sorted(re.findall(r"[A-Za-z][A-Za-z-]+", s), key=len, reverse=True)
        kw = thumb if i == 0 else (num.group(0) if num else (words[0] if words else "")).upper()
        out.append({"text": s, "keyword": kw,
                    "scene": f"{hints[min(i, len(hints) - 1)]}; {s}"})
    return out


def main():
    n = 0
    for sid, title, thumb, char, text, anim, src in P:
        if sid in HOLD:
            continue
        b = beats(text, anim, thumb)
        b[-1]["text"] += " Follow for one strange fact a day."
        data = {"id": sid, "title": title, "thumbnail_text": thumb.split()[:3], "character": char, "beats": b,
                "description": text.split(". ")[0] + ".\n\nFollow Fact Vortex for one strange fact a day. 🌀",
                "tags": [w for w in title.lower().split() if len(w) > 3][:4] + ["science facts", "facts", "shorts"],
                "sources": [src]}
        (Q / f"{sid}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
        n += 1
    print(n, "scripts queued;", "held:", HOLD)


if __name__ == "__main__":
    main()
