# Neural Network Regression

**The question:** with only 506 examples, do dropout, L2 and automatic tuning help a small neural network predict house prices?

I trained three PyTorch networks on the Boston Housing data: a plain one, the same one with dropout and L2, and the best of 20 settings tried by Optuna. All three went through the same 5-fold cross-validation, and the scaler was fitted only on the training part of each fold.

## Result

| Network | Error (MSE) | Average miss (MAE) | R² |
|---|---|---|---|
| Plain: 64 and 32 units | **10.44** ± 3.04 | $2,263 | 0.874 |
| Same network with dropout 0.3 and L2 | 13.47 ± 2.47 | $2,519 | 0.837 |
| Tuned with Optuna: 64, 32 and 16 units, dropout 0.2 and L2 | 13.83 ± 5.32 | $2,634 | 0.836 |

**Conclusion:** not here. The plain network had the lowest error, and tuning gave no reliable gain. The search could not have found the plain network, because the lowest dropout it tried was 0.1.

<sub>Averages of the 5 folds; ± is the standard deviation between folds. Prices are from the 1970 census. The plain network is in the [first version of the notebook](https://github.com/takaokensei/ufrn-ele-neural-regression/blob/f387f587133edac49634a92ec8f5cd9a258856b7/notebooks/project_main.ipynb), and the other two are in the [current one](notebooks/project_main.ipynb).</sub>

**Limits:**

- The dataset is small, so the error changes a lot from fold to fold.
- The tuned result is not stable. The seed is the same, but in an [earlier run](https://github.com/takaokensei/ufrn-ele-neural-regression/blob/47575462502214208771c083f76d3f03f847203c/notebooks/project_main.ipynb) the search ended in other settings and the tuned network scored 13.02.
- There is no separate test set. The fold used for the score also decides when training stops.
- The notebook should score the best epoch of each fold, but it scores the last one, because `state_dict().copy()` does not copy the weights.
- One of the 13 columns, `B`, is calculated from the share of Black residents. scikit-learn removed this dataset in version 1.2 because of it, so treat this project as an exercise, not as a way to price homes.

## Run it

I used Python 3.12. The trained model is in the repository, so the app opens without training anything:

```bash
git clone https://github.com/takaokensei/ufrn-ele-neural-regression.git
cd ufrn-ele-neural-regression
pip install -r requirements.txt
streamlit run streamlit_app/app.py
```

To train the last two networks again, open the notebook with `jupyter notebook notebooks/project_main.ipynb` and run all the cells. It takes a few minutes on a CPU. To run the tests: `python -m pytest`.

The [report](reports/relatorio_final.pdf), in Portuguese, is the one I handed in for the course, minus my student ID. Where its numbers differ from this page, use the ones on this page.

Coursework for ELE 604 (Artificial Neural Networks) at UFRN (Federal University of Rio Grande do Norte), November 2025, taught by Prof. Allan de Medeiros Martins.

Cauã Vitor · [LinkedIn](https://www.linkedin.com/in/caua-vitor/) · [GitHub](https://github.com/takaokensei)
