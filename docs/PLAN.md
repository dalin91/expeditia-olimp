# Expediția Olimp – plan de dezvoltare v2

Planul strânge tot ce am discutat în apelul din 3 decembrie 2026. Îl detaliem la calculator, apoi îl trecem în CLAUDE.md, ca sesiunea din Claude Code de pe Pi 5 să-l implementeze pe etape.

## Principii

- Totul rulează local, pe Pi 5 (8 GB) și pe Dell Wyse (16 GB), fără placă video. Cost minim, automatizare maximă.
- Nu se antrenează niciun model. Se folosesc doar modele gata făcute, mici.
- Răspunsurile corecte stau doar pe server. Telefonul trimite răspunsul, serverul spune corect sau greșit. Jocul trebuie să funcționeze exact ca acum.
- Motorul e separat de conținut: matematica e primul pachet, engleza urmează.
- Toate valorile de recompensă sunt setări modificabile din zona de părinte, nu fixate în cod.

## Schimbări în joc

1. Notificări prin ntfy-ul existent pe Pi 5: misiune terminată (stele aurii/argintii, timp, cristale), rezumat al zilei, recompensă câștigată, demonstrații de validat, alertă dacă până sâmbătă nu a atins sesiunile săptămânii. De aflat: adresa ntfy și numele subiectului.
2. Soluția se deschide pe fiecare punct (a, b, c) separat, iar problema geamănă se dă doar pentru punctul deschis.
3. Verificarea răspunsurilor mutată pe server; content.json trimis telefonului nu mai conține răspunsurile.
4. Demonstrațiile intră în așteptare în zona de părinte; părintele validează: complet, jumătate sau nimic. Stelele și cristalele vin după validare.
5. Recapitulare automată: problemele greșite sau rezolvate cu ajutor revin peste câteva zile.
6. Încălzire de 5 minute cu calcul rapid înainte de misiune.

## Recompense: cristale

- Cristalele se câștigă doar din efort concret, nu din timpul cu aplicația deschisă.
- Propunere de pornire (toate configurabile): răspuns corect fără ajutor = 1 cristal; cu indicii sau Robo = 0,25; după soluția văzută = 0; problemă geamănă rezolvată singur = 0,5; demonstrație validată de părinte = 1 / 0,5 / 0.
- O fișă bine făcută ar aduce cam 8–10 cristale.
- Recompense reale: timp la tabletă sau pe YouTube. Părintele scade cristalele din zona de părinte când acordă recompensa.
- Valoarea în minute se decide după două săptămâni de observație, doar cu câștig de cristale.
- Jurnal pe server cu fiecare cristal câștigat sau cheltuit și motivul, ca să se poată recalcula dacă se schimbă regulile.
- Obiectiv: 2–3 sesiuni pe săptămână, nu zilnic. Seria se numără în săptămâni atinse.

## Motor pe pachete de materii

- Fiecare materie e un pachet: hartă, misiuni, probleme, indicii, probleme gemene, reguli de cristale proprii. Soldul de cristale e unul singur.
- Tipuri de răspuns generale: număr, listă de numere, text scurt, alegere din listă, potrivire, ordonare, așezare verificată automat, validat de părinte.
- Adăugarea unei materii noi înseamnă doar un pachet nou, fără rescrierea aplicației.

## Pachetul 2: engleza

- Traseul A: engleza de clasa a V-a (materia școlară).
- Traseul B: Cambridge A2 Key for Schools, apoi B1 Preliminary for Schools (Robert a trecut ușor primul nivel Cambridge).
- Exerciții: completare de goluri, variantă corectă, potrivire cuvânt–traducere, citire; compunerile și partea de vorbit le validează părintele.
- Ascultare cu voce generată local (Piper); voci mai naturale plătite doar dacă va fi nevoie.

**Manualele lui Robert** (Art Klett, clasa a V-a, curs normal și intensiv): harta materiei în [`docs/engleza/manuale.md`](engleza/manuale.md).

**Primul pas: test de plasare (decis în apelul din 3 decembrie)**

- Ordinea nivelurilor Cambridge: Starters, Movers, Flyers, A2 Key, B1 Preliminary, B2 First. Nu e sigur ce nivel a dat Robert, de aceea testul stabilește punctul de pornire.
- Test adaptiv de 20–25 de minute: pornește de la Movers și urcă până la B1 Preliminary sau chiar B2 First; se oprește când începe să greșească constant.
- Doar exerciții corectate automat: alegerea variantei corecte (citire, gramatică), completarea cuvântului lipsă, potrivire cu imagini sau definiții, adevărat/fals la un text, ascultare cu voce Piper.
- La final, o compunere scurtă de 5 minute, validată de părinte, pentru confirmare (testul receptiv poate supraestima cu cel mult un nivel).
- Rezultatul: nivelul pe fiecare abilitate. În funcție de el se alege obiectivul: examenul Cambridge potrivit, engleza de la școală sau ambele.

**Decizii din 3 decembrie**

- Calendar: aplicația urmează calendarul școlar oficial. În vacanțe nu se cer sesiuni, iar obiectivul săptămânal și alerta de sâmbătă sunt oprite. Planul de matematică se decalează ca să nu cadă în vacanța de iarnă.
- Ritm: 2 sesiuni de matematică și 2 de engleză pe săptămână de școală, deci obiectivul săptămânal e 4. O sesiune de engleză durează 40–60 de minute.
- Obiectiv engleză: se alege după testul de plasare (examenul Cambridge potrivit, engleza de la școală sau ambele). Data examenului se decide după test.
- Conținut: research foarte amănunțit, făcut la calculator, ca prioritate numărul unu. Sursele sunt ghidurile și listele oficiale Cambridge, programa de engleză pentru clasa a V-a, manualul lui Robert (editura încă necunoscută) și cărțile părintelui din folder. Scopul este acoperirea aproape completă a materiei.
- Corectare compuneri și vorbire: Haiku pre-corectează, părintele primește notificare pe ntfy și confirmă sau modifică.
- Reevaluare de nivel la fiecare 6–8 săptămâni de școală.

* Notificări pentru Robert: propriul topic ntfy, cu mesaj de tipul „Azi ai matematică, misiunea 7”; mesajul deschide aplicația. Ora se stabilește pe zile, după orarul lui (activitățile se termină între 17:00 și 18:30); părintele trimite orarul la calculator. Fără notificări în vacanțe.

- Robert poate muta singur o sesiune pe altă zi din aceeași săptămână; părintele primește notificare.
- Raport săptămânal vinerea pe ntfy: sesiuni făcute, cristale, unde a greșit.
- Mod pauză pentru teze și concursuri: părintele reduce obiectivul săptămânal dintr-o apăsare.

* Conversație de speaking în engleză: Robert vorbește, Whisper (pe Dell) transcrie, Haiku răspunde ca partener de conversație adaptat nivelului și temelor Cambridge, Piper citește răspunsul. Corecturile vin la final, nu în timpul discuției. Cost estimat: câțiva cenți pe lună. De testat întârzierea Whisper pe procesor.

## Infrastructură locală

| Server | Ce rulează |
| --- | --- |
| Pi 5, 8 GB | aplicația Expediția Olimp, ntfy (existent), Piper TTS (română și engleză) |
| Dell Wyse, 16 GB | Whisper (transcriere pentru vorbitul la engleză), opțional Ollama cu un model mic de 3–4 miliarde de parametri, doar pentru reformularea indiciilor |

- Modelul local mic e lent și nu e folosit la corectare.
- Corectarea demonstrațiilor și a compunerilor: implicit părintele. Opțional, ca ajutor, Claude Haiku 5.5 prin cheie API ($0,10 / $0,50 per milion de tokeni); cost estimat: câțiva cenți pe lună. Sonnet 5.5 ($2 / $10) doar dacă Haiku nu e suficient.
- API-ul Anthropic nu generează voce, de aceea vocea rămâne pe Piper.

## Etape propuse

1. Finalizarea instalării actuale pe Pi 5 (lista NEVERIFICAT din CLAUDE.md). **Făcut pe 3 decembrie**, cu excepția pașilor care țin de părinte (iPhone-ul real, Robo amânat); detalii în CLAUDE.md.
2. Verificarea pe server + soluție și problemă geamănă pe puncte. **Implementată pe 3 decembrie pe ramura `etapa2`** (offline: răspunsul se păstrează și se verifică la revenire; grile cu răspuns după fiecare întrebare); se trece pe jocul real după ce o încearcă părintele.
3. Validarea demonstrațiilor de către părinte + notificări ntfy. **Implementată pe 3 decembrie** (ramura `etapa2`): pas de control, poză, validare, notificări pentru demonstrații / misiuni / note; rezumatul zilei și alerta de sâmbătă rămân pentru etapa 4 (au nevoie de calendar).
4. Cristale, jurnal, recompense, obiectivul săptămânal. **Cristalele, jurnalul și recompensele: făcute pe 3 decembrie** (obiectiv: **200** de cristale din 4 decembrie, înainte 150; indiciile pe punct și depunctarea pe punct tot din 4 decembrie = 100 RON credit jocuri PC, până pe 6 martie 2027; testul de engleză = 5 cristale). **Săptămâna luni–duminică + 3 mementouri pentru Robert (luni, joi, sâmbătă), făcute pe 3 decembrie**; seria în săptămâni rămâne de făcut.
5. Recapitulare și încălzire.
6. Refactorizarea în motor + pachetul de matematică.
7. Piper și pachetul de engleză (clasa a V-a și A2 Key). **Început pe 3 decembrie, înaintea etapelor 5–6, la cererea părintelui:** traseul B1 → B2 cu primele 4 misiuni (vocea telefonului în loc de Piper deocamdată); examen țintă B1 Preliminary for Schools în mai–iunie 2027. **Pe 4 decembrie: misiunile 5–12** (trecutul, used to și comparațiile, modalele, condiționalul, pasivul, propozițiile relative și -ing/to; mini-teste la 8 și 12, cu vorbirea indirectă și phrasal verbs ca recapitulare). Ajung până la jumătatea lui ianuarie la 2 pe săptămână; următoarele (13+, până la sfârșitul lui februarie, plus o simulare completă) se scriu după reevaluarea cu testul de plasare.
8. Whisper pe Dell Wyse pentru vorbit; opțional Ollama și Haiku.

## Decizii din 3 decembrie (seara, pe Pi 5)

- **Demonstrațiile (etapa 3): B + C + A.** (B) la fiecare demonstrație, un **pas de control** verificat automat de server (rezultatul-cheie din calcul sau o întrebare cu variante); corect → **1★ imediat**. (C) **poză cu foaia** făcută din aplicație, păstrată doar pe Pi (~60 de zile). (A) **părintele validează** restul stelelor (complet / jumătate / nimic) din zona Părinte, cu notificare. Autoevaluarea lui Robert rămâne doar ca propunere pentru părinte. Până la validare, misiunea apare „terminată, așteaptă confirmarea părintelui”, ca să poată merge mai departe. Pași de control de scris: 40 de puncte în probleme + 28 în gemene, verificați prin calcul.
- **Pașii pe foaie** (mesaj repetat): ca la examen, se punctează și rezolvările parțiale; pe foaie se scriu toți pașii, nu doar rezultatul, ca să nu piardă puncte și să evite greșelile de neatenție. Apare la începutul misiunii, la fiecare demonstrație, deasupra soluțiilor („fiecare pas are punctele lui”) și în validarea părintelui (bifa „Lipsesc pași” → mesaj pentru Robert).
- **ntfy propriu pe Pi 5** (instalat pe 3 decembrie): container `ntfy` (`/opt/docker/ntfy`, v2.38.3), LAN `http://ntfy.lab`, iPhone `https://pi5-1.tail813aa2.ts.net:8444` (iOS cere HTTPS; ntfy.sh primește doar semnalul „mesaj nou”). Acces doar cu cont: `alin` (admin), `robert` (citește `olimp-robert`), `olimp` (serverul jocului, scrie `olimp-*`, token), `kuma` (Uptime Kuma, scrie `alerte`, token). Subiecte: **`olimp-parinte`**, **`olimp-robert`**, `alerte`. Uptime Kuma a fost mutat de pe ntfy.sh pe ntfy.lab.

## De decis la calculator

- ~~Adresa ntfy și subiectul notificărilor.~~ Decis: vezi „Decizii din 3 decembrie (seara)”.
- Valorile exacte ale cristalelor și, după observație, câte minute valorează un cristal.
- În ce zile din săptămână se așteaptă sesiunile.
- Dacă se activează Haiku pentru ajutor la corectare.

## Completări din discuția vocală (nu erau în document)

- **Sursa exercițiilor de engleză:** exercițiile se generează după formatul oficial al examenului, cu modelele de test gratuite de pe site-ul Cambridge ca reper. Nu se copiază din culegeri sau cărți cu drepturi de autor; cărțile părintelui se folosesc doar ca să verificăm că acoperim toată materia.
- **Grilă de corectare pentru scris:** o grilă simplă, după criteriile Cambridge pentru nivelul respectiv, ca pre-corectarea Haiku și validarea părintelui să fie consecvente.
- **Prețurile API** din secțiunea de infrastructură sunt estimări din discuție; se verifică pe pagina oficială Anthropic înainte de activarea cheii. Serverul are acum `ROBO_MODEL=claude-sonnet-5-5` implicit pentru Robo; pentru corectări planul preferă Haiku.

---
Sursa: documentul „Expediția Olimp – plan de dezvoltare v2” (https://claude.ai/artifact/64Z8aWbv76d7AdNAMcutAy), copiat aici pe 3 decembrie 2026. De acum, **acest fișier este versiunea de lucru**; documentul din Claude nu se mai actualizează.

## Stare: testul de plasare la engleză (3 dec 2026)
Făcut înaintea etapei de engleză, ca prim pas al research-ului: `/placement/` în aplicația de pe server (vezi CLAUDE.md). Rezultatul lui Robert (nivel estimat, abilitățile slabe, scrierea evaluată de părinte) se folosește la alegerea nivelului de start pentru pachetul de engleză; reevaluare cu un test nou la 6–8 săptămâni.

## Plan de îmbunătățiri după analiza GrilePro (4 dec 2026, acceptat de părinte)
Analizat: grilepro.ro/engleza (B2 First pentru liceeni; teste luate parțial din cărți, fără statistici de progres la engleză). Se preiau doar idei, nu conținut. Ordinea aprobată:
1. **Acum (făcute pe 4 dec):**
   - A1 explicația imediat după răspunsul corect la engleză (gratuită, nu dă răspunsul la o greșeală);
   - A2 vorbirea ca la examen: expresii utile pe fiecare parte, modul „cu partener” (părintele e examinatorul / celălalt candidat; partea 3 până la 3 minute), cronometrul cu ținta;
   - A3 „Gramatica pe scurt”: timpurile pe axa timpului, 70 de verbe neregulate cu căutare, regulile din misiuni, printare.
2. **Decembrie (făcute pe 4 dec):** B4 „Caietul de greșeli” (engleză + matematică; întrebările greșite revin după 1, 3, 7 zile) și B5 „10 pe zi” (5–7 minute, serie zilnică cu 2 zile libere pe lună).
3. **Ianuarie:** B6 vocabular B1 pe teme, cu cartonașe, Piper și repetare pe cutii (listele după lista oficială Cambridge, exemplele originale), odată cu reevaluarea și misiunile 13+.
4. **Februarie:** C7 simularea completă B1 cu timpii examenului; apoi C8 „Progresul meu” pentru Robert și, opțional, C9 mediere.
**Decis de părinte (4 dec):** „10 pe zi” terminat = 0,25 cristale, o dată pe zi (regula `daily`, modificabilă); caietul nu dă cristale separat; seria zilnică dă insigne la 7, 14, 30 de zile. Obiectivul rămâne 200.
