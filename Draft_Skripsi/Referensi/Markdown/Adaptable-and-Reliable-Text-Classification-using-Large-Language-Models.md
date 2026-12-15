# Adaptable and Reliable Text Classification using Large Language Models

- **File Asli:** `Adaptable-and-Reliable-Text-Classification-using-Large-Language-Models.pdf`
- **Penulis (Metadata PDF):** -
- **Jumlah Halaman:** 8
- **Dikonversi Pada:** 2026-12-16 00:39

---

## Halaman 1

Adaptable and Reliable Text Classification using
Large Language Models
Zhiqiang Wang, Yiran Pang, Yanbin Lin, Xingquan Zhu
Department of Electrical Engineering and Computer Science, Florida Atlantic University
Boca Raton, FL 33431, USA
{zwang2022, ypang2022, liny2020, xzhu3}@fau.edu
Abstract—Text classification is fundamental in Natural Language Processing (NLP), and the advent of Large Language Models (LLMs) has revolutionized the field. This paper introduces an
adaptable and reliable text classification paradigm, which leverages LLMs as the core component to address text classification
tasks. Our system simplifies the traditional text classification
workflows, reducing the need for extensive preprocessing and
domain-specific expertise to deliver adaptable and reliable text
classification results. We evaluated the performance of several
LLMs, machine learning algorithms, and neural network-based
architectures on four diverse datasets. Results demonstrate that
certain LLMs surpass traditional methods in sentiment analysis,
spam SMS detection, and multi-label classification. Furthermore,
it is shown that the system’s performance can be further
enhanced through few-shot or fine-tuning strategies, making
the fine-tuned model the top performer across all datasets.
Source code and datasets are available in this GitHub repository:
https://github.com/yeyimilk/llm-zero-shot-classifiers.
Index Terms—Large Language Models, Text Classification,
Natural Language Processing, Adaptive Learning, Fine-Tuning,
Chat GPT-4, Llama3.
I. INTRODUCTION
Text classification is a core task in natural language processing (NLP), with applications ranging from sentiment
analysis to question answering [1]–[3]. Traditional machine
learning (ML) methods, such as logistic regression and Naive
Bayes [4], [5], have been widely employed. However, these
approaches often require extensive labeled datasets and are
limited in adapting to unseen data or emerging categories, thus
posing challenges in dynamic real-world environments.
The emergence of large language models (LLMs) based on
Transformer architectures, such as PaLM [6], LLaMA [7], and
GPT [8], has transformed the landscape of text classification.
Unlike traditional approaches, as shown in Figure 1, which
require complex, multi-step pipelines for data preprocessing
and feature extraction, LLMs leverage their extensive pretraining to handle these tasks internally. In contrast to the more
labor-intensive traditional method, this shift reduces the need
for manual intervention and allows the models to generalize
more effectively across various domains. As illustrated in
Figure 2, the LLM-based approach condenses the workflow
into three main stages: data collection, feeding data directly
into the LLM, and receiving classification outputs.
Despite these advancements, deploying LLMs in real-world
text classification tasks still presents particular challenges. For
instance, LLMs must maintain high reliability across diverse
Fig. 1. Traditional text classification flow
Fig. 2. LLMs’ zero-shot text classification simple flow
and unpredictable environments, ensuring robustness even
when dealing with domain shifts or rare categories [9], [10].
Additionally, the responsibility of these models is increasingly
essential, as fairness, transparency, and ethical considerations
come to the forefront when implementing LLMs in decisionmaking systems [11].
In response to these challenges, we propose a novel text
classification framework that harnesses the strengths of LLMs
while addressing critical aspects of adaptability. Our framework, illustrated in Figure 3, integrates LLMs at the core of the
classification workflow, significantly simplifying the process.
It allows non-expert users to access high-performing classification systems with minimal effort, reducing the extensive
preprocessing and feature engineering traditionally required.
Our main contributions are as follows:
• This paper proposes a text classification system using
LLMs to replace traditional text classifiers. This system
simplifies the conventional text classification process,
lowering technical barriers and eliminating the need for
domain experts to perform complex preprocessing and
algorithm design. This approach is crucial for rapid
deployment and scalable applications, especially for small
businesses needing deep ML or DL expertise.
• We introduce a new performance evaluation metric, the
Uncertainty/Error Rate (U/E rate). This metric supplements traditional accuracy and F1 scores, providing a
more comprehensive evaluation of a model’s performance
under unknown or uncertain conditions and emphasizing
67
2024 IEEE International Conference on Data Mining Workshops (ICDMW)
2375-9259/24/$31.00 ©2024 IEEE
DOI 10.1109/ICDMW65004.2024.00015
2024 IEEE International Conference on Data Mining Workshops (ICDMW) | 979-8-3315-3063-1/24/$31.00 ©2024 IEEE | DOI: 10.1109/ICDMW65004.2024.00015
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 2

Proprietary Data
Public Data
Data Source
SMS
TWEETSNEWS
⋯
⋯
ECOMMERCE
Domain 
Database
Pretrained 
LLM Model
Fine-Tuning/ 
Few-Shot Learning
LLM API
Domain 
Knowledge 
Expert
Prompting
UI
Query
Advice
Classification 
Sentiment Analysis
…
Prediction 
Recommendation
Model 
Versioning
Model 
Catching
Model 
Monitoring
Model Evaluation Module
1
2
3
5
7
4
6
8
9
Non-Expert User
Text Classification Module
Adaptable and Reliable
Text Classification System
Fig. 3. Framework of our adaptable and reliable text classification system. The steps of the framework can be included as (1) collect data from the data
source to establish the domain database; (2) send domain-specific data to the pre-trained LLM model, like GPT-4, Llama-3 and so on; (3) using a few domainspecific data to do fine-tuning or few-shot learning; (4) apply the fine-tuning or few-shot learning to the pre-trained LLM model; (5) (optional) utilize domain
knowledge to set up the prompts to elevate LLM performance; (6) apply prompts in the pre-trained model; (7) evaluate the whole system’s performance; (8)
non-expert users query tasks through user interface to the system; (Tasks may include classification, sentiment analysis, prediction, recommendation and so
on. In this paper, we take the multi-class classification and sentiment analysis as examples.) (9) LLM API interacts with User interface and the pre-trained
LLM model, advising on the user interface.
the LLMs’ reliability in real-world applications.
• We compare the performance of LLMs with traditional
ML and NN models across multiple datasets. After learning from a few samples or fine-tuning, the results show
that LLMs outperform in various text classification tasks.
This finding confirms the versatility and efficiency of
LLMs.
II. BACKGROUND AND RELATED WORK
A. Traditional Text Classification Approaches
Text classification has evolved through various machine
learning (ML) methods, each with its strengths and limitations. Early rule-based approaches, such as decision trees
like C4.5 [12], were simple but prone to overfitting and
lacked flexibility. Probability-based models, such as Multinomial Naive Bayes (MNB) [13] and Hidden Markov Models
[14], improved generalization, particularly in tasks like spam
detection and speech recognition. Geometry-based methods,
including support vector machine (SVM) [15], handled highdimensional data but struggled with large datasets. Finally,
statistical methods like K-nearest neighbors (KNN) [16] and
Logistic Regression (LG) [17] provided effective solutions
but required extensive preprocessing and often faltered with
nonlinear data.
B. Deep Learning Approaches
Deep learning (DL) has become a key technology in
text classification, capable of handling complex language
features. Convolutional neural networks (CNNs) text classification models [18] capture local textual features through
convolutional layers. LSTM [19] and GRU [20], as optimized
versions of RNNs, are particularly effective in addressing
long-distance dependencies in text. [21] proposes an optical
character recognition and classification method for cigarette
laser code recognition, using a convolutional recurrent neural network to extract image features and utilizing BiLSTM for text classification. Transformer models, like BERT
[22], achieve remarkable results in various NLP tasks by
utilizing self-attention mechanisms. Specifically, the BERT
model demonstrates powerful capabilities in text classification
tasks. [23] proposes the text recognition framework Nbias
for detecting and eliminating biases, including data, corpus
construction, model development, and evaluation layers. The
dataset is collected from various fields, and a transformerbased token classification model is applied. [24] proposes a
semi-supervised generative adversarial learning method that
improves the model’s classification performance with limited
annotated data through generative adversarial networks. [25]
68
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 3

introduces a hybrid model that combines BERT, LSTM, and
Decision Templates (DT) for IMDB and Drug Review classification. However, these methods typically require substantial
data for training, often necessitating extensive datasets to
achieve optimal performance. This reliance on large training
sets can pose challenges, especially when collecting or labeling
data is difficult or impractical.
C. LLM Approaches
LLMs represent a significant advancement in the field of text
classification, building on the DL foundations that have revolutionized NLP. These models, which include notable examples
such as GPT [26], T5 [27], RWKV [28], Mamba [29], Gemini
[30], PaLM [6], Llama [7], and Claude [31], leverage massive
amounts of data and extensive training regimes to understand
and generate human-like text. Their ability to capture nuanced
language patterns and context makes them highly effective for
text classification tasks across various domains.
Recent studies have begun to explore the practical applications of LLMs in specialized fields. For instance, [32] study
the application of LLMs in sociological text classification,
demonstrating their potential in social science research. [33]
examine the performance and cost trade-offs when employing
LLMs for text classification, focusing on financial intent
detection datasets. Another study by [34] investigates the
effect of fine-tuning LLMs on text classification tasks within
legal document review, highlighting how domain-specific adjustments can enhance model performance. Furthermore, the
research identified as [35] refines LLM performance on multiclass imbalanced text classification tasks through oversampling
techniques, addressing one of the common challenges in ML.
Despite their strengths, there remains a gap in making
LLMs accessible to users without deep technical expertise.
Our system addresses this by leveraging pre-trained LLMs as
out-of-the-box classifiers that require minimal adaptation. This
system democratizes access to advanced NLP tools, offering
scalable solutions for diverse applications without the steep
learning curve typically associated with LLM deployment.
III. METHODOLOGY
A. Adaptable and Reliable System
Our proposed system integrates LLMs to refine the traditional text classification system, as illustrated in Figure 3
based on our previous work [36]. The framework of our
system presents a comprehensive strategy that capitalizes
on the strengths of LLMs while mitigating their traditional
limitations.
Initially, our system aggregates data from many sources,
either public or private. Unlike traditional ML/NN methods,
which often require extensive retraining or fine-tuning when
confronted with new data types, our LLM-based system can
effectively adapt to these varied inputs without additional
training. This versatility is one of the key strengths of our
approach.
Subsequently, the system harnesses domain-specific data
through zero-shot prompting or few-shot learning techniques
or by fine-tuning a pre-trained LLM. This adaptive phase
meticulously tailors the LLM’s capabilities to suit the target
domain’s particular linguistic features and contextual subtleties, thereby bolstering accuracy and relevance for classification tasks.
Furthermore, the involvement of domain knowledge is crucial but optional. They configure the system by establishing
customized prompts that direct the LLM toward generating
pertinent and contextually aware responses. This human-inthe-loop methodology guarantees that the system adheres to
specific domain requirements and can adeptly manage intricate
query scenarios.
Additionally, an LLM API serves as an intermediary between the model and user interface, enabling seamless realtime interactions. Through this user-friendly interface, users
without expertise can effortlessly query the system for advice,
classification results, sentiment assessments, predictions, or
recommendations based on their input.
Lastly, our system incorporates an evaluation subsystem
dedicated to continuously monitoring LLM performance. It
scrutinizes accuracy and error rates while observing model
behavior over time. Such vigilance facilitates perpetual enhancements and updates via model versioning and caching
strategies.
By amalgamating these components, our system simplifies
and elevates text classification processes in terms of adaptability and precision. It significantly diminishes reliance on
domain knowledge for complex preprocessing or algorithmic
design tasks—thereby democratizing access to cutting-edge
NLP technologies across various sectors such as e-commerce
and social media analytics.
B. Evaluation metrics
We utilized several key metrics to assess the performance of
LLMs as text classifiers. These metrics provide insights into
the accuracy, precision, recall, and stability of the LLMs in
handling classification tasks.
1) Accuracy: This metric measures the proportion of correct predictions made by the model out of all predictions. It
is calculated using the formula:
ACC = TP + TN TP + TN + FP + FN (1)
where TP is the number of true positives, TN is the number
of true negatives, FP is the number of false positives, FN is
the number of false negatives.
2) F1 Score: The F1 score is a harmonic mean of precision
and recall, providing a balance between them. It is particularly
useful when dealing with imbalanced classes.
F 1 = 2TP 2TP + FP + FN (2)
3) U/E Rate: We propose a novel metric called Uncertainty/Error Rate (U/E rate) to evaluate the stability and reliability of LLM outputs. This metric quantifies the frequency
at which an LLM either refuses to classify content or provides
69
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 4

an output deemed unrelated or beyond its capabilities. The U/E
rate is defined as:
U/E = U + E N (3)
where U is the number of uncertain outputs (e.g., refusals to
classify), E is the number of erroneous outputs (e.g., unrelated
or hallucinated results), and N is the total number of test
samples.
The U/E rate complements traditional performance metrics
by highlighting instances where LLMs exhibit behavior divergent from deterministic ML/NN models, such as refusing to
analyze content or producing hallucinated results.
By employing these evaluation metrics, we aim to provide
a multifaceted view of LLM performance that encompasses
traditional aspects like accuracy and F1 score and novel
considerations introduced by their unique operational characteristics.
IV. DATASET
Four datasets include varying lengths of text inputs (from
short tweets to longer reviews), domain-specific language usage (as seen in economic texts), diverse sentiment expressions
(ranging from public health concerns to consumer products),
and practical applications such as spam filtering, were employed to evaluate the LLMs’ adaptability and reliability in
handling text classification tasks.
A. COVID-19-related Tweets Dataset
TABLE I
COVID-19-RELATED TWEETS DATASET STATISTICS
Negative Neutral Positive Total
Train 15398 7712 18046 41156
Test 1633 619 1546 3798
The first dataset consists of tweets related to the COVID-19
pandemic, curated by [37]. As shown in Table I, it comprises
a total of 41,156 training instances and 3,798 test instances,
categorized into negative, neutral, and positive sentiments.
B. Economic Texts Dataset
TABLE II
ECONOMIC TEXTS DATASET STATISTICS
Negative Neutral 2 Positive Total
Train 483 2302 1091 3876
Test 121 576 272 969
The second dataset includes economic texts compiled by
[38], designed for sentiment analysis within the financial
domain. The dataset contains 3,876 training samples and 969
test samples distributed across negative, neutral, and positive
classes, as detailed in Table II. This dataset includes 5 levels
of sentiment, which were merged into 3 levels in this study.
TABLE III
E-COMMERCE TEXTS DATASET STATISTICS
Household Books C&A Electronics Total
Train 15449 9456 6936 8497 40338
Test 3863 2364 1734 2124 10085
C. E-commerce Texts Dataset
For multi-class classification tasks beyond binary or ternary
sentiment analysis, we utilize an e-commerce texts dataset
provided by [39]. The training set includes 40,338 instances,
while the test set contains 10,085 instances, as outlined in
Table III.
D. SMS Spam Collection Dataset
TABLE IV
SMS SPAM COLLECTION STATISTICS
Normal Spam Total
Train 3859 598 4457
Test 966 149 1115
Lastly, we incorporate an SMS Spam Collection dataset
assembled by [40] to evaluate spam detection performance.
This binary classification task involves distinguishing between
normal messages and spam with a total of 4,457 training
messages and 1,115 test messages presented in Table IV.
V. EXPERIMENTAL RESULTS
A. Experiment Setup
Our experiment setup is designed to evaluate the performance of various models across different categories, ensuring a
comprehensive analysis of the proposed methods. The models
are categorized as follows:
• Traditional ML Algorithms: This category includes
MNB, LG, RF, DT, and KNN.
• NN Architectures: We utilize advanced deep neural
network models such as RNN, LSTM, and GRU.
• Zero-shot Learning (ZSL) Models: We explore zeroshot learning capabilities using transformer-based models, including BART (facebook/bart-large-mnli) and DeBERTa (microsoft/deberta-large-mnli).
• LLMs: State-of-the-art LLMs including closed source
models: GPT-3.5(gpt-3.5-turbo-0125), GPT-4 (gpt-41106-preview), Gemini-pro, and open source models:
Llama3-8B(Llama3-8B-Instruct), Qwen-Chat(7B and
14B), and Vicuna-v1.5(7B and 13B) were assessed.
To maintain consistency in evaluation, the input processing
was standardized for all traditional ML algorithms and NN
architectures. Each model receives the same processed text
derived from a uniform raw text processing pipeline applied
to training and testing datasets. This standardization ensures
that any observed variations in performance can be attributed
more directly to the intrinsic capabilities of each model rather
than disparities in input processing.
70
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 5

Conversely, unprocessed raw text from the testing dataset
was used to fully leverage their natural language understanding abilities for zero-shot learning models and LLMs. It is
important to note that this testing dataset remains consistent
across all model types to provide a fair comparison.
In addition to these measures, we implemented a sampling
strategy for dataset selection that respects the original label
distribution within both training and test sets:
• For datasets with more than 10,000 instances in their
training set, only 10,000 instances were selected while
preserving the original label distribution proportionally
through stratified sampling.
• Similarly, for test sets with more than 800 instances, only
800 instances were chosen based on their original label
distribution.
This approach ensures that smaller datasets are fully represented while larger ones are sampled appropriately without
introducing bias or altering their inherent class distributions.
Furthermore, when configuring prompts for LLMs within
the experiments, uniformity is ensured by keeping prompts
identical across different LLMs for the same dataset. When
dealing with different datasets, a consistent core structure is
maintained within prompts—only adjusting labels and dataset
names as necessary—to minimize variability due to prompt
differences.
B. Experimental Results
Table V, VI, VII and VIII present the experimental results
for all the models. Notably, when employing few-shot strategies or fine-tuning, they are indicated by “(S)” and “(F),”
respectively.
Table V presents results for the COVID-19-related text
dataset. All models have relatively low performance except
the fine-tuned LLM model of Qwen-7B, which performed the
best in all metrics with 0.8388 in accuracy and 0.8433 F1
score and clearly provided all the answers.
Traditional algorithms show poor accuracy and F1 scores. In
contrast, NN-based models demonstrate superior performance,
with GRU leading in both ACC and F1 metrics. Among
LLMs, before fine-tuning, GPT-3.5 exhibits the highest ACC
and F1 scores, outperforming other LLMs, including GPT4, while the performance is below NN methods. However,
once the fine-tuning method was employed, the Qwen-7B(F)
outperformed all the other models, including GRU’s best
model. The best accuracy increased from 0.6913, performed
by GRU, to 0.8388, and the F1 score from 0.63332, performed
by RNN, to 0.8433.
Table VI presents results for the e-commerce product text
classification dataset. The GRU model shows the best performance among all models except for fine-tuned LLMs with
an accuracy of 0.9387 and an F1 score of 0.9383, making
it the leading model in these categories before considering
fine-tuning. This illustrates the capability of GRU to handle
sequence and context effectively, which is crucial for product
text classification. Like Table V, traditional algorithms exhibit
TABLE V
COVID-19-RELATED TWEETS SENTIMENT CLASSIFICATION
RESULTS
Model ACC(↑) F1(↑) U/E(↓)
MNB 0.4037 0.3827 -
LR 0.3875 0.3131 -
RF 0.4462 0.3633 -
DT 0.4037 0.3416 -
KNN 0.3825 0.3481 -
GRU 0.6913 0.6324 -
LSTM 0.6687 0.6312 -
RNN 0.6600 0.6332 -
BART 0.5138 0.3638 -
DeBERTa 0.5375 0.3804 -
GPT-3.5 0.5550 0.5435 0.0000
GPT-4 0.5100 0.5054 0.0000
Gemini-pro 0.5025 0.5105 0.0388
Llama-3-8B 0.5112 0.5149 0.0013
Qwen-7B 0.4913 0.4689 0.0025
Qwen-14B 0.4562 0.4569 0.0100
Vicuna-7B 0.3600 0.3403 0.0000
Vicuna-13B 0.5050 0.4951 0.0013
Gemini-pro(S) 0.4888 (-0.014) 0.4880 (-0.022) 0.0375 (-0.001)
Llama-3-8B(S) 0.5363 (+0.025) 0.5298 (+0.015) 0.0000 (-0.001)
Qwen-7B(S) 0.3900 (-0.101) 0.3519 (-0.117) 0.0150 (+0.012)
Qwen-14B(S) 0.4575 (+0.001) 0.4556 (-0.001) 0.0037 (-0.006)
Vicuna-7B(S) 0.3700 (+0.010) 0.3362 (-0.004) 0.0013 (+0.001)
Vicuna-13B(S) 0.5050 (+0.000) 0.4951 (+0.000) 0.0000 (-0.001)
Llama-3-8B(F) 0.4675 (-0.044) 0.4910 (-0.024) 0.1175 (+0.116)
Qwen-7B(F) 0.8388 (+0.348) 0.8433 (+0.374) 0.0000 (+0.000)
S: with few shot strategy; F: with fine-tuned strategy
much lower accuracy and F1 scores than NN-based models. Among LLMs, GPT-based models also show impressive
results before fine-tuning, with GPT-3.5 achieving slightly
higher metrics than GPT-4. Applying fine-tuning techniques
to LLMs such as Qwen-7B can result in superior accuracy
of 0.9713 and F1 scores of 0.9713, making these models
particularly effective for specialized tasks such as e-commerce
product text classification.
Table VII presents results for the economic texts sentiment
classification dataset. The models show a broad performance
spectrum, with the best results observed in fine-tuned LLMs.
Traditional models continue to exhibit relatively low accuracy
and F1 scores. RF performs somewhat better within this
group but remains significantly lower than advanced models
with a 0.6375 accuracy and a 0.4048 F1 score. NN-based
models perform adequately, with GRU notably achieving an
accuracy of 0.6837 and an F1 score of 0.5494. However,
their performance is outstripped by more sophisticated models.
LLM models, like GPT-4 and Gemini-pro, show significant
improvements over traditional models, with GPT-4 reaching
71
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 6

TABLE VI
E-COMMERCIAL PRODUCT TEXT CLASSIFICATION RESULTS
Model ACC(↑) F1(↑) U/E(↓)
MNB 0.2562 0.2384 -
LR 0.3825 0.2873 -
RF 0.4875 0.3958 -
DT 0.4263 0.4165 -
KNN 0.3762 0.3414 -
GRU 0.9387 0.9383 -
LSTM 0.9363 0.9398 -
RNN 0.8975 0.9010 -
BART 0.7175 0.7246 -
DeBERTa 0.6025 0.6121 -
GPT-3.5 0.9125 0.9152 0.0063
GPT-4 0.9137 0.9221 0.0088
Gemini-pro 0.8775 0.8873 0.0100
Llama-3-8B 0.9113 0.9112 0.0000
Qwen-7B 0.5850 0.6584 0.1850
Qwen-14B 0.6575 0.6843 0.0800
Vicuna-7B 0.7100 0.7164 0.0050
Vicuna-13B 0.8363 0.8503 0.0138
Gemini-pro(S) 0.8862 (+0.009) 0.8963 (+0.009) 0.0100 (+0.000)
Llama-3-8B(S) 0.9062 (-0.005) 0.9065 (-0.005) 0.0000 (+0.000)
Qwen-7B(S) 0.6737 (+0.089) 0.8226 (+0.164) 0.1812 (-0.004)
Qwen-14B(S) 0.7887 (+0.131) 0.8548 (+0.170) 0.0775 (-0.003)
Vicuna-7B(S) 0.7925 (+0.083) 0.7899 (+0.074) 0.0000 (-0.005)
Vicuna-13B(S) 0.9075 (+0.071) 0.9153 (+0.065) 0.0088 (-0.005)
Llama-3-8B(F) 0.9175 (+0.006) 0.9164 (+0.003) 0.0000 (+0.000)
Qwen-7B(F) 0.9713 (+0.386) 0.9713 (+0.313) 0.0000 (-0.185)
S: with few shot strategy; F: with fine-tuned strategy
an accuracy of 0.7638 and an F1 score of 0.7659, indicating
robust capabilities in processing complex economic texts. The
fine-tuned models Llama-3-8B(F) and Qwen-7B(F) exhibit
exceptional performance, with Qwen-7B(F) standing out for
its remarkable accuracy and F1 score improvements. It is the
only model that surpasses 80% accuracy and F1 score.
Table VIII details the SMS spam collection classification
results, showcasing a notable disparity in model effectiveness,
with fine-tuned LLMs and NN-based models outperforming
others by a wide margin. Once again, traditional models
underperform compared to NN and some LLM models, with
RF leading the traditional pack but not nearly matching the
performance of advanced models. NN-based models show
exceptionally high performance, with RNN achieving the
best results with an accuracy of 0.9725 and an F1 score
of 0.9366. For LLMs, while some models demonstrate their
high abilities in detecting spam SMS with accuracy high to
more than 90%, like GPT-4 and Qwen-14B, some models
failed in this task with accuracy lower than 0.5, like GPT3.5, Llama-3-8B, and Vicuna families which are far worse
than traditional ML methods or NN models. Notably, fineTABLE VII
ECONOMIC TEXTS SENTIMENT CLASSIFICATION RESULTS
Model ACC(↑) F1(↑) U/E(↓)
MNB 0.2600 0.2570 -
LR 0.5962 0.3055 -
RF 0.6375 0.4048 -
DT 0.4813 0.3805 -
KNN 0.5325 0.3528 -
GRU 0.6837 0.5494 0.7938
LSTM 0.6950 0.5967 0.7786
RNN 0.6550 0.4298 0.7754
BART 0.4125 0.4152 -
DeBERTa 0.4025 0.4119 -
GPT-3.5 0.6175 0.6063 0.0000
GPT-4 0.7638 0.7659 0.0000
Gemini-pro 0.7488 0.7519 0.0013
Llama-3-8B 0.7675 0.7710 0.0013
Qwen-7B 0.7550 0.7585 0.0025
Qwen-14B 0.7850 0.7860 0.0050
Vicuna-7B 0.7425 0.7250 0.0000
Vicuna-13B 0.6750 0.6735 0.0013
Gemini-pro(S) 0.6925 (-0.056) 0.7217 (-0.030) 0.0400 (+0.039)
Llama-3-8B(S) 0.7550 (-0.012) 0.7585 (-0.013) 0.0013 (+0.000)
Qwen-7B(S) 0.6837 (-0.071) 0.6900 (-0.069) 0.0288 (+0.026)
Qwen-14B(S) 0.7738 (-0.011) 0.7748 (-0.011) 0.0063 (+0.001)
Vicuna-7B(S) 0.7738 (+0.031) 0.7607 (+0.036) 0.0000 (+0.000)
Vicuna-13B(S) 0.7575 (+0.082) 0.7616 (+0.088) 0.0013 (+0.000)
Llama-3-8B 0.7913 (+0.024) 0.7796 (+0.009) 0.0000 (-0.001)
Qwen-7B(F) 0.8400 (+0.085) 0.8302 (+0.074) 0.0000 (-0.003)
S: with few shot strategy; F: with fine-tuned strategy
tuning dramatically enhances the performance of models like
Llama-3-8B(F) and Qwen-7B(F), which achieved the highest
scores in both accuracy and F1 score with the values of 0.9938
and 0.9927, with the latter reaching near-perfect accuracy and
F1 scores, highlighting the transformative power of model
adaptation.
VI. DISCUSSION
A. Prompting strategy
The effectiveness of the few-shot strategy has been previously established; however, our investigation reveals that its
influence is not uniform across different models and datasets.
In the context of Table V, five out of six models showed
only marginal performance changes when employing this
strategy. However, Qwen-7B(S) significantly underperformed
with accuracy and F1 scores dropping by over 10%. This trend
was not mirrored in Table VI, where four models marginally
improved accuracy. Contrarily, Llama-3-8B(S) experienced a
slight decrease, whereas Qwen-14B(S) notably excelled with
an increase exceeding 13%. Table VII mostly saw marginal
decreases in four out of six models, with only two showing
72
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 7

TABLE VIII
SMS SPAM COLLECTION CLASSIFICATION RESULTS
Model ACC(↑) F1(↑) U/E(↓)
MNB 0.7488 0.6376 -
LR 0.8575 0.5419 -
RF 0.8962 0.7196 -
DT 0.8287 0.6559 -
KNN 0.8237 0.6241 -
GRU 0.9675 0.9257 -
LSTM 0.9675 0.9237 -
RNN 0.9725 0.9366 -
BART 0.7137 0.4943 -
DeBERTa 0.7025 0.5630 -
GPT-3.5 0.4988 0.5601 0.0000
GPT-4 0.9463 0.9495 0.0000
Gemini-pro 0.6500 0.7395 0.0575
Llama-3-8B 0.3937 0.4426 0.0025
Qwen-7B 0.7050 0.7527 0.0013
Qwen-14B 0.9137 0.9208 0.0000
Vicuna-7B 0.2762 0.2847 0.0000
Vicuna-13B 0.4550 0.5149 0.0000
Gemini-pro(S) 0.8163 (+0.166) 0.8759 (+0.136) 0.0488 (-0.009)
Llama-3-8B(S) 0.5825 (+0.189) 0.6482 (+0.206) 0.0088 (+0.006)
Qwen-7B(S) 0.7525 (+0.047) 0.8124 (+0.060) 0.0362 (+0.035)
Qwen-14B(S) 0.8525 (-0.061) 0.8730 (-0.048) 0.0025 (+0.003)
Vicuna-7B(S) 0.5675 (+0.291) 0.6310 (+0.346) 0.0013 (+0.001)
Vicuna-13B(S) 0.6412 (+0.186) 0.6976 (+0.183) 0.0000 (+0.000)
Llama-3-8B(F) 0.9825 (+0.589) 0.9826 (+0.540) 0.0000 (-0.003)
Qwen-7B(F) 0.9938 (+0.289) 0.9937 (+0.241) 0.0000 (+0.000)
S: with few shot strategy; F: with fine-tuned strategy
minor improvements. These mixed results highlight that the
impact of few-shot learning is highly model and datasetdependent.
Table VIII, a different pattern emerged: while Qwen-7B(S)
and Qwen-14B(S) underwent marginal changes in accuracy
(4% increase and 6% decrease respectively), the other four
models achieved significant improvements, Vicuna-7B(S), notably surged by over 25%. As for U/E metrics across datasets,
there were minor variations except for specific trends within
each dataset; COVID-19-related tweets fluctuated both ways,
e-commercial product texts predominantly decreased or remained unchanged, while Spam SMS and economic texts
mostly saw increases. These observations underscore that
while few-shot strategies can be potent tools for model enhancement, their application requires careful consideration of
the interplay between model architectures and dataset nuances
to harness their potential fully.
B. Fine-tuning strategy
Our research involved fine-tuning two LLMs across four
datasets as presented in Table V, VI, VII, and VIII, with the results indicating a significant enhancement in text classification
performance. Notably, the Llama-3-8B(F) model did not show
an improvement in the COVID-19-related tweets sentiment
dataset, as presented in Table V. However, this model’s accuracy increased dramatically from 0.3937 to 0.9825 in spam
SMS detection, transitioning from one of the least effective
to one of the most proficient models, second only to Qwen7B(F).
The Qwen-7B(F) model exhibited remarkable improvements across all datasets post-fine-tuning, with accuracy improved ranging from 0.085 to 0.386, thereby establishing it as a
state-of-the-art model for these tasks. These findings highlight
the potential of fine-tuning as a pivotal strategy for optimizing
LLMs’ performance on specific text classification tasks.
More importantly, after fine-tuning, the U/E value cross
models and datasets are down to 0, except for the Llama3-8B(F) in tweet classification. This improvement in the
standardized output makes the result consistent and makes the
system more reliable.
Our results strongly advocate incorporating fine-tuning into
LLM deployment workflows to unlock their full potential in
specialized text classification scenarios.
C. Limitations
While LLMs demonstrated impressive proficiency in text
classification, our experiments also uncovered a range of
limitations when leverage LLMs as text classifiers.
• Inconsistent Output Formats: LLMs often produce
inconsistent output formats, which can disrupt the integration into systems requiring standardized results (e.g.,
JSON format). This inconsistency challenges downstream
applications that depend on structured data.
• Content Classification Restrictions: Some LLMs may
refuse to classify certain types of content due to sensitivity or processing limitations, restricting their application
scope in diverse or nuanced scenarios.
• Proprietary Model Constraints: Closed-source LLMs
can limit scalability due to API rate limits and potentially
prohibitive costs associated with high-volume usage, affecting real-time performance and accessibility.
• Hardware Demands: Utilizing LLMs, particularly larger
models, requires significant CPU and GPU resources.
This can hinder scalability and deployment in environments with limited access to high-performance computing.
• Time-intensive Processing: LLMs typically have longer
inference times, impacting real-time or high-throughput
applications. This trade-off between accuracy and efficiency is crucial for practitioners to consider.
VII. CONCLUSION AND FUTURE WORK
In conclusion, our study has demonstrated the potential of
LLMs as effective text classifiers, often surpassing traditional
ML and NN approaches. Strategic fine-tuning has proven to
be an influential method for enhancing LLMs’ domain-specific
performance.
73
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.

## Halaman 8

Our findings highlight the adaptability of LLMs in streamlining the text classification process by eliminating the need
for extensive data preprocessing. This adaptability is particularly beneficial for small businesses looking for cost-effective
solutions to integrate intelligent text classification without
the requirement for deep ML or DL expertise. By democratizing access to advanced AI technology, LLMs empower
organizations with limited resources to leverage sophisticated
NLP tools. Businesses can efficiently process user feedback,
enhance spam detection mechanisms, and automate workflows
with minimal engineering effort, demonstrating the reliable
and high-performance standards of our approach.
For future work, we aim to focus on making the system
more reliable. Directions include but are not limited to employing a secondary LLM to process initial classification results,
which could reduce U/E rates.
ACKNOWLEDGEMENTS
This study is supported by the U.S. National Science
Foundation under grant Nos. IIS-2236579, IIS-2302786 and
IOS-2430224.
REFERENCES
[1] B. Liu, Sentiment analysis and opinion mining. Springer Nature, 2022.
[2] J. Chen, Z. Gong, and W. Liu, “A dirichlet process biterm-based mixture
model for short text stream clustering,” Applied Intelligence, vol. 50, pp.
1609–1619, 2020.
[3] S. Minaee, N. Kalchbrenner, E. Cambria, N. Nikzad, M. Chenaghlu,
and J. Gao, “Deep learning–based text classification: a comprehensive
review,” ACM computing surveys (CSUR), vol. 54, no. 3, pp. 1–40, 2021.
[4] I. Sarker, “Machine learning: algorithms, real-world applications and
research directions. sn comput sci 2: 160,” 2021.
[5] W. Wang, V. W. Zheng, H. Yu, and C. Miao, “A survey of zero-shot
learning: Settings, methods, and applications,” ACM Trans. on Intelligent
Systems and Technology (TIST), vol. 10, no. 2, pp. 1–37, 2019.
[6] A. Chowdhery, S. Narang, J. Devlin, M. Bosma, G. Mishra, A. Roberts,
P. Barham, H. W. Chung, C. Sutton, S. Gehrmann et al., “Palm: Scaling language modeling with pathways,” Journal of Machine Learning
Research, vol. 24, no. 240, pp. 1–113, 2023.
[7] H. Touvron, T. Lavril, G. Izacard, X. Martinet, M.-A. Lachaux,
T. Lacroix, B. Rozi`ere, N. Goyal, E. Hambro, F. Azhar et al.,
“Llama: Open and efficient foundation language models,” arXiv preprint
arXiv:2302.13971, 2023.
[8] A. Radford, K. Narasimhan, T. Salimans, I. Sutskever et al., “Improving
language understanding by generative pre-training,” 2018.
[9] M. Bet,ianu, A. M˘alan, M. Aldinucci, R. Birke, and L. Chen, “Dallmi:
Domain adaption for llm-based multi-label classifier,” in Pacific-Asia
Conf. on Knwl. Discovery & Data Mining, 2024, pp. 277–289.
[10] Q. Yan, R. Seraj, J. He, L. Meng, and T. Sylvain, “Autocast++:
Enhancing world event prediction with zero-shot ranking-based context
retrieval,” arXiv preprint arXiv:2310.01880, 2023.
[11] X. Wu, X. Zhu, E. Baralis, R. Lu, V. Kumar, L. Rutkowski, and J. Tang,
“On computing paradigms - where will large language models be going,”
in 2024 IEEE Intl. Conference on Data Mining, 2023, pp. 1577–1582.
[12] J. R. Quinlan, C4. 5: programs for machine learning. Elsevier, 2014.
[13] S. Xu, “Bayesian na¨ıve bayes classifiers to text classification,” Journal
of Information Science, vol. 44, no. 1, pp. 48–59, 2018.
[14] L. R. Rabiner, “A tutorial on hidden markov models and selected
applications in speech recognition,” Proceedings of the IEEE, vol. 77,
no. 2, pp. 257–286, 1989.
[15] T. Joachims, Learning to classify text using support vector machines.
Springer Science & Business Media, 2002, vol. 668.
[16] G. Guo, H. Wang, D. Bell, Y. Bi, and K. Greer, “Knn model-based approach in classification,” in On The Move to Meaningful Internet Systems
2003: CoopIS, DOA, and ODBASE: OTM Confederated International
Conferences, CoopIS, DOA, and ODBASE 2003, Catania, Sicily, Italy,
November 3-7, 2003. Proceedings. Springer, 2003, pp. 986–996.
[17] A. Genkin, D. D. Lewis, and D. Madigan, “Large-scale bayesian logistic
regression for text categorization,” technometrics, vol. 49, no. 3, pp.
291–304, 2007.
[18] Y. Kim, “Convolutional neural networks for sentence classification,”
arXiv preprint arXiv:1408.5882, 2014.
[19] I. Sutskever, O. Vinyals, and Q. V. Le, “Sequence to sequence learning
with neural networks,” Advances in neural information processing
systems, vol. 27, 2014.
[20] J. Chung, C. Gulcehre, K. Cho, and Y. Bengio, “Empirical evaluation of
gated recurrent neural networks on sequence modeling,” arXiv preprint
arXiv:1412.3555, 2014.
[21] W. Zhou, L. Zheng, X. Li, Z. Yang, and J. Yi, “Clcrnet: An optical character recognition network for cigarette laser code,” IEEE Transactions
on Instrumentation and Measurement, 2024.
[22] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, “Bert: Pre-training
of deep bidirectional transformers for language understanding,” arXiv
preprint arXiv:1810.04805, 2018.
[23] S. Raza, M. Garg, D. J. Reji, S. R. Bashir, and C. Ding, “Nbias: A
natural language processing framework for bias identification in text,”
Expert Systems with Applications, vol. 237, p. 121542, 2024.
[24] N. Zhou, N. Yao, N. Hu, J. Zhao, and Y. Zhang, “Cdgan-bert: Adversarial constraint and diversity discriminator for semi-supervised text
classification,” Knowledge-Based Systems, vol. 284, p. 111291, 2024.
[25] S. Jamshidi, M. Mohammadi, S. Bagheri, H. E. Najafabadi, A. Rezvanian, M. Gheisari, M. Ghaderzadeh, A. S. Shahabi, and Z. Wu, “Effective
text classification using bert, mtm lstm, and dt,” Data & Knowledge
Engineering, p. 102306, 2024.
[26] T. Brown, B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal,
A. Neelakantan, P. Shyam, G. Sastry, A. Askell et al., “Language models are few-shot learners,” Advances in neural information processing
systems, vol. 33, pp. 1877–1901, 2020.
[27] C. Raffel, N. Shazeer, A. Roberts, K. Lee, S. Narang, M. Matena,
Y. Zhou, W. Li, and P. J. Liu, “Exploring the limits of transfer learning
with a unified text-to-text transformer,” Journal of machine learning
research, vol. 21, no. 140, pp. 1–67, 2020.
[28] B. Peng, E. Alcaide, Q. Anthony, A. Albalak, S. Arcadinho, H. Cao,
X. Cheng, M. Chung, M. Grella, K. K. GV et al., “Rwkv: Reinventing
rnns for the transformer era,” arXiv preprint arXiv:2305.13048, 2023.
[29] A. Gu and T. Dao, “Mamba: Linear-time sequence modeling with
selective state spaces,” arXiv preprint arXiv:2312.00752, 2023.
[30] G. Team, R. Anil, S. Borgeaud, Y. Wu, J.-B. Alayrac, J. Yu, R. Soricut,
J. Schalkwyk, A. M. Dai, A. Hauth et al., “Gemini: a family of highly
capable multimodal models,” arXiv preprint arXiv:2312.11805, 2023.
[31] A. Anthropic, “The claude 3 model family: Opus, sonnet, haiku,”
Claude-3 Model Card, 2024.
[32] Y. Chae and T. Davidson, “Large language models for text classification:
From zero-shot learning to fine-tuning,” Open Science Foundation, 2023.
[33] L. Loukas, I. Stogiannidis, O. Diamantopoulos, P. Malakasiotis, and
S. Vassos, “Making llms worth every penny: Resource-limited text classification in banking,” in Proceedings of the Fourth ACM International
Conference on AI in Finance, 2023, pp. 392–400.
[34] F. Wei, R. Keeling, N. Huber-Fliflet, J. Zhang, A. Dabrowski, J. Yang,
Q. Mao, and H. Qin, “Empirical study of llm fine-tuning for text
classification in legal document review,” in 2023 IEEE International
Conference on Big Data (BigData), 2023, pp. 2786–2792.
[35] N. A. Cloutier and N. Japkowicz, “Fine-tuned generative llm oversampling can improve performance over traditional techniques on multiclass
imbalanced text classification,” in 2023 IEEE International Conference
on Big Data (BigData), 2023, pp. 5181–5186.
[36] Z. Wang, Y. Pang, and Y. Lin, “Large language models are zero-shot
text classifiers,” arXiv preprint arXiv:2312.01044, 2023.
[37] G. Preda, “Covid19 tweets,” 2020. [Online]. Available:
https://www.kaggle.com/dsv/1451513
[38] P. Malo, A. Sinha, P. Korhonen, J. Wallenius, and P. Takala, “Good debt
or bad debt: Detecting semantic orientations in economic texts,” J. of
the Association for Info. Sci. & Tech., vol. 65, no. 4, pp. 782–796, 2014.
[39] Gautam, “E commerce text dataset,” 2019. [Online]. Available:
https://doi.org/10.5281/zenodo.3355823
[40] T. Almeida and J. Hidalgo, “SMS Spam Collection,” UCI Machine
Learning Repository, 2012, DOI: https://doi.org/10.24432/C5CC84.
74
Authorized licensed use limited to: UNIVERSIDADE DE SAO PAULO. Downloaded on August 02,2026 at 21:40:24 UTC from IEEE Xplore. Restrictions apply.
