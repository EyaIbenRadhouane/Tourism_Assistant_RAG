# Tourism Assistant RAG

## 1. Présentation du projet

**Tourism Assistant RAG** est une application intelligente de questions-réponses dédiée au tourisme en Tunisie.

Elle repose sur une architecture **Retrieval-Augmented Generation (RAG)** qui combine la recherche sémantique dans un corpus documentaire et un modèle de langage (LLM) afin de produire des réponses pertinentes, contextualisées et accompagnées de références aux sources documentaires.

L'objectif est de permettre aux utilisateurs d'interroger des documents spécialisés sur le tourisme tunisien en langage naturel.

## 2. Objectifs

- Développer un système de questions-réponses basé sur une architecture RAG.
- Constituer un corpus documentaire consacré au tourisme en Tunisie.
- Extraire et préparer automatiquement le contenu des documents PDF.
- Transformer les textes en représentations vectorielles (embeddings).
- Mettre en place une base de données vectorielle pour la recherche sémantique.
- Récupérer les passages les plus pertinents selon la question de l'utilisateur.
- Générer des réponses contextualisées à l'aide d'un LLM.
- Fournir des références aux documents et aux pages utilisées.
- Limiter les réponses aux informations disponibles dans le corpus documentaire.

## 3. Corpus documentaire

Le corpus documentaire porte sur le tourisme en Tunisie. Il est constitué de quatre documents PDF provenant de sources institutionnelles et documentaires.

| Document | Source |
|---|---|
| `document_01_banque_mondiale.pdf` | Banque mondiale |
| `document_02_giz.pdf` | GIZ |
| `document_03_bct.pdf` | Banque Centrale de Tunisie |
| `document_04_ontt.pdf` | Office National du Tourisme Tunisien |

Les documents sont stockés dans le dossier `data/raw/`.

Le système conserve les informations relatives à chaque document, notamment son nom et le numéro de page d'origine, afin de faciliter la traçabilité des réponses générées.

## 4. Architecture du système RAG

Le système suit une architecture RAG composée de deux grandes phases :

**Phase 1 — Indexation documentaire :**
1. Loading
2. Parsing & Preprocessing
3. Chunking & Metadata
4. Embeddings
5. Indexing & Storage

**Phase 2 — Recherche et génération :**
1. Retrieval
2. Context Augmentation
3. Answer Generation

Cette architecture permet au modèle de langage de s'appuyer sur les informations récupérées depuis le corpus plutôt que de générer des réponses uniquement à partir de ses connaissances générales.

## 5. Pipeline RAG

### 5.1 Loading — Chargement des documents

Cette première étape consiste à charger les documents PDF constituant le corpus documentaire de l'application.

**Technologies utilisées :**
- Python
- PyMuPDF

**Fonctionnalités implémentées :**
- Détection des fichiers PDF dans le dossier `data/raw/`.
- Ouverture des documents avec PyMuPDF.
- Vérification de l'accessibilité des fichiers.
- Affichage du nom et du nombre de pages de chaque document.

**Fichier associé :** `01_loading.py`

### 5.2 Parsing & Preprocessing — Extraction et nettoyage du texte

Cette étape permet d'extraire le contenu textuel des documents PDF et de préparer les données pour les prochaines étapes du pipeline RAG.

**Technologies utilisées :**
- Python
- PyMuPDF
- JSON
- Regex (`re`)

**Fonctionnalités implémentées :**
- Extraction du texte page par page.
- Nettoyage des espaces et des retours à la ligne multiples.
- Conservation du nom du document source.
- Conservation du numéro de page d'origine.
- Ignorance des pages ne contenant pas de texte exploitable.
- Enregistrement des résultats dans un fichier JSON.

**Fichier associé :** `02_parsing_preprocessing.py`

**Fichier généré :** `data/processed/documents.json`

### 5.3 Chunking & Metadata — Découpage et métadonnées

Cette étape consiste à diviser le texte extrait des documents PDF en petits morceaux appelés *chunks*. Chaque chunk conserve les informations permettant de retrouver son document d'origine.

**Technologies utilisées :**
- Python
- JSON
- pathlib

**Paramètres de découpage :**
- Taille d'un chunk : 800 caractères.
- Overlap : 150 caractères.

**Fonctionnalités implémentées :**
- Découpage du texte page par page.
- Création d'un identifiant unique pour chaque chunk.
- Conservation du nom du document source.
- Conservation du numéro de page d'origine.
- Enregistrement des chunks dans un fichier JSON.

**Fichier associé :** `03_chunking_metadata.py`

**Fichier généré :** `data/processed/chunks.json`

### 5.4 Embeddings — Représentation vectorielle

Cette étape transforme chaque chunk textuel en un vecteur numérique afin de permettre la recherche sémantique dans le corpus documentaire.

**Technologies utilisées :**
- Python
- Sentence Transformers
- NumPy

**Modèle utilisé :**
- `paraphrase-multilingual-MiniLM-L12-v2`
- Dimension des vecteurs : 384
- Prise en charge du français et de l'anglais.

**Fonctionnalités implémentées :**
- Chargement des chunks depuis `chunks.json`.
- Génération d'un embedding pour chaque chunk.
- Traitement par lots (*batch processing*).
- Normalisation des vecteurs.
- Enregistrement des embeddings au format NumPy.

**Fichier associé :** `04_embeddings.py`

**Fichier généré :** `data/processed/embeddings.npy`

### 5.5 Indexing & Storage — Indexation et stockage vectoriel

Cette étape consiste à enregistrer les embeddings, les textes des chunks et leurs métadonnées dans une base de données vectorielle.

**Technologies utilisées :**
- Python
- ChromaDB
- NumPy

**Fonctionnalités implémentées :**
- Chargement des chunks depuis `chunks.json`.
- Chargement des embeddings depuis `embeddings.npy`.
- Vérification de la correspondance entre les chunks et les embeddings.
- Création d'une collection ChromaDB.
- Association de chaque vecteur à son texte.
- Conservation des métadonnées : identifiant, source et numéro de page.
- Indexation par lots de 100 éléments.
- Stockage persistant sur disque.
- Utilisation de `upsert()` pour éviter les doublons lors d'une réindexation.

**Fichier associé :** `05_indexing_storage.py`

**Dossier de stockage :** `data/chroma_db/`

### 5.6 Retrieval — Recherche sémantique Top-k

Cette étape permet de rechercher les chunks les plus pertinents par rapport à une question utilisateur.

**Technologies utilisées :**
- Python
- ChromaDB
- Sentence Transformers

**Paramètres :**
- Modèle : `paraphrase-multilingual-MiniLM-L12-v2`
- Nombre de résultats : Top-5.
- Mesure de similarité : distance cosinus.

**Fonctionnalités implémentées :**
- Transformation de la question en embedding.
- Recherche dans la collection ChromaDB.
- Récupération des cinq chunks les plus proches.
- Affichage du texte, de la source, du numéro de page et de la distance.

**Fichier associé :** `retrieval.py`

### 5.7 Context Augmentation — Construction du contexte

Cette étape consiste à construire un contexte documentaire à partir des chunks récupérés par le module Retrieval.

**Technologies utilisées :**
- Python
- ChromaDB
- Sentence Transformers

**Fonctionnalités implémentées :**
- Récupération des passages pertinents.
- Regroupement des textes dans un contexte unique.
- Conservation des sources et des numéros de pages.
- Construction d'un prompt contenant la question et le contexte.
- Instructions pour limiter les réponses aux informations documentaires disponibles.
- Préparation des références pour la génération des réponses.

**Fichier associé :** `07_context_augmentation.py`

### 5.8 Answer Generation — Génération des réponses

Cette étape utilise un modèle de langage (LLM) via l'API Groq pour générer des réponses à partir du contexte documentaire construit par le pipeline RAG.

**Technologies utilisées :**
- Python
- Groq API
- Groq Python SDK
- python-dotenv

**Modèle utilisé :**
- `openai/gpt-oss-120b`

**Fonctionnalités implémentées :**
- Chargement sécurisé de la clé API depuis le fichier `.env`.
- Récupération des passages pertinents depuis ChromaDB.
- Construction du contexte documentaire.
- Transmission de la question et du contexte au LLM.
- Génération de réponses en français.
- Citation des sources et des numéros de pages.
- Signalement des informations insuffisantes dans le corpus.
- Limitation des réponses aux informations fournies dans le contexte documentaire.

**Fichier associé :** `08_answer_generation.py`

**Test effectué :**

Question : « Quelles sont les destinations touristiques en Tunisie ? »

**Résultat :** génération réussie d'une réponse structurée en français, avec références au document de la Banque mondiale et aux numéros de pages correspondants.

## 6. Interface Streamlit

*Section à compléter après l'implémentation de l'interface.*

Les fonctionnalités prévues comprennent :
- Interface interactive pour poser des questions.
- Affichage des réponses générées.
- Affichage des sources documentaires.
- Visualisation des chunks récupérés pour le diagnostic du système.
- Historique des conversations.
- Gestion des questions dont les réponses ne sont pas disponibles dans le corpus.

## 7. Installation

### 7.1 Prérequis

- Python 3.10 ou version compatible avec les dépendances du projet.
- pip.
- Git.

### 7.2 Cloner le dépôt

```bash
git clone https://github.com/EyaIbenRadhouane/Tourism_Assistant_RAG.git
cd Tourism_Assistant_RAG
```

### 7.3 Créer un environnement virtuel

```bash
python -m venv .venv
```

### 7.4 Activer l'environnement virtuel

**Windows PowerShell :**

```powershell
.venv\Scripts\Activate.ps1
```

### 7.5 Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

### 7.6 Configurer la clé API Groq

Créer un fichier `.env` à la racine du projet :

```env
GROQ_API_KEY=votre_cle_api
```

La clé API doit rester privée et ne doit jamais être publiée sur GitHub.

## 8. Exécution du projet

### 8.1 Exécuter le pipeline documentaire

Les scripts peuvent être exécutés dans l'ordre suivant :

```bash
python 01_loading.py
python 02_parsing_preprocessing.py
python 03_chunking_metadata.py
python 04_embeddings.py
python 05_indexing_storage.py
```

### 8.2 Tester la recherche sémantique

```bash
python retrieval.py
```

### 8.3 Tester la construction du contexte

```bash
python 07_context_augmentation.py
```

### 8.4 Tester la génération des réponses

```bash
python 08_answer_generation.py
```

### 8.5 Lancer l'interface Streamlit

*Cette commande sera ajoutée après la création du fichier de l'interface.*

```bash
streamlit run app.py
```

## 9. Technologies utilisées

| Domaine | Technologies |
|---|---|
| Langage | Python |
| Extraction PDF | PyMuPDF |
| Prétraitement | Regex, JSON |
| Découpage du texte | Python |
| Embeddings | Sentence Transformers |
| Modèle d'embeddings | paraphrase-multilingual-MiniLM-L12-v2 |
| Calcul vectoriel | NumPy |
| Base vectorielle | ChromaDB |
| Recherche sémantique | ChromaDB |
| Génération LLM | Groq API |
| Modèle de génération | openai/gpt-oss-120b |
| Variables d'environnement | python-dotenv |
| Interface prévue | Streamlit |
| Gestion de versions | Git, GitHub |

## 10. Auteur

**Eya Iben Radhouane**

Élève ingénieure en 5ᵉ année — Intelligence Artificielle & Data Science.

École Polytechnique de Sousse.