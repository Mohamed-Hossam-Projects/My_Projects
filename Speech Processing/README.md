# Speech Processing

Jupyter notebooks for preparing speech audio features and experimenting with machine-learning models for speech emotion recognition.

## Contents

- `Data Preprocessing.ipynb`: data loading and preprocessing
- `CNN.ipynb`: convolutional neural-network experiment
- `MLP.ipynb`: multilayer perceptron experiment
- `DT-ensemble.ipynb`: decision-tree ensemble experiment
- `Random_Forest.ipynb`: random-forest experiment
- `svm.ipynb`: support-vector-machine experiment
- `processed_data/`: preprocessed NumPy arrays and label encoder
- `Paper/`: reference research paper

## Requirements

```powershell
python -m pip install jupyterlab numpy pandas matplotlib seaborn scikit-learn tensorflow torch librosa joblib
```

Install only the framework dependencies required by the notebooks you intend to run.

## Run

```powershell
python -m pip install jupyterlab
jupyter lab
```

Open `Data Preprocessing.ipynb` first, then run an individual model notebook.

## Reproducibility

Notebook ordering, dataset paths, random seeds, and dependency versions are important for reproducible results. 
Preserve the `processed_data` directory if the notebooks use the generated arrays.
