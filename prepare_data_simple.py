import os
import random
import shutil
from pathlib import Path

random.seed(42)  # même mélange à chaque lancement

# Base du projet : dossier contenant ce script (évite les problèmes de chemin courant)
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"

# Modifiez ici le dossier racine ou directement le chemin de train
OUTPUT_DIR = BASE_DIR / "data"
TRAIN_DIR = OUTPUT_DIR / "train"   # <-- changez ce chemin si besoin (ex. BASE_DIR / "autre_dossier" / "train")
VAL_DIR = OUTPUT_DIR / "val"
TEST_DIR = OUTPUT_DIR / "test"

if not RAW_DIR.exists() or not RAW_DIR.is_dir():
    raise FileNotFoundError(
        f"Le dossier source '{RAW_DIR}' est introuvable. "
        "Créez 'raw/<classe>/' et placez-y vos images."
    )

# On repart de zéro si les dossiers de sortie existent déjà
for dossier in (TRAIN_DIR, VAL_DIR, TEST_DIR):
    if dossier.exists():
        shutil.rmtree(dossier)

# Pour chaque classe (facture, cv, ...)
for classe in sorted(os.listdir(RAW_DIR)):
    dossier_classe = RAW_DIR / classe
    if not dossier_classe.is_dir():
        continue  # on ignore les fichiers qui ne sont pas des dossiers

    # 1. Lister les images de la classe
    images = [
        f
        for f in os.listdir(dossier_classe)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    # 2. Les mélanger
    random.shuffle(images)

    # 3. Calculer les tailles : 70 % / 15 % / reste
    n = len(images)
    n_train = int(n * 0.70)
    n_val = int(n * 0.15)

    # 4. Couper la liste en 3 et associer chaque groupe à son dossier cible
    groupes = {
        "train": (images[:n_train], TRAIN_DIR),
        "val": (images[n_train : n_train + n_val], VAL_DIR),
        "test": (images[n_train + n_val :], TEST_DIR),
    }

    # 5. Copier les images dans <dossier_groupe>/<classe>/
    for nom_groupe, (liste, racine_groupe) in groupes.items():
        destination = racine_groupe / classe
        destination.mkdir(parents=True, exist_ok=True)
        for image in liste:
            shutil.copy(dossier_classe / image, destination / image)

    print(
        f"{classe} : train = {len(groupes['train'][0])}"
        f" | validation = {len(groupes['val'][0])}"
        f" | test = {len(groupes['test'][0])}"
    )

print(f"\nTerminé ! Données générées dans : {TRAIN_DIR}")
