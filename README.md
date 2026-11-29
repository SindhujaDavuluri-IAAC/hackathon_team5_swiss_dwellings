# Swiss Dwellings Acoustic Anomaly Detector & Quiet Twin Finder

![App analysis showing an apartment, its reconstruction score and domain breakdown, alongside quieter reference matches](04_final/proofs/readme_overview.png)

*One evaluation, shown across the agent and architect views. The bubble diagrams are illustrative, not floor plans.*

**Team 5:** Breno Sader, Diego Alpizar, Sindhuja Davuluri, Soumyajyoti Datta

---

## Project Overview

We build an end-to-end AI tool for homebuyers, architects, and real-estate analysts using the **Swiss Dwellings v3.0.0** dataset ([Zenodo 7788422](https://zenodo.org/records/7788422), CC BY 4.0). By aggregating room-level environmental and geometric simulations into **24 apartment-level features** and training a tabular **Autoencoder (`DenseAE`, `latent_dim=8`)** on normal/quiet apartments, our system:
1. **Flags Acoustic & Contextual Anomalies:** Detects apartments with unusual traffic/train noise exposure and breaks down the reconstruction error $(x_i - \hat{x}_i)^2$ per feature category.
2. **Finds "Quiet Twins" in Latent Space:** Uses the 8-dimensional latent **Apartment Fingerprint** to rank reference apartments after filtering approximate area/count and selected noise, sun and view improvements. A match does not establish an identical floor plan or measured comfort.

---

## The idea in one picture

```mermaid
flowchart LR
    A["Apartment<br/>24 simulated features"] --> B["Autoencoder<br/>8-number fingerprint"]
    B --> C["Reconstruction error<br/>score + domain breakdown"]
    B --> D["Filter reference apartments<br/>by size and selected goals"]
    D --> E["Rank by fingerprint<br/>up to 5 reference twins"]
```

The score describes how unusual the combined feature profile is relative to the model's normal training examples. Twin candidates satisfy the selected filters and are ranked using an adjusted target fingerprint; there may be fewer than five, or none.

## The app in action

Choose a historical apartment, evaluate its 24 measurements, and inspect the score and contributions from noise, sun, views and layout. Then compare filtered reference matches and their simulated measurements.

<details>
<summary>View the apartment score and feature breakdown</summary>

![Agent view with apartment reconstruction score and domain contributions](04_final/proofs/readme_analysis.png)

</details>

<details>
<summary>View the reference twin recommendations</summary>

![Architect view showing the selected apartment's five reference matches](04_final/proofs/readme_twins.png)

</details>

These are historical simulation records, not verified listings. A similar fingerprint does not establish the same floor plan, real-world quietness, market readiness or a need for renovation.

## The model

Our selected **DenseAE-8** compresses **24 standardized apartment features → an 8-number fingerprint → 24 reconstructed features**. Its full network is `24 → 64 → 32 → 8 → 32 → 64 → 24`; the gap between input and reconstruction gives the anomaly score, while the fingerprint supports similarity search.

### Comparing three setups

![Bar charts comparing normal validation mean squared error and test ROC AUC for DenseAE-4, DenseAE-8 and Conv1DAE-8](01_autoencoder/figures/model_comparison.png)

In the saved run, DenseAE-8 had the highest noise-rule test ROC AUC (0.7418); Conv1DAE-8 had a marginally lower normal validation error. The selected model's recall was 0.2144 at its validation-derived threshold, so many rule-labelled anomalies were not flagged.

| Setup | Normal validation MSE ↓ | Normal test MSE ↓ | Test ROC AUC ↑ | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| DenseAE-4 | 0.2174 | 0.2041 | 0.7310 | 0.7797 | 0.1209 |
| **DenseAE-8** | **0.0720** | **0.0716** | **0.7418** | **0.8138** | **0.2144** |
| Conv1DAE-8 | 0.0718 | 0.0737 | 0.6906 | 0.7726 | 0.1894 |

Metrics use percentile-based noise labels and a balanced evaluation sample, not independent measurements. Anomalies in that sample can share buildings with training apartments, and the label cutoffs were calculated on the full dataset; the reported performance may therefore be optimistic. See the [model results and limitations](01_autoencoder/readme.md#results).

### Training and evaluation visuals

**Training curves.** The curves show how training and validation reconstruction losses change across epochs, helping compare how each setup learns normal apartment profiles.

![Training and validation reconstruction loss curves for the autoencoder setups](01_autoencoder/figures/fig1_training_curves.png)

**Anomaly scores and ROC.** The score distributions show overlap between the noise-rule groups; the ROC curve summarizes how well scores rank them across thresholds, rather than proving a real-world noise diagnosis.

![Anomaly score distributions and ROC curve](01_autoencoder/figures/fig2_anomaly_histogram_roc.png)

**Feature contributions and twins.** The example breaks reconstruction error down by feature and compares the query with reference apartments. Features outside acoustics can also contribute to the overall score.

![Feature reconstruction errors and reference twin comparison](01_autoencoder/figures/fig3_feature_breakdown_and_quiet_twins.png)

**Reconstructions.** These examples compare input features with reconstructed values. This figure is retained from an earlier run and was not regenerated with the latest model export.

![Examples of original and reconstructed apartment features](01_autoencoder/figures/fig4_reconstructions.png)

---

## Links & Daily Milestones

| Milestone | Folder / Resource | Link |
|---|---|---|
| **Monday — Autoencoder** | `01_autoencoder/` | [`01_autoencoder/readme.md`](01_autoencoder/readme.md) |
| **Monday — Notebook** | `01_autoencoder/notebook/autoencoder.ipynb` | [`autoencoder.ipynb`](01_autoencoder/notebook/autoencoder.ipynb) |
| **Hugging Face Model** | `iaac-maai/hackathon-team5-swiss-dwellings` | [https://huggingface.co/iaac-maai/hackathon-team5-swiss-dwellings](https://huggingface.co/iaac-maai/hackathon-team5-swiss-dwellings) |
| **Tuesday - Model Server** | `02_model_server/` | [Server and API](02_model_server/readme.md) / [Live Render service](https://hackathon-team5-swiss-dwellings.onrender.com) |
| **Wednesday - Web App** | `03_app/` | [Cloudflare app and setup](03_app/README.md) / [Live Pages site](https://team5-swiss-dwellings.pages.dev) |
| **Thursday — Final Submission** | `04_final/` | [Final submission and diagrams](04_final/readme.md) |

---

## AI Usage Disclosure

| Question | Disclosure |
|---|---|
| **Tools** | Antigravity coding assistant; OpenAI Codex |
| **Why** | To inspect the 369-column `simulations.csv` schema quickly, design a room-to-apartment aggregation pipeline and review its remaining evaluation leakage, scaffold the PyTorch/ONNX comparison notebook, and troubleshoot local Anaconda environment package conflicts (`torch`, `onnxruntime`, `numpy<2`). |
| **Where** | **Monday (`01_autoencoder/`):** Schema inspection of `simulations.csv`, apartment-level aggregation code (`24` features), `DenseAE` vs. `Conv1DAE` training loop, visualization code (`figures/`), ONNX export wrapper, and initial README/Model Card structure. **Tuesday:** Review and modification of the notebook structure and model integration to Render. **Wednesday and Thursday:** Assisted with the Cloudflare Pages frontend, Functions, database and account flows, deployment checks, diagrams and submission documentation. |
| **How** | We defined the domain problem (using a tabular autoencoder on Swiss Dwellings to identify noisy apartments and find similar quieter apartments) and reviewed the 369 simulation columns. We accepted the 24-feature aggregation across Acoustics, Daylight, Viewshed, and Layout, verified that splitting by `building_id` happens before `StandardScaler` fitting, and inspected the resulting ROC AUC (`0.7418`) and per-feature error attribution plots (`fig3`) to understand where global MSE succeeds and where non-acoustic layout outliers contribute to reconstruction error. |

**Lessons learned:** On a 24-feature multi-domain tabular dataset, training an autoencoder on normal/quiet apartments captures joint correlations between street view, window glazing perimeter, and noise; however, global MSE alone can be triggered by extreme geometric features (like huge window perimeters), making per-feature squared error decomposition essential for explainability.


## App and final implementation

The [Cloudflare app](03_app/README.md) uses individual email/password accounts, calls the Render model through a Pages Function and saves successful analyses in D1. Account records are in a separate D1 database. Saved results are not exposed in the website, so reload clears the visible analysis. There are no file uploads and no R2 bucket. The 19 November live retry returned a prediction after Render was restarted; availability should be checked again before the demo.
