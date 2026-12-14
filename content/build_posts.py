"""Builds content/posts.json from the phrase list below. Run: python content/build_posts.py"""
import json, pathlib

# fr, say-it, meaning, example fr, example en, tip, scene
P = [
("Ça marche !", "sah marsh", "Sounds good! / Deal!", "On se retrouve à 19h ? — Ça marche !", "Meet at 7pm? — Sounds good!", "Literally \"that walks\". Use it to agree to any plan.", "giving a thumbs up at a Paris café terrace"),
("Du coup…", "dew koo", "So… / As a result", "Il pleut, du coup on reste ici.", "It's raining, so we're staying here.", "The most-used filler word in spoken French. You'll hear it in every conversation.", "shrugging with a smile under an umbrella on a rainy Paris street"),
("Ça te dit ?", "sah tuh dee", "Are you up for it?", "Un ciné ce soir, ça te dit ?", "A movie tonight, are you up for it?", "A friendly way to suggest a plan without pressure.", "holding two cinema tickets in front of a small Paris cinema"),
("J'arrive !", "zhah-reev", "I'm on my way!", "Deux minutes, j'arrive !", "Two minutes, I'm coming!", "The French say \"I arrive\", not \"I come\". Even if they haven't left yet.", "running with a tote bag across a Paris bridge"),
("N'importe quoi !", "nam-port kwah", "Nonsense! / That's ridiculous!", "Il dit qu'il a vu un loup à Paris. N'importe quoi !", "He says he saw a wolf in Paris. Nonsense!", "Say it with a laugh and it means \"you're being silly\".", "rolling her eyes playfully while reading a newspaper on a bench"),
("Ça roule ?", "sah rool", "How's it going? (casual)", "Salut ! Ça roule ?", "Hi! How's it going?", "Literally \"is it rolling?\". For friends only, not your boss.", "waving hello from a bicycle on a Paris street"),
("Tu m'étonnes !", "tew may-tun", "No kidding! / Tell me about it!", "Il fait trop chaud. — Tu m'étonnes !", "It's too hot. — Tell me about it!", "It sounds like \"you surprise me\" but means the opposite: you fully agree.", "fanning herself on a sunny day by the Seine"),
("Laisse tomber.", "less tom-bay", "Forget it. / Never mind.", "C'est trop compliqué, laisse tomber.", "It's too complicated, forget it.", "Literally \"let it fall\". Casual, so use it with friends.", "waving a hand dismissively at a tangled map of the metro"),
("J'ai la flemme.", "zhay la flem", "I can't be bothered.", "Je devais faire du sport, mais j'ai la flemme.", "I was supposed to work out, but I can't be bothered.", "A very French mood. Everyone says it on Sunday.", "lying on a sofa under a blanket with a cat"),
("C'est pas grave.", "say pah grahv", "It's no big deal.", "Désolé pour le retard ! — C'est pas grave.", "Sorry I'm late! — No big deal.", "The perfect answer when someone apologizes.", "smiling kindly and holding a spilled coffee cup at a café"),
("Bon courage !", "bon koo-rahzh", "Hang in there! / You've got this!", "Tu as un examen demain ? Bon courage !", "You have an exam tomorrow? You've got this!", "Use it when someone faces effort. \"Bonne chance\" is for luck.", "raising a fist in encouragement in a cozy library"),
("À tout à l'heure !", "ah too-tah-lur", "See you later today!", "Je vais déjeuner, à tout à l'heure !", "I'm going to lunch, see you later!", "Only for later the same day. For another day, say \"à bientôt\".", "waving goodbye at the door of a bakery holding a baguette"),
("Je suis crevée.", "zhuh swee kruh-vay", "I'm exhausted.", "Quelle journée… je suis crevée.", "What a day… I'm exhausted.", "Men write \"crevé\", women \"crevée\". It sounds the same.", "yawning in the metro at the end of the day"),
("Ça dépend.", "sah day-pon", "It depends.", "Tu aimes le fromage ? — Ça dépend.", "Do you like cheese? — It depends.", "The classic French answer to almost any question.", "thinking with a finger on her chin in front of a cheese shop"),
("Carrément !", "kah-ray-mon", "Absolutely! / Totally!", "On prend un dessert ? — Carrément !", "Shall we get dessert? — Absolutely!", "A stronger, more fun \"oui\".", "excited in front of a pastry shop window full of éclairs"),
("Quand même !", "kon mem", "Come on! / Still!", "Tu aurais pu m'appeler, quand même !", "You could have called me, come on!", "It adds emotion. The tone tells you if it's praise or protest.", "hands on hips with a mock-offended expression at a train station"),
("T'inquiète.", "tan-kyet", "Don't worry.", "J'ai oublié le pain ! — T'inquiète, j'en ai.", "I forgot the bread! — Don't worry, I have some.", "Short for \"ne t'inquiète pas\". Very common between friends.", "giving a reassuring smile and a calm hand gesture in a kitchen"),
("C'est parti !", "say par-tee", "Here we go!", "Tout le monde est prêt ? C'est parti !", "Everyone ready? Here we go!", "Say it when you start anything: a trip, a meal, a game.", "pointing forward with a suitcase at Gare de Lyon"),
("Ça fait longtemps !", "sah fay lon-ton", "It's been a while!", "Salut Marie ! Ça fait longtemps !", "Hi Marie! It's been a while!", "Great opener when you run into an old friend.", "arms open for a hug in a Paris park"),
("J'en ai marre.", "zhon ay mar", "I'm fed up.", "Encore une grève ? J'en ai marre.", "Another strike? I'm fed up.", "Informal but not rude. You'll hear it a lot.", "arms crossed and pouting on a metro platform"),
("Avec plaisir !", "ah-vek play-zeer", "With pleasure! / Gladly!", "Merci pour ton aide ! — Avec plaisir !", "Thanks for your help! — With pleasure!", "Warmer than \"de rien\" when someone thanks you.", "handing a bouquet of flowers at a flower market"),
("Ça me saoule.", "sah muh sool", "It's getting on my nerves.", "Ce bruit me saoule.", "This noise is getting on my nerves.", "Slang. Fine with friends, not in a job interview.", "covering her ears next to noisy roadworks"),
("On y va ?", "on ee vah", "Shall we go?", "Le film commence bientôt. On y va ?", "The movie starts soon. Shall we go?", "Drop the question mark and it means \"let's go\".", "putting on a coat by an apartment door"),
("Pas mal !", "pah mal", "Not bad! (meaning: pretty good)", "Tu as fait ce gâteau ? Pas mal !", "You made this cake? Pretty good!", "In France, \"not bad\" is a real compliment.", "nodding with approval at a slice of cake"),
("C'est nickel.", "say nee-kel", "It's perfect. / Spotless.", "Merci pour le ménage, c'est nickel !", "Thanks for cleaning, it's spotless!", "Use it for anything done just right.", "making an OK sign in a tidy sunlit apartment"),
("Je te tiens au courant.", "zhuh tuh tyan oh koo-ron", "I'll keep you posted.", "Je ne sais pas encore, je te tiens au courant.", "I don't know yet, I'll keep you posted.", "Useful at work and with friends alike.", "typing a message on her phone at a café table"),
("Ça vaut le coup.", "sah voh luh koo", "It's worth it.", "La vue du haut de Montmartre ? Ça vaut le coup.", "The view from the top of Montmartre? It's worth it.", "Ask \"ça vaut le coup ?\" before queueing for anything.", "admiring the view over Paris rooftops from Montmartre"),
("Bref.", "bref", "Anyway. / Long story short.", "J'ai raté le bus, il pleuvait… bref, je suis en retard.", "I missed the bus, it was raining… anyway, I'm late.", "One word to end a long story.", "telling a story with big hand gestures at a dinner table"),
("L'addition, s'il vous plaît.", "lah-dee-syon seel voo play", "The check, please.", "Excusez-moi ! L'addition, s'il vous plaît.", "Excuse me! The check, please.", "Waiters in France won't bring the bill until you ask.", "raising a hand politely at a bistro table"),
("À la prochaine !", "ah la pro-shen", "Until next time!", "Merci pour ce soir. À la prochaine !", "Thanks for tonight. Until next time!", "A relaxed goodbye when you don't know when you'll meet again.", "blowing a kiss goodbye in front of the Eiffel Tower at sunset"),
]

TAGS = "#learnfrench #frenchlesson #frenchphrases #speakfrench #frenchlanguage #languagelearning #paris #francais #aicharacter"

posts = []
for i, (fr, say, en, exfr, exen, tip, scene) in enumerate(P, 1):
    caption = (
        f"{fr} = {en}\n\n"
        f"Say it: {say}\n\n"
        f"Example: « {exfr} »\n({exen})\n\n"
        f"{tip}\n\n"
        "Save this for your next trip to France, and follow for one real French phrase a day.\n\n"
        "Maëlle is an AI-generated character. Images virtuelles.\n\n"
        f"{TAGS}"
    )
    posts.append({"day": i, "fr": fr, "say": say, "en": en, "example_fr": exfr,
                  "example_en": exen, "tip": tip, "scene": scene, "caption": caption,
                  "alt_text": f"Illustrated AI character Maëlle {scene}. Text: {fr} means {en}"})

out = pathlib.Path(__file__).with_name("posts.json")
out.write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(posts), "posts written to", out)
