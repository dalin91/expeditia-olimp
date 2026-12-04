# Traseul de engleză B1 → B2: misiuni pe formatul B1 Preliminary for Schools (citire 1–6, ascultare 1–4,
# scriere 1–2, vorbire 1–4), plus gramatică, vocabular, „atenție la scris” și o recapitulare scurtă de la școală.
# Conținut ORIGINAL, scris după formatul public Cambridge; nu e copiat din teste, manuale sau culegeri.
# Ordinea temelor urmează lipsurile din testul de plasare (docs/engleza/plasare-2026-12.md).
#
# În 4 misiuni apare fiecare parte de examen cel puțin o dată (rotație), apoi ciclul se reia.
# Ascultările se generează cu Piper (content/build_audio.py). Voci: D = vocea principală (aleasă de părinte),
# A, B = femei (britanic), C = bărbat (britanic), E = femeie (american), F = bărbat (american).
#   un șir de caractere = citit de D; o listă [(voce, text), ...] = dialog.

def MC(q, o, a, why, audio=None): return dict(t='mc', q=q, o=o, a=a, why=why, audio=audio)
def TXT(q, acc, why): return dict(t='txt', q=q, acc=acc, why=why)
def FIX(q, acc, why): return dict(t='fix', q=q, acc=acc, why=why)
def WRITE(q, mn, mx, model, check): return dict(t='write', q=q, min=mn, max=mx, model=model, check=check)
def READ(text): return dict(t='read', q=text)   # citit cu voce tare, verificat automat cu Whisper
def SPEAK(q, secs, tips, check, img=None, credit=None):
    return dict(t='speak', q=q, secs=secs, tips=tips, check=check, img=img, credit=credit)

LETTERS = list('ABCDEFGH')
SPEAK_CHECK = ["Răspunde la întrebare și dă detalii sau un exemplu?", "Vorbește cursiv, fără pauze foarte lungi?",
               "Gramatica (timpuri, ordinea cuvintelor) e în mare corectă?", "Se înțelege bine ce spune (pronunție)?"]

MISSIONS = [
# ============================================================================================== 1
dict(nr=1, tema='So / such … that · do și make', sections=[
 dict(kind='grammar', title='Gramatică: so … that / such … that', rule=
  "<b>so</b> + adjectiv / adverb + <b>that</b>: <i>It was <b>so</b> cold <b>that</b> we stayed inside.</i><br>"
  "<b>such</b> + (a/an) + adjectiv + substantiv + <b>that</b>: <i>It was <b>such a</b> cold day <b>that</b> we stayed inside.</i><br>"
  "La plural și la substantive nenumărabile nu se pune a/an: <i>such nice people</i>, <i>such good weather</i>.",
  items=[
   MC("The film was ___ boring that I fell asleep.", ["so", "such", "such a", "too"], 0, "boring e adjectiv singur → so."),
   MC("It was ___ interesting book that I read it in two days.", ["so", "such", "such an", "so an"], 2, "a/an + adjectiv + substantiv → such an (interesting începe cu vocală)."),
   MC("We had ___ terrible weather that the match was cancelled.", ["such", "so", "such a", "too"], 0, "weather e nenumărabil → such, fără a."),
   TXT("Rewrite with SUCH (start: It was ...): The day was so hot that we went swimming.",
       ["it was such a hot day that we went swimming"], "so + hot → such a hot day."),
 ]),
 dict(kind='vocab', title='Vocabular: do sau make?', rule=
  "<b>do</b> = activități, muncă, sarcini: <i>do homework, do the shopping, do a favour, do your best</i>.<br>"
  "<b>make</b> = a crea, a produce ceva: <i>make a mistake, make a decision, make friends, make a noise</i>.",
  items=[
   MC("Could you ___ me a favour and close the window?", ["make", "do", "give", "take"], 1, "do someone a favour — colocație fixă."),
   MC("Don't worry if you ___ a mistake. Just try again.", ["do", "have", "make", "take"], 2, "make a mistake."),
   TXT("Complete with do or make: It's hard to ___ friends at a new school.", ["make"], "make friends."),
 ]),
 dict(kind='R1', title='Citire · Partea 1: mesaje și anunțuri', rule=
  "La examen: 5 texte scurte (anunțuri, mesaje, etichete). Citește fiecare text și alege ce spune <b>de fapt</b>. "
  "Atenție la cuvinte ca <i>only, must, instead, before</i>.",
  items=[
   MC("<div class='etext'><b>SWIMMING POOL</b><br>Children under 10 must be with an adult at all times.<br>Lockers: bring a 1 leu coin.</div>What does the notice say?",
      ["Young children need an adult with them.", "Children can't use the pool.", "You can buy coins at the pool."], 0, "„must be with an adult” = au nevoie de un adult."),
   MC("<div class='etext'><b>Dan → Mum</b><br>The bus is late again 😕 I'll be home at 6, not 5:30. Can you keep my dinner warm?</div>Why did Dan send the message?",
      ["to ask his mum to collect him", "to ask what's for dinner", "to say he'll get home later than usual"], 2, "„I'll be home at 6, not 5:30”."),
   MC("<div class='etext'><b>To: Drama Club</b><br>Thursday's meeting is cancelled because the hall is being painted. We'll meet on Friday at the same time instead. – Ms Pop</div>",
      ["The drama club will meet on a different day.", "The club needs help to paint the hall.", "The meeting on Thursday will start later."], 0, "„We'll meet on Friday … instead”."),
   MC("<div class='etext'><b>ORANGE JUICE</b><br>Keep in the fridge after opening and drink within 3 days.</div>",
      ["You must drink it on the day you buy it.", "Put it in the fridge before you open it.", "Once it is open, keep it cold and finish it soon."], 2, "„after opening … within 3 days”."),
   MC("<div class='etext'><b>LIBRARY</b><br>Books can be borrowed for two weeks. Need them for longer? Renew online or at the desk.</div>",
      ["You can never keep books for more than two weeks.", "You can keep books longer if you renew them.", "You can only renew books at the desk."], 1, "„Renew online or at the desk”."),
 ]),
 dict(kind='R5', title='Citire · Partea 5: text cu spații (variante)', rule=
  "La examen: un text cu 6 spații; pentru fiecare alegi cuvântul potrivit din 4. Contează <b>colocațiile</b> și cuvântul care merge cu ce urmează (ex. <i>managed <b>to</b></i>).",
  text="<p><b>A summer job</b><br>Last summer my cousin Ana got her first job at a café near the beach. At first she (1) ___ a lot of mistakes, "
       "like bringing the wrong drinks to tables. But the owner was very patient and (2) ___ her how to remember orders. After a week she felt much more (3) ___. "
       "The best part of the job was meeting people from different countries. Ana (4) ___ to practise her English every day, and some tourists even (5) ___ her "
       "useful tips about studying abroad. By the end of August she had saved enough money to (6) ___ a new laptop.</p>",
  items=[
   MC("(1)", ["did", "made", "took", "had"], 1, "make a mistake."),
   MC("(2)", ["explained", "showed", "said", "spoke"], 1, "show someone how to… (explain nu primește her fără to)."),
   MC("(3)", ["clever", "careful", "confident", "polite"], 2, "felt more confident = mai sigură pe ea."),
   MC("(4)", ["succeeded", "achieved", "could", "managed"], 3, "manage to + verb (succeed merge cu in + -ing)."),
   MC("(5)", ["told", "gave", "said", "spoke"], 1, "give someone tips."),
   MC("(6)", ["pay", "spend", "buy", "cost"], 2, "buy a laptop."),
 ]),
 dict(kind='L1', title='Ascultare · Partea 1: fragmente scurte', rule=
  "La examen: 7 fragmente scurte; pentru fiecare alegi imaginea potrivită (aici: varianta potrivită). "
  "Atenție: de obicei se aud <b>toate</b> variantele, dar doar una răspunde la întrebare. Fiecare fragment se aude de cel mult două ori.",
  items=[
   MC("How will Sara get to the concert?", ["🚌 by bus", "🚗 by car", "🚲 by bike"], 1, "Tatăl o duce cu mașina; cu bicicleta vine acasă.",
      audio=[('C', "Are you taking the bus to the concert, Sara?"), ('A', "I was going to, but my dad offered to drive me there. My sister and I will cycle home afterwards.")]),
   MC("What did the boy buy at the market?", ["🍓 strawberries", "🍎 apples", "🍒 cherries"], 2, "Căpșunile se terminaseră, merele le cumpărase mama.",
      audio="I wanted to get some strawberries, but they'd sold out, so I bought cherries instead. Mum had already bought the apples."),
   MC("What will the weather be like on Saturday?", ["☀️ sunny", "🌧️ rainy", "❄️ snowy"], 0, "„Saturday will be sunny, although quite cold”.",
      audio="Friday will be wet and windy, but the rain will clear overnight, and Saturday will be sunny, although quite cold. Snow is possible on Sunday in the mountains."),
   MC("Where are the girl's keys?", ["🎒 in her bag", "🧥 in her jacket", "🍽️ on the kitchen table"], 2, "„they're on the kitchen table”.",
      audio=[('B', "Dad, have you seen my keys? They're not in my bag."), ('D', "Did you check your jacket pocket?"), ('B', "Yes, nothing there."), ('D', "Look, they're on the kitchen table, next to the fruit bowl.")]),
   MC("What time does the film start?", ["7:00", "7:15", "9:00"], 1, "La 7 se deschid ușile; filmul începe la 7 și un sfert.",
      audio=[('C', "The film starts at seven, doesn't it?"), ('A', "No, that's when the cinema opens its doors. The film itself starts at quarter past seven, and it finishes at nine.")]),
   MC("Which sport does Mark do now?", ["⚽ football", "🎾 tennis", "🏊 swimming"], 2, "„now I go swimming three times a week”.",
      audio="I played football for years, but after I hurt my knee I stopped. I tried tennis for a while, but now I go swimming three times a week. It's much better for my knee."),
   MC("What did Ella's aunt give her?", ["📚 a book", "⌚ a watch", "🎧 headphones"], 1, "Mătușa voia o carte, dar i-a dat un ceas; căștile sunt de la părinți.",
      audio=[('E', "So what did you get for your birthday, Ella?"), ('B', "My aunt was going to give me a book, but in the end she gave me a watch. And my parents got me the headphones I wanted.")]),
 ]),
 dict(kind='L3', title='Ascultare · Partea 3: completează notițele', rule=
  "La examen: asculți un singur vorbitor și completezi 6 notițe cu <b>un cuvânt, un număr sau o dată</b>. Scrie exact ce auzi; ortografia contează.",
  audio="Hello everyone, and welcome to the information evening for the Young Explorers summer camp. The camp takes place at Lake Snagov, and this year it runs "
        "from the fourteenth to the twenty-first of July. Every morning there are outdoor activities: kayaking, orienteering and rock climbing. In the afternoons "
        "you can choose between photography and cooking. The price is one thousand two hundred lei, which includes all meals and equipment, but not the bus. "
        "You will need to bring a sleeping bag, a torch and strong shoes. Mobile phones are allowed, but only in the evenings. "
        "To book a place, please visit our website before the thirtieth of April.",
  items=[
   TXT("Camp dates: 14th to ___ July", ["21", "21st", "twenty-first", "twenty first"], "„from the fourteenth to the twenty-first of July”."),
   TXT("Morning activities: kayaking, orienteering and ___", ["rock climbing", "climbing", "rock-climbing"], "„kayaking, orienteering and rock climbing”."),
   TXT("Afternoons: photography or ___", ["cooking"], "„photography and cooking”."),
   TXT("The price does NOT include the ___", ["bus", "bus trip", "bus ticket"], "„includes all meals and equipment, but not the bus”."),
   TXT("Bring: a sleeping bag, a ___ and strong shoes", ["torch", "flashlight"], "„a sleeping bag, a torch and strong shoes”."),
   TXT("Phones: only in the ___", ["evenings", "evening"], "„only in the evenings”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: majuscule', rule=
  "Cu literă mare: <b>I</b> (eu), începutul propoziției, limbi și naționalități (<i>English, Romanian</i>), zile și luni (<i>Monday, May</i>), nume de persoane, orașe, țări. "
  "Scrie propoziția corectată, cu toată punctuația.",
  items=[
   FIX("i think english is easier than maths.", ["I think English is easier than maths."], "I și English cu literă mare."),
   FIX("we have a test on monday, so i'm studying.", ["We have a test on Monday, so I'm studying."], "We, Monday, I'm."),
   FIX("robert speaks romanian and english.", ["Robert speaks Romanian and English."], "Nume de persoană și limbi."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: prezentul simplu', rule=
  "La persoana a III-a singular se adaugă <b>-s / -es</b>: <i>she plays, he watches</i>. Negativ și întrebări cu <b>does / doesn't</b> + verbul fără -s.",
  items=[
   TXT("Complete: My brother ___ (watch) TV every evening.", ["watches"], "he + -es după ch."),
   MC("___ your sister like pizza?", ["Do", "Does", "Is", "Has"], 1, "she → Does."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=
  "Ascultă modelul, apoi citește propoziția cu voce tare, rar și clar. Aplicația verifică ce s-a înțeles (transcriere automată): cuvintele cu roșu nu s-au înțeles. "
  "Poți încerca de câte ori vrei; cristalul vine la prima reușită. Atenție la <b>th</b> (think, Thursday), la terminațiile <b>-ed</b> și la literele mute (know, castle).",
  items=[
   READ('It was such a beautiful day that we decided to walk to school.'),
   READ('I always do my homework before I watch television.'),
   READ("Don't worry if you make a mistake; just try again."),
   READ('The weather was so cold that the lake froze.'),
   READ('My brother thinks Thursday is the worst day of the week.'),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 1 și 2', rule=
  "Apasă „Înregistrează” și vorbește în engleză. Poți să te asculți și să încerci din nou înainte să trimiți. "
  "La examen contează să răspunzi <b>cu propoziții întregi și cu detalii</b>, nu doar „yes” sau „no”.",
  items=[
   SPEAK("<b>Partea 1.</b> Tell me about the people in your family.", 30, ["Who are they?", "What are they like?", "What do you do together?"], SPEAK_CHECK),
   SPEAK("<b>Partea 1.</b> What do you usually do at the weekend?", 30, ["Saturday and Sunday", "with whom?", "what you enjoy most"], SPEAK_CHECK),
   SPEAK("<b>Partea 2.</b> Describe the photo. Talk about the place, the people, what they are doing and the weather.", 60,
         ["Where is it? (by the sea, on the beach…)", "Who can you see? What are they doing?", "Is there anything else? (dogs, a boat…)", "How do you think they feel?"],
         SPEAK_CHECK + ["Folosește „there is / there are”, prezentul continuu și „I think / maybe”?"],
         img='img/speak-picnic.jpg', credit='Foto: John Lucas, „A family picnic at Lepe”, CC BY-SA 2.0, Wikimedia Commons'),
 ]),
 dict(kind='W1', title='Scriere · Partea 1: e-mail', rule=
  "La examen: răspunzi la un e-mail și folosești <b>toate cele 4 notițe</b>. Cam 100 de cuvinte. Începe cu un salut și încheie frumos.",
  items=[
   WRITE("Read this email from your English friend Sam and the notes you have made.<div class='etext'>Hi Robert!<br>Great news – I'm coming to Bucharest with my parents "
         "in the spring holidays! <b>[Great!]</b><br>What's the best way to spend a day in your city? <b>[Suggest…]</b><br>Should I bring warm clothes? <b>[Explain]</b><br>"
         "And could you teach me a few words of Romanian? <b>[Yes, …]</b><br>See you soon,<br>Sam</div>Write your email to Sam using <b>all the notes</b>. Write about 100 words.",
         90, 110,
         "Hi Sam,<br>That's great news! I can't wait to see you. I think the best way to spend a day here is to walk in the old town in the morning and then go to "
         "Herăstrău Park, where you can take a boat on the lake. In the evening we could eat traditional food together. You should bring a warm jacket, because "
         "spring evenings can be quite cold, even if the days are sunny. And of course I'll teach you some Romanian! You can start with “bună” (hello) and "
         "“mulțumesc” (thank you).<br>See you soon,<br>Robert",
         ["Folosește toate cele 4 notițe?", "Salut la început și încheiere?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 2
dict(nr=2, tema='Both / either / neither · cuvinte cu -ness, -ful, -less', sections=[
 dict(kind='grammar', title='Gramatică: both … and / either … or / neither … nor', rule=
  "<b>both A and B</b> = și A, și B. <b>either A or B</b> = ori A, ori B. <b>neither A nor B</b> = nici A, nici B.<br>"
  "Cu <b>neither … nor</b> verbul rămâne afirmativ: <i>Neither Tom nor Ana <b>likes</b> fish.</i> (nu <s>doesn't like</s>)",
  items=[
   MC("___ my mum nor my dad can speak Spanish.", ["Either", "Neither", "Both", "Not"], 1, "nor merge doar cu neither."),
   MC("You can have ___ juice or water.", ["both", "neither", "nor", "either"], 3, "or merge cu either."),
   MC("Neither Tom nor Dan ___ football.", ["likes", "doesn't like", "don't like", "not like"], 0, "Neither face deja propoziția negativă → verb afirmativ."),
   TXT("Join with NEITHER … NOR (start: Neither ...): Ben can't swim. Sara can't swim.", ["neither ben nor sara can swim"], "Neither Ben nor Sara can swim."),
 ]),
 dict(kind='vocab', title='Vocabular: -ness, -ful, -less', rule=
  "<b>-ness</b> face un substantiv din adjectiv: <i>kind → kindness, happy → happiness</i> (y → i).<br>"
  "<b>-ful</b> = plin de: <i>help → helpful</i>. <b>-less</b> = fără: <i>care → careless</i>.",
  items=[
   TXT("Write the noun: happy → ___", ["happiness"], "y devine i: happi + ness."),
   TXT("Complete with a word from CARE: You made three ___ mistakes. Check your work! (CARE)", ["careless"], "careless = neatent."),
   MC("The ___ of the room scared the little boy.", ["dark", "darkly", "darkness", "darkful"], 2, "Trebuie un substantiv → darkness."),
 ]),
 dict(kind='R2', title='Citire · Partea 2: potrivește persoanele cu textele', rule=
  "La examen: 5 persoane și 8 texte. Pentru fiecare persoană alegi textul care se potrivește cu <b>toate</b> dorințele ei. "
  "Subliniază pe foaie ce vrea fiecare (zi, preț, activitate) și elimină textele care nu bifează tot.",
  text="<p><b>Weekend workshops for teenagers</b></p>"
       "<p><b>A · Comic Lab</b> — Learn to draw characters and tell stories in comic strips. Sundays, 10:00–13:00.</p>"
       "<p><b>B · Robot Garage</b> — Build a small robot with motors and sensors, and take it home at the end of the course. Saturday afternoons, 120 lei.</p>"
       "<p><b>C · Park Adventure</b> — Orienteering and team games in the park for groups of friends. Saturday mornings, 30 lei per person.</p>"
       "<p><b>D · Talk Club International</b> — Conversation games in English with exchange students from Spain, Italy and Japan. Friday evenings, free.</p>"
       "<p><b>E · Kitchen World</b> — Cook dishes from Mexico, India and Lebanon. All recipes are vegetarian. Saturday afternoons.</p>"
       "<p><b>F · Story Studio</b> — Write and illustrate your own comic book with a professional illustrator. Saturday mornings, 9:00–12:00.</p>"
       "<p><b>G · Grill Masters</b> — Learn to cook burgers and sausages on the barbecue. Sunday lunchtimes.</p>"
       "<p><b>H · Science Show</b> — Watch exciting experiments presented by university students. No hands-on activities.</p>",
  items=[
   MC("Mihai loves drawing and wants to learn how to make his own comics. He is only free on Saturday mornings.", LETTERS, 5, "F: benzi desenate, sâmbătă dimineața (A e duminică)."),
   MC("Elena wants to do something active outdoors with her friends and doesn't want to spend more than 50 lei.", LETTERS, 2, "C: în aer liber, cu prietenii, 30 lei."),
   MC("Radu is interested in science and wants to build something he can take home.", LETTERS, 1, "B: construiește un robot și îl ia acasă (H e doar demonstrație)."),
   MC("Ioana wants to improve her spoken English and would like to meet teenagers from other countries.", LETTERS, 3, "D: conversație în engleză cu elevi din alte țări."),
   MC("Andrei enjoys cooking and wants to learn dishes from other countries, but he doesn't eat meat.", LETTERS, 4, "E: bucătărie internațională, rețete vegetariene (G e cu carne)."),
 ]),
 dict(kind='R6', title='Citire · Partea 6: text cu spații (un cuvânt)', rule=
  "La examen: 6 spații, scrii <b>un singur cuvânt</b> în fiecare. De obicei lipsesc cuvinte mici de gramatică: prepoziții, articole, pronume, <i>since/for, how, own, than</i>.",
  text="<p><b>My grandmother's garden</b><br>My grandmother has lived in the same village (1) ___ she was born. Her garden is (2) ___ biggest in the street, "
       "and every summer it is full (3) ___ tomatoes, peppers and flowers. I'm not very good (4) ___ gardening, but I enjoy working outside with her. "
       "Last year she taught me (5) ___ to plant potatoes, and this year I grew my (6) ___ strawberries.</p>",
  items=[
   TXT("(1)", ["since"], "has lived … since she was born."),
   TXT("(2)", ["the"], "the biggest — superlativ."),
   TXT("(3)", ["of"], "full of."),
   TXT("(4)", ["at"], "good at."),
   TXT("(5)", ["how"], "taught me how to…"),
   TXT("(6)", ["own"], "my own strawberries."),
 ]),
 dict(kind='L2', title='Ascultare · Partea 2: dialoguri scurte', rule=
  "La examen: 6 dialoguri scurte; întrebarea e despre <b>părerea sau sentimentele</b> cuiva. Ascultă până la capăt: de multe ori primul lucru spus nu e răspunsul.",
  items=[
   MC("What does the girl think of the film?", ["The story was boring.", "The special effects were disappointing.", "It was too long."], 0, "„the story was so predictable that I nearly fell asleep”.",
      audio=[('C', "What did you think of the film?"), ('A', "The special effects were amazing, but the story was so predictable that I nearly fell asleep.")]),
   MC("How does the boy feel about the school trip?", ["excited about visiting the castle", "disappointed about where they are going", "worried about his friends"], 1, "„I'd rather go to the science museum … we went there last year”.",
      audio=[('B', "Are you looking forward to the school trip?"), ('D', "Not really. I'd rather go to the science museum than to the castle again. We went there last year. At least I'll be with my friends.")]),
   MC("What problem do the students have?", ["The library is closed.", "They have lost their project.", "They can't find some information."], 2, "„Neither Maria nor I could find any information”.",
      audio=[('F', "Have you finished the history project?"), ('A', "Almost. Neither Maria nor I could find any information about the old bridge, so we're going to ask the librarian tomorrow.")]),
   MC("What does the girl dislike about her new phone?", ["the camera", "the price", "the battery"], 2, "„the battery is a nightmare”.",
      audio=[('C', "How's your new phone?"), ('B', "The camera's brilliant, but the battery is a nightmare. I have to charge it twice a day.")]),
   MC("Why did the boy start volunteering at the animal shelter?", ["His parents made him.", "He loves dogs.", "He needed it for school."], 1, "„honestly, I just love dogs”.",
      audio=[('A', "Why did you start helping at the animal shelter?"), ('D', "My parents thought it would teach me to be responsible, but honestly, I just love dogs. Walking them is the best part of my week.")]),
   MC("What does the boy say about the new café?", ["Its cakes are very good.", "It's cheap.", "It's always full."], 0, "„The cakes are supposed to be fantastic” (scump, nu ieftin).",
      audio=[('E', "Shall we try the new café?"), ('F', "Sure, although my brother says it's quite expensive. The cakes are supposed to be fantastic, though.")]),
 ]),
 dict(kind='L4', title='Ascultare · Partea 4: interviu', rule=
  "La examen: un interviu mai lung și 6 întrebări cu 3 variante. Citește întrebările înainte să pornești înregistrarea.",
  audio=[('C', "With me today is Daria, who's fourteen and has just won a national photography competition. Daria, how did you start taking photos?"),
         ('A', "My grandfather gave me his old camera when I was ten. At first I only took photos of our cat, but then I started photographing birds in the park near our flat."),
         ('C', "What was the winning photo?"),
         ('A', "It's a heron catching a fish. I waited by the lake for nearly three hours, and I almost went home because my hands were so cold."),
         ('C', "And what did you win?"),
         ('A', "A week-long photography course in the Danube Delta this summer. I'm really excited, because I've never been there."),
         ('C', "Do you use your phone for photos?"),
         ('A', "Sometimes, for quick pictures. But for birds you need a proper zoom, so I prefer my camera."),
         ('C', "What advice would you give other young photographers?"),
         ('A', "Be patient. And don't delete your bad photos straight away. You can learn a lot from your mistakes.")],
  items=[
   MC("How did Daria get her first camera?", ["She bought it with her savings.", "Her grandfather gave it to her.", "She won it in a competition."], 1, "„My grandfather gave me his old camera”."),
   MC("What did she photograph at first?", ["her cat", "birds in the park", "her grandfather"], 0, "„At first I only took photos of our cat”."),
   MC("What was difficult about taking the winning photo?", ["The heron flew away.", "She was very cold.", "The lake was far from home."], 1, "„my hands were so cold”."),
   MC("What is her prize?", ["a new camera", "a trip abroad", "a course in the Danube Delta"], 2, "„A week-long photography course in the Danube Delta”."),
   MC("Why does she prefer her camera to her phone?", ["It has a better zoom.", "It is lighter.", "Her phone is broken."], 0, "„for birds you need a proper zoom”."),
   MC("What is her advice?", ["Delete bad photos quickly.", "Learn from your bad photos.", "Always use your phone."], 1, "„You can learn a lot from your mistakes”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: apostroful', rule=
  "Apostroful arată o literă lipsă: <b>don't</b> = do not, <b>I'm</b>, <b>I'll</b> = I will, <b>I'd</b> = I would, <b>it's</b> = it is.<br>"
  "<b>its</b> (fără apostrof) = al lui / al ei, pentru lucruri și animale: <i>The dog wagged its tail.</i>",
  items=[
   FIX("I dont know why its so cold today.", ["I don't know why it's so cold today."], "don't = do not, it's = it is."),
   FIX("Ill call you when Im home.", ["I'll call you when I'm home."], "I'll = I will, I'm = I am."),
   FIX("The cat is eating it's food.", ["The cat is eating its food."], "its = al ei (posesiv), fără apostrof."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: can', rule="<b>can / can't</b> + verbul fără to: <i>I can swim. Can you ski? No, I can't.</i>",
  items=[
   TXT("Correct the mistake: She cans swim very well. → She ___ swim very well.", ["can"], "can nu primește -s."),
   MC("Choose the correct sentence.", ["I can to ride a bike.", "I can riding a bike.", "I can ride a bike.", "I cans ride a bike."], 2, "can + verb fără to."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=
  "Ascultă modelul, apoi citește propoziția cu voce tare, rar și clar. Aplicația verifică ce s-a înțeles (transcriere automată): cuvintele cu roșu nu s-au înțeles. "
  "Poți încerca de câte ori vrei; cristalul vine la prima reușită. Atenție la <b>th</b> (think, Thursday), la terminațiile <b>-ed</b> și la literele mute (know, castle).",
  items=[
   READ('Neither my mother nor my father enjoys horror films.'),
   READ('Both my friends live in the same street as me.'),
   READ('Kindness is more important than being clever.'),
   READ('We can either take the bus or walk through the park.'),
   READ('I was careless, so I lost three points in the test.'),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 3 și 4', rule=
  "La examen, partea 3 se face cu un coleg; aici vorbești singur: spune ce crezi despre <b>fiecare</b> idee, compară-le și alege una, cu motive. "
  "Folosește: <i>I think… because…, That's a good idea, but…, The best one is… because…</i>",
  items=[
   SPEAK("<b>Partea 3.</b> Your class wants to do something to help the environment. Here are some ideas:<br>🌳 plant trees in the school yard · ♻️ start a recycling club · "
         "🚲 organise a bike-to-school day · 💡 make posters about saving energy · 🧹 clean up the local park.<br>Talk about the ideas, then say which one is best and why.", 90,
         ["Talk about at least 3 ideas.", "Is it easy? Is it useful?", "Compare them: …is better than… because…", "Choose one and give two reasons."],
         SPEAK_CHECK + ["Compară ideile și alege una, cu motive?"]),
   SPEAK("<b>Partea 4.</b> Do you think young people can really help the environment? Why / why not?", 40, ["Give your opinion.", "Give an example."], SPEAK_CHECK),
   SPEAK("<b>Partea 4.</b> What do you and your family do at home to save energy or water?", 40, ["Two or three things you do.", "Something you could do better."], SPEAK_CHECK),
 ]),
 dict(kind='W2', title='Scriere · Partea 2: articol', rule=
  "La examen alegi între un articol și o poveste, cam 100 de cuvinte. Un articol bun are un titlu, o părere clară și motive.",
  items=[
   WRITE("You see this notice in an English school magazine:<div class='etext'><b>Articles wanted!</b><br>Is it better to learn at school or online? Tell us what you think and why!</div>"
         "Write your article. Use <b>both … and</b> or <b>neither … nor</b> at least once. Write about 100 words.", 90, 120,
         "<b>School or screen?</b><br>Both school and online learning have good points, but I think school is better for most students. "
         "At school you can ask the teacher a question immediately, and you learn from your classmates' mistakes too. It's also easier to concentrate "
         "when everyone around you is working. Online learning is useful for practising new words, but neither videos nor apps can really check your speaking. "
         "In my opinion, the best idea is to learn at school and use the internet for extra practice at home.",
         ["Are un titlu și o părere clară?", "Dă cel puțin două motive?", "Folosește both/and sau neither/nor corect?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
# ============================================================================================== 3
dict(nr=3, tema="Would rather / I'd prefer · colocații cu take, pay, put", sections=[
 dict(kind='grammar', title="Gramatică: would rather / would prefer / had better", rule=
  "<b>I'd rather</b> + verb fără to: <i>I'd rather stay at home.</i> Negativ: <i>I'd rather <b>not</b> go.</i><br>"
  "<b>I'd rather + altcineva + verb la trecut</b>: <i>I'd rather you <b>came</b> tomorrow.</i><br>"
  "<b>I'd prefer to</b> + verb (nu <s>I'll prefer</s>). <b>You'd better</b> + verb fără to = un sfat puternic.",
  items=[
   MC("I'd rather ___ at home tonight.", ["to stay", "stay", "staying", "stayed"], 1, "I'd rather + verb fără to."),
   MC("I'd rather you ___ my phone without asking.", ["don't use", "won't use", "not use", "didn't use"], 3, "rather + altă persoană + trecut → didn't use."),
   MC("Choose the correct sentence.", ["I'll prefer to walk.", "I'd prefer to walk.", "I'd prefer walk.", "I prefer to walking."], 1, "I'd prefer to + verb."),
   TXT("Complete with ONE word: I'd rather ___ go to the party. I'm too tired.", ["not"], "I'd rather not + verb."),
 ]),
 dict(kind='vocab', title='Vocabular: take, pay, put', rule=
  "<i>take part in</i> (a participa), <i>take care of</i> (a avea grijă de), <i>pay attention to</i> (a fi atent la), "
  "<i>put emphasis on</i> (a pune accent pe), <i>put off</i> (a amâna)",
  items=[
   MC("Please ___ attention to the instructions.", ["take", "make", "put", "pay"], 3, "pay attention."),
   MC("Our teacher puts a lot of ___ on clear handwriting.", ["attention", "interest", "importance", "emphasis"], 3, "put emphasis on."),
   TXT("Complete with ONE word: Don't put ___ your homework until Sunday night!", ["off"], "put off = a amâna."),
 ]),
 dict(kind='R3', title='Citire · Partea 3: text lung', rule=
  "La examen: un text mai lung și 5 întrebări cu 4 variante; ultima întrebare e adesea despre <b>tot textul</b> (scopul autorului, cel mai bun titlu). "
  "Caută în text dovada pentru varianta aleasă.",
  text="<p><b>A weekend without screens</b><br>Last month our class did an experiment: no phones, tablets or computers for a whole weekend. At first most of us "
       "said we would rather do extra homework than give up our phones. Our teacher just smiled and said we had better prepare some ideas.</p>"
       "<p>On Saturday morning I was bored and checked my pocket for my phone about twenty times. Then my little sister asked me to help her build a cardboard castle. "
       "We spent three hours on it and even painted the walls. In the afternoon I paid a visit to my grandparents, and my grandad taught me a card game I had never played.</p>"
       "<p>On Monday we compared notes. Almost everyone slept better, and two students finished books they had started months ago. Not everything was positive: "
       "Matei missed an important message about football training. But when the teacher asked if we would repeat the experiment, more than half of the class said yes.</p>",
  items=[
   MC("How did most students feel about the experiment at the beginning?", ["Excited", "Not interested", "Scared of the teacher", "Unhappy about it"], 3, "„we would rather do extra homework than give up our phones”."),
   MC("What did the writer do at first on Saturday morning?", ["kept looking for the phone", "built a castle", "visited grandparents", "played cards"], 0, "„checked my pocket for my phone about twenty times”."),
   MC("What problem did Matei have?", ["He couldn't sleep.", "He didn't finish his book.", "He missed information about training.", "He lost his phone."], 2, "„missed an important message about football training”."),
   MC("What happened when the teacher asked about repeating the experiment?", ["Nobody wanted to try again.", "Most of the class agreed.", "Only the teacher liked the idea.", "They decided to read more books."], 1, "„more than half of the class said yes”."),
   MC("What is the writer's main purpose?", ["to complain about the teacher", "to describe an experiment and its results", "to persuade people to buy fewer phones", "to explain how to build a castle"], 1, "Textul descrie experimentul și ce a ieșit."),
 ]),
 dict(kind='R4', title='Citire · Partea 4: propozițiile lipsă', rule=
  "La examen: din text lipsesc 5 propoziții; alegi din 8 (3 sunt în plus). Uită-te la ce e <b>înainte și după</b> spațiu: pronume (<i>this, he, them</i>), "
  "cuvinte ca <i>then, but, next</i>.",
  text="<p><b>How I learned to juggle</b><br>Last winter I was bored during the holidays, so I decided to learn something new. I found an old video about juggling and thought it looked easy. "
       "<b>(1) ___</b> After ten minutes, my bedroom floor was covered in socks rolled into balls.</p>"
       "<p>My older brother laughed at me, but then he gave me some good advice. <b>(2) ___</b> So the next day I practised for just a quarter of an hour, and I did the same every day after that.</p>"
       "<p>The first real step was learning to throw one ball from hand to hand in a perfect arc. <b>(3) ___</b> It sounds boring, but it helped a lot.</p>"
       "<p>After two weeks I could keep three balls in the air for about ten seconds. <b>(4) ___</b> I filmed myself and noticed that I was always looking at my hands instead of the balls.</p>"
       "<p>Now I can juggle for more than two minutes. <b>(5) ___</b> Last month I even performed at our school talent show, and nobody laughed, except my brother, who clapped the loudest.</p>"
       "<p><b>A</b> Next I want to try juggling with four.<br><b>B</b> I was completely wrong.<br><b>C</b> My brother has never been interested in sport.<br>"
       "<b>D</b> I did this hundreds of times before I added a second ball.<br><b>E</b> The video was made by a famous circus artist.<br>"
       "<b>F</b> Then I kept dropping them, and I couldn't understand why.<br><b>G</b> He told me to practise a little every day instead of for hours at once.<br>"
       "<b>H</b> Juggling balls are cheap and easy to make.</p>",
  items=[
   MC("(1)", LETTERS, 1, "„thought it looked easy” → „I was completely wrong” → podeaua plină de șosete."),
   MC("(2)", LETTERS, 6, "„good advice” → ce i-a spus → „So the next day I practised for just a quarter of an hour”."),
   MC("(3)", LETTERS, 3, "„throw one ball” → „I did this hundreds of times before I added a second ball”."),
   MC("(4)", LETTERS, 5, "„could keep three balls … ten seconds” → apoi le scăpa → filmarea arată de ce."),
   MC("(5)", LETTERS, 0, "„Now I can juggle…” → planul următor."),
 ]),
 dict(kind='L1', title='Ascultare · Partea 1: fragmente scurte', rule=
  "Fiecare fragment se aude de cel mult două ori. Ascultă tot: variantele greșite apar și ele în înregistrare.",
  items=[
   MC("Where will the friends meet?", ["🎬 outside the cinema", "📚 by the bookshop", "☕ in a café"], 1, "Din cauza ploii: „inside the shopping centre, by the bookshop”.",
      audio="We were going to meet outside the cinema, but it's raining, so let's meet inside the shopping centre, by the bookshop."),
   MC("What has the girl lost?", ["📱 her phone", "👛 her wallet", "☂️ her umbrella"], 2, "„I can't find my umbrella anywhere”.",
      audio=[('B', "I've got my phone and my wallet, but I can't find my umbrella anywhere. I think I left it on the bus.")]),
   MC("What will they have for dinner tonight?", ["🍕 pizza", "🍝 pasta", "🐟 fish"], 1, "Pizza au avut vineri, pește mâine → paste.",
      audio=[('C', "Shall we have pizza tonight?"), ('B', "We had pizza on Friday. Let's make pasta. There's some in the cupboard."), ('C', "Fine. And fish tomorrow, then.")]),
   MC("How much will the boy pay for his ticket?", ["10 lei", "5 lei", "20 lei"], 0, "Elevii plătesc jumătate din 20 → 10 lei.",
      audio=[('F', "Tickets for the museum are usually twenty lei, but students pay half price, so it's only ten lei for you. The audio guide costs five lei extra.")]),
   MC("What is the girl going to do on Saturday?", ["🎨 paint the garage", "🛍️ go shopping", "🎾 play tennis"], 0, "Ana e bolnavă → o ajută pe tata la garaj; tenis duminică.",
      audio=[('A', "I was going to go shopping with Ana, but she's ill, so I'll help my dad paint the garage instead. On Sunday I'm playing tennis.")]),
   MC("Which animal ran across the path?", ["🐻 a bear", "🦌 a deer", "🦊 a fox"], 2, "„a fox ran across the path just in front of us”.",
      audio="We didn't see any bears in the end, although the guide said they live there. We saw lots of deer, and a fox ran across the path just in front of us!"),
   MC("What time does the shop close today?", ["5:00", "8:00", "9:00"], 0, "Azi e sărbătoare → închide la cinci.",
      audio=[('E', "The shop's usually open until eight, but today is a holiday, so we close at five. Tomorrow we open at nine.")]),
 ]),
 dict(kind='L3', title='Ascultare · Partea 3: completează notițele', rule="Un cuvânt, un număr sau o oră în fiecare spațiu. Ortografia contează.",
  audio="Good morning, this is your school radio. The inter-school football tournament will take place on Saturday the ninth of May, at the sports centre in Titan Park. "
        "The first match begins at half past nine, and each match lasts twenty minutes. Every team needs seven players and two reserves. "
        "All players must wear shin pads. Water and fruit will be provided, but please bring your own lunch. "
        "The winning team will receive a trophy and free tickets to a national league match. If you want to join our school team, speak to Mr Ionescu in the gym before Friday.",
  items=[
   TXT("Date: Saturday ___ May", ["9", "9th", "ninth", "the ninth", "the 9th"], "„Saturday the ninth of May”."),
   TXT("First match starts at: ___", ["9:30", "9.30", "half past nine", "nine thirty"], "„at half past nine”."),
   TXT("Each match lasts ___ minutes", ["20", "twenty"], "„each match lasts twenty minutes”."),
   TXT("All players must wear ___", ["shin pads", "shinpads", "shin-pads"], "„must wear shin pads”."),
   TXT("Bring your own ___", ["lunch"], "„please bring your own lunch”."),
   TXT("Speak to Mr Ionescu in the ___", ["gym"], "„in the gym before Friday”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: which / that / who, nu what', rule=
  "Ca să legi o propoziție de un substantiv: <b>which / that</b> pentru lucruri, <b>who</b> pentru persoane — nu <b>what</b>. "
  "Pentru o idee întreagă: <i>…, <b>which</b> makes me happy.</i>",
  items=[
   FIX("The girl what sits next to me is from Italy.", ["The girl who sits next to me is from Italy.", "The girl that sits next to me is from Italy."], "Persoană → who (sau that)."),
   FIX("This is the game what I told you about.", ["This is the game which I told you about.", "This is the game that I told you about."], "Lucru → which / that."),
   FIX("We won the match, what made me happy.", ["We won the match, which made me happy."], "Comentariu despre toată propoziția → , which."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: prezentul continuu', rule="<b>am / is / are + verb-ing</b> pentru ce se întâmplă acum: <i>She is reading.</i>",
  items=[
   TXT("Complete: Look! The children ___ (play) in the snow.", ["are playing"], "they → are + playing."),
   TXT("Spelling: swim → ___ (the -ing form)", ["swimming"], "consoană dublată: swimming."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=
  "Ascultă modelul, apoi citește propoziția cu voce tare, rar și clar. Aplicația verifică ce s-a înțeles (transcriere automată): cuvintele cu roșu nu s-au înțeles. "
  "Poți încerca de câte ori vrei; cristalul vine la prima reușită. Atenție la <b>th</b> (think, Thursday), la terminațiile <b>-ed</b> și la literele mute (know, castle).",
  items=[
   READ('I would rather stay at home than go to the party.'),
   READ('Please pay attention to the instructions.'),
   READ('Our class is going to take part in a science competition.'),
   READ('You had better finish your project before the weekend.'),
   READ('I thought the library would be quiet, but it was quite noisy.'),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 1 și 2', rule="Răspunde cu propoziții întregi și cu detalii. La poză: <i>In the picture I can see…, On the left/right…, I think…</i>",
  items=[
   SPEAK("<b>Partea 1.</b> What's your favourite subject at school? Why?", 30, ["Which subject?", "Why do you like it?", "An example from a lesson"], SPEAK_CHECK),
   SPEAK("<b>Partea 1.</b> What did you do last weekend?", 30, ["Use the past simple: went, played, watched…", "Who were you with?", "Did you enjoy it?"],
         SPEAK_CHECK + ["Folosește corect trecutul (went, saw, played)?"]),
   SPEAK("<b>Partea 2.</b> Describe the photo. Talk about the place, the things you can see and the man.", 60,
         ["Where is it? (a market, a shop…)", "What can you see? (fruit, boxes, baskets…)", "What is the man doing? How does he feel?", "Would you like to shop there? Why?"],
         SPEAK_CHECK + ["Numește multe obiecte și culori (vocabular variat)?"],
         img='img/speak-market.jpg', credit='Foto: John Hoey, „At the Fruit and Vegetable Market”, CC BY 2.0, Wikimedia Commons'),
 ]),
 dict(kind='W2', title='Scriere · Partea 2: poveste', rule=
  "La examen, povestea începe cu o propoziție dată. Folosește trecutul, paragrafe și un final clar. Cam 100 de cuvinte.",
  items=[
   WRITE("Write a story that begins with this sentence:<div class='etext'><i>I would rather have stayed at home, but my friend insisted.</i></div>"
         "Check that every sentence starts with a capital letter and ends with a full stop. Write about 100 words.", 90, 120,
         "I would rather have stayed at home, but my friend insisted. Alex had two tickets for the new climbing wall, and he didn't want to go alone.<br>"
         "When we arrived, I looked up and my legs started shaking. The wall was so high that I couldn't see the top. The instructor checked our ropes and told me to pay attention to my feet, not to the floor.<br>"
         "Halfway up I wanted to give up, but Alex shouted, “You can do it!” Five minutes later, I touched the bell at the top.<br>Now I go every Saturday.",
         ["Începe cu propoziția dată și are un final?", "Paragrafe (început, mijloc, sfârșit)?", "Trecutul folosit corect?", "Cam 100 de cuvinte?", "Majuscule și punct la fiecare propoziție?"]),
 ]),
]),
# ============================================================================================== 4
dict(nr=4, tema='Present perfect · for / since · cuvinte cu -tion, -ment', sections=[
 dict(kind='grammar', title='Gramatică: present perfect, for / since', rule=
  "<b>have / has + participiul III</b> pentru ceva început în trecut și care ține până acum: <i>I <b>have lived</b> here for five years.</i><br>"
  "<b>for</b> + durată, <b>since</b> + momentul de început. "
  "<i>I haven't seen him <b>for</b> a year.</i> = <i>It's a year <b>since</b> I <b>last saw</b> him.</i>",
  items=[
   MC("I have known Ana ___ we were six.", ["for", "since", "ago", "from"], 1, "Moment de început → since."),
   MC("___ you ever been to London?", ["Did", "Were", "Has", "Have"], 3, "Experiență → Have you ever been."),
   MC("I ___ my keys. I can't open the door.", ["lost", "was losing", "lose", "have lost"], 3, "Rezultat acum → have lost."),
   TXT("Rewrite (start: It's a month since ...): I haven't seen my cousin for a month.",
       ["it's a month since i last saw my cousin", "it is a month since i last saw my cousin", "it's a month since i saw my cousin", "it is a month since i saw my cousin"],
       "It's a month since I last saw my cousin."),
 ]),
 dict(kind='vocab', title='Vocabular: -tion și -ment', rule=
  "Multe verbe devin substantive cu <b>-tion</b> sau <b>-ment</b>: <i>decide → decision, explain → explanation, invite → invitation, improve → improvement</i>.",
  items=[
   TXT("Write the noun: invite → ___", ["invitation"], "invite + -ation."),
   TXT("Complete with a word from EXPLAIN: The teacher's ___ was very clear. (EXPLAIN)", ["explanation"], "explain → explanation."),
   MC("We were all in ___ that the plan was good.", ["agree", "agreeing", "agreed", "agreement"], 3, "in agreement = de acord."),
 ]),
 dict(kind='R5', title='Citire · Partea 5: text cu spații (variante)', rule="Alege cuvântul care merge cu ce e înainte și după spațiu (colocații, prepoziții).",
  text="<p><b>Our school newspaper</b><br>When our teacher suggested starting a school newspaper, most of us weren't (1) ___ interested. But after the first issue (2) ___ out, "
       "everything changed. We interviewed the head teacher, (3) ___ a competition for the best photo of the school and wrote reviews of films. The newspaper was a huge (4) ___: "
       "we sold all one hundred copies in a single day. Since then we have (5) ___ a new issue every month, and more students want to join the team. "
       "We are now looking forward (6) ___ publishing it online as well.</p>",
  items=[
   MC("(1)", ["very", "many", "lot", "such"], 0, "weren't very interested."),
   MC("(2)", ["went", "came", "got", "took"], 1, "come out = a apărea (o publicație)."),
   MC("(3)", ["made", "did", "organised", "put"], 2, "organise a competition."),
   MC("(4)", ["win", "victory", "luck", "success"], 3, "a huge success."),
   MC("(5)", ["produced", "brought", "made", "done"], 0, "produce an issue = a scoate un număr."),
   MC("(6)", ["for", "at", "to", "of"], 2, "look forward to + -ing."),
 ]),
 dict(kind='R6', title='Citire · Partea 6: text cu spații (un cuvânt)', rule="Un singur cuvânt în fiecare spațiu. Gândește-te la gramatică: articol, prepoziție, comparație, timp verbal.",
  text="<p><b>My first concert</b><br>I'll never forget my first concert. My mum had bought the tickets (1) ___ a surprise for my birthday. We had to queue for (2) ___ hour "
       "before the doors opened, but it was worth it. The band played all my favourite songs, and (3) ___ the end the singer threw his guitar pick into the crowd. "
       "I tried to catch it, but the girl next to me was quicker (4) ___ me. Since that night I (5) ___ been to five more concerts, but none of them was (6) ___ exciting as the first one.</p>",
  items=[
   TXT("(1)", ["as"], "as a surprise."),
   TXT("(2)", ["an"], "an hour (h mut → an)."),
   TXT("(3)", ["at"], "at the end."),
   TXT("(4)", ["than"], "quicker than — comparativ."),
   TXT("(5)", ["have"], "Since that night I have been — present perfect."),
   TXT("(6)", ["as"], "as exciting as."),
 ]),
 dict(kind='L2', title='Ascultare · Partea 2: dialoguri scurte', rule="Întrebarea e despre părerea sau sentimentele cuiva. Ascultă până la capăt.",
  items=[
   MC("How did the boy feel about the maths test?", ["It was harder than he expected.", "It was easier than he expected.", "He didn't have time to finish."], 1, "„Easier than I expected”.",
      audio=[('A', "How was the maths test?"), ('D', "Easier than I expected, actually. I thought the last question would be impossible, but I'd practised that kind of problem.")]),
   MC("Why can't the boy go climbing on Sunday?", ["He has to help his grandfather.", "He doesn't like climbing.", "He is ill."], 0, "„I've promised to help my grandad move house”.",
      audio=[('B', "Do you want to come to the climbing centre on Sunday?"), ('C', "I'd love to, but I've promised to help my grandad move house. Maybe next weekend?")]),
   MC("What would the boy like to change about the new library?", ["the number of computers", "the lights", "the opening hours"], 2, "„I just wish it stayed open later”.",
      audio=[('E', "What do you think of the new library?"), ('F', "It's much brighter than the old one, and there are more computers. I just wish it stayed open later.")]),
   MC("Why is the girl tired?", ["She has been studying for hours.", "She went to bed late.", "She has been playing sport."], 0, "„I've been revising … since six this morning”.",
      audio=[('C', "You look tired."), ('A', "I am. I've been revising for the history exam since six this morning. I'll have a break after lunch.")]),
   MC("What does the girl think of the book?", ["It was too slow to finish.", "The ending was surprising.", "The film is better."], 1, "„the ending was such a surprise”.",
      audio=[('D', "Have you read the book for English class yet?"), ('B', "Yes, I finished it yesterday. The beginning was slow, but the ending was such a surprise that I want to read it again.")]),
   MC("Why isn't the girl's sister going to the party?", ["She doesn't like parties.", "She has an exam the next day.", "She is too young."], 1, "„she's got a piano exam the next morning”.",
      audio=[('F', "Is your sister coming to the party?"), ('A', "She wanted to, but she's got a piano exam the next morning, so Mum said no.")]),
 ]),
 dict(kind='L4', title='Ascultare · Partea 4: interviu', rule="Citește cele 6 întrebări înainte să pornești înregistrarea. Fiecare variantă greșită e de obicei menționată, dar nu răspunde la întrebare.",
  audio=[('C', "Today I'm talking to Ioana, who has played chess since she was seven. Ioana, how long have you been in the national team?"),
         ('A', "For two years now. I joined after I won the junior championship in twenty twenty-four."),
         ('C', "Who taught you to play?"),
         ('A', "My grandmother, actually. She's not a professional, but she's very patient, and she still beats me sometimes."),
         ('C', "What's the hardest part of a tournament?"),
         ('A', "Concentration. A game can last four hours, so I've started running in the mornings. It really helps my brain."),
         ('C', "How do you prepare for a game?"),
         ('A', "I study my opponent's old games online, but I never play on the day before a tournament. I go for a walk or read a book instead."),
         ('C', "And your next competition?"),
         ('A', "It's in Vienna in March. I've never played there before, so I'm a bit nervous."),
         ('C', "What would you say to someone who wants to start playing?"),
         ('A', "Don't worry about losing. I lost almost every game in my first year, and that's how I learned.")],
  items=[
   MC("How long has Ioana been in the national team?", ["seven years", "two years", "one year"], 1, "„For two years now”."),
   MC("Who taught her to play chess?", ["her grandmother", "a professional coach", "her mother"], 0, "„My grandmother, actually”."),
   MC("Why has she started running?", ["to lose weight", "to help her concentrate", "because her coach told her to"], 1, "„It really helps my brain” — concentrarea."),
   MC("What does she do on the day before a tournament?", ["She plays practice games.", "She studies online all day.", "She relaxes and doesn't play."], 2, "„I never play on the day before … go for a walk or read”."),
   MC("How does she feel about the competition in Vienna?", ["a little nervous", "very confident", "bored"], 0, "„I'm a bit nervous”."),
   MC("What is her advice for beginners?", ["Don't be afraid of losing.", "Play online every day.", "Find a good coach."], 0, "„Don't worry about losing”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: cuvinte care se încurcă', rule=
  "<b>quiet</b> = liniștit / <b>quite</b> = destul de · <b>feel</b> = a simți / <b>fell</b> = a căzut · <b>though</b> = deși · <b>totally</b> (doi l) · <b>know</b> (k mut).",
  items=[
   FIX("The library is very quite, so I can study.", ["The library is very quiet, so I can study."], "quiet = liniștit."),
   FIX("Even tho it was cold, we went out.", ["Even though it was cold, we went out."], "though se scrie complet."),
   FIX("I still dont now why it's tottaly different.", ["I still don't know why it's totally different."], "don't, know, totally."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: some / any, much / many', rule="<b>some</b> în afirmații, <b>any</b> în negații și întrebări; <b>many</b> cu numărabile, <b>much</b> cu nenumărabile.",
  items=[
   MC("Is there ___ milk in the fridge?", ["any", "some", "many", "a"], 0, "Întrebare → any."),
   MC("How ___ apples do we need?", ["much", "many", "any", "some"], 1, "apples e numărabil → many."),
 ]),
 dict(kind='pron', title='Pronunție: citește cu voce tare', rule=
  "Ascultă modelul, apoi citește propoziția cu voce tare, rar și clar. Aplicația verifică ce s-a înțeles (transcriere automată): cuvintele cu roșu nu s-au înțeles. "
  "Poți încerca de câte ori vrei; cristalul vine la prima reușită. Atenție la <b>th</b> (think, Thursday), la terminațiile <b>-ed</b> și la literele mute (know, castle).",
  items=[
   READ('I have known my best friend since we were six.'),
   READ('Have you ever visited a castle in the mountains?'),
   READ('She has lived in Bucharest for three years.'),
   READ("We haven't seen our cousins since last summer."),
   READ('The explanation was clear, so everyone understood the exercise.'),
 ]),
 dict(kind='speaking', title='Vorbire · Partea 3 și 4', rule="Vorbește despre fiecare idee, compară-le și alege una. Folosește: <i>I'd rather… because…, …is more fun than…, What about…?</i>",
  items=[
   SPEAK("<b>Partea 3.</b> You want to spend a Saturday with your family. Here are some ideas:<br>🏔️ hiking in the mountains · 🏛️ a museum · 🎳 bowling · "
         "🍳 cooking a big lunch together · 🚴 a bike ride.<br>Talk about the ideas, then say which one your family would enjoy most and why.", 90,
         ["Talk about at least 3 ideas.", "Who would like it? Is it expensive? Does it depend on the weather?", "Use: I'd rather… because…", "Choose one and give two reasons."],
         SPEAK_CHECK + ["Folosește „I'd rather / I'd prefer” corect?"]),
   SPEAK("<b>Partea 4.</b> Is it important for families to spend time together? Why?", 40, ["Your opinion", "A reason and an example"], SPEAK_CHECK),
   SPEAK("<b>Partea 4.</b> Have you ever done something new with your family? Tell me about it.", 40, ["Use the present perfect: I've never… / We've…", "Then the past: Last summer we…"],
         SPEAK_CHECK + ["Folosește present perfect și trecutul?"]),
 ]),
 dict(kind='W1', title='Scriere · Partea 1: e-mail', rule="Folosește toate cele 4 notițe. Cam 100 de cuvinte. Recitește: majuscule, apostrof, ortografie.",
  items=[
   WRITE("Read this email from your English friend Mia and the notes you have made.<div class='etext'>Hi!<br>Our class is organising an exchange with a Romanian school next autumn, "
         "and I might stay with you! <b>[Great news!]</b><br>What's a typical school day like for you? <b>[Tell Mia]</b><br>What should I see in your town? <b>[Suggest…]</b><br>"
         "Is there anything I shouldn't bring? <b>[Explain]</b><br>Bye for now,<br>Mia</div>Write your email to Mia using <b>all the notes</b>. Write about 100 words.", 90, 110,
         "Hi Mia,<br>That's great news! My family would love to have you here. On a typical school day I get up at seven and lessons start at eight. "
         "We have six lessons, and I've just started a robotics club after school. You should definitely see the old town and the Village Museum, "
         "where you can see traditional houses from all over Romania. You don't need to bring a towel or a hairdryer, because we've got plenty. "
         "Just bring comfortable shoes, because we'll walk a lot!<br>See you in autumn,<br>Robert",
         ["Folosește toate cele 4 notițe?", "Present perfect folosit cel puțin o dată?", "Salut și încheiere?", "Cam 100 de cuvinte?", "Majuscule, apostrof, ortografie?"]),
 ]),
]),
]
