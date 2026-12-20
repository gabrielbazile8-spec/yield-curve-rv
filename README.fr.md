# Courbe des taux de la zone euro et écarts de taux entre États

*[English version](README.md)*

Un petit projet Python testé, en deux parties :
1. **Des outils pour les obligations** : prix, rendement, duration, convexité, DV01 et ratio de couverture. Chaque formule est vérifiée par dérivation numérique (8 tests).
2. **Une analyse de marché sur les données officielles de la BCE** : la forme de la courbe des taux, sa pente depuis 2004, les écarts de taux à 10 ans avec l'Allemagne depuis 1999, et une stratégie sur la pente de la courbe.

## 1. La courbe s'est relevée, mais sa pente reste faible
![Courbe et pente](figures/fr/curve_and_slope.png)

| Taux zéro-coupon AAA | 17/12/2024 | 17/12/2025 | **17/12/2026** |
|---|---|---|---|
| 3 mois | 2,50 % | 1,94 % | **2,80 %** |
| 2 ans | 1,99 % | 2,10 % | **2,97 %** |
| 10 ans | 2,31 % | 2,95 % | **3,21 %** |
| 30 ans | 2,37 % | 3,46 % | **3,60 %** |

- En un an, les taux courts ont monté d'environ 0,9 point. C'est cohérent avec la remontée du taux de dépôt de la BCE de 2,00 % à 2,50 % en 2026, puis à 2,75 % à compter du 23 décembre 2026 (voir mon [projet sur la BCE](../ecb-policy-tracker/README.fr.md)).
- **L'écart entre le 10 ans et le 2 ans n'est que de +24 pb**, plus bas que 83,5 % des jours depuis septembre 2004. La courbe a été inversée (taux courts au-dessus des taux longs) 7,9 % des jours : presque tous entre fin 2022 et septembre 2024, plus quelques jours en juin 2008.

## 2. La France emprunte désormais plus cher que l'Italie
![Écarts de taux](figures/fr/spreads.png)
![France moins Italie](figures/fr/fr_minus_it.png)

| Écart de taux à 10 ans avec l'Allemagne (nov. 2026) | pb | Score z sur 5 ans |
|---|---|---|
| France (OAT) | **152** | **+4,4** |
| Italie (BTP) | 120 | −0,5 |
| Espagne (Bonos) | 59 | −0,9 |
| France − Italie | **+31** | +1,8 |

- **L'écart OAT-Bund (152 pb) est le 2e plus élevé depuis la création de l'euro en 1999.** Seul novembre 2011 a fait plus (154 pb), au plus fort de la crise des dettes de la zone euro. (Avant l'euro, il a été plus haut encore : 191 pb en janvier 1990.)
- En 2011-2012, l'Italie payait jusqu'à 372 pb de plus que la France. La France a payé plus que l'Italie pour la première fois de décembre 2025 à février 2026 (de 1 à 4 pb) : une première depuis le début des données, en 1991 pour l'Italie. C'est de nouveau le cas **chaque mois depuis août 2026**, avec un écart de **31 pb** en novembre.
- Les écarts de l'Italie et de l'Espagne sont *sous* leur moyenne des 5 dernières années. Le mouvement est donc **propre à la France** et ne traduit pas une tension sur toute la zone euro. Cette analyse mesure le phénomène, elle n'en identifie pas la cause.

Le **score z** indique de combien d'écarts-types la valeur actuelle s'éloigne de sa moyenne des 5 dernières années. +4,4, c'est exceptionnel.

## 3. Un pari sur la pente, neutre au niveau des taux
On parie sur la **pente** de la courbe, pas sur le niveau des taux : on achète des obligations à 2 ans et on vend des obligations à 10 ans. Les montants sont choisis pour que les deux positions aient la même sensibilité aux taux (même DV01).

- Vente de 10 M€ à 10 ans et achat de **44,1 M€** à 2 ans (ratio 4,41). Chaque position gagne ou perd environ 8 400 € par point de base.

| Scénario | Gain ou perte |
|---|---|
| Hausse de tous les taux de 50 pb | −7 471 € |
| Baisse de tous les taux de 50 pb | −7 836 € |
| Pentification par le bas (2 ans −30, 10 ans −10) | +169 432 € |
| Pentification par le haut (2 ans +10, 10 ans +30) | +165 067 € |
| Aplatissement par le bas (2 ans −10, 10 ans −30) | −172 533 € |

Ce pari est presque insensible aux mouvements d'ensemble de la courbe : 20 pb de changement de pente comptent 20 fois plus que 50 pb de déplacement général. Mais il **perd dans les deux scénarios de déplacement général** : vendre du 10 ans, c'est être vendeur de **convexité**, ce qui coûte sur les grands mouvements dans les deux sens. La neutralité ne vaut que pour les petits mouvements.

## Données
- **Courbe AAA** : BCE, jeu de données YC. Taux zéro-coupon estimés par le modèle de Svensson sur les emprunts d'État notés AAA de la zone euro (quotidien, depuis septembre 2004).
- **Taux à 10 ans par pays** : BCE, jeu de données IRS. Taux d'intérêt à long terme utilisés pour les critères de convergence (mensuel).
- Les données brutes sont gardées dans `data/` pour que les résultats restent reproductibles.

## Limites
- Les taux à 10 ans sont des moyennes mensuelles, qui lissent les pics à l'intérieur du mois.
- La courbe AAA est issue d'un modèle, pas d'obligations réellement échangées. En pratique, on passerait par des titres précis ou des contrats à terme, et il faudrait tenir compte du portage.
- Les scores z supposent que les 5 dernières années sont représentatives. Or les écarts de taux changent de régime (2011-2012, 2022) : ces scores décrivent, ils ne donnent pas une probabilité.

## Reproduire les résultats
```bash
uv sync
uv run pytest -q                    # 8 tests
uv run python analysis.py --lang fr # graphiques en français dans figures/fr/
```

