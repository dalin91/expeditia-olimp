# Traseul de engleză, ciclul 3: misiunile 9–12 (a 12-a = mini-test + recapitulare). Același format ca english_b1.py.
# Conținut ORIGINAL, după formatul public Cambridge B1 Preliminary for Schools.
from english_b1 import MC, TXT, FIX, WRITE, SPEAK, READ, LETTERS, SPEAK_CHECK
from english_b1_c2 import PRON_RULE

MISSIONS3 = [
# ============================================================================================== 9
dict(nr=9, tema='Condiționalul 1 și 2 · mediul înconjurător și vremea', sections=[
 dict(kind='grammar', title='Gramatică: if + prezent / if + trecut', rule=
  "<b>Condiționalul 1</b> (posibil, real): <i>If it <b>rains</b> tomorrow, we <b>will stay</b> at home.</i> După <b>if</b> NU se pune <s>will</s>.<br>"
  "<b>Condiționalul 2</b> (imaginar, puțin probabil): <i>If I <b>had</b> more time, I <b>would learn</b> to play the guitar.</i> "
  "La <b>be</b> se folosește des <b>were</b>: <i>If I <b>were</b> you, I'd take a coat.</i><br><b>unless</b> = if … not: <i>Unless you hurry, you'll miss the bus.</i>",
  items=[
   MC("If it ___ tomorrow, we'll have the picnic inside.", ["will rain", "rains", "rained", "would rain"], 1, "Condiționalul 1: if + prezent (fără will)."),
   MC("If I ___ a million euros, I would build a big animal shelter.", ["have", "will have", "had", "would have"], 2, "Condiționalul 2 (imaginar): if + trecut."),
   MC("If I were you, I ___ a raincoat.", ["will take", "would take", "take", "took"], 1, "Sfat: If I were you, I would…"),
   TXT("Complete with ONE word: ___ you water the plants, they will die.", ["unless"], "unless = if … not."),
 ]),
 dict(kind='vocab', title='Vocabular: mediul și vremea', rule=
  "<i>recycle, waste, rubbish, plastic bags, pollution, save energy, turn off the lights</i>. Vremea: <i>a storm, a heatwave, freezing, foggy, a shower</i> (o ploaie scurtă). "
  "<i>The forecast says…</i> = prognoza spune…",
  items=[
   MC("We should ___ energy by turning off the lights when we leave a room.", ["save", "keep", "spare", "hold"], 0, "save energy."),
   MC("It's ___ outside: minus ten degrees!", ["foggy", "freezing", "boiling", "windy"], 1, "freezing = foarte frig, sub zero."),
   TXT("Complete with ONE word: Please don't throw plastic bottles in the bin. We ___ them at school.", ["recycle"], "recycle = a recicla."),
 ]),
 dict(kind='R1', title='Citire · Partea 1: mesaje și anunțuri', rule="Citește fiecare text și alege ce spune de fapt.",
  items=[
   MC("<div class='etext'><b>CLASS 6A</b><br>Bring an empty plastic bottle on Thursday for our recycling project. Please wash it first!</div>",
      ["Students should bring a clean bottle.", "Students must buy a new bottle.", "The project has been cancelled."], 0, "„Please wash it first” = o sticlă curată."),
   MC("<div class='etext'><b>Mara → Ioana</b><br>The forecast says storms this afternoon, so the park trip is off. Want to come to mine and watch a film instead?</div>",
      ["Mara wants to go to the park in the afternoon.", "Mara is inviting Ioana to her house.", "The film has been cancelled because of the weather."], 1, "„come to mine” = la mine acasă."),
   MC("<div class='etext'><b>SAVE WATER</b><br>Turn off the tap while you brush your teeth. You could save up to 12 litres a day!</div>",
      ["You should only brush your teeth once a day.", "This sign explains a way to use less water.", "The water here is not safe to drink."], 1, "Un sfat ca să folosești mai puțină apă."),
   MC("<div class='etext'><b>MOUNTAIN PATH</b><br>Closed after heavy rain. Please use the forest path, which takes 20 minutes longer.</div>",
      ["The forest path is shorter.", "Walkers must go home.", "Walkers need to take a different path."], 2, "„Please use the forest path”."),
   MC("<div class='etext'><b>Dad</b><br>Took your bike to be repaired. It'll be ready Saturday, so you'll need to walk to school until then.</div>",
      ["The bike can't be repaired.", "The bike will be ready by Saturday.", "Dad will drive the writer to school."], 1, "„It'll be ready Saturday”."),
 ]),
 dict(kind='R5', title='Citire · Partea 5: text cu spații (variante)', rule="Alege cuvântul care merge cu ce e înainte și după spațiu.",
  text="<p><b>A greener school</b><br>Last year our school decided to (1) ___ part in a national competition for green schools. First, we (2) ___ out how much energy we used, "
       "and the results were shocking. Lights were often left on in empty classrooms, and the heating was (3) ___ too high. We put up posters to (4) ___ everyone to switch off lights, "
       "and we started a club that checks the classrooms every afternoon. (5) ___ only six months, our energy bills fell by twenty per cent. We didn't win the competition, "
       "but our head teacher was so (6) ___ that she gave us a day off!</p>",
  items=[
   MC("(1)", ["take", "make", "have", "do"], 0, "take part in = a participa."),
   MC("(2)", ["looked", "found", "made", "got"], 1, "find out = a afla."),
   MC("(3)", ["set", "put", "placed", "turned"], 0, "the heating was set too high = era reglată prea sus."),
   MC("(4)", ["say", "tell", "remind", "remember"], 2, "remind someone to do something = a-i aminti cuiva."),
   MC("(5)", ["During", "For", "Since", "In"], 3, "In only six months = în doar șase luni."),
   MC("(6)", ["pleased", "pleasant", "pleasing", "please"], 0, "pleased = mulțumită (despre o persoană)."),
 ]),
 dict(kind='L1', title='Ascultare · Partea 1: fragmente scurte', rule="Fiecare fragment se aude de cel mult două ori. Ascultă tot.",
  items=[
   MC("What will the weather be like on Saturday?", ["🌧️ rainy", "☀️ sunny", "🌫️ foggy"], 1, "Vineri ploaie, duminică ceață, sâmbătă soare.",
      audio=[('D', "It'll be rainy on Friday, but on Saturday it'll be sunny and warm. On Sunday morning there might be some fog.")]),
   MC("What does the girl recycle at home?", ["🍾 glass", "📰 paper", "🥫 cans"], 1, "„We only recycle paper at home”; sticla o duc la supermarket.",
      audio=[('A', "We only recycle paper at home, because there's a special bin in our street. We take glass to the supermarket, and nobody collects cans near us.")]),
   MC("How will the boy get to school tomorrow?", ["🚲 by bike", "🚌 by bus", "🚶 on foot"], 2, "Va ninge → nu cu bicicleta; autobuzul nu merge → pe jos.",
      audio=[('F', "I usually cycle, but it's going to snow, and the bus isn't running because of the roadworks. So I'll walk. It's only twenty minutes.")]),
   MC("What would the girl do if she were the mayor?", ["🌳 plant more trees", "🚲 build cycle lanes", "🧹 clean the river"], 0, "Pistele și râul sunt deja făcute.",
      audio=[('E', "If you were the mayor, what would you do first?"), ('B', "Well, they've just built cycle lanes and cleaned the river, so I'd plant more trees. The town is too grey.")]),
   MC("What did the children find on the beach?", ["🧴 plastic bottles", "🎣 fishing nets", "👟 old shoes"], 0, "„Mostly plastic bottles”.",
      audio=[('C', "What did you find on the beach clean-up?"), ('D', "Mostly plastic bottles. We expected fishing nets, but there was only one, and a couple of old shoes.")]),
   MC("What temperature was it yesterday?", ["5 degrees", "15 degrees", "25 degrees"], 1, "„it was fifteen yesterday”.",
      audio=[('A', "It's only five degrees today. Yesterday it was fifteen, and they say it'll be twenty-five next week! Crazy weather.")]),
   MC("Which bin does the plastic go in?", ["🟡 yellow", "🔵 blue", "🟢 green"], 0, "Albastru = hârtie, verde = sticlă, galben = plastic.",
      audio=[('B', "Which bin is for plastic?"), ('F', "The blue one's for paper and the green one's for glass, so plastic goes in the yellow one.")]),
 ]),
 dict(kind='L3', title='Ascultare · Partea 3: completează notițele', rule="Un cuvânt, un număr sau o oră în fiecare spațiu. Ortografia contează.",
  audio="Good morning everyone. This Saturday our school is organising a clean-up day at Văcărești Nature Park. We'll meet at the main entrance at nine o'clock. "
        "Please wear old clothes and strong shoes, because some areas are muddy. We'll give everyone gloves and rubbish bags, but you should bring a hat and a snack. "
        "The park is home to more than a hundred kinds of birds, so please be quiet near the lake. We'll finish at one o'clock with a picnic, and the class that collects "
        "the most rubbish will win a trip to the zoo. If it rains, the clean-up will move to the following Saturday.",
  items=[
   TXT("Meeting place: the main ___", ["entrance"], "„at the main entrance”."),
   TXT("Meeting time: ___", ["9", "9:00", "nine", "9 o'clock", "nine o'clock", "9am", "9 am"], "„at nine o'clock”."),
   TXT("Wear old clothes and strong ___", ["shoes"], "„strong shoes”."),
   TXT("Bring a hat and a ___", ["snack"], "„bring a hat and a snack”."),
   TXT("Be quiet near the ___", ["lake"], "„be quiet near the lake”."),
   TXT("Prize for the best class: a trip to the ___", ["zoo"], "„a trip to the zoo”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: if și will', rule="După <b>if</b> și <b>when</b> (despre viitor) nu se pune <s>will</s>. În condiționalul 2: <i>would</i> + verb fără to.",
  items=[
   FIX("If it will rain, we will stay home.", ["If it rains, we will stay home.", "If it rains, we'll stay home."], "După if: prezent, nu will."),
   FIX("If i had a dog, i would to walk it every day.", ["If I had a dog, I would walk it every day."], "I cu literă mare; would + verb fără to."),
   FIX("When I will finish school, I want to be a scientist.", ["When I finish school, I want to be a scientist."], "După when (viitor): prezent."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: will și going to', rule="<b>going to</b> = un plan deja făcut; <b>will</b> = o decizie pe loc sau o predicție.",
  items=[
   MC("I've already bought the tickets. We ___ see the new film on Saturday.", ["will", "are going to", "go to", "would"], 1, "Plan deja făcut → going to."),
   TXT("Complete with ONE word: The phone is ringing! — Don't worry, I ___ answer it.", ["will", "'ll"], "Decizie pe loc → will."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=PRON_RULE, items=[
   READ("If it rains tomorrow, we will stay at home."),
   READ("If I were the mayor, I would plant more trees."),
   READ("We should turn off the lights when we leave the room."),
   READ("The weather forecast says it will be cold and windy."),
   READ("There is too much plastic in the oceans."),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 1 și 2', rule="Răspunde cu propoziții întregi și dă un exemplu. La poză descrie locul, oamenii și ce fac.",
  items=[
   SPEAK("<b>Partea 1.</b> What's the weather like where you live in winter? Do you like it?", 30, ["cold / snowy / foggy…", "What do you do when it snows?"], SPEAK_CHECK),
   SPEAK("<b>Partea 1.</b> What do you and your family do to help the environment?", 30, ["recycle / save water / walk…", "Something you would like to do more"], SPEAK_CHECK + ["Folosește corect „if” (If we…, we will…)?"]),
   SPEAK("<b>Partea 2.</b> Describe the photo. Talk about the place, the people and what they are doing.", 60,
         ["Where are they? (on a beach…)", "Who can you see? What are they wearing?", "What are they doing and why?", "How do you think they feel?"],
         SPEAK_CHECK + ["Folosește prezentul continuu (they are picking up…)?"],
         img='img/speak-cleanup.jpg', credit='Foto: USAID Vietnam, „Beach Clean-up Day in Ha Long Bay”, domeniu public, Wikimedia Commons'),
 ]),
 dict(kind='W1', title='Scriere · Partea 1: e-mail', rule="Folosește toate cele 4 notițe. Cam 100 de cuvinte.",
  items=[
   WRITE("Read this email from your English friend Lily and the notes you have made.<div class='etext'>Hi Robert,<br>Our class is starting an eco club! <b>[Cool!]</b><br>"
         "Does your school do anything for the environment? <b>[Yes, explain]</b><br>What's the biggest environmental problem in your town? <b>[Tell Lily]</b><br>"
         "Have you got any ideas for our first project? <b>[Suggest…]</b><br>Lily</div>Write your email to Lily using <b>all the notes</b>. Write about 100 words.", 90, 110,
         "Hi Lily,<br>An eco club sounds really cool! At my school we collect paper and plastic in different bins, and every spring we plant trees in the school yard. "
         "I think the biggest problem in my town is the traffic. There are too many cars, so the air is often dirty, especially in winter. "
         "For your first project, why don't you organise a walk-to-school week? If everyone leaves the car at home for five days, you will see a big difference. "
         "You could also make posters to explain why it matters.<br>Good luck!<br>Robert",
         ["Folosește toate cele 4 notițe?", "Salut și încheiere?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 10
dict(nr=10, tema='Pasivul (prezent și trecut) · tehnologie și invenții', sections=[
 dict(kind='grammar', title='Gramatică: diateza pasivă', rule=
  "Pasivul = <b>be + participiul trecut</b> (verbul la forma a III-a). Folosim pasivul când e important <b>ce</b> se întâmplă, nu <b>cine</b> face.<br>"
  "Prezent: <i>Paper <b>is made</b> from wood.</i> Trecut: <i>The telephone <b>was invented</b> in 1876.</i> Plural: <i>Phones <b>are made</b> in factories.</i><br>"
  "Cine face acțiunea: <b>by</b>: <i>The light bulb was improved <b>by</b> Edison.</i>",
  items=[
   MC("Smartphones ___ in many different countries.", ["make", "are made", "are making", "made"], 1, "Pasiv, prezent, plural: are made."),
   MC("The first computer game ___ in the 1950s.", ["was created", "created", "is created", "has create"], 0, "Pasiv, trecut: was created."),
   MC("The Eiffel Tower was designed ___ Gustave Eiffel's company.", ["from", "of", "with", "by"], 3, "Cine a făcut-o → by."),
   TXT("Complete with the passive (build): This bridge ___ in 1890.", ["was built"], "Trecut, singular: was built."),
 ]),
 dict(kind='vocab', title='Vocabular: tehnologie', rule=
  "<i>download / upload, charge (a încărca bateria), a screen, a keyboard, an app, a password, log in / log out, invent → an invention / an inventor</i>.",
  items=[
   MC("My phone is dead. I forgot to ___ it last night.", ["charge", "load", "fill", "power"], 0, "charge a phone = a încărca telefonul."),
   MC("Who was the ___ of the telephone?", ["invention", "inventor", "invent", "inventive"], 1, "Persoana → inventor."),
   TXT("Complete with ONE word: You need a password to log ___ to the school website.", ["in", "on", "into"], "log in (to) = a te autentifica."),
 ]),
 dict(kind='R2', title='Citire · Partea 2: potrivește persoanele cu textele', rule="5 persoane, 8 texte. Textul ales trebuie să bifeze toate dorințele persoanei.",
  text="<p><b>Technology clubs and courses</b></p>"
       "<p><b>A · Code Camp</b> — Learn to make your own computer games in a week. No experience needed. Summer only.</p>"
       "<p><b>B · Robot League</b> — Build and program robots in a team, then compete against other schools. Every Saturday, all year.</p>"
       "<p><b>C · Photo Lab</b> — Learn to take and edit photos with your phone. Thursdays after school.</p>"
       "<p><b>D · Space Club</b> — Talks by real scientists about planets and rockets, plus a night at the observatory every month.</p>"
       "<p><b>E · Fix It Café</b> — Bring broken lamps, radios or bikes and learn to repair them with help from volunteers. Free.</p>"
       "<p><b>F · Web Design for Beginners</b> — An online course: make your own website at home, at your own speed.</p>"
       "<p><b>G · Drone Flying</b> — Learn to fly a drone safely in the park. You must bring your own drone.</p>"
       "<p><b>H · Video Studio</b> — Film and edit short videos with professional cameras. Fridays.</p>",
  items=[
   MC("Ana wants to learn something about technology at home, whenever she has free time.", LETTERS, 5, "F: online, acasă, în ritmul ei."),
   MC("Bogdan loves working in a team and wants to take part in competitions during the school year.", LETTERS, 1, "B: echipă, competiții, tot anul."),
   MC("Carla is interested in astronomy and would like to look at the stars.", LETTERS, 3, "D: planete, o noapte la observator."),
   MC("Dan has no money, and his old bike doesn't work. He'd like to learn how to fix it.", LETTERS, 4, "E: gratuit, reparații, biciclete."),
   MC("Elena wants to start making computer games during the holidays, but she has never programmed before.", LETTERS, 0, "A: jocuri, vara, fără experiență."),
 ]),
 dict(kind='R4', title='Citire · Partea 4: propozițiile lipsă', rule="Din text lipsesc 5 propoziții; alegi din 8. Uită-te la cuvintele de legătură (it, this, they, but).",
  text="<p><b>The pencil: a small invention with a long history</b><br>Today we hardly think about pencils, but they have an interesting history. In the 1560s, a large amount of "
       "graphite was found in the north of England. <b>(1) ___</b> At first, people wrapped the graphite in string or sheep skin to keep their hands clean.</p>"
       "<p>Later, someone had the idea of putting the graphite inside a piece of wood. <b>(2) ___</b> However, pure graphite was rare and very expensive.</p>"
       "<p>In 1795, a French scientist, Nicolas-Jacques Conté, found a solution. <b>(3) ___</b> By changing the amount of clay, he could also make pencils harder or softer.</p>"
       "<p>The rubber on the end of the pencil came later. <b>(4) ___</b> Some teachers didn't like the idea, because they thought students would make more mistakes if they could easily correct them.</p>"
       "<p>Today, billions of pencils are made every year. <b>(5) ___</b> Astronauts have even used them in space, because they write without gravity.</p>"
       "<p><b>A</b> He mixed small amounts of graphite with clay and baked it in an oven.<br><b>B</b> This made the pencil much easier to hold.<br>"
       "<b>C</b> It was soon discovered that it was perfect for writing and drawing.<br><b>D</b> Pens are more popular than pencils in most schools.<br>"
       "<b>E</b> It was added to pencils for the first time in the 1850s.<br><b>F</b> Many of them are still produced in the same way as two hundred years ago.<br>"
       "<b>G</b> He was also a famous painter of portraits.<br><b>H</b> The graphite mine was closed because it was dangerous.</p>",
  items=[
   MC("(1)", LETTERS, 2, "Grafitul descoperit → s-a văzut că e bun pentru scris (apoi „At first, people wrapped the graphite…”)."),
   MC("(2)", LETTERS, 1, "Lemnul în jurul grafitului → mai ușor de ținut."),
   MC("(3)", LETTERS, 0, "Soluția lui Conté: grafit + argilă; continuă cu „the amount of clay”."),
   MC("(4)", LETTERS, 4, "Guma de șters (rubber) → „It was added … in the 1850s”."),
   MC("(5)", LETTERS, 5, "„billions of pencils are made” → „Many of them are still produced…”."),
 ]),
 dict(kind='L2', title='Ascultare · Partea 2: dialoguri scurte', rule="Întrebarea e despre părerea sau sentimentele cuiva. Ascultă până la capăt.",
  items=[
   MC("What does the boy think about his new phone?", ["The camera is excellent.", "The battery doesn't last long.", "It's too big."], 1, "„the battery is dead by lunchtime”.",
      audio=[('A', "Do you like your new phone?"), ('F', "The screen's great and the camera's OK, but the battery is dead by lunchtime. That's really annoying.")]),
   MC("Why does the girl prefer paper books?", ["They're cheaper.", "They're better for her eyes.", "She can share them with friends."], 1, "„my eyes don't get tired”.",
      audio=[('E', "Why don't you read on a tablet?"), ('B', "I tried, but with paper books my eyes don't get tired. And I like the smell!")]),
   MC("How does the boy feel about the robotics competition?", ["nervous", "disappointed", "proud"], 2, "„I'm really proud of our team”.",
      audio=[('C', "How did the robotics competition go?"), ('D', "We came third, but our robot was the only one built by eleven-year-olds. I'm really proud of our team.")]),
   MC("What does the girl say about video calls with her grandma?", ["They're better than phone calls.", "The connection is often bad.", "Her grandma doesn't like them."], 0, "„much better than just hearing her voice”.",
      audio=[('A', "Do you still phone your grandma?"), ('E', "We do video calls now. It's much better than just hearing her voice. She shows me her garden every week.")]),
   MC("Why didn't the boy buy the game?", ["It was too expensive.", "His friends said it was boring.", "It doesn't work on his computer."], 2, "„it needs a newer computer”.",
      audio=[('B', "Did you get the new game?"), ('F', "No. It's not even expensive, but it needs a newer computer than mine. Maybe for my birthday.")]),
   MC("What do the friends agree about the school app?", ["It's useful for homework.", "It's difficult to use.", "It should have more games."], 0, "Amândoi: e util pentru teme.",
      audio=[('C', "The new school app is quite confusing, isn't it?"), ('D', "A bit, at first. But it's useful for homework. I always know what to do now."), ('C', "That's true. I haven't forgotten my homework once since we got it.")]),
 ]),
 dict(kind='L4', title='Ascultare · Partea 4: interviu', rule="Citește cele 6 întrebări înainte să pornești înregistrarea.",
  audio=[('C', "Today I'm talking to Ioana, who is thirteen and won a national prize for young inventors. Ioana, what did you invent?"),
         ('B', "A plant pot that tells you when your plant needs water. A small light turns on, and if you still forget, it sends a message to your phone."),
         ('C', "Where did the idea come from?"),
         ('B', "My mum loves plants, but she travels a lot for work, and her plants kept dying. I wanted to help her, and I thought other people probably had the same problem."),
         ('C', "How long did it take to make?"),
         ('B', "About four months. The first version was made from an old yoghurt pot! The electronics were easy, but the sensor kept breaking because of the water."),
         ('C', "How did you solve that?"),
         ('B', "My physics teacher suggested covering it with a special kind of paint. That was the turning point."),
         ('C', "How did you feel when you won?"),
         ('B', "Honestly, I was shocked. The other projects were brilliant, and I was sure a robot would win."),
         ('C', "What will you do with the prize?"),
         ('B', "Part of the money will be used to make twenty more pots for a children's hospital, so the children can grow their own plants.")],
  items=[
   MC("What does Ioana's invention do?", ["It waters plants automatically.", "It tells you when a plant needs water.", "It helps plants grow faster."], 1, "„tells you when your plant needs water”."),
   MC("Why did Ioana make it?", ["for a school project", "to help her mother", "to win a prize"], 1, "„I wanted to help her” (mama)."),
   MC("What was the main problem while she was making it?", ["The electronics were too difficult.", "Water damaged the sensor.", "She didn't have the right pot."], 1, "„the sensor kept breaking because of the water”."),
   MC("Who helped her solve the problem?", ["her mother", "another inventor", "a teacher"], 2, "„My physics teacher suggested…”."),
   MC("How did Ioana feel when she won?", ["surprised", "proud", "calm"], 0, "„I was shocked”."),
   MC("What will Ioana do with some of the prize money?", ["buy a robot", "make pots for a hospital", "start a company"], 1, "„twenty more pots for a children's hospital”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: pasivul și participiile', rule="Pasivul are nevoie de <b>be</b>: <s>It made in China</s> → <i>It <b>was</b> made in China</i>. Participii neregulate: <i>make → made, write → written, build → built, give → given</i>.",
  items=[
   FIX("This phone made in China.", ["This phone was made in China.", "This phone is made in China."], "Lipsește be: was / is made."),
   FIX("The book was writed by a famous scientist.", ["The book was written by a famous scientist."], "write → written."),
   FIX("The computers was given to the school last year.", ["The computers were given to the school last year."], "Plural → were."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: some / any, much / many', rule="<b>some</b> în propoziții afirmative, <b>any</b> în întrebări și negații. <b>many</b> + plural (numărabile), <b>much</b> + nenumărabile (water, time, money).",
  items=[
   MC("Have you got ___ batteries? Mine are dead.", ["some", "any", "much", "a"], 1, "Întrebare → any."),
   TXT("Complete with much or many: How ___ time do you spend on your phone every day?", ["much"], "time = nenumărabil → much."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=PRON_RULE, items=[
   READ("The telephone was invented more than a hundred years ago."),
   READ("Most smartphones are made in factories in Asia."),
   READ("My laptop needs to be charged every evening."),
   READ("Can you show me how to download this app?"),
   READ("The first robots were used in car factories."),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 3 și 4', rule="Vorbește despre fiecare idee, compară-le și alege. La partea 4 dă motive și exemple.",
  items=[
   SPEAK("<b>Partea 3.</b> A friend wants to spend less time on screens. Here are some ideas:<br>📵 no phone during meals · ⏰ a time limit on games · 📚 a book club · "
         "🚴 a new sport · 🛌 no screens one hour before bed.<br>Talk about the ideas, then say which one would help most and why.", 90,
         ["Talk about at least 3 ideas.", "Would it be easy or difficult? Why?", "Compare them.", "Choose one and give two reasons."],
         SPEAK_CHECK + ["Folosește „It would be…”, „If he…, he would…”?"]),
   SPEAK("<b>Partea 4.</b> Which invention do you think is the most important? Why?", 40, ["Your choice", "Two reasons"], SPEAK_CHECK),
   SPEAK("<b>Partea 4.</b> Do you think children use phones too much? Why or why not?", 40, ["Your opinion", "An example from your life"], SPEAK_CHECK),
 ]),
 dict(kind='W2', title='Scriere · Partea 2: articol', rule="Titlu, un început care atrage atenția, motive și exemple. Cam 100 de cuvinte.",
  items=[
   WRITE("You see this notice in an English magazine for teenagers:<div class='etext'><b>Articles wanted: Could you live without your phone for a week?</b><br>"
         "What would be difficult? What would be easy? Would it be good for you?</div>Write your article. Write about 100 words.", 90, 120,
         "<b>A week without my phone</b><br>Could you switch off your phone for seven days? I think I could, but it wouldn't be easy. "
         "The most difficult thing would be talking to my friends, because we organise everything in a group chat. I would also miss music on the way to school. "
         "On the other hand, it would be easy to stop playing games, and I would probably sleep better, because I often look at my screen in bed. "
         "In my opinion, a week without a phone would be good for everyone. We would talk more and notice the world around us. Why don't you try it?",
         ["Are titlu și un început care atrage atenția?", "Răspunde la toate cele 3 întrebări?", "Folosește „would” corect?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 11
dict(nr=11, tema='Who / which / where / whose · -ing sau to · timp liber', sections=[
 dict(kind='grammar', title='Gramatică: propoziții relative; -ing sau to + verb', rule=
  "<b>who</b> = pentru persoane, <b>which</b> = pentru lucruri, <b>where</b> = pentru locuri, <b>whose</b> = al cui: <i>the boy <b>whose</b> dog won</i>.<br>"
  "După <i>enjoy, finish, mind, avoid, be good at, be interested in</i> → verb + <b>-ing</b>: <i>I enjoy <b>reading</b>.</i><br>"
  "După <i>want, decide, hope, learn, would like, plan</i> → <b>to</b> + verb: <i>I want <b>to learn</b> chess.</i>",
  items=[
   MC("That's the café ___ we met for the first time.", ["which", "who", "where", "whose"], 2, "Loc → where."),
   MC("She's the girl ___ brother plays in a band.", ["who", "whose", "which", "that"], 1, "Al cui frate → whose."),
   MC("I really enjoy ___ board games with my family.", ["play", "to play", "playing", "played"], 2, "enjoy + -ing."),
   TXT("Complete with the correct form (learn): Next year I want ___ the guitar.", ["to learn"], "want + to + verb."),
 ]),
 dict(kind='vocab', title='Vocabular: timp liber și divertisment', rule=
  "<i>a hobby, a board game, a concert, a play</i> (piesă de teatru), <i>an exhibition</i> (expoziție), <i>a band, a fan, take up a hobby</i> (a te apuca de), "
  "<i>be keen on / be into</i> = a-ți plăcea mult.",
  items=[
   MC("We went to an ___ of modern art at the museum.", ["exhibition", "exhibit", "exposure", "expedition"], 0, "an exhibition = o expoziție."),
   MC("My brother has ___ up chess. He plays every evening now.", ["picked", "taken", "made", "set"], 1, "take up a hobby = a te apuca de ceva."),
   TXT("Complete with ONE word: I'm really keen ___ photography.", ["on"], "be keen on."),
 ]),
 dict(kind='R3', title='Citire · Partea 3: text lung', rule="5 întrebări cu 4 variante. Ultima e despre tot textul.",
  text="<p><b>How I became a board game designer at twelve</b><br>It all started on a rainy weekend at my grandparents' house, where there was no internet. "
       "My cousins and I were bored, so my grandad brought out an old box of games. Most of them were missing pieces, so we decided to invent our own.</p>"
       "<p>Our first game was about a race through a jungle. The rules were far too complicated, and the first game lasted three hours. My grandmother, who is the most honest "
       "person I know, said it was the most boring evening of her life! Instead of giving up, we made the rules simpler and added cards with surprises.</p>"
       "<p>Back home, I kept thinking about it. I watched videos made by real game designers, and I learned that the best games are easy to learn but difficult to master. "
       "I started testing my game with friends at school during lunch, and they gave me ideas which made it much better.</p>"
       "<p>Last spring, my teacher suggested entering a competition for young inventors. My game didn't win, but one of the judges, whose company makes educational games, "
       "asked if she could show it to her team. I don't know what will happen, but I've already started designing my next game.</p>",
  items=[
   MC("Why did the writer and his cousins invent a game?", ["Their grandad asked them to.", "The old games were not complete.", "They wanted to win a competition.", "They didn't like their grandparents' games."], 1, "„Most of them were missing pieces”."),
   MC("What did the grandmother think of the first game?", ["It was too short.", "It was very exciting.", "It was very boring.", "It was too easy."], 2, "„the most boring evening of her life”."),
   MC("What did the writer learn from the videos?", ["Good games are simple to learn.", "Games should have a lot of rules.", "Designers work in big teams.", "Games for children should be short."], 0, "„easy to learn but difficult to master”."),
   MC("How did his school friends help?", ["They drew the cards.", "They paid for the game.", "They suggested improvements.", "They entered the competition."], 2, "„they gave me ideas which made it much better”."),
   MC("What is the best title for the text?", ["A boring weekend at my grandparents'", "From a rainy weekend to a real game", "How to win a competition", "Why I don't like computer games"], 1, "Povestea merge de la weekendul ploios la un joc adevărat."),
 ]),
 dict(kind='R6', title='Citire · Partea 6: text cu spații (un cuvânt)', rule="Un singur cuvânt în fiecare spațiu: pronume relative, prepoziții, verbe ajutătoare.",
  text="<p><b>Our town's new youth centre</b><br>Last month a new youth centre opened in the old cinema, (1) ___ had been empty for ten years. It's a place (2) ___ teenagers can "
       "meet, do homework or try new hobbies. There's a music room, a small stage and a games area. My favourite part is the art studio, which is run by a local artist (3) ___ "
       "paintings are in the city museum. I'm interested (4) ___ drawing comics, so I go there every Wednesday. Everything is free, but you have (5) ___ sign up online. "
       "If you haven't been there yet, you should go. You won't regret (6) ___!</p>",
  items=[
   TXT("(1)", ["which"], "the old cinema, which… (lucru)."),
   TXT("(2)", ["where"], "a place where (loc)."),
   TXT("(3)", ["whose"], "an artist whose paintings… (ale cui)."),
   TXT("(4)", ["in"], "interested in."),
   TXT("(5)", ["to"], "have to sign up."),
   TXT("(6)", ["it"], "You won't regret it."),
 ]),
 dict(kind='L1', title='Ascultare · Partea 1: fragmente scurte', rule="Fiecare fragment se aude de cel mult două ori.",
  items=[
   MC("What is the girl's new hobby?", ["🎨 painting", "🎸 playing the guitar", "♟️ chess"], 1, "Pictura s-a terminat, șahul e al fratelui.",
      audio=[('B', "I used to paint a lot, but now I've taken up the guitar. My brother keeps asking me to play chess, but I'm not interested.")]),
   MC("Where are they going on Saturday evening?", ["🎬 to the cinema", "🎭 to the theatre", "🎤 to a concert"], 1, "Concertul e sold out; cinema data viitoare.",
      audio=[('A', "Are we going to the concert on Saturday?"), ('D', "It's sold out, so I've booked tickets for the play at the theatre instead. We can see a film next week.")]),
   MC("What time does the film start?", ["6:45", "7:15", "7:30"], 1, "Reclamele de la 6:45, filmul pe la 7:15.",
      audio=[('E', "The cinema opens at quarter to seven, and there are adverts for half an hour, so the film itself starts at about quarter past seven.")]),
   MC("Which game did the boy get for his birthday?", ["🧩 a puzzle", "🎲 a board game", "🎮 a video game"], 1, "Voia joc video, a primit joc de societate.",
      audio=[('F', "I wanted a video game, but my parents gave me a board game instead. Actually, it's brilliant. We played it all evening.")]),
   MC("How much is a ticket for a student?", ["5 euros", "8 euros", "10 euros"], 0, "Adulți 10, elevi jumătate = 5.",
      audio=[('C', "Tickets are ten euros for adults, and students pay half price. Children under six get in free.")]),
   MC("What does the girl do on Sunday mornings?", ["🏊 she goes swimming", "🛌 she sleeps late", "🌳 she walks the dog"], 2, "„I always walk our dog in the park”.",
      audio=[('B', "On Sundays I'd love to sleep late, but I always walk our dog in the park, and in the afternoon I go swimming.")]),
   MC("Which photo did the boy put on the poster?", ["🏔️ the mountains", "🌅 the sunset", "🐻 the bear"], 2, "Ursul e cel mai neobișnuit.",
      audio=[('D', "I had a lovely one of the mountains and one of the sunset, but in the end I used the bear, because nobody else had a photo like that.")]),
 ]),
 dict(kind='L3', title='Ascultare · Partea 3: completează notițele', rule="Un cuvânt, un număr sau o oră în fiecare spațiu.",
  audio="Hello and welcome to Radio Teen. Here's what's on in town this weekend. On Friday evening the school band Blue Planet is playing in the main square. The concert starts "
        "at seven, and it's free. On Saturday the science museum has a special exhibition about dinosaurs. Children under twelve can try a fossil hunt in the garden. "
        "Tickets cost twenty lei, and you can buy them online. On Sunday there's a board game festival at the library, from ten in the morning until four. "
        "You can learn new games and meet the people who designed them. Don't forget to bring a friend, because most games need at least three players.",
  items=[
   TXT("Name of the band: Blue ___", ["planet"], "„Blue Planet”."),
   TXT("The concert starts at: ___", ["7", "7:00", "seven", "7 o'clock", "seven o'clock", "7pm", "7 pm", "19:00"], "„starts at seven”."),
   TXT("The exhibition is about ___", ["dinosaurs", "dinosaur"], "„an exhibition about dinosaurs”."),
   TXT("Ticket price: ___ lei", ["20", "twenty"], "„Tickets cost twenty lei”."),
   TXT("The board game festival is at the ___", ["library"], "„at the library”."),
   TXT("Most games need at least ___ players", ["3", "three"], "„at least three players”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: who / which și -ing', rule="<b>who</b> pentru oameni, <b>which</b> pentru lucruri (nu <s>what</s>). După <i>enjoy / finish / be good at</i> → -ing. Ortografie: <i>swim → swimming, write → writing</i>.",
  items=[
   FIX("I have a friend which plays the piano.", ["I have a friend who plays the piano."], "Persoană → who."),
   FIX("This is the game what I told you about.", ["This is the game which I told you about.", "This is the game that I told you about.", "This is the game I told you about."], "Lucru → which / that (nu what)."),
   FIX("I enjoy swiming and writting stories.", ["I enjoy swimming and writing stories."], "swimming (dublat), writing (fără dublare)."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: like / love / hate + -ing, can', rule="<i>I like / love / hate / don't mind</i> + -ing. <b>can</b> + verb fără to: <i>She can swim.</i>",
  items=[
   MC("My sister hates ___ up early.", ["get", "to getting", "getting", "gets"], 2, "hate + -ing."),
   TXT("Make it negative: I can play the drums. → I ___ play the drums.", ["can't", "cannot", "can not"], "can → can't / cannot."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=PRON_RULE, items=[
   READ("I enjoy playing board games with my cousins."),
   READ("This is the town where my grandparents live."),
   READ("She's the girl whose brother plays in a band."),
   READ("We decided to go to the cinema on Saturday."),
   READ("Would you like to come to the concert with us?"),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 1 și 2', rule="Dă detalii: ce, cu cine, cât de des, de ce îți place.",
  items=[
   SPEAK("<b>Partea 1.</b> What do you enjoy doing in your free time?", 30, ["What? Who with?", "How often?", "Why do you enjoy it?"], SPEAK_CHECK + ["Folosește enjoy / like + -ing corect?"]),
   SPEAK("<b>Partea 1.</b> Tell me about a hobby you would like to take up in the future.", 30, ["What is it?", "Why would you like to try it?"], SPEAK_CHECK),
   SPEAK("<b>Partea 2.</b> Describe the photo. Talk about the people, the place and what they are doing.", 60,
         ["Where are they? (at home, around a table…)", "Who can you see?", "What are they doing? (playing a board game…)", "How do they feel? How do you know?"],
         SPEAK_CHECK + ["Folosește „It looks like / They seem to be…”?"],
         img='img/speak-boardgame.jpg', credit='Foto: Bill Branson, „Family playing a board”, domeniu public, Wikimedia Commons'),
 ]),
 dict(kind='W2', title='Scriere · Partea 2: poveste', rule="Povestea se termină cu propoziția dată. Folosește trecutul, paragrafe și un început care te prinde. Cam 100 de cuvinte.",
  items=[
   WRITE("Write a story that <b>ends</b> with this sentence:<div class='etext'><i>It was the best concert I had ever been to.</i></div>Write about 100 words.", 90, 120,
         "When my aunt gave me two tickets for a rock concert, I didn't feel very excited. I had never heard of the band, and the concert was on a school night.<br>"
         "My best friend, who loves music, came with me. When we arrived, the hall was full of people who were singing and dancing before the music had even started.<br>"
         "Then the lights went down and the band came on. The singer jumped into the crowd, and suddenly everyone was singing together, including me! "
         "We got home after midnight, tired but happy. It was the best concert I had ever been to.",
         ["Se termină cu propoziția dată?", "Are început, mijloc și sfârșit?", "Trecutul folosit corect?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 12 (mini-test + recapitulare)
dict(nr=12, tema='Mini-test 2 · recapitulare: vorbirea indirectă, phrasal verbs', test=True,
 intro="<b>Mini-test cu recapitulare.</b> Primele două secțiuni sunt lecții scurte (vorbirea indirectă și câteva phrasal verbs). Restul e ca la examen: lucrează fără să "
       "deschizi „Răspunsurile” până termini o secțiune. Durează cam 70 de minute.",
 sections=[
 dict(kind='grammar', title='Recapitulare: vorbirea indirectă (pe scurt)', rule=
  "Când povestim ce a spus cineva, verbul face de obicei <b>un pas în trecut</b>: <i>“I <b>am</b> tired.” → She said (that) she <b>was</b> tired.</i> "
  "<i>will → would, can → could, present simple → past simple</i>.<br>Pronumele se schimbă și ele: <i>“I like <b>your</b> bike.” → He said he liked <b>my</b> bike.</i><br>"
  "<b>say</b> fără persoană (<i>she said that…</i>), <b>tell</b> cu persoană (<i>she told <b>me</b> that…</i>).",
  items=[
   MC("“I'm hungry,” said Tom. → Tom said that he ___ hungry.", ["is", "was", "were", "has been"], 1, "am → was."),
   MC("“I will call you later,” Ana said. → Ana said she ___ call me later.", ["will", "would", "can", "is going"], 1, "will → would."),
   MC("She ___ me that the test was easy.", ["told", "said", "spoke", "talked"], 0, "tell + persoană: told me."),
   TXT("Complete: “I can swim,” said Dan. → Dan said that he ___ swim.", ["could"], "can → could."),
 ]),
 dict(kind='vocab', title='Recapitulare: phrasal verbs uzuale', rule=
  "<i>look after</i> = a avea grijă de · <i>look for</i> = a căuta · <i>give up</i> = a renunța · <i>find out</i> = a afla · <i>turn on / off</i> = a porni / a opri · "
  "<i>get on with</i> = a se înțelege cu · <i>set off</i> = a porni la drum.",
  items=[
   MC("Can you ___ my cat while I'm on holiday?", ["look for", "look after", "look at", "look up"], 1, "look after = a avea grijă de."),
   MC("Don't ___ up! You're nearly at the top.", ["give", "get", "take", "put"], 0, "give up = a renunța."),
   TXT("Complete with ONE word: I get ___ well with my sister. We never argue.", ["on"], "get on (well) with = a se înțelege bine cu."),
 ]),
 dict(kind='R2', title='Citire · Partea 2: potrivește persoanele cu textele', rule="5 persoane, 8 texte. Textul ales trebuie să bifeze toate dorințele persoanei.",
  text="<p><b>Weekend trips for families</b></p>"
       "<p><b>A · Lake Snagov boat day</b> — Rent a boat for two hours, then have lunch at the lakeside restaurant. Under-tens must wear life jackets.</p>"
       "<p><b>B · Prahova Valley train ride</b> — A slow historic train through the mountains. You can't bring pets, but there's a café on board.</p>"
       "<p><b>C · Horse riding in the hills</b> — Lessons for complete beginners, with a short ride in the forest. From 10 years old.</p>"
       "<p><b>D · Salt mine adventure</b> — Visit an underground salt mine with a playground, sports courts and a museum. Warm clothes needed: it's 12 °C all year.</p>"
       "<p><b>E · Farm weekend</b> — Stay on a farm, feed the animals and make your own cheese. Dogs welcome.</p>"
       "<p><b>F · Castle tour</b> — A guided tour of a famous castle, in Romanian or English. Not suitable for wheelchairs.</p>"
       "<p><b>G · Cave walk</b> — A two-hour walk through a cave with an expert. Strong shoes needed; not for children under 8.</p>"
       "<p><b>H · Adventure park</b> — Climbing ropes high in the trees, three levels of difficulty. Closed in winter.</p>",
  items=[
   MC("The Popescu family want to do something together in January, when it's very cold outside. Their children are 6 and 12 and love sports.", LETTERS, 3, "D: sub pământ, aceeași temperatură tot anul, terenuri de sport."),
   MC("Matei's family want to take their dog with them and learn how food is made.", LETTERS, 4, "E: câini acceptați, brânză făcută de ei."),
   MC("Sara (11) has never been on a horse but would love to try.", LETTERS, 2, "C: pentru începători, de la 10 ani."),
   MC("Victor's grandparents want to see the mountains without walking a lot, and stop for a coffee.", LETTERS, 1, "B: trenul prin munți, cafenea în tren."),
   MC("The Ionescus want a tour in English for their visitors from Canada.", LETTERS, 5, "F: tur ghidat și în engleză."),
 ]),
 dict(kind='R5', title='Citire · Partea 5: text cu spații (variante)', rule="Alege cuvântul care merge cu ce e înainte și după spațiu.",
  text="<p><b>The day I gave up sugar</b><br>Last January my dentist told me that I had to (1) ___ down on sweets. I decided to (2) ___ myself a challenge: no sugar for a month. "
       "The first week was really hard, (3) ___ in the evenings, when I usually had chocolate. My friends didn't (4) ___ me when I said I would do it for a whole month. "
       "But after two weeks I stopped (5) ___ about sweets all the time, and I noticed that fruit tasted much sweeter. I've (6) ___ out that I don't really need sugar to feel happy.</p>",
  items=[
   MC("(1)", ["cut", "take", "put", "bring"], 0, "cut down on = a reduce."),
   MC("(2)", ["make", "do", "set", "take"], 2, "set yourself a challenge = a-ți propune o provocare."),
   MC("(3)", ["exactly", "specially", "especially", "certainly"], 2, "especially = mai ales."),
   MC("(4)", ["agree", "believe", "think", "expect"], 1, "believe someone = a crede pe cineva."),
   MC("(5)", ["to think", "thought", "think", "thinking"], 3, "stop + -ing = a nu mai face ceva."),
   MC("(6)", ["found", "known", "looked", "learned"], 0, "find out = a afla."),
 ]),
 dict(kind='L2', title='Ascultare · Partea 2: dialoguri scurte', rule="6 dialoguri, câte 3 variante. Ascultă până la capăt.",
  items=[
   MC("What did the teacher tell the boy?", ["His project was too short.", "He should add more pictures.", "He had to finish it by Friday."], 0, "„She said it was too short”.",
      audio=[('E', "What did Mrs Radu say about your project?"), ('D', "She said it was too short. The pictures were fine, and I've got until next Wednesday to finish it.")]),
   MC("How does the girl feel about moving to a new school?", ["excited", "worried", "angry"], 1, "„I'm worried I won't make any friends”.",
      audio=[('C', "Are you looking forward to your new school?"), ('A', "Not really. It's a great school, but I'm worried I won't make any friends.")]),
   MC("Why was the boy late?", ["He missed the bus.", "He had to look after his sister.", "He couldn't find his keys."], 1, "„my mum asked me to look after my little sister”.",
      audio=[('F', "Sorry I'm late! My mum asked me to look after my little sister until my grandma arrived.")]),
   MC("What does the girl think of the new sports centre?", ["It's too far away.", "It's too expensive.", "It's very modern."], 1, "„it costs a fortune”.",
      audio=[('B', "Have you been to the new sports centre?"), ('E', "Once. It's really close to my house and everything is modern, but it costs a fortune. I can't go every week.")]),
   MC("What has the boy decided to do?", ["give up football", "join a different team", "train more often"], 2, "„I'm going to train three times a week”.",
      audio=[('A', "Are you still in the football team?"), ('D', "Yes. I thought about giving up after we lost again, but I'm going to train three times a week instead of two.")]),
   MC("What does the girl say about the book?", ["The ending is surprising.", "It's difficult to understand.", "The film is better."], 0, "„the ending is totally unexpected”.",
      audio=[('F', "Is the book good?"), ('B', "Brilliant. It's easy to read and the ending is totally unexpected. Don't watch the film first!")]),
 ]),
 dict(kind='L4', title='Ascultare · Partea 4: interviu', rule="Citește întrebările înainte. 6 întrebări, câte 3 variante.",
  audio=[('C', "My guest today is Elena, who is fourteen and has just walked the whole length of a mountain trail with her father. Elena, how long was the walk?"),
         ('A', "About a hundred and fifty kilometres. We set off in July and it took us nine days."),
         ('C', "Whose idea was it?"),
         ('A', "My dad's. He did the same trail with his father when he was my age, and he always told me it was the best holiday of his life."),
         ('C', "What was the hardest part?"),
         ('A', "Not the walking, actually. It was carrying everything on our backs. On the third day my bag felt like it was full of stones, so we sent some things home by post."),
         ('C', "Did you ever want to give up?"),
         ('A', "Once, on the fifth day. It rained all day and my boots were wet. But then a family let us sleep in their barn and gave us hot soup, and I felt much better."),
         ('C', "What did you learn about yourself?"),
         ('A', "That I'm stronger than I thought. And that I don't need my phone as much as I believed. There was no signal for most of the trip!"),
         ('C', "Would you do it again?"),
         ('A', "Definitely. Next time I'd like to bring my best friend, and maybe my own child one day, like my dad.")],
  items=[
   MC("How long did the walk take?", ["five days", "nine days", "fifteen days"], 1, "„it took us nine days”."),
   MC("Why did Elena's father want to do the walk?", ["He had done it as a boy.", "He wanted to get fit.", "Elena asked him to."], 0, "„He did the same trail with his father when he was my age”."),
   MC("What was the most difficult thing for Elena?", ["walking long distances", "carrying a heavy bag", "sleeping outside"], 1, "„carrying everything on our backs”."),
   MC("What made Elena feel better on the fifth day?", ["The rain stopped.", "She phoned her friends.", "Some people helped them."], 2, "„a family let us sleep in their barn and gave us hot soup”."),
   MC("What did Elena learn?", ["She needs her phone more than she thought.", "She prefers walking alone.", "She is stronger than she believed."], 2, "„I'm stronger than I thought”."),
   MC("Who would Elena like to take next time?", ["her best friend", "her mother", "her cousin"], 0, "„I'd like to bring my best friend”."),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 3 și 4', rule="Vorbește despre fiecare idee, compară și alege. La partea 4 dă motive și exemple.",
  items=[
   SPEAK("<b>Partea 3.</b> Your class wants to raise money for a children's hospital. Here are some ideas:<br>🧁 a cake sale · 🎵 a concert · 🏃 a sponsored run · "
         "📚 a second-hand book sale · 🎨 an art exhibition.<br>Talk about the ideas, then say which one would raise the most money and why.", 90,
         ["Talk about at least 3 ideas.", "Is it easy to organise? Who would come?", "Compare them.", "Choose one and give two reasons."], SPEAK_CHECK + ["Compară ideile și alege una, cu motive?"]),
   SPEAK("<b>Partea 4.</b> Is it important for young people to help others? Why?", 40, ["Your opinion", "An example"], SPEAK_CHECK),
   SPEAK("<b>Partea 4.</b> Tell me about something useful that a teacher or a parent told you.", 40, ["What did they say? (She told me that…)", "Why was it useful?"], SPEAK_CHECK + ["Folosește vorbirea indirectă (He said that…)?"]),
 ]),
 dict(kind='W1', title='Scriere · Partea 1: e-mail', rule="Folosește toate cele 4 notițe. Cam 100 de cuvinte.",
  items=[
   WRITE("Read this email from your English friend Jack and the notes you have made.<div class='etext'>Hi Robert,<br>Guess what? My parents said I can visit you in the spring holidays! <b>[Brilliant!]</b><br>"
         "What's the weather like in April? <b>[Tell Jack]</b><br>What should I bring? <b>[Explain]</b><br>What shall we do together? <b>[Suggest…]</b><br>See you soon,<br>Jack</div>"
         "Write your email to Jack using <b>all the notes</b>. Write about 100 words.", 90, 110,
         "Hi Jack,<br>That's brilliant news! I can't wait to see you. In April the weather in Bucharest is usually warm and sunny, about twenty degrees, but it sometimes rains, "
         "so bring a jacket and an umbrella. You should also bring trainers, because we'll walk a lot, and your swimming things if you'd like to go to the pool. "
         "I think we should visit the old town and the science museum, and if the weather is good, we could cycle in the park and have a picnic. "
         "My mum said she would take us to the mountains for a day!<br>See you soon,<br>Robert",
         ["Folosește toate cele 4 notițe?", "Salut și încheiere?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
]
