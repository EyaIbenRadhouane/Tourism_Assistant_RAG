# Tourism Assistant RAG

## 1. Présentation du projet

## 2. Objectifs

## 3. Corpus documentaire

## 4. Architecture du système RAG

## 5. Pipeline RAG

### 5.1 Loading — Chargement des documents

Cette première étape consiste à charger les documents PDF constituant le corpus documentaire de notre application Tourism Assistant RAG.

Technologie utilisée :

Python

PyMuPDF

Fonctionnalités implémentées :

Détection des fichiers PDF dans le dossier data/raw/.

Ouverture des documents avec PyMuPDF.

Vérification de l'accessibilité des fichiers.

Affichage du nom et du nombre de pages de chaque document.

Fichier associé : 01_loading.py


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

Cette étape consiste à diviser le texte extrait des documents PDF en petits morceaux appelés chunks. Chaque chunk conserve les informations permettant de retrouver son document d'origine.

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
- paraphrase-multilingual-MiniLM-L12-v2
- Dimension des vecteurs : 384
- Prise en charge du français et de l'anglais.

**Fonctionnalités implémentées :**
- Chargement des chunks depuis `chunks.json`.
- Génération d'un embedding pour chaque chunk.
- Traitement par lots (batch processing).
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
- Vérification de la correspondance entre chunks et embeddings.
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
- Modèle : paraphrase-multilingual-MiniLM-L12-v2
- Nombre de résultats : Top-5
- Mesure : distance cosinus.

**Fonctionnalités implémentées :**
- Transformation de la question en embedding.
- Recherche dans la collection ChromaDB.
- Récupération des cinq chunks les plus proches.
- Affichage du texte, de la source, du numéro de page et de la distance.

**Fichier associé :** `06_retrieval.py`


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

### 5.8 Answer Generation

## 6. Interface Streamlit

## 7. Installation

## 8. Exécution du projet

## 9. Technologies utilisées

## 10. Auteur
