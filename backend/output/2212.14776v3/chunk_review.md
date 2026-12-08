# Chunk review for 2212.14776v3.pdf

Selected title: arXiv:2212.14776v3 [cs.LG] 14 May 2023

Artifact: tracked publication recovered from bae15a2295899c350ad920f4eacdf4dad3f141f4. Canonical status: PARTIAL.

Flags are heuristics unless a human spot check confirms the defect. The exact payload and terminal newline are available in embedding_inputs.json.

## Semantic spot checks

- **Confirmed title defect.** The source title is On the Interpretability of Attention Networks. The selected document title is the arXiv side note.
- **Confirmed figure contamination.** The source page 3 values 0–200 are heatmap axes. They appear as three identical eligible narrative bodies. Block 1166 treats part of the same graphic as a mostly empty table containing dog.
- **Confirmed wrong figure links.** The main text and appendix repeat figure numbers. Chunk chunk-8a53e2433911069d7bb18ab8 describes the first error mode on page 7 but points to appendix Figure 2 on page 18 (1484). Chunks chunk-c25b5f3573c13b6216a05bfa and chunk-e300808d676969061ce10ac2 describe appendix synthetic data but point to main text Figure 3 on page 8 (1285). The page 8 Figure 3 link and the explicitly named appendix Figure 2 link match their context.
- **Code and context.** Algorithm block 1223 retains indentation of Independent-Draw. The body beginning ‘indeed more interpretable’ depends on the previous chunk for its subject.

## Automated summary

Eligible: 80. Excluded: 65. Maximum input: 3963 UTF-8 bytes. Narrative overlap: 4.05%.

- duplicate_normalized_narrative_body: 3
- figure_has_no_asset_locator: 1
- figure_has_no_canonical_caption: 1
- less_than_100_new_narrative_bytes: 16
- source_paragraph_ends_without_sentence_punctuation: 27
- starts_inside_sentence_boundary_candidate: 10
- tiny_body_under_120_bytes: 16

## Section and evidence review

### arXiv:2212.14776v3 [cs.LG] 14 May 2023

#### narrative

##### chunk-f8b54f05e03b94164ecad841 · part 1 · eligible

- Input ID: `embed-74dbad8867fba024d6da70c777d521fa2fdb3b8c2f67ba9ad8de9b843f760428`
- Source pages: 1
- Canonical block IDs: 1143
- Source lineage IDs: 1143
- Previous / next: `None` / `chunk-81e8accbe956a5a1ca8f5699`
- Related evidence: `chunk-81e8accbe956a5a1ca8f5699` (next_chunk_id, proximity), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 100 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1143[0:60]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023

Proceedings of Machine Learning Research 189, 2022 ACML 2022
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / On the Interpretability of Attention Networks

#### narrative

##### chunk-81e8accbe956a5a1ca8f5699 · part 1 · eligible

- Input ID: `embed-1ca4fa949b22a9c63742bc62d09f7447662312b7b6282729ab725e9d1c6551c7`
- Source pages: 1
- Canonical block IDs: 1145, 1146, 1147, 1148
- Source lineage IDs: 1145, 1146, 1147, 1148
- Previous / next: `chunk-f8b54f05e03b94164ecad841` / `chunk-8fc4e7318b74ac3aa5207b87`
- Related evidence: `chunk-8fc4e7318b74ac3aa5207b87` (next_chunk_id, proximity), `chunk-f8b54f05e03b94164ecad841` (previous_chunk_id, proximity), `1144` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 402 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1145[0:94], 1146[0:83], 1147[0:90], 1148[0:38]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
On the Interpretability of Attention Networks

Lakshmi Narayan Pandey∗ lnpandey.iitm@gmail.com Department of CSE, IIT Madras, Chennai, India.

Rahul Vashisht∗ rahul@cse.iitm.ac.in Department of CSE, IIT Madras, Chennai, India.

Harish G. Ramaswamy hariguru@cse.iitm.ac.in Department of CSE, IIT Madras, Chennai, India.

Editors: Emtiyaz Khan and Mehmet G¨nen
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / On the Interpretability of Attention Networks / Abstract

#### narrative

##### chunk-8fc4e7318b74ac3aa5207b87 · part 1 · eligible

- Input ID: `embed-431891109a3713ff511ba3665711c9c033e3664f6481c1a6d1ba919f5ccaf480`
- Source pages: 1
- Canonical block IDs: 1150, 1151
- Source lineage IDs: 1150, 1151
- Previous / next: `chunk-81e8accbe956a5a1ca8f5699` / `chunk-f3848aaaf8a31a2e7edd2c70`
- Related evidence: `chunk-f3848aaaf8a31a2e7edd2c70` (next_chunk_id, proximity), `chunk-81e8accbe956a5a1ca8f5699` (previous_chunk_id, proximity), `1144` (section, explicit), `1149` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1357 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1150[0:1193], 1151[0:59]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
On the Interpretability of Attention Networks
Abstract

Attention mechanisms form a core component of several successful deep learning architectures, and are based on one key idea: “The output depends only on a small (but unknown) segment of the input.” In several practical applications like image captioning and language translation, this is mostly true. In trained models with an attention mechanism, the outputs of an intermediate module that encodes the segment of input responsible for the output is often used as a way to peek into the ‘reasoning’ of the network. We make such a notion more precise for a variant of the classification problem that we term selective dependence classification (SDC) when used with attention model architectures. Under such a setting, we demonstrate various error modes where an attention model can be accurate but fail to be interpretable, and show that such models do occur as a result of training. We illustrate various situations that can accentuate and mitigate this behaviour. Finally, we use our objective definition of interpretability for SDC tasks to evaluate a few attention model learning algorithms designed to encourage sparsity and demonstrate that these algorithms help improve interpretability.

Keywords: Interpretability; Attention models; Deep Learning
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 1. Introduction

#### narrative

##### chunk-f3848aaaf8a31a2e7edd2c70 · part 1 · eligible

- Input ID: `embed-db539794694ecc9abed6862a686218a4372d410105dd270f79ade492ebf5129e`
- Source pages: 1, 2
- Canonical block IDs: 1153, 1154, 1156, 1157, 1160, 1161, blk-18, blk-20, blk-21
- Source lineage IDs: 1153, 1154, 1156, 1157, 1160, 1161, blk-18, blk-20, blk-21
- Previous / next: `chunk-8fc4e7318b74ac3aa5207b87` / `chunk-a0e76cef6b1c0360a2511def`
- Related evidence: `chunk-a0e76cef6b1c0360a2511def` (next_chunk_id, proximity), `1139` (parent_id, explicit), `1162` (parent_id, explicit), `chunk-8fc4e7318b74ac3aa5207b87` (previous_chunk_id, proximity), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2062 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1153[0:522], 1154[0:445], 1156[0:57], 1157[0:49], 1160[0:141], 1161[0:352], blk-18[0:68], blk-20[0:204], blk-21[0:141]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

Attention mechanisms Devlin et al. (2019); Seo et al. (2017); Vaswani et al. (2017); Xu et al. (2015) have had a phenomenal success in deep learning, and are used in almost every state of the art model for several tasks. In particular, machine translation, handwriting synthesis, image to text generation, audio classification, text summarization and audio synthesis tasks have shown state of the art performances using attention mechanisms Bahdanau et al. (2015); Chorowski et al. (2014); Graves (2013); Xu et al. (2015).

The intuitive idea of attention is very simple and appealing and hence easily extensible: “The output depends only on a small (but unknown) segment of the input”. There have been several works diving deep into attention models proposing variants and analysing performance. A particularly appealing (but debatable) property of attention models is that the part of the network that ‘focuses’ on a segment of the input is often easily interpretable

∗ The first two authors contributed equally to this work.

© 2022 L.N. Pandey, R. Vashisht & H.G. Ramaswamy.

in the case of both correct and wrong predictions Xu et al. (2015); Wang et al. (2016); Jain and Wallace (2019); Wiegreffe and Pinter (2019).

While there have been several subjective studies/statements on how attention is interpretable Jain and Wallace (2019); Wiegreffe and Pinter (2019), to the best of our knowledge there has been no quantitative study demonstrating the interpretability of attention. In this paper, we take a step towards defining a framework for such a quantitative study.

1.1. Contributions The contributions of this paper are listed below.

1. We define crude but quantifiable measures of interpretability on a standard image captioning task and show that standard well known attention models are indeed more interpretable than a random network.

2. We define and introduce a new type of machine learning problem/task, which we call the selective dependence classification (SDC) problem. 
```


##### chunk-a0e76cef6b1c0360a2511def · part 1 · eligible

- Input ID: `embed-d5e6ba8e830e1c4c2d2836fc5485b0b9d8072f440941acf191812f5583830d44`
- Source pages: 2
- Canonical block IDs: blk-20, blk-21, blk-22, blk-23, h-40-body, blk-24, blk-25, 1140, 1141, 1142, blk-29, 1163
- Source lineage IDs: blk-20, blk-21, blk-22, blk-23, h-40-body, blk-24, blk-25, 1140, 1141, 1142, blk-29, 1163
- Previous / next: `chunk-f3848aaaf8a31a2e7edd2c70` / `chunk-69a26664023e77add38e7693`
- Related evidence: `chunk-69a26664023e77add38e7693` (next_chunk_id, proximity), `1139` (parent_id, explicit), `1162` (parent_id, explicit), `blk-25` (parent_id, explicit), `chunk-f3848aaaf8a31a2e7edd2c70` (previous_chunk_id, proximity), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2048 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate, source_paragraph_ends_without_sentence_punctuation
- Canonical spans: blk-20[156:204], blk-21[0:243], blk-22[0:212], blk-23[0:81], h-40-body[0:116], blk-24[0:138], blk-25[0:18], 1140[0:138], 1141[0:330], 1142[0:430], blk-29[0:42], 1163[0:172]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

indeed more interpretable than a random network.

2. We define and introduce a new type of machine learning problem/task, which we call the selective dependence classification (SDC) problem. It captures the essence of problems where attention mechanisms are motivated as a reasonable solution.

3. We define a simplified attention mechanism called the Focus-Classify Attention Model (FCAM) that is apt for SDC problems. Using FCAM for SDC tasks allows for a natural and objective notion of interpretability.

4. We describe and illustrate various modes of operation of an FCAM on SDC tasks,

and example conditions under which the attention model trains well, generalises well, but has poor interpretability.

5. We experimentally analyse some variants of attention models that are designed to improve performance and interpretability via sparsity.

1.2. Related Works

Jain and Wallace (2019) and Wiegreffe and Pinter (2019) study the relationship between the attention vector α and real world explanations.

There have been links made between multiple instance learning (MIL) Maron and Lozano-P´erez (1998); Sabato and Tishby (2012) and attention models Ilse et al. (2018). Attention models are shown to be a good tool to solve MIL problems, but MIL problems do not capture the essence of attention models used in practical architectures.

Latent variable alignment Deng et al. (2018), is standard problem used in the analysis of attention models, and is used as the theoretical basis for deriving the various loss functions used in attention models via approximations of maximum likelihood. The SDC task defined in this paper can be viewed as a special case of latent variable alignment with a few extra assumptions that make the measurement of interpretability easier.

1.3. Interpretability and Attention models

In numerous NLP tasks and other domains, neural attention has emerged as a critical component of many state-of-the-art results. One primary reason for such results is often
```


##### chunk-69a26664023e77add38e7693 · part 1 · eligible

- Input ID: `embed-1e8d236f2a2d9ecfd5a9a6415c739d9229136d9808322872de178a275445ec4e`
- Source pages: 3
- Canonical block IDs: 1168, 1169, 1170, 1171, 1172, 1173, 1174, 1175, 1176
- Source lineage IDs: 1168, 1169, 1170, 1171, 1172, 1173, 1174, 1175, 1176
- Previous / next: `chunk-a0e76cef6b1c0360a2511def` / `chunk-029c74cbe5880e886080e312`
- Related evidence: `chunk-029c74cbe5880e886080e312` (next_chunk_id, proximity), `chunk-a0e76cef6b1c0360a2511def` (previous_chunk_id, proximity), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 94 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes, duplicate_normalized_narrative_body
- Canonical spans: 1168[0:1], 1169[0:2], 1170[0:2], 1171[0:2], 1172[0:3], 1173[0:3], 1174[0:3], 1175[0:3], 1176[0:3]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

0

25

50

75

100

125

150

175

200
```


##### chunk-029c74cbe5880e886080e312 · part 1 · eligible

- Input ID: `embed-a7dcf6c5fb47f7b74dbd299c93c92a49f8521710973ee33211497d1a8d460261`
- Source pages: 3
- Canonical block IDs: 1179, 1180, 1181, 1182, 1183, 1184, 1185, 1186, 1187
- Source lineage IDs: 1179, 1180, 1181, 1182, 1183, 1184, 1185, 1186, 1187
- Previous / next: `chunk-69a26664023e77add38e7693` / `chunk-118f1fc54ca4b61246c9a407`
- Related evidence: `chunk-118f1fc54ca4b61246c9a407` (next_chunk_id, proximity), `chunk-69a26664023e77add38e7693` (previous_chunk_id, proximity), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 94 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes, duplicate_normalized_narrative_body
- Canonical spans: 1179[0:1], 1180[0:2], 1181[0:2], 1182[0:2], 1183[0:3], 1184[0:3], 1185[0:3], 1186[0:3], 1187[0:3]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

0

25

50

75

100

125

150

175

200
```


##### chunk-118f1fc54ca4b61246c9a407 · part 1 · eligible

- Input ID: `embed-b8ca31d3ecf81871141eab0bbf96c86869ce328dcddb720e459b02eee4b8078a`
- Source pages: 3
- Canonical block IDs: 1190, 1191, 1192, 1193, 1194, 1195, 1196, 1197, 1198
- Source lineage IDs: 1190, 1191, 1192, 1193, 1194, 1195, 1196, 1197, 1198
- Previous / next: `chunk-029c74cbe5880e886080e312` / `chunk-8f32b67aabbbaf30f221f7ad`
- Related evidence: `chunk-8f32b67aabbbaf30f221f7ad` (next_chunk_id, proximity), `chunk-029c74cbe5880e886080e312` (previous_chunk_id, proximity), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 94 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes, duplicate_normalized_narrative_body
- Canonical spans: 1190[0:1], 1191[0:2], 1192[0:2], 1193[0:2], 1194[0:3], 1195[0:3], 1196[0:3], 1197[0:3], 1198[0:3]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

0

25

50

75

100

125

150

175

200
```


##### chunk-8f32b67aabbbaf30f221f7ad · part 1 · eligible

- Input ID: `embed-b9b308dac28e32f55b4a6eb67592b04533d3ddb325b0b1c18a42b59f679b21d3`
- Source pages: 3
- Canonical block IDs: 1200, blk-69, blk-70, 1202
- Source lineage IDs: 1200, blk-69, blk-70, 1202
- Previous / next: `chunk-118f1fc54ca4b61246c9a407` / `chunk-bfd233b1bf11f285f46162a5`
- Related evidence: `chunk-bfd233b1bf11f285f46162a5` (next_chunk_id, proximity), `1201` (parent_id, explicit), `chunk-118f1fc54ca4b61246c9a407` (previous_chunk_id, proximity), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 703 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1200[0:155], blk-69[0:79], blk-70[0:78], 1202[0:325]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

attributed to the ability of these models to attend to a specific part of the input for the downstream task. To this part, we raise the following questions

1. How can we compare the performance of attention models on a particular task?

2. How can we quantitatively measure the interpretability of attention models?

The main character in the play of the attention mechanism is the attention vector. Intuitively, the attention vector specifies which part of the input is responsible for the downstream task. In this paper we analyse the attention vector by comparing it with the ‘ideal’ selection that chooses only the relevant input segment.
```


#### list

##### 1162 · part 1 · excluded

- Input ID: `embed-a98d78523254c28e0eca6095e51c9851dd29374035b37202f8a8a7241d1cc2a4`
- Source pages: 2
- Canonical block IDs: 1162
- Source lineage IDs: 1162
- Previous / next: `None` / `None`
- Related evidence: `blk-18` (child, explicit), `blk-25` (child, explicit), `blk-29` (child, explicit), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1139 · part 1 · excluded

- Input ID: `embed-93601bc5257c5932bdede64ff3a30beff179933bfe558d08694539c80d40bdc1`
- Source pages: 2
- Canonical block IDs: 1139
- Source lineage IDs: 1139
- Previous / next: `None` / `None`
- Related evidence: `blk-20` (child, explicit), `blk-21` (child, explicit), `blk-22` (child, explicit), `blk-23` (child, explicit), `blk-24` (child, explicit), `h-40-body` (child, explicit), `blk-18` (parent_id, explicit), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1199 · part 1 · excluded

- Input ID: `embed-b540b8cfe86c7069b0a24f2405d53e9cd14bcdb106f422b9af693026a53bef48`
- Source pages: 3
- Canonical block IDs: 1199
- Source lineage IDs: 1199
- Previous / next: `None` / `None`
- Related evidence: `blk-66` (child, explicit), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1201 · part 1 · excluded

- Input ID: `embed-7c18c88feec4fb5a7845828670af2d2304ca9aed6ed87f61ff7cf499c727a1ef`
- Source pages: 3
- Canonical block IDs: 1201
- Source lineage IDs: 1201
- Previous / next: `None` / `None`
- Related evidence: `blk-69` (child, explicit), `blk-70` (child, explicit), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### figure

##### 1165 · part 1 · eligible

- Input ID: `embed-d5c04b7ef8091e82c8960c0eeae505ebc0b6b4d4cfecadeebbc3c13552a7e14e`
- Source pages: 3
- Canonical block IDs: 1165
- Source lineage IDs: 1165
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/fd0a6d48e638e32a6aef3ea5261120fbeb6b53818fc262f40b22641412966457.png
- UTF-8 bytes: 310 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

Visual description: The figure shows a photograph of a street scene with a red rectangle highlighting a dog lying on the ground. The photograph has a grid overlay with vertical and horizontal lines, and the dog is positioned near the center of the image.
```


#### table

##### 1166 · part 1 · eligible

- Input ID: `embed-b4a4d1bbf972d218e1aeb7e2f3419efb6040c47351fc1cf7abbb4169b23b88ce`
- Source pages: 3
- Canonical block IDs: 1166
- Source lineage IDs: 1166
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 457 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

Row 1: [{"text":"dog"},{"text":""}]
Row 2: [{"text":""},{"text":""},{"text":""}]
Row 3: [{"text":""},{"text":""}]
Row 4: [{"text":""}]
Row 5: [{"text":""}]
Row 6: [{"text":""}]
Row 7: [{"text":""}]
Row 8: [{"text":""}]
Row 9: [{"text":""}]
Row 10: [{"text":""}]
Row 11: [{"text":""}]
Row 12: [{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""}]
```


##### 1177 · part 1 · eligible

- Input ID: `embed-75739e8a241ec5b505a3030744bc04d2eb70206d5beb00924ede4007eb09d5bf`
- Source pages: 3
- Canonical block IDs: 1177
- Source lineage IDs: 1177
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 457 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

Row 1: [{"text":"dog"},{"text":""}]
Row 2: [{"text":""},{"text":""},{"text":""}]
Row 3: [{"text":""},{"text":""}]
Row 4: [{"text":""}]
Row 5: [{"text":""}]
Row 6: [{"text":""}]
Row 7: [{"text":""}]
Row 8: [{"text":""}]
Row 9: [{"text":""}]
Row 10: [{"text":""}]
Row 11: [{"text":""}]
Row 12: [{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""}]
```


##### 1188 · part 1 · eligible

- Input ID: `embed-a8c7c7f5298823fe6fec6f77d646970f08792224de08fc0588a43aa30d364139`
- Source pages: 3
- Canonical block IDs: 1188
- Source lineage IDs: 1188
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 457 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
1. Introduction

Row 1: [{"text":"dog"},{"text":""}]
Row 2: [{"text":""},{"text":""},{"text":""}]
Row 3: [{"text":""},{"text":""}]
Row 4: [{"text":""}]
Row 5: [{"text":""}]
Row 6: [{"text":""}]
Row 7: [{"text":""}]
Row 8: [{"text":""}]
Row 9: [{"text":""}]
Row 10: [{"text":""}]
Row 11: [{"text":""}]
Row 12: [{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""},{"text":""}]
```


#### caption

##### 1167 · part 1 · excluded

- Input ID: `embed-a968ffb9843eb0e9d6775d6bd5f3a98cfebbc3538ed1d443204cd054c5778c91`
- Source pages: 3
- Canonical block IDs: 1167
- Source lineage IDs: 1167
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 1178 · part 1 · excluded

- Input ID: `embed-1c1b43ef712093ce04073c998f60dba098c130522ae86568ade5b72d29678783`
- Source pages: 3
- Canonical block IDs: 1178
- Source lineage IDs: 1178
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 1189 · part 1 · excluded

- Input ID: `embed-5dc23c218725cabce94e8300d90a2258dca90a28966de3f8600838d3c4d475c7`
- Source pages: 3
- Canonical block IDs: 1189
- Source lineage IDs: 1189
- Previous / next: `None` / `None`
- Related evidence: `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-66 · part 1 · excluded

- Input ID: `embed-e5d3438bafd9867717ebeace9c3ada85f118f01f678c47e7ba02b531bc0fc1c9`
- Source pages: 3
- Canonical block IDs: blk-66
- Source lineage IDs: blk-66
- Previous / next: `None` / `None`
- Related evidence: `1199` (parent_id, explicit), `1152` (section, explicit), `1158` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 2. Interpretability in Image Captioning: A Case Study

#### narrative

##### chunk-bfd233b1bf11f285f46162a5 · part 1 · eligible

- Input ID: `embed-086def4f5ab54587a35dda53aa9f35a13b7f366e631ba4d2f8c04f988e9eedb5`
- Source pages: 3
- Canonical block IDs: 1204, 1205
- Source lineage IDs: 1204, 1205
- Previous / next: `chunk-8f32b67aabbbaf30f221f7ad` / `chunk-7b4cbec12a13e371cea0a367`
- Related evidence: `chunk-7b4cbec12a13e371cea0a367` (next_chunk_id, proximity), `chunk-8f32b67aabbbaf30f221f7ad` (previous_chunk_id, proximity), `1158` (section, explicit), `1203` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1575 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1204[0:1005], 1205[0:448]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
2. Interpretability in Image Captioning: A Case Study

Let us consider the image captioning task based on the sequence-to-sequence encoder decoder with the attention model in Xu et al. (2015). A convolutional neural network (CNN) is used to extract feature vectors, referred to as annotation vectors, ai ∈ Rd, where i ∈ [m] represents a segment/patch of the image. A decoder that outputs one word at a time then selectively focuses on certain patches of the image by selecting a subset of annotation vectors. The size of extracted feature vector is 14 × 14 × 512, which corresponds to m = 196 annotation vectors, each of which is a d = 512 dimensional representation of a patch of an image. For each 1 ≤ i ≤ 196, the attention mechanism generates a positive weight αi, which can be interpreted as the probability that location i is the right place to focus to generate the current word. Thus each generated word in the caption, has a 196 dimensional ‘attention vector’ α ∈ R196+ , whose values represent the part of the image the model is currently focused on.

We use the following method to measure the ‘interpretability’ of the model trained on the COCO dataset Lin et al. (2015). The image captioning model is trained only using the image and captions, but the COCO dataset also has additional metadata in the form of 80 ‘objects’ and bounding box information for every occurrence of these objects in the images. This additional information can be used for quantifying interpretability of the trained model
```


##### chunk-7b4cbec12a13e371cea0a367 · part 1 · eligible

- Input ID: `embed-b3d2d062dfb9167c286553d114d64b8af80ca55f346ef7612850475c899baf28`
- Source pages: 4
- Canonical block IDs: 1209, blk-79, blk-80
- Source lineage IDs: 1209, blk-79, blk-80
- Previous / next: `chunk-bfd233b1bf11f285f46162a5` / `chunk-1a567e7b8c2518b33591a414`
- Related evidence: `chunk-1a567e7b8c2518b33591a414` (next_chunk_id, proximity), `1210` (parent_id, explicit), `chunk-bfd233b1bf11f285f46162a5` (previous_chunk_id, proximity), `1158` (section, explicit), `1203` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1663 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1209[0:1249], blk-79[0:272], blk-80[0:29]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
2. Interpretability in Image Captioning: A Case Study

in an objective way. All the 80 objects are manually associated with a few words that are commonly used to refer to them (e.g. we associated the people class with the words man, woman, guy, boy, girl, people. Tables 2, 3 and 4 in the appendix gives words associated with different objects). Each image has typically 2 to 3 objects, and the bounding box of these objects are encoded by a 224∗224 = 50176-dimensional {0,1} vector v. The attention vector α ∈ [0,1]196 when the captioning model predicts any of the words associated with any of the objects in the image is also noted. Ideally, (an up-sampled version of) the vector α should align with the vector v associated with the bounding box of the corresponding object for good interpretability (refer appendix section C.1 for an example). The cosine of the angle between α (upsampled) and v, averaged over all occurrences of ‘object words’ output by the model on the validation set was observed to be 0.54. For comparison, the average cosine of the vector v with a random vector α that set 20 of the 196 co-ordinates at random to 1 and the rest to 0 was observed to be 0.24. The average cosine of the vector v with a vector α that sets the top 20 co-ordinates of the α vector to 1 and the rest to

0 was observed to be 0.43. These numbers in Table 1 support the idea that the attention vector α aligns significantly with the ground truth location of the relevant object, despite the training data for the model containing no location cues like bounding boxes. See Figure

1 for an illustrated example.
```


#### caption

##### 1207 · part 1 · excluded

- Input ID: `embed-d7b05fa0d7cbf200e69d2e4dd482a30424a9e9d96e224d140bcf222abb47bd99`
- Source pages: 4
- Canonical block IDs: 1207
- Source lineage IDs: 1207
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1203` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### table

##### 1208 · part 1 · eligible

- Input ID: `embed-7f39c111d97c306d44c417f1a454f9f3ee1cb73af703ad611aac4e6c9ae06d1a`
- Source pages: 4
- Canonical block IDs: 1208
- Source lineage IDs: 1208
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1203` (section, explicit)
- Asset references: none
- UTF-8 bytes: 273 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
2. Interpretability in Image Captioning: A Case Study

Row 1: [{"text":"Attention Weight"},{"text":"full"},{"text":"random 20"},{"text":"top 20"}]
Row 2: [{"text":"Average Attention"},{"text":"0.539"},{"text":"0.24"},{"text":"0.429"}]
```


#### list

##### 1210 · part 1 · excluded

- Input ID: `embed-8bfed36be532a7b9cf48ba6227ce60e5c7e9c085c244255844a3858265fefb2c`
- Source pages: 4
- Canonical block IDs: 1210
- Source lineage IDs: 1210
- Previous / next: `None` / `None`
- Related evidence: `blk-79` (child, explicit), `blk-80` (child, explicit), `1158` (section, explicit), `1203` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models

#### narrative

##### chunk-1a567e7b8c2518b33591a414 · part 1 · eligible

- Input ID: `embed-8942e8549419a2ee72612bbc841ed7b0e3ce1a2924c3315411f47a010118ae77`
- Source pages: 4
- Canonical block IDs: 1212
- Source lineage IDs: 1212
- Previous / next: `chunk-7b4cbec12a13e371cea0a367` / `chunk-cce07b3321f55565a8286088`
- Related evidence: `chunk-cce07b3321f55565a8286088` (next_chunk_id, proximity), `chunk-7b4cbec12a13e371cea0a367` (previous_chunk_id, proximity), `1158` (section, explicit), `1211` (section, explicit)
- Asset references: none
- UTF-8 bytes: 363 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1212[0:239]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models

In the example analysis in Section 2, there are several issues that make measuring the ‘interpretability’ or ‘goodness’ of the attention model ill-defined. To this end, we consider a new task motivated by the basic philosophy of attention.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models / 3.1. Selective Dependence Classiﬁcation (SDC)

#### narrative

##### chunk-cce07b3321f55565a8286088 · part 1 · eligible

- Input ID: `embed-e5dec9e007ef5e2228b5ada8e94ab695078ce68cdf3a7fd83b716386896faa2f`
- Source pages: 4, 5
- Canonical block IDs: 1214, 1215, 1216, 1218, 1219
- Source lineage IDs: 1214, 1215, 1216, 1218, 1219
- Previous / next: `chunk-1a567e7b8c2518b33591a414` / `chunk-2f4b8a5777603f937ecbe280`
- Related evidence: `chunk-2f4b8a5777603f937ecbe280` (next_chunk_id, proximity), `chunk-1a567e7b8c2518b33591a414` (previous_chunk_id, proximity), `1158` (section, explicit), `1211` (section, explicit), `1213` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2066 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1214[0:637], 1215[0:14], 1216[0:27], 1218[0:272], 1219[0:914]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models
3.1. Selective Dependence Classiﬁcation (SDC)

A selective dependence classification (SDC) problem is a k-class classification problem with a special structure on the true labelling function. The instance x ∈ Rd×m, contains m parts or segments, each of which is represented by a vector in Rd. The instance x is called a mosaic instance/image to capture the idea that it is made of many parts. One out of these m segments is called a ‘foreground’ segment, and the rest are called ‘background’ segments. A labelling function L : Rd×m → [k] labels each mosaic instance into one of k-classes. However, the output of this labelling function only uses the ‘foreground’ segment of the input.

More formally,

L([x1,x2,...,xm]) = g∗(xi∗)

where i∗ is the index of the foreground segment, and g∗ : Rd → [k] is a function that gives the true label and takes the foreground segment as input. The training data for the task is simply the collection of pairs x,y without the knowledge of foreground segment index i∗.

The labelling function has a specific structure that uses only a portion of the input for labelling any given instance. This toy problem is analogous to an image classification problem where each image is labeled only based on a small object occupying only a fraction of the pixels. The key difficulty in this problem is that the identity of the foreground segment is not known in the training data. In principle, this extra structure can be ignored and SDC can be viewed simply as a multiclass classification problem over an input domain of dimension dm, but this is clearly inefficient and we observed that any model that tries to treat this as a direct classification problem has a good training performance but perform close to random on the test set (possibly because the inherent invariance of the class label when the segments of a mosaic instance are permuted is hard to learn without encoding explicitly).
```


##### chunk-2f4b8a5777603f937ecbe280 · part 1 · eligible

- Input ID: `embed-c8d2d608100e74363e5fd5adfedca1a5cfd59a3e8cbc3d9bb98bdb6c6da36122`
- Source pages: 5
- Canonical block IDs: 1219, 1220, 1221
- Source lineage IDs: 1219, 1220, 1221
- Previous / next: `chunk-cce07b3321f55565a8286088` / `chunk-0eae7c83bfc961cf72c41d7c`
- Related evidence: `chunk-0eae7c83bfc961cf72c41d7c` (next_chunk_id, proximity), `chunk-cce07b3321f55565a8286088` (previous_chunk_id, proximity), `1158` (section, explicit), `1211` (section, explicit), `1213` (section, explicit)
- Asset references: none
- UTF-8 bytes: 953 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1219[729:914], 1220[0:206], 1221[0:394]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models
3.1. Selective Dependence Classiﬁcation (SDC)

to random on the test set (possibly because the inherent invariance of the class label when the segments of a mosaic instance are permuted is hard to learn without encoding explicitly).

For concreteness, and to make the problem well-defined, the segments of any given mosaic instance are assumed to be independently distributed, conditioned on whether the segment is foreground or background.

We let distributions D1,D2,...,Dk over Rd denote the class-conditional distribution of the foreground segments for class label y = 1,...,k, and let D0 denote the class-conditional distribution of the background segments. The generative model of a mosaic instance-label pair (X,Y ) is described as follows. Some additional details and an illustration of the SDC problem is given in the appendix.
```


##### chunk-0eae7c83bfc961cf72c41d7c · part 1 · eligible

- Input ID: `embed-0b80b2d19e1d0551f7229579dc84026b315d8c44128a9a6b9514e565b4d6fa65`
- Source pages: 5
- Canonical block IDs: 1228
- Source lineage IDs: 1228
- Previous / next: `chunk-2f4b8a5777603f937ecbe280` / `chunk-f703d406668f195a948a88bb`
- Related evidence: `chunk-f703d406668f195a948a88bb` (next_chunk_id, proximity), `chunk-2f4b8a5777603f937ecbe280` (previous_chunk_id, proximity), `1158` (section, explicit), `1211` (section, explicit), `1213` (section, explicit)
- Asset references: none
- UTF-8 bytes: 675 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1228[0:511]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models
3.1. Selective Dependence Classiﬁcation (SDC)

The SDC task is cartoon-like in nature and it is unrealistic to expect real data (e.g. image patches) to satisfy assumptions such as full label dependence on a single foreground part/segment or independence of background parts/segments. However, we argue that the SDC task is the right tool to study the various moving parts of the attention mechanism. The SDC task can enable the understanding of crucial aspects such as optimisation, generalisation and interpretability of attention models on real world data.
```


#### code

##### 1223 · part 1 · eligible

- Input ID: `embed-f8f3fd5a77cf5a5ab7cc4347a346f3da4086f32520acdc4a99578090aa4d79d0`
- Source pages: 5
- Canonical block IDs: 1223
- Source lineage IDs: 1223, 1225, 1226
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1211` (section, explicit), `1213` (section, explicit)
- Asset references: none
- UTF-8 bytes: 523 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models
3.1. Selective Dependence Classiﬁcation (SDC)
Algorithm 1 Generative Model for an Instance-Label Pair in the Selective Dependence Classification Problem

Input: Number of segments m, Base Distributions D1, . . . , Dk and D0.
i∗ = Random({1, 2, . . . , m})
y = Random({1, 2, . . . , k})
For i = 1 to m, i ≠ i∗ :
  xi = Independent-Draw(D0)
xi∗ = Independent-Draw(Dy)
Return ([x1, x2, . . . , xm], y)
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models / 3.2. Focus-Classify Attention Models (FCAM)

#### narrative

##### chunk-f703d406668f195a948a88bb · part 1 · eligible

- Input ID: `embed-05ada7100fb3ab03d0c3b9e46c2326a7754bbf5a4cd18dd92c57c53d520393ea`
- Source pages: 5, 6
- Canonical block IDs: 1230, 1233, 1234, 1236, 1237, 1241, 1242, 1238, 1235, 1240, 1239, 1243, 1244, 1245, 1246
- Source lineage IDs: 1230, 1233, 1234, 1236, 1237, 1241, 1242, 1238, 1235, 1240, 1239, 1243, 1244, 1245, 1246
- Previous / next: `chunk-0eae7c83bfc961cf72c41d7c` / `chunk-6ff353fd3b590c0d91dc82d8`
- Related evidence: `chunk-6ff353fd3b590c0d91dc82d8` (next_chunk_id, proximity), `chunk-0eae7c83bfc961cf72c41d7c` (previous_chunk_id, proximity), `1158` (section, explicit), `1211` (section, explicit), `1229` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2188 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1230[0:714], 1233[0:348], 1234[0:121], 1236[0:4], 1237[0:3], 1241[0:3], 1242[0:3], 1238[0:1], 1235[0:14], 1240[0:7], 1239[0:3], 1243[0:114], 1244[0:530], 1245[0:43], 1246[0:47]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models
3.2. Focus-Classify Attention Models (FCAM)

The SDC problem is a prime candidate for the application of the attention mechanism. The Focus-Classify Attention Model (FCAM) is an extremely simple attention model defined as follows. A ‘focus network’ scores all the segments on its chance for being a foreground segment. Ideally, only one of the segments would score high in such a model. A linear combination of the segments, weighted based on the focus network’s score is then fed to a ‘classification network’, which just attempts to classify a single d-dimensional feature vector into one of k-possible classes. One can easily see that, such a model is much simpler than a direct model that takes a full mosaic data as input, and outputs one of the classes.

More concretely, a FCAM, consists of two functions f and g, where f : Rd→R is the focus model and g : Rd→Rk is the classification model. The focus model f and the classification model g are from a family of functions F and G. In practice, F and G correspond to neural architectures. The output of the focus model forms a natural intermediate output

α(x) = Softmax([f(x1),...,f(xm)]) which is called the focus or attention vector. The entire FCAM h : Rd×m→∆k is given by:

 g

 

 

 

m

h(x) = Softmax

αj(x)xj

j=1

The weighted combination of the segments x = mj=1 αj(x)xj ∈ Rd is called the attended/aggregated input/data point.

If the FCAM is well-trained for a SDC problem, a reasonable and intuitive focus vector α(x) would have a 1 in the position corresponding to the foreground segment, and 0 everywhere else. Such a focus model would be a part of an interpretable FCAM as the focus vector would essentially point to the part of the input responsible for the output. Hence, a natural measure of interpretability is given by the fraction of mosaic instances where the focus network f scores the foreground segment higher than all the background segments,

FT[f] = E[1(f(Xm) > max(f(X1),...,f(Xm−1))]

where the segments X1,...Xm−1 are drawn i.i.d. 
```


##### chunk-6ff353fd3b590c0d91dc82d8 · part 1 · eligible

- Input ID: `embed-a685e845c2de8a4f3035e2b4cfb7e0933993ed873c174efb07c4be445cc3d931`
- Source pages: 6
- Canonical block IDs: 1244, 1245, 1246, 1247, 1248
- Source lineage IDs: 1244, 1245, 1246, 1247, 1248
- Previous / next: `chunk-f703d406668f195a948a88bb` / `chunk-bb09b116daf1eba908cbba16`
- Related evidence: `chunk-bb09b116daf1eba908cbba16` (next_chunk_id, proximity), `chunk-f703d406668f195a948a88bb` (previous_chunk_id, proximity), `1158` (section, explicit), `1211` (section, explicit), `1229` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1251 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1244[440:530], 1245[0:43], 1246[0:397], 1247[0:423], 1248[0:125]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models
3.2. Focus-Classify Attention Models (FCAM)

the focus network f scores the foreground segment higher than all the background segments,

FT[f] = E[1(f(Xm) > max(f(X1),...,f(Xm−1))]

where the segments X1,...Xm−1 are drawn i.i.d. from D0, Xm is drawn from DY with Y being drawn from the prior label distribution. FT[f] can be estimated when the side information of the foreground index is available for a held-out data set. FT[f] is an objective measure of interpretability free of subjective biases. However it is limited in scope and applies only to SDC tasks learnt using FCAM.

A FCAM with high FT gives confidence to the end-user in using α(x) as an explanation for the decision made by the model, and also indicate that the final model decision is truly made based on the relevant foreground component. Other measures of interpretability, including those based on the gradient (such as sensitivity, GradCAM Selvaraju et al. (2017) etc. ) are based on local heuristics and do not have this guarantee.

In the rest of the paper we will restrict our attention to SDC problems learnt using a FCAM model unless mentioned otherwise.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 4. Accuracy Does Not Imply Interpretability

#### narrative

##### chunk-bb09b116daf1eba908cbba16 · part 1 · eligible

- Input ID: `embed-85529322102266aa964f8e50107f639c30caef9d6950135d2a1578e4f493d3fd`
- Source pages: 6
- Canonical block IDs: 1250
- Source lineage IDs: 1250
- Previous / next: `chunk-6ff353fd3b590c0d91dc82d8` / `chunk-27cd78e8a3ab69c2225eeb68`
- Related evidence: `chunk-27cd78e8a3ab69c2225eeb68` (next_chunk_id, proximity), `chunk-6ff353fd3b590c0d91dc82d8` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 343 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1250[0:257]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability

The FCAM is trained only for maximizing accuracy (the SDC training data does not even contain the foreground segment index i∗) and hence we can only reasonably expect a welltrained FCAM to be accurate. In practice, however, trained attention models are also
```


##### chunk-27cd78e8a3ab69c2225eeb68 · part 1 · eligible

- Input ID: `embed-f5c8ec086980b53194f4a61bd10d62f26cd27c492625c52a5936193a324a32a4`
- Source pages: 7
- Canonical block IDs: 1257
- Source lineage IDs: 1257
- Previous / next: `chunk-bb09b116daf1eba908cbba16` / `chunk-8c4c2f9aaf7c7b2fd8b76899`
- Related evidence: `chunk-8c4c2f9aaf7c7b2fd8b76899` (next_chunk_id, proximity), `chunk-bb09b116daf1eba908cbba16` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 85 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1257[0:1]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability

4
```


##### chunk-8c4c2f9aaf7c7b2fd8b76899 · part 1 · eligible

- Input ID: `embed-5d12aa154f9dc2db347c6ddc66e6e7b08a5a6247b23e912259f3b3455386d9c4`
- Source pages: 7
- Canonical block IDs: 1264, 1262, 1256, 1258, 1260, 1254
- Source lineage IDs: 1264, 1262, 1256, 1258, 1260, 1254
- Previous / next: `chunk-27cd78e8a3ab69c2225eeb68` / `chunk-5b58d905e467318b0deda01d`
- Related evidence: `chunk-5b58d905e467318b0deda01d` (next_chunk_id, proximity), `chunk-27cd78e8a3ab69c2225eeb68` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 107 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1264[0:3], 1262[0:3], 1256[0:1], 1258[0:2], 1260[0:3], 1254[0:1]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability

0.0

4.7

0

X2

9.4

6
```


##### chunk-5b58d905e467318b0deda01d · part 1 · eligible

- Input ID: `embed-1ec8db9ded7364832ca1c791387b25c5451a8d447faf2d40b2bd7c6cabc6f726`
- Source pages: 7
- Canonical block IDs: 1275, 1274, 1273, 1276, 1271, 1269, 1267
- Source lineage IDs: 1275, 1274, 1273, 1276, 1271, 1269, 1267
- Previous / next: `chunk-8c4c2f9aaf7c7b2fd8b76899` / `chunk-ab54c1162b01fafddf13344e`
- Related evidence: `chunk-ab54c1162b01fafddf13344e` (next_chunk_id, proximity), `chunk-8c4c2f9aaf7c7b2fd8b76899` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 104 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1275[0:1], 1274[0:1], 1273[0:1], 1276[0:2], 1271[0:1], 1269[0:1], 1267[0:1]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability

4

2

0

X2

2

4

6
```


##### chunk-ab54c1162b01fafddf13344e · part 1 · eligible

- Input ID: `embed-3ed2f1732998f313e6e0ca22f6dcf8c3cb18476f06ba697b3d6ec7220ca0366a`
- Source pages: 7
- Canonical block IDs: 1278, 1279, 1280
- Source lineage IDs: 1278, 1279, 1280
- Previous / next: `chunk-5b58d905e467318b0deda01d` / `chunk-8a53e2433911069d7bb18ab8`
- Related evidence: `chunk-8a53e2433911069d7bb18ab8` (next_chunk_id, proximity), `chunk-5b58d905e467318b0deda01d` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 815 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1278[0:237], 1279[0:145], 1280[0:337]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability

over a scatter plot of points from the base distributions D0,D1,D2 and D3. (b) Decision boundaries of the trained classification model g overlaid with a scatter plot of the attended input x with the focus model f illustrated in part (a).

assumed to be interpretable, and the output of the focus module (or an equivalent object) is often used as an ‘explanation’ for the class output.

In this section, we ask a natural question “Do accurate FCAMs focus correctly?”. We show three distinct modes (which we call error modes) in which accurate FCAMs fail to do so. All the examples in this section are constructed using synthetic examples of D0,D1,...,Dk with base dimension d = 2 for easy visualization of the failure modes.
```


#### table

##### 1252 · part 1 · eligible

- Input ID: `embed-0bb66e2fcea339a5aea5a4e266e95b9b58f1e724e49393954e643b1c3537d09a`
- Source pages: 7
- Canonical block IDs: 1252
- Source lineage IDs: 1252
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 219 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability

Row 1: [{"text":""},{"text":"\nbg"}]
Row 2: [{"text":""}]
Row 3: [{"text":""}]
Row 4: [{"text":""},{"text":""},{"text":""},{"text":""}]
```


##### 1259 · part 1 · excluded

- Input ID: `embed-f4c96ca4feed86db5789ebe7b3c168e995f33c30dd1c1a5381195d03906b97f9`
- Source pages: 7
- Canonical block IDs: 1259
- Source lineage IDs: 1259
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### 1265 · part 1 · excluded

- Input ID: `embed-eb5e51afc7d54ddc5b8a5ac8ca960dba9ebe464263aff392d8f547cf8b1ead8f`
- Source pages: 7
- Canonical block IDs: 1265
- Source lineage IDs: 1265
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

#### caption

##### 1253 · part 1 · excluded

- Input ID: `embed-35e5baa208776e11049334b5a8c3f699aa3e45575a932174e234a1c10485ad33`
- Source pages: 7
- Canonical block IDs: 1253
- Source lineage IDs: 1253
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 1266 · part 1 · excluded

- Input ID: `embed-d90c0841ae2291a5732c81ef7d73fc08e33effa26aed41313c989f44817a454d`
- Source pages: 7
- Canonical block IDs: 1266
- Source lineage IDs: 1266
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-136 · part 1 · excluded

- Input ID: `embed-fe78b9a4505771af67140d1212d4304b67782234212ab6ffc874b463f3b9a5bc`
- Source pages: 7
- Canonical block IDs: blk-136
- Source lineage IDs: blk-136
- Previous / next: `None` / `None`
- Related evidence: `1277` (parent_id, explicit), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### list

##### 1277 · part 1 · excluded

- Input ID: `embed-527cd5aab2c9c423e06b6b4489d18324fd03205aff1ae49867045ca77f9a72f1`
- Source pages: 7
- Canonical block IDs: 1277
- Source lineage IDs: 1277
- Previous / next: `None` / `None`
- Related evidence: `blk-136` (child, explicit), `1158` (section, explicit), `1249` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 4. Accuracy Does Not Imply Interpretability / 4.1. First Error Mode

#### narrative

##### chunk-8a53e2433911069d7bb18ab8 · part 1 · eligible

- Input ID: `embed-35086cae4de53d63da90570742cb40a29e6b01f7a078a587edacf025808c0739`
- Source pages: 7
- Canonical block IDs: 1282, 1283
- Source lineage IDs: 1282, 1283
- Previous / next: `chunk-ab54c1162b01fafddf13344e` / `chunk-75dcd5865a843350af929aca`
- Related evidence: `1484` (explicit_reference, explicit), `chunk-75dcd5865a843350af929aca` (next_chunk_id, proximity), `chunk-ab54c1162b01fafddf13344e` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1689 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1282[0:1238], 1283[0:342]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.1. First Error Mode

Figure 2(a) shows an example of scatter plot samples from base distributions D0,D1,D2 and D3 with base dimension d = 2 and number of foreground classes k = 3. Mosaic instances are created using Algorithm 1 as discussed in section 3.1. Consider a focus network in FCAM given by f(x1,x2) = x1 + x2. This focus network gives the foreground segment a higher score than a background segment when the class label is y = 1 or y = 3 (corresponding to the blue and green points scoring higher than the red points in the focus model f). However, when y = 2, the background segment is likely to get a higher score (corresponding to the observation that several orange points score lower than some red points in the focus model f). This results in the distribution of attended input mj=1 αj(x)xj to be similar to D1 or D3 when y = 1,3, but when y = 2 the attended input distribution is skewed significantly. The focus network effectively mistakes one of the foreground classes as the background, but there still exists a simple linear multi-class classifier which can classify the attended input with full accuracy. (See Figure 2(b)). This FCAM model would thus have 100% accuracy but only about 67% interpretability or FT (discussed in section 3.2).

The focus model f and classification model g illustrated in Figures 2(a) and 2(b) are obtained by training an FCAM corresponding to linear models for F and G on an SDC task with 200 mosaic training points, each having m = 9 segments. This shows that, while there clearly exist linear functions f,g, that achieve 100% FT and 100% accuracy, SGD
```


##### chunk-75dcd5865a843350af929aca · part 1 · eligible

- Input ID: `embed-093834142ac475a26185455512a92c0f2cb498897ed498f414c45b55255e4c15`
- Source pages: 8
- Canonical block IDs: 1296
- Source lineage IDs: 1296
- Previous / next: `chunk-8a53e2433911069d7bb18ab8` / `chunk-8766901785ad605b22becd1b`
- Related evidence: `chunk-8766901785ad605b22becd1b` (next_chunk_id, proximity), `chunk-8a53e2433911069d7bb18ab8` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 418 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1296[0:311]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.1. First Error Mode

optimisation does not guarantee that this solution is reached. Using the trained f as an insight into why a mosaic instance x is labelled as a certain class by the trained FCAM using α(x) is thus not always helpful. (e.g. it might say the reason an image is classified as dog is because of a patch of blue sky.)
```


#### figure

##### 1285 · part 1 · eligible

- Input ID: `embed-859ece23e14ef4b7fd14da6f71094ca0069310cc8dbc1bf37189d81b9a4d782f`
- Source pages: 8
- Canonical block IDs: 1285, 1286, 1294, 1293, 1292, 1290, 1287, 1289
- Source lineage IDs: 1285, 1286, 1294, 1293, 1292, 1290, 1287, 1289
- Previous / next: `None` / `None`
- Related evidence: `blk-152` (caption_id, explicit), `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/37d420855695197d33ae4ec8ff9506220b7076743a23e6b138b3d8c0bad9044a.png, s3://odl-parser-images-prod-445567096027/images/37d420855695197d33ae4ec8ff9506220b7076743a23e6b138b3d8c0bad9044a.png
- UTF-8 bytes: 375 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.1. First Error Mode
Figure 3: Second Error mode illustration. (a) Trained focus model f overlaid on scatter plot of the base distributions. (b) Decision boundary of the trained classiﬁcation model g overlaid on a scatter plot of the attended data x̃.

Verified source labels: ["X2","X1"]
```


#### paragraph

##### 1294 · part 1 · excluded

- Input ID: `embed-8cad7c5ee4d21ff3ebb4dbf8097f467ba3b670bd1c7eeecd48681902de3d1e8c`
- Source pages: 8
- Canonical block IDs: 1294
- Source lineage IDs: 1294
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1293 · part 1 · excluded

- Input ID: `embed-683ca4bc7a29870e3abfdde5acd1b7c49780be896ea0c69e3408daf149683f09`
- Source pages: 8
- Canonical block IDs: 1293
- Source lineage IDs: 1293
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1292 · part 1 · excluded

- Input ID: `embed-5ee3e77669ab3289039d5e84e6847a5c7f933bf8a69db1e2ed066340bd28cc1a`
- Source pages: 8
- Canonical block IDs: 1292
- Source lineage IDs: 1292
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1290 · part 1 · excluded

- Input ID: `embed-0be945fb88d10f1777f6513d2dbbf3ae427364bb1cc2a96b9f746295062717f8`
- Source pages: 8
- Canonical block IDs: 1290
- Source lineage IDs: 1290
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1289 · part 1 · excluded

- Input ID: `embed-5934476c50d8a149bd39181723e49d8e2a43a19196211783004fa8a01ad0421e`
- Source pages: 8
- Canonical block IDs: 1289
- Source lineage IDs: 1289
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### table

##### 1286 · part 1 · excluded

- Input ID: `embed-2af6b3d5ca55ce1dec915ffecccda042d00f522874ad65615b1ff93e2aaa0e15`
- Source pages: 8
- Canonical block IDs: 1286
- Source lineage IDs: 1286
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### caption

##### 1287 · part 1 · excluded

- Input ID: `embed-1fa189faf8d2f1eecb06ff5fdec9516f64cdccd13d437bc789da6ac9caedbfdc`
- Source pages: 8
- Canonical block IDs: 1287
- Source lineage IDs: 1287
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-152 · part 1 · excluded

- Input ID: `embed-202e5c82fd9275a3ca293f40f1e700460f3d7f2df71219eafe29c181588a51fb`
- Source pages: 8
- Canonical block IDs: blk-152
- Source lineage IDs: blk-152
- Previous / next: `None` / `None`
- Related evidence: `1295` (parent_id, explicit), `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### list

##### 1295 · part 1 · excluded

- Input ID: `embed-eae1c1442e50c4b5760607dc6b998813da65e3d0e3a8dae13357424f6cadf829`
- Source pages: 8
- Canonical block IDs: 1295
- Source lineage IDs: 1295
- Previous / next: `None` / `None`
- Related evidence: `blk-152` (child, explicit), `1158` (section, explicit), `1249` (section, explicit), `1281` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 4. Accuracy Does Not Imply Interpretability / 4.2. Second Error Mode

#### narrative

##### chunk-8766901785ad605b22becd1b · part 1 · eligible

- Input ID: `embed-c638fe36a185ccde6ee05f68e964dc1ceed60883553a09a2ba96eb1c00198afc`
- Source pages: 8
- Canonical block IDs: 1298, 1299, 1300
- Source lineage IDs: 1298, 1299, 1300
- Previous / next: `chunk-75dcd5865a843350af929aca` / `chunk-c06c2f303ab4aaa2033c471d`
- Related evidence: `1285` (explicit_reference, explicit), `chunk-c06c2f303ab4aaa2033c471d` (next_chunk_id, proximity), `chunk-75dcd5865a843350af929aca` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit), `1297` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1038 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1298[0:290], 1299[0:322], 1300[0:307]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.2. Second Error Mode

With simple hypotheses class F and G for the focus and classification network, it is possible there exists no good focus model or classification model individually, but an accurate FCAM model can be achieved by a ‘wrong’ f and ‘wrong’ g, thus effectively the two wrongs righting each other.

Figure 3 illustrates such an example (with d = 2 and k = 3) where both F and G are linear models. It can be clearly seen that there exists no linear separator separating the background from the foreground. However the focus model f and classification model g illustrated in Figure 3 constitute an accurate attention model.

The FCAM illustrated in the Figure 3(a,b) (got by training on 200 mosaic training points with m = 9 segments) achieves 100% accuracy but only about 67% FT. The reason however is different from that of the first error mode: a focus net with 100% FT simply cannot be represented using a linear architecture F.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 4. Accuracy Does Not Imply Interpretability / 4.3. Third Error Mode

#### narrative

##### chunk-c06c2f303ab4aaa2033c471d · part 1 · eligible

- Input ID: `embed-c39c17b828d0ad8c5b6586466271adf28c7e28f1e7263c62f672e9bc2852bc31`
- Source pages: 8
- Canonical block IDs: 1302
- Source lineage IDs: 1302
- Previous / next: `chunk-8766901785ad605b22becd1b` / `chunk-c17b77f7339b3417628effb0`
- Related evidence: `chunk-c17b77f7339b3417628effb0` (next_chunk_id, proximity), `chunk-8766901785ad605b22becd1b` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 753 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1302[0:645]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.3. Third Error Mode

One other potential error mode that can result in an accurate but non-interpretable attention model is when the classification network is powerful enough to classify the attended input x = mj=1 αj(x)xj even when the focus model is close to its initial parameter, where it is effectively a constant, resulting in αj(x) = m1 for all j and x. In Figure 4(a), we give such an example, with d = 2,k = 6. There clearly exists a good focus and classification network, even if F and G are linear models. But there is no strict necessity for the focus model to be particularly good, as even with a focus function f that is identically zero (which results
```


##### chunk-c17b77f7339b3417628effb0 · part 1 · eligible

- Input ID: `embed-9a26bfcab17b171f99708519d6f6326e004a8dcc86f67317ab7d4de2231d3167`
- Source pages: 9
- Canonical block IDs: 1314, 1315, 1316
- Source lineage IDs: 1314, 1315, 1316
- Previous / next: `chunk-c06c2f303ab4aaa2033c471d` / `chunk-0a8e2e5422c207fe53818b79`
- Related evidence: `chunk-0a8e2e5422c207fe53818b79` (next_chunk_id, proximity), `chunk-c06c2f303ab4aaa2033c471d` (previous_chunk_id, proximity), `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1575 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1314[0:116], 1315[0:799], 1316[0:547]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.3. Third Error Mode

in αj(x) = 1/m for all x,j), the resulting attended/aggregated input can be separated by a classification network g.

Figure 4(a,b) illustrate the trained focus (with scatter plot samples from the base data) and classification net (with a scatter plot of the attended data using the trained focus net), on a simulated SDC task with 200 mosaic training points, each having 9 segments. The FCAM used a linear model for F and a 2-layer ReLU network for G. The FCAM model as a whole is accurate, but the trained focus model chooses to focus on a background segment over foreground segment when the class label is y = 1,2,3 (corresponding to blue, orange and green points in Figure 4(a)). This happens even though there exists a simple good focus model (e.g f(x1,x2) = −x1), because the classification model g learns to distinguish the attended input x based on the class label y, even before a good focus model is learnt.

The optimisation/training dynamics of the three illustrations for the error modes are given in Figure 5(a,b,c). In all three cases the FCAM eventually converges to a model with 100% accuracy and about 70% FT. The convergence under the first error mode was observed to be much slower than the other two modes. We believe these three modes (or a combination of these) to be the main error modes that cause an accurate attention model to still be non-interpretable. Investigating other modes under which this can happen is a direction of future work.
```


#### figure

##### 1305 · part 1 · eligible

- Input ID: `embed-6c72366b4f42241ee2353f19702e27e1e6bfe274020a2e958f5473f527d62032`
- Source pages: 9
- Canonical block IDs: 1305, 1306, 1312, 1311, 1310, 1308, 1307
- Source lineage IDs: 1305, 1306, 1312, 1311, 1310, 1308, 1307
- Previous / next: `None` / `None`
- Related evidence: `blk-168` (caption_id, explicit), `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/73224029ba7861339d3fa0340395c522fb593759c0b80c41bc2997fed606f535.png, s3://odl-parser-images-prod-445567096027/images/73224029ba7861339d3fa0340395c522fb593759c0b80c41bc2997fed606f535.png
- UTF-8 bytes: 367 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
4. Accuracy Does Not Imply Interpretability
4.3. Third Error Mode
Figure 4: Third Error mode illustration. (a) Trained focus model f overlaid on a scatter plot of the base distributions. (b) Decision boundary of the trained classiﬁcation model g with scatter plot of the attended data x̃.

Verified source labels: ["X2","X1"]
```


#### paragraph

##### 1312 · part 1 · excluded

- Input ID: `embed-47786933b6cd0649f70c310014fed13ada158687c8be86aae9014e1b7d50b96f`
- Source pages: 9
- Canonical block IDs: 1312
- Source lineage IDs: 1312
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1311 · part 1 · excluded

- Input ID: `embed-3a485c9a0d4f740a94ff7f46f7eb56e86f04cccc34933b296f46ea3c37996066`
- Source pages: 9
- Canonical block IDs: 1311
- Source lineage IDs: 1311
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1310 · part 1 · excluded

- Input ID: `embed-a3f0fdbf3b75ca85f9e341517aef11b4e42448d4af499f300a8609f42f951a96`
- Source pages: 9
- Canonical block IDs: 1310
- Source lineage IDs: 1310
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1308 · part 1 · excluded

- Input ID: `embed-e9618166d9a50a9412fa85fb5fa3d32c5495ce17275e8265eb69841d159590f9`
- Source pages: 9
- Canonical block IDs: 1308
- Source lineage IDs: 1308
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1307 · part 1 · excluded

- Input ID: `embed-606e9a1fc2f319f210fa6be0829653f1016f56ef3cf64ca7e8624dfaca3ad958`
- Source pages: 9
- Canonical block IDs: 1307
- Source lineage IDs: 1307
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### table

##### 1306 · part 1 · excluded

- Input ID: `embed-8c66a9a06e62f7e6d5f7756f97d67931936bb806cccd0b7ea39c3b9098acf95d`
- Source pages: 9
- Canonical block IDs: 1306
- Source lineage IDs: 1306
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### list

##### 1313 · part 1 · excluded

- Input ID: `embed-097ab923da371cf0998d359ff202e23e79c32b5959e3d40d8a52f75d457a9f92`
- Source pages: 9
- Canonical block IDs: 1313
- Source lineage IDs: 1313
- Previous / next: `None` / `None`
- Related evidence: `blk-168` (child, explicit), `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-168 · part 1 · excluded

- Input ID: `embed-40cab73dc562e46cad8fb17ddb4563fa41873f215f1b04fd4498c84e659e7b8d`
- Source pages: 9
- Canonical block IDs: blk-168
- Source lineage IDs: blk-168
- Previous / next: `None` / `None`
- Related evidence: `1313` (parent_id, explicit), `1158` (section, explicit), `1249` (section, explicit), `1301` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 5. Architectures And Loss functions for Interpretability

#### narrative

##### chunk-0a8e2e5422c207fe53818b79 · part 1 · eligible

- Input ID: `embed-3baff6c15f186afa23add46cc9c57011954f126208109375e9501c1a5af7d4eb`
- Source pages: 9, 10
- Canonical block IDs: 1318, 1319, 1357, 1331, 1344, 1360, 1363, 1358, 1332
- Source lineage IDs: 1318, 1319, 1357, 1331, 1344, 1360, 1363, 1358, 1332
- Previous / next: `chunk-c17b77f7339b3417628effb0` / `chunk-e21e4a3d295c567d6b732417`
- Related evidence: `chunk-e21e4a3d295c567d6b732417` (next_chunk_id, proximity), `chunk-c17b77f7339b3417628effb0` (previous_chunk_id, proximity), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 759 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1318[0:412], 1319[0:173], 1357[0:3], 1331[0:3], 1344[0:3], 1360[0:9], 1363[0:9], 1358[0:15], 1332[0:15]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
5. Architectures And Loss functions for Interpretability

We have seen various error modes where an FCAM model is accurate, but not interpretable. This brings us to a practical question of ‘what changes to the architecture/model/objective can be made to improve the interpretability without sacrificing the accuracy of the model?’. As the identity of the foreground segment is not known in the training data, any such modification will have to be based on other signals.

One common approach studied in attention mechanisms, usually with a view towards increasing accuracy Zhang et al. (2019), is to enforce sparsity constraints on the attention

100

100

100

FTPT FFPT

FTPF FFPF

data percentage

data percentage
```


##### chunk-e21e4a3d295c567d6b732417 · part 1 · eligible

- Input ID: `embed-d1610dd4cf841d568fa50a4d005f33252446df64a3135891153767b73411c202`
- Source pages: 10
- Canonical block IDs: 1355, 1329, 1342, 1327, 1353, 1340, 1348, 1322, 1335, 1351, 1325, 1338
- Source lineage IDs: 1355, 1329, 1342, 1327, 1353, 1340, 1348, 1322, 1335, 1351, 1325, 1338
- Previous / next: `chunk-0a8e2e5422c207fe53818b79` / `chunk-e573b059b60d3f7b35cf0711`
- Related evidence: `chunk-e573b059b60d3f7b35cf0711` (next_chunk_id, proximity), `chunk-0a8e2e5422c207fe53818b79` (previous_chunk_id, proximity), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 188 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1355[0:2], 1329[0:2], 1342[0:2], 1327[0:1], 1353[0:1], 1340[0:1], 1348[0:8], 1322[0:8], 1335[0:8], 1351[0:12], 1325[0:12], 1338[0:12]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
5. Architectures And Loss functions for Interpretability

50

50

50

0

0

0

0 50 100

0 50 100

0 50 100

no of epochs

no of epochs

no of epochs
```


##### chunk-e573b059b60d3f7b35cf0711 · part 1 · eligible

- Input ID: `embed-07019fe7d7e6ea801f45feabec6f2a343e0fd566cd249432de13b60eb59431b3`
- Source pages: 10
- Canonical block IDs: 1366, 1367, 1368, 1369, 1370, 1371, 1373, 1374
- Source lineage IDs: 1366, 1367, 1368, 1369, 1370, 1371, 1373, 1374
- Previous / next: `chunk-e21e4a3d295c567d6b732417` / `chunk-0247e94e538bde4b153dacca`
- Related evidence: `chunk-0247e94e538bde4b153dacca` (next_chunk_id, proximity), `chunk-e21e4a3d295c567d6b732417` (previous_chunk_id, proximity), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2096 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1366[0:411], 1367[0:350], 1368[0:385], 1369[0:237], 1370[0:206], 1371[0:13], 1373[0:1], 1374[0:359]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
5. Architectures And Loss functions for Interpretability

vector α. This seems like an intuitive choice, as forcing the network to always choose only one (or a few) out of the m segments could force the focus model to give maximum score to the foreground segment. Indeed, in our preliminary experiments we discovered the following. The attention vector α(x) is non-sparse in most situations where the focus model is incorrect, but the FCAM model as a whole is accurate.

We test the impact of the following modification to the loss function, where we add an entropy regulariser λEnt(α(x)) term to the standard cross-entropy loss. The entropy function Ent(α(x)) has the least value when the attention vector is sparse. The hyperparameter λ is chosen to balance the sparsity regulariser and the cross entropy loss function.

Another approach that can be followed to introduce sparsity in the attention vector α is to use activation functions other than softmax which results in sparse probability distribution such as sparsemax Duchi et al. (2008); Martins and Astudillo (2016); Laha et al. (2018), spherical softmax Ollivier (2013); Vincent et al. (2015); de Br´ebisson and Vincent (2016); Laha et al. (2018).

Sparsemax function gives the Euclidean projection of input vector z on to the probability simplex, thus resulting in sparse posterior distribution. Sparsemax is defined as ρ(z) = argminp∈∆k ||p − z||2 where ∆k is the probability simplex.

Spherical softmax is a spherical alternative to softmax activation and also produces sparse probability distribution when most of its components zi are close to zero. Spherical softmax is defined as ρi(z) =

zi2 m i=1 zi2

.

We also consider the hard attention mechanism Mnih et al. (2014); Xu et al. (2015), which chooses a single patch j at random with probability αj(x) instead of an additive combination. In training, this corresponds to weighting the log loss of g on (xj,y) by αj(x). In the prediction phase, the patch j∗ = argmaxj αj(x) is fed to the classification network g. 
```


##### chunk-0247e94e538bde4b153dacca · part 1 · eligible

- Input ID: `embed-3f0b0ab078f5ef8a64d205a0086e38f563ff02f5d4ca089199197845513b0386`
- Source pages: 10
- Canonical block IDs: 1374
- Source lineage IDs: 1374
- Previous / next: `chunk-e573b059b60d3f7b35cf0711` / `chunk-a3bc5dca916061eaa3a250aa`
- Related evidence: `chunk-a3bc5dca916061eaa3a250aa` (next_chunk_id, proximity), `chunk-e573b059b60d3f7b35cf0711` (previous_chunk_id, proximity), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 474 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1374[171:544]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
5. Architectures And Loss functions for Interpretability

combination. In training, this corresponds to weighting the log loss of g on (xj,y) by αj(x). In the prediction phase, the patch j∗ = argmaxj αj(x) is fed to the classification network g. Training the classification network is about a factor m costlier with hard attention than soft attention, as each mosaic data point (X,y) corresponds to m data points (x1,y),...,(xm,y).
```


##### chunk-a3bc5dca916061eaa3a250aa · part 1 · eligible

- Input ID: `embed-4f64ad979f6f63d5ea17746fd09f6411cfcfd1f0f04f284b678cba413ba11849`
- Source pages: 11
- Canonical block IDs: 1383, 1384, 1385
- Source lineage IDs: 1383, 1384, 1385
- Previous / next: `chunk-0247e94e538bde4b153dacca` / `chunk-26b8bb13c45f736e72180a10`
- Related evidence: `chunk-26b8bb13c45f736e72180a10` (next_chunk_id, proximity), `chunk-0247e94e538bde4b153dacca` (previous_chunk_id, proximity), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 722 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1383[0:70], 1384[0:87], 1385[0:459]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
5. Architectures And Loss functions for Interpretability

Table 2: Performance on CIFAR-SDC Dataset: Standard FCAM and variants.

Another architectural effect that we study has to do with the layers at which the input

is averaged. In practical attention models, the input fed to the classification model is m i=1 αi(x)φ(xi), where φ is the feature mapping corresponding to the last layer (or the last convolutional layer Xu et al. (2015)) of the focus network. In our analysis till now, we had just set φ(x) = x (or the zeroth layer output) for simplicity, but most of the analysis can be extended to the version where φ(x) is the output of a hidden layer in the focus network.
```


#### heading

##### 1345 · part 1 · excluded

- Input ID: `embed-7dc856613352ee89f375a3dae7e39249f76303f09d05d750c0bfaf2534fe0f7a`
- Source pages: 10
- Canonical block IDs: 1345
- Source lineage IDs: 1345
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

#### list

##### 1365 · part 1 · excluded

- Input ID: `embed-7e773b4b1cf1e7a8575121fb13f76c8629dc5118b90f5346dc76859d7b85d44d`
- Source pages: 10
- Canonical block IDs: 1365
- Source lineage IDs: 1365
- Previous / next: `None` / `None`
- Related evidence: `blk-196` (child, explicit), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-196 · part 1 · excluded

- Input ID: `embed-3cca6bebd8c29dfe668ceb62a77a7a9cae8fa46491186e481da305d360fd7460`
- Source pages: 10
- Canonical block IDs: blk-196
- Source lineage IDs: blk-196
- Previous / next: `None` / `None`
- Related evidence: `1365` (parent_id, explicit), `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### table

##### table-474 · part 1 · eligible

- Input ID: `embed-c7018e8451857be0073246723fa8c1cd314d7b39c2af5d79b4154700fce1757b`
- Source pages: 11
- Canonical block IDs: table-474
- Source lineage IDs: table-474, 1377, 1379, 1381
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1317` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2707 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
5. Architectures And Loss functions for Interpretability
Headers: ["Algorithm","averaging layer","attention mechanism","accuracy","FT","NNZ(α)","Dist(α)","Ent(α)"]

Row 1: [{"colspan":1,"text":"SM-0"},{"colspan":1,"text":"zeroth"},{"colspan":1,"text":"Softmax (SM)"},{"colspan":1,"text":"95.04"},{"colspan":1,"text":"79.77"},{"colspan":1,"text":"4.2315"},{"colspan":1,"text":"0.2594"},{"colspan":1,"text":"1.0272"}]
Row 2: [{"colspan":1,"text":"ER-0"},{"colspan":1,"text":"zeroth"},{"colspan":1,"text":"Entropy reg."},{"colspan":1,"text":"94.76"},{"colspan":1,"text":"79.97"},{"colspan":1,"text":"3.4927"},{"colspan":1,"text":"0.2113"},{"colspan":1,"text":"0.8111"}]
Row 3: [{"colspan":1,"text":"SpMax-0"},{"colspan":1,"text":"zeroth"},{"colspan":1,"text":"Sparsemax"},{"colspan":1,"text":"95.8"},{"colspan":1,"text":"91.43"},{"colspan":1,"text":"1.91"},{"colspan":1,"text":"0.181"},{"colspan":1,"text":"0.4866"}]
Row 4: [{"colspan":1,"text":"SSM-0"},{"colspan":1,"text":"zeroth"},{"colspan":1,"text":"Spherical SM"},{"colspan":1,"text":"95.17"},{"colspan":1,"text":"91.07"},{"colspan":1,"text":"2.613"},{"colspan":1,"text":"0.2539"},{"colspan":1,"text":"1.064"}]
Row 5: [{"colspan":1,"text":"HA-0"},{"colspan":1,"text":"zeroth"},{"colspan":1,"text":"Hard attention"},{"colspan":1,"text":"92.13"},{"colspan":1,"text":"87.63"},{"colspan":1,"text":"1.311"},{"colspan":1,"text":"0.0259"},{"colspan":1,"text":"0.070"}]
Row 6: [{"colspan":1,"text":"SM-6"},{"colspan":1,"text":"sixth"},{"colspan":1,"text":"Softmax (SM)"},{"colspan":1,"text":"95.12"},{"colspan":1,"text":"86.21"},{"colspan":1,"text":"4.7424"},{"colspan":1,"text":"0.2776"},{"colspan":1,"text":"1.1298"}]
Row 7: [{"colspan":1,"text":"ER-6"},{"colspan":1,"text":"sixth"},{"colspan":1,"text":"Entropy reg."},{"colspan":1,"text":"95.39"},{"colspan":1,"text":"83.64"},{"colspan":1,"text":"3.6073"},{"colspan":1,"text":"0.2175"},{"colspan":1,"text":"0.8466"}]
Row 8: [{"colspan":1,"text":"SpMax-6"},{"colspan":1,"text":"sixth"},{"colspan":1,"text":"Sparsemax"},{"colspan":1,"text":"94.23"},{"colspan":1,"text":"85.54"},{"colspan":1,"text":"2.46"},{"colspan":1,"text":"0.2466"},{"colspan":1,"text":"0.7146"}]
Row 9: [{"colspan":1,"text":"SSM-6"},{"colspan":1,"text":"sixth"},{"colspan":1,"text":"Spherical SM"},{"colspan":1,"text":"95.07"},{"colspan":1,"text":"91.34"},{"colspan":1,"text":"4.7521"},{"colspan":1,"text":"0.3005"},{"colspan":1,"text":"1.2693"}]
Row 10: [{"colspan":1,"text":"HA-6"},{"colspan":1,"text":"sixth"},{"colspan":1,"text":"Hard attention"},{"colspan":1,"text":"74.45"},{"colspan":1,"text":"86.5"},{"colspan":1,"text":"1.5031"},{"colspan":1,"text":"0.0378"},{"colspan":1,"text":"0.1150"}]
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 6. Experiments

#### narrative

##### chunk-26b8bb13c45f736e72180a10 · part 1 · eligible

- Input ID: `embed-f3d9a513907e996afc24d12841a393695d12411ac5664ee50ac54ca8f98b7567`
- Source pages: 11
- Canonical block IDs: 1387
- Source lineage IDs: 1387
- Previous / next: `chunk-a3bc5dca916061eaa3a250aa` / `chunk-8b10af21181d17d7a1981718`
- Related evidence: `chunk-8b10af21181d17d7a1981718` (next_chunk_id, proximity), `chunk-a3bc5dca916061eaa3a250aa` (previous_chunk_id, proximity), `1158` (section, explicit), `1386` (section, explicit)
- Asset references: none
- UTF-8 bytes: 233 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1387[0:178]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
6. Experiments

We performed experiments on one synthetic SDC dataset and one semi-synthetic dataset based on CIFAR-10. The details of the synthetic data experiment can be found in the appendix.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 6. Experiments / 6.1. CIFAR-SDC Dataset and Architecture Used

#### narrative

##### chunk-8b10af21181d17d7a1981718 · part 1 · eligible

- Input ID: `embed-ece551b752a8599aa833ae4d4e53d28e1fa0359d7fb8c12e50071c83b70f8a30`
- Source pages: 11, 12
- Canonical block IDs: 1389, 1390, 1414, 1411, 1409, 1412, 1407, 1416, 1418, 1405, 1423, 1403, 1426, 1429, 1401, 1393
- Source lineage IDs: 1389, 1390, 1414, 1411, 1409, 1412, 1407, 1416, 1418, 1405, 1423, 1403, 1426, 1429, 1401, 1393
- Previous / next: `chunk-26b8bb13c45f736e72180a10` / `chunk-40e9007b90038b4b6cdd7f32`
- Related evidence: `1484` (explicit_reference, explicit), `chunk-40e9007b90038b4b6cdd7f32` (next_chunk_id, proximity), `chunk-26b8bb13c45f736e72180a10` (previous_chunk_id, proximity), `1158` (section, explicit), `1386` (section, explicit), `1388` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1067 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1389[0:516], 1390[0:239], 1414[0:45], 1411[0:3], 1409[0:2], 1412[0:18], 1407[0:2], 1416[0:10], 1418[0:19], 1405[0:2], 1423[0:15], 1403[0:2], 1426[0:11], 1429[0:9], 1401[0:1], 1393[0:43]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
6. Experiments
6.1. CIFAR-SDC Dataset and Architecture Used

The CIFAR-SDC is a semi-synthetic dataset derived from CIFAR10 Krizhevsky and Hinton (2009), with each segment being an image with d = 3072, and number of foreground classes k = 3. The foreground segments are drawn from the first three classes (car, plane and bird ) and the background segments are drawn from the other seven classes. The number of segments per mosaic instance is set as m = 9. We sample 40000 such mosaic instances using Algorithm 1 discussed in section 3.1, and set aside 10000 points for testing.

We use a convolutional neural network (CNN) based architecture with both f and g having 6 convolutional layers followed by a two fully connected layers. An illustration of this dataset and architecture is given in Figure 2 in the appendix.

Threshold value of alpha w.r.t all algorithms

100

80

percentage of data

60

Algorithms

SM-0 SM-6 ER-0 ER-6

40

SpMax-0 SpMax-6

20

SSM-0 SSM-6

HA-0 HA-6

0

0.0 0.2 0.4 0.6 0.8 1.0 threshold values of
```


#### list

##### 1431 · part 1 · excluded

- Input ID: `embed-f86853f8309eb0520ccf8ec921a55aaa55209a4e6748266d310f776f8cd851fb`
- Source pages: 12
- Canonical block IDs: 1431
- Source lineage IDs: 1431
- Previous / next: `None` / `None`
- Related evidence: `blk-231` (child, explicit), `1158` (section, explicit), `1386` (section, explicit), `1388` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-231 · part 1 · excluded

- Input ID: `embed-6e25a3febc5763b3392ace3075b53a4d954204da6ba53a494d6f8f320045a8da`
- Source pages: 12
- Canonical block IDs: blk-231
- Source lineage IDs: blk-231
- Previous / next: `None` / `None`
- Related evidence: `1431` (parent_id, explicit), `1158` (section, explicit), `1386` (section, explicit), `1388` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 6. Experiments / 6.2. Experimental Results

#### narrative

##### chunk-40e9007b90038b4b6cdd7f32 · part 1 · eligible

- Input ID: `embed-e7765821448448bfd1ae23ce89b00efc29704e92a0f2ca53cae76319bb86e624`
- Source pages: 12, 13
- Canonical block IDs: 1433, blk-235, blk-236, blk-237, 1435, 1436, 1438, 1439, blk-243
- Source lineage IDs: 1433, blk-235, blk-236, blk-237, 1435, 1436, 1438, 1439, blk-243
- Previous / next: `chunk-8b10af21181d17d7a1981718` / `chunk-38c36c49cf47c464e43866f7`
- Related evidence: `chunk-38c36c49cf47c464e43866f7` (next_chunk_id, proximity), `1434` (parent_id, explicit), `1440` (parent_id, explicit), `chunk-8b10af21181d17d7a1981718` (previous_chunk_id, proximity), `1158` (section, explicit), `1386` (section, explicit), `1432` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2126 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1433[0:421], blk-235[0:32], blk-236[0:79], blk-237[0:28], 1435[0:544], 1436[0:263], 1438[0:264], 1439[0:83], blk-243[0:292]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
6. Experiments
6.2. Experimental Results

The results of the standard FCAM and the variants encouraging sparsity on the two SDC problems are given in Table 2 and Table 1 (refer Appendix). The results in Table 2 are averaged over 3 runs. Figure 6 shows the fraction of instances for which the attention vector α scores the true foreground index above a threshold. We also report the average sparsity of the α vector for each of the methods using following metrics.

1. NNZ(α) = m1 mj=1 1(αj > 0.01)

2. Dist(α) = minj∈[m] α − ej 2 where ej ∈ [0,1]m is the jth co-ordinate vector.

3. Ent(α) = mj=1 −αj log(αj)

In the CIFAR-SDC dataset results in Table 2 we observe that all the algorithms achieve high test accuracy (of about 95%) and even the vanilla FCAM model with softmax achieves fairly high FT (of about 80%). FCAM with other variants designed to increase sparsity, do have an effect in terms of lower NNZ and entropy values, but the effect in terms of the FT numbers is varied. The sparsemax and spherical softmax activation functions show a more than 10% improvement in FT while the entropy regularisation methods do not register any improvement.

Some of the attention mechanism variants studied, e.g. the sparsemax Martins and Astudillo (2016), have been shown to increase performance over the vanilla attention mechanism on large data sets. This improvement has been attributed to increased interpretability,

i.e. the focus network gives higher score to the ‘true’ foreground segment. Our experiments demonstrate that the sparsemax and spherical softmax activation functions can improve interpretability even in situations where the accuracy improvement is not significant.

One noticeable (if small) improvement in the interpretability (FT) numbers in Table

2 is achieved by using the last hidden layer of the focus network instead of the input in the attended data point x – especially for the vanilla softmax and entropy regularisation methods. This effect is more pronounced in the low-dimensional synthetic dataset (See Table 1 in the Appendix). 
```


##### chunk-38c36c49cf47c464e43866f7 · part 1 · eligible

- Input ID: `embed-e2b2b4fae0397ccae53db992aab633ecd03bc0e180864713adc37696a0e13eec`
- Source pages: 13
- Canonical block IDs: blk-243, 1441, 1442
- Source lineage IDs: blk-243, 1441, 1442
- Previous / next: `chunk-40e9007b90038b4b6cdd7f32` / `chunk-badf9d76a85436473ad8abfc`
- Related evidence: `chunk-badf9d76a85436473ad8abfc` (next_chunk_id, proximity), `1440` (parent_id, explicit), `chunk-40e9007b90038b4b6cdd7f32` (previous_chunk_id, proximity), `1158` (section, explicit), `1386` (section, explicit), `1432` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1116 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-243[103:519], 1441[0:548], 1442[0:65]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
6. Experiments
6.2. Experimental Results

data point x – especially for the vanilla softmax and entropy regularisation methods. This effect is more pronounced in the low-dimensional synthetic dataset (See Table 1 in the Appendix). We hypothesize that in datasets where the patches corresponding to background and foreground are similar, there is a significant advantage to aggregating the final layer of the focus network over aggregating the input directly.

The hard attention paradigm would seem to have a natural advantage in terms of interpretability as the input fed to the classification network is always one of the patches. However, the improvement of the FT values in Table 2 for hard attention comes at a cost of lower accuracy. The hard attention algorithm performs much worse in the synthetic dataset results (Table 1 in appendix) and hence is not a good candidate for most practical applications. In addition, the training of hard attention models is significantly more complex computationally.

More details about the experiments are discussed in the appendix.
```


#### list

##### 1434 · part 1 · excluded

- Input ID: `embed-b99d948074a45a7c2c46d19af9834a4f9559273f73a2f30171a1136c4e2350eb`
- Source pages: 12
- Canonical block IDs: 1434
- Source lineage IDs: 1434
- Previous / next: `None` / `None`
- Related evidence: `blk-235` (child, explicit), `blk-236` (child, explicit), `blk-237` (child, explicit), `1158` (section, explicit), `1386` (section, explicit), `1432` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1440 · part 1 · excluded

- Input ID: `embed-c477f2a8ce9bc9562cb3d810796484f411a161419425e1bf6f85b9fd2fce579b`
- Source pages: 13
- Canonical block IDs: 1440
- Source lineage IDs: 1440
- Previous / next: `None` / `None`
- Related evidence: `blk-243` (child, explicit), `1158` (section, explicit), `1386` (section, explicit), `1432` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 7. Conclusion

#### narrative

##### chunk-badf9d76a85436473ad8abfc · part 1 · eligible

- Input ID: `embed-84ff92744f50e2cf938cc0194259f7a840e1f9f8b79a47e8457bfc9b0dcc4161`
- Source pages: 13
- Canonical block IDs: 1444
- Source lineage IDs: 1444
- Previous / next: `chunk-38c36c49cf47c464e43866f7` / `chunk-7e0295f82f73ca5372eca89d`
- Related evidence: `chunk-7e0295f82f73ca5372eca89d` (next_chunk_id, proximity), `chunk-38c36c49cf47c464e43866f7` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit)
- Asset references: none
- UTF-8 bytes: 594 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1444[0:540]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion

In this paper we present a type of classification problem that is suitable for the analysis of attention models, and enables an objective way to measure an aspect of interpretability in attention models. We analysed various error modes that can cause an accurate attention model to be non-interpretable. We then performed a benchmark empirical study of the interpretability of attention models learnt using various algorithms, including those that purportedly improve performance and interpretability via sparsity encouraging modifications.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 7. Conclusion / Acknowledgments

#### narrative

##### chunk-7e0295f82f73ca5372eca89d · part 1 · eligible

- Input ID: `embed-6dcaa5e94c3710688d735adf6ed2d17bb8de280eebd26e86e574212adc3e9da3`
- Source pages: 13
- Canonical block IDs: 1446
- Source lineage IDs: 1446
- Previous / next: `chunk-badf9d76a85436473ad8abfc` / `chunk-c71b75661aebff337616a756`
- Related evidence: `chunk-c71b75661aebff337616a756` (next_chunk_id, proximity), `chunk-badf9d76a85436473ad8abfc` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1445` (section, explicit)
- Asset references: none
- UTF-8 bytes: 258 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1446[0:188]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Acknowledgments

LNP, RV, and HGR thank the support of the Robert Bosch Centre for Data Science and Artificial Intelligence at IIT Madras. LNP acknowledges the support of Samsung IITM PRAVARTAK Fellowship.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 7. Conclusion / References

#### narrative

##### chunk-c71b75661aebff337616a756 · part 1 · eligible

- Input ID: `embed-9a280c35f8b5b2dfb748fbf46d62bfff3c82ab2ca557a3d7487df737a1277d5d`
- Source pages: 13, 14
- Canonical block IDs: 1448, blk-253, 1450, 1452, 1453, blk-258, 1134, blk-260, 1455
- Source lineage IDs: 1448, blk-253, 1450, 1452, 1453, blk-258, 1134, blk-260, 1455
- Previous / next: `chunk-7e0295f82f73ca5372eca89d` / `chunk-f780db50899f1279eec21cd6`
- Related evidence: `chunk-f780db50899f1279eec21cd6` (next_chunk_id, proximity), `1449` (parent_id, explicit), `1454` (parent_id, explicit), `blk-258` (parent_id, explicit), `chunk-7e0295f82f73ca5372eca89d` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2112 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1448[0:164], blk-253[0:176], 1450[0:219], 1452[0:345], 1453[0:251], blk-258[0:28], 1134[0:169], blk-260[0:326], 1455[0:340]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio. Neural machine translation by jointly learning to align and translate. In Yoshua Bengio and Yann LeCun, editors,

3rd International Conference on Learning Representations, ICLR 2015, San Diego, CA, USA, May 7-9, 2015, Conference Track Proceedings, 2015. URL http://arxiv.org/ abs/1409.0473.

Jan Chorowski, Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio. End-to-end continuous speech recognition using attention-based recurrent nn: First results. In NIPS 2014 Workshop on Deep Learning, December 2014, 2014.

Alexandre de Br´ebisson and Pascal Vincent. An exploration of softmax alternatives belonging to the spherical loss family. In Yoshua Bengio and Yann LeCun, editors, 4th International Conference on Learning Representations, ICLR 2016, San Juan, Puerto Rico, May 2-4, 2016, Conference Track Proceedings, 2016. URL http://arxiv.org/ abs/1511.05042.

Yuntian Deng, Yoon Kim, Justin Chiu, Demi Guo, and Alexander M. Rush. Latent alignment and variational attention. In Proceedings of the 32nd International Conference on Neural Information Processing Systems, NIPS’18, page 9735–9747, Red Hook, NY, USA,

2018. Curran Associates Inc.

Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova. Bert: Pre-training of deep bidirectional transformers for language understanding. In Proceedings of the

2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long and Short Papers), pages 4171–4186, Minneapolis, Minnesota, jun 2019. Association for Computational Linguistics. doi: 10.18653/v1/N19-1423. URL https://www.aclweb.org/anthology/N19-1423.

John Duchi, Shai Shalev-Shwartz, Yoram Singer, and Tushar Chandra. Efficient projections onto the l1−ball for learning in high dimensions. In Proceedings of the 25th International Conference on Machine Learning, ICML ’08, page 272–279, New York, NY, USA, 2008. Association for Computing Machinery. ISBN 9781605582054. doi: 10.1145/1390156. 
```


##### chunk-f780db50899f1279eec21cd6 · part 1 · eligible

- Input ID: `embed-3b38c4c2058b8d7893fc56ce55b70bb66a18aa8b9386e4d28f725425bbcb7cb8`
- Source pages: 14, 15
- Canonical block IDs: 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1463, 1464
- Source lineage IDs: 1455, 1456, 1457, 1458, 1459, 1460, 1461, 1463, 1464
- Previous / next: `chunk-c71b75661aebff337616a756` / `chunk-d1c9108457b794df6f9798c2`
- Related evidence: `chunk-d1c9108457b794df6f9798c2` (next_chunk_id, proximity), `chunk-c71b75661aebff337616a756` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2041 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1455[154:393], 1456[0:86], 1457[0:41], 1458[0:315], 1459[0:413], 1460[0:158], 1461[0:338], 1463[0:241], 1464[0:112]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

of the 25th International Conference on Machine Learning, ICML ’08, page 272–279, New York, NY, USA, 2008. Association for Computing Machinery. ISBN 9781605582054. doi: 10.1145/1390156. 1390191. URL https://doi.org/10.1145/1390156.1390191.

Alex Graves. Generating sequences with recurrent neural networks. CoRR, abs/1308.0850,

2013. URL http://arxiv.org/abs/1308.0850.

Maximilian Ilse, Jakub Tomczak, and Max Welling. Attention-based deep multiple instance learning. In Proceedings of the 35th International Conference on Machine Learning, volume 80 of Proceedings of Machine Learning Research, pages 2127–2136. PMLR, 10–15 Jul 2018. URL http://proceedings.mlr.press/v80/ilse18a.html.

Sarthak Jain and Byron C. Wallace. Attention is not explanation. In Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long and Short Papers), pages 3543–3556, Minneapolis, Minnesota, jun 2019. Association for Computational Linguistics. doi: 10.18653/v1/N19-1357. URL https://www.aclweb.org/anthology/N19-1357.

Alex Krizhevsky and Geoffrey Hinton. Learning multiple layers of features from tiny images. Technical Report 0, University of Toronto, Toronto, Ontario, 2009.

Anirban Laha, Saneem A. Chemmengath, Priyanka Agrawal, Mitesh M. Khapra, Karthik Sankaranarayanan, and Harish G. Ramaswamy. On controllable sparse alternatives to softmax. In Proceedings of the 32nd International Conference on Neural Information Processing Systems, NIPS’18, page 6423–6433, Red Hook, NY, USA, 2018. Curran Associates Inc.

Tsung-Yi Lin, Michael Maire, Serge Belongie, Lubomir Bourdev, Ross Girshick, James Hays, Pietro Perona, Deva Ramanan, C. Lawrence Zitnick, and Piotr Doll´r. Microsoft coco: Common objects in context, 2015. URL http://arxiv.org/abs/1405.0312.

Oded Maron and Tom´s Lozano-P´erez. A framework for multiple-instance learning. In M. Jordan, M. Kearns, and S. 
```


##### chunk-d1c9108457b794df6f9798c2 · part 1 · eligible

- Input ID: `embed-c6c0b7d4a5b6a99a86c4cb1cf3c712eb2acd562218e7336770bf8cb49e88064d`
- Source pages: 15
- Canonical block IDs: 1463, 1464, 1465, 1466, 1467, 1468, 1469, 1470
- Source lineage IDs: 1463, 1464, 1465, 1466, 1467, 1468, 1469, 1470
- Previous / next: `chunk-f780db50899f1279eec21cd6` / `chunk-f34166c1671d64e0bf5790d8`
- Related evidence: `chunk-f34166c1671d64e0bf5790d8` (next_chunk_id, proximity), `chunk-f780db50899f1279eec21cd6` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2104 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1463[167:241], 1464[0:302], 1465[0:424], 1466[0:395], 1467[0:124], 1468[0:125], 1469[0:304], 1470[0:265]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

coco: Common objects in context, 2015. URL http://arxiv.org/abs/1405.0312.

Oded Maron and Tom´s Lozano-P´erez. A framework for multiple-instance learning. In M. Jordan, M. Kearns, and S. Solla, editors, Advances in Neural Information Processing Systems, volume 10. MIT Press, 1998. URL https://proceedings.neurips.cc/paper/ 1997/file/82965d4ed8150294d4330ace00821d77-Paper.pdf.

Andre Martins and Ramon Astudillo. From softmax to sparsemax: A sparse model of attention and multi-label classification. In Maria Florina Balcan and Kilian Q. Weinberger, editors, Proceedings of The 33rd International Conference on Machine Learning, volume 48 of Proceedings of Machine Learning Research, pages 1614–1623, New York, New York, USA, 20–22 Jun 2016. PMLR. URL https://proceedings.mlr.press/v48/ martins16.html.

Volodymyr Mnih, Nicolas Heess, Alex Graves, and koray kavukcuoglu. Recurrent models of visual attention. In Z. Ghahramani, M. Welling, C. Cortes, N. Lawrence, and K. Q. Weinberger, editors, Advances in Neural Information Processing Systems, volume 27, pages 2204–2212. Curran Associates, Inc., 2014. URL https://proceedings.neurips. cc/paper/2014/file/09c6c3783b4a70054da74f2538ed47c6-Paper.pdf.

Y. Ollivier. Riemannian metrics for neural networks i: feedforward networks. arXiv: Neural and Evolutionary Computing, 2013.

Sivan Sabato and Naftali Tishby. Multi-instance learning with any hypothesis class. J. Mach. Learn. Res., 13:2999–3039, 2012.

Ramprasaath R. Selvaraju, Michael Cogswell, Abhishek Das, Ramakrishna Vedantam, Devi Parikh, and Dhruv Batra. Grad-cam: Visual explanations from deep networks via gradient-based localization. In 2017 IEEE International Conference on Computer Vision (ICCV), pages 618–626, 2017. doi: 10.1109/ICCV.2017.74.

Min Joon Seo, Aniruddha Kembhavi, Ali Farhadi, and Hannaneh Hajishirzi. Bidirectional attention flow for machine comprehension. In 5th International Conference on Learning Representations, ICLR 2017, Toulon, France, April 24-26, 2017, Conference Track Proceedings. 
```


##### chunk-f34166c1671d64e0bf5790d8 · part 1 · eligible

- Input ID: `embed-60762a5dd2850957f52b44706bb2d1e2bafd0def900d9403c94015798089747c`
- Source pages: 15, 16
- Canonical block IDs: 1470, 1471, 1472, 1474, 1475, 1476
- Source lineage IDs: 1470, 1471, 1472, 1474, 1475, 1476
- Previous / next: `chunk-d1c9108457b794df6f9798c2` / `chunk-476dadf0d502de90917527dd`
- Related evidence: `chunk-476dadf0d502de90917527dd` (next_chunk_id, proximity), `chunk-d1c9108457b794df6f9798c2` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2082 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1470[86:333], 1471[0:463], 1472[0:322], 1474[0:364], 1475[0:405], 1476[0:195]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

attention flow for machine comprehension. In 5th International Conference on Learning Representations, ICLR 2017, Toulon, France, April 24-26, 2017, Conference Track Proceedings. OpenReview.net, 2017. URL https://openreview.net/forum?id=HJ0UKP9ge.

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N Gomez,  L ukasz Kaiser, and Illia Polosukhin. Attention is all you need. In I. Guyon, U. V. Luxburg, S. Bengio, H. Wallach, R. Fergus, S. Vishwanathan, and R. Garnett, editors, Advances in Neural Information Processing Systems, volume 30, pages 5998–6008. Curran Associates, Inc., 2017. URL https://proceedings.neurips.cc/paper/2017/ file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf.

Pascal Vincent, Alexandre de Br´ebisson, and Xavier Bouthillier. Efficient exact gradient update for training deep networks with very large sparse targets. In Proceedings of the 28th International Conference on Neural Information Processing Systems - Volume 1, NIPS’15, page 1108–1116, Cambridge, MA, USA, 2015. MIT Press.

Yequan Wang, Minlie Huang, Xiaoyan Zhu, and Li Zhao. Attention-based LSTM for aspectlevel sentiment classification. In Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing, pages 606–615, Austin, Texas, nov 2016. Association for Computational Linguistics. doi: 10.18653/v1/D16-1058. URL https://www.aclweb. org/anthology/D16-1058.

Sarah Wiegreffe and Yuval Pinter. Attention is not not explanation. In Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP), pages 11–20, Hong Kong, China, nov 2019. Association for Computational Linguistics. doi: 10.18653/v1/D19-1002. URL https://www.aclweb.org/anthology/D19-1002.

Kelvin Xu, Jimmy Ba, Ryan Kiros, Kyunghyun Cho, Aaron Courville, Ruslan Salakhudinov, Rich Zemel, and Yoshua Bengio. Show, attend and tell: Neural image caption generation with visual attention. 
```


##### chunk-476dadf0d502de90917527dd · part 1 · eligible

- Input ID: `embed-ad28be1db628ad9176879da7e8644455e6b3c556ad976b55f5670827989ef765`
- Source pages: 16, 17
- Canonical block IDs: 1476, 1477, 1479, blk-284, blk-285, 113
- Source lineage IDs: 1476, 1477, 1479, blk-284, blk-285, 113
- Previous / next: `chunk-f34166c1671d64e0bf5790d8` / `chunk-bed8e18db1ad896886afd950`
- Related evidence: `chunk-bed8e18db1ad896886afd950` (next_chunk_id, proximity), `1480` (parent_id, explicit), `blk-285` (parent_id, explicit), `chunk-f34166c1671d64e0bf5790d8` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1638 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1476[7:370], 1477[0:313], 1479[0:70], blk-284[0:88], blk-285[0:47], 113[0:680]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

Xu, Jimmy Ba, Ryan Kiros, Kyunghyun Cho, Aaron Courville, Ruslan Salakhudinov, Rich Zemel, and Yoshua Bengio. Show, attend and tell: Neural image caption generation with visual attention. In Proceedings of the 32nd International Conference on Machine Learning, Proceedings of Machine Learning Research. PMLR, 2015. URL http://proceedings.mlr.press/v37/xuc15.html.

Jiajun Zhang, Yang Zhao, Haoran Li, and Chengqing Zong. Attention with sparsity regularization for neural machine translation and summarization. IEEE/ACM Trans. Audio, Speech and Lang. Proc., 27(3):507–518, mar 2019. ISSN 2329-9290. doi: 10.1109/TASLP.2018.2883740. URL https://doi.org/10.1109/TASLP.2018.2883740.

On the Interpretability of Attention Networks (Supplementary Material)

Appendix A. Codes for Reproducing Results All the datasets and codes are available here.

Appendix B. Selective Dependence Classification

Figure 1 illustrates data sampled from an example 1-dimensional base distribution with two foreground classes, and the resulting 2-dimensional mosaic distribution obtained as a result of having m = 2 parts per instance. Note the symmetric structure in the scatter plot for the mosaic data, is due to the swap symmetry, i.e. the foreground segment can be either the first or the second segment. This also illustrates that even if the foreground and background are well separated, and the foreground classes are also easily separated, the mosaic data can be significantly more complex. Algorithm 1 in section 3.1 gives the generative model for an instance-label pair in SDC problem.
```


##### chunk-bed8e18db1ad896886afd950 · part 1 · eligible

- Input ID: `embed-84971eca4f3b15c8800ec85410377ddb70e61d28597259a87c2bd0e97b55bb54`
- Source pages: 17
- Canonical block IDs: 115, 1119, 1124, 1127, 1129, 1130
- Source lineage IDs: 115, 1119, 1124, 1127, 1129, 1130
- Previous / next: `chunk-476dadf0d502de90917527dd` / `chunk-a3982da75cc40476d9baa609`
- Related evidence: `chunk-a3982da75cc40476d9baa609` (next_chunk_id, proximity), `blk-285` (parent_id, explicit), `chunk-476dadf0d502de90917527dd` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 95 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 115[0:7], 1119[0:8], 1124[0:1], 1127[0:1], 1129[0:1], 1130[0:2]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

1 1 3 X

1 1 3 X1

1

1

3

X2
```


##### chunk-a3982da75cc40476d9baa609 · part 1 · eligible

- Input ID: `embed-1c43c4557e95f760bdf6bd8c820661472b8ca3bb59bd09baa04ba9d0a5ab6c79`
- Source pages: 17
- Canonical block IDs: 1133, blk-297, 1481
- Source lineage IDs: 1133, blk-297, 1481
- Previous / next: `chunk-bed8e18db1ad896886afd950` / `chunk-8a8741b66767e30aeba99f6b`
- Related evidence: `chunk-8a8741b66767e30aeba99f6b` (next_chunk_id, proximity), `1480` (parent_id, explicit), `blk-285` (parent_id, explicit), `chunk-bed8e18db1ad896886afd950` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 991 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1133[0:602], blk-297[0:103], 1481[0:212]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

Remark: There have been links made between attention models and multiple instance learning (MIL) Ilse et al. (2018) and attention models were shown to be a good tool to solve such problems. However, MIL is not an apt problem to study the intricacies of attention models. MIL can effectively be viewed as distinguishing between mosaic instances containing no foreground segment and mosaic instances containing at least one foreground segment. This is distinct from the SDC task where we know the existence of a foreground segment, but are interested in finding the class label of the foreground segment.

Appendix C. Experimental Setup C.1. Illustration for Interpretability in Image Captioning: A case study

As mentioned in Section 2, We have used a standard method of up-sampling to get a 224 × 224 image from 14 × 14 image. Each co-ordinate in the 14 × 14 α vector corresponds to a square patch in the 224 × 224 image.
```


##### chunk-8a8741b66767e30aeba99f6b · part 1 · eligible

- Input ID: `embed-90cb6149b2a41a9940a923b5b32d621d151612282af4836a961b507ce52b99e4`
- Source pages: 18
- Canonical block IDs: 1498, 1502, 1500, 1501, 1499, blk-319, 1505, 1506, 1504, 1510, 1508, 1509, 1507, 1512, 1513, 1511, 1515, 1517, 1516, 1514, 1518, 1519, 1520
- Source lineage IDs: 1498, 1502, 1500, 1501, 1499, blk-319, 1505, 1506, 1504, 1510, 1508, 1509, 1507, 1512, 1513, 1511, 1515, 1517, 1516, 1514, 1518, 1519, 1520
- Previous / next: `chunk-a3982da75cc40476d9baa609` / `chunk-c25b5f3573c13b6216a05bfa`
- Related evidence: `chunk-c25b5f3573c13b6216a05bfa` (next_chunk_id, proximity), `1503` (parent_id, explicit), `chunk-a3982da75cc40476d9baa609` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1468 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1498[0:336], 1502[0:70], 1500[0:5], 1501[0:31], 1499[0:8], blk-319[0:11], 1505[0:7], 1506[0:36], 1504[0:40], 1510[0:24], 1508[0:5], 1509[0:31], 1507[0:38], 1512[0:15], 1513[0:36], 1511[0:36], 1515[0:5], 1517[0:35], 1516[0:47], 1514[0:38], 1518[0:4], 1519[0:245], 1520[0:204]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

Here is a toy example illustrating the interpretability measure in Table 1. Consider a 4 × 4 image, where say the word “woman” is predicted as the first word, and the object category of “person” is present in the image according to metadata with the bounding box of this object being the top left quarter of the image. The v vector here

  . Let the image patches/parts be disjoint 2 × 2 sub-images of the

  

1 1 0 0 1 1 0 0 0 0 0 0 0 0 0 0

would be

4 × 4 image

1 0 0 0

. The normalised inner product of an

A perfect attention model would have α =

  , and v would be 1.

  

1 1 0 0 1 1 0 0 0 0 0 0 0 0 0 0

upsampled version of α, which would be

0.3 0.3 0.2 0.2

. The normalised inner product of an

A bad attention model might have α =

  

  , and v would be approximately

.3 .3 .3 .3 .3 .3 .3 .3 .2 .2 .2 .2 .2 .2 .2 .2

upsampled version of α, which would be

0.6.

A random baseline that randomly chooses one of the four α components to have one and zero elsewhere would have a normalised inner product of 0.25 on average. (corresponding to an inner product of 1 with chance of 25% and 0 with a chance of 75%.)

Also we have categorized the words for each class manually. These words were chosen from vocabulary of the captions. Tables 2, 3 and 4 in the appendix shows the associated words with each object category.
```


#### list

##### 1449 · part 1 · excluded

- Input ID: `embed-40d21f4c1a57a64a357ce0c1383c3c1457a61d1769c5775c2ed89acc4a2681ed`
- Source pages: 13
- Canonical block IDs: 1449
- Source lineage IDs: 1449
- Previous / next: `None` / `None`
- Related evidence: `blk-253` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1454 · part 1 · excluded

- Input ID: `embed-b67dcb2f87f6abe8081c125130b3bdd848607d1bc7c402567c297139479908d4`
- Source pages: 14
- Canonical block IDs: 1454
- Source lineage IDs: 1454
- Previous / next: `None` / `None`
- Related evidence: `blk-258` (child, explicit), `blk-260` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1480 · part 1 · excluded

- Input ID: `embed-e8465712bba7388d014712e194bf6fabed8aa8adea7cad09f6a2d342f54a8642`
- Source pages: 17
- Canonical block IDs: 1480
- Source lineage IDs: 1480
- Previous / next: `None` / `None`
- Related evidence: `blk-284` (child, explicit), `blk-285` (child, explicit), `blk-297` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1132 · part 1 · excluded

- Input ID: `embed-e5cbc546922798c164c8055b383ff40a2f8617fd34a57d98dec2bf290f327a9c`
- Source pages: 17
- Canonical block IDs: 1132
- Source lineage IDs: 1132
- Previous / next: `None` / `None`
- Related evidence: `blk-295` (child, explicit), `blk-285` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1492 · part 1 · excluded

- Input ID: `embed-f4f4acb4b8eb237693d91154e75c09694230895079ba40ee75005b2c89eb1307`
- Source pages: 18
- Canonical block IDs: 1492
- Source lineage IDs: 1492
- Previous / next: `None` / `None`
- Related evidence: `blk-304` (child, explicit), `blk-305` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1497 · part 1 · excluded

- Input ID: `embed-4c9390e00361741b3523ad7e8e5be5454d428d627527426098cd464fb045551b`
- Source pages: 18
- Canonical block IDs: 1497
- Source lineage IDs: 1497
- Previous / next: `None` / `None`
- Related evidence: `blk-312` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 1503 · part 1 · excluded

- Input ID: `embed-3599200b96d09c9f9c40031b8c709ed6896d9582fb0e015369e8d3b9cca00bb1`
- Source pages: 18
- Canonical block IDs: 1503
- Source lineage IDs: 1503
- Previous / next: `None` / `None`
- Related evidence: `blk-319` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### table

##### 114 · part 1 · eligible

- Input ID: `embed-65329505f14a76dfb0d0de31ee17fc2d31c7ef0e296c5e285042dd2eda013873`
- Source pages: 17
- Canonical block IDs: 114
- Source lineage IDs: 114
- Previous / next: `None` / `None`
- Related evidence: `blk-285` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 146 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References

Row 1: [{"text":"\nbg"}]
Row 2: [{"text":""},{"text":""},{"text":""},{"text":""}]
```


##### 1485 · part 1 · excluded

- Input ID: `embed-69d08cb68ab445c33fadc5084497b105f7c2950b2c33719790526fe69a4c2808`
- Source pages: 18
- Canonical block IDs: 1485
- Source lineage IDs: 1485
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1493 · part 1 · excluded

- Input ID: `embed-0b9dde99f3df6c63648b5c78e0e875c3e104c3a8eeee13c6b9b0b581fba28513`
- Source pages: 18
- Canonical block IDs: 1493
- Source lineage IDs: 1493
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1495 · part 1 · excluded

- Input ID: `embed-b4455c121b924d9baed891113c6fda8b37626616d2cc799beabd385d0df19da5`
- Source pages: 18
- Canonical block IDs: 1495
- Source lineage IDs: 1495
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### caption

##### blk-295 · part 1 · excluded

- Input ID: `embed-9c9887cb61cadbf28d244acf01468ebe81347e2b329f69db9277483c676d90ba`
- Source pages: 17
- Canonical block IDs: blk-295
- Source lineage IDs: blk-295
- Previous / next: `None` / `None`
- Related evidence: `1132` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 1483 · part 1 · excluded

- Input ID: `embed-16ca0e7ede9fbcdc71cff41de954cdbbce4852ee68468af7cd1cbfb26749c077`
- Source pages: 18
- Canonical block IDs: 1483
- Source lineage IDs: 1483
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-312 · part 1 · excluded

- Input ID: `embed-5fe3e27d8b2c3ecf14c69dcc29748abc0ff9d866cbd43955cb87882f3f455f36`
- Source pages: 18
- Canonical block IDs: blk-312
- Source lineage IDs: blk-312
- Previous / next: `None` / `None`
- Related evidence: `1497` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### figure

##### 1484 · part 1 · eligible

- Input ID: `embed-3b0ed5b3b5494c220376ee68152e207643800fc0b77cb36b53e05e13564b8cef`
- Source pages: 18
- Canonical block IDs: 1484, 1485, 1493, 1495, 1483, 1487, blk-304, blk-305, 1491, 1489, 1488, 1492
- Source lineage IDs: 1484, 1485, 1493, 1495, 1483, 1487, blk-304, blk-305, 1491, 1489, 1488, 1492
- Previous / next: `None` / `None`
- Related evidence: `blk-312` (caption_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/980cfac7c033873ed8a150070e5514f6a6e49752da44498d99e1b4ef55cdf10b.png, s3://odl-parser-images-prod-445567096027/images/980cfac7c033873ed8a150070e5514f6a6e49752da44498d99e1b4ef55cdf10b.png, s3://odl-parser-images-prod-445567096027/images/29c5be7c72dffae1ad1d7a5a5a4bb51e44dc87c6ecdca0cffadfbfa4473a1a1b.png, s3://odl-parser-images-prod-445567096027/images/fcc77352c996b0fbc0f7ccc94e123060714e29add8934275b73228be38946a94.png, s3://odl-parser-images-prod-445567096027/images/5ff36beeba5dd91d42b4ed194f6ab84cb6c3bf31e5b47f1ecb91d2687e8faee1.png, s3://odl-parser-images-prod-445567096027/images/b2da903065ae03a0fe00cd78799cbf51b00562b13b792ab28c6fe79de1d4065d.png
- UTF-8 bytes: 320 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
References
Figure 2: (Left) A mosaic instance from CIFAR-SDC Dataset. (Right) FCAM Architecture for CIFAR-SDC with averaging at zeroth Layer

Verified source labels: ["Focus Net","S O F T M A X Classif cation Net c a r","deer ship cat car horse truck deer f rog dog"]
```


#### image

##### 1487 · part 1 · excluded

- Input ID: `embed-0e012eda7fb5d90899b09fa3cb39ef58e849426b20154d1f9faf8db383bf578b`
- Source pages: 18
- Canonical block IDs: 1487
- Source lineage IDs: 1487
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/29c5be7c72dffae1ad1d7a5a5a4bb51e44dc87c6ecdca0cffadfbfa4473a1a1b.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1491 · part 1 · excluded

- Input ID: `embed-9583d3b58f020dc8ca910f0097b2c1d29be5c3301f3f5b63fae253787ff3369d`
- Source pages: 18
- Canonical block IDs: 1491
- Source lineage IDs: 1491
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/fcc77352c996b0fbc0f7ccc94e123060714e29add8934275b73228be38946a94.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1489 · part 1 · excluded

- Input ID: `embed-3872e4a4ff702a6a9ccdccef1ffd22e147549b3259363f598d2380c8ece01595`
- Source pages: 18
- Canonical block IDs: 1489
- Source lineage IDs: 1489
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/5ff36beeba5dd91d42b4ed194f6ab84cb6c3bf31e5b47f1ecb91d2687e8faee1.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 1488 · part 1 · excluded

- Input ID: `embed-b4e72398ec1b3fc7c50e979e058047a29bfc3cff21c5403cf389efe064e6d7db`
- Source pages: 18
- Canonical block IDs: 1488
- Source lineage IDs: 1488
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/b2da903065ae03a0fe00cd78799cbf51b00562b13b792ab28c6fe79de1d4065d.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### list item

##### blk-304 · part 1 · excluded

- Input ID: `embed-177a7a447bbc3716f28ae99a9afc1267ebd795e258f72a2d99b5b20ec3efe8c7`
- Source pages: 18
- Canonical block IDs: blk-304
- Source lineage IDs: blk-304
- Previous / next: `None` / `None`
- Related evidence: `1492` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-305 · part 1 · excluded

- Input ID: `embed-d62ccc47be782077680d4386377526cdb2c388a6127c0ccb8b3ed70316f6217e`
- Source pages: 18
- Canonical block IDs: blk-305
- Source lineage IDs: blk-305
- Previous / next: `None` / `None`
- Related evidence: `1492` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1447` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 7. Conclusion / Appendix D. A Synthetic SDC Dataset

#### narrative

##### chunk-c25b5f3573c13b6216a05bfa · part 1 · eligible

- Input ID: `embed-5461bab51441e626f8e6cade10016f944c766686c1827fc73f7b042695c15732`
- Source pages: 18, 19
- Canonical block IDs: 1522, 1525, 1527, 1529, 1531, 1532, 1533, 1534
- Source lineage IDs: 1522, 1525, 1527, 1529, 1531, 1532, 1533, 1534
- Previous / next: `chunk-8a8741b66767e30aeba99f6b` / `chunk-e300808d676969061ce10ac2`
- Related evidence: `1285` (explicit_reference, explicit), `chunk-e300808d676969061ce10ac2` (next_chunk_id, proximity), `chunk-8a8741b66767e30aeba99f6b` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2062 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1522[0:258], 1525[0:79], 1527[0:280], 1529[0:278], 1531[0:74], 1532[0:301], 1533[0:440], 1534[0:236]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

We create a 2-dimensional base data, with k = 3, foreground classes drawn from distributions D1,D2,D3 which are all normally distributed with different means and identity covariance. The background segments are drawn from D0, which is a mixture of Gaussians.

Algorithm averaging attention accuracy FT NNZ(α) Dist(α) Ent(α) layer mechanism

SM-0 zeroth Softmax (SM) 98.89 77.80 2.407 0.242 0.677 ER-0 zeroth∗ Entropy reg. 99.07 77.33 2.139 0.159 0.479 SpMax-0 zeroth Sparsemax 98.57 77.076 1.612 0.174 0.394 SSM-0 zeroth Spherical SM 96.16 71.83 3.294 0.338 1.038 HA-0 zeroth Hard attention 97.264 12.07 1.209 0.037 0.100

SM-2 second Softmax (SM) 99.67 86.95 4.766 0.422 1.469 ER-2 second Entropy reg. 99.85 87.89 3.720 0.325 1.099 SpMax-2 second Sparsemax 99.76 87.17 2.722 0.370 0.979 SSM-2 second Spherical SM 99.79 89.12 4.962 0.393 1.380 HA-2 second Hard attention 84.91 10.64 1.247 0.0474 0.121

Table 1: Performance on Synthetic SDC Dataset: Standard FCAM and variants.

We have m = 9 segments in each mosaic instance. Each instance x ∈ R2×9 in mosaic data is associated with a label y ∈ [3]. We sample 6000 such mosaic instances and set aside 3000 points for testing and use the rest for training the FCAM. Algorithm 1 in section 3.1 is used to generate mosaic instances.

The Focus model f is a multilayer perceptron (MLP) architecture with 2−hidden layers each having 50 units. Classification model g is also a MLP architecture with single hidden layer having 50 units. The 3 layers of the focus network allow for averaging to be done at either the input level (2-dimensional) or at the first or second hidden layer (50-dimensional). An illustration of the dataset and the architecture is given in the appendix.

We generate synthetic data with D0 (background) as mixture of Gaussian and D1 (foreground 1), D2 (foreground 2),D3 (foreground 3) as Gaussian distribution with their mean and standard deviation (0.01) as illustrated in the figure 3(a). 
```


##### chunk-e300808d676969061ce10ac2 · part 1 · eligible

- Input ID: `embed-eeae122a59e1cdd6aded3ec7ed044dd8484fc9b475120a82fee4707755d46042`
- Source pages: 19
- Canonical block IDs: 1534
- Source lineage IDs: 1534
- Previous / next: `chunk-c25b5f3573c13b6216a05bfa` / `chunk-d6b2247b90c6b4e807808c73`
- Related evidence: `1285` (explicit_reference, explicit), `chunk-d6b2247b90c6b4e807808c73` (next_chunk_id, proximity), `chunk-c25b5f3573c13b6216a05bfa` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 389 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 1534[48:347]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

as mixture of Gaussian and D1 (foreground 1), D2 (foreground 2),D3 (foreground 3) as Gaussian distribution with their mean and standard deviation (0.01) as illustrated in the figure 3(a). An illustration of mosaic data (segments m = 9) created using base synthetic data is shown in the figure 3 (b).
```


##### chunk-d6b2247b90c6b4e807808c73 · part 1 · eligible

- Input ID: `embed-73afb59948a9cec30bababe77b066a8ebc7ef886622b5d6c06445f1064d16893`
- Source pages: 19
- Canonical block IDs: 1540, 1541, 1539, 1538, 1537, 1543
- Source lineage IDs: 1540, 1541, 1539, 1538, 1537, 1543
- Previous / next: `chunk-e300808d676969061ce10ac2` / `chunk-0aa6cb7aae2e45ffc8cc54bb`
- Related evidence: `chunk-0aa6cb7aae2e45ffc8cc54bb` (next_chunk_id, proximity), `chunk-e300808d676969061ce10ac2` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 128 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1540[0:1], 1541[0:2], 1539[0:1], 1538[0:1], 1537[0:8], 1543[0:15]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

7

X2

4

2

3 6 8 X1

1 2 11 12 17 18
```


##### chunk-0aa6cb7aae2e45ffc8cc54bb · part 1 · eligible

- Input ID: `embed-fed516f2b6241e4c77da5dc0e48d5edbf4a432fda596bb9d567f3aa8c82f844b`
- Source pages: 20
- Canonical block IDs: 1546, blk-356, 47, 49, 51, 53, 56, 58
- Source lineage IDs: 1546, blk-356, 47, 49, 51, 53, 56, 58
- Previous / next: `chunk-d6b2247b90c6b4e807808c73` / `chunk-dbccb9ad796ae86ce4957b89`
- Related evidence: `chunk-dbccb9ad796ae86ce4957b89` (next_chunk_id, proximity), `1547` (parent_id, explicit), `blk-356` (parent_id, explicit), `chunk-d6b2247b90c6b4e807808c73` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 813 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 1546[0:43], blk-356[0:638], 47[0:7], 49[0:5], 51[0:5], 53[0:7], 56[0:1], 58[0:1]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

D.0.1. Experiments on Synthetic SDC Dataset

Figure 4 shows the MLP architecture we employed, with two and one hidden layers in focus and classification modules respectively, each of 50 hidden dimension. We used Adam optimizer with learning rate of 0.0005 and tuned learning rate over search space of 0.001,0.003,0.0005. For the entropy experiments, we considered the λ values in the set {0.001,0.003,0.005} and trained our models for 5 different random seeds among {0,1,2,3,4}. Figure 5 shows the fraction of instances for which the attention vector α scores the true foreground index above a threshold. In table 1, Zeroth Layer averaging with entropy regularisation is average over

4 runs.

50 50

50 50

2 50 50

2

2
```


##### chunk-dbccb9ad796ae86ce4957b89 · part 1 · eligible

- Input ID: `embed-c4a321ea11d1f57d9e27ffaea8a622edf473aee179230c72dc785c4d2519190d`
- Source pages: 20
- Canonical block IDs: blk-368, blk-369, 64
- Source lineage IDs: blk-368, blk-369, 64
- Previous / next: `chunk-0aa6cb7aae2e45ffc8cc54bb` / `chunk-eb9e0e773552c914d56cf908`
- Related evidence: `chunk-eb9e0e773552c914d56cf908` (next_chunk_id, proximity), `4` (parent_id, explicit), `blk-356` (parent_id, explicit), `chunk-0aa6cb7aae2e45ffc8cc54bb` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 108 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: blk-368[0:5], blk-369[0:7], 64[0:2]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

S O F

T M A X

50
```


##### chunk-eb9e0e773552c914d56cf908 · part 1 · eligible

- Input ID: `embed-bac29863eb86bc69cb583290f6bd752f5b3746e9b82a42b6da7af7be82b71ee6`
- Source pages: 20
- Canonical block IDs: 68, 70
- Source lineage IDs: 68, 70
- Previous / next: `chunk-dbccb9ad796ae86ce4957b89` / `chunk-76f5979f8cef12f71bbb317c`
- Related evidence: `chunk-76f5979f8cef12f71bbb317c` (next_chunk_id, proximity), `blk-356` (parent_id, explicit), `chunk-dbccb9ad796ae86ce4957b89` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 119 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 68[0:9], 70[0:18]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Focus Net

Classif cation Net
```


##### chunk-76f5979f8cef12f71bbb317c · part 1 · eligible

- Input ID: `embed-1dd8c907b245c6d91f0a0be8120de8969d3075c331c2dd33196a74b0e5fd6b7a`
- Source pages: 20
- Canonical block IDs: 73
- Source lineage IDs: 73
- Previous / next: `chunk-eb9e0e773552c914d56cf908` / `chunk-d1a2b63020f5d59b1a172657`
- Related evidence: `chunk-d1a2b63020f5d59b1a172657` (next_chunk_id, proximity), `blk-356` (parent_id, explicit), `chunk-eb9e0e773552c914d56cf908` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 165 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 73[0:75]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Figure 4: Architecture for Synthetic Dataset with averaging at zeroth Layer
```


##### chunk-d1a2b63020f5d59b1a172657 · part 1 · eligible

- Input ID: `embed-8ceed42cf4e00ab81d2734fae142b4ce8a9f672da2b61cce5a782bf836f0b44a`
- Source pages: 20
- Canonical block IDs: 75, 83, 85, 87, 89, 91, 93, 94, 96, 98, 100, 105, 108, 111
- Source lineage IDs: 75, 83, 85, 87, 89, 91, 93, 94, 96, 98, 100, 105, 108, 111
- Previous / next: `chunk-76f5979f8cef12f71bbb317c` / `chunk-563b7393b810e53d19171777`
- Related evidence: `chunk-563b7393b810e53d19171777` (next_chunk_id, proximity), `blk-356` (parent_id, explicit), `chunk-76f5979f8cef12f71bbb317c` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 298 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 75[0:43], 83[0:1], 85[0:2], 87[0:2], 89[0:2], 91[0:2], 93[0:3], 94[0:18], 96[0:45], 98[0:10], 100[0:19], 105[0:15], 108[0:11], 111[0:9]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

0.0 0.2 0.4 0.6 0.8 1.0 threshold values of

0

20

40

60

80

100

percentage of data

Threshold value of alpha w.r.t all algorithms

Algorithms

SM-0 SM-2 ER-0 ER-2

SpMax-0 SpMax-2

SSM-0 SSM-2

HA-0 HA-2
```


#### table

##### 1535 · part 1 · eligible

- Input ID: `embed-ad8a8ea9741a4a0c9e03d91689ef827237435047aa35415c23824fb5a3cbe540`
- Source pages: 19
- Canonical block IDs: 1535
- Source lineage IDs: 1535
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 219 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Row 1: [{"text":""},{"text":"\nfg_3\nbg"}]
Row 2: [{"text":""}]
Row 3: [{"text":""}]
Row 4: [{"text":""},{"text":""},{"text":""}]
```


##### 59 · part 1 · eligible

- Input ID: `embed-8d929e857fcf95c95a94ec05c3c45d9ecf567b8699dc3024e597adbe910f6234`
- Source pages: 20
- Canonical block IDs: 59
- Source lineage IDs: 59
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 144 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Row 1: [{"text":""},{"text":"1"}]
Row 2: [{"text":""}]
```


##### 60 · part 1 · eligible

- Input ID: `embed-2f8bf35f06bc2f6ced6e133f6dbf35148c5357cac1a013e42b5f554dff12586b`
- Source pages: 20
- Canonical block IDs: 60
- Source lineage IDs: 60
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 168 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Row 1: [{"text":""},{"text":"1"},{"text":""}]
Row 2: [{"text":""},{"text":""}]
```


##### 61 · part 1 · eligible

- Input ID: `embed-bede249fd7afb6c08b332d86dd254e81abb088ae9a1357b7e6c9eb5e51d0bdab`
- Source pages: 20
- Canonical block IDs: 61
- Source lineage IDs: 61
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 144 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Row 1: [{"text":""},{"text":"1"}]
Row 2: [{"text":""}]
```


##### 65 · part 1 · eligible

- Input ID: `embed-588af8b17919784a52c0e2b5b64a57abb591e4529ef8a06f580c11fb32991d23`
- Source pages: 20
- Canonical block IDs: 65
- Source lineage IDs: 65
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 144 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset

Row 1: [{"text":""},{"text":"3"}]
Row 2: [{"text":""}]
```


#### caption

##### 1544 · part 1 · excluded

- Input ID: `embed-dcf4abbb1d197dbb0598c74b1d98cfc902995c539287479ecc4ad5854b419129`
- Source pages: 19
- Canonical block IDs: 1544
- Source lineage IDs: 1544
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-390 · part 1 · excluded

- Input ID: `embed-ede3445fa87265f4420e69f5130b5bdcd4dc5909ebae0528ecb5298bd795b34b`
- Source pages: 20
- Canonical block IDs: blk-390
- Source lineage IDs: blk-390
- Previous / next: `None` / `None`
- Related evidence: `1547` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### list

##### 1547 · part 1 · excluded

- Input ID: `embed-b96e4541ae9e3d77875500997f740d2901070556995457035c9c33bb2d15f8e2`
- Source pages: 20
- Canonical block IDs: 1547
- Source lineage IDs: 1547
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (child, explicit), `blk-390` (child, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 4 · part 1 · excluded

- Input ID: `embed-0183e4b0b235aa4de8c2e80c77378a2ad0cbab28a2ee7508eed0c92849b07990`
- Source pages: 20
- Canonical block IDs: 4
- Source lineage IDs: 4
- Previous / next: `None` / `None`
- Related evidence: `blk-368` (child, explicit), `blk-369` (child, explicit), `62` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### text block

##### 62 · part 1 · excluded

- Input ID: `embed-d786b17169612360300d3db227ff3597a67dfada60c70f185d887495db033b19`
- Source pages: 20
- Canonical block IDs: 62
- Source lineage IDs: 62
- Previous / next: `None` / `None`
- Related evidence: `4` (child, explicit), `blk-356` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### image

##### 72 · part 1 · excluded

- Input ID: `embed-1b233b347f5b546817942373fdf1655a8598d3c15ddaacc32bc4472b8a0995e3`
- Source pages: 20
- Canonical block IDs: 72
- Source lineage IDs: 72
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (parent_id, explicit), `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/ff1cfaebd8e96223bd85ecf87eaede82c6c1d4340f3350af3875ec822fe50bdf.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: grouped_source_fragment
- Review flags: none

#### figure

##### figure-20-architecture · part 1 · eligible

- Input ID: `embed-6e92ffba1a58f3db8e634eb82be2c087d32bd9736193bb048f682ea1a31ca642`
- Source pages: 20
- Canonical block IDs: figure-20-architecture, 72
- Source lineage IDs: figure-20-architecture, 72
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1521` (section, explicit)
- Asset references: none
- UTF-8 bytes: 624 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_asset_locator

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix D. A Synthetic SDC Dataset
Figure 4: Architecture for Synthetic Dataset with averaging at zeroth Layer

Visual description: The figure is a diagram showing a neural network architecture. It consists of two main components: a "Focus Net" and a "Classification Net". The "Focus Net" has three layers, each with a number "50" and a square labeled "1". The "Classification Net" has three layers, with the first two layers having a number "50" and the last layer having a number "3". The "Focus Net" is connected to the "Classification Net" through a "SOFTMAX" block.
```


### arXiv:2212.14776v3 [cs.LG] 14 May 2023 / 7. Conclusion / Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset

#### narrative

##### chunk-563b7393b810e53d19171777 · part 1 · eligible

- Input ID: `embed-36abaac6c7a8a3bf8c755624b91e99422a49941a25fe6bef62085c6fe0836f0c`
- Source pages: 21
- Canonical block IDs: 1550
- Source lineage IDs: 1550
- Previous / next: `chunk-d1a2b63020f5d59b1a172657` / `chunk-e648593dfa323e01b88b96c7`
- Related evidence: `chunk-e648593dfa323e01b88b96c7` (next_chunk_id, proximity), `chunk-d1a2b63020f5d59b1a172657` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 604 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 1550[0:475]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset

For CIFAR data we use the CNN architecture with 6 CNN along with 3 linear layers in focus and classification modules. We used Adam optimizer with learning rate of 0.0005 and tuned learning rate over search space of 0.001,0.003,0.0005. For the entropy experiments, we considered the λ values in the set {0.001,0.003,0.005} and trained our models for 3 different random seeds among {0,1,2}. In table 2, Zeroth Layer averaging with entropy regularisation is average over 2 runs.
```


##### chunk-e648593dfa323e01b88b96c7 · part 1 · eligible

- Input ID: `embed-cd949c9482c4e384b8dd0e84edda4c34963c526b3652adb76856cc27d65b2bb1`
- Source pages: 22
- Canonical block IDs: 1558
- Source lineage IDs: 1558
- Previous / next: `chunk-563b7393b810e53d19171777` / `chunk-22158de630cd5b58fe355f58`
- Related evidence: `chunk-22158de630cd5b58fe355f58` (next_chunk_id, proximity), `chunk-563b7393b810e53d19171777` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 191 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1558[0:63]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset

Table 2: Word association table for the case study in Section 2
```


##### chunk-22158de630cd5b58fe355f58 · part 1 · eligible

- Input ID: `embed-a5bf2bbe0d0c8228e5fa454037f2e5add73d318e0b1c5fedebc382bcac8b4a6d`
- Source pages: 23
- Canonical block IDs: 1568
- Source lineage IDs: 1568
- Previous / next: `chunk-e648593dfa323e01b88b96c7` / `chunk-56845a7c50aa3ee962aa5ed0`
- Related evidence: `chunk-56845a7c50aa3ee962aa5ed0` (next_chunk_id, proximity), `chunk-e648593dfa323e01b88b96c7` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 191 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1568[0:63]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset

Table 3: Word association table for the case study in Section 2
```


##### chunk-56845a7c50aa3ee962aa5ed0 · part 1 · eligible

- Input ID: `embed-e3eb28952e658756994a7fe8230efe1c53883688a5c9d300342d3154a33edb3d`
- Source pages: 24
- Canonical block IDs: 1577
- Source lineage IDs: 1577
- Previous / next: `chunk-22158de630cd5b58fe355f58` / `None`
- Related evidence: `chunk-22158de630cd5b58fe355f58` (previous_chunk_id, proximity), `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 191 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 1577[0:63]

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset

Table 4: Word association table for the case study in Section 2
```


#### table

##### table-884 · part 1 · eligible

- Input ID: `embed-a37f456593612f9c3fc74ed5ce6b89b78fb53e02d4cc6fe6ca5777809b18aad5`
- Source pages: 22
- Canonical block IDs: table-884
- Source lineage IDs: table-884, 1553, blk-395, blk-396, blk-397, blk-398, blk-399, blk-400, blk-401, blk-402, blk-403, blk-404, blk-405, blk-407, blk-408, blk-409, blk-410, blk-411, blk-412, blk-413, blk-414, blk-415, blk-416, blk-417, blk-418
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 3548 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset
Headers: ["Category ID","Label","Words associated"]

Row 1: [{"colspan":1,"text":"1"},{"colspan":1,"text":"man"},{"colspan":1,"text":"man, men, woman, women, child, children, kid, kids, girl, girls, boy, boys, male, female, person"}]
Row 2: [{"colspan":1,"text":"2"},{"colspan":1,"text":"bicycles"},{"colspan":1,"text":"bicycles, bicycle, cycles, bike"}]
Row 3: [{"colspan":1,"text":"3"},{"colspan":1,"text":"car"},{"colspan":1,"text":"car, cars, van, volkswagon, vehicles, bmw, automobile, suv"}]
Row 4: [{"colspan":1,"text":"4"},{"colspan":1,"text":"motorcycle"},{"colspan":1,"text":"motorcycle, motorcycles, bike, bikes, motorcyclist, motorized, motor, scooters, motorbikes,"}]
Row 5: [{"colspan":1,"text":"5"},{"colspan":1,"text":"airplane"},{"colspan":1,"text":"airplane, plane, bomber, airplanes, air, crafts, jets, glider, bi-plane aircraft, jet, cargo, airliner,"}]
Row 6: [{"colspan":1,"text":"6"},{"colspan":1,"text":"bus"},{"colspan":1,"text":"bus, school bus, double decker, busses, vehicles"}]
Row 7: [{"colspan":1,"text":"7"},{"colspan":1,"text":"train"},{"colspan":1,"text":"train, train engine, cargo train, rails, locomotive, steam engine, train car, diesel train engine, engine"}]
Row 8: [{"colspan":1,"text":"8"},{"colspan":1,"text":"truck"},{"colspan":1,"text":"truck, fire trucks, tow truck, trucks, pickup truck, trailer, vehicles"}]
Row 9: [{"colspan":1,"text":"9"},{"colspan":1,"text":"boat"},{"colspan":1,"text":"boat, canoe, cargo boat, ship, trawler, sailboats, rafts"}]
Row 10: [{"colspan":1,"text":"10"},{"colspan":1,"text":"traffic light"},{"colspan":1,"text":"traffic light, stop light, red light, green light, traffic sign"}]
Row 11: [{"colspan":1,"text":"11"},{"colspan":1,"text":"fire hydrant"},{"colspan":1,"text":"fire hydrant, firehydrant, hydrant"}]
Row 12: [{"colspan":1,"text":"13"},{"colspan":1,"text":"stop sign"},{"colspan":1,"text":"stop sign, street sign, sign, signs"}]
Row 13: [{"colspan":1,"text":"14"},{"colspan":1,"text":"parking meter"},{"colspan":1,"text":"parking meter, meter"}]
Row 14: [{"colspan":1,"text":"15"},{"colspan":1,"text":"bench"},{"colspan":1,"text":"bench, seat, chairs, lounge"}]
Row 15: [{"colspan":1,"text":"16"},{"colspan":1,"text":"bird"},{"colspan":1,"text":"bird, red robin, parrot, ostrich, swans, ducks, geese, owl, birds, swan, duck, seagull, duckling, flamingos, pigeons, toucan, seagulls"}]
Row 16: [{"colspan":1,"text":"17"},{"colspan":1,"text":"cat"},{"colspan":1,"text":"cat, cats, kitten, kittens, animal, animals"}]
Row 17: [{"colspan":1,"text":"18"},{"colspan":1,"text":"dog"},{"colspan":1,"text":"dog, dogs, bulldog, puppy, pup, animal, animals"}]
Row 18: [{"colspan":1,"text":"19"},{"colspan":1,"text":"horse"},{"colspan":1,"text":"horse, carriage, animal, animals, horses"}]
Row 19: [{"colspan":1,"text":"20"},{"colspan":1,"text":"sheep"},{"colspan":1,"text":"sheep, cattle, animal, animals, lamb, lambs"}]
Row 20: [{"colspan":1,"text":"21"},{"colspan":1,"text":"cow"},{"colspan":1,"text":"cow, cows, calf, calfs, calves, animal, animals, cattle, oxen, ox"}]
Row 21: [{"colspan":1,"text":"22"},{"colspan":1,"text":"elephant"},{"colspan":1,"text":"elephant, elephants, animal, animals"}]
Row 22: [{"colspan":1,"text":"23"},{"colspan":1,"text":"bear"},{"colspan":1,"text":"bear, bears, cub, cubs, animal, animals"}]
Row 23: [{"colspan":1,"text":"24"},{"colspan":1,"text":"zebra"},{"colspan":1,"text":"zebra, zebras, animal, animals"}]
```


##### table-929 · part 1 · eligible

- Input ID: `embed-9cde970d32db7b22754c1e0fd9eea74c38977ca4c76c495ff2de48557a6b3cd9`
- Source pages: 23
- Canonical block IDs: table-929
- Source lineage IDs: table-929, 1561, blk-422, blk-424, blk-425, blk-427, blk-428, blk-429, blk-430, blk-431, blk-432, blk-433, blk-434, blk-435, blk-436, blk-437, blk-438, blk-439, blk-440, blk-442, blk-443, blk-444, blk-445, blk-446, blk-447, blk-448, blk-449, blk-450, blk-451, blk-452, blk-453, blk-454, blk-455, blk-456, blk-457
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 3963 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset
Headers: ["Category ID","Label","Words associated"]

Row 1: [{"colspan":1,"text":"25"},{"colspan":1,"text":"giraffe"},{"colspan":1,"text":"giraffe, giraffes, animal, animals"}]
Row 2: [{"colspan":1,"text":"27"},{"colspan":1,"text":"backpack"},{"colspan":1,"text":"backpack, bag, bags, backpacks, luggage, back pack"}]
Row 3: [{"colspan":1,"text":"28"},{"colspan":1,"text":"umbrella"},{"colspan":1,"text":"umbrealla, umbrellas"}]
Row 4: [{"colspan":1,"text":"31"},{"colspan":1,"text":"handbag"},{"colspan":1,"text":"handbag, handbags, bag, bags, luggage"}]
Row 5: [{"colspan":1,"text":"32"},{"colspan":1,"text":"tie"},{"colspan":1,"text":"tie, ties"}]
Row 6: [{"colspan":1,"text":"33"},{"colspan":1,"text":"suitcase"},{"colspan":1,"text":"suitcase, suitcases, luggage, suit case"}]
Row 7: [{"colspan":1,"text":"34"},{"colspan":1,"text":"frisbee"},{"colspan":1,"text":"frisbee, frisbees, frizbee, frizbees, frisk bee"}]
Row 8: [{"colspan":1,"text":"35"},{"colspan":1,"text":"skis"},{"colspan":1,"text":"skis, skiing, skier, skiers, ski, spikes, ski"}]
Row 9: [{"colspan":1,"text":"36"},{"colspan":1,"text":"snowboard"},{"colspan":1,"text":"snowboard, snowboarding, snowboarder, snow board, ski boarder"}]
Row 10: [{"colspan":1,"text":"37"},{"colspan":1,"text":"sports ball"},{"colspan":1,"text":"sports ball, ball, soccer, baseball, tennis ball, football, volleyball, basketball, soccer ball, soccer balls"}]
Row 11: [{"colspan":1,"text":"38"},{"colspan":1,"text":"kite"},{"colspan":1,"text":"kite, object, kites"}]
Row 12: [{"colspan":1,"text":"39"},{"colspan":1,"text":"baseball bat"},{"colspan":1,"text":"baseball bat, bat, bats"}]
Row 13: [{"colspan":1,"text":"40"},{"colspan":1,"text":"baseball glove"},{"colspan":1,"text":"baseball glove, baseball gloves, gloves, glove, catcher, catch, mitt"}]
Row 14: [{"colspan":1,"text":"41"},{"colspan":1,"text":"skateboard"},{"colspan":1,"text":"skateboard, skateboarders, skateboarder, skate board, skateboarding, skate boarding"}]
Row 15: [{"colspan":1,"text":"42"},{"colspan":1,"text":"surfboard"},{"colspan":1,"text":"surfboard, surf board, surfer, boogie, board, wakeboard, surfing"}]
Row 16: [{"colspan":1,"text":"43"},{"colspan":1,"text":"tennis racket"},{"colspan":1,"text":"tennis racket, tennis racket, tennis rackets, rackets"}]
Row 17: [{"colspan":1,"text":"44"},{"colspan":1,"text":"bottle"},{"colspan":1,"text":"bottle, bottles, soda, soda, can, drinks, water bottle, water jars"}]
Row 18: [{"colspan":1,"text":"46"},{"colspan":1,"text":"wine glass"},{"colspan":1,"text":"wine glass, wine glasses, glass, glasses, drink, drinking, drinks"}]
Row 19: [{"colspan":1,"text":"47"},{"colspan":1,"text":"cup"},{"colspan":1,"text":"cup, cups, mug, mugs, drink, coffee, tea"}]
Row 20: [{"colspan":1,"text":"48"},{"colspan":1,"text":"fork"},{"colspan":1,"text":"fork, forks, silverware"}]
Row 21: [{"colspan":1,"text":"49"},{"colspan":1,"text":"knife"},{"colspan":1,"text":"knife, knives, silverware"}]
Row 22: [{"colspan":1,"text":"50"},{"colspan":1,"text":"spoon"},{"colspan":1,"text":"spoon, spoons, silverware"}]
Row 23: [{"colspan":1,"text":"51"},{"colspan":1,"text":"bowl"},{"colspan":1,"text":"bowl, bowls, dishes, dish, cup, cups"}]
Row 24: [{"colspan":1,"text":"52"},{"colspan":1,"text":"banana"},{"colspan":1,"text":"banana, bananas, fruit, fruits"}]
Row 25: [{"colspan":1,"text":"53"},{"colspan":1,"text":"apple"},{"colspan":1,"text":"apple, apples, fruit, fruits"}]
Row 26: [{"colspan":1,"text":"54"},{"colspan":1,"text":"sandwich"},{"colspan":1,"text":"sandwich, hamburger, hamburgers, burgers, sandwiches, burger, bun"}]
Row 27: [{"colspan":1,"text":"55"},{"colspan":1,"text":"orange"},{"colspan":1,"text":"orange, oranges, fruit, fruits"}]
Row 28: [{"colspan":1,"text":"56"},{"colspan":1,"text":"broccoli"},{"colspan":1,"text":"broccoli, vegetables, vegetable, food, meal"}]
```


##### table-929 · part 2 · eligible

- Input ID: `embed-b03e56f8cb627f87e9443a44f31337dd26ca38d174c01381c23006093da3ee69`
- Source pages: 23
- Canonical block IDs: table-929
- Source lineage IDs: table-929, 1561, blk-422, blk-424, blk-425, blk-427, blk-428, blk-429, blk-430, blk-431, blk-432, blk-433, blk-434, blk-435, blk-436, blk-437, blk-438, blk-439, blk-440, blk-442, blk-443, blk-444, blk-445, blk-446, blk-447, blk-448, blk-449, blk-450, blk-451, blk-452, blk-453, blk-454, blk-455, blk-456, blk-457
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 893 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset
Headers: ["Category ID","Label","Words associated"]

Row 29: [{"colspan":1,"text":"57"},{"colspan":1,"text":"carrot"},{"colspan":1,"text":"carrot, carrots, vegetable, vegetables, food, meal"}]
Row 30: [{"colspan":1,"text":"58"},{"colspan":1,"text":"hot dog"},{"colspan":1,"text":"hot dog, hot dogs, hotdog, hotdogs, sandwich, sandwiches, bun"}]
Row 31: [{"colspan":1,"text":"59"},{"colspan":1,"text":"pizza"},{"colspan":1,"text":"pizza, bread, baked, pizzas, food"}]
Row 32: [{"colspan":1,"text":"60"},{"colspan":1,"text":"donut"},{"colspan":1,"text":"donut, donuts, cookies, baked, pastries, doughnuts, doughnut, food, dessert, pie"}]
Row 33: [{"colspan":1,"text":"61"},{"colspan":1,"text":"cake"},{"colspan":1,"text":"cake, cakes, pastries, pastry, dessert, pie"}]
```


##### table-961 · part 1 · eligible

- Input ID: `embed-4bb927519fe64f91bdf71277ff2b41233cc8b9587f0b79ca1b5a08f07d5a7221`
- Source pages: 24
- Canonical block IDs: table-961
- Source lineage IDs: table-961, 1571, blk-461, blk-462, blk-463, blk-464, blk-466, blk-467, blk-468, blk-469, blk-470, blk-471, blk-472, blk-473, blk-474, blk-475, blk-476, blk-478, blk-479, blk-480, blk-481, blk-482, blk-483, blk-484
- Previous / next: `None` / `None`
- Related evidence: `1158` (section, explicit), `1443` (section, explicit), `1549` (section, explicit)
- Asset references: none
- UTF-8 bytes: 3373 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:2212.14776v3 [cs.LG] 14 May 2023
7. Conclusion
Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset
Headers: ["Category ID","Label","Words associated"]

Row 1: [{"colspan":1,"text":"62"},{"colspan":1,"text":"chair"},{"colspan":1,"text":"chair, chairs, furniture, furnitures"}]
Row 2: [{"colspan":1,"text":"63"},{"colspan":1,"text":"couch"},{"colspan":1,"text":"couch, couches, furniture, furnitures, recliner, recliners"}]
Row 3: [{"colspan":1,"text":"64"},{"colspan":1,"text":"potted plant"},{"colspan":1,"text":"potted plant, potted plants, pot, pots, plants, plant, vases, flowers, flower, leaves, leaf"}]
Row 4: [{"colspan":1,"text":"65"},{"colspan":1,"text":"bed"},{"colspan":1,"text":"bed, beds, furniture, furnitures"}]
Row 5: [{"colspan":1,"text":"67"},{"colspan":1,"text":"dining table"},{"colspan":1,"text":"dinning table, table, tables, furniture, furnitures, dinner table"}]
Row 6: [{"colspan":1,"text":"70"},{"colspan":1,"text":"toilet"},{"colspan":1,"text":"toilet, bathroom, restroom, toilette seat"}]
Row 7: [{"colspan":1,"text":"72"},{"colspan":1,"text":"tv"},{"colspan":1,"text":"tv, screen, t.v., television, monitor, monitors, televisions"}]
Row 8: [{"colspan":1,"text":"73"},{"colspan":1,"text":"laptop"},{"colspan":1,"text":"laptop, computer, monitor, computers, monitors, laptops"}]
Row 9: [{"colspan":1,"text":"74"},{"colspan":1,"text":"mouse"},{"colspan":1,"text":"mouse"}]
Row 10: [{"colspan":1,"text":"75"},{"colspan":1,"text":"remote"},{"colspan":1,"text":"remote, remotes, controller"}]
Row 11: [{"colspan":1,"text":"76"},{"colspan":1,"text":"keyboard"},{"colspan":1,"text":"keyboard, key board, keyboards"}]
Row 12: [{"colspan":1,"text":"77"},{"colspan":1,"text":"cell phone"},{"colspan":1,"text":"cell phone, cell, phone, phones, mobiles, mobile"}]
Row 13: [{"colspan":1,"text":"78"},{"colspan":1,"text":"microwave"},{"colspan":1,"text":"microwave, appliances, appliance"}]
Row 14: [{"colspan":1,"text":"79"},{"colspan":1,"text":"oven"},{"colspan":1,"text":"oven, appliances, appliance"}]
Row 15: [{"colspan":1,"text":"80"},{"colspan":1,"text":"toaster"},{"colspan":1,"text":"toaster, appliances, appliance"}]
Row 16: [{"colspan":1,"text":"81"},{"colspan":1,"text":"sink"},{"colspan":1,"text":"sink"}]
Row 17: [{"colspan":1,"text":"82"},{"colspan":1,"text":"refrigerator"},{"colspan":1,"text":"refrigerator, fridge, refrigerators, fridges"}]
Row 18: [{"colspan":1,"text":"84"},{"colspan":1,"text":"book"},{"colspan":1,"text":"book, books"}]
Row 19: [{"colspan":1,"text":"85"},{"colspan":1,"text":"clock"},{"colspan":1,"text":"clock, clocks"}]
Row 20: [{"colspan":1,"text":"86"},{"colspan":1,"text":"vase"},{"colspan":1,"text":"vase, vases, bouquet, pot"}]
Row 21: [{"colspan":1,"text":"87"},{"colspan":1,"text":"scissors"},{"colspan":1,"text":"scissors"}]
Row 22: [{"colspan":1,"text":"88"},{"colspan":1,"text":"teddy bear"},{"colspan":1,"text":"teddy bear, toy, soft toy, stuffed animal, teddy, panda bear, teddy bears, stuffed animals,stuff bears, stuffed panda, bear, doll, dolls, stuffed bear, stuffed bears"}]
Row 23: [{"colspan":1,"text":"89"},{"colspan":1,"text":"hair drier"},{"colspan":1,"text":"hair drier, hair dryer, hairdryer, hair products, hair product, blow dryer"}]
Row 24: [{"colspan":1,"text":"90"},{"colspan":1,"text":"toothbrush"},{"colspan":1,"text":"toothbrush, brush, object, tooth, brush"}]
```


