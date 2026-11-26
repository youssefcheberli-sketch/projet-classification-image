import random
import shutil
from pathlib import Path

random.seed(42)  # même mélange à chaque lancement

# Base du projet : dossier contenant ce script
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
DATA_DIR = BASE_DIR / "data"

EXTENSIONS_VALIDES = {".jpg", ".jpeg", ".png", ".webp"}

# Si 'raw' n'existe pas, on le crée pour éviter un blocage dès le premier lancement
if not RAW_DIR.exists():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(
        f"Le dossier '{RAW_DIR}' était absent et vient d'être créé.\n"
        "Ajoutez un sous-dossier par classe (ex. : raw/facture/, raw/cv/) "
        "avec vos images, puis relancez ce script."
    )
    raise SystemExit(0)

if not RAW_DIR.is_dir():
    raise NotADirectoryError(f"'{RAW_DIR}' existe mais n'est pas un dossier.")

# Lister les sous-dossiers de classes
dossiers_classes = sorted(
    [p for p in RAW_DIR.iterdir() if p.is_dir()],
    key=lambda p: p.name.lower(),
)

if not dossiers_classes:
    print(
        f"Aucun dossier de classe trouvé dans '{RAW_DIR}'.\n"
        "Créez au moins un sous-dossier par classe (ex. : raw/classe1/) "
        "et placez-y vos images."
    )
    raise SystemExit(0)

# On repart de zéro si le dossier 'data' existe déjà
if DATA_DIR.exists():
    shutil.rmtree(DATA_DIR)

classes_traitees = 0

for dossier_classe in dossiers_classes:
    classe = dossier_classe.name

    # 1. Lister et trier les images valides de la classe
    images = sorted(
        [
            f.name
            for f in dossier_classe.iterdir()
            if f.is_file() and f.suffix.lower() in EXTENSIONS_VALIDES
        ],
        key=str.lower,
    )

    if not images:
        print(f"Attention : aucune image valide trouvée dans '{dossier_classe}', classe ignorée.")
        continue

    # 2. Mélanger de manière reproductible
    random.shuffle(images)

    # 3. Calculer les tailles : 70 % train / 15 % val / 15 % test (reste)
    n = len(images)
    n_train = int(n * 0.70)
    n_val = int(n * 0.15)

    # 4. Découper la liste en 3 groupes
    groupes = {
        "train": images[:n_train],
        "val": images[n_train : n_train + n_val],
        "test": images[n_train + n_val :],
    }

    # 5. Copier les images dans data/<groupe>/<classe>/
    for nom_groupe, liste in groupes.items():
        destination = DATA_DIR / nom_groupe / classe
        destination.mkdir(parents=True, exist_ok=True)
        for image in liste:
            shutil.copy2(dossier_classe / image, destination / image)

    classes_traitees += 1
    print(
        f"{classe} (total={n}) : "
        f"train = {len(groupes['train'])} | "
        f"validation = {len(groupes['val'])} | "
        f"test = {len(groupes['test'])}"
    )

if classes_traitees > 0:
    print(f"\nTerminé ! Données générées dans : {DATA_DIR}")
else:
    print(f"\nAucune image copiée : vérifiez le contenu de '{RAW_DIR}'.")
