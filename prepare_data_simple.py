import os
import random
import shutil

random.seed(42)  # même mélange à chaque lancement

# On repart de zéro si le dossier data existe déjà
if os.path.exists("data"):
    shutil.rmtree("data")

# Pour chaque classe (facture, cv, ...)
for classe in sorted(os.listdir("raw")):
    dossier_classe = os.path.join("raw", classe)
    if not os.path.isdir(dossier_classe):
        continue  # on ignore les fichiers qui ne sont pas des dossiers

    # 1. Lister les images de la classe
    images = [f for f in os.listdir(dossier_classe)
              if f.lower().endswith((".jpg", ".jpeg", ".png"))]

    # 2. Les mélanger
    random.shuffle(images)

    # 3. Calculer les tailles : 70 % / 15 % / reste
    n = len(images)
    n_entrainement = int(n * 0.70)
    n_validation = int(n * 0.15)

    # 4. Couper la liste en 3
    groupes = {
        "entrainement": images[:n_entrainement],
        "val": images[n_entrainement:n_entrainement + n_validation],
        "test": images[n_entrainement + n_validation:],
    }

    # 5. Copier les images dans data/<groupe>/<classe>/
    for nom_groupe, liste in groupes.items():
        destination = os.path.join("data", nom_groupe, classe)
        os.makedirs(destination, exist_ok=True)
        for image in liste:
            shutil.copy(os.path.join(dossier_classe, image), destination)

    print(classe, ": entraînement =", len(groupes["entrainement"]),
          "| validation =", len(groupes["val"]),
          "| test =", len(groupes["test"]))
