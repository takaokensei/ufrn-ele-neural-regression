"""
Módulo de Carregamento e Processamento de Dados
Dataset: Boston Housing
"""

import pandas as pd
import numpy as np
import requests
from typing import List, Sequence, Tuple
import torch
from torch.utils.data import Dataset

BOSTON_URLS = (
    "http://lib.stat.cmu.edu/datasets/boston",
    # Mesmos dados, no repositório do scikit-learn, para quando a CMU estiver fora do ar
    "https://raw.githubusercontent.com/scikit-learn/scikit-learn/1.1.3/"
    "sklearn/datasets/data/boston_house_prices.csv",
)
COLUNAS = [
    'CRIM', 'ZN', 'INDUS', 'CHAS', 'NOX', 'RM', 'AGE',
    'DIS', 'RAD', 'TAX', 'PTRATIO', 'B', 'LSTAT', 'MEDV'
]
N_AMOSTRAS = 506


def _ler_numeros(texto: str) -> List[float]:
    """Junta os números do arquivo e pula as linhas de cabeçalho, que têm texto."""
    numeros = []
    for linha in texto.splitlines():
        campos = linha.split(',') if ',' in linha else linha.split()
        try:
            numeros.extend([float(campo) for campo in campos])
        except ValueError:
            continue
    return numeros


def load_boston_data(urls: Sequence[str] = BOSTON_URLS) -> pd.DataFrame:
    """
    Baixa o Boston Housing: 506 amostras, 13 features e o preço (MEDV).

    Tenta os endereços na ordem. Nunca devolve dados simulados.

    Args:
        urls: Endereços da base, em ordem de preferência

    Returns:
        DataFrame com features e target (MEDV)

    Raises:
        RuntimeError: Se nenhum endereço entregar a base completa
    """
    falhas = []
    for url in urls:
        try:
            resposta = requests.get(url, timeout=10)
            resposta.raise_for_status()
        except requests.exceptions.RequestException as erro:
            falhas.append(f"{url}: {erro}")
            continue

        numeros = _ler_numeros(resposta.text)
        esperado = N_AMOSTRAS * len(COLUNAS)
        if len(numeros) == esperado:
            return pd.DataFrame(np.array(numeros).reshape(N_AMOSTRAS, -1), columns=COLUNAS)
        falhas.append(f"{url}: vieram {len(numeros)} números, o esperado é {esperado}")

    raise RuntimeError("Não foi possível baixar o Boston Housing.\n" + "\n".join(falhas))


class BostonDataset(Dataset):
    """
    PyTorch Dataset para Boston Housing
    """
    
    def __init__(self, X: np.ndarray, y: np.ndarray):
        """
        Args:
            X: Features (N, 13)
            y: Target values (N,)
        """
        self.X = torch.FloatTensor(X)
        self.y = torch.FloatTensor(y)
    
    def __len__(self) -> int:
        return len(self.X)
    
    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        return self.X[idx], self.y[idx]

