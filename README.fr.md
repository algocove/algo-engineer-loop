[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · [Français](README.fr.md)

# Algorithm Engineer Loop

**Votre assistant généraliste en ingénierie algorithmique : du besoin concret à une solution vérifiable.**

## Présentation

Un Skill et des outils pour aider un agent IA à préciser le besoin, examiner le code existant, diagnostiquer les données, organiser les expériences et vérifier les résultats. Ce n’est ni un chatbot autonome ni une plateforme complète d’entraînement. Le projet fournit 21 définitions de tâches et des outils exécutables d’analyse et de contrôle. Les entraîneurs, moteurs de synthèse et adaptateurs de déploiement sont à connecter depuis votre projet.

## Familles de tâches

| Domaine | Tâches |
|---|---|
| Vision | Détection, classification, segmentation, suivi, pose, OCR |
| Valeurs et signaux | Régression de barres de santé, régression, prévision, événements temporels |
| Recherche et décision | Recherche, anomalies, recommandation et classement |
| Langage et audio | NLP, RAG, événements audio, transcription |
| Intégration | Multimodalité, compression, synthèse, déploiement |

Définir 21 tâches ne signifie pas fournir 21 entraîneurs opérationnels.

## Recherche contrôlée

Inspirée d’autoresearch, de Google Research RRSI et d’AI Scientist. On fige l’évaluateur, les données et le budget, puis on réduit progressivement le nombre de modifications autorisées. La sélection compare des répétitions appariées, leur variabilité, les régressions par groupe et le coût. Les décisions keep/discard et une revue externe liée au candidat sont conservées.

`research_gate.py` contrôle les preuves. Il ne lance ni entraînement ni critique LLM, ne gère pas les délais des processus et ne restaure pas automatiquement le code. Le seuil de bruit est heuristique, sans garantie de significativité statistique.

## Couverture intégrale

Le nombre d’exemples réels uniques de développement double à chaque phase d’élargissement jusqu’à couvrir tout le périmètre déclaré. Les copies synthétiques et augmentées ne gonflent pas ce nombre. Les cas non résolus restent en attente. Retenir un candidat n’est pas valider la livraison : revue complète, test figé et contrôles de qualité, de performance et de déploiement restent nécessaires.

## Démarrage rapide

```bash
git clone https://github.com/comfortableasd/algo-engineer-loop.git
cd algo-engineer-loop
python -m unittest discover -s tests -v
python scripts/demo_optimization.py --output-dir work/optimization-demo
python scripts/demo_research.py --output-dir work/research-demo
```

Les démonstrations utilisent des données construites, pas des mesures sur un modèle réel. Elles refusent d’écraser leur dossier ; utilisez un nouveau chemin pour les relancer. Demandez à l’agent de lire SKILL.md, puis indiquez le besoin, les données, le code existant et les contraintes. Pour installer le Skill, copiez tout le dépôt. Les outils de base n’exigent ni GPU ni clé API.

## Outils disponibles

Couverture complète, sélection équilibrée par groupe, comparaison à facteur unique, écarts réel/synthétique, seuils de rejet, validation multiobjectif, régressions par groupe, sélection d’expériences et état de progression. Des fichiers et des empreintes valides ne prouvent pas l’exactitude des annotations.

[SKILL.md](SKILL.md) · [Research](docs/research-foundations.md) · [Contracts](contracts/research.md) · [Tasks](workflows/task-catalog.md)

![Illustrative analysis; constructed fixtures](assets/optimization-reports.png)

Les manuels détaillés mêlent anglais et chinois ; le README anglais fait référence pour la présentation. Aucune licence n’a encore été choisie. Un dépôt public ne constitue pas, à lui seul, une licence open source. Ne commitez pas de secrets, de données privées ou de poids.
