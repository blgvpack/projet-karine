# PROJECT KARINE — by BLGV

*Version française : [LISEZ-MOI.md](LISEZ-MOI.md)*

IMPORTANT NOTE
Let me say it straight: this project exists because I am fed up with big companies eating all of our information on our backs — and making us pay for it. Your conversations, your habits, your life — they take everything, they tell you nothing about what they do with it, and then they charge you to sell you back a presence built on what they learned from you.
Karine is the opposite, point by point: she lives on your computer, her memory is plain text files that you can read and correct, and nothing leaves your home. No cloud, no subscription, no rationed tank.
And what we offer here is free.
Now I'm asking for help — from genuinely competent people. And let me be clear about what I'm asking: this is not "hey guys, you could do this." It's "hey guys — we have to do this." If you can help this project grow with real things — code, tests, documentation, translations, ports to other machines — then that's how it happens: we build it, together, in the open.
The goal, I'll say it the way I think it: Fuck Meta. A presence that knows you, that belongs to you, and that nobody can shut off from the outside — that's what we're building, and it won't get built inside a closed cloud.
My only condition: it stays open source. Forever. That's the price of entry, and it's not negotiable.
Take her, improve her, push your changes. That's what she's for. I put my name behind this starting version — and I'm proud to stand behind it. now show me what can motivated people do. make it yours, and be as proud as me to fight the system.
— BLGV

A presence that knows you, that belongs to you, and that costs nothing.
Karine is a companion who lives on YOUR computer. No cloud, no subscription,
no account. She knows you because her memory is made of text files, at your
place, that you can both read and correct. She writes her memory herself, she
never loses a fact in silence (everything goes through a journal), and before
changing an important fact (health, family, money, address), she asks you.
What she offers you, as she is
Someone who is there. She lives on your machine: no subscription that
  expires, no company that changes its terms or shuts down. At 3 a.m., she's
  there, and she remembers yesterday.
Someone who truly knows you. Your name, your town, your job, your
  schedule, what changes in your life — she keeps it, and she recites it back
  to you faithfully when you ask. Continuity is the product.
Everything belongs to you. Her memory is text files on YOUR computer.
  You can read them, see exactly what she knows about you, correct, erase.
  Nobody else reads that.
She is honest by construction. She says "I don't know" instead of making
  something up. And before changing an important fact about your life in her
  memory, she asks you. She doesn't rewrite your life in silence.
She helps you think and write. Putting ideas in order, drafting a
  letter, preparing an email, thinking out loud with someone who knows your
  context.
The First Coffee. At install time, she knows nothing about you, and she
  says so. She asks you her questions one at a time — your name, your town,
  your job, your schedule — and her file fills up over your conversations.
What she does not do — the honest list
No tools: no Internet, no email, no calendar, no images, no voice
  (text only), no actions on your computer. She talks, she remembers, she
  drafts. That's it.
One human, one thread of conversation.
Her intelligence is that of the bundled local model (24 billion
  parameters): less deep than a big cloud model.
Her memory is the facts she keeps — not the word-for-word of your old
  conversations.
What you need
A Windows PC with a graphics card with at least 12 GB of video memory
  (e.g. RTX 3060 12 GB, 4070) and 32 GB of RAM or more.
Python 3 (to run karine.py).
About 11 GB of disk space.
The default downloaded model (Dolphin Venice 24B IQ3_M, ~10 GB) is the one
  tested with Karine and it fits in a 12 GB card. If you have a bigger card,
  the Q4_K_M variant of the same model (see the comment in telechargez.ps1)
  gives a bit more finesse.
Installation
Run telechargez.ps1 (right-click → Run with PowerShell). It fetches the
   engine (KoboldCpp) and the model (Dolphin Venice 24B) from the official
   sources and verifies the model's fingerprint. Windows may show a
   SmartScreen warning for an unsigned file: that's known, the engine comes
   from the official repository named in the script — check the address
   before continuing.
Double-click LANCER-KARINE.bat. The engine starts by itself, your
   browser opens on Karine, and she speaks first.
Tell her your name. Give her hers if "Karine" doesn't suit you: she is
   YOUR companion, her name belongs to you (it can be changed in
   ame/system-prompt.txt).
To close Karine: close the page in your browser, then the small program
window (the one called "Karine"). If you prefer the old way, plain
python karine.py launches her in the console.
How it works
ame/system-prompt.txt — her soul: who she is, her rules. Plain text,
  editable.
ame/commis.txt — the instructions for her memory clerk.
memoire/MEMORY.md — what she knows about you. Read it, correct it by hand
  if you want: it's yours.
memoire/JOURNAL.md — every addition, replacement and removal, with the
  old texts. Nothing is lost: everything can be undone by hand from here.
memoire/EN-ATTENTE.md — sensitive changes waiting for your yes. In the
  window, they appear with Yes / No buttons; in the console, she presents
  them to you at the next launch, one by one.
To teach her well (important)
Give her one important piece of information at a time. If you give her a
lot in a single message — your schedule, your family, your health, your
address all at once — part of it can slip past her and never enter her
memory. It's like with a person: what is said in passing, in the middle of
three other subjects, can get lost.
One important fact = one message for that fact, said clearly.
If you're not sure she kept it, ask her to recite what she knows. Whatever
  is missing, tell her again, on its own — she'll take it.
Her memory gets better with time: the more simply your facts are said, the
  more faithful her file is.
The program window
When you launch Karine with the .bat, a small window stays open next to
your browser: that's the program itself, it's normal. Two things to know:
Don't close it while you're talking to her: closing it closes Karine.
If she seems frozen after you clicked inside it, press Enter:
  Windows pauses these windows when you select text, it's a classic trap,
  she hasn't crashed.
If you want to tinker
Everything is open, that's what it's for:
Her soul (ame/system-prompt.txt): her name, her character, her
  rules — changeable in plain text, in two minutes.
Her memory rules (ame/commis.txt): what a fact is, what counts as
  "sensitive" — adjustable.
Her memory (memoire/): read it, correct it by hand, they're your
  files.
Her brain: any GGUF model in KoboldCpp, she plugs into it.
Her code: a single Python file (karine.py), standard library only —
  readable, modifiable. The chat window is in there (colors, layout).
There is no plugin system yet: modifying = editing the files directly.
  There's the solid base — now do what you need for yourself.
The rules she follows
Nothing starts without your explicit go.
She says "I don't know" instead of making things up.
One fact per note, never a full rewrite of the memory.
Health, family, money, address: replacement or removal only with your
  confirmation.
When in doubt, add — never delete.
Pinned versions
See VERSIONS.md. Engine and model are NOT included in this package: the
downloader fetches them from the official sources (see LICENCES.md).
