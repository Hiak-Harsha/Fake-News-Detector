# Legacy / Archived Prototypes

> ⚠️ **Everything in this directory is archived and NOT part of the production VERIDIAN application.**

These files represent earlier prototype stages of the project before the architectural redesign to a FastAPI + Next.js investigation platform.

## Contents

### `streamlit/`
The original Streamlit UI prototype. Superseded by the Next.js workstation in `frontend/`.

### `ml/`
The original TF-IDF + Passive Aggressive Classifier training pipeline. This was a binary fake/real text classifier trained on synthetic data. It is not used by the current VERIDIAN investigation pipeline.

### `src/`
Synthetic data generator and an earlier training script. The generated `synthetic_news.csv` dataset was used to train the legacy binary classifier.

### `data/`
The synthetic news dataset (`synthetic_news.csv`, ~1.9MB). This is artificially generated data and should not be used for evaluating real-world verification accuracy.

### `models/`
Serialized pickle files for the legacy TF-IDF vectorizer and Passive Aggressive Classifier. These are not loaded by the current VERIDIAN backend.

## Why keep these?

They document the evolution of the project from a binary text classifier to a multi-stage investigation pipeline. They may be useful for understanding the project's history but should not be modified or extended.
