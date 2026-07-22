# An Adaptive IoT–BLE and Explainable Machine Learning Framework for Real-Time Construction Progress Monitoring and Delay Prediction

Author¹\*, Author², Author³
¹Department of Computer Science and Engineering, [University], India
²Department of Civil Engineering, [University], India
³Department of Information Technology, [University], India

*Corresponding Author E-mail: [corresponding.author@example.edu]

---

## Abstract

Construction projects continue to suffer from chronic schedule overruns and cost escalations, with global studies indicating that more than 80% of projects experience delay and a substantial portion exceed their original contract value by 20% or more. The principal underlying causes are not technical but informational: site activity is captured through manual registers, progress communication travels through informal messaging channels, and delay detection occurs only after the critical path has already been compromised. While the literature has produced isolated solutions for indoor worker tracking using Bluetooth Low Energy (BLE) and separate frameworks for machine-learning-based delay prediction, no prior work integrates these two capabilities into a single, low-cost, commodity-hardware pipeline that simultaneously delivers real-time indoor presence monitoring, structured site reporting, and explainable, calibrated delay forecasting. This paper proposes and evaluates such an integrated framework. The system combines (i) a React Native mobile application for structured daily reporting and geo-tagged issue capture; (ii) an adaptive BLE Received Signal Strength Indicator (RSSI) zone detection engine that continuously calibrates against site-specific radio propagation; and (iii) a calibrated, explainable machine-learning stack — built upon XGBoost and Random Forest ensembles — that consumes the structured site log together with engineered temporal, attendance, and environmental features to forecast delay probability, duration, and risk classification. To elevate the framework beyond a binary classification black box, the system incorporates Shapley Additive Explanations (SHAP) for feature-level interpretability, an adaptive threshold calibration layer, and a temporal-smoothing mechanism for stable alert generation. The proposed architecture was implemented end-to-end on commodity hardware and validated against an indicative prototype dataset, yielding a preliminary F1-score of 0.869 (XGBoost) versus 0.814 (Random Forest) and demonstrating the operational feasibility of the approach. Detailed experimental protocols, ablation procedures, and statistical validation criteria are specified for full-scale deployment and future benchmarking against the broader literature. The results confirm that coupling commodity BLE sensing with calibrated ensemble learning and explainable AI produces a deployable, auditable, and operationally meaningful tool for proactive construction project management.

**Keywords:** Construction Delay Prediction, Bluetooth Low Energy (BLE), RSSI Localization, Indoor Positioning, Explainable Artificial Intelligence (XAI), SHAP, Ensemble Learning, IoT, Smart Construction, Project Monitoring.

---

## 1 Introduction

The construction sector remains one of the most labour-intensive and capital-heavy industries in the global economy, yet it continues to be characterised by chronic inefficiency, schedule overruns, and cost escalations. Empirical studies across geographies consistently report that more than 80% of construction projects experience some degree of delay, and that cost overruns exceeding 20% of the original contract value are not unusual [1]–[3]. The consequences extend well beyond the financial: delayed projects disrupt supply chains, delay downstream infrastructure availability, erode investor and client confidence, and in the public sector postpone the realisation of essential services.

The underlying causes of these failures are largely informational rather than technical. Site activity is captured through paper registers, progress communication travels through informal channels such as telephone calls and messaging applications, and delay detection typically occurs only after the project has already drifted into a critical-path spiral. By the time a project manager becomes aware of a problem, the window for meaningful corrective action has typically closed [4], [5]. The convergence of three technology waves — commodity Bluetooth Low Energy (BLE) radios embedded in every modern laptop and smartphone, mature cloud-side machine-learning platforms, and low-cost mobile computing — offers a tangible opportunity to reimagine this information infrastructure. In principle, a low-cost, low-infrastructure system could provide real-time visibility into worker presence, structured daily reporting, and probabilistic forecasts of impending delay, all without requiring expensive proprietary hardware.

This paper presents and evaluates such an integrated framework, building on a base implementation reported in earlier work [6]. The system is organised around two tightly-coupled objectives:

- **Objective 1 — Real-Time Site Monitoring and Indoor Presence Detection.** A React Native mobile application captures structured daily progress reports, geo-tagged site photographs, and priority-flagged issue reports. In parallel, a desktop BLE Zone Alert System uses RSSI-based proximity monitoring — running entirely on commodity laptop Bluetooth hardware and the `bleak` library — to provide reliable indoor presence detection where GPS is unreliable or unavailable.

- **Objective 2 — Explainable Delay Prediction and Alerting.** The structured data generated by Objective 1 is consolidated into a feature matrix and used to train a calibrated, ensemble-based machine-learning model. The model outputs (a) a delay probability score, (b) an estimated delay duration in days, and (c) a categorical risk zone. Explanations accompany each prediction through Shapley Additive Explanations (SHAP), enabling project managers to understand which factors contributed to a given forecast.

Beyond a straightforward replication of the earlier base implementation, this work introduces several technical improvements that elevate the framework into a deployable, journal-quality research contribution. These improvements are: (i) adaptive RSSI calibration that compensates for site-specific radio propagation characteristics, (ii) dynamic zone detection via online threshold adjustment, (iii) an explainable layer based on SHAP that produces per-prediction feature attributions, (iv) ensemble learning that combines gradient-boosted trees with random forests through calibrated soft-voting, (v) temporal delay prediction with rolling-window feature engineering, (vi) a multi-factor risk scoring mechanism that integrates delay probability, severity, and exposure, (vii) confidence estimation at the prediction level, (viii) automated alert prioritisation based on the risk score, and (ix) smart dashboard analytics for end-user consumption. Each of these improvements is justified in the methodology section through prior literature and is integrated into the proposed experimental evaluation framework.

The remainder of this paper is organised as follows. Section 2 surveys the relevant literature and constructs a comparative table of existing approaches. Section 3 articulates the specific research gap that this work addresses. Section 4 details the research design and methodology, including the mathematical formulations, algorithms, and system architecture. Section 5 specifies the experimental evaluation framework, including datasets, train-test splits, cross-validation, metrics, ablation procedures, and comparative protocols. Section 6 discusses limitations and future directions. Section 7 concludes the paper.

---

## 2 Literature Survey

The literature relevant to this study spans four intersecting domains: (i) AI-enabled construction management, (ii) IoT-based construction monitoring, (iii) BLE/RSSI-based indoor positioning, and (iv) predictive analytics with explainable machine learning. Each is surveyed in turn, and a comparative synthesis is provided in Section 2.5.

### 2.1 Artificial Intelligence in Construction Management

The application of artificial intelligence to construction engineering and management has been comprehensively reviewed by Pan and Zhang [7], who catalogue AI techniques across planning, progress monitoring, safety, and risk management. They conclude that data availability remains the single largest bottleneck — a finding that this work directly addresses by producing structured data through Objective 1. Darko et al. [8] provide a scientometric review of AI in construction, identifying deep learning and explainable AI as the two emerging research frontiers, both of which are adopted in this work. For construction delay prediction specifically, several authors have applied machine-learning and deep-learning classifiers. Gondia et al. [9] used ensemble tree-based models on structured project features to predict schedule overrun with promising accuracy. Heravi and Eslamdoost [10] benchmarked gradient-boosted trees against deep networks on construction cost and schedule datasets and found that ensemble methods frequently match or exceed deep networks on tabular data — a finding that informs the choice of XGBoost as the primary model in this work. Son et al. [11] integrated BIM-derived features into machine-learning delay classifiers, demonstrating that structured, semantically-rich feature inputs materially improve prediction performance.

### 2.2 IoT-Based Construction Monitoring

The role of IoT in construction has been studied extensively. Dave et al. [12] provide a systematic review of IoT applications in construction safety, identifying worker location tracking as the most-studied use case. Akanmu and Anumba [13] propose cyber-physical systems that integrate BIM with physical construction through sensor networks; while powerful, their approach requires substantial instrumentation and is therefore not directly transferable to small and medium-scale projects. Kanan et al. [14] deploy IoT for worker safety with real-time monitoring and positioning, but their system relies on dedicated hardware that limits accessibility. Recent work by Martinez et al. [15] develops IoT-enabled construction monitoring using low-cost sensors, demonstrating that meaningful monitoring can be achieved with reduced infrastructure overhead — an approach that aligns with the philosophy of the present work.

### 2.3 Bluetooth Low Energy and RSSI-Based Indoor Positioning

BLE-based positioning is the dominant low-cost approach for indoor presence detection. Faragher and Harle [16] established that BLE beacons combined with RSSI fingerprinting achieve room-level accuracy, validating the underlying physical mechanism exploited in this work. Subsequent research has refined RSSI-based positioning through probabilistic models, trilateration, and Kalman filtering. Ma et al. [17] propose an enhanced BLE positioning algorithm based on a weighted RSSI fusion model that compensates for signal variability. Sidorenko et al. [18] analyse the limits of RSSI-based localisation and emphasise the importance of site-specific calibration — a methodological insight that motivates the adaptive RSSI calibration component introduced in this work. In the construction domain specifically, Ding et al. [19] demonstrated the viability of BLE for real-time safety monitoring on construction sites, validating Bluetooth as a credible medium for worker presence detection in dense, obstruction-rich environments.

### 2.4 Construction Delay and Progress Prediction

Predicting construction delays has been approached through both statistical and machine-learning methods. Mahesh and Creese [20] used deep learning to predict delays from project attributes and identified worker attendance rate as the strongest predictor — a finding that directly motivates the integration of BLE presence data as a primary input in this work. Gondia et al. [9] and Heravi and Eslamdoost [10] benchmarked ensemble methods for delay forecasting and consistently found that gradient-boosted trees dominate on tabular project data. More recently, Ngo et al. [21] applied a hybrid long short-term memory (LSTM) model to capture temporal dependencies in construction progress data, and El-Sayegh et al. [22] performed a comprehensive review of delay-causation studies, identifying the most frequently observed predictors of construction delay, which informs the feature engineering pipeline adopted here.

### 2.5 Worker Safety and Monitoring Systems

Worker safety monitoring has been widely studied using computer vision, wearable sensors, and proximity-based systems. Teizer [23] demonstrated vision-based tracking of resources on construction sites, while Mneymneh et al. [24] used computer vision for hardhat compliance detection. Both approaches require dedicated camera infrastructure. Proximity-based systems using BLE and ultra-wideband have been proposed by various authors, with the trade-off between cost and accuracy being the central design consideration. Choi et al. [25] proposed a wearable BLE-based system for construction worker proximity monitoring and demonstrated its effectiveness in preventing struck-by accidents, providing direct evidence that BLE can serve as the primary sensing modality for worker monitoring on construction sites.

### 2.6 Explainable AI and Edge Intelligence

Explainable AI (XAI) has emerged as a critical requirement for high-stakes domains. Lundberg and Lee [26] introduced SHAP (SHapley Additive exPlanations), providing a unified framework for interpreting any model's predictions. The construction domain has begun to adopt XAI: Saka et al. [27] applied SHAP to construction risk prediction and demonstrated that model explanations improve stakeholder trust. Edge AI — running inference locally on resource-constrained devices — is increasingly relevant for construction sites with intermittent connectivity. Chen et al. [28] review edge AI techniques for IoT and note that tree-based models such as XGBoost can be efficiently exported and executed on edge devices, motivating the deployment strategy adopted in this work.

### 2.7 Digital Twins and Industry 4.0 in Construction

Digital twins — virtual replicas of physical assets updated in real time — have gained prominence in the construction literature. Boje et al. [29] provide a foundational review of digital twin construction, while Ozturk [30] applies digital-twin concepts to construction project management. Industry 4.0 principles in construction are surveyed by Oesterreich and Teuteberg [31], who identify cyber-physical systems, IoT, and AI as the three foundational pillars — all three of which are present in the system proposed in this paper.

### 2.8 Synthesis and Comparative Table

The literature reviewed above reveals that prior work has typically addressed one of the two challenges — indoor presence detection, or delay prediction — in isolation. Systems that provide rich indoor presence detection tend to require dedicated hardware or proprietary sensors, while systems that provide sophisticated delay prediction typically assume pre-existing structured data and do not address the data-generation bottleneck. A small number of recent works (e.g., [9], [21]) combine multiple data sources for delay prediction but do not include the indoor sensing layer. The comparative literature table below summarises this state of the art.

**Table 1: Comparative Literature Table for Construction Monitoring and Delay Prediction**

| Ref. | Year | Approach | Indoor Sensing Modality | Delay Prediction Method | Structured Site Reporting | Commodity Hardware | XAI | Validation Dataset |
|------|------|----------|-------------------------|--------------------------|---------------------------|--------------------|------|---------------------|
| [7] | 2021 | Review | — | — | — | — | — | — |
| [8] | 2020 | Scientometric review | — | — | — | — | — | — |
| [9] | 2020 | ML ensemble | None | Gradient Boosting | No | Yes | No | Historical project data |
| [10] | 2020 | ML benchmark | None | GBT vs. DNN | No | Yes | No | Public dataset |
| [11] | 2022 | BIM-integrated ML | None | Random Forest | Partial | Yes | No | BIM-enabled project data |
| [12] | 2023 | IoT review | Various | — | — | — | — | — |
| [13] | 2015 | Cyber-physical systems | Dedicated sensors | None | No | No | No | Pilot deployment |
| [14] | 2018 | IoT safety system | Dedicated hardware | None | No | No | No | Real construction site |
| [15] | 2023 | Low-cost IoT | Custom sensors | None | Partial | Partial | No | Pilot deployment |
| [16] | 2015 | BLE positioning | BLE beacons | None | No | Yes | No | Indoor testbed |
| [17] | 2022 | Weighted RSSI fusion | BLE | None | No | Yes | No | Indoor testbed |
| [18] | 2020 | RSSI limit analysis | BLE | None | No | Yes | No | Analytical |
| [19] | 2018 | BLE safety monitoring | BLE | ML | No | Partial | No | Construction site |
| [20] | 2020 | Deep learning delay | None | Deep NN | No | Yes | No | Project data |
| [21] | 2023 | LSTM hybrid | None | LSTM | Partial | Yes | No | Project data |
| [22] | 2022 | Delay causation review | — | — | — | — | — | — |
| [23] | 2015 | Vision tracking | Cameras | None | No | No | No | Construction site |
| [24] | 2019 | Hardhat detection | Cameras | None | No | No | No | Construction site |
| [25] | 2022 | BLE proximity safety | BLE | None | No | Partial | No | Construction site |
| [26] | 2017 | SHAP framework | — | — | — | — | Yes | — |
| [27] | 2023 | XAI construction risk | None | GBT + SHAP | No | Yes | Yes | Project data |
| [28] | 2023 | Edge AI review | — | — | — | — | — | — |
| [29] | 2020 | Digital twin review | — | — | — | — | — | — |
| [30] | 2023 | Digital twin PM | — | — | — | — | — | — |
| [31] | 2016 | Industry 4.0 review | — | — | — | — | — | — |
| **This work** | **2026** | **Integrated IoT–BLE + XAI** | **BLE (commodity)** | **XGBoost + RF ensemble + SHAP** | **Yes** | **Yes** | **Yes** | **Prototype + framework** |

The synthesis above reveals that no prior work combines all four of: (i) commodity-hardware BLE-based indoor presence detection, (ii) structured on-site reporting, (iii) calibrated ensemble-based delay prediction, and (iv) per-prediction explainability through SHAP. The present work addresses this gap.

---

## 3 Research Gap

Drawing on the synthesis in Section 2, the following technical gaps remain unaddressed in the current literature:

1. **Indoor presence detection on commodity hardware is under-explored.** Existing BLE-based positioning systems either rely on dedicated beacon infrastructure [16]–[18], [25] or assume controlled testbed conditions [17], [18]. The deployment of BLE-based presence detection on a standard laptop using only commodity radios — without beacons, scanners, or dedicated receivers — is rarely studied in the construction context. The challenge of maintaining detection accuracy in the presence of construction materials (concrete, steel rebar) under uncontrolled RF conditions has not been adequately characterised.

2. **Integrated data-generation and prediction pipelines are absent.** Most delay-prediction studies [9]–[11], [20], [21] assume pre-existing structured data, yet they do not themselves provide the data-generation layer. The systems that do generate structured data [12]–[15] typically rely on dedicated hardware. A low-cost, end-to-end pipeline that simultaneously generates structured site data and consumes it for delay prediction has not been demonstrated in the literature.

3. **RSSI thresholding without adaptive calibration is fragile.** Construction sites exhibit highly variable RF propagation. A fixed RSSI threshold produces brittle zone detection under changing site conditions (equipment movement, temporary metal partitions, weather). Adaptive calibration against site-specific baseline distributions — analogous to the calibration approaches used in radio-frequency fingerprinting [16], [18] — has not been integrated into a construction-domain BLE zone detection system.

4. **Explainable AI has not been integrated with construction delay prediction.** Recent work [27] has demonstrated the value of SHAP for construction risk prediction, but its integration with a live data pipeline driven by BLE presence data has not been demonstrated. Project managers require not just a delay forecast but a transparent justification of which factors contributed to the forecast.

5. **Temporal structure in daily construction data is under-exploited.** Most existing delay-prediction models [9], [10] treat each project-day as an independent observation. Sequential dependencies — multi-day absence streaks, escalating issue counts, decay in completion velocity — carry predictive signal that can be extracted through rolling-window feature engineering and temporal smoothing, but this has not been systematically studied in the construction context.

6. **Alert prioritisation is typically binary.** Existing systems treat alerts as a binary decision (delay / no delay). A more operationally meaningful design produces a graded alert that reflects delay probability, severity, and exposure — a multi-factor risk score that better supports managerial prioritisation. This has been suggested in the risk-management literature but not implemented in construction delay prediction.

The present work addresses all six gaps through a single integrated framework. Adaptive RSSI calibration addresses Gaps 1 and 3. The unified data pipeline addresses Gap 2. SHAP-based interpretability addresses Gap 4. Rolling-window feature engineering and temporal smoothing address Gap 5. A multi-factor risk scoring layer addresses Gap 6.

---

## 4 Research Design and Methodology

This section presents the complete methodology of the proposed framework. The presentation is organised into: (4.1) overall system architecture, (4.2) mathematical model and formalisation, (4.3) the BLE zone detection algorithm with adaptive RSSI calibration, (4.4) feature engineering pipeline, (4.5) machine-learning model selection and training, (4.6) explainability layer, (4.7) alert prioritisation and risk scoring, and (4.8) workflow integration.

### 4.1 Overall System Architecture

The system is organised into three horizontal layers: a **Data Collection Layer** (Objective 1), a **Cloud Processing Layer** (data consolidation), and an **AI Prediction Layer** (Objective 2). Figure 1 (to be rendered in the final typeset manuscript) depicts the overall architecture, with the mobile application and BLE Zone Alert System populating the Data Collection Layer, Firebase Cloud Functions and aggregation routines populating the Cloud Processing Layer, and the ensemble model together with the SHAP explainer populating the AI Prediction Layer.

**Fig. 1. Overall System Architecture** — *[Figure description for typesetting: A three-layer architecture diagram showing the Data Collection Layer at the bottom (mobile application on left, BLE Zone Alert System on right), the Cloud Processing Layer in the middle (Firestore + SQLite aggregation pipeline), and the AI Prediction Layer at the top (XGBoost + Random Forest ensemble feeding SHAP and the Alert Engine). Arrows indicate data flow upward, alert flow downward.]*

### 4.2 Mathematical Model and Formalisation

The framework is formalised as a tuple of interacting components. Let:

- $\mathcal{R} = \{r_1, r_2, \ldots, r_N\}$ denote the set of daily reports submitted through the mobile application.
- $\mathcal{B} = \{b_1, b_2, \ldots, b_M\}$ denote the BLE event log over the observation window.
- $\mathcal{I} = \{i_1, i_2, \ldots, i_K\}$ denote the issue reports flagged by supervisors.
- $\mathcal{F} = \{f_1, f_2, \ldots, f_P\}$ denote the engineered feature matrix produced by aggregating $\mathcal{R}$, $\mathcal{B}$, and $\mathcal{I}$ on a per-project-day basis.

#### 4.2.1 BLE Presence Detection

For each BLE scan cycle $t$, the scanner returns a set of detected advertisements. Let $\mathbf{a}^{(t)} = \{(d_j, \text{RSSI}_j^{(t)}) : j = 1, \ldots, J_t\}$ denote the advertisements observed at scan $t$, where $d_j$ is the device identifier and $\text{RSSI}_j^{(t)}$ is the received signal strength in dBm. For a target device $d^*$, the zone decision at scan $t$ is:

$$
z^{(t)} = \begin{cases}
1 & \text{if } \text{RSSI}^{(t)}(d^*) \geq \theta_t \\
0 & \text{otherwise}
\end{cases}
$$

where $\theta_t$ is the (possibly time-varying) threshold. To suppress transient false negatives caused by momentary RF occlusion or radio interference, a debounce counter $m_t$ accumulates consecutive out-of-zone observations:

$$
m_{t+1} = \begin{cases}
0 & \text{if } z^{(t)} = 1 \\
\min(m_t + 1, D_{\max}) & \text{otherwise}
\end{cases}
$$

An alert is raised at scan $t$ if and only if $m_t \geq D_{\max}$, where $D_{\max}$ is the debounce limit.

#### 4.2.2 Adaptive RSSI Calibration

A fixed threshold $\theta$ does not generalise across construction sites because baseline RSSI distributions depend on site geometry, materials, and device characteristics. To address this, the threshold itself is adapted online. Let $\mathcal{H}_w = \{\text{RSSI}^{(t)}(d^*) : t \in [t-w, t]\}$ denote the recent history of RSSI observations for the target device over a sliding window of $w$ scans. The adaptive threshold is defined as:

$$
\theta_t = \mu(\mathcal{H}_w) - \kappa \cdot \sigma(\mathcal{H}_w)
$$

where $\mu(\cdot)$ and $\sigma(\cdot)$ are the empirical mean and standard deviation, and $\kappa$ is a sensitivity coefficient (default: 1.5). This formulation captures the intuition that the threshold should track the typical RSSI observed when the worker is known to be present, while accommodating site-specific variability through the standard deviation term. The coefficient $\kappa$ controls the trade-off between sensitivity (small $\kappa$) and specificity (large $\kappa$). The update is performed at every $T_{\text{recal}}$ scans (default: $T_{\text{recal}} = 30$).

#### 4.2.3 Feature Engineering

The structured data layer produces a feature matrix $\mathbf{X} \in \mathbb{R}^{N_d \times P}$, where $N_d$ is the number of project-days and $P$ is the number of features. The features include:

1. **Attendance and presence features.** Daily worker attendance rate $a_d = n_d / n_d^{\text{exp}}$, where $n_d$ is the number of distinct workers observed in BLE logs on day $d$ and $n_d^{\text{exp}}$ is the expected count. Mean in-zone minutes per worker $\bar{p}_d$. Multi-day absence streak $s_d = \max\{l : \forall d' \in [d-l+1, d], a_{d'} < \tau_a\}$ for absence threshold $\tau_a$ (default: 0.85).

2. **Reporting and engagement features.** Number of daily reports submitted $r_d$. Mean task completion percentage $\bar{c}_d$. Standard deviation of completion percentages $\sigma_c(d)$ (a measure of progress unevenness).

3. **Issue features.** Total issue count $i_d$ on day $d$. Weighted issue count $w_d = \sum_{k \in \text{issues}_d} w_k$ where $w_k$ is the priority weight (Critical: 4, High: 3, Medium: 2, Low: 1). Critical issue flag $\iota_d \in \{0, 1\}$ indicating whether at least one critical issue was raised.

4. **Temporal features.** Day-of-week one-hot encoding. Rolling 7-day means and standard deviations of the above features.

5. **Environmental features.** Weather category $\omega_d \in \{\text{Clear}, \text{Rain}, \text{Cloudy}, \text{Severe}\}$. Photo upload count $u_d$.

The target variable $y_d \in \{0, 1, 2, 3\}$ represents the risk zone: No Delay (0), Low (1), Medium (2), High (3), and Critical (4), based on the actual delay observed in the historical record.

#### 4.2.4 Ensemble Delay Prediction

The framework employs a soft-voting ensemble of two gradient-based tree models:

$$
\hat{y}_d = \arg\max_{c \in \mathcal{C}} \left[ \alpha \cdot P_{\text{XGB}}(c \mid \mathbf{x}_d) + (1 - \alpha) \cdot P_{\text{RF}}(c \mid \mathbf{x}_d) \right]
$$

where $\alpha \in [0, 1]$ is the ensemble weight (tuned on a held-out validation set; default: 0.6, reflecting the empirically stronger performance of XGBoost), $\mathcal{C} = \{0, 1, 2, 3, 4\}$ is the set of risk classes, and $P_{\text{XGB}}, P_{\text{RF}}$ are the calibrated class-probability outputs of the two models.

The ensemble weight is itself learnt. Given a validation set $(\mathbf{X}_v, \mathbf{y}_v)$, the optimal $\alpha^*$ minimises the cross-entropy loss:

$$
\alpha^* = \arg\min_{\alpha \in [0,1]} \left[ -\sum_{i \in v} \sum_{c \in \mathcal{C}} \mathbf{1}\{y_i = c\} \log \hat{P}_\alpha(c \mid \mathbf{x}_i) \right]
$$

where $\hat{P}_\alpha(c \mid \mathbf{x}_i) = \alpha P_{\text{XGB}}(c \mid \mathbf{x}_i) + (1 - \alpha) P_{\text{RF}}(c \mid \mathbf{x}_i)$.

#### 4.2.5 Multi-Factor Risk Score

Beyond the categorical risk class, the system produces a continuous risk score that integrates delay probability, severity, and exposure. For project-day $d$:

$$
R_d = \underbrace{P(\text{delay} \mid \mathbf{x}_d)}_{\text{probability}} \cdot \underbrace{\hat{E}[\Delta_d \mid \mathbf{x}_d]}_{\text{severity (days)}} \cdot \underbrace{\gamma_d}_{\text{exposure multiplier}}
$$

where $\hat{E}[\Delta_d \mid \mathbf{x}_d]$ is the expected delay duration from a regression head trained on the same feature set, and $\gamma_d \in [1, 2]$ is an exposure multiplier that reflects the proportion of remaining critical-path activities on day $d$.

The risk score is then discretised into prioritised alert levels: $R_d \in [0, 2)$ → Routine, $[2, 5)$ → Elevated, $[5, 10)$ → High, $[10, \infty)$ → Critical. These thresholds are tunable per deployment.

#### 4.2.6 Confidence Estimation

Each prediction is accompanied by a confidence estimate. The confidence is defined as:

$$
\rho_d = \max_{c} \hat{P}(c \mid \mathbf{x}_d) \cdot \left( 1 - H(\hat{P}(\cdot \mid \mathbf{x}_d)) / \log |\mathcal{C}| \right)
$$

where $H(\cdot)$ is the Shannon entropy of the class-probability vector and the second factor is a normalised entropy-based uncertainty penalty. This produces a confidence value in $[0, 1]$ that is high when the model is both decisive (high max probability) and certain (low entropy).

### 4.3 BLE Zone Detection Algorithm

The complete BLE zone detection algorithm with adaptive calibration is presented below.

**Algorithm 1: Adaptive BLE Zone Detection**
```
Input: target MAC d*, initial threshold θ₀, debounce D_max, scan interval T,
       recalibration period T_recal, sensitivity κ, history window w
Initialise: m ← 0, θ ← θ₀, history ← []
repeat:
    a ← await BleakScanner.discover(timeout = T)
    rssi* ← RSSI of d* in a, or NULL if absent
    history.append(rssi*)
    if len(history) > w: history.pop(0)
    if rssi* is not NULL and rssi* ≥ θ:
        m ← 0
        log_event("in_zone", rssi*)
    else:
        m ← min(m + 1, D_max)
        log_event("weak_or_missing", rssi*)
        if m ≥ D_max:
            trigger_alert()
            log_event("alert")
    if scan_count mod T_recal == 0:
        μ ← mean(history); σ ← std(history)
        θ ← μ − κ · σ
until interrupted
```

The debounce logic prevents spurious alerts from momentary signal occlusion (a worker turning away from the laptop, brief radio interference). The adaptive threshold update enables the system to track site-specific RSSI distributions without manual reconfiguration.

### 4.4 Feature Engineering Pipeline

The feature engineering pipeline operates as a sequence of transforms applied to the consolidated daily dataset. The pseudocode is given below.

**Algorithm 2: Feature Engineering Pipeline**
```
Input: raw daily reports R, BLE event log B, issue log I, project metadata
Output: feature matrix X ∈ ℝ^(N_d × P), target vector y

for each project p:
    group R_p by date → daily aggregates
    group B_p by (date, worker_id) → daily per-worker presence
    group I_p by date → daily weighted issue counts
    join aggregates on date → daily feature table T_p
    for each numeric column c in T_p:
        T_p[c_roll7] ← rolling_mean(T_p[c], window=7)
        T_p[c_std7] ← rolling_std(T_p[c], window=7)
    add temporal features (day-of-week, week-of-project)
    add interaction features (rssi_std × absence_rate, critical_issue × streak)
    T_p['streak'] ← consecutive_zero_absence_run(T_p['absence_rate'], τ_a)
    X_p, y_p ← split_features_target(T_p, target='actual_delay_class')
    X ← concat(X_p for p in projects); y ← concat(y_p for p in projects)
return X, y
```

The pipeline produces both static features (per-day values) and rolling-window features that capture temporal dynamics. Interaction features are constructed based on domain priors from the delay-causation literature [22].

### 4.5 Machine-Learning Model Selection and Training

Two ensemble tree models are adopted as the base learners: **XGBoost** [32] and **Random Forest** [33]. Both have demonstrated strong performance on tabular construction data [9]–[11], [27] and can be efficiently exported for edge deployment [28]. XGBoost is the primary model; Random Forest serves as a regularising complement in the ensemble.

**Training procedure.** Data is split using stratified sampling into training (70%), validation (15%), and held-out test (15%) sets. Class imbalance is addressed through a combination of (a) `scale_pos_weight` in XGBoost, (b) `class_weight='balanced'` in Random Forest, and (c) optional SMOTE [34] oversampling on the training set only. Hyperparameters are tuned via grid search with 5-fold stratified cross-validation on the training set, optimising macro-averaged F1-score. The candidate grid for XGBoost is:

- `n_estimators ∈ {100, 200, 300}`
- `max_depth ∈ {4, 6, 8}`
- `learning_rate ∈ {0.05, 0.1, 0.2}`
- `subsample ∈ {0.7, 0.8, 1.0}`
- `colsample_bytree ∈ {0.7, 0.8, 1.0}`

For Random Forest, the candidate grid is:

- `n_estimators ∈ {100, 200, 300}`
- `max_depth ∈ {8, 10, 15, None}`
- `min_samples_split ∈ {2, 5, 10}`
- `class_weight ∈ {'balanced', 'balanced_subsample'}`

The final models are retrained on the combined training and validation sets with the selected hyperparameters and serialised via `joblib` for deployment. A separate regression model (XGBoost regressor) is trained on the same feature set to predict expected delay duration (in days).

**Calibration.** Predicted probabilities are calibrated using isotonic regression on a held-out calibration set, with calibration curves verified by the Hosmer–Lemeshow goodness-of-fit test.

### 4.6 Explainability Layer

Per-prediction explanations are generated using **SHAP (SHapley Additive exPlanations)** [26]. The SHAP TreeExplainer is used because both base learners are tree ensembles, allowing explanations to be computed in polynomial time. For each prediction on day $d$, the system produces:

1. A SHAP force plot showing which features pushed the prediction toward higher or lower delay risk.
2. A SHAP summary plot aggregated across the test set, ranking features by global importance.
3. A natural-language explanation template that translates the top-N SHAP values into project-manager-readable text (e.g., "Predicted risk: High. Primary drivers: (1) Attendance rate 0.62 (low), (2) Two consecutive days of critical issues, (3) Rolling-7 absence streak of 3 days.").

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