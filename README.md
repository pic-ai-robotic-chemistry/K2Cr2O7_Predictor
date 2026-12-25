# Chromate–dichromate species prediction data and model

This minimal package provides training and independent test feature tables, corresponding ROI images, the final fitted machine-learning model and external-test metrics. It does not include website deployment, figure-generation scripts or plotted figures.

## Files

- `datasets/training_data.csv`: 114 samples, 19 at each integer pH from 3 to 8.
- `datasets/test_data.csv`: 14 independently prepared samples at pH 4, 6 and 8.
- `models/species_model.joblib`: six pH-specific, three-output GBR models using `a` and `R_over_G`.
- `predict.py`: standalone example for loading the model and predicting from feature tables.
- `requirements.txt`: numerical dependencies for the example and serialized model.
- `images/training/`: 114 training ROI TIFF images, matched by filename to the training table.
- `images/external_test/`: 14 independent-test ROI TIFF images, matched by filename to the test table.
- `metrics/external_test_metrics.csv`: MAE, MSE, RMSE, R2, maximum absolute error and bias for the three species and total Cr(VI), evaluated on the 14 external samples. Concentration errors are in mM, MSE in mM squared, and R2 is dimensionless. Bias is mean(prediction minus reference).

Images were copied without recompression or pixel changes. These are cropped ROI TIFFs, not original camera DNG files. The 76 images at pH 9–12 outside the training range are not included.

## Usage

Python 3.12 is recommended. From this directory:

```sh
python -m pip install -r requirements.txt
python predict.py
python predict.py --input datasets/test_data.csv --output predictions.csv
```

Without `--output`, predictions are printed only. Custom input CSV files must contain `pH`, `a`, and `R_over_G`. The model selects the nearest available integer-pH submodel for noninteger pH values; independent testing covered only pH 4, 6 and 8. This example rejects pH outside 3–8. Load joblib files only from trusted sources.

## Data and model conventions

`filename` identifies the corresponding ROI image under images/training or images/external_test. `concentration_mM` and `total_cr_mM` both represent total Cr(VI) in mM, not potassium dichromate molarity. HCrO4_mM, Cr2O7_mM and CrO4_mM are reference labels calculated using equilibrium relationships with K1=2.94e-2, K2=3.0e-7 and chromium mass balance; they are not independently measured species concentrations. Equilibrium calculations use mol/L internally.

The tables preserve 15 candidate image features for transparency, but the final model uses only `a` and `R_over_G`. Numerical L/a/b are OpenCV 8-bit Lab encodings, not conventionally scaled CIELAB coordinates. Image preprocessing applied CLAHE to the OpenCV Lab L channel (clipLimit=2, tileGridSize=8x8), converted back to BGR, then extracted mean channels. R_over_G is mean R/(mean G+1e-6). Do not substitute differently processed or scaled features. The final GBR requires no additional feature standardization. This release starts from feature tables and does not reproduce image acquisition or preprocessing.

Each pH model independently predicts HCrO4, Cr2O7 and CrO4. Predictions are clipped to nonnegative values, then total chromium is calculated as HCrO4 + 2 Cr2O7 + CrO4. The serialized package specifies feature and target order; the example reads these fields rather than assuming their order.

GBR settings: 500 estimators, learning_rate=0.10, max_depth=4, subsample=0.85, min_samples_leaf=1, random_state=42. Model training used scikit-learn 1.8.0. The package includes fitted models and data, not a retraining pipeline or the full model-selection analyses.

The saved model may contain an old training_data_note describing the original project layout; the data paths for this release are those listed above. No model weights were modified during packaging.

## Scope and release

The external test set is separate from training. Reference labels and good predictive performance do not constitute independent analytical validation. Predictions are intended for the study's controlled imaging conditions, not unrestricted cross-device measurements or safety decisions.

The authors must specify a license covering the model and datasets and add the final manuscript citation before public release. This preparation does not automatically grant a new license. No website files, credentials, student feedback, manuscript text or plotting outputs are included.
