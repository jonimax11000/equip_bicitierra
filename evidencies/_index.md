# Gràfics per a la defensa (ordre de presentació)

Els ~12 gràfics clau, en l'ordre del discurs. La resta de fitxers `s*_*.png` són proves de suport de cada setmana (útils si es pregunta per un detall).

| # | Fil de la defensa | Gràfic | Què mostra |
|---|---|---|---|
| 1 | Problema i dades | `s1_ruptures_estoc.png` | L'estoc limita les vendes (censura): venda ≠ demanda |
| 2 | Problema i dades | `s1_estacionalitat_producte.png` | Estacionalitat per línia de producte (pic d'estiu) |
| 3 | Dades (no fer trampes) | `s2_grafic12_fuga_dades_stockout.png` | Usar variables post-mes empitjora i invalida el model (fuga de dades) |
| 4 | Referències | `s2_grafic10_gran_comparativa_referencies.png` | 2025 real contra les tres baselines |
| 5 | Comparació de models | `s3_grafic1_comparativa_models.png` | Models contra referències en Test 20%: `Ridge(alpha=200)` [S5] MAE 9,71 |
| 6 | Comparació de models | `s3_grafic2_corba_overfitting_arbre.png` | Sobreajust d'arbres; per què guanyen els lineals regularitzats |
| 7 | Explicabilitat | `s5_grafic5_shap_importancia_global.png` | `stock_units` i els retards (`lag_1`, `lag_12`) són les variables clau |
| 8 | Prova final | `s5_grafic1_comparativa_temporal_train_val_test.png` | Rendiment en Train 80%, Test 20% i Prova 2026 (WAPE 12,08%) |
| 9 | Prova final | `s5_grafic2_test_2026_vs_referencies.png` | `Ridge(alpha=200)` [S5] bat les referències en Prova 2026 (-32,2% vs `lag_12`) |
| 10 | Límits | `s5_grafic4_calibracio_test_2026.png` | Infrapredicció residual en 2026 (biaix +11,45, campanya `spring`) |
| 11 | Segments | `s4_grafic2_pca_clusters_2d.png` | Els 4 segments de clients (K-Means, k=4) |
| 12 | Segments | `s4_grafic5_pareto_facturacio.png` | VIPs: 31,9% de clients, 66,4% de la facturació |
| 13 | Decisions | `s5_grafic8_previsio_juliol_2026_estoc.png` | Previsió de juliol reentrenada 2022–2026 i tensió d'estoc (2.467 bicis) |

## Proves de suport per setmana

- **S1:** `s1_*` (3 gràfics d'EDA).
- **S2:** `s2_grafic1…12`, `s2_scatter_prova1…8` (evolució de les baselines), heatmaps i regplots de diagnòstic.
- **S3:** `s3_grafic3…13` (alpha, subconjunts, segmentats, importància, límit d'estoc, heatmaps, 187 experiments, bootstrap).
- **S4:** `s4_grafic1, 3, 4, 6, 7, 8` (colze i silueta, RFM, boxplots, silueta individual, canal i taller, DBSCAN).
- **S5:** `s5_grafic3, 6, 7` (sèrie contínua, SHAP individual, LIME).
