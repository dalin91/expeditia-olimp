# Traseul de engleză, ciclul 2: misiunile 5–8 (a 8-a = mini-test cu timp). Același format ca english_b1.py.
# Conținut ORIGINAL, după formatul public Cambridge B1 Preliminary for Schools.
from english_b1 import MC, TXT, FIX, WRITE, SPEAK, READ, LETTERS, SPEAK_CHECK

PRON_RULE = ("Ascultă modelul, apoi citește propoziția cu voce tare, rar și clar. Cuvintele cu roșu nu s-au înțeles; "
             "poți încerca de câte ori vrei. Atenție la terminațiile <b>-ed</b> (visited /ɪd/, stayed /d/, missed /t/) și la <b>th</b>.")

MISSIONS2 = [
# ============================================================================================== 5
dict(nr=5, tema='Trecutul simplu și trecutul continuu · călătorii', sections=[
 dict(kind='grammar', title='Gramatică: past simple sau past continuous?', rule=
  "<b>Past continuous</b> (was / were + -ing) = o acțiune în desfășurare, „fundalul”: <i>I <b>was reading</b> …</i><br>"
  "<b>Past simple</b> = o acțiune scurtă, terminată, care o întrerupe: <i>… when the phone <b>rang</b>.</i><br>"
  "<b>while</b> + past continuous, <b>when</b> + past simple: <i>While we were walking, it started to rain.</i>",
  items=[
   MC("I ___ a shower when the phone rang.", ["was having", "had", "have had", "am having"], 0, "Acțiunea în desfășurare, întreruptă → was having."),
   MC("While we ___ to the airport, it started to snow.", ["drove", "were driving", "are driving", "have driven"], 1, "while + past continuous."),
   MC("What ___ you doing at eight o'clock last night?", ["did", "are", "were", "have"], 2, "Întrebare la past continuous: What were you doing?"),
   TXT("Complete: I ___ (see) a dolphin while I was swimming in the sea.", ["saw"], "Acțiunea scurtă → past simple: saw (verb neregulat)."),
 ]),
 dict(kind='vocab', title='Vocabular: călătorii', rule=
  "<i>catch / miss a train</i> (a prinde / a pierde trenul), <i>book a room</i>, <i>check in / check out</i>, "
  "<i>luggage</i> (nenumărabil: <s>luggages</s>), <i>journey</i> = drumul de la A la B, <i>trip</i> = excursia întreagă.",
  items=[
   MC("We had to run because we didn't want to ___ the train.", ["lose", "miss", "leave", "pass"], 1, "miss a train = a pierde trenul."),
   MC("How was your ___ to Brașov? — Long! It took five hours.", ["travel", "voyage", "journey", "tour"], 2, "journey = drumul (cât a durat călătoria)."),
   TXT("Complete with ONE word: We need to check ___ at the hotel before 6 p.m.", ["in"], "check in = a te caza (la sosire)."),
 ]),
 dict(kind='R1', title='Citire · Partea 1: mesaje și anunțuri', rule=
  "Citește fiecare text și alege ce spune <b>de fapt</b>. Atenție la cuvinte ca <i>today, instead, before, only</i>.",
  items=[
   MC("<div class='etext'><b>PLATFORM 4</b><br>Today the 10:15 to Sinaia will leave from Platform 6. We apologise for any inconvenience.</div>What does the notice say?",
      ["The train to Sinaia is cancelled.", "The train to Sinaia leaves from a different platform.", "The train to Sinaia will leave later."], 1, "„will leave from Platform 6” — alt peron, aceeași oră."),
   MC("<div class='etext'><b>Ana</b><br>Landed! 🛬 Waiting for my suitcase – could be 30 mins. Don't park, just drive round and I'll call you.</div>What does Ana want?",
      ["She wants her friend to wait in the car park.", "She wants her friend to phone her now.", "She wants her friend to keep driving until she calls."], 2, "„Don't park, just drive round and I'll call you”."),
   MC("<div class='etext'><b>HOTEL INFORMATION</b><br>Breakfast is served 7–10 a.m. in the garden restaurant. Guests leaving before 7 can ask reception for a packed breakfast the night before.</div>",
      ["Reception serves breakfast from 7 a.m.", "Breakfast is only for guests who leave early.", "Guests can get breakfast to take with them if they ask in advance."], 2, "„ask reception for a packed breakfast the night before”."),
   MC("<div class='etext'><b>Dan → Mihai</b><br>The museum is closed on Mondays, so let's go on Tuesday instead. Bring your student card – it's half price with it!</div>",
      ["Dan wants to change the day of the visit.", "The museum is free for students.", "Mihai has forgotten his student card."], 0, "„let's go on Tuesday instead”."),
   MC("<div class='etext'><b>HAND LUGGAGE</b><br>Maximum 10 kg. Liquids only in containers of 100 ml or less.</div>",
      ["Small bottles of liquid are allowed.", "You can't take any drinks on the plane.", "Your bag must weigh exactly 10 kg."], 0, "„containers of 100 ml or less” = sticle mici, da."),
 ]),
 dict(kind='R3', title='Citire · Partea 3: text lung', rule="5 întrebări cu 4 variante. Ultima e despre tot textul. Caută în text dovada pentru fiecare răspuns.",
  text="<p><b>My first trip abroad alone</b><br>Last summer, when I was fourteen, I travelled to visit my aunt in Dublin. It was the first time I had flown without my parents, "
       "so I was quite nervous. The airline had a special service for young passengers: a member of staff stayed with me while we were waiting at the gate and helped me find my seat.</p>"
       "<p>The flight itself was uneventful. I was reading a book when the pilot announced that we were going to land early because of strong winds behind us. My aunt was still "
       "driving to the airport when I arrived, so I had to wait for forty minutes in the arrivals hall. I wasn't worried, because the staff member stayed with me and we chatted about football.</p>"
       "<p>Dublin was smaller than I had imagined, and very green. My aunt took me to a museum about the history of Irish emigration, which was more interesting than I expected, and we "
       "climbed a hill near the sea where we could see the whole city. The weather changed every hour: one minute it was sunny, the next minute it was raining.</p>"
       "<p>When I came home, my parents asked if I wanted to do it again. I said yes immediately – but next time I'll pack an umbrella!</p>",
  items=[
   MC("How did the writer feel before the trip?", ["excited", "nervous", "bored", "angry"], 1, "„I was quite nervous”."),
   MC("Why did the plane land early?", ["The airport was going to close.", "There was a problem with the engine.", "The pilot was in a hurry.", "Wind behind the plane helped it."], 3, "„because of strong winds behind us”."),
   MC("Why did the writer have to wait at the airport?", ["His aunt hadn't arrived yet.", "The flight was late.", "He had lost his luggage.", "He couldn't find the exit."], 0, "„My aunt was still driving to the airport when I arrived”."),
   MC("What does the writer say about the museum?", ["It was closed.", "It was boring.", "It was better than he expected.", "It was very small."], 2, "„more interesting than I expected”."),
   MC("What is the writer's main purpose?", ["to describe his first trip abroad alone", "to complain about the weather in Ireland", "to give advice about flying", "to describe a museum"], 0, "Povestește prima lui călătorie singur."),
 ]),
 dict(kind='L1', title='Ascultare · Partea 1: fragmente scurte', rule="Fiecare fragment se aude de cel mult două ori. Ascultă tot: și variantele greșite apar în înregistrare.",
  items=[
   MC("How did the family travel to the seaside?", ["✈️ by plane", "🚆 by train", "🚗 by car"], 2, "Avionul era scump, trenul lent → cu mașina.",
      audio=[('A', "Did you fly to the seaside this year?"), ('D', "No, the flights were too expensive, and the train takes ages, so we drove. It took six hours.")]),
   MC("What did the girl forget to pack?", ["🪥 her toothbrush", "🩱 her swimsuit", "🕶️ her sunglasses"], 0, "„I forgot my toothbrush”.",
      audio=[('B', "I packed my swimsuit and my sunglasses, but I forgot my toothbrush, so I had to buy one at the hotel.")]),
   MC("Where did the boy stay in Brașov?", ["🏨 in a hotel", "🏠 in an apartment", "⛺ in a tent"], 1, "Hotelurile erau pline → un apartament; cortul e pentru anul viitor.",
      audio="We wanted to stay in a hotel, but they were all full, so we stayed in a small apartment in the old town. Next year we'd like to try camping."),
   MC("What time does the boat leave today?", ["10:30", "11:00", "4:00"], 1, "De obicei 10:30, azi la 11 din cauza vântului.",
      audio=[('F', "The boat to the island usually leaves at half past ten, but because of the wind it's leaving at eleven today. It comes back at four.")]),
   MC("What was the weather like for most of the holiday?", ["🌧️ rainy", "💨 windy", "☀️ sunny"], 2, "„the rest of the week was hot and sunny”.",
      audio=[('E', "The first day was rainy, and on the last day it was windy, but the rest of the week was hot and sunny.")]),
   MC("What souvenir did the boy buy?", ["👕 a T-shirt", "⛵ a wooden boat", "✉️ a postcard"], 1, "Tricourile erau scumpe; vederea a cumpărat-o sora.",
      audio="I wanted a T-shirt, but they were too expensive. In the end I bought a small wooden boat, and my sister bought a postcard."),
   MC("Where are they going to meet?", ["🕰️ by the clock", "🎟️ at the ticket office", "🚉 on the platform"], 0, "„Let's meet by the clock in the main hall”.",
      audio=[('C', "Shall we meet at the ticket office?"), ('A', "It's always crowded there. Let's meet by the clock in the main hall, and then go to the platform together.")]),
 ]),
 dict(kind='L3', title='Ascultare · Partea 3: completează notițele', rule="Un cuvânt, un număr sau o oră în fiecare spațiu. Ortografia contează.",
  audio="Welcome to the Danube Delta boat tour. My name is Radu, and I'll be your guide today. The tour lasts three hours, and we'll stop for lunch at a small fishing village. "
        "On the way, look out for pelicans: this area has the largest colony in Europe. Please keep your life jacket on at all times while the boat is moving. "
        "Photos are welcome, but please don't use the flash near the birds. If you feel cold, there are blankets under your seats. "
        "We'll be back at the port at half past four. Enjoy the trip!",
  items=[
   TXT("The tour lasts ___ hours", ["3", "three"], "„The tour lasts three hours”."),
   TXT("Lunch stop: a small fishing ___", ["village"], "„a small fishing village”."),
   TXT("Birds to look out for: ___", ["pelicans", "pelican"], "„look out for pelicans”."),
   TXT("Always wear your ___ while the boat is moving", ["life jacket", "lifejacket", "life-jacket"], "„keep your life jacket on”."),
   TXT("Don't use the ___ near the birds", ["flash"], "„don't use the flash”."),
   TXT("Back at the port at: ___", ["4:30", "4.30", "half past four", "four thirty", "16:30"], "„at half past four”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: trecutul verbelor', rule=
  "Verbele neregulate nu primesc -ed: <i>go → went, swim → swam, sleep → slept, pay → paid</i>. La cele regulate, consoana se dublează după o vocală scurtă: <i>stop → stopped, plan → planned</i>.",
  items=[
   FIX("Yesterday we goed to the beach and swimmed.", ["Yesterday we went to the beach and swam."], "go → went, swim → swam."),
   FIX("We stoped at a café and I payed for the drinks.", ["We stopped at a café and I paid for the drinks."], "stopped (dublat), pay → paid."),
   FIX("I was very tired, so i sleeped on the train.", ["I was very tired, so I slept on the train."], "I cu literă mare; sleep → slept."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: there is / there are, ’s', rule="<b>there is</b> + singular, <b>there are</b> + plural. Posesia: <i>Ana<b>'s</b> bike</i>.",
  items=[
   TXT("Complete with is or are: There ___ two museums in our town.", ["are"], "plural → are."),
   MC("This is ___ bike.", ["Ana", "Ana's", "Anas'", "Ana is"], 1, "Posesia: Ana's."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=PRON_RULE, items=[
   READ("We visited my grandparents last summer."),
   READ("While I was waiting for the bus, it started to rain."),
   READ("The journey took longer than we expected."),
   READ("She missed the train because she woke up late."),
   READ("We stayed in a small hotel near the station."),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 1 și 2', rule="Răspunde cu propoziții întregi. Când povestești ceva din trecut, folosește past simple (went, saw) și past continuous (was walking).",
  items=[
   SPEAK("<b>Partea 1.</b> Tell me about the best trip you have ever been on.", 30, ["Where did you go?", "Who were you with?", "What did you do there?"], SPEAK_CHECK + ["Folosește corect trecutul?"]),
   SPEAK("<b>Partea 1.</b> How do you usually travel to school? Do you like it?", 30, ["by bus / on foot / by car…", "How long does it take?", "What do you do on the way?"], SPEAK_CHECK),
   SPEAK("<b>Partea 2.</b> Describe the photo. Talk about the place, the people and what they are doing.", 60,
         ["Where are they? (in a camper van, on a road trip…)", "Who can you see?", "What are they doing? (playing cards…)", "How do you think they feel?"],
         SPEAK_CHECK + ["Folosește prezentul continuu (they are playing…) și „I think / maybe”?"],
         img='img/speak-camper.jpg', credit='Foto: CruiseAmerica, „A family plays a card game while on a road trip in a camper van”, CC BY-SA 4.0, Wikimedia Commons'),
 ]),
 dict(kind='W1', title='Scriere · Partea 1: e-mail', rule="Folosește toate cele 4 notițe. Cam 100 de cuvinte.",
  items=[
   WRITE("Read this email from your English friend Tom and the notes you have made.<div class='etext'>Hi Robert!<br>My family is planning a holiday in Romania next summer! <b>[Great!]</b><br>"
         "Where's the best place to go? <b>[Suggest…]</b><br>How should we travel around? <b>[Explain]</b><br>What's the food like? <b>[Tell Tom]</b><br>Bye,<br>Tom</div>"
         "Write your email to Tom using <b>all the notes</b>. Write about 100 words.", 90, 110,
         "Hi Tom,<br>That's great news! I think you should visit the mountains near Brașov. The views are amazing, and you can visit Bran Castle and walk in the old town. "
         "The best way to travel around is by train, because it's cheap and you can see the countryside, but a car is better if you want to stop in small villages. "
         "Romanian food is delicious. You have to try sarmale, which are cabbage rolls with meat, and papanași, a sweet dessert with cheese and jam. "
         "Let me know when you're coming, and maybe we can meet!<br>Bye,<br>Robert",
         ["Folosește toate cele 4 notițe?", "Salut și încheiere?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 6
dict(nr=6, tema='Used to · comparative și superlative · casa, orașul, cumpărături', sections=[
 dict(kind='grammar', title='Gramatică: used to; comparativ și superlativ', rule=
  "<b>used to</b> + verb = un obicei din trecut care nu mai e valabil: <i>I <b>used to</b> live in a village.</i> Negativ: <i>I <b>didn't use to</b> like fish.</i><br>"
  "Comparativ: <i>cheap → cheaper, big → bigger, expensive → <b>more</b> expensive</i>. Superlativ: <i><b>the</b> cheapest, <b>the most</b> expensive</i>. "
  "Neregulate: <i>good → better → the best, bad → worse → the worst</i>. Egalitate: <i>as fast <b>as</b></i>; <i>not as fast as</i>.",
  items=[
   MC("When I was little, I ___ be afraid of the dark.", ["use to", "used to", "was used to", "using to"], 1, "Obicei din trecut → used to + verb."),
   MC("This shop is ___ than the one near our school.", ["cheap", "cheapest", "cheaper", "more cheap"], 2, "Comparativ la un adjectiv scurt: cheaper."),
   MC("It's the ___ film I've ever seen.", ["worse", "baddest", "most bad", "worst"], 3, "bad → worse → the worst."),
   TXT("Rewrite with AS … AS (start: My bike isn't ...): Your bike is faster than mine.", ["my bike isn't as fast as yours", "my bike is not as fast as yours"], "My bike isn't as fast as yours."),
 ]),
 dict(kind='vocab', title='Vocabular: haine și cumpărături', rule=
  "<i>try on</i> = a proba; <i>it fits</i> = are mărimea potrivită; <i>it suits you</i> = îți stă bine; <i>pay by card / in cash</i>; <i>on the first / second floor</i>.",
  items=[
   MC("Can I ___ these jeans on, please?", ["try", "put", "wear", "test"], 0, "try on = a proba."),
   MC("These shoes don't ___ me. They're too small.", ["suit", "match", "fit", "go"], 2, "fit = a avea mărimea potrivită."),
   TXT("Complete with ONE word: Our flat is ___ the third floor.", ["on"], "on the third floor."),
 ]),
 dict(kind='R2', title='Citire · Partea 2: potrivește persoanele cu textele', rule=
  "5 persoane, 8 texte. Fiecare persoană are 2–3 dorințe: textul ales trebuie să le bifeze pe <b>toate</b>.",
  text="<p><b>Places to visit in town this weekend</b></p>"
       "<p><b>A · Book Corner</b> — New and second-hand books, with used books from 10 lei. There's a small café inside. Open every day.</p>"
       "<p><b>B · Street Food Square</b> — Food stalls from Mexico, Japan, Greece and Lebanon, with tables in the open air. Saturdays and Sundays.</p>"
       "<p><b>C · City Museum</b> — Free guided tours in Romanian every hour. English audio guides are available at reception.</p>"
       "<p><b>D · Old Town Walks</b> — A local guide tells the story of the old town in English or French. Tours start at 11 a.m. every day.</p>"
       "<p><b>E · Climbing Hall</b> — Indoor climbing for beginners and experts. Open every day, including Sundays.</p>"
       "<p><b>F · Green Wardrobe</b> — A shop selling used clothes. Part of the money goes to tree-planting projects.</p>"
       "<p><b>G · Mega Mall Fashion</b> — The newest fashion at low prices every weekend.</p>"
       "<p><b>H · Park Tennis Courts</b> — Outdoor courts, book online. Closed when it rains.</p>",
  items=[
   MC("Bianca wants to buy a present for her mum, who loves reading, but she only has 40 lei.", LETTERS, 0, "A: cărți la mâna a doua de la 10 lei."),
   MC("Cristi wants to try food from different countries with his friends, somewhere they can sit outside.", LETTERS, 1, "B: mâncare din mai multe țări, mese afară."),
   MC("Diana is interested in history and wants a guided tour in English for her cousin from London.", LETTERS, 3, "D: ghid, în engleză (C are ghid doar în română)."),
   MC("Eric wants to do a sport indoors on Sunday, because the forecast says it will rain.", LETTERS, 4, "E: în sală, deschis și duminica (H e afară, închis când plouă)."),
   MC("Filip wants to buy second-hand clothes and help the environment.", LETTERS, 5, "F: haine la mâna a doua, bani pentru copaci (G e haine noi)."),
 ]),
 dict(kind='R5', title='Citire · Partea 5: text cu spații (variante)', rule="Alege cuvântul care merge cu ce e înainte și după spațiu (colocații, prepoziții).",
  text="<p><b>Moving house</b><br>Last year my family moved from a small flat to a house on the (1) ___ of the city. At first I missed my old neighbours, but now I'm "
       "(2) ___ to living here. It's bigger and quieter, and I've got my (3) ___ room for the first time. The only problem is that the journey to school takes "
       "(4) ___ than before, so I have to get up earlier. My dad says it's (5) ___ it, because we have a garden where we can (6) ___ vegetables.</p>",
  items=[
   MC("(1)", ["side", "end", "edge", "border"], 2, "on the edge of the city = la marginea orașului."),
   MC("(2)", ["used", "using", "use", "usual"], 0, "be used to + -ing = a fi obișnuit cu."),
   MC("(3)", ["self", "own", "alone", "lonely"], 1, "my own room = camera mea."),
   MC("(4)", ["slower", "more", "further", "longer"], 3, "take longer = a dura mai mult."),
   MC("(5)", ["good", "worth", "value", "useful"], 1, "it's worth it = merită."),
   MC("(6)", ["make", "build", "grow", "do"], 2, "grow vegetables = a cultiva legume."),
 ]),
 dict(kind='L2', title='Ascultare · Partea 2: dialoguri scurte', rule="Întrebarea e despre părerea sau sentimentele cuiva. Ascultă până la capăt.",
  items=[
   MC("What does the girl like about her new flat?", ["its location", "its size", "its garden"], 0, "„much closer to my school”.",
      audio=[('D', "How's your new flat?"), ('A', "It's smaller than our old one, but it's much closer to my school, so I can sleep longer.")]),
   MC("Why didn't the girl buy the jacket?", ["It didn't fit.", "It was too expensive.", "She didn't like the colour."], 1, "„twice as expensive as the one online”.",
      audio=[('C', "Did you buy the jacket?"), ('B', "No. It looked great, but it was twice as expensive as the one online, so I'll order that one.")]),
   MC("How does the boy feel about living in the city now?", ["He prefers it.", "He hates it.", "He finds it boring."], 0, "„now there's so much more to do here”.",
      audio=[('E', "Do you miss living in the countryside?"), ('F', "Sometimes. I used to play outside all day, but now there's so much more to do here: cinemas, sports clubs, everything.")]),
   MC("Why does the boy choose the new café?", ["It's quieter.", "It's cheaper.", "It's nearer."], 0, "„it's quieter”.",
      audio=[('A', "Which café shall we go to?"), ('C', "The one by the river is the nicest, but it's always full. Let's try the new one in the square. It's quieter.")]),
   MC("What does the boy think about the market?", ["It's noisier.", "It's bigger.", "The people are nicer."], 2, "„the people are friendlier”.",
      audio=[('B', "How was the shopping centre?"), ('D', "Crowded and noisy. I'd rather shop at the market. It's smaller, but the people are friendlier.")]),
   MC("What is the best thing about the girl's new room?", ["its size", "the furniture", "the balcony"], 2, "„it's got a balcony, which is the best part”.",
      audio=[('F', "Is your new room bigger?"), ('A', "No, it's the same size, but it's got a balcony, which is the best part.")]),
 ]),
 dict(kind='L4', title='Ascultare · Partea 4: interviu', rule="Citește cele 6 întrebări înainte să pornești înregistrarea.",
  audio=[('C', "Today I'm with Maria, who started a second-hand market at her school. Maria, where did the idea come from?"),
         ('A', "My little brother used to grow out of his clothes every few months, and we had bags of them at home. I thought other families probably had the same problem."),
         ('C', "How does the market work?"),
         ('A', "Once a month, students bring things they don't need any more, like clothes, books and toys. Most things cost between two and ten lei."),
         ('C', "What happens to the money?"),
         ('A', "We give half to an animal shelter, and with the other half we bought new books for the school library."),
         ('C', "Was it difficult to organise?"),
         ('A', "The hardest part was getting permission. The head teacher was worried it would be too noisy, so the first market was only for one class."),
         ('C', "What has been the best part?"),
         ('A', "Seeing people find exactly what they need. A boy from my class found a guitar for fifteen lei, and now he's in a band!"),
         ('C', "What's next?"),
         ('A', "We'd like to open the market to parents and neighbours too, maybe in the school yard in spring.")],
  items=[
   MC("Why did Maria start the market?", ["Her family had lots of clothes they didn't need.", "Her teacher asked her to.", "She wanted to buy a guitar."], 0, "„we had bags of them at home”."),
   MC("How often is the market?", ["every week", "once a month", "twice a year"], 1, "„Once a month”."),
   MC("Where does half of the money go?", ["to an animal shelter", "to the head teacher", "to a band"], 0, "„We give half to an animal shelter”."),
   MC("Why was the first market only for one class?", ["There wasn't enough space.", "The head teacher was worried about noise.", "Nobody else was interested."], 1, "„worried it would be too noisy”."),
   MC("What happened to the boy who bought a guitar?", ["He sold it again.", "He joined a band.", "He gave it to his brother."], 1, "„now he's in a band”."),
   MC("What would Maria like to do next?", ["open the market to more people", "sell new clothes", "move the market online"], 0, "„open the market to parents and neighbours”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: comparații', rule=
  "Nu pune <b>more</b> lângă <i>-er</i>: <s>more bigger</s>. Adjectivele scurte primesc -er: <i>bigger, taller</i>. După comparativ vine <b>than</b>, nu <s>then</s>.",
  items=[
   FIX("My house is more big than yours.", ["My house is bigger than yours."], "big → bigger."),
   FIX("This is the most good pizza in town.", ["This is the best pizza in town."], "good → the best."),
   FIX("I am more tall then my brother.", ["I am taller than my brother.", "I'm taller than my brother."], "taller + than."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: pronume posesive, whose', rule="<i>my → mine, your → yours, his, her → hers, our → ours, their → theirs</i>. <b>Whose</b> …? = Al cui …?",
  items=[
   MC("Is this pen ___? — No, it's Ana's.", ["your", "yours", "you", "you're"], 1, "Pronume posesiv singur: yours."),
   TXT("Complete with ONE word: ___ bag is this? — It's mine.", ["whose"], "Whose = al cui."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=PRON_RULE, items=[
   READ("Our new flat is bigger than the old one."),
   READ("This is the most beautiful street in the town."),
   READ("I used to live in a small village near the mountains."),
   READ("The shop on the corner sells fresh bread every morning."),
   READ("Could I try on this jacket, please?"),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 3 și 4', rule="Vorbește despre fiecare idee, compară-le (…is better than…, …is the most useful…) și alege una, cu motive.",
  items=[
   SPEAK("<b>Partea 3.</b> Your town wants to make life better for teenagers. Here are some ideas:<br>🛹 a skate park · 📚 a bigger library · 🚌 more buses in the evening · "
         "🎮 a games and music centre · 🌳 a new park with sports fields.<br>Talk about the ideas, then say which one is best and why.", 90,
         ["Talk about at least 3 ideas.", "Compare them: …is cheaper / more useful than…", "Who would use it?", "Choose one and give two reasons."],
         SPEAK_CHECK + ["Folosește comparativul și superlativul corect?"]),
   SPEAK("<b>Partea 4.</b> Would you prefer to live in a city or in the countryside? Why?", 40, ["Your choice", "Two reasons"], SPEAK_CHECK),
   SPEAK("<b>Partea 4.</b> How has your town changed since you were younger?", 40, ["Use: There used to be…", "What is better now? What is worse?"], SPEAK_CHECK + ["Folosește „used to” corect?"]),
 ]),
 dict(kind='W2', title='Scriere · Partea 2: articol', rule="Un articol bun are un titlu, începe cu o propoziție care atrage atenția și explică de ce. Cam 100 de cuvinte.",
  items=[
   WRITE("You see this notice in an English magazine for teenagers:<div class='etext'><b>Articles wanted: My favourite place in my town</b><br>Where is it? What can you do there? Why do you like it?</div>"
         "Write your article. Use at least one comparative or superlative. Write about 100 words.", 90, 120,
         "<b>The best place in my town</b><br>Have you ever found a place where you forget about time? For me, it's Herăstrău Park. It's the biggest park in Bucharest, "
         "and it's much quieter than the streets around it. In summer you can take a boat on the lake, ride a bike or just sit under a tree with a book. "
         "In winter there's an ice rink, which is my favourite thing to do with my friends. I used to go there only with my parents, but now I go on my own. "
         "If you visit Bucharest, don't miss it!",
         ["Are titlu și un început care atrage atenția?", "Răspunde la toate cele 3 întrebări?", "Folosește comparativ / superlativ corect?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 7
dict(nr=7, tema='Must / have to / should / might · sănătate și sport', sections=[
 dict(kind='grammar', title='Gramatică: must, have to, should, might', rule=
  "<b>have to</b> = o regulă, o obligație din afară: <i>We <b>have to</b> wear a uniform.</i> <b>don't have to</b> = nu e nevoie.<br>"
  "<b>mustn't</b> = e interzis: <i>You <b>mustn't</b> run by the pool.</i> (diferit de <i>don't have to</i>!)<br>"
  "<b>should</b> = un sfat. <b>might</b> = s-ar putea: <i>It <b>might</b> rain.</i> După toate: verb fără <b>to</b> (<s>must to</s>).",
  items=[
   MC("You ___ wear a helmet when you ride your bike. It's the rule.", ["have to", "might", "should not", "don't have to"], 0, "Regulă → have to."),
   MC("It's Saturday, so I ___ get up early. I can sleep longer.", ["mustn't", "don't have to", "should", "have to"], 1, "Nu e nevoie → don't have to."),
   MC("You ___ use your phone during the test. It's not allowed.", ["don't have to", "might not", "needn't", "mustn't"], 3, "Interzis → mustn't."),
   TXT("Complete with ONE word: Take an umbrella. It ___ rain later.", ["might", "may", "could"], "Posibilitate → might (may, could)."),
 ]),
 dict(kind='vocab', title='Vocabular: sport și sănătate', rule=
  "<b>play</b> + jocuri cu minge (football, tennis), <b>go</b> + -ing (swimming, running), <b>do</b> + arte marțiale, gimnastică, yoga. "
  "<i>have a cold / a headache / a sore throat, take medicine, see a doctor</i>.",
  items=[
   MC("I ___ karate twice a week.", ["play", "go", "do", "make"], 2, "do karate."),
   MC("I've got a sore ___, so I can't sing today.", ["head", "throat", "stomach", "back"], 1, "a sore throat = durere în gât."),
   TXT("Complete: We go ___ (run) in the park every Sunday morning.", ["running"], "go + -ing: go running."),
 ]),
 dict(kind='R4', title='Citire · Partea 4: propozițiile lipsă', rule="Din text lipsesc 5 propoziții; alegi din 8. Uită-te la ce e înainte și după fiecare spațiu.",
  text="<p><b>Training for my first 10K</b><br>In September my PE teacher suggested that I enter a ten-kilometre race in the spring. I had never run more than three kilometres, "
       "so I wasn't sure. <b>(1) ___</b> She explained that the training plan would start slowly.</p>"
       "<p>For the first month I ran three times a week, but never for more than twenty minutes. <b>(2) ___</b> My legs hurt for the first few days, but after a week I started to feel stronger.</p>"
       "<p>In December it got very cold, and I didn't want to go outside. <b>(3) ___</b> On the worst days I did exercises at home instead.</p>"
       "<p>By March I could run eight kilometres without stopping. <b>(4) ___</b> I learned that I should eat something light two hours before running, not just before.</p>"
       "<p>Race day was sunny and windy. I finished in fifty-eight minutes. <b>(5) ___</b> Now I'm planning to run a half marathon when I'm sixteen.</p>"
       "<p><b>A</b> It wasn't fast, but I was proud that I didn't stop once.<br><b>B</b> My mum bought me a warm running jacket, which helped a lot.<br>"
       "<b>C</b> My best friend runs much faster than me.<br><b>D</b> I told her I was worried that it would be too difficult.<br>"
       "<b>E</b> But one day I felt sick because I had eaten a big lunch just before training.<br><b>F</b> The race was cancelled because of the snow.<br>"
       "<b>G</b> I also had to walk for five minutes before and after each run.<br><b>H</b> Swimming is better for your knees than running.</p>",
  items=[
   MC("(1)", LETTERS, 3, "„I wasn't sure” → îi spune profesoarei că e îngrijorat → „She explained…”."),
   MC("(2)", LETTERS, 6, "Detalii despre antrenamentul din prima lună."),
   MC("(3)", LETTERS, 1, "Frig în decembrie → geaca de alergare a ajutat."),
   MC("(4)", LETTERS, 4, "O greșeală → „I learned that I should eat something light two hours before”."),
   MC("(5)", LETTERS, 0, "După timpul din cursă: „It wasn't fast, but I was proud…”."),
 ]),
 dict(kind='R6', title='Citire · Partea 6: text cu spații (un cuvânt)', rule="Un singur cuvânt în fiecare spațiu: modal, used, instead, than, at, as…",
  text="<p><b>Sleeping better</b><br>Doctors say that teenagers (1) ___ sleep at least eight hours a night, but many of us go to bed too late. I (2) ___ to stay up watching videos "
       "until midnight, but last month I decided to change. Now I leave my phone in the kitchen, and I read a book (3) ___ of looking at a screen. At first it was hard, "
       "but now I fall asleep much faster (4) ___ before. I also feel less tired (5) ___ school. My parents are happy too, because I'm not as grumpy (6) ___ I used to be.</p>",
  items=[
   TXT("(1)", ["should", "must"], "teenagers should sleep = un sfat al medicilor."),
   TXT("(2)", ["used"], "I used to stay up = obicei din trecut."),
   TXT("(3)", ["instead"], "instead of = în loc de."),
   TXT("(4)", ["than"], "faster than."),
   TXT("(5)", ["at"], "at school."),
   TXT("(6)", ["as"], "not as grumpy as."),
 ]),
 dict(kind='L1', title='Ascultare · Partea 1: fragmente scurte', rule="Fiecare fragment se aude de cel mult două ori.",
  items=[
   MC("What's wrong with the boy?", ["🤒 a temperature", "🗣️ a sore throat", "🤕 a headache"], 2, "„I've had a terrible headache since this morning”.",
      audio="I haven't got a temperature and my throat's fine, but I've had a terrible headache since this morning."),
   MC("Which sport does the girl do on Mondays?", ["🏊 swimming", "🏐 volleyball", "🎾 tennis"], 0, "„On Mondays I go swimming”.",
      audio=[('B', "On Mondays I go swimming, on Wednesdays I've got volleyball, and at the weekend I sometimes play tennis with my dad.")]),
   MC("What time is the doctor's appointment now?", ["3:00", "3:30", "3:45"], 2, "Mutată la „quarter to four”.",
      audio=[('A', "Is your appointment at three?"), ('C', "It was, but they phoned to change it to quarter to four. I'll leave school at three thirty.")]),
   MC("What did the doctor tell the girl to do?", ["💊 take medicine", "💧 drink water and rest", "🏃 do more exercise"], 1, "„drink lots of water and rest for two days”.",
      audio=[('E', "The doctor said I don't need any medicine. I just have to drink lots of water and rest for two days.")]),
   MC("How did the boy hurt his arm?", ["⚽ playing football", "🛹 on his skateboard", "🚲 on his bike"], 1, "„I fell off my skateboard”.",
      audio=[('F', "Everyone thinks I hurt it playing football, but actually I fell off my skateboard on the way home.")]),
   MC("What mustn't they take to the stadium?", ["☂️ an umbrella", "🧥 a raincoat", "💧 water"], 0, "„they don't allow them in the stadium” — umbrelele.",
      audio="Don't take your umbrella. They don't allow them in the stadium. Just take a raincoat and some water."),
   MC("Where is the sports bag?", ["🚪 in the hall", "🚗 in the car", "🏫 at school"], 1, "„I left it in the car after training”.",
      audio=[('A', "It isn't in the hall. Oh, I remember! I left it in the car after training.")]),
 ]),
 dict(kind='L3', title='Ascultare · Partea 3: completează notițele', rule="Un cuvânt, un număr sau o oră în fiecare spațiu.",
  audio="Hi everyone. Here is some information about the summer sports camp at Lake Herăstrău. The camp is for students aged ten to fifteen and runs for two weeks, "
        "starting on the sixth of July. Every day begins with a warm-up at eight o'clock, followed by your main sport. You can choose between football, tennis and sailing. "
        "Lunch is included, but you'll need to bring your own water bottle. Don't forget to wear sun cream, because most activities are outside. "
        "The camp finishes at five every day, and parents can collect children from the main gate. To sign up, fill in the form on the school website before the end of May.",
  items=[
   TXT("The camp starts on ___ July", ["6", "6th", "sixth", "the sixth", "the 6th"], "„starting on the sixth of July”."),
   TXT("Warm-up every day at: ___", ["8", "8:00", "eight", "8 o'clock", "eight o'clock"], "„a warm-up at eight o'clock”."),
   TXT("Sports: football, tennis or ___", ["sailing"], "„football, tennis and sailing”."),
   TXT("Bring your own ___", ["water bottle", "bottle of water", "water"], "„bring your own water bottle”."),
   TXT("Remember to wear ___", ["sun cream", "suncream", "sunscreen", "sun-cream"], "„wear sun cream”."),
   TXT("Collect children from the main ___", ["gate"], "„from the main gate”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: modalele', rule="După <i>must, should, can, might</i> vine verbul <b>fără to</b>. Negativ la persoana a III-a: <i>he <b>doesn't</b> have to</i>.",
  items=[
   FIX("You must to wear a helmet.", ["You must wear a helmet."], "must + verb fără to."),
   FIX("He don't have to come tomorrow.", ["He doesn't have to come tomorrow."], "he → doesn't."),
   FIX("You should to see a doctor, its serious.", ["You should see a doctor, it's serious.", "You should see a doctor. It's serious."], "should + verb; it's = it is."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: adverbe de frecvență, imperativ', rule="<i>always, usually, often, sometimes, never</i> stau <b>înaintea</b> verbului (dar după <i>be</i>). Imperativ negativ: <b>Don't</b> + verb.",
  items=[
   MC("Choose the correct sentence.", ["I go always swimming on Saturdays.", "I always go swimming on Saturdays.", "Always I go swimming on Saturdays.", "I go swimming always on Saturdays."], 1, "Adverbul înaintea verbului: I always go."),
   TXT("Make it negative: Open the window! → ___ the window!", ["don't open", "do not open"], "Don't + verb."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=PRON_RULE, items=[
   READ("You should drink more water when it's hot."),
   READ("I have to wear a helmet when I ride my bike."),
   READ("She might not come to training today."),
   READ("My throat hurts, so I'm going to see a doctor."),
   READ("We usually go running in the park on Sunday mornings."),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 1 și 2', rule="Dă detalii și exemple. La poză: <i>In the picture I can see…, In the background…, It looks like…</i>",
  items=[
   SPEAK("<b>Partea 1.</b> What sports do you do? Why do you like them?", 30, ["Which sports?", "How often?", "Why do you like them?"], SPEAK_CHECK),
   SPEAK("<b>Partea 1.</b> What do you do to stay healthy?", 30, ["food, sleep, sport…", "Something you should do more often"], SPEAK_CHECK),
   SPEAK("<b>Partea 2.</b> Describe the photo. Talk about the place, the people, the weather and what they are doing.", 60,
         ["Where are they? (in a forest, on a path…)", "What are they doing? What are they wearing?", "What is the weather like?", "Would you like to be there? Why?"],
         SPEAK_CHECK + ["Folosește „In the background / It looks like / I think”?"],
         img='img/speak-cycling.jpg', credit='Foto: Stephen Craven, „Cycling family, with dog”, CC BY-SA 2.0, Wikimedia Commons'),
 ]),
 dict(kind='W2', title='Scriere · Partea 2: poveste', rule="Povestea începe cu propoziția dată. Folosește past simple și past continuous, paragrafe și un final clar. Cam 100 de cuvinte.",
  items=[
   WRITE("Write a story that begins with this sentence:<div class='etext'><i>I should have listened to my coach.</i></div>Write about 100 words.", 90, 120,
         "I should have listened to my coach. Before the final match, she told us to warm up properly, but I was talking to my friends and didn't do it.<br>"
         "Ten minutes after the start, I was running towards the goal when I felt a sharp pain in my leg. I had to leave the pitch, and I watched the rest of the match from the bench.<br>"
         "Our team won two–one, but I felt terrible. The next week I arrived early and did every exercise. Now I'm always the first one on the field, and my coach often reminds me of that day.",
         ["Începe cu propoziția dată și are un final?", "Past simple și past continuous folosite corect?", "Paragrafe?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 8 (mini-test)
dict(nr=8, tema='Mini-test 1 · ca la examen', test=True,
 intro="<b>Mini-test.</b> Lucrează ca la examen: fără să deschizi „Răspunsurile” până termini o secțiune, cu ciornă pe foaie. Durează cam 70 de minute; "
       "fă-l dintr-o dată dacă poți. La final te uiți la răspunsuri și la explicații.",
 sections=[
 dict(kind='R1', title='Citire · Partea 1: mesaje și anunțuri', rule="5 texte scurte, câte 3 variante.",
  items=[
   MC("<div class='etext'><b>LOST PROPERTY</b><br>Anything left in the gym will be kept in the office for one week. After that, it will be given to charity.</div>",
      ["You can collect lost things from the office for a week.", "Lost things are given to charity immediately.", "The gym is closed for a week."], 0, "„kept in the office for one week”."),
   MC("<div class='etext'><b>Ioana → Mum</b><br>Can you buy bread on your way home? The shop next to school closes early on Saturdays.</div>",
      ["Ioana will buy bread after school.", "Ioana wants her mum to buy bread.", "The shop is closed all day."], 1, "„Can you buy bread on your way home?”."),
   MC("<div class='etext'><b>SWIMMING LESSONS</b><br>Beginners 4–5 p.m. · Advanced 5–6 p.m.<br>Places are limited – book at reception.</div>",
      ["Advanced swimmers start at 4 p.m.", "Lessons are only for beginners.", "You need to book a place at reception."], 2, "„book at reception”."),
   MC("<div class='etext'><b>To: Class 6B</b><br>Friday's trip to the zoo will now leave at 8:30, not 9:00, so the bus can avoid the traffic. Please don't be late! – Mr Popa</div>",
      ["The trip has been moved to another day.", "The bus will leave earlier than planned.", "Students must bring money for the bus."], 1, "„at 8:30, not 9:00”."),
   MC("<div class='etext'><b>MEDICINE</b><br>Take one tablet three times a day after meals. Not for children under 12.</div>",
      ["Children of any age can take it.", "Take the tablets before you eat.", "Take one tablet after each meal."], 2, "„three times a day after meals”."),
 ]),
 dict(kind='R6', title='Citire · Partea 6: text cu spații (un cuvânt)', rule="Un singur cuvânt în fiecare spațiu.",
  text="<p><b>The school garden</b><br>Two years (1) ___, our school had a small, empty yard behind the gym. Then our science teacher had an idea: why not turn (2) ___ into a garden? "
       "Every class (3) ___ given a small area to look after. My class planted tomatoes and strawberries, and the younger students grew sunflowers which were taller (4) ___ their teacher! "
       "Last summer the garden was so successful (5) ___ we sold our vegetables at the school fair. We used the money to buy new tools, (6) ___ means everyone can help next year.</p>",
  items=[
   TXT("(1)", ["ago"], "Two years ago."),
   TXT("(2)", ["it"], "turn it into a garden (it = yard)."),
   TXT("(3)", ["was"], "Every class was given — pasiv la trecut."),
   TXT("(4)", ["than"], "taller than."),
   TXT("(5)", ["that"], "so successful that."),
   TXT("(6)", ["which"], ", which means… — despre toată ideea."),
 ]),
 dict(kind='R3', title='Citire · Partea 3: text lung', rule="5 întrebări cu 4 variante.",
  text="<p><b>Learning to cook for my family</b><br>When my mum broke her arm last winter, our family had a problem: she was the only one who really knew how to cook. "
       "My dad can make toast and that's about it, so I offered to help. I was twelve and had never made anything more complicated than a sandwich.</p>"
       "<p>The first evening I tried to make pasta with tomato sauce. I put too much salt in the water and forgot to stir the pasta, so it stuck together in one big lump. "
       "My little sister laughed so much that she couldn't eat. My mum, sitting at the kitchen table with her arm in plaster, gave me instructions, but she said she wouldn't do anything for me.</p>"
       "<p>After a week I had learned five simple recipes. I started to look forward to coming home and planning dinner. I watched videos, but I learned most from my mistakes, "
       "and from my mum's stories about her own disasters when she was young.</p>"
       "<p>Now my mum's arm is fine, but I still cook every Friday. It has become my job, and I'm proud of it. Last month I even made a birthday cake for my grandad. "
       "It wasn't perfect, but he said it was the best present he had ever had.</p>",
  items=[
   MC("Why did the writer start cooking?", ["His father asked him to.", "His mother couldn't cook because of an injury.", "He wanted to become a chef.", "His sister was hungry."], 1, "„my mum broke her arm”."),
   MC("What went wrong on the first evening?", ["The pasta stuck together.", "He burned the sauce.", "He forgot to buy pasta.", "His sister didn't like tomatoes."], 0, "„it stuck together in one big lump”."),
   MC("How did his mother help him?", ["She cooked the difficult parts.", "She bought him a cookbook.", "She watched videos with him.", "She told him what to do."], 3, "„gave me instructions, but … wouldn't do anything for me”."),
   MC("Where did he learn most?", ["from videos", "from cookbooks", "from his mistakes and his mother's stories", "from a cooking course"], 2, "„I learned most from my mistakes, and from my mum's stories”."),
   MC("How does the writer feel about cooking now?", ["He's bored with it.", "He's proud of it.", "He wants to stop.", "He only enjoys making cakes."], 1, "„It has become my job, and I'm proud of it”."),
 ]),
 dict(kind='L2', title='Ascultare · Partea 2: dialoguri scurte', rule="6 dialoguri, câte 3 variante. Ascultă până la capăt.",
  items=[
   MC("What was the boy's problem at the concert?", ["The music was bad.", "He couldn't see the stage.", "It was too noisy."], 1, "„we were so far from the stage that I couldn't see anything”.",
      audio=[('A', "How was the concert?"), ('D', "The band was brilliant, but we were so far from the stage that I couldn't see anything.")]),
   MC("Why isn't the girl joining the chess club?", ["It's at the same time as another activity.", "She doesn't like chess.", "It's too expensive."], 0, "„that's when I have my piano lesson”.",
      audio=[('F', "Are you going to join the chess club?"), ('B', "I'd love to, but it's on Thursdays, and that's when I have my piano lesson.")]),
   MC("What does the boy think of the new science teacher?", ["Her lessons are boring.", "She's strict but interesting.", "She's too easy."], 1, "„quite strict, but her lessons are really interesting”.",
      audio=[('E', "What did you think of the new science teacher?"), ('C', "She's quite strict, but her lessons are really interesting. We did an experiment with fire!")]),
   MC("What does the girl want to do?", ["walk to the park", "take the bus", "stay at home"], 0, "„Let's walk”.",
      audio=[('D', "Shall we take the bus to the park?"), ('A', "It's such a nice day. Let's walk. It only takes twenty minutes.")]),
   MC("Why didn't the boy enjoy the book?", ["It was too short.", "The ending was surprising.", "It was too long and predictable."], 2, "„too long, and I guessed the ending”.",
      audio=[('B', "Did you enjoy the book?"), ('F', "Not really. It was too long, and I guessed the ending halfway through.")]),
   MC("Why is the girl happy?", ["She passed a test.", "She won a race.", "She bought a new swimsuit."], 0, "„I finally passed my swimming test”.",
      audio=[('C', "You look happy!"), ('A', "I am! I finally passed my swimming test. I failed it twice before.")]),
 ]),
 dict(kind='L4', title='Ascultare · Partea 4: interviu', rule="Citește întrebările înainte. 6 întrebări, câte 3 variante.",
  audio=[('C', "My guest today is Andrei, who is fifteen and has created an app for older people in his neighbourhood. Andrei, what does the app do?"),
         ('D', "It helps older people ask for small favours, like carrying shopping or walking a dog. Young volunteers who live nearby get a message and can say yes."),
         ('C', "Why did you make it?"),
         ('D', "During a cold winter, my neighbour, Mrs Ionescu, couldn't go out because the streets were icy. She didn't want to phone anyone, because she felt embarrassed. I thought an app would make it easier to ask."),
         ('C', "Was it hard to build?"),
         ('D', "I knew a bit of programming from a club at school, but I had to watch a lot of videos. My cousin, who studies computer science, helped me when I got stuck."),
         ('C', "How many people use it now?"),
         ('D', "About sixty older people and a hundred volunteers. That's more than I expected, but it's still only in our part of the city."),
         ('C', "What have you learned?"),
         ('D', "That listening is important. At first the buttons were too small, and the older people told me they couldn't read them, so I made everything bigger."),
         ('C', "What's next?"),
         ('D', "I'd like other towns to use it, but first I want to finish school with good marks!")],
  items=[
   MC("What does Andrei's app do?", ["It sells shopping online.", "It helps older people ask for help.", "It teaches programming."], 1, "„helps older people ask for small favours”."),
   MC("Why didn't Mrs Ionescu ask for help?", ["She felt embarrassed.", "She didn't have a phone.", "Her family lived nearby."], 0, "„she felt embarrassed”."),
   MC("Who helped Andrei when he had problems?", ["his teacher", "his cousin", "Mrs Ionescu"], 1, "„My cousin … helped me when I got stuck”."),
   MC("How does Andrei feel about the number of users?", ["It's higher than he expected.", "It's lower than he hoped.", "It's exactly what he planned."], 0, "„That's more than I expected”."),
   MC("What did Andrei change after listening to users?", ["the colours", "the size of the buttons", "the price"], 1, "„I made everything bigger”."),
   MC("What does Andrei want to do first?", ["finish school with good marks", "sell the app", "move to another town"], 0, "„first I want to finish school with good marks”."),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 3 și 4', rule="Vorbește despre fiecare idee, compară și alege. La partea 4 dă motive și exemple.",
  items=[
   SPEAK("<b>Partea 3.</b> Your school wants to organise a special day at the end of the year. Here are some ideas:<br>🏃 a sports day · 🎭 a talent show · 🧺 a picnic in the park · "
         "🔬 a science fair · 🎬 a film afternoon.<br>Talk about the ideas, then say which one is best and why.", 90,
         ["Talk about at least 3 ideas.", "Who would enjoy it? Is it easy to organise?", "Compare them.", "Choose one and give two reasons."], SPEAK_CHECK + ["Compară ideile și alege una, cu motive?"]),
   SPEAK("<b>Partea 4.</b> What do you enjoy most about school? Why?", 40, ["Your opinion", "An example"], SPEAK_CHECK),
   SPEAK("<b>Partea 4.</b> Is it better to spend your free time with friends or alone? Why?", 40, ["Your opinion", "Two reasons"], SPEAK_CHECK),
 ]),
 dict(kind='W1', title='Scriere · Partea 1: e-mail', rule="Folosește toate cele 4 notițe. Cam 100 de cuvinte.",
  items=[
   WRITE("Read this email from your English friend Sophie and the notes you have made.<div class='etext'>Hi Robert!<br>I'm doing a school project about free time in different countries. <b>[Happy to help!]</b><br>"
         "What do teenagers in Romania usually do after school? <b>[Explain]</b><br>What's your favourite free-time activity? <b>[Tell Sophie]</b><br>"
         "Could you send me a photo of your town? <b>[Yes, …]</b><br>Thanks!<br>Sophie</div>Write your email to Sophie using <b>all the notes</b>. Write about 100 words.", 90, 110,
         "Hi Sophie,<br>I'm happy to help with your project! After school, most teenagers here do their homework first and then go to clubs, for example football, music or robotics. "
         "Many of us also meet friends in the park or play online games together. My favourite free-time activity is maths puzzles, because I love finding clever solutions, "
         "but I also enjoy cycling at the weekend. Of course I'll send you a photo of my town. I'll take one of the old town tomorrow, because it's the most beautiful part.<br>Good luck!<br>Robert",
         ["Folosește toate cele 4 notițe?", "Salut și încheiere?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
]
