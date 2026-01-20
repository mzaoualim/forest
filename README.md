# Forest / scieries — Wood supply & inventory risk (MVP Streamlit)

**Objectif** : démontrer un tableau de bord "jours de couverture" + scoring de risque approvisionnement,
avec un mode *what‑if* (livraisons / demande / risque saisonnier).

## Lancer
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Données
- Par défaut : données synthétiques (sécuritaires)
- Option : importer un CSV anonymisé

## Points forts (profil hybride)
- Gestion du risque (approvisionnement / saisonnalité)
- Fiabilisation des données (contrôles)
- Scoring explicable + actions priorisées
