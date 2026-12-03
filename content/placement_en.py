# -*- coding: utf-8 -*-
"""Test de plasare la engleză (adaptiv): SURSA conținutului.

Itemii sunt ORIGINALI, scriși după formatul public al examenelor Cambridge (tipuri de sarcini și nivel),
nu copiați din teste oficiale sau din culegeri. Instrucțiunile sunt în română, sarcinile în engleză (britanică).

Fiecare nivel are 10 itemi în 4 ecrane: 3 de gramatică/vocabular (alegere), un text de citit cu 3 întrebări,
2 spații de completat (un cuvânt / formare de cuvinte / transformare), o înregistrare citită de telefon cu 2 întrebări.
Trece la nivelul următor cu cel puțin 70% din itemii la care a putut răspunde (cei de ascultare se scot dacă
telefonul nu are voce în engleză).

După modificări: python3 content/build_placement.py  (validează și scrie server/placement_en.json)
"""

PASS = 0.7

# skill: grammar | vocab | reading | listening
# type:  mc (answer = indexul variantei corecte) | gap (answers = variante acceptate, comparate fără majuscule/spații)
#        wf (formare de cuvinte, cu base) | kwt (transformare cu cuvânt-cheie)
# focus: ce verifică itemul (apare doar în raportul pentru părinte)

LEVELS = [
    dict(id='mv', short='Movers', name='A1 Movers', cefr='A1', label='A1 (Movers)', rate=0.85, screens=[
        dict(kind='use', ro='Alege varianta corectă pentru fiecare propoziție.', items=[
            dict(id='mv-g1', type='mc', skill='grammar', prompt='My sister ___ to school by bus every day.',
                 options=['go', 'goes', 'going'], answer=1, focus='prezentul simplu, persoana a III-a (-s)'),
            dict(id='mv-g2', type='mc', skill='grammar', prompt='Yesterday we ___ a film about dolphins.',
                 options=['watched', 'watch', 'watching'], answer=0, focus='trecutul simplu, verb regulat'),
            dict(id='mv-v1', type='mc', skill='vocab', prompt="It's snowing! Put your ___ on your hands.",
                 options=['socks', 'glasses', 'gloves'], answer=2, focus='vocabular: haine'),
        ]),
        dict(kind='reading', ro='Citește textul și răspunde la întrebări.', title="Sam's Saturdays",
             text=("Hi! I'm Sam and I'm nine years old. I live in a flat near the park with my mum, my dad and my "
                   "little brother, Ben. Ben is five. On Saturday mornings, we go to the park and play football. "
                   "Ben can't kick the ball very far, but he loves running after it! After the game, Dad buys us "
                   "ice creams. I always have chocolate, but Ben's favourite is strawberry."),
             items=[
                 dict(id='mv-r1', type='mc', skill='reading', prompt='Where does Sam live?',
                      options=['in a house', 'in a flat', 'at school'], answer=1, focus='informație explicită'),
                 dict(id='mv-r2', type='mc', skill='reading', prompt='How old is Ben?',
                      options=['five', 'nine', 'seven'], answer=0, focus='informație explicită'),
                 dict(id='mv-r3', type='mc', skill='reading', prompt='Which ice cream does Ben like best?',
                      options=['chocolate', 'banana', 'strawberry'], answer=2, focus='informație explicită (favourite)'),
             ]),
        dict(kind='open', ro='Scrie UN singur cuvânt în fiecare spațiu.', items=[
            dict(id='mv-o1', type='gap', skill='grammar', prompt='Look! The children ___ playing in the garden.',
                 answers=['are'], focus='prezentul continuu (to be + -ing)'),
            dict(id='mv-o2', type='gap', skill='grammar', prompt="I've got a cat. ___ name is Tiger.",
                 answers=['its', 'her', 'his'], focus="adjectiv posesiv (its, nu it's)"),
        ]),
        dict(kind='listening', ro='Citește întâi întrebările. Apoi apasă „Ascultă”. Poți asculta de cel mult 2 ori.',
             script=("Hello, children. This is Mrs Brown. Tomorrow is our school trip to the zoo. Please come to school "
                     "at eight o'clock, not at nine o'clock. Bring a sandwich, a drink and a hat, because it's going to "
                     "be hot and sunny. Don't bring any money, please. See you tomorrow!"),
             items=[
                 dict(id='mv-l1', type='mc', skill='listening', prompt='What time must the children come to school tomorrow?',
                      options=["at seven o'clock", "at nine o'clock", "at eight o'clock"], answer=2, focus='ora, cu o variantă-capcană auzită'),
                 dict(id='mv-l2', type='mc', skill='listening', prompt='What must the children NOT bring?',
                      options=['money', 'a hat', 'a drink'], answer=0, focus='negația (don\'t bring)'),
             ]),
    ]),

    dict(id='fl', short='Flyers', name='A2 Flyers', cefr='A2', label='A2 de bază (Flyers)', rate=0.9, screens=[
        dict(kind='use', ro='Alege varianta corectă pentru fiecare propoziție.', items=[
            dict(id='fl-g1', type='mc', skill='grammar', prompt='Have you ever ___ a real snake?',
                 options=['saw', 'seen', 'see'], answer=1, focus='prezentul perfect (participiul III)'),
            dict(id='fl-g2', type='mc', skill='grammar', prompt='This book is ___ than the one I read last week.',
                 options=['more interesting', 'interestinger', 'the most interesting'], answer=0, focus='comparativul adjectivelor lungi'),
            dict(id='fl-v1', type='mc', skill='vocab', prompt="Take an ___ with you. It's going to rain this afternoon.",
                 options=['island', 'envelope', 'umbrella'], answer=2, focus='vocabular: vreme / obiecte'),
        ]),
        dict(kind='reading', ro='Citește textul și răspunde la întrebări.', title='A stormy night',
             text=("Last summer, Lily went camping in the mountains with her uncle. On the first night, there was a "
                   "terrible storm and the wind blew their tent away! They had to sleep in the car. Lily was angry at "
                   "first, but the next morning the sky was clear and they saw a beautiful rainbow over the lake. Her "
                   "uncle took a photo of it, and now it's on the wall in Lily's bedroom. \"Next time,\" Lily says, "
                   "\"I'll check the weather before we go!\""),
             items=[
                 dict(id='fl-r1', type='mc', skill='reading', prompt='Where did Lily and her uncle sleep on the first night?',
                      options=['in the tent', 'in the car', 'in a hotel'], answer=1, focus='informație explicită'),
                 dict(id='fl-r2', type='mc', skill='reading', prompt='How did Lily feel when the tent blew away?',
                      options=['angry', 'excited', 'bored'], answer=0, focus='sentimente'),
                 dict(id='fl-r3', type='mc', skill='reading', prompt='What will Lily do before her next camping trip?',
                      options=['buy a bigger tent', 'take more photos', 'find out what the weather will be like'], answer=2,
                      focus='parafrază (check the weather)'),
             ]),
        dict(kind='open', ro='Scrie UN singur cuvânt în fiecare spațiu.', items=[
            dict(id='fl-o1', type='gap', skill='grammar', prompt="Tom is very good ___ maths, but he doesn't like history.",
                 answers=['at'], focus='prepoziție după adjectiv (good at)'),
            dict(id='fl-o2', type='gap', skill='grammar', prompt='I was having a shower ___ the phone rang.',
                 answers=['when'], focus='trecutul continuu + trecutul simplu (when)'),
        ]),
        dict(kind='listening', ro='Citește întâi întrebările. Apoi apasă „Ascultă”. Poți asculta de cel mult 2 ori.',
             script=("Hi Jack, it's Oliver. I'm calling about the football match on Saturday. It isn't at the sports "
                     "centre any more. It's at Green Park now, next to the library. The match starts at half past ten, "
                     "so let's meet at the park gate at ten past ten. Oh, and can you bring your blue T-shirt? Our team "
                     "is wearing blue this time. See you!"),
             items=[
                 dict(id='fl-l1', type='mc', skill='listening', prompt='Where is the football match now?',
                      options=['at the sports centre', 'at Green Park', 'at the library'], answer=1, focus='schimbare de informație'),
                 dict(id='fl-l2', type='mc', skill='listening', prompt='What time will the boys meet?',
                      options=['at 10:30', 'at 10:10', 'at 10:20'], answer=1, focus='ora (half past / ten past)'),
             ]),
    ]),

    dict(id='ke', short='Key', name='A2 Key for Schools', cefr='A2', label='A2 (Key)', rate=0.95, screens=[
        dict(kind='use', ro='Alege varianta corectă pentru fiecare propoziție.', items=[
            dict(id='ke-g1', type='mc', skill='grammar', prompt="If it ___ tomorrow, we'll stay at home and play board games.",
                 options=['will rain', 'rained', 'rains'], answer=2, focus='condiționala de tip 1'),
            dict(id='ke-g2', type='mc', skill='grammar', prompt="Students ___ wear a uniform at my school. It's a rule.",
                 options=['must', 'might', 'can'], answer=0, focus='verbe modale (obligație)'),
            dict(id='ke-v1', type='mc', skill='vocab', prompt="The museum is free, so you don't need to buy a ___.",
                 options=['menu', 'ticket', 'receipt'], answer=1, focus='vocabular: oraș / timp liber'),
        ]),
        dict(kind='reading', ro='Citește textul și răspunde la întrebări.', title='Science on screen',
             text=("Twelve-year-old Maya Patel started making short science videos last year. \"At first, I only filmed "
                   "simple experiments in our kitchen, like making a volcano with vinegar and baking soda,\" she says. "
                   "\"My mum helped me with the camera, but now I do everything on my own.\" Maya's videos became "
                   "popular after her science teacher showed one of them in class. Now she has more than two thousand "
                   "followers. Each video takes her about three hours to make: writing, filming and editing. "
                   "\"Editing is the hardest part,\" Maya says, \"because I always want everything to be perfect.\" "
                   "One day, she hopes to study chemistry at university."),
             items=[
                 dict(id='ke-r1', type='mc', skill='reading', prompt='Who helps Maya with her videos now?',
                      options=['her mum', 'nobody', 'her teacher'], answer=1, focus='parafrază (on my own)'),
                 dict(id='ke-r2', type='mc', skill='reading', prompt="Why did Maya's videos become popular?",
                      options=['Her teacher showed one to a class.', 'She made a video in a famous lab.',
                               'Her mum shared them with friends.'], answer=0, focus='cauză'),
                 dict(id='ke-r3', type='mc', skill='reading', prompt='Which part of making a video does Maya find most difficult?',
                      options=['writing', 'filming', 'editing'], answer=2, focus='parafrază (the hardest part)'),
             ]),
        dict(kind='open', ro='Scrie UN singur cuvânt în fiecare spațiu.', items=[
            dict(id='ke-o1', type='gap', skill='grammar', prompt='We have lived in this town ___ 2019.',
                 answers=['since'], focus='prezentul perfect + since'),
            dict(id='ke-o2', type='gap', skill='grammar', prompt="That's the girl ___ won the race last week.",
                 answers=['who', 'that'], focus='pronume relativ'),
        ]),
        dict(kind='listening', ro='Citește întâi întrebările. Apoi apasă „Ascultă”. Poți asculta de cel mult 2 ori.',
             script=("Good morning, everyone. This is an announcement about this afternoon's swimming lesson. The pool "
                     "is being cleaned today, so the lesson won't start at two o'clock as usual. It will start one hour "
                     "later, at three o'clock. Year Seven students, please meet Mr Clark in the main hall, not at the "
                     "front gate. And please remember to bring your own towel. The sports centre doesn't have any today. "
                     "Thank you."),
             items=[
                 dict(id='ke-l1', type='mc', skill='listening', prompt='What time does the swimming lesson start today?',
                      options=["at two o'clock", "at three o'clock", "at four o'clock"], answer=1, focus='schimbare de oră'),
                 dict(id='ke-l2', type='mc', skill='listening', prompt='Where should Year Seven students meet Mr Clark?',
                      options=['in the main hall', 'at the front gate', 'at the pool'], answer=0, focus='loc, cu variantă-capcană (not at)'),
             ]),
    ]),

    dict(id='pe', short='Prelim.', name='B1 Preliminary for Schools', cefr='B1', label='B1 (Preliminary)', rate=1.0, screens=[
        dict(kind='use', ro='Alege varianta corectă pentru fiecare propoziție.', items=[
            dict(id='pe-g1', type='mc', skill='grammar', prompt='I wish I ___ more time to practise the guitar.',
                 options=['have', 'will have', 'had', 'am having'], answer=2, focus='wish + trecut (dorință prezentă)'),
            dict(id='pe-g2', type='mc', skill='grammar', prompt='By the time we got to the cinema, the film ___.',
                 options=['already starts', 'had already started', 'has already started', 'is already started'], answer=1,
                 focus='mai mult ca perfectul'),
            dict(id='pe-v1', type='mc', skill='vocab', prompt="Could you ___ me a favour and water my plants while I'm away?",
                 options=['make', 'give', 'take', 'do'], answer=3, focus='colocație (do a favour)'),
        ]),
        dict(kind='reading', ro='Citește textul și răspunde la întrebări.', title='A month without my phone',
             text=("Last spring, our class tried an experiment: for one month, we could only use our phones to make "
                   "calls. I expected it to be easy, because I'd always thought I didn't use mine very much. I was "
                   "wrong. On the first day, I picked up my phone more than thirty times, usually for no reason at all. "
                   "The first week was the hardest. My friends were making plans in group chats, and I kept missing "
                   "them. By the third week, though, something had changed. I was reading again, and I finished two "
                   "novels, something I hadn't done for ages. I was sleeping better, too. Now that the month is over, "
                   "I use my phone normally again, but I've turned off most notifications. I don't think phones "
                   "themselves are the problem. The problem is that we pick them up without even noticing."),
             items=[
                 dict(id='pe-r1', type='mc', skill='reading', prompt='Before the experiment, what did the writer believe?',
                      options=['The experiment would be very difficult.', "The writer didn't use the phone very much.",
                               'Friends would also take part.', 'Phones were bad for sleep.'], answer=1, focus='opinia autorului'),
                 dict(id='pe-r2', type='mc', skill='reading', prompt='What was the main problem in the first week?',
                      options=["The writer couldn't sleep well.", 'The writer had to make too many calls.',
                               'The writer missed plans that friends made online.', 'The writer had too much homework.'],
                      answer=2, focus='parafrază'),
                 dict(id='pe-r3', type='mc', skill='reading', prompt='What does the writer think at the end?',
                      options=['Phones should be banned at school.', 'People should be more aware of how they use phones.',
                               'The experiment was a waste of time.', 'Reading is more important than sleeping.'],
                      answer=1, focus='ideea principală / concluzia'),
             ]),
        dict(kind='open', ro='Scrie UN singur cuvânt în fiecare spațiu.', items=[
            dict(id='pe-o1', type='gap', skill='grammar', prompt='It was ___ a hot day that we decided to go to the beach.',
                 answers=['such'], focus='such ... that'),
            dict(id='pe-o2', type='gap', skill='grammar', prompt='Neither Tom ___ his sister came to the party.',
                 answers=['nor'], focus='neither ... nor'),
        ]),
        dict(kind='listening', ro='Citește întâi întrebările. Apoi apasă „Ascultă”. Poți asculta de cel mult 2 ori.',
             script=("Hi, I'm Daniel. Last summer, I spent two weeks as a volunteer at an animal rescue centre near the "
                     "coast. I'd expected to spend most of my time with the animals, but actually, a lot of the work was "
                     "cleaning and preparing food, which wasn't very exciting. The best moment was on my last day, when "
                     "we returned a young seal to the sea. Everyone was cheering! I'd definitely do it again, but next "
                     "time I'd like to stay longer, because two weeks wasn't enough to learn everything."),
             items=[
                 dict(id='pe-l1', type='mc', skill='listening', prompt='What surprised Daniel about the work?',
                      options=['He had to work at night.', 'The animals were dangerous.', 'The centre was far from the sea.',
                               'He did a lot of cleaning and food preparation.'], answer=3, focus='așteptare vs. realitate'),
                 dict(id='pe-l2', type='mc', skill='listening', prompt='What would Daniel do differently next time?',
                      options=['choose a different centre', 'go with his friends', 'stay for a longer time', 'work only with seals'],
                      answer=2, focus='intenție (I\'d like to)'),
             ]),
    ]),

    dict(id='fi', short='First', name='B2 First for Schools', cefr='B2', label='B2 (First)', rate=1.0, screens=[
        dict(kind='use', ro='Alege varianta corectă pentru fiecare propoziție.', items=[
            dict(id='fi-g1', type='mc', skill='vocab', prompt='Despite the heavy snow, the climbers ___ to reach the top of the mountain.',
                 options=['succeeded', 'managed', 'achieved', 'could'], answer=1, focus='verb + to (manage to vs succeed in)'),
            dict(id='fi-g2', type='mc', skill='grammar', prompt="I'd rather you ___ tell anyone about this yet.",
                 options=["don't", "won't", "haven't", "didn't"], answer=3, focus="would rather + trecut"),
            dict(id='fi-v1', type='mc', skill='vocab', prompt='Our teacher ___ a lot of emphasis on accurate spelling.',
                 options=['puts', 'makes', 'gives', 'does'], answer=0, focus='colocație (put emphasis on)'),
        ]),
        dict(kind='reading', ro='Citește textul și răspunde la întrebări.', title='The museum nobody visits',
             text=("Every town seems to have one: a small museum that local people walk past for years without ever "
                   "going in. In mine, it's the Museum of Clocks, a narrow building squeezed between a bakery and a "
                   "bank. I only went inside last winter because it had started pouring with rain and the bakery was "
                   "packed.\n\nI had assumed it would be dusty and dull. Instead, the owner, an elderly man called "
                   "Mr Hale, greeted me as if I were an old friend and spent forty minutes showing me how each clock "
                   "worked. Some were three hundred years old; one had been made by a twelve-year-old apprentice who, "
                   "Mr Hale said with a smile, \"probably got into trouble for every mistake\".\n\nWhat struck me most "
                   "was not the clocks themselves but Mr Hale's patience. He never rushed and never once checked the "
                   "time, which, in a room full of clocks, felt almost like a joke. When I left, I realised I hadn't "
                   "thought about my phone once.\n\nI've been back three times since. The museum still has hardly any "
                   "visitors, and part of me is glad. It feels like a secret worth keeping, even though I know it "
                   "shouldn't be."),
             items=[
                 dict(id='fi-r1', type='mc', skill='reading', prompt='Why did the writer first go into the museum?',
                      options=['A friend had recommended it.', 'The writer wanted to get out of the rain.',
                               'The writer had always been interested in clocks.', 'The bakery next door was closed.'],
                      answer=1, focus='detaliu cu distractori apropiați'),
                 dict(id='fi-r2', type='mc', skill='reading', prompt="What \"felt almost like a joke\" to the writer?",
                      options=['the clocks all showing different times', 'the writer arriving late',
                               "Mr Hale's stories about the apprentice", 'Mr Hale never checking the time in a room full of clocks'],
                      answer=3, focus='referință / ironie'),
                 dict(id='fi-r3', type='mc', skill='reading', prompt='How does the writer feel about the museum having so few visitors?',
                      options=['worried that it will have to close',
                               'partly pleased, although the museum deserves more visitors',
                               'angry with the local people', 'not interested either way'],
                      answer=1, focus='atitudine / sentimente amestecate'),
             ]),
        dict(kind='open', ro='Completează spațiul așa cum cere fiecare exercițiu.', items=[
            dict(id='fi-o1', type='wf', skill='vocab', base='WILLING',
                 prompt='Her ___ to help others makes her very popular at school.',
                 answers=['willingness'], focus='formare de cuvinte (substantiv cu -ness)'),
            dict(id='fi-o2', type='kwt', skill='grammar', key='LAST',
                 first="I haven't been to the cinema for two months.",
                 prompt="It's two months ___ to the cinema.",
                 answers=['since i last went'], focus='transformare: prezent perfect → it\'s ... since + trecut'),
        ]),
        dict(kind='listening', ro='Citește întâi întrebările. Apoi apasă „Ascultă”. Poți asculta de cel mult 2 ori.',
             script=("People often ask me whether I always wanted to be a marine biologist. The honest answer is no. "
                     "As a teenager, I was convinced I'd become an architect; I loved drawing buildings. What changed my "
                     "mind wasn't an inspiring teacher or a nature documentary, as people tend to assume. It was a summer "
                     "job in an aquarium gift shop. I spent my breaks watching the octopus tank, and I became fascinated "
                     "by how clever those animals were. Looking back, I'm grateful I didn't rush into a decision at "
                     "sixteen. So my advice to students is simple: don't panic if you don't know yet what you want to do. "
                     "Your interests can appear in the most unexpected places."),
             items=[
                 dict(id='fi-l1', type='mc', skill='listening', prompt='What made the speaker decide to become a marine biologist?',
                      options=['a nature documentary', 'an inspiring teacher', 'a summer job', 'a family holiday by the sea'],
                      answer=2, focus='distractori menționați și respinși'),
                 dict(id='fi-l2', type='mc', skill='listening', prompt="What is the speaker's main advice?",
                      options=['Choose your career as early as possible.', "It's fine if you don't know your future career yet.",
                               'Ask your teachers which job to choose.', 'Take any summer job you can find.'],
                      answer=1, focus='ideea principală'),
             ]),
    ]),
]

# Ce scriere primește, după ultimul nivel la care a ajuns.
WRITING_FOR = {'mv': 'w1', 'fl': 'w1', 'ke': 'w2', 'pe': 'w3', 'fi': 'w4'}

WRITING = {
    'w1': dict(level='A1–A2', min=25, target='4–6 propoziții (cam 30 de cuvinte)',
               ro='Scrie-i unui prieten din Anglia despre weekendul tău: unde ai fost, ce ai făcut și ce ți-a plăcut cel mai mult.',
               en='Write to your English friend about your last weekend. Where did you go? What did you do? What did you like best?',
               expect='Propoziții simple și corecte (I went…, I played…, I liked…), legate cu and / but / then. Greșelile mici sunt normale dacă mesajul se înțelege.'),
    'w2': dict(level='A2', min=25, target='25 de cuvinte sau mai mult',
               ro='Scrie un e-mail prietenului tău Alex, care vine la tine în București vara viitoare. Spune-i cum e vremea vara, propune un loc pe care să-l vizitați împreună și ce mâncare să încerce.',
               en="Your English friend Alex is going to visit you in Bucharest next summer. Write an email to Alex:\n• say what the weather is usually like in summer\n• suggest one place you can visit together\n• say what food Alex should try",
               expect='Toate cele 3 puncte acoperite, mesajul clar pentru Alex. Propoziții scurte, câteva greșeli sunt acceptabile la A2.'),
    'w3': dict(level='B1', min=80, target='cam 100 de cuvinte',
               ro='Scrie o poveste. Povestea trebuie să înceapă cu propoziția dată.',
               en="Write a story. Your story must begin with this sentence:\n\"When I opened the door, I couldn't believe my eyes.\"",
               expect='Poveste cu început, desfășurare și final; timpuri trecute variate (was doing, had done), conectori (suddenly, then, finally), vocabular variat.'),
    'w4': dict(level='B2', min=100, target='cam 120 de cuvinte',
               ro='Scrie un eseu scurt. Spune-ți părerea și dă cel puțin două motive.',
               en='Is it better to learn English at school or on your own, online? Write a short essay. Give your opinion and at least two reasons.',
               expect='Opinie clară, 2 argumente dezvoltate, paragrafe, conectori (however, on the other hand, in my opinion), structuri complexe și vocabular precis.'),
}

# Grila pentru părinte (0–5 pe fiecare criteriu), simplificată după criteriile Cambridge pentru scriere.
RUBRIC = [
    dict(k='c', name='Conținut', d='A făcut ce i s-a cerut? A acoperit toate punctele? 5 = tot, informat clar; 3 = lipsește ceva; 1 = foarte puțin legat de cerință.'),
    dict(k='o', name='Organizare', d='Ideile curg logic, legate cu and/but/because/then (A2) sau however/although/first of all (B1–B2)? 5 = foarte legat; 3 = propoziții simple înșirate; 1 = greu de urmărit.'),
    dict(k='l', name='Limbă', d='Vocabular și gramatică pentru nivel. 5 = variat, greșeli rare; 3 = simplu, greșeli care nu împiedică înțelegerea; 1 = greșelile ascund mesajul.'),
]

# Câteva întrebări înainte de test (despre obiceiuri), ca să știm de unde pornim.
ABOUT = [
    dict(k='years', q='De câți ani înveți engleza?', options=['1–2 ani', '3–4 ani', '5 ani sau mai mult']),
    dict(k='extra', q='Faci engleză și în afara școlii (meditații, curs)?', options=['Da, acum', 'Am făcut înainte', 'Nu']),
    dict(k='media', q='Cât de des te uiți la filme / YouTube sau joci jocuri în engleză?', options=['Rar', 'De câteva ori pe săptămână', 'În fiecare zi']),
    dict(k='hard', q='Ce ți se pare cel mai greu la engleză?', options=['Să înțeleg când ascult', 'Să citesc texte lungi', 'Să scriu', 'Să vorbesc', 'Gramatica']),
    dict(k='exam', q='Ai dat vreun examen Cambridge?', options=['Nu', 'Da: Starters / Movers / Flyers', 'Da: Key sau mai sus']),
]

# Vorbire (opțional, o face părintele, 3–5 minute): întrebări pe niveluri + grilă 0–5.
SPEAKING = dict(
    questions={
        'A1–A2': ["What's your favourite subject at school? Why?", 'Tell me about your best friend.',
                  'What did you do last weekend?', 'What do you usually do after school?'],
        'B1': ['Tell me about a place you would like to visit and why.', 'What do you like and dislike about your school?',
               'Describe a film or a book you enjoyed.'],
        'B2': ['Should children your age have their own smartphone? Why / why not?',
               'If you could change one thing about your school, what would it be?',
               'Is it better to have a few close friends or lots of friends?'],
    },
    rubric=[
        dict(k='f', name='Fluență', d='Vorbește fără pauze lungi? 5 = curge natural; 3 = pauze, dar continuă; 1 = cuvinte izolate.'),
        dict(k='a', name='Corectitudine', d='Gramatica (timpuri, ordinea cuvintelor). 5 = greșeli rare; 3 = greșeli frecvente, dar se înțelege; 1 = greu de înțeles.'),
        dict(k='v', name='Vocabular', d='Găsește cuvintele? 5 = variat, precis; 3 = simplu, mai caută cuvinte; 1 = foarte puține cuvinte.'),
    ],
)
