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


### 5.3 Chunking & Metadata
### 5.4 Embeddings
### 5.5 Indexing & Storage
### 5.6 Retrieval
### 5.7 Context Augmentation
### 5.8 Answer Generation

## 6. Interface Streamlit

## 7. Installation

## 8. Exécution du projet

## 9. Technologies utilisées

## 10. Auteur
