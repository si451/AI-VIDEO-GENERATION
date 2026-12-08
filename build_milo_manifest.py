import json

# Define the complete, verbatim story segmented into 5 chapters with ~7.5s pacing (~11-14 words per scene)
# Character Bible:
# Milo: Adorable tiny warm-grey baby mouse, big pink round ears, shiny black eyes, tiny blue scarf/vest, sweet sleepy smile.
# Max: Gentle big brother mouse, honey-brown fur, cozy cream knitted turtleneck sweater, warm protective smile.

chapters_data = [
    {
        "chapter_num": 1,
        "title": "The Cozy Mouse Hole & Max's Funny Snore",
        "theme": "Milo and his big brother Max live in a cozy bedroom wall, but Max's snoring makes Milo dream of finding his own quiet room",
        "scenes": [
            {
                "dialogue": "Milo the mouse lived with his big brother Max.",
                "prompt": "Milo a tiny cute baby mouse with soft grey fur and big pink ears sitting happily next to his brother Max, 3D Disney Pixar style, cozy warm home, cinematic lighting",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "They had the coziest mouse hole tucked away inside a warm bedroom wall.",
                "prompt": "Cozy miniature mouse hole carved inside a wooden bedroom wall with soft fairy lights and warm golden glow, 3D Disney Pixar style, miniature interior design",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "It was small but warm and comfy, and they slept snuggled up in little beds made of the softest silkiest wool.",
                "prompt": "Two tiny miniature wooden mouse beds lined with fluffy soft pastel wool blankets and tiny pillows, 3D Disney Pixar style, cozy bedroom interior, soft lighting",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "Max had chosen it long ago when they were looking for somewhere safe to live.",
                "prompt": "Max the big brother mouse in a cream sweater pointing proudly at their cozy warm home, 3D Disney Pixar style, friendly warm expression, soft glow",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "This was perfect, he said. It was a bedroom wall in a house that belonged to a gentle human family.",
                "prompt": "Warm childhood bedroom viewed from mouse level at the baseboard, peaceful night atmosphere with soft ambient moonlight, 3D Disney Pixar style",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "So it was quiet and peaceful, especially at night when the house grew still.",
                "prompt": "Moonlight softly streaming through bedroom window onto cozy floor, calm peaceful nighttime, 3D Disney Pixar style, serene tranquil ambiance",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "Tucked up in their beds in the mouse hole, Max and Milo enjoyed long nights of deep dreamy sleep.",
                "prompt": "Close-up of Milo the baby mouse fast asleep with a sweet smile under a miniature knitted quilt, 3D Disney Pixar style, bedtime peace, warm lamp glow",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "They dreamed of cheese most of the time, especially yummy cheddar cheese, which was Milo's favorite.",
                "prompt": "Milo dreaming of glowing golden cheese wedges floating in a dreamy starry sky, 3D Disney Pixar style, whimsical fantasy dream, soft pastel sparkles",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Usually, Max and Milo both slept so well. But there was only one problem.",
                "prompt": "Milo waking up in bed with wide curious eyes, blinking sleepily in the dark, 3D Disney Pixar style, cute expressive face, warm shadows",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Max was a snorer! On some nights, Milo would wake up from a wonderful dream of cheese and hear Max snoring.",
                "prompt": "Max the big brother mouse sleeping deeply on his back, mouth open snoring gently with little Zzz bubbles, 3D Disney Pixar style, humorous cozy scene",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "Sometimes it was a funny snuffling sound, and sometimes it sounded like he was chuckling to himself.",
                "prompt": "Close-up of Max smiling in his sleep, his whiskers twitching as he lets out a quiet snuffle, 3D Disney Pixar style, adorable character expression",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "Max made some very funny noises. Milo didn't mind it that much when his brother snored.",
                "prompt": "Milo sitting up in his wool bed with big round ears perked up, listening with an amused curious expression, 3D Disney Pixar style, soft warm lighting",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Except when it woke him up right in the middle of an especially delicious dream.",
                "prompt": "Milo looking playfully frustrated, rubbing his eyes with his tiny paws, adorable cute baby mouse, 3D Disney Pixar style, cozy nighttime bed",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Occasionally, he wished he had his own mouse hole where nothing would ever bother him.",
                "prompt": "Milo daydreaming looking up at the ceiling, imagining a quiet peaceful private bedroom, 3D Disney Pixar style, thoughtful sweet expression",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "A place where he could enjoy endless, uninterrupted dreams of delicious cheddar cheese.",
                "prompt": "Magical whimsical scene of Milo floating among fluffy cheese-shaped clouds in a starry purple night sky, 3D Disney Pixar style, dreamy fantasy",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "So one morning, Milo made a big decision over a breakfast of toasted breadcrumbs.",
                "prompt": "Milo and Max sitting at a tiny thimble table eating crunchy golden breadcrumbs for breakfast, morning sunlight, 3D Disney Pixar style, cute miniature dining",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "He told Max what he was going to do. 'It's time for me to find my own mouse hole,' said Milo.",
                "prompt": "Milo standing tall on his hind legs talking enthusiastically with paws outstretched, 3D Disney Pixar style, determined brave little mouse, morning kitchen glow",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "'After all, I'm nearly grown up! Too grown up to share a hole with my brother.'",
                "prompt": "Close-up of Milo puffing his tiny chest proudly, looking very serious and grown up, 3D Disney Pixar style, humorous cute expression",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "'I am going to explore the house and look for a new place to sleep at night.'",
                "prompt": "Milo pointing toward the doorway of the mouse hole into the wide house, adventurous spirit, 3D Disney Pixar style, dynamic lighting",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Max smiled. It was so like his little brother, always wanting to try things on his own and be more grown up.",
                "prompt": "Max smiling affectionately with kind gentle eyes, looking fondly at his little brother, 3D Disney Pixar style, heartwarming family warmth",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "He wished Milo good luck. 'But remember,' said Max, 'there will always be a bed for you here.'",
                "prompt": "Max gently patting Milo on the head with a caring elder brother smile, 3D Disney Pixar style, emotional touching moment, soft warm morning light",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "After breakfast, the two mice hugged goodbye, and Milo set off on his grand adventure.",
                "prompt": "Milo and Max sharing a warm loving hug in the cozy doorway of their mouse hole, 3D Disney Pixar style, heartwarming family scene",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "He felt so grown up, stepping bravely out into the big house all by himself.",
                "prompt": "Milo standing at the threshold of the baseboard looking out at the vast room, tiny brave silhouette, 3D Disney Pixar style, cinematic adventure framing",
                "motion": "zoom_in_slow"
            }
        ]
    },
    {
        "chapter_num": 2,
        "title": "The Living Room Adventure & The Flashing TV",
        "theme": "Milo ventures into the living room, makes a feather bed behind the couch, but the flashing television keeps him awake",
        "scenes": [
            {
                "dialogue": "Milo left the mouse hole and scuttled happily across the soft bedroom carpet.",
                "prompt": "Milo the tiny mouse scampering across a plush colorful carpet with an excited joyful smile, 3D Disney Pixar style, playful ground-level perspective",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "The bedroom belonged to a human child of four or five years old, so there were toys all over the floor.",
                "prompt": "Vast carpet littered with giant colorful wooden blocks, teddy bears, and toy airplanes from mouse perspective, 3D Disney Pixar style, imaginative world",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo had to find his way through a giant maze of colorful building blocks and shiny toy cars.",
                "prompt": "Milo peering around the wheel of a bright red toy race car surrounded by giant wooden alphabet blocks, 3D Disney Pixar style, toy story aesthetic",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "'What a mess,' thought Milo. Personally, he liked to keep his space nice and clean.",
                "prompt": "Milo shaking his head with tiny hands on his hips, looking disapprovingly at scattered toys, cute tidy mouse, 3D Disney Pixar style",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "It was something his brother had taught him: always tidy up your room.",
                "prompt": "Flashback memory of Max showing baby Milo how to sweep up tiny crumbs with a straw broom, 3D Disney Pixar style, nostalgic soft golden glow",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Well, never mind, thought Milo. It didn't matter, especially as he was leaving the bedroom anyway.",
                "prompt": "Milo shrugging his tiny shoulders cheerfully and scurrying toward the bedroom door, 3D Disney Pixar style, carefree joyful motion",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "He scurried through the maze of toys, then continued down the hallway toward the stairs.",
                "prompt": "Long polished hallway from mouse eye level, Milo trotting down the wooden baseboard, 3D Disney Pixar style, perspective depth of field",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "He crept down the stairs, all the way down to the living room.",
                "prompt": "Milo carefully hopping down giant polished wooden stair steps, tiny cute paws landing softly, 3D Disney Pixar style, miniature scaling",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "This room was bright and clean, with a beautiful wooden floor.",
                "prompt": "Spacious sunlit living room with glowing oak wood floors and a plush sofa, seen from mouse perspective, 3D Disney Pixar style, warm cinematic light",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "When Milo walked across it, his tiny paws went click, click, click against the smooth wood.",
                "prompt": "Close-up of Milo's little pink paws tiptoeing across glossy hardwood floor reflecting like a mirror, 3D Disney Pixar style, crisp charming detail",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "And there, hidden right behind the big sofa, was a spacious, empty mouse hole!",
                "prompt": "A neat arch-shaped opening in the baseboard behind the shadow of a comfy sofa, inviting cozy hideaway, 3D Disney Pixar style, discovery moment",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo smiled when he saw it. 'Yes!' he decided. 'This will be my wonderful new home.'",
                "prompt": "Milo with eyes sparkling in delight, clapping his tiny paws together in front of the new hole, 3D Disney Pixar style, happy proud expression",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "He spent the whole afternoon decorating and making a comfy bed out of soft feathers he found in the sofa cushion.",
                "prompt": "Milo carrying a fluffy white down feather larger than himself, arranging it inside his new wooden nook, 3D Disney Pixar style, hardworking little mouse",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "Soon it was nighttime. Milo usually went to bed early, at around seven o'clock, like most sensible mice.",
                "prompt": "Twilight falling outside the living room window, purple and navy sky, cozy room growing dim, 3D Disney Pixar style, peaceful evening transition",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "So just before seven, Milo settled down happily into his soft, feathery bed.",
                "prompt": "Milo nestled deep inside a nest of pure white soft feathers, curled up like a little ball, 3D Disney Pixar style, cozy sleepy bedtime bliss",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Usually his brother Max tucked him in and said good night. It felt a little strange not having Max there.",
                "prompt": "Milo looking at the empty space beside his feather nest, touching the blanket thoughtfully, 3D Disney Pixar style, gentle subtle loneliness",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "But Milo reminded himself that he was a big mouse now. He was almost grown up, so he didn't need tucking in.",
                "prompt": "Milo giving a determined brave nod, pulling the feather up to his chin, 3D Disney Pixar style, sweet independent little character",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Besides, he would go visit Max tomorrow and tell him all about his grand new home.",
                "prompt": "Milo smiling happily with eyes closed, imagining telling stories to his brother, 3D Disney Pixar style, warm comforting dreaminess",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Milo closed his eyes, feeling very tired now, and looked forward to a peaceful night of sleep.",
                "prompt": "Extreme close-up of Milo's peaceful sleeping face, long eyelashes resting, soft breathing, 3D Disney Pixar style, calming bedtime aesthetic",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "But just as he was starting to drift off, he heard a strange, loud sound outside his mouse hole.",
                "prompt": "Milo's ears twitching awake, one eye popping open with a surprised startled look in the dim room, 3D Disney Pixar style, expressive facial animation",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "It was like voices and booming music, all mixed together in a loud commotion.",
                "prompt": "Shadows vibrating with flashing bright lights outside the mouse hole entrance, 3D Disney Pixar style, dramatic humorous contrast",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "'Oh no,' thought Milo. 'This is even louder than Max's snoring!'",
                "prompt": "Milo sitting up in his feather bed rubbing his sleepy eyes with both paws, looking exasperated, 3D Disney Pixar style, cute bedtime comedy",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "He got out of bed and crept outside the hole to see what on earth was going on.",
                "prompt": "Milo tiptoeing carefully to the edge of the sofa shadow, peeking his little snout out into the illuminated room, 3D Disney Pixar style",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "The human family were sitting on the sofa chatting, and on the opposite wall was a giant television screen.",
                "prompt": "A huge television glowing brightly on the living room wall, showing colorful fast-moving cartoon pictures, mouse perspective, 3D Disney Pixar style",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "The screen was full of flashing, moving pictures and making all kinds of booming sounds.",
                "prompt": "Vibrant blue and magenta light from the TV reflecting across the living room floor, dynamic illumination, 3D Disney Pixar style, high contrast",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo sighed. He couldn't sleep here tonight with all these flashing lights and noise. He would have to try another room.",
                "prompt": "Milo shaking his head with a tired little sigh, turning around to pack his tiny journey, 3D Disney Pixar style, sympathetic sleepy protagonist",
                "motion": "tilt_down_slow"
            }
        ]
    },
    {
        "chapter_num": 3,
        "title": "The Kitchen Pantry & The Clattering Pots",
        "theme": "Milo heads to the kitchen, makes a paper towel nest behind the fridge with delicious cheese smells, but dishes start clattering",
        "scenes": [
            {
                "dialogue": "So he scurried across the living room floor, all the way into the kitchen.",
                "prompt": "Milo running briskly under the kitchen archway, paws pattering quickly, 3D Disney Pixar style, cute scampering movement",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "This room had black and white floor tiles laid out like a giant chessboard.",
                "prompt": "Milo standing on a glossy black and white checkerboard tiled floor that stretches out like a giant chess arena, 3D Disney Pixar style, stylish graphic layout",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo's little paws went tap, tap, tap as he scuttled across the shiny floor.",
                "prompt": "Close-up of Milo's feet tapping rhythmically across ceramic tiles, tiny playful reflections below, 3D Disney Pixar style, tactile detail",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "He searched along the baseboard until he found a cozy gap in the wall, tucked right behind the refrigerator.",
                "prompt": "A warm shadowed nook beside the shiny stainless steel refrigerator, glowing with soft ambient warmth, 3D Disney Pixar style, cozy hiding place",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo settled happily into the new mouse hole. It was nice and warm back here.",
                "prompt": "Milo sitting comfortably in the warm alcove behind the fridge, rubbing his tummy with a satisfied grin, 3D Disney Pixar style, cozy atmosphere",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "Best of all, he could smell all the lovely cooking aromas drifting through the air.",
                "prompt": "Milo closing his eyes and tilting his head up, his little pink whiskers twitching as wavy golden scent trails float around him, 3D Disney Pixar style",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "His whiskers twitched as he sniffed the air with its rich, cheesy aroma. 'Mmm,' he thought. 'Delicious!'",
                "prompt": "Close-up of Milo's twitching nose and smiling mouth, smelling melted cheese and toasted bread, 3D Disney Pixar style, charming animation expression",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "He would be quite happy here, surrounded by delicious smells all night long.",
                "prompt": "Milo resting peacefully surrounded by miniature rolls of kitchen parchment and warm kitchen ambiance, 3D Disney Pixar style, soothing warmth",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "After making himself a soft bed out of clean kitchen paper towel, Milo curled up ready to sleep.",
                "prompt": "Milo rolling up inside a crisp white textured kitchen paper towel, making a snug little sleeping bag, 3D Disney Pixar style, clever miniature crafting",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "He let out a big, squeaky yawn and closed his heavy little eyes.",
                "prompt": "Milo letting out an adorable wide squeaky yawn, hands stretching out, eyes squeezed shut sleepily, 3D Disney Pixar style, contagious sleepy cuteness",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "But just as he could feel himself nodding off, he heard another loud noise!",
                "prompt": "Milo startled awake again, ears standing straight up in shock, 3D Disney Pixar style, comedic timing, cute wide eyes",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "It sounded like clinking and clanking, mixed with a great rushing gush of water.",
                "prompt": "Metallic pots and silver spoons clattering dramatically in the sink above, cartoon soundwave vibrations, 3D Disney Pixar style, dynamic lighting",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "'What on earth could it be?' thought Milo, getting up to investigate.",
                "prompt": "Milo creeping cautiously out from behind the fridge, peeking up toward the towering kitchen counter, 3D Disney Pixar style, low angle curiosity",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Standing by the kitchen sink was the man of the house, wearing bright yellow rubber gloves.",
                "prompt": "Tall human standing at the kitchen sink wearing bright yellow dishwashing gloves with soapy suds flying everywhere, mouse perspective, 3D Disney Pixar style",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "He was washing a mountain of pots and pans, clanking them together under the running faucet.",
                "prompt": "Shiny stainless steel pots splashing soapy water with loud clanking suds, viewed from below, 3D Disney Pixar style, lively kitchen scene",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "'Oh dear,' thought Milo. 'How could anyone sleep with all this clinking and clanging, not to mention the gushing water?'",
                "prompt": "Milo holding his paws over his big pink ears, grimacing adorably at the noisy kitchen sink, 3D Disney Pixar style, expressive character acting",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "He would have to keep looking. There simply had to be a quiet room somewhere in this big house.",
                "prompt": "Milo scurrying out of the noisy kitchen toward the peaceful hallway, determined to find quiet, 3D Disney Pixar style, cinematic composition",
                "motion": "pan_left_slow"
            }
        ]
    },
    {
        "chapter_num": 4,
        "title": "The Quiet Bathroom & The Rushing Shower",
        "theme": "Milo realizes the humans are all downstairs, climbs to the peaceful upstairs bathroom, but the shower bursts into a waterfall",
        "scenes": [
            {
                "dialogue": "Then Milo had a clever idea! It was the humans who were making all the noise tonight.",
                "prompt": "Milo with a tiny glowing lightbulb idea above his head, pointing his finger up smartly, 3D Disney Pixar style, cute inventive moment",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "They all seemed to be downstairs, watching television in the living room and washing up in the kitchen.",
                "prompt": "Cross-section architectural illustration showing noisy warm downstairs and quiet dark upstairs, 3D Disney Pixar style, storybook illustration",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "If the humans were downstairs, then Milo should go upstairs! There at last he would find peace and quiet.",
                "prompt": "Milo gazing up the tall grand staircase with hopeful gleaming eyes, 3D Disney Pixar style, determined miniature traveler",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "So Milo sleepily climbed the stairs, yawning with each heavy little step.",
                "prompt": "Milo pulling himself up a tall carpeted stair step with a sleepy yawn, tiny legs working hard, 3D Disney Pixar style, heartwarming effort",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "The stair carpet felt so, so soft under his paws. It would be nice, thought Milo, to curl up and sleep right here.",
                "prompt": "Milo sinking his paws into deep fluffy blue stair carpet, resting his chin on the step for a moment, 3D Disney Pixar style, tactile softness",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "But he kept going, all the way to the top of the stairs and down the silent hallway.",
                "prompt": "Milo reaching the top landing of the stairs, a dark peaceful upstairs corridor bathed in moonlight, 3D Disney Pixar style, nighttime serenity",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "He trotted down the hall until he got to the bathroom. It was dark, cozy, and completely silent.",
                "prompt": "Milo slipping quietly under the bathroom door into a tranquil tiled room with silver moonlight, 3D Disney Pixar style, peaceful calm ambiance",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "He couldn't hear a single noise. 'Thank goodness,' thought Milo with relief.",
                "prompt": "Milo placing a paw over his chest letting out a relieved sigh in the peaceful quiet room, 3D Disney Pixar style, relaxed expression",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "He began searching around the bathroom baseboards for a safe mouse hole.",
                "prompt": "Milo exploring along shiny seafoam green bathroom wall tiles, looking behind ceramic fixtures, 3D Disney Pixar style, clean aesthetic",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Luckily, he soon found the perfect spot, hidden right behind a wicker basket full of fluffy towels.",
                "prompt": "A woven wicker laundry basket overflowing with soft pastel towels, with a tiny secret nook behind it, 3D Disney Pixar style, cozy secret hideout",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "The hole was small, and Milo could only just squeeze in. But this would do wonderfully for tonight.",
                "prompt": "Milo gently wiggling his cute chubby tummy into the narrow cozy wooden crevice, 3D Disney Pixar style, endearing mouse humor",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "He didn't need a lot of room, just a quiet place to sleep. So once again, Milo made himself a bed.",
                "prompt": "Milo finding a jar of pure white fluffy cotton balls and rolling several of them into his little nook, 3D Disney Pixar style, delightful miniature scene",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "This time, it was a soft nest of pure white cotton balls, like sleeping inside a fluffy cloud.",
                "prompt": "Milo sinking into a mountain of plush cloud-like cotton balls, surrounded by soft white fluff, 3D Disney Pixar style, dreamlike comfort",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "It wasn't quite as warm as his wool bed back home, but it was comfy enough, and Milo was utterly exhausted.",
                "prompt": "Milo closing his eyes with a dreamy smile, burying his snout into the soft cotton fluff, 3D Disney Pixar style, cozy bedtime aesthetic",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "Yawning deeply, he curled up in his cottony bed, closed his eyes, and took a long, deep breath.",
                "prompt": "Extreme close-up of Milo taking a deep relaxing breath, shoulders dropping in calm relaxation, 3D Disney Pixar style, ASMR sleep vibe",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Then... his eyes popped wide open! What on earth was that roaring noise?",
                "prompt": "Milo's eyes shooting open in complete astonishment as mist and sound fill the air, 3D Disney Pixar style, comical expressive animation",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "It sounded like rushing water again, but much louder this time, like a thunderous waterfall or a summer rainstorm!",
                "prompt": "Shower stall filling with dense warm steam and rushing streams of water hitting the glass, dramatic misty illumination, 3D Disney Pixar style",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Milo huffed, popped his head out of the basket, and saw that someone had turned on the shower.",
                "prompt": "Milo poking his head over the edge of the wicker basket, tiny whiskers damp from bathroom steam, looking bewildered, 3D Disney Pixar style",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "The glass was all steamed up, and warm water was gushing down in steady rushing torrents.",
                "prompt": "Steamy shower glass with condensation droplets trickling down, glowing warm bathroom vanity lights behind, 3D Disney Pixar style, atmospheric mood",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "Milo stood there listening. The flowing water was loud, but it was actually quite relaxing too.",
                "prompt": "Milo pausing thoughtfully, ears tilted toward the gentle rhythmic swoosh of the shower water, 3D Disney Pixar style, meditative pause",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "Perhaps if he stayed here, he would get used to it and fall asleep anyway.",
                "prompt": "Milo resting his chin on his paws, considering giving up and staying in the misty warmth, 3D Disney Pixar style, sleepy dilemma",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Then he shook his head. No, he didn't want to stay here. Not when there was another, much quieter room just down the hall.",
                "prompt": "Milo shaking his head briskly, ears flopping, sudden realization dawning on his sweet little face, 3D Disney Pixar style, clear purpose",
                "motion": "zoom_out_slow"
            }
        ]
    },
    {
        "chapter_num": 5,
        "title": "Home Sweet Home & The Best Bed of All",
        "theme": "Milo returns to his original bedroom, finds it clean and tidy, eats a midnight cheese sandwich with Max, and falls asleep to his brother's soothing snore",
        "scenes": [
            {
                "dialogue": "Soon Milo was back where he started, right in the child's bedroom.",
                "prompt": "Milo arriving back at the bedroom doorway, looking into the peaceful room bathed in silver moonlight, 3D Disney Pixar style, heartwarming return",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "But this time, to his wonderful surprise, the floor was clean! The toys had all been neatly tidied away.",
                "prompt": "The bedroom floor now completely clean and open, toys stacked neatly in wooden toy boxes, 3D Disney Pixar style, tidy and peaceful",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Milo was very pleased. Now it was easy to walk straight across the open space of the carpet.",
                "prompt": "Milo trotting smoothly across the wide open blue carpet, head held high with a happy smile, 3D Disney Pixar style, joyful effortless walk",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "And although it was dark now, he had no problem finding his way. He knew exactly where he was going.",
                "prompt": "Milo following familiar scent trails along the baseboard straight toward his home, 3D Disney Pixar style, confidence and familiarity",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "When he reached the mouse hole and peeked inside, there was Max, curled up warmly in his bed.",
                "prompt": "Looking into the warm golden mouse hole, Max sleeping peacefully under his knitted blanket, 3D Disney Pixar style, cozy sanctuary",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "And right beside him was Milo's own bed, looking softer and warmer than any bed in the whole wide world.",
                "prompt": "Milo's tiny woolen bed with its fluffy blanket waiting empty, glowing gently in the warm room, 3D Disney Pixar style, irresistible comfort",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "Milo let out a big, happy sigh. It felt so good to be home.",
                "prompt": "Milo standing in the doorway with his paws over his heart, beaming with pure happiness and relief, 3D Disney Pixar style, emotional resolution",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Just then, Max woke up! He smiled, absolutely delighted to see his little brother.",
                "prompt": "Max opening his warm friendly eyes, sitting up in bed with a huge welcoming smile for Milo, 3D Disney Pixar style, brotherly love",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "Max got out of bed and prepared a special midnight treat for Milo: a delicious cheddar cheese sandwich!",
                "prompt": "Max presenting a tiny miniature sandwich on a wooden coaster with golden melted cheese oozing out, 3D Disney Pixar style, heartwarming hospitality",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "As Milo ate happily, he told Max all about his big adventures in the living room, kitchen, and bathroom.",
                "prompt": "Milo nibbling a delicious piece of cheese, excitedly gesturing with his paws as Max listens warmly, 3D Disney Pixar style, cozy midnight snack",
                "motion": "pan_left_slow"
            },
            {
                "dialogue": "It had been fun, said Milo, but exploring was for daytime. At night, he wanted to be right here at home with his brother.",
                "prompt": "Milo leaning his head gently against Max's shoulder, smiling with utter content, 3D Disney Pixar style, touching family bond",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Once Milo had finished his snack, he climbed happily into his cozy woolen bed.",
                "prompt": "Milo sliding under the silky warm wool blanket, pulling it up to his chin with a blissful smile, 3D Disney Pixar style, perfect bedtime coziness",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "Max gently tucked him in and whispered, 'Good night, little brother.'",
                "prompt": "Max carefully tucking the tiny blanket edges around Milo, whispering good night with a tender smile, 3D Disney Pixar style, soothing bedtime moment",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo snuggled down. He had tried so many beds today, but this was the comfiest of all, filled with the lovely smell of home.",
                "prompt": "Milo snuggling deep into his pillow, surrounded by familiar wooden walls and soft golden light, 3D Disney Pixar style, ultimate relaxation",
                "motion": "zoom_out_slow"
            },
            {
                "dialogue": "Then he heard that familiar sound: Max snoring quietly and rhythmically beside him.",
                "prompt": "Max sleeping peacefully in his bed nearby, breathing slowly with tiny gentle Zzz bubbles, 3D Disney Pixar style, sweet peaceful rhythm",
                "motion": "pan_right_slow"
            },
            {
                "dialogue": "After the roaring TV, the clattering pots, and the rushing shower, Max's snore sounded like the sweetest, most soothing lullaby in the world.",
                "prompt": "Gentle musical notes and golden starlight swirling around both sleeping mice, 3D Disney Pixar style, magical bedtime lullaby atmosphere",
                "motion": "zoom_in_slow"
            },
            {
                "dialogue": "Milo felt sleepier and sleepier, ready for long, wonderful dreams of golden cheddar cheese.",
                "prompt": "Close-up of Milo's eyelids fluttering closed, a dreamy peaceful smile on his face, 3D Disney Pixar style, drifting into sleep",
                "motion": "tilt_down_slow"
            },
            {
                "dialogue": "He closed his eyes, let out one last contented sigh, and soon, he too was fast asleep. Good night, Milo.",
                "prompt": "Both little mice sleeping soundly side by side in their warm wool beds as moonlight softly glows outside, 3D Disney Pixar style, perfect peaceful ending",
                "motion": "zoom_out_slow"
            }
        ]
    }
]

manifest = {
    "title": "Milo the Sleepy Mouse - Calming Bedtime Story for Kids",
    "theme": "A tiny sleepy mouse seeks a quiet room away from his brother's snoring, only to discover there is no place as comforting as home",
    "character_bible": {
        "Milo": "Adorable tiny chubby baby mouse, soft warm-grey fur, oversized round pink ears, big glossy black eyes, wearing a tiny soft blue vest, sweet sleepy expression.",
        "Max": "Gentle big brother mouse, warm honey-brown fur, cozy cream knitted turtleneck sweater, warm protective smile, sleepy relaxed posture."
    },
    "chapters": chapters_data
}

with open("milo_story_manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

total_scenes = sum(len(c["scenes"]) for c in chapters_data)
total_words = sum(sum(len(s["dialogue"].split()) for s in c["scenes"]) for c in chapters_data)
print(f"Manifest created successfully!")
print(f"Total Chapters: {len(chapters_data)}")
print(f"Total Scenes: {total_scenes}")
print(f"Total Words: {total_words}")
print(f"Average Words per Scene: {total_words/total_scenes:.1f} words (~7.0 - 7.8s per scene including breath)")
