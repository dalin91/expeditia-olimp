# Traseul de engleză B1 → B2 (etapa 7, primele 4 misiuni). Conținut ORIGINAL, scris după formatul Cambridge
# (B1 Preliminary / B2 First for Schools); nu e copiat din manuale sau culegeri.
# Ordinea temelor urmează lipsurile din testul de plasare (docs/engleza/plasare-2026-12.md).
#
# Fiecare misiune are secțiuni; fiecare secțiune devine o „probă” în aplicație:
#   rule  = explicația în română (se vede înainte de exerciții)
#   text  = textul de citit (HTML simplu)       audio = textul citit de telefon (ascultare)
#   items = întrebări:  MC(întrebare, variante, index corect, de ce)
#                       TXT(întrebare, [răspunsuri acceptate], de ce)        — fără diferență de majuscule / punct final
#                       FIX(propoziție greșită, [variante corecte], de ce)   — verificare EXACTĂ (majuscule, apostrof)
#                       WRITE(sarcină, minim, maxim, model, criterii)        — validată de părinte

def MC(q, o, a, why): return dict(t='mc', q=q, o=o, a=a, why=why)
def TXT(q, acc, why): return dict(t='txt', q=q, acc=acc, why=why)
def FIX(q, acc, why): return dict(t='fix', q=q, acc=acc, why=why)
def WRITE(q, mn, mx, model, check): return dict(t='write', q=q, min=mn, max=mx, model=model, check=check)

MISSIONS = [
# ======================================================================= 1
dict(nr=1, tema='So / such … that · do și make', sections=[
 dict(kind='grammar', title='Gramatică: so … that / such … that', rule=
  "<b>so</b> + adjectiv / adverb + <b>that</b>: <i>It was <b>so</b> cold <b>that</b> we stayed inside.</i><br>"
  "<b>such</b> + (a/an) + adjectiv + substantiv + <b>that</b>: <i>It was <b>such a</b> cold day <b>that</b> we stayed inside.</i><br>"
  "La plural și la substantive nenumărabile nu se pune a/an: <i>such nice people</i>, <i>such good weather</i>.",
  items=[
   MC("The film was ___ boring that I fell asleep.", ["so", "such", "such a", "too"], 0, "boring e adjectiv singur → so."),
   MC("It was ___ interesting book that I read it in two days.", ["so", "such", "such an", "so an"], 2, "a/an + adjectiv + substantiv → such an (interesting începe cu vocală)."),
   MC("They are ___ good friends that they never argue.", ["so", "such", "such a", "so a"], 1, "Substantiv la plural (friends) → such, fără a."),
   MC("We had ___ terrible weather that the match was cancelled.", ["so", "such", "such a", "too"], 1, "weather e nenumărabil → such, fără a."),
   TXT("Complete with ONE word: The test was ___ easy that everyone passed.", ["so"], "easy e adjectiv singur → so."),
   TXT("Rewrite with SUCH (start: It was ...): The day was so hot that we went swimming.",
       ["it was such a hot day that we went swimming"], "so + hot → such a hot day."),
 ]),
 dict(kind='vocab', title='Vocabular: do sau make?', rule=
  "<b>do</b> = activități, muncă, sarcini: <i>do homework, do the shopping, do a favour, do your best, do exercise</i>.<br>"
  "<b>make</b> = a crea, a produce ceva: <i>make a mistake, make a decision, make friends, make a noise, make a plan</i>.",
  items=[
   MC("Could you ___ me a favour and close the window?", ["do", "make", "give", "take"], 0, "do someone a favour — colocație fixă."),
   MC("Don't worry if you ___ a mistake. Just try again.", ["do", "make", "have", "take"], 1, "make a mistake."),
   MC("I always ___ my homework before dinner.", ["make", "do", "write", "take"], 1, "do homework."),
   TXT("Complete with do or make: It's hard to ___ friends at a new school.", ["make"], "make friends."),
   TXT("Complete with do or make: Just ___ your best and you'll be fine.", ["do"], "do your best."),
 ]),
 dict(kind='reading', title='Citire: The robot club', text=
  "<p>When Mia joined the robot club at her school, she knew nothing about engineering. The first meeting was "
  "such a disaster that she almost decided not to come back: her robot fell off the table twice and lost a wheel.</p>"
  "<p>But the club leader, Mr Hart, told her that every engineer makes mistakes. \"The important thing is what you do next,\" he said. "
  "Mia started staying after school on Thursdays to practise. She watched videos, asked older students for help and wrote "
  "down everything she learned in a small notebook.</p>"
  "<p>Three months later, the club entered a regional competition. Mia's job was to program the robot to follow a black line "
  "on the floor. On the day, the robot was so fast that it finished the course before any other team. The judges were "
  "impressed, although the team did not win first prize because their presentation was too short.</p>"
  "<p>Mia was not disappointed. \"Next year we'll practise the presentation as much as the robot,\" she said.</p>",
  items=[
   MC("Why did Mia almost stop going to the club?", ["She didn't like Mr Hart.", "Her first robot had problems.", "The meetings were on Thursdays.", "She had too much homework."], 1, "„her robot fell off the table twice and lost a wheel”."),
   MC("What did Mia do to improve?", ["She bought a new robot.", "She changed clubs.", "She practised and kept notes.", "She went to a summer camp."], 2, "„staying after school… wrote down everything she learned in a small notebook”."),
   MC("Why didn't the team win first prize?", ["The robot was too slow.", "The robot didn't follow the line.", "Their presentation wasn't long enough.", "They arrived late."], 2, "„their presentation was too short”."),
   MC("How did Mia feel after the competition?", ["Sad and angry.", "Positive about next year.", "Bored with robots.", "Worried about the judges."], 1, "„Mia was not disappointed. Next year we'll practise…”."),
 ]),
 dict(kind='listening', title='Ascultare: a message from a friend', audio=
  "Hi Tom, it's Leo. I'm calling about Saturday. The bike ride is still on, but we're meeting at the park gate at half past nine, "
  "not at ten, because it gets dark so early that we want to be back by four. Please bring a sandwich and some water. "
  "My mum says she'll bring fruit for everyone. Oh, and don't forget your helmet. Last time you didn't have one and we had to go back. See you!",
  items=[
   MC("What time will they meet?", ["9:00", "9:30", "10:00", "4:00"], 1, "„at half past nine, not at ten”."),
   MC("Why are they meeting earlier?", ["Leo's mum is busy.", "It gets dark early.", "The park closes at ten.", "It might rain."], 1, "„it gets dark so early that we want to be back by four”."),
   MC("What must Tom NOT forget?", ["Fruit", "His bike lock", "His helmet", "Money"], 2, "„don't forget your helmet”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: majuscule', rule=
  "În engleză se scriu cu literă mare: <b>I</b> (eu), începutul propoziției, numele de limbi și naționalități "
  "(<i>English, Romanian</i>), zilele și lunile (<i>Monday, May</i>), numele de persoane, orașe, țări. "
  "Scrie propoziția corectată, cu toată punctuația.",
  items=[
   FIX("i think english is easier than maths.", ["I think English is easier than maths."], "I și English cu literă mare."),
   FIX("my best friend is from spain.", ["My best friend is from Spain."], "Începutul propoziției și numele țării."),
   FIX("we have a test on monday, so i'm studying.", ["We have a test on Monday, so I'm studying."], "We, Monday, I'm."),
   FIX("robert speaks romanian and english.", ["Robert speaks Romanian and English."], "Nume de persoană și limbi."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: prezentul simplu', rule=
  "La persoana a III-a singular se adaugă <b>-s / -es</b>: <i>she plays, he watches, it goes</i>. "
  "Negativ și întrebări cu <b>does / doesn't</b> + verbul fără -s.",
  items=[
   TXT("Complete: My brother ___ (watch) TV every evening.", ["watches"], "he/she/it + -es după ch."),
   MC("___ your sister like pizza?", ["Do", "Does", "Is", "Has"], 1, "she → Does."),
   TXT("Make it negative: She plays the piano. → She ___ the piano.", ["doesn't play", "does not play"], "doesn't + verbul fără -s."),
 ]),
 dict(kind='writing', title='Compunere: un e-mail către un prieten', items=[
   WRITE("Your English friend Sam wants to start a new hobby and asks for your advice. Write an email to Sam. "
         "Say which hobby you recommend, explain why, and say what Sam needs to start. Use <b>so … that</b> or <b>such … that</b> at least once. "
         "Write 80–100 words.", 80, 100,
         "Hi Sam,<br>Thanks for your email! I think you should try climbing. I started last year and it's such a fun sport that I go twice a week now. "
         "It's great for your body, and you make friends really quickly because you always climb with a partner. "
         "To start, you only need comfortable clothes and climbing shoes, which you can rent at the climbing centre. "
         "There's a beginners' class on Saturday mornings, so you won't feel lost. Why don't you come with me next weekend?<br>Write soon,<br>Robert",
         ["Răspunde la toate cele 3 cerințe (hobby, de ce, ce îi trebuie)?", "Are salut și încheiere de e-mail?", "Folosește so/such … that corect?",
          "Majuscule, apostrof, ortografie fără greșeli de neatenție?", "80–100 de cuvinte?"]),
 ]),
]),
# ======================================================================= 2
dict(nr=2, tema='Both / either / neither · cuvinte cu -ness, -ful, -less', sections=[
 dict(kind='grammar', title='Gramatică: both … and / either … or / neither … nor', rule=
  "<b>both A and B</b> = și A, și B. <b>either A or B</b> = ori A, ori B. <b>neither A nor B</b> = nici A, nici B.<br>"
  "Cu <b>neither … nor</b> verbul rămâne afirmativ (negația e deja în neither): <i>Neither Tom nor Ana <b>likes</b> fish.</i> "
  "Nu: <s>doesn't like</s>.",
  items=[
   MC("___ my mum nor my dad can speak Spanish.", ["Either", "Neither", "Both", "Not"], 1, "nor merge doar cu neither."),
   MC("You can have ___ juice or water.", ["both", "neither", "either", "nor"], 2, "or merge cu either."),
   MC("___ Ana and Maria are in my class.", ["Both", "Either", "Neither", "And"], 0, "and merge cu both."),
   MC("Neither Tom nor Dan ___ football.", ["likes", "doesn't like", "don't like", "not like"], 0, "Neither face deja propoziția negativă → verb afirmativ."),
   TXT("Complete with ONE word: I like neither tea ___ coffee.", ["nor"], "neither … nor."),
   TXT("Join with NEITHER … NOR (start: Neither ...): Ben can't swim. Sara can't swim.",
       ["neither ben nor sara can swim"], "Neither Ben nor Sara can swim — verbul afirmativ."),
 ]),
 dict(kind='vocab', title='Vocabular: formarea cuvintelor (-ness, -ful, -less)', rule=
  "<b>-ness</b> face un substantiv din adjectiv: <i>happy → happiness, kind → kindness, dark → darkness</i> (y → i).<br>"
  "<b>-ful</b> = plin de: <i>care → careful, help → helpful</i>. <b>-less</b> = fără: <i>care → careless, hope → hopeless</i>.",
  items=[
   TXT("Write the noun: kind → ___", ["kindness"], "kind + -ness."),
   TXT("Write the noun: happy → ___", ["happiness"], "y devine i: happi + ness."),
   TXT("Complete with a word from USE: Thanks, that was really ___. (USE)", ["useful"], "useful = folositor."),
   TXT("Complete with a word from CARE: You made three ___ mistakes. Check your work! (CARE)", ["careless"], "careless = neatent (fără grijă)."),
   MC("The ___ of the room scared the little boy.", ["dark", "darkly", "darkness", "darkful"], 2, "Trebuie un substantiv → darkness."),
 ]),
 dict(kind='reading', title='Citire: Two ways to learn a language', text=
  "<p><b>Lena, 12:</b> I learn German both at school and with an app. At school I like working with friends, but the lessons "
  "are sometimes slow because the teacher has to help thirty students. With the app I can choose what to practise, and it "
  "remembers which words I always forget. The problem is that the app can't tell me if my pronunciation is good. Next summer I want to try a language course in Berlin, "
  "so I can practise speaking with people who live there.</p>"
  "<p><b>Adrian, 13:</b> I tried learning Italian online, but I got bored after two weeks. Neither the videos nor the games "
  "kept my attention for long. Now I go to a small group class on Wednesdays. There are only six of us, so the teacher "
  "corrects everybody, and I have to speak every lesson. It's scary at first, but my speaking is much better. My parents were surprised, because I'm usually quite shy "
  "and I never used to talk in class.</p>",
  items=[
   MC("What does Lena like about learning at school?", ["The lessons are fast.", "She works with her friends.", "The teacher helps only her.", "She can choose the topics."], 1, "„At school I like working with friends”."),
   MC("What is the problem with Lena's app?", ["It is too expensive.", "It forgets her words.", "It can't check her pronunciation.", "It has too many games."], 2, "„the app can't tell me if my pronunciation is good”."),
   MC("Why did Adrian stop learning online?", ["He found it boring.", "He had no internet.", "His teacher told him to.", "It was too difficult."], 0, "„I got bored after two weeks”."),
   MC("Why has Adrian's speaking improved?", ["He watches Italian videos.", "He speaks in every lesson.", "He lives in Italy now.", "He uses an app."], 1, "„I have to speak every lesson… my speaking is much better”."),
 ]),
 dict(kind='listening', title='Ascultare: choosing a present', audio=
  "Dad, I need help with Grandma's birthday present. I thought about a book, but she has so many books that she gives them away. "
  "Neither a scarf nor gloves are a good idea, because Aunt Clara always buys those. "
  "What about a plant for her balcony? She loves flowers, and the shop near school sells small lemon trees. "
  "They're twenty-five lei, and I've got thirty in my wallet. Can you take me there on Friday after school?",
  items=[
   MC("Why not a book?", ["Grandma doesn't read.", "Grandma already has many books.", "Books are expensive.", "The shop is closed."], 1, "„she has so many books that she gives them away”."),
   MC("What present does the speaker want to buy?", ["A scarf", "Gloves", "A small lemon tree", "Flowers"], 2, "„the shop near school sells small lemon trees”."),
   MC("How much does the present cost?", ["20 lei", "25 lei", "30 lei", "35 lei"], 1, "„They're twenty-five lei”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: apostroful', rule=
  "Apostroful arată o literă lipsă: <b>don't</b> = do not, <b>I'm</b> = I am, <b>I'll</b> = I will, <b>I'd</b> = I would, <b>it's</b> = it is.<br>"
  "<b>its</b> (fără apostrof) = al lui / al ei, pentru lucruri și animale: <i>The dog wagged its tail.</i>",
  items=[
   FIX("I dont know why its so cold today.", ["I don't know why it's so cold today."], "don't = do not, it's = it is."),
   FIX("Ill call you when Im home.", ["I'll call you when I'm home."], "I'll = I will, I'm = I am."),
   FIX("The cat is eating it's food.", ["The cat is eating its food."], "its = al ei (posesiv), fără apostrof."),
   FIX("Id prefer to stay in, but its sunny.", ["I'd prefer to stay in, but it's sunny."], "I'd = I would, it's = it is."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: can', rule="<b>can / can't</b> + verbul fără to: <i>I can swim. Can you ski? No, I can't.</i>",
  items=[
   MC("___ you play the guitar?", ["Do", "Can", "Are", "Does"], 1, "Întrebare despre abilitate → Can."),
   TXT("Correct the mistake: She cans swim very well. → She ___ swim very well.", ["can"], "can nu primește -s."),
   MC("Choose the correct sentence.", ["I can to ride a bike.", "I can ride a bike.", "I can riding a bike.", "I cans ride a bike."], 1, "can + verb fără to."),
 ]),
 dict(kind='writing', title='Compunere: un articol', items=[
   WRITE("You see this notice in an English school magazine: <i>“Is it better to learn at school or online? Tell us what you think and why!”</i> "
         "Write an article (100–120 words). Use <b>both … and</b> or <b>neither … nor</b> at least once. Check capital letters and apostrophes before you send it.",
         100, 120,
         "<b>School or screen?</b><br>Both school and online learning have good points, but I think school is better for most students. "
         "At school you can ask the teacher a question immediately, and you learn from your classmates' mistakes too. "
         "It's also easier to concentrate when everyone around you is working. Online learning is useful when you want to "
         "practise something specific, like new words, but neither videos nor apps can really check your speaking. "
         "In my opinion, the best idea is to learn at school and use the internet for extra practice at home. "
         "That way you get the advantages of both, and you're never bored!",
         ["Are un titlu și o părere clară?", "Dă cel puțin două motive?", "Folosește both/and sau neither/nor corect?",
          "Paragrafe și propoziții nu prea lungi?", "Majuscule și apostrof corecte (I, it's, don't)?", "100–120 de cuvinte?"]),
 ]),
]),
# ======================================================================= 3
dict(nr=3, tema="Would rather / I'd prefer · colocații cu take, pay, put", sections=[
 dict(kind='grammar', title="Gramatică: would rather / would prefer / had better", rule=
  "<b>I'd rather</b> + verb fără to: <i>I'd rather stay at home.</i> Negativ: <i>I'd rather <b>not</b> go.</i><br>"
  "<b>I'd rather + altcineva + verb la trecut</b> (dorința despre altul): <i>I'd rather you <b>came</b> tomorrow.</i><br>"
  "<b>I'd prefer to</b> + verb: <i>I'd prefer to walk.</i> (nu: <s>I'll prefer</s>)<br>"
  "<b>You'd better</b> + verb fără to = un sfat puternic: <i>You'd better take an umbrella.</i>",
  items=[
   MC("I'd rather ___ at home tonight.", ["stay", "to stay", "staying", "stayed"], 0, "I'd rather + verb fără to."),
   MC("I'd rather you ___ my phone without asking.", ["don't use", "didn't use", "not use", "won't use"], 1, "rather + altă persoană + trecut → didn't use."),
   MC("It's late. You ___ go to bed.", ["had better", "would rather", "prefer", "rather"], 0, "Sfat → you'd better / had better."),
   MC("Choose the correct sentence.", ["I'll prefer to walk.", "I'd prefer to walk.", "I'd prefer walk.", "I prefer to walking."], 1, "I'd prefer to + verb."),
   TXT("Complete with ONE word: I'd rather ___ go to the party. I'm too tired.", ["not"], "I'd rather not + verb."),
   TXT("Rewrite with RATHER (start: I'd rather ...): I prefer to read rather than watch TV.",
       ["i'd rather read than watch tv", "i would rather read than watch tv"], "would rather + verb + than + verb."),
 ]),
 dict(kind='vocab', title='Vocabular: colocații cu take, pay, put', rule=
  "<i>take part in</i> (a participa), <i>take a photo</i>, <i>take care of</i> (a avea grijă de)<br>"
  "<i>pay attention to</i> (a fi atent la), <i>pay a visit</i> (a face o vizită)<br>"
  "<i>put emphasis on</i> (a pune accent pe), <i>put off</i> (a amâna)",
  items=[
   MC("Please ___ attention to the instructions.", ["take", "make", "put", "pay"], 3, "pay attention."),
   MC("Our school will ___ part in the competition.", ["take", "pay", "do", "put"], 0, "take part in."),
   MC("Our teacher puts a lot of ___ on clear handwriting.", ["attention", "interest", "importance", "emphasis"], 3, "put emphasis on."),
   TXT("Complete with ONE word: Who will ___ care of your dog when you're away?", ["take"], "take care of."),
   TXT("Complete with ONE word: Don't put ___ your homework until Sunday night!", ["off"], "put off = a amâna."),
 ]),
 dict(kind='reading', title='Citire: A weekend without screens', text=
  "<p>Last month our class did an experiment: no phones, tablets or computers for a whole weekend. At first most of us "
  "said we would rather do extra homework than give up our phones. Our teacher just smiled and said we had better "
  "prepare some ideas.</p>"
  "<p>On Saturday morning I was bored and checked my pocket for my phone about twenty times. Then my little sister asked "
  "me to help her build a cardboard castle. We spent three hours on it and even painted the walls. In the afternoon I "
  "paid a visit to my grandparents and my grandad taught me a card game I had never played.</p>"
  "<p>On Monday we compared notes. Almost everyone slept better, and two students finished books they had started months ago. "
  "Not everything was positive: Matei missed an important message about football training. But when the teacher asked "
  "if we would repeat the experiment, more than half of the class said yes.</p>",
  items=[
   MC("How did most students feel about the experiment at the beginning?", ["Excited", "Not interested", "Scared of the teacher", "Unhappy about it"], 3, "„we would rather do extra homework than give up our phones”."),
   MC("What did the writer do on Saturday morning at first?", ["Kept looking for the phone", "Built a castle", "Visited grandparents", "Played cards"], 0, "„checked my pocket for my phone about twenty times”."),
   MC("What problem did Matei have?", ["He couldn't sleep.", "He didn't finish his book.", "He missed information about training.", "He lost his phone."], 2, "„missed an important message about football training”."),
   MC("What was the result of the class discussion?", ["Nobody wanted to try again.", "Most wanted to repeat it.", "Only the teacher liked it.", "They decided to use fewer books."], 1, "„more than half of the class said yes”."),
 ]),
 dict(kind='listening', title='Ascultare: planning the class trip', audio=
  "OK everyone, listen carefully. For the class trip we can choose between the science museum and the zoo. "
  "Most of you voted for the zoo, but the weather forecast says it will rain on Friday, so I'd rather we went to the museum. "
  "The bus leaves at eight fifteen, so you'd better be at school by eight. Bring your lunch, because the museum café is very expensive. "
  "And please don't put off returning your permission form. I need it by Wednesday.",
  items=[
   MC("Where will the class probably go?", ["The zoo", "The science museum", "A café", "The park"], 1, "„I'd rather we went to the museum”."),
   MC("What time should students arrive at school?", ["7:45", "8:00", "8:15", "8:30"], 1, "„you'd better be at school by eight”."),
   MC("When must the permission form be returned?", ["By Monday", "On Friday", "On the bus", "By Wednesday"], 3, "„I need it by Wednesday”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: which / that / who, nu what', rule=
  "Ca să legi o propoziție de un substantiv folosești <b>which</b> sau <b>that</b> (pentru lucruri) și <b>who</b> (pentru persoane), nu <b>what</b>.<br>"
  "<i>The room <b>which</b> is noisy…</i> · <i>The boy <b>who</b> lives next door…</i> · "
  "Pentru o idee întreagă: <i>…, <b>which</b> makes me happy.</i>",
  items=[
   FIX("There are many kids in class what can be noisy.", ["There are many kids in class, which can be noisy.", "There are many kids in class which can be noisy."], "Se referă la toată ideea → which."),
   FIX("The girl what sits next to me is from Italy.", ["The girl who sits next to me is from Italy.", "The girl that sits next to me is from Italy."], "Persoană → who (sau that)."),
   FIX("This is the game what I told you about.", ["This is the game which I told you about.", "This is the game that I told you about."], "Lucru → which / that."),
   FIX("We won the match, what made me happy.", ["We won the match, which made me happy."], "Comentariu despre toată propoziția → , which."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: prezentul continuu', rule="<b>am / is / are + verb-ing</b> pentru ce se întâmplă acum: <i>She is reading. They aren't playing.</i>",
  items=[
   TXT("Complete: Look! The children ___ (play) in the snow.", ["are playing"], "they → are + playing."),
   TXT("Spelling: swim → ___ (the -ing form)", ["swimming"], "consoană dublată: swimming."),
   MC("___ he wearing a jacket?", ["Do", "Does", "Is", "Are"], 2, "he → Is … -ing."),
 ]),
 dict(kind='writing', title='Compunere: o poveste', items=[
   WRITE("Write a story (100–120 words) that begins with this sentence: <i>“I would rather have stayed at home, but my friend insisted.”</i> "
         "Use paragraphs. Check that every sentence starts with a capital letter and ends with a full stop.", 100, 120,
         "I would rather have stayed at home, but my friend insisted. Alex had two tickets for the climbing wall in the new sports centre, "
         "and he didn't want to go alone.<br>When we arrived, I looked up at the wall and my legs started shaking. It was so high that I "
         "couldn't see the top. The instructor checked our ropes and told me to pay attention to my feet, not to the floor.<br>"
         "Slowly, I started to climb. Halfway up I wanted to give up, but Alex shouted, “You can do it!” Five minutes later, I touched the bell at the top.<br>"
         "Now I go every Saturday, and I'm the one who insists.",
         ["Începe cu propoziția dată și are un final?", "Are paragrafe (început, mijloc, sfârșit)?", "Folosește timpuri trecute corect?",
          "Majusculă la început și punct la sfârșitul fiecărei propoziții?", "100–120 de cuvinte?"]),
 ]),
]),
# ======================================================================= 4
dict(nr=4, tema='Present perfect · for / since · cuvinte cu -tion, -ment', sections=[
 dict(kind='grammar', title='Gramatică: present perfect, for / since, It’s … since', rule=
  "<b>have / has + participiul III</b> pentru ceva început în trecut și care ține până acum: <i>I <b>have lived</b> here for five years.</i><br>"
  "<b>for</b> + durată (<i>for two weeks</i>), <b>since</b> + momentul de început (<i>since 2020, since Monday</i>).<br>"
  "Transformare: <i>I haven't seen him <b>for</b> a year.</i> = <i>It's a year <b>since</b> I <b>last saw</b> him.</i> = <i>I last saw him a year ago.</i>",
  items=[
   MC("I have known Ana ___ we were six.", ["for", "since", "ago", "from"], 1, "Moment de început → since."),
   MC("We've lived in this flat ___ three years.", ["for", "since", "ago", "during"], 0, "Durată → for."),
   MC("___ you ever been to London?", ["Did", "Were", "Has", "Have"], 3, "Experiență → Have you ever been."),
   MC("I ___ my keys. I can't open the door.", ["lost", "was losing", "lose", "have lost"], 3, "Rezultat acum → have lost."),
   TXT("Complete with ONE word: It's two years ___ I last went skiing.", ["since"], "It's + durată + since + trecut."),
   TXT("Rewrite (start: It's a month since ...): I haven't seen my cousin for a month.",
       ["it's a month since i last saw my cousin", "it is a month since i last saw my cousin", "it's a month since i saw my cousin", "it is a month since i saw my cousin"],
       "It's a month since I last saw my cousin."),
 ]),
 dict(kind='vocab', title='Vocabular: substantive cu -tion și -ment', rule=
  "Multe verbe devin substantive cu <b>-tion</b> sau <b>-ment</b>: <i>decide → decision, explain → explanation, invite → invitation, "
  "improve → improvement, enjoy → enjoyment, agree → agreement</i>.",
  items=[
   TXT("Write the noun: invite → ___", ["invitation"], "invite + -ation."),
   TXT("Write the noun: improve → ___", ["improvement"], "improve + -ment."),
   TXT("Complete with a word from EXPLAIN: The teacher's ___ was very clear. (EXPLAIN)", ["explanation"], "explain → explanation (atenție: fără i după expl-)."),
   TXT("Complete with a word from DECIDE: It was a difficult ___ to make. (DECIDE)", ["decision"], "decide → decision."),
   MC("We were all in ___ that the plan was good.", ["agree", "agreeing", "agreed", "agreement"], 3, "in agreement = de acord."),
 ]),
 dict(kind='reading', title='Citire: The young beekeeper', text=
  "<p>Luca has kept bees since he was nine. It started when his grandfather, who has had beehives for forty years, "
  "asked him to help during the summer holidays. \"I was terrified the first time,\" Luca remembers. \"I've been stung "
  "about fifteen times since then, but now I know how to stay calm.\"</p>"
  "<p>Every spring Luca checks the hives to see if the bees have survived the winter. In summer he collects the honey, and in "
  "autumn he makes sure the bees have enough food. His biggest achievement so far is a small business: he has sold "
  "more than eighty jars of honey to neighbours and teachers. The jars have handwritten labels which his sister designed, "
  "and his grandfather says Luca is more careful with the bees than he was at the same age.</p>"
  "<p>Luca has recently started giving short talks at primary schools. \"Most children think bees are dangerous,\" he says. "
  "\"After my talk, they understand that without bees we wouldn't have many of the fruits we eat.\"</p>",
  items=[
   MC("How did Luca start keeping bees?", ["At a summer camp", "By helping his grandfather", "At school", "From a book"], 1, "„his grandfather… asked him to help”."),
   MC("How does Luca feel about bees now?", ["Calm", "Still terrified", "Bored", "Angry"], 0, "„now I know how to stay calm”."),
   MC("What does Luca do in autumn?", ["Collects honey", "Checks if the bees survived", "Makes sure the bees have food", "Sells the hives"], 2, "„in autumn he makes sure the bees have enough food”."),
   MC("What is the purpose of Luca's school talks?", ["To sell honey", "To find new beekeepers", "To show why bees are important", "To warn about dangerous bees"], 2, "„they understand that without bees we wouldn't have many of the fruits”."),
 ]),
 dict(kind='listening', title='Ascultare: a radio interview', audio=
  "Interviewer: Today I'm talking to Ioana, who has played chess since she was seven. Ioana, how long have you been in the national team? "
  "Ioana: For two years now. I joined after I won the junior championship in twenty twenty-four. "
  "Interviewer: What's the hardest part? "
  "Ioana: Concentration. A game can last four hours, so I've started running in the mornings. It really helps my brain. "
  "Interviewer: And your next competition? "
  "Ioana: It's in Vienna in March. I've never played there before, so I'm a bit nervous.",
  items=[
   MC("How long has Ioana been in the national team?", ["Seven years", "Four years", "Two years", "One year"], 2, "„For two years now”."),
   MC("Why has she started running?", ["To lose weight", "To help her concentrate", "Her coach told her to", "To meet friends"], 1, "„It really helps my brain” — concentrarea."),
   MC("How does Ioana feel about the competition in Vienna?", ["Very confident", "Bored", "Angry", "A little nervous"], 3, "„I'm a bit nervous”."),
 ]),
 dict(kind='accuracy', title='Atenție la scris: cuvinte care se încurcă', rule=
  "<b>quiet</b> = liniștit / <b>quite</b> = destul de · <b>feel</b> = a simți / <b>fell</b> = a căzut · "
  "<b>though</b> = deși / <b>through</b> = prin · <b>totally</b> (cu doi l) · <b>know</b> (cu k mut).",
  items=[
   FIX("The library is very quite, so I can study.", ["The library is very quiet, so I can study."], "quiet = liniștit."),
   FIX("I fell happy when I finish a hard problem.", ["I feel happy when I finish a hard problem."], "feel = a simți (prezent)."),
   FIX("Even tho it was cold, we went out.", ["Even though it was cold, we went out."], "though se scrie complet."),
   FIX("I still dont now why it's tottaly different.", ["I still don't know why it's totally different."], "don't, know, totally."),
 ]),
 dict(kind='school', title='Recapitulare de la școală: some / any, much / many', rule=
  "<b>some</b> în propoziții afirmative, <b>any</b> în negative și întrebări. <b>many</b> cu numărabile (books), <b>much</b> cu nenumărabile (milk).",
  items=[
   MC("Is there ___ milk in the fridge?", ["any", "some", "many", "a"], 0, "Întrebare → any."),
   MC("How ___ apples do we need?", ["much", "many", "any", "some"], 1, "apples e numărabil → many."),
   TXT("Complete with ONE word: There isn't ___ sugar left.", ["any", "much"], "Negativ cu nenumărabil → any (sau much)."),
 ]),
 dict(kind='writing', title='Compunere: un e-mail despre o reușită', items=[
   WRITE("Your English-speaking cousin wrote: <i>“What's the best thing you've done this year? Tell me about it!”</i> "
         "Write an email (100–120 words). Use the present perfect at least twice (for example <i>I've learned…, I've been…</i>) and <b>for</b> or <b>since</b>. "
         "Read it again before sending: capital letters, apostrophes, spelling.", 100, 120,
         "Hi Daria,<br>The best thing I've done this year is probably the maths olympiad training. I've been working on it since November, "
         "two evenings a week. At first some problems were so hard that I almost gave up, but now I've learned to write every step, "
         "and I make fewer careless mistakes.<br>I've also started a small game with my dad: whoever finishes a problem first chooses "
         "the dessert. I've won three times so far!<br>The competition is in February. I'm a bit nervous, but I feel much more "
         "confident than a month ago.<br>What about you? Have you started anything new?<br>Love,<br>Robert",
         ["Răspunde la întrebare și dă detalii?", "Present perfect folosit corect de cel puțin două ori?", "for / since corect?",
          "Salut, paragrafe, încheiere?", "Majuscule, apostrof, ortografie (quiet/quite, feel/fell)?", "100–120 de cuvinte?"]),
 ]),
]),
]
