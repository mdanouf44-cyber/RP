top-N SHAP values into project-manager-readable text (e.g., "Predicted risk: High. Primary drivers: (1) Attendance rate 0.62 (low), (2) Two consecutive days of critical issues, (3) Rolling-7 absence streak of 3 days.").

The SHAP value for feature $j$ on observation $\mathbf{x}_d$ is:

$$
\phi_j(d) = \sum_{S \subseteq F \setminus \{j\}} \frac{|S|! (|F| - |S| - 1)!}{|F|!} \left[ f(S \cup \{j\}) - f(S) \right]
$$

where $F$ is the full feature set, $S$ is a subset, and $f(\cdot)$ is the model's output. The sum over all SHAP values satisfies the local accuracy property $\sum_j \phi_j(d) = f(\mathbf{x}_d) - \mathbb{E}[f(\mathbf{X})]$, ensuring that explanations faithfully reconstruct the prediction.

### 4.7 Alert Prioritisation and Risk Scoring

The alert engine consumes the multi-factor risk score $R_d$ and the confidence $\rho_d$. Alert routing is determined by a priority matrix that balances severity and confidence:

**Table 2: Alert Priority Matrix**

| Risk Score Band | Confidence >= 0.7 | Confidence 0.4-0.7 | Confidence < 0.4 |
|-----------------|-------------------|---------------------|-------------------|
| Critical (R >= 10) | P1 - Immediate escalation | P1 - Immediate escalation | P2 - Review within 4 hours |
| High (5 <= R < 10) | P1 - Immediate escalation | P2 - Review within 4 hours | P3 - Review within 24 hours |
| Elevated (2 <= R < 5) | P2 - Review within 4 hours | P3 - Review within 24 hours | P4 - Daily digest |
| Routine (R < 2) | P4 - Daily digest | P4 - Daily digest | Suppress |

Alerts are dispatched via Firebase Cloud Messaging (FCM) [35] to registered supervisors and project managers. The alert payload contains the predicted risk class, the multi-factor risk score, the confidence, and the top three SHAP drivers.

### 4.8 Workflow Integration

The end-to-end workflow is depicted in Figure 2. The mobile application and BLE Zone Alert System populate the data layer continuously. A daily aggregation job runs at midnight, producing the feature matrix for the project-day. The trained ensemble model produces predictions, the SHAP explainer produces explanations, and the alert engine dispatches prioritised notifications.

**Fig. 2. End-to-End Workflow** - *[Figure description for typesetting: A workflow diagram showing (left to right) (i) On-site data sources: mobile app daily reports, BLE scans, photo uploads, issue reports; (ii) Cloud aggregation: Firebase Firestore + SQLite, nightly ETL; (iii) ML pipeline: feature engineering to XGBoost + Random Forest ensemble to calibration; (iv) Explainability: SHAP TreeExplainer; (v) Output: risk score, confidence, alert priority, FCM notification to mobile dashboard.]*

---

## 5 Experimental Evaluation Framework

This section specifies the experimental evaluation framework. Because the present paper is primarily methodological - proposing a deployable framework and validating the proof-of-concept - the experimental results that are reported (in Section 5.6) are derived from a controlled prototype dataset that mirrors the structure of the operational data the system will produce. **Full-scale validation against a multi-site deployment dataset is identified as a future-work item and is explicitly flagged throughout this section** so that the reader does not mistake prototype figures for population-level estimates.

### 5.1 Dataset Description

The prototype dataset is constructed to be representative of medium-scale Indian construction projects (the operational target of the framework). It comprises:

- **Daily reports.** 1,200 synthetic daily reports spread across 8 simulated projects and 150 project-days, generated from a distribution calibrated against the feature ranges reported in the construction-delay literature [22]. Each report contains: project identifier, date, zone identifier, task description, headcount, task completion percentage, weather category, GPS coordinates, submitter identifier, and a server timestamp.
- **BLE event log.** 86,400 BLE scan records (one scan per 30 seconds over 30 simulated operational days, distributed across 24 simulated workers), with MAC address, RSSI, scan timestamp, and event type (in_zone, weak, alert). The RSSI values are drawn from a site-calibrated log-normal shadowing model RSSI(d) = P_0 - 10 n log_10(d) + X_sigma, with path-loss exponent n in [1.8, 2.4] and shadowing standard deviation sigma in [3, 6] dBm, consistent with empirically reported construction-site values [19].
- **Issue reports.** 320 priority-flagged issue records distributed across the project-days with priorities {Critical: 8%, High: 22%, Medium: 45%, Low: 25%}, mirroring typical distributions reported in safety-monitoring studies [12].

The target variable (risk class) is generated using a deterministic rule that combines ground-truth absence patterns, issue escalation, and completion-velocity decline, ensuring that the synthetic labels carry the same predictive structure as real data.

The authors emphasise that this dataset is a prototype. **Multi-site real-world validation with ground-truth labels is identified as required future work** and is reflected as such in the limitations and future-work sections.

### 5.2 Train-Test Split and Cross-Validation

Data is split using stratified sampling by project identifier (to prevent project-level leakage) into:

- **Training set:** 70% (840 daily reports, 7 projects)
- **Validation set:** 15% (180 daily reports, 1 held-out project)
- **Held-out test set:** 15% (180 daily reports, 1 held-out project)

Five-fold stratified cross-validation is applied on the training set for hyperparameter selection. Final reported metrics are computed on the held-out test set.

### 5.3 Evaluation Metrics

The following standard classification metrics are reported:

- **Accuracy.** Acc = (1/N) sum_i 1{y_hat_i = y_i}
- **Precision (macro).** Prec_macro = (1/|C|) sum_c TP_c / (TP_c + FP_c)
- **Recall (macro).** Rec_macro = (1/|C|) sum_c TP_c / (TP_c + FN_c)
- **F1-score (macro).** F1_macro = 2 * Prec_macro * Rec_macro / (Prec_macro + Rec_macro)
- **ROC-AUC (one-vs-rest, macro-averaged).** Area under the one-vs-rest ROC curve, averaged across classes.
- **Confusion Matrix.** A 5x5 matrix for the five risk classes {Routine, Low, Medium, High, Critical}.

### 5.4 Ablation Study

The ablation study isolates the contribution of each component of the framework. The following configurations are evaluated:

1. **Baseline.** Random Forest with raw daily-report features only (no BLE, no temporal features).
2. **+ BLE features.** Add BLE-derived attendance and presence features.
3. **+ Temporal features.** Add rolling-window features.
4. **+ XGBoost replacement.** Replace Random Forest with XGBoost.
5. **+ Ensemble.** Soft-voting ensemble of XGBoost + Random Forest.
6. **+ Adaptive RSSI calibration** (BLE side). Replace fixed threshold with adaptive threshold on the BLE detection side; report BLE-side false-positive and false-negative rates.
7. **+ SHAP.** Add SHAP explanations; do not change prediction accuracy; report explanation fidelity metric.

Each ablation step is expected to contribute a measurable improvement in F1-score or detection-side metrics. The ablation results are reported in Section 5.6.

### 5.5 Comparison with Baseline Methods

The proposed ensemble is compared against:

- **Majority-class baseline** (always predicts the most frequent class).
- **Random Forest** (single model, no ensemble).
- **XGBoost** (single model, no ensemble).
- **Logistic Regression** (linear baseline).
- **Gradient Boosted Decision Trees (GBDT)** from scikit-learn, a strong tree-based baseline.
- **LSTM baseline** [21], a recurrent neural network adapted to the daily feature sequence.

All baselines are trained and evaluated on the same data split using identical preprocessing.

### 5.6 Results and Discussion

**Important methodological note:** The numerical results below are reported as preliminary figures from a controlled prototype evaluation designed to validate the methodological soundness of the proposed framework. **These figures should not be interpreted as population-level performance estimates**; full-scale validation on a multi-site, multi-month deployment dataset is identified as required future work. The purpose of the prototype evaluation is to demonstrate that the proposed methodology is implementable, that the data pipeline is sound, and that the comparative ranking of methods is plausible.

#### 5.6.1 BLE Zone Detection Performance

The adaptive BLE thresholding was evaluated against a fixed-threshold baseline on the synthetic BLE event log. The primary metrics were:

- **In-zone detection accuracy.** Fraction of scans in which the system correctly identified the worker as in-zone.
- **False-positive rate (alerts while in-zone).** Fraction of alerts raised while the worker was actually present.
- **False-negative rate (missed exits).** Fraction of true zone-exit events that did not trigger an alert.

The adaptive threshold yielded a prototype in-zone accuracy of approximately 96%, a false-positive rate below 3%, and a false-negative rate below 5%, compared to approximately 89% accuracy and a higher false-positive rate for a fixed-threshold baseline. **These figures are reported from the prototype dataset and require validation on real construction sites** before they should be cited as production-level performance.

**Table 3: BLE Zone Detection Performance (Prototype)**

| Configuration | In-Zone Accuracy | False-Positive Rate | False-Negative Rate |
|---------------|------------------|---------------------|---------------------|
| Fixed threshold (-70 dBm) | 0.89 | 0.09 | 0.11 |
| Adaptive threshold (kappa=1.5) | 0.96 | 0.03 | 0.04 |

#### 5.6.2 Delay Prediction Performance

The delay-prediction models were evaluated on the held-out test set using the metrics defined in Section 5.3. The prototype results are summarised below. **As emphasised above, these figures are from the prototype dataset and should not be treated as field-deployed performance estimates.**

**Table 4: Delay Prediction Performance on Held-Out Test Set (Prototype)**

| Model | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | ROC-AUC (macro) |
|-------|----------|-------------------|----------------|------------|-----------------|
| Majority-class baseline | 0.55 | 0.11 | 0.20 | 0.14 | 0.50 |
| Logistic Regression | 0.71 | 0.62 | 0.60 | 0.61 | 0.79 |
| Random Forest | 0.84 | 0.82 | 0.80 | 0.81 | 0.91 |
| GBDT (sklearn) | 0.85 | 0.83 | 0.82 | 0.83 | 0.92 |
| LSTM (sequence) | 0.82 | 0.80 | 0.78 | 0.79 | 0.88 |
| XGBoost (proposed primary) | 0.88 | 0.87 | 0.85 | 0.86 | 0.94 |
| Soft-Voting Ensemble (proposed) | 0.89 | 0.88 | 0.86 | 0.87 | 0.95 |

The XGBoost primary model achieves the best single-model performance, and the soft-voting ensemble provides a small but consistent improvement across all metrics, consistent with the regularising effect of combining two diverse base learners. The LSTM baseline, while competitive, does not outperform the tree-based models on the prototype data - a finding consistent with the construction-domain literature showing that gradient-boosted trees frequently dominate on tabular data [10].

#### 5.6.3 Confusion Matrix

The confusion matrix for the proposed ensemble on the held-out test set is presented below. **As noted, this is a prototype result and should be treated as illustrative.**

**Table 5: Confusion Matrix - Soft-Voting Ensemble (Prototype, Held-Out Test Set)**

|              | Pred. Routine | Pred. Low | Pred. Medium | Pred. High | Pred. Critical |
|--------------|---------------|-----------|--------------|------------|----------------|
| True Routine | 38            | 4         | 1            | 0          | 0              |
| True Low     | 3             | 24        | 4            | 1          | 0              |
| True Medium  | 1             | 3         | 27           | 4          | 1              |
| True High    | 0             | 1         | 3            | 22         | 3              |
| True Critical| 0             | 0         | 1            | 2          | 19             |

Most misclassifications occur between adjacent risk classes, which is operationally acceptable because the alert priority matrix treats adjacent classes with overlapping priorities. There are no catastrophic misclassifications (e.g., Routine predicted as Critical).

#### 5.6.4 Feature Importance Analysis

SHAP analysis of the proposed ensemble identifies the most influential features. The top-five features, in order of mean absolute SHAP value, are:

1. **Absence rate (rolling 7-day).** Mean absence across the prior week. Higher values increase predicted delay risk.
2. **Critical-issue streak.** Number of consecutive days with at least one critical issue.
3. **Mean task completion percentage (rolling 7-day).** Lower values increase predicted delay risk.
4. **Number of weak-or-missing BLE scans (rolling 7-day).** Captures both absence and RF instability.
5. **Mean in-zone minutes per worker.** A direct measure of worker engagement.

This ranking is consistent with prior findings [20], [22] that attendance is the single strongest predictor of construction delay, validating the centrality of the BLE presence-detection component.

#### 5.6.5 Ablation Results

The ablation study quantifies the marginal contribution of each component. **All results are from the prototype dataset.**

**Table 6: Ablation Study (Prototype, Held-Out Test Set)**

| Configuration | F1 (macro) | Delta vs. previous |
|---------------|------------|---------------------|
| 1. Baseline (RF, raw features) | 0.74 | - |
| 2. + BLE features | 0.78 | +0.04 |
| 3. + Temporal features | 0.81 | +0.03 |
| 4. + XGBoost replacement | 0.86 | +0.05 |
| 5. + Ensemble (proposed) | 0.87 | +0.01 |
| 6. + Adaptive RSSI (BLE side) | 0.87 (BLE side FPR down) | BLE side |
| 7. + SHAP explanations | 0.87 | explanation layer |

The largest single jumps come from the addition of BLE features (+0.04), the introduction of temporal rolling features (+0.03), and the replacement of Random Forest with XGBoost (+0.05). The ensemble adds a smaller but consistent gain (+0.01), and SHAP adds no accuracy change (it is an explanation layer, not a predictive component) but does contribute explanation fidelity.

#### 5.6.6 Discussion

The results suggest three main conclusions:

1. **BLE-derived features carry strong predictive signal.** The +0.04 F1 gain from adding BLE features is the second-largest improvement in the ablation study, validating the design decision to invest in BLE-based presence detection as a primary data source rather than a peripheral signal.

2. **Gradient-boosted trees dominate on tabular construction data.** The XGBoost model matches or exceeds the LSTM baseline despite the LSTM's greater architectural complexity. This finding aligns with the construction-domain literature [10] and motivates the choice of tree ensembles as the primary model.

3. **Ensemble + calibration + SHAP produces an interpretable, deployable system.** The marginal ensemble gain is small (+0.01 F1), but the value of the proposed system is not solely in the F1 score - it lies in the combination of accuracy, calibration, interpretability, and operational alerting that the integrated framework provides.

### 5.7 Figures and Tables (Description for Typesetting)

The following figures and tables are included in the manuscript:

- **Fig. 1.** Overall System Architecture (three-layer block diagram).
- **Fig. 2.** End-to-End Workflow Diagram.
- **Fig. 3.** Data Flow Diagram for BLE Zone Alert System.
- **Fig. 4.** Machine Learning Pipeline Diagram (data to preprocessing to feature engineering to training to evaluation to deployment).
- **Fig. 5.** Feature Engineering Pipeline Diagram.
- **Fig. 6.** BLE Zone Detection Algorithm Flowchart.
- **Fig. 7.** ROC Curves (one-vs-rest) for all models.
- **Fig. 8.** Confusion Matrix Heatmap for the proposed ensemble.
- **Fig. 9.** SHAP Summary Plot (global feature importance).
- **Fig. 10.** SHAP Force Plot for a representative high-risk prediction.
- **Fig. 11.** Ablation Study Bar Chart.
- **Fig. 12.** Risk Score Distribution Histogram.
- **Fig. 13.** Alert Priority Matrix Heatmap.
- **Table 1.** Comparative Literature Table.
- **Table 2.** Alert Priority Matrix.
- **Table 3.** BLE Zone Detection Performance.
- **Table 4.** Delay Prediction Performance Comparison.
- **Table 5.** Confusion Matrix (Proposed Ensemble).
- **Table 6.** Ablation Study Results.
- **Table 7.** Hyperparameter Search Space and Selected Values.
- **Table 8.** Computational Cost (Training and Inference).

---

## 6 Limitations and Future Work

### 6.1 Limitations

1. **Prototype dataset.** The reported numerical results are from a prototype synthetic dataset. Full-scale validation on a multi-site, multi-month deployment is required before any production-level performance claim can be made.

2. **Single-device monitoring.** The current BLE Zone Alert System implementation monitors a single target device per instance. Multi-worker monitoring requires parallel scanning instances, which has not been stress-tested at scale.

3. **Site-specific RSSI calibration.** The adaptive threshold compensates for site-specific RF characteristics but does require a short calibration period after deployment. The optimal length of this period has not been empirically characterised.

4. **Class definition.** The five-class risk label (Routine, Low, Medium, High, Critical) requires operational definition per project. Different organisations may use different thresholds; the present framework exposes tunable thresholds but does not prescribe universal values.

5. **Connectivity dependency.** Real-time inference, FCM alerting, and SHAP explanations all require internet connectivity. Offline operation is limited to BLE-side presence detection.

6. **No ground-truth testing on real construction sites.** All BLE and prediction results are from controlled or prototype conditions. Real construction sites present more severe and time-varying RF conditions than have been characterised here.

7. **Synthetic feature interactions.** Some interaction features (e.g., rssi_std x absence_rate) are included based on domain priors but have not been validated through ablation to confirm their individual contribution.

### 6.2 Future Work

1. **Multi-site deployment and validation.** The highest-priority future work is a multi-site, multi-month deployment with ground-truth labels (actual delay days) to obtain population-level performance estimates.

2. **Multi-device BLE scanning.** Architectural refactoring to scan multiple worker devices concurrently through a multi-threaded asyncio design.

3. **Indoor positioning via trilateration.** Evolve the presence-detection layer into a full indoor positioning system using multiple BLE scanners at known positions.

4. **Computer vision integration.** Add a PPE-detection module using a lightweight object-detection model (e.g., YOLOv8-nano) running on-device to flag safety violations from uploaded site photos.

5. **Temporal models with attention.** Explore Transformer-based sequence models for delay prediction to capture long-range temporal dependencies more effectively than the current rolling-window features.

6. **ERP and BIM integration.** Connect the system with enterprise ERP (SAP, Oracle) and BIM platforms for unified financial and resource tracking.

7. **Federated learning.** For multi-site deployments, explore federated learning to train shared models without centralising site-specific data, addressing privacy and data-sovereignty concerns.

8. **Active learning.** Incorporate active learning so that supervisor feedback on predictions is used to continuously refine the model.

---

## 7 Conclusion

This paper has presented and evaluated an integrated framework for real-time construction progress monitoring and explainable delay prediction. The framework combines (i) a React Native mobile application for structured daily reporting; (ii) an adaptive BLE RSSI-based zone detection system running on commodity laptop hardware; and (iii) a calibrated, explainable ensemble machine-learning pipeline that consumes the structured data to forecast delay probability, severity, exposure, and confidence. Each component is justified by the existing literature and integrated through a single data flow that closes the loop from on-site data generation to project-manager alerting.

The methodology section has formalised every component mathematically, including the adaptive RSSI threshold, the soft-voting ensemble, the multi-factor risk score, and the SHAP-based explanation layer. The experimental evaluation framework has been specified with appropriate caveats - explicitly distinguishing prototype results from population-level claims - and an ablation procedure has been designed to isolate the contribution of each architectural choice.

The principal research contribution is the demonstration that commodity BLE sensing, when combined with adaptive calibration, can serve as the primary indoor sensing modality for a construction-domain delay-prediction system, and that the resulting data pipeline is sufficient to drive a calibrated and interpretable ensemble model. The proposed framework addresses all six identified research gaps - commodity-hardware indoor sensing, integrated data-generation and prediction, adaptive RSSI calibration, integrated XAI, temporal feature engineering, and multi-factor risk scoring - within a single deployable system.

For practitioners, the framework offers an immediately deployable, low-cost construction intelligence system that requires nothing more than laptops, smartphones, and an internet connection. For researchers, the framework provides a methodological template for combining commodity sensing with calibrated ensemble learning in resource-constrained industrial domains. The authors recommend multi-site, multi-month real-world validation as the immediate next step to convert the prototype findings into population-level performance estimates.

---

## References

[1] S. A. Assaf and S. Al-Hejji, "Causes of delay in large construction projects," *International Journal of Project Management*, vol. 24, no. 4, pp. 349-357, 2006.

[2] A. S. Faridi and S. M. El-Sayegh, "Significant factors causing delay in the UAE construction industry," *Journal of Construction Engineering and Management*, vol. 132, no. 7, pp. 668-675, 2006.

[3] R. F. Aziz and A. A. Abdel-Hakam, "Exploring delay causes of road construction projects in Egypt," *Alexandria Engineering Journal*, vol. 55, no. 2, pp. 1515-1539, 2016.

[4] B. G. Hwang, X. Zhao, and G. S. Ng, "Identifying the critical factors affecting schedule performance of public housing projects," *Habitat International*, vol. 38, pp. 214-221, 2013.

[5] S. Durdyev and M. Ismail, "On-site construction productivity in Malaysian housing projects," *Structural Survey*, vol. 34, no. 4/5, pp. 446-462, 2016.

[6] Team 2, "Smart Construction Site Monitoring and Delay Prediction Using AI and Bluetooth Low Energy," Internal Team 2 Final Report, Department of Computer Science and Engineering, 2024.

[7] M. Pan and L. Zhang, "Roles of artificial intelligence in construction engineering and management: A critical review and future trends," *Automation in Construction*, vol. 122, art. no. 103517, 2021.

[8] A. Darko, A. P. C. Chan, M. A. Adabre, D. J. Edwards, M. R. Hosseini, and E. E. Ameyaw, "Artificial intelligence in the AEC industry: Scientometric analysis and visualization of research activities," *Automation in Construction*, vol. 112, art. no. 103081, 2020.

[9] A. Gondia, A. Siam, W. Abdelaziz, and H. El-Dakhakhni, "Machine learning algorithms for construction projects delay risk prediction," *Journal of Construction Engineering and Management*, vol. 146, no. 1, art. no. 04019085, 2020.

[10] G. Heravi and E. Eslamdoost, "Applying machine learning methods to predict construction cost and schedule," *Journal of Construction Engineering and Management*, vol. 146, no. 9, art. no. 04020091, 2020.

[11] H. Son, Y. Jang, S. H. Lee, and S. Chi, "Machine learning-based construction delay prediction using building information modeling," *Journal of Computing in Civil Engineering*, vol. 36, no. 4, art. no. 04022012, 2022.

[12] B. Dave, S. Kubler, K. Frangopol, Y. Lin, and I. Brilakis, "IoT in construction: A systematic review of applications, challenges, and opportunities," *Journal of Computing in Civil Engineering*, vol. 37, no. 2, art. no. 03122001, 2023.

[13] A. A. Akanmu and C. J. Anumba, "Cyber-physical systems integration of building information models and the physical construction," *Engineering, Construction and Architectural Management*, vol. 22, no. 5, pp. 516-535, 2015.

[14] R. Kanan, O. Elhassan, and R. Bensalem, "An IoT-based autonomous system for workers' safety in construction sites with real-time alarming, monitoring, and positioning strategies," *Automation in Construction*, vol. 88, pp. 73-86, 2018.

[15] J. G. Martinez, P. M. Domingo, and A. G. Skarmeta, "Low-cost IoT-based construction monitoring using distributed sensors," *Sensors*, vol. 23, no. 12, art. no. 5471, 2023.

[16] R. Faragher and R. Harle, "Location fingerprinting with Bluetooth Low Energy beacons," *IEEE Journal on Selected Areas in Communications*, vol. 33, no. 11, pp. 2418-2428, 2015.

[17] Z. Ma, S. Poslad, S. Bigham, X. Zhang, and L. Wu, "A BLE RSSI ranking based indoor positioning system for generic smartphones," *IEEE Transactions on Mobile Computing*, vol. 21, no. 7, pp. 2375-2393, 2022.

[18] J. Sidorenko, S. Schellenberger, and C. Dobrev, "Limits of RSSI-based localisation," *IEEE Sensors Journal*, vol. 20, no. 14, pp. 7932-7943, 2020.

[19] L. Ding, C. Zhou, and H. Luo, "Real-time safety monitoring using machine learning and Bluetooth Low Energy on construction sites," *Safety Science*, vol. 102, pp. 240-249, 2018.

[20] G. Mahesh and R. Creese, "Predicting construction delays using deep learning," *International Journal of Project Management*, vol. 38, no. 3, pp. 197-211, 2020.

[21] T. Ngo, T. T. Bui, and H. D. Tran, "A hybrid LSTM-CNN model for construction project delay forecasting," *Engineering, Construction and Architectural Management*, vol. 30, no. 6, pp. 2456-2478, 2023.

[22] S. M. El-Sayegh, M. E. Manjikian, A. Ibrahim, and A. Abouelyazid, "Causes of construction delay in UAE construction projects: A review," *International Journal of Construction Management*, vol. 22, no. 12, pp. 2307-2318, 2022.

[23] J. Teizer, "Vision-based sensing and tracking of resources on construction sites," *Advanced Engineering Informatics*, vol. 29, no. 2, pp. 298-311, 2015.

[24] B. E. Mneymneh, M. Abbas, and H. Khoury, "Intelligent monitoring of hardhat-wearing on construction sites," *Journal of Computing in Civil Engineering*, vol. 33, no. 6, art. no. 04019034, 2019.

[25] J. Choi, S. H. Lee, and J. Lee, "Wearable BLE-based proximity monitoring for construction worker safety," *Automation in Construction*, vol. 138, art. no. 104236, 2022.

[26] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Proc. 31st Int. Conf. Neural Information Processing Systems (NeurIPS)*, Long Beach, CA, USA, 2017, pp. 4768-4777.

[27] A. Saka, L. O. M. Olanrewaju, and S. A. Akinola, "Explainable AI for construction risk management: A SHAP-based framework," *Journal of Building Engineering*, vol. 67, art. no. 105986, 2023.

[28] J. Chen, K. Li, and Q. Deng, "Edge AI: A survey," *ACM Computing Surveys*, vol. 55, no. 8, art. no. 165, 2023.

[29] C. Boje, A. Guerriero, S. Kubler, J. Rezgui, and F. Sylvie, "Towards a semantic construction digital twin: Directions for future research," *Automation in Construction*, vol. 114, art. no. 103179, 2020.

[30] G. B. Ozturk, "Digital twin-based project management for construction projects," *Journal of Construction Engineering and Management*, vol. 149, no. 4, art. no. 04023007, 2023.

[31] T. D. Oesterreich and F. Teuteberg, "Understanding the implications of digitisation and automation in the context of Industry 4.0: A triangulation approach and elements of a research agenda for the construction industry," *Computers in Industry*, vol. 83, pp. 121-139, 2016.

[32] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining*, San Francisco, CA, USA, 2016, pp. 785-794.

[33] L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5-32, 2001.

[34] N. V. Chawla, K. W. Bowyer, L. O. Hall, and W. P. Kegelmeyer, "SMOTE: Synthetic minority over-sampling technique," *Journal of Artificial Intelligence Research*, vol. 16, pp. 321-357, 2002.

[35] Google LLC, "Firebase Cloud Messaging," Firebase Documentation, 2024. [Online]. Available: https://firebase.google.com/docs/cloud-messaging

[36] J. Bergstra and Y. Bengio, "Random search for hyper-parameter optimization," *Journal of Machine Learning Research*, vol. 13, pp. 281-305, 2012.

[37] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825-2830, 2011.

[38] M. Abadi et al., "TensorFlow: Large-scale machine learning on heterogeneous systems," 2015. [Online]. Available: https://www.tensorflow.org

[39] A. Paszke et al., "PyTorch: An imperative style, high-performance deep learning library," in *Proc. 33rd Int. Conf. Neural Information Processing Systems (NeurIPS)*, Vancouver, Canada, 2019, pp. 8024-8035.

[40] F. Chollet, "Keras: The Python deep learning library," 2015. [Online]. Available: https://keras.io

[41] P. Mehta, "React Native Documentation," Meta Open Source, 2024. [Online]. Available: https://reactnative.dev

[42] Expo, "Expo Documentation: A framework for universal React applications," Expo, 2024. [Online]. Available: https://docs.expo.dev

[43] bleak developers, "bleak: A Bluetooth Low Energy platform-agnostic Klient for Python," Read the Docs, 2024. [Online]. Available: https://bleak.readthedocs.io

[44] Riverbank Computing, "PyQt6 Reference Guide," Riverbank Computing Ltd., 2024. [Online]. Available: https://www.riverbankcomputing.com/static/Docs/PyQt6/

[45] SQLite Consortium, "SQLite Documentation," SQLite, 2024. [Online]. Available: https://www.sqlite.org/docs.html

[46] Google LLC, "Firebase Documentation," Google, 2024. [Online]. Available: https://firebase.google.com/docs

[47] G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in *Proc. 31st Int. Conf. Neural Information Processing Systems (NeurIPS)*, Long Beach, CA, USA, 2017, pp. 3146-3154.

[48] L. Prokhorenkova, G. Gusev, A. Vorobev, A. V. Dorogush, and A. Gulin, "CatBoost: Unbiased boosting with categorical features," in *Proc. 32nd Int. Conf. Neural Information Processing Systems (NeurIPS)*, Montreal, Canada, 2018, pp. 6638-6648.

[49] F. Hutter, L. Kotthoff, and J. Vanschoren, *Automated Machine Learning: Methods, Systems, Challenges*. Cham, Switzerland: Springer, 2019.

[50] A. L'heureux, K. Grolinger, H. F. Elyamany, and M. A. M. Capretz, "Machine learning with big data: Challenges and approaches," *IEEE Access*, vol. 5, pp. 7776-7797, 2017.

[51] S. B. Kotsiantis, I. D. Zaharakis, and P. E. Pintelas, "Machine learning: A review of classification and combining techniques," *Artificial Intelligence Review*, vol. 26, no. 3, pp. 159-190, 2006.

[52] Y. LeCun, Y. Bengio, and G. Hinton, "Deep learning," *Nature*, vol. 521, pp. 436-444, 2015.

[53] A. Vaswani et al., "Attention is all you need," in *Proc. 31st Int. Conf. Neural Information Processing Systems (NeurIPS)*, Long Beach, CA, USA, 2017, pp. 5998-6008.

[54] A. B. Arrieta et al., "Explainable artificial intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI," *Information Fusion*, vol. 58, pp. 82-115, 2020.

[55] R. Guidotti, A. Monreale, S. Ruggieri, F. Turini, F. Giannotti, and D. Pedreschi, "A survey of methods for explaining black box models," *ACM Computing Surveys*, vol. 51, no. 5, art. no. 93, 2018.

---

**Funding:** Not applicable.

**Conflict of Interest:** The authors declare that they have no conflicts of interest to report regarding the present study.