import requests
import time

articles_vus = []

MARQUES = {
    "nike tech fleece": {
        "webhook": "https://discord.com/api/webhooks/1497401426404573455/bMnreeg_JFegUMV8NZzOH-mmNk5LoT2ocXuvbBBeKKPg8vyJq6ZfuHA95X_kTjT2LPcj",
        "mots_requis": ["nike", "tech fleece"],
        "couleur": 3066993
    },
    "ralph lauren": {
        "webhook": "https://discord.com/api/webhooks/1497401663156256811/UhRJG3lqchzi_PlSRREqq6zkteVosIM-8_Fk2Hgz5fqILJAE-tKALMiS3cALHrveIsBL",
        "mots_requis": ["ralph lauren", "ralph"],
        "couleur": 15158332
    },
    "under armour": {
        "webhook": "https://discord.com/api/webhooks/1497401767149834250/GPybEPJbxKxw7OamTkzDmLGP5-76nvngWCJx-AU9GK8j-2UvElA1kWjE96SbAMez3uyC",
        "mots_requis": ["under armour"],
        "couleur": 3447003
    },
    "ami paris": {
        "webhook": "https://discord.com/api/webhooks/1497401909844250674/vTP7Y2iyWs1okY9u-SfPMJBDTfYSTKUmZzAfFFHmNe_h7RSjx_WHMetkD4yi3V5flc3j",
        "mots_requis": ["ami paris", "ami de coeur"],
        "couleur": 10181046
    },
    "comme des garcons": {
        "webhook": "https://discord.com/api/webhooks/1497402084809511064/6T1_5CM_SRXZNMr4nc88H-ePHvBOsTLVm9A9Ye0340y-M_N3h02611oh0m8VXiwDKHE4",
        "mots_requis": ["comme des garcons", "cdg", "play"],
        "couleur": 1
    }
}

PRIX_MIN = 5
PRIX_MAX = 35

TAILLES_OK = ["s", "m", "l", "small", "medium", "large"]

MOTS_EXCLUS = [
    "livre", "book", "chaussure", "sneaker", "basket", "sac", "bag",
    "casquette", "cap", "lunette", "montre", "watch", "parfum",
    "poster", "vinyle", "cd", "dvd", "jeu", "game", "figurine"
]

def get_session():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "fr-FR,fr;q=0.9",
        "Referer": "https://www.vinted.fr/",
    })
    try:
        session.get("https://www.vinted.fr", timeout=10)
    except:
        pass
    return session

def envoyer_discord(webhook_url, titre, prix, lien, marque, taille, couleur, image_url):
    embed = {
        "title": "🔥 NOUVEAU SUR VINTED !",
        "color": couleur,
        "fields": [
            {"name": "🏷️ Article", "value": titre, "inline": False},
            {"name": "🔍 Marque", "value": marque.upper(), "inline": True},
            {"name": "📏 Taille", "value": taille, "inline": True},
            {"name": "💶 Prix", "value": str(prix) + " €", "inline": True},
            {"name": "🔗 Lien", "value": lien, "inline": False}
        ]
    }
    if image_url:
        embed["image"] = {"url": image_url}
    try:
        requests.post(webhook_url, json={"embeds": [embed]})
    except:
        pass

def est_valide(article, mots_requis):
    titre = article.get("title", "").lower()
    description = article.get("description", "").lower()
    texte = titre + " " + description

    # Exclure les mots indesirables
    for mot in MOTS_EXCLUS:
        if mot in titre:
            return False, ""

    # Verifier que la marque est bien presente dans le titre
    marque_trouvee = False
    for mot in mots_requis:
        if mot in texte:
            marque_trouvee = True
            break
    if not marque_trouvee:
        return False, ""

    # Verifier la taille
    taille_brute = article.get("size_title", "").lower()
    taille_ok = False
    for taille in TAILLES_OK:
        if taille == taille_brute or taille in taille_brute:
            taille_ok = True
            break

    if not taille_ok:
        return False, ""

    return True, taille_brute.upper()

def get_image(article):
    try:
        photos = article.get("photos", [])
        if photos:
            return photos[0].get("full_size_url", "")
    except:
        pass
    return ""

def chercher_vinted(session, mot_cle):
    try:
        url = "https://www.vinted.fr/api/v2/catalog/items"
        params = {
            "search_text": mot_cle,
            "price_from": PRIX_MIN,
            "price_to": PRIX_MAX,
            "order": "newest_first",
            "per_page": 20,
            "gender_ids[]": 1
        }
        response = session.get(url, params=params, timeout=15)
        if response.status_code == 200:
            return response.json().get("items", [])
        return None
    except:
        return None

print("=============================")
print("   BOT VINTED + DISCORD !")
print("=============================")
print("Prix: " + str(PRIX_MIN) + "€ - " + str(PRIX_MAX) + "€")
print("Tailles: S, M et L homme")
print("Filtres stricts: ACTIVES")
print("=============================")
print("")

session = get_session()

while True:
    for marque, config in MARQUES.items():
        print("Recherche: " + marque + "...")
        articles = chercher_vinted(session, marque)

        if articles is None:
            session = get_session()
            time.sleep(10)
            continue

        for article in articles:
            if article["id"] not in articles_vus:
                articles_vus.append(article["id"])

                valide, taille = est_valide(article, config["mots_requis"])
                if not valide:
                    continue

                prix = article["price"]["amount"]
                lien = "https://www.vinted.fr" + article["path"]
                titre = article["title"]
                image_url = get_image(article)

                print("NOUVEAU: " + titre + " - Taille " + taille + " - " + str(prix) + "€")
                envoyer_discord(config["webhook"], titre, prix, lien, marque, taille, config["couleur"], image_url)

        time.sleep(3)

    print("Attente 60 secondes...")
    time.sleep(60)
