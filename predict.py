"""Estimate Cr(VI) species concentrations (mM) from pH and image color features."""
import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT / 'datasets/test_data.csv',
                        help='CSV with pH, a, and R_over_G (default: datasets/test_data.csv).')
    parser.add_argument('--model', type=Path, default=ROOT / 'models/species_model.joblib',
                        help='Trusted joblib model (default: models/species_model.joblib).')
    parser.add_argument('--output', type=Path,
                        help='Save predictions to this CSV file in addition to printing them.')
    args = parser.parse_args()
    package = joblib.load(args.model)  # Only load trusted serialized models.
    frame = pd.read_csv(args.input)
    features = package['feature_cols']
    targets = package['target_cols']
    required = ['pH', *features]
    if not set(required).issubset(frame.columns):
        raise ValueError(f'Input must contain {required}')
    if frame.empty or not np.isfinite(frame[required].to_numpy(dtype=float)).all():
        raise ValueError('Input must contain finite numeric values and at least one row.')
    low, high = package['valid_ph_range']
    if not frame.pH.between(low, high).all():
        raise ValueError(f'pH must be within {low}–{high}.')
    models = {float(ph): model for ph, model in package['models_by_ph'].items()}
    available = np.array(sorted(models))
    routes = available[np.abs(frame.pH.to_numpy()[:, None] - available).argmin(axis=1)]
    predicted = np.empty((len(frame), len(targets)))
    for ph in np.unique(routes):
        mask = routes == ph
        predicted[mask] = np.clip(models[float(ph)].predict(frame.loc[mask, features]), 0, None)
    result = frame[[c for c in ['filename', 'pH', *features] if c in frame]].copy()
    result['routed_pH'] = routes
    for i, target in enumerate(targets):
        result[f'predicted_{target}'] = predicted[:, i]
    result['predicted_total_cr_mM'] = (result.predicted_HCrO4_mM
        + 2 * result.predicted_Cr2O7_mM + result.predicted_CrO4_mM)
    if args.output:
        if args.output.resolve() in (args.input.resolve(), args.model.resolve()):
            raise ValueError('Output must not overwrite the input or model.')
        result.to_csv(args.output, index=False, encoding='utf-8-sig')
    print(result.to_string(index=False))

if __name__ == '__main__':
    main()
