# Predicting Cr(VI) species concentrations from solution color and pH

[中文说明](README_CN.md)

How much chromate, hydrogen chromate, and dichromate does a solution contain? This repository accompanies *From Color to Concentration: Teaching Chromate–Dichromate Equilibria in the AI Era*. It provides the study’s data and fitted gradient boosting regression (GBR) models so that educators and students can compare predictions with concentrations calculated from chemical equilibria.

**The prediction script reads a CSV file, not photographs.** It uses the measured pH and two color descriptors. You can run the example locally without preparing solutions, processing images, or training a model.

## Run the example

Use Python 3.12 in a virtual environment. From the repository root, run:

~~~sh
python -m pip install -r requirements.txt
python predict.py
~~~

The script prints predictions for the 14 samples in [test_data.csv](datasets/test_data.csv). To also save them as a CSV file, run `python predict.py --output predictions.csv`.

For example, the first sample has a pH of 4. The model predicts approximately 0.937 mM HCrO₄⁻, 0.030 mM Cr₂O₇²⁻, and 0.003 mM CrO₄²⁻. Each dichromate ion contains two chromium atoms, so the total Cr(VI) concentration is about 1.000 mM.

## Use your own feature table

Run `python predict.py --input samples.csv --output predictions.csv`. Include one row per sample and the following three columns, shown here with the first test sample:

~~~csv
pH,a,R_over_G
4.0,125.06062925170068,1.1490833555226447
~~~

- `pH`: measured pH from 3 to 8. The script selects the nearest integer pH, choosing the lower value in a tie. The output column `routed_pH` identifies the model used.
- `a`: mean value of the **OpenCV 8-bit Lab** green–red channel, not the conventional signed CIELAB a* coordinate.
- `R_over_G`: ratio of mean channel intensities, calculated as `mean(R) / (mean(G) + 1e-6)`.

An optional `filename` column is preserved in the output. No additional feature standardization is needed. Use `python predict.py --help` for all options. Only load trusted joblib files.

## Data and model

| Resource | Contents |
| --- | --- |
| [Training data](datasets/training_data.csv) · [Images](images/training/) | 114 samples, 19 at each integer pH from 3 to 8 |
| [Test data](datasets/test_data.csv) · [Images](images/external_test/) | 14 separately prepared samples at pH 4, 6, and 8 |
| [Fitted models](models/species_model.joblib) | Six pH-specific models, each predicting three species |
| [Evaluation metrics](metrics/external_test_metrics.csv) | Errors and R² for each species and total Cr(VI) |

Each table contains 15 color descriptors. Match each row to its cropped TIFF image by `filename` within the corresponding image folder. The TIFFs show the region of interest (ROI), not the full camera frame. The study applied contrast-limited adaptive histogram equalization (CLAHE) to the OpenCV Lab lightness channel (`clipLimit=2`, `tileGridSize=(8, 8)`), converted the image back to BGR, and computed channel means. The script uses precomputed features and does not perform these steps.

Both `concentration_mM` and `total_cr_mM` refer to total Cr(VI), not potassium dichromate molarity. The reference values in `HCrO4_mM`, `Cr2O7_mM`, and `CrO4_mM` were calculated in mol/L using K₁ = 2.94 × 10⁻², K₂ = 3.0 × 10⁻⁷, and chromium mass balance, then expressed in mM.

The script sets negative predictions to zero and calculates total Cr(VI) in mM:

**Total Cr(VI) = [HCrO₄⁻] + [CrO₄²⁻] + 2[Cr₂O₇²⁻]**

GBR settings (scikit-learn 1.8.0): `n_estimators=500`, `learning_rate=0.10`, `max_depth=4`, `subsample=0.85`, `min_samples_leaf=1`, `random_state=42`.

## Interpreting the results

| Target | MAE (mM) | RMSE (mM) | R² |
| --- | ---: | ---: | ---: |
| CrO₄²⁻ | 0.113 | 0.226 | 0.981 |
| HCrO₄⁻ | 0.170 | 0.256 | 0.982 |
| Cr₂O₇²⁻ | 0.042 | 0.074 | 0.956 |
| Cr(VI) | 0.367 | 0.486 | 0.960 |

The metrics file also reports mean squared error (mM²), maximum absolute error (mM), and bias (mean prediction minus reference, in mM).

The same 14 samples were used for model comparison and evaluation. The species metrics describe agreement with calculated references, not independent chemical measurements. The models were developed under controlled imaging conditions. Performance on other devices, under different lighting, or at noninteger pH values has not been established.
