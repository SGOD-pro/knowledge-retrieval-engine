# Chunk review for 1706.03762v7.pdf

Selected title: arXiv:1706.03762v7 [cs.CL] 2 Aug 2023

Artifact: tracked publication recovered from bae15a2295899c350ad920f4eacdf4dad3f141f4. Canonical status: COMPLETE.

Flags are heuristics unless a human spot check confirms the defect. The exact payload and terminal newline are available in embedding_inputs.json.

## Semantic spot checks

- **Confirmed title defect.** Page 1 is titled Attention Is All You Need. Every input is instead prefixed with the arXiv side note, the first level 1 canonical heading.
- **Confirmed figure description defects.** In page 4 Figure 2, the three V/K/Q projections belong to the right multi-head panel. Block 119 calls this the scaled dot-product mechanism and gives the wrong operation order. Block 118 reverses Scale, Mask, and SoftMax in the left panel. Neither input binds to the Figure 2 caption.
- **Formula and table spot checks.** Formula-183 preserves both page 6 sinusoidal LaTeX expressions and the section heading, but lacks the adjacent explanatory prose. The displayed page 4 attention equation has no typed formula input. Page 6 Table 1 retains the Self-Attention row and its complexity values.
- **Boundary spot checks.** Chunk chunk-1499f5dbad2a342b963b02c6 begins mid-sentence at ‘of this work’. Chunk chunk-57397c3d194ae2875f38fc04 ends at a colon introducing regularization details.

## Automated summary

Eligible: 46. Excluded: 26. Maximum input: 2098 UTF-8 bytes. Narrative overlap: 3.76%.

- figure_has_no_asset_locator: 3
- figure_has_no_canonical_caption: 3
- formula_has_no_explicit_surrounding_prose: 1
- less_than_100_new_narrative_bytes: 2
- source_paragraph_ends_without_sentence_punctuation: 5
- starts_inside_sentence_boundary_candidate: 7
- tiny_body_under_120_bytes: 2

## Section and evidence review

### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023

#### narrative

##### chunk-bd3c8019e7b6ba6c33965812 · part 1 · eligible

- Input ID: `embed-fe5e17851ebbe62a07ac1a160abef6a0d2e612547f0bf88d99846438c0711d9b`
- Source pages: 1
- Canonical block IDs: 70
- Source lineage IDs: 70
- Previous / next: `None` / `chunk-ef112c7f948f807daacf76bc`
- Related evidence: `chunk-ef112c7f948f807daacf76bc` (next_chunk_id, proximity), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 212 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 70[0:173]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023

Provided proper attribution is provided, Google hereby grants permission to reproduce the tables and figures in this paper solely for use in journalistic or scholarly works.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / Attention Is All You Need

#### narrative

##### chunk-ef112c7f948f807daacf76bc · part 1 · eligible

- Input ID: `embed-895189cf16999da36a146df4e60a027f76f7c8bfea54390aee72561d84b0caf7`
- Source pages: 1
- Canonical block IDs: 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 91
- Source lineage IDs: 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 91
- Previous / next: `chunk-bd3c8019e7b6ba6c33965812` / `chunk-1499f5dbad2a342b963b02c6`
- Related evidence: `chunk-1499f5dbad2a342b963b02c6` (next_chunk_id, proximity), `chunk-bd3c8019e7b6ba6c33965812` (previous_chunk_id, proximity), `72` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2095 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 74[0:15], 75[0:32], 76[0:13], 77[0:28], 78[0:12], 79[0:32], 80[0:47], 81[0:12], 82[0:32], 83[0:17], 84[0:42], 85[0:14], 86[0:36], 87[0:46], 88[0:8], 89[0:1138], 91[0:451]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
Attention Is All You Need

Ashish Vaswani∗

Google Brain avaswani@google.com

Noam Shazeer∗

Google Brain noam@google.com

Niki Parmar∗

Google Research nikip@google.com

Jakob Uszkoreit∗ Google Research usz@google.com

Llion Jones∗

Google Research llion@google.com

Aidan N. Gomez∗ †

University of Toronto aidan@cs.toronto.edu

Łukasz Kaiser∗

Google Brain lukaszkaiser@google.com

Illia Polosukhin∗ ‡ illia.polosukhin@gmail.com

Abstract

The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely. Experiments on two machine translation tasks show these models to be superior in quality while being more parallelizable and requiring significantly less time to train. Our model achieves 28.4 BLEU on the WMT 2014 Englishto-German translation task, improving over the existing best results, including ensembles, by over 2 BLEU. On the WMT 2014 English-to-French translation task, our model establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs, a small fraction of the training costs of the best models from the literature. We show that the Transformer generalizes well to other tasks by applying it successfully to English constituency parsing both with large and limited training data.

∗Equal contribution. Listing order is random. Jakob proposed replacing RNNs with self-attention and started the effort to evaluate this idea. Ashish, with Illia, designed and implemented the first Transformer models and has been crucially involved in every aspect of this work. Noam proposed scaled dot-product attention, multi-head attention and the parameter-free position representation and became the other person involved in nearly every detail. 
```


##### chunk-1499f5dbad2a342b963b02c6 · part 1 · eligible

- Input ID: `embed-17493865325074d9e343a2297026442de29a20fcb87e79846ca20a7bbcbb9f4e`
- Source pages: 1
- Canonical block IDs: 91, 92, 93
- Source lineage IDs: 91, 92, 93
- Previous / next: `chunk-ef112c7f948f807daacf76bc` / `chunk-f5dbcc470d3836ec23169121`
- Related evidence: `chunk-f5dbcc470d3836ec23169121` (next_chunk_id, proximity), `chunk-ef112c7f948f807daacf76bc` (previous_chunk_id, proximity), `72` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 884 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 91[264:905], 92[0:80], 93[0:90]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
Attention Is All You Need

of this work. Noam proposed scaled dot-product attention, multi-head attention and the parameter-free position representation and became the other person involved in nearly every detail. Niki designed, implemented, tuned and evaluated countless model variants in our original codebase and tensor2tensor. Llion also experimented with novel model variants, was responsible for our initial codebase, and efficient inference and visualizations. Lukasz and Aidan spent countless long days designing various parts of and implementing tensor2tensor, replacing our earlier codebase, greatly improving results and massively accelerating our research.

†Work performed while at Google Brain. ‡Work performed while at Google Research.

31st Conference on Neural Information Processing Systems (NIPS 2017), Long Beach, CA, USA.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 1 Introduction

#### narrative

##### chunk-f5dbcc470d3836ec23169121 · part 1 · eligible

- Input ID: `embed-7cd23ccb49187f2dbac86f5ac8aadabb7f4227f7fc5b97923f572fe21862d134`
- Source pages: 2
- Canonical block IDs: 96, 97, 98, 99
- Source lineage IDs: 96, 97, 98, 99
- Previous / next: `chunk-1499f5dbad2a342b963b02c6` / `chunk-b38cf660db495e56142ff958`
- Related evidence: `chunk-b38cf660db495e56142ff958` (next_chunk_id, proximity), `chunk-1499f5dbad2a342b963b02c6` (previous_chunk_id, proximity), `94` (section, explicit), `95` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1962 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 96[0:416], 97[0:755], 98[0:346], 99[0:383]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
1 Introduction

Recurrent neural networks, long short-term memory [13] and gated recurrent [7] neural networks in particular, have been firmly established as state of the art approaches in sequence modeling and transduction problems such as language modeling and machine translation [35, 2, 5]. Numerous efforts have since continued to push the boundaries of recurrent language models and encoder-decoder architectures [38, 24, 15].

Recurrent models typically factor computation along the symbol positions of the input and output sequences. Aligning the positions to steps in computation time, they generate a sequence of hidden states ht, as a function of the previous hidden state ht−1 and the input for position t. This inherently sequential nature precludes parallelization within training examples, which becomes critical at longer sequence lengths, as memory constraints limit batching across examples. Recent work has achieved significant improvements in computational efficiency through factorization tricks [21] and conditional computation [32], while also improving model performance in case of the latter. The fundamental constraint of sequential computation, however, remains.

Attention mechanisms have become an integral part of compelling sequence modeling and transduction models in various tasks, allowing modeling of dependencies without regard to their distance in the input or output sequences [2, 19]. In all but a few cases [27], however, such attention mechanisms are used in conjunction with a recurrent network.

In this work we propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies between input and output. The Transformer allows for significantly more parallelization and can reach a new state of the art in translation quality after being trained for as little as twelve hours on eight P100 GPUs.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 2 Background

#### narrative

##### chunk-b38cf660db495e56142ff958 · part 1 · eligible

- Input ID: `embed-97b78580cfaec76384fbe5a3f331802444b35eb7ae4e29f4ce829b0b7c5b9e75`
- Source pages: 2
- Canonical block IDs: 101, 102, 103, 104
- Source lineage IDs: 101, 102, 103, 104
- Previous / next: `chunk-f5dbcc470d3836ec23169121` / `chunk-060f7566b12bf4e221788c73`
- Related evidence: `chunk-060f7566b12bf4e221788c73` (next_chunk_id, proximity), `chunk-f5dbcc470d3836ec23169121` (previous_chunk_id, proximity), `100` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1866 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 101[0:825], 102[0:393], 103[0:217], 104[0:373]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
2 Background

The goal of reducing sequential computation also forms the foundation of the Extended Neural GPU [16], ByteNet [18] and ConvS2S [9], all of which use convolutional neural networks as basic building block, computing hidden representations in parallel for all input and output positions. In these models, the number of operations required to relate signals from two arbitrary input or output positions grows in the distance between positions, linearly for ConvS2S and logarithmically for ByteNet. This makes it more difficult to learn dependencies between distant positions [12]. In the Transformer this is reduced to a constant number of operations, albeit at the cost of reduced effective resolution due to averaging attention-weighted positions, an effect we counteract with Multi-Head Attention as described in section 3.2.

Self-attention, sometimes called intra-attention is an attention mechanism relating different positions of a single sequence in order to compute a representation of the sequence. Self-attention has been used successfully in a variety of tasks including reading comprehension, abstractive summarization, textual entailment and learning task-independent sentence representations [4, 27, 28, 22].

End-to-end memory networks are based on a recurrent attention mechanism instead of sequencealigned recurrence and have been shown to perform well on simple-language question answering and language modeling tasks [34].

To the best of our knowledge, however, the Transformer is the first transduction model relying entirely on self-attention to compute representations of its input and output without using sequencealigned RNNs or convolution. In the following sections, we will describe the Transformer, motivate self-attention and discuss its advantages over models such as [17, 18] and [9].
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture

#### narrative

##### chunk-060f7566b12bf4e221788c73 · part 1 · eligible

- Input ID: `embed-cb0f1b1c07ee334178099a3e10aa14e644671fbb574d4207b8509284ee5892c9`
- Source pages: 2
- Canonical block IDs: 106
- Source lineage IDs: 106
- Previous / next: `chunk-b38cf660db495e56142ff958` / `chunk-973728fe07b52d84efe33fce`
- Related evidence: `chunk-973728fe07b52d84efe33fce` (next_chunk_id, proximity), `chunk-b38cf660db495e56142ff958` (previous_chunk_id, proximity), `105` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 536 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 106[0:476]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture

Most competitive neural sequence transduction models have an encoder-decoder structure [5, 2, 35]. Here, the encoder maps an input sequence of symbol representations (x1,...,xn) to a sequence of continuous representations z = (z1,...,zn). Given z, the decoder then generates an output sequence (y1,...,ym) of symbols one element at a time. At each step the model is auto-regressive [10], consuming the previously generated symbols as additional input when generating the next.
```


##### chunk-973728fe07b52d84efe33fce · part 1 · eligible

- Input ID: `embed-5b51ba5a3f1ed60580f42e7715b733c6255277ae1d912abd1bb7c645790ceb47`
- Source pages: 3
- Canonical block IDs: 110
- Source lineage IDs: 110
- Previous / next: `chunk-060f7566b12bf4e221788c73` / `chunk-74bbc3196d34d7fdadd47a34`
- Related evidence: `chunk-74bbc3196d34d7fdadd47a34` (next_chunk_id, proximity), `chunk-060f7566b12bf4e221788c73` (previous_chunk_id, proximity), `105` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 273 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 110[0:213]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture

The Transformer follows this overall architecture using stacked self-attention and point-wise, fully connected layers for both the encoder and decoder, shown in the left and right halves of Figure 1, respectively.
```


#### figure

##### 108 · part 1 · eligible

- Input ID: `embed-9ce48d4f1f4e800516261b766e5f3d21f0c54506c8f991b186e0e8c48ed563a3`
- Source pages: 3
- Canonical block IDs: 108
- Source lineage IDs: 108
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `94` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/d7873a703c52a63767abe26c79bb7e7f64e0396f647cf219aeccfd6756799c24.png
- UTF-8 bytes: 698 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture

Visual description: The figure is a flowchart showing the architecture of a Transformer model. It includes Inputs and Outputs sections, with Inputs on the left and Outputs on the right. The Inputs section has a block labeled "Input Embedding" with an arrow pointing to "Positional Encoding." The Outputs section has a block labeled "Output Embedding" with an arrow pointing to "Positional Encoding." The central part of the flowchart shows multiple layers of "Add &amp; Norm," "Feed Forward," "Multi-Head Attention," and "Masked Multi-Head Attention." The Output Probabilities section at the top has blocks labeled "Softmax" and "Linear."
```


#### caption

##### 109 · part 1 · excluded

- Input ID: `embed-db573ec38560201f58c705c8f8e9c148da52ecbeca5ff1f1fd14dd1a55e25c46`
- Source pages: 3
- Canonical block IDs: 109
- Source lineage IDs: 109
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.1 Encoder and Decoder Stacks

#### narrative

##### chunk-74bbc3196d34d7fdadd47a34 · part 1 · eligible

- Input ID: `embed-acd22228356e39a3ef1ecc7edf9a253ef3f27ffb63d225a778362e7b303188cb`
- Source pages: 3
- Canonical block IDs: 112, 113
- Source lineage IDs: 112, 113
- Previous / next: `chunk-973728fe07b52d84efe33fce` / `chunk-0cc6749093cd8d007cc6c00f`
- Related evidence: `chunk-0cc6749093cd8d007cc6c00f` (next_chunk_id, proximity), `chunk-973728fe07b52d84efe33fce` (previous_chunk_id, proximity), `105` (section, explicit), `111` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1406 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 112[0:628], 113[0:685]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.1 Encoder and Decoder Stacks

Encoder: The encoder is composed of a stack of N = 6 identical layers. Each layer has two sub-layers. The first is a multi-head self-attention mechanism, and the second is a simple, positionwise fully connected feed-forward network. We employ a residual connection [11] around each of the two sub-layers, followed by layer normalization [1]. That is, the output of each sub-layer is LayerNorm(x + Sublayer(x)), where Sublayer(x) is the function implemented by the sub-layer itself. To facilitate these residual connections, all sub-layers in the model, as well as the embedding layers, produce outputs of dimension dmodel = 512.

Decoder: The decoder is also composed of a stack of N = 6 identical layers. In addition to the two sub-layers in each encoder layer, the decoder inserts a third sub-layer, which performs multi-head attention over the output of the encoder stack. Similar to the encoder, we employ residual connections around each of the sub-layers, followed by layer normalization. We also modify the self-attention sub-layer in the decoder stack to prevent positions from attending to subsequent positions. This masking, combined with fact that the output embeddings are offset by one position, ensures that the predictions for position i can depend only on the known outputs at positions less than i.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.2 Attention

#### narrative

##### chunk-0cc6749093cd8d007cc6c00f · part 1 · eligible

- Input ID: `embed-9c9722d6b070944a176938d8e46bb4b6f0258772c386b5b74f3c1a7130b750f3`
- Source pages: 3
- Canonical block IDs: 115
- Source lineage IDs: 115
- Previous / next: `chunk-74bbc3196d34d7fdadd47a34` / `chunk-743690c58df6cc6062d8d26d`
- Related evidence: `chunk-743690c58df6cc6062d8d26d` (next_chunk_id, proximity), `chunk-74bbc3196d34d7fdadd47a34` (previous_chunk_id, proximity), `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 274 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 115[0:200]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention

An attention function can be described as mapping a query and a set of key-value pairs to an output, where the query, keys, values, and output are all vectors. The output is computed as a weighted sum
```


##### chunk-743690c58df6cc6062d8d26d · part 1 · eligible

- Input ID: `embed-5f5cbadce04f1ea7c4e7d73900aa6a69b8882518facee8b3982be70de95fd9da`
- Source pages: 4
- Canonical block IDs: 121
- Source lineage IDs: 121
- Previous / next: `chunk-0cc6749093cd8d007cc6c00f` / `chunk-7578e29521491eeda0679b89`
- Related evidence: `chunk-7578e29521491eeda0679b89` (next_chunk_id, proximity), `chunk-0cc6749093cd8d007cc6c00f` (previous_chunk_id, proximity), `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 209 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 121[0:135]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention

of the values, where the weight assigned to each value is computed by a compatibility function of the query with the corresponding key.
```


#### caption

##### 117 · part 1 · excluded

- Input ID: `embed-4e6f8ea0d3fd8395ba454267f66ed82eb138afbd958feee366348519b114d255`
- Source pages: 4
- Canonical block IDs: 117
- Source lineage IDs: 117
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-46 · part 1 · excluded

- Input ID: `embed-7658063ca08c311cf6d28d34582c01ae70eed3ee147f575032f1d29753e2867d`
- Source pages: 4
- Canonical block IDs: blk-46
- Source lineage IDs: blk-46
- Previous / next: `None` / `None`
- Related evidence: `120` (parent_id, explicit), `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### figure

##### 119 · part 1 · eligible

- Input ID: `embed-1a438e645ac23c29089726f4df0b88aa54e306f1907d1ddea9039424214165e0`
- Source pages: 4
- Canonical block IDs: 119
- Source lineage IDs: 119
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/deb111e4eed1afbec14726773a11528798c72b1bcbb388ffab0846f33bc48fb0.png
- UTF-8 bytes: 414 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention

Visual description: The figure shows a diagram of a scaled dot-product attention mechanism. It consists of three linear layers, labeled as V, K, and Q. The output of the linear layers is concatenated and then passed through a scaled dot-product attention layer. The output of the attention layer is then passed through another linear layer.
```


##### 118 · part 1 · eligible

- Input ID: `embed-26be6a1bcbd783d0d48a8ba96f372dafe0fa161ec7cb0ae7e3404f536a43b9ee`
- Source pages: 4
- Canonical block IDs: 118
- Source lineage IDs: 118
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/0470fe40dfb95b9d20e18e4eae8939f31f9a28ebcd1357672a40ab771486866f.png
- UTF-8 bytes: 298 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention

Visual description: The figure shows a flowchart of a process involving matrices Q, K, and V. The process starts with MatMul, followed by SoftMax, then an optional Mask, and ends with Scale. The final step is another MatMul.
```


#### list

##### 120 · part 1 · excluded

- Input ID: `embed-de3289419af190384d685fb045e86999667ae3dc7fcf4c8f4796afac14cb6c33`
- Source pages: 4
- Canonical block IDs: 120
- Source lineage IDs: 120
- Previous / next: `None` / `None`
- Related evidence: `blk-46` (child, explicit), `105` (section, explicit), `114` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.2 Attention / 3.2.1 Scaled Dot-Product Attention

#### narrative

##### chunk-7578e29521491eeda0679b89 · part 1 · eligible

- Input ID: `embed-a91bec5e6a241b1368d34de89ba67c4b05d8daddb3df139bc76769e6efc62421`
- Source pages: 4
- Canonical block IDs: 123, 125, 127, 126, 130, 131, 132, 136, 135, 137, 141, 140
- Source lineage IDs: 123, 125, 127, 126, 130, 131, 132, 136, 135, 137, 141, 140
- Previous / next: `chunk-743690c58df6cc6062d8d26d` / `chunk-f4be236312681761742043af`
- Related evidence: `chunk-f4be236312681761742043af` (next_chunk_id, proximity), `chunk-743690c58df6cc6062d8d26d` (previous_chunk_id, proximity), `105` (section, explicit), `114` (section, explicit), `122` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1622 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 123[0:301], 125[0:221], 127[0:7], 126[0:28], 130[0:6], 131[0:201], 132[0:6], 136[0:320], 135[0:1], 137[0:390], 141[0:1], 140[0:1]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention
3.2.1 Scaled Dot-Product Attention

We call our particular attention "Scaled Dot-Product Attention" (Figure 2). The input consists of queries and keys of dimension dk, and values of dimension dv. We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values.

In practice, we compute the attention function on a set of queries simultaneously, packed together into a matrix Q. The keys and values are also packed together into matrices K and V . We compute the matrix of outputs as:

QKT √dk

Attention(Q,K,V ) = softmax(

)V (1)

The two most commonly used attention functions are additive attention [2], and dot-product (multiplicative) attention. Dot-product attention is identical to our algorithm, except for the scaling factor

of √1d

. Additive attention computes the compatibility function using a feed-forward network with a single hidden layer. While the two are similar in theoretical complexity, dot-product attention is much faster and more space-efficient in practice, since it can be implemented using highly optimized matrix multiplication code.

k

While for small values of dk the two mechanisms perform similarly, additive attention outperforms dot product attention without scaling for larger values of dk [3]. We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients 4. To counteract this effect, we scale the dot products by √1d

.

k
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.2 Attention / 3.2.2 Multi-Head Attention

#### narrative

##### chunk-f4be236312681761742043af · part 1 · eligible

- Input ID: `embed-0119580c25509a495ad0822b2b9a489ffe44f67654cc81258425e89d23948b67`
- Source pages: 4, 5
- Canonical block IDs: 143, 144, 146, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, blk-76, blk-78, blk-79
- Source lineage IDs: 143, 144, 146, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, blk-76, blk-78, blk-79
- Previous / next: `chunk-7578e29521491eeda0679b89` / `chunk-c4fe83ce5c8d320f02ba3129`
- Related evidence: `chunk-c4fe83ce5c8d320f02ba3129` (next_chunk_id, proximity), `158` (parent_id, explicit), `159` (parent_id, explicit), `chunk-7578e29521491eeda0679b89` (previous_chunk_id, proximity), `105` (section, explicit), `114` (section, explicit), `142` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2060 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 143[0:203], 144[0:201], 146[0:217], 148[0:119], 149[0:189], 150[0:45], 151[0:41], 152[0:53], 153[0:18], 154[0:18], 155[0:21], 156[0:9], 157[0:257], blk-76[0:111], blk-78[0:364], blk-79[0:46]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention
3.2.2 Multi-Head Attention

Instead of performing a single attention function with dmodel-dimensional keys, values and queries, we found it beneficial to linearly project the queries, keys and values h times with different, learned

linear projections to dk, dk and dv dimensions, respectively. On each of these projected versions of queries, keys and values we then perform the attention function in parallel, yielding dv-dimensional

4To illustrate why the dot products get large, assume that the components of q and k are independent random variables with mean 0 and variance 1. Then their dot product, q · k = di=1k qiki, has mean 0 and variance dk.

output values. These are concatenated and once again projected, resulting in the final values, as depicted in Figure 2.

Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. With a single attention head, averaging inhibits this.

MultiHead(Q,K,V ) = Concat(head1,...,headh)WO

where headi = Attention(QWiQ,KWiK,V WiV )

Where the projections are parameter matrices WiQ ∈ Rd

model×dk, WiK ∈ Rd

model×dk, WiV ∈ Rd

model×dv and WO ∈ Rhd

v×dmodel.

In this work we employ h = 8 parallel attention layers, or heads. For each of these we use dk = dv = dmodel/h = 64. Due to the reduced dimension of each head, the total computational cost is similar to that of single-head attention with full dimensionality.

3.2.3 Applications of Attention in our Model The Transformer uses multi-head attention in three different ways:

• In "encoder-decoder attention" layers, the queries come from the previous decoder layer, and the memory keys and values come from the output of the encoder. This allows every position in the decoder to attend over all positions in the input sequence. This mimics the typical encoder-decoder attention mechanisms in sequence-to-sequence models such as [38, 2, 9].

• The encoder contains self-attention layers. 
```


##### chunk-c4fe83ce5c8d320f02ba3129 · part 1 · eligible

- Input ID: `embed-a93987ce0f15d219fe3b2eeee17f49833f95bba1f02ccf613f606b542ffeab99`
- Source pages: 5
- Canonical block IDs: blk-78, blk-79, blk-80
- Source lineage IDs: blk-78, blk-79, blk-80
- Previous / next: `chunk-f4be236312681761742043af` / `chunk-fb0ce57ca224149a3edab983`
- Related evidence: `chunk-fb0ce57ca224149a3edab983` (next_chunk_id, proximity), `159` (parent_id, explicit), `chunk-f4be236312681761742043af` (previous_chunk_id, proximity), `105` (section, explicit), `114` (section, explicit), `142` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 983 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-78[230:364], blk-79[0:291], blk-80[0:445]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.2 Attention
3.2.2 Multi-Head Attention

in the input sequence. This mimics the typical encoder-decoder attention mechanisms in sequence-to-sequence models such as [38, 2, 9].

• The encoder contains self-attention layers. In a self-attention layer all of the keys, values and queries come from the same place, in this case, the output of the previous layer in the encoder. Each position in the encoder can attend to all positions in the previous layer of the encoder.

• Similarly, self-attention layers in the decoder allow each position in the decoder to attend to all positions in the decoder up to and including that position. We need to prevent leftward information flow in the decoder to preserve the auto-regressive property. We implement this inside of scaled dot-product attention by masking out (setting to −∞) all values in the input of the softmax which correspond to illegal connections. See Figure 2.
```


#### list

##### 158 · part 1 · excluded

- Input ID: `embed-d6a876c130ba1e4e7d167f3d02861350d51c77c3be65ca91eb7738e4b4036193`
- Source pages: 5
- Canonical block IDs: 158
- Source lineage IDs: 158
- Previous / next: `None` / `None`
- Related evidence: `blk-76` (child, explicit), `105` (section, explicit), `114` (section, explicit), `142` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 159 · part 1 · excluded

- Input ID: `embed-66dac3107cb324e325ba653c7050024f0eb3152a1e7fef228f61c7caecb4566c`
- Source pages: 5
- Canonical block IDs: 159
- Source lineage IDs: 159
- Previous / next: `None` / `None`
- Related evidence: `blk-78` (child, explicit), `blk-79` (child, explicit), `blk-80` (child, explicit), `105` (section, explicit), `114` (section, explicit), `142` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.3 Position-wise Feed-Forward Networks

#### narrative

##### chunk-fb0ce57ca224149a3edab983 · part 1 · eligible

- Input ID: `embed-57f863b3dfcb829d86190bbecea11a5a907755062b544cbbe2ae8dc6a6ed92d7`
- Source pages: 5
- Canonical block IDs: 161, 162, 163
- Source lineage IDs: 161, 162, 163
- Previous / next: `chunk-c4fe83ce5c8d320f02ba3129` / `chunk-0e463221c2455de9c61fdcdd`
- Related evidence: `chunk-0e463221c2455de9c61fdcdd` (next_chunk_id, proximity), `chunk-c4fe83ce5c8d320f02ba3129` (previous_chunk_id, proximity), `105` (section, explicit), `160` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 716 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 161[0:272], 162[0:35], 163[0:305]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.3 Position-wise Feed-Forward Networks

In addition to attention sub-layers, each of the layers in our encoder and decoder contains a fully connected feed-forward network, which is applied to each position separately and identically. This consists of two linear transformations with a ReLU activation in between.

FFN(x) = max(0,xW1 + b1)W2 + b2 (2)

While the linear transformations are the same across different positions, they use different parameters from layer to layer. Another way of describing this is as two convolutions with kernel size 1. The dimensionality of input and output is dmodel = 512, and the inner-layer has dimensionality dff = 2048.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.4 Embeddings and Softmax

#### narrative

##### chunk-0e463221c2455de9c61fdcdd · part 1 · eligible

- Input ID: `embed-99e017de90470c0f9fd80e11c8d810fde9bd7c843544f159603cd17e3a1f7c63`
- Source pages: 5
- Canonical block IDs: 165
- Source lineage IDs: 165
- Previous / next: `chunk-fb0ce57ca224149a3edab983` / `chunk-092462e1a0f5d48a50006b39`
- Related evidence: `chunk-092462e1a0f5d48a50006b39` (next_chunk_id, proximity), `chunk-fb0ce57ca224149a3edab983` (previous_chunk_id, proximity), `105` (section, explicit), `164` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 585 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 165[0:496]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.4 Embeddings and Softmax

Similarly to other sequence transduction models, we use learned embeddings to convert the input tokens and output tokens to vectors of dimension dmodel. We also use the usual learned linear transformation and softmax function to convert the decoder output to predicted next-token probabilities. In our model, we share the same weight matrix between the two embedding layers and the pre-softmax linear transformation, similar to [30]. In the embedding layers, we multiply those weights by √dmodel.
```


#### list

##### 168 · part 1 · excluded

- Input ID: `embed-363efea33e44b04eabe58285d24332a3b079277da725e1f67ebebc7168890936`
- Source pages: 6
- Canonical block IDs: 168
- Source lineage IDs: 168
- Previous / next: `None` / `None`
- Related evidence: `blk-88` (child, explicit), `105` (section, explicit), `164` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-88 · part 1 · excluded

- Input ID: `embed-e3e6a50f0170abd4710fe1bc25b7a47785449cdfcae24f20d271edbbe3e9daf3`
- Source pages: 6
- Canonical block IDs: blk-88
- Source lineage IDs: blk-88
- Previous / next: `None` / `None`
- Related evidence: `168` (parent_id, explicit), `105` (section, explicit), `164` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### table

##### table-170 · part 1 · eligible

- Input ID: `embed-0dd81e12b2f1aba4bc85a001f782525f4a38a857c2ee6a2b1c1dc080f147d222`
- Source pages: 6
- Canonical block IDs: table-170
- Source lineage IDs: table-170, 170, 171
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `164` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 763 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.4 Embeddings and Softmax
Headers: ["Layer Type","Complexity per Layer","Sequential Operations","Maximum Path Length"]

Row 1: [{"colspan":1,"text":"Self-Attention"},{"colspan":1,"text":"O(n^{2} · d)"},{"colspan":1,"text":"O(1)"},{"colspan":1,"text":"O(1)"}]
Row 2: [{"colspan":1,"text":"Recurrent"},{"colspan":1,"text":"O(n · d^{2})"},{"colspan":1,"text":"O(n)"},{"colspan":1,"text":"O(n)"}]
Row 3: [{"colspan":1,"text":"Convolutional"},{"colspan":1,"text":"O(k · n · d^{2})"},{"colspan":1,"text":"O(1)"},{"colspan":1,"text":"O(log_{k}(n))"}]
Row 4: [{"colspan":1,"text":"Self-Attention (restricted)"},{"colspan":1,"text":"O(r · n · d)"},{"colspan":1,"text":"O(1)"},{"colspan":1,"text":"O(n/r)"}]
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 3 Model Architecture / 3.5 Positional Encoding

#### narrative

##### chunk-092462e1a0f5d48a50006b39 · part 1 · eligible

- Input ID: `embed-e3dea92518fb2a93f7ef5000a5d3e3b833ebb871eff81f9e494ba3fa77376f59`
- Source pages: 6
- Canonical block IDs: 175, 176
- Source lineage IDs: 175, 176
- Previous / next: `chunk-0e463221c2455de9c61fdcdd` / `chunk-3447daf666d451afe7bb6e7f`
- Related evidence: `chunk-3447daf666d451afe7bb6e7f` (next_chunk_id, proximity), `chunk-0e463221c2455de9c61fdcdd` (previous_chunk_id, proximity), `105` (section, explicit), `174` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 678 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 175[0:520], 176[0:72]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.5 Positional Encoding

Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequence, we must inject some information about the relative or absolute position of the tokens in the sequence. To this end, we add "positional encodings" to the input embeddings at the bottoms of the encoder and decoder stacks. The positional encodings have the same dimension dmodel as the embeddings, so that the two can be summed. There are many choices of positional encodings, learned and fixed [9].

In this work, we use sine and cosine functions of different frequencies:
```


##### chunk-3447daf666d451afe7bb6e7f · part 1 · eligible

- Input ID: `embed-2168461762b428efddb5fdca4697998a20f6f237bce362ece30f0546a6cbf25b`
- Source pages: 6
- Canonical block IDs: 182, 183
- Source lineage IDs: 182, 183
- Previous / next: `chunk-092462e1a0f5d48a50006b39` / `chunk-6c763fefac89c2e58e23d562`
- Related evidence: `chunk-6c763fefac89c2e58e23d562` (next_chunk_id, proximity), `chunk-092462e1a0f5d48a50006b39` (previous_chunk_id, proximity), `105` (section, explicit), `174` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 804 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 182[0:404], 183[0:311]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.5 Positional Encoding

where pos is the position and i is the dimension. That is, each dimension of the positional encoding corresponds to a sinusoid. The wavelengths form a geometric progression from 2π to 10000 · 2π. We chose this function because we hypothesized it would allow the model to easily learn to attend by relative positions, since for any fixed offset k, PEpos+k can be represented as a linear function of PEpos.

We also experimented with using learned positional embeddings [9] instead, and found that the two versions produced nearly identical results (see Table 3 row (E)). We chose the sinusoidal version because it may allow the model to extrapolate to sequence lengths longer than the ones encountered during training.
```


#### formula

##### formula-183 · part 1 · eligible

- Input ID: `embed-2431fbd3304c7e3aad37a8c322377d5bebed3be1656653d629c5a32c0b48b3b2`
- Source pages: 6
- Canonical block IDs: formula-183
- Source lineage IDs: formula-183, 177, 178, 179, 180, 181
- Previous / next: `None` / `None`
- Related evidence: `105` (section, explicit), `174` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 192 / 4096
- Exclusion reason: none
- Review flags: formula_has_no_explicit_surrounding_prose

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
3 Model Architecture
3.5 Positional Encoding

$$
PE_{(pos,2i)} = \sin(pos/10000^{2i/d_{model}})
$$

$$
PE_{(pos,2i+1)} = \cos(pos/10000^{2i/d_{model}})
$$
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 4 Why Self-Attention

#### narrative

##### chunk-6c763fefac89c2e58e23d562 · part 1 · eligible

- Input ID: `embed-71aec6175087c0b6728f927211b8d1d87b9bef5ed9b152969f75250118ec1a20`
- Source pages: 6, 7
- Canonical block IDs: 185, 186, 187, 188, 190
- Source lineage IDs: 185, 186, 187, 188, 190
- Previous / next: `chunk-3447daf666d451afe7bb6e7f` / `chunk-a2953a2300b15c5380c2c7dc`
- Related evidence: `chunk-a2953a2300b15c5380c2c7dc` (next_chunk_id, proximity), `chunk-3447daf666d451afe7bb6e7f` (previous_chunk_id, proximity), `184` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2098 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 185[0:413], 186[0:184], 187[0:610], 188[0:300], 190[0:521]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
4 Why Self-Attention

In this section we compare various aspects of self-attention layers to the recurrent and convolutional layers commonly used for mapping one variable-length sequence of symbol representations (x1,...,xn) to another sequence of equal length (z1,...,zn), with xi,zi ∈ Rd, such as a hidden layer in a typical sequence transduction encoder or decoder. Motivating our use of self-attention we consider three desiderata.

One is the total computational complexity per layer. Another is the amount of computation that can be parallelized, as measured by the minimum number of sequential operations required.

The third is the path length between long-range dependencies in the network. Learning long-range dependencies is a key challenge in many sequence transduction tasks. One key factor affecting the ability to learn such dependencies is the length of the paths forward and backward signals have to traverse in the network. The shorter these paths between any combination of positions in the input and output sequences, the easier it is to learn long-range dependencies [12]. Hence we also compare the maximum path length between any two input and output positions in networks composed of the different layer types.

As noted in Table 1, a self-attention layer connects all positions with a constant number of sequentially executed operations, whereas a recurrent layer requires O(n) sequential operations. In terms of computational complexity, self-attention layers are faster than recurrent layers when the sequence

length n is smaller than the representation dimensionality d, which is most often the case with sentence representations used by state-of-the-art models in machine translations, such as word-piece [38] and byte-pair [31] representations. To improve computational performance for tasks involving very long sequences, self-attention could be restricted to considering only a neighborhood of size r in the input sequence centered around the respective output position. This would increase the maximum path length to O(n/r). 
```


##### chunk-a2953a2300b15c5380c2c7dc · part 1 · eligible

- Input ID: `embed-f2af52b010af98d0f35dece25e1b7c05f9bc9e18c6e84eac4cb4db0d1e3acffd`
- Source pages: 7
- Canonical block IDs: 190, 191, 192
- Source lineage IDs: 190, 191, 192
- Previous / next: `chunk-6c763fefac89c2e58e23d562` / `chunk-1627ab56f81f0c58ad05ca05`
- Related evidence: `chunk-1627ab56f81f0c58ad05ca05` (next_chunk_id, proximity), `chunk-6c763fefac89c2e58e23d562` (previous_chunk_id, proximity), `184` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1396 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 190[331:581], 191[0:729], 192[0:350]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
4 Why Self-Attention

could be restricted to considering only a neighborhood of size r in the input sequence centered around the respective output position. This would increase the maximum path length to O(n/r). We plan to investigate this approach further in future work.

A single convolutional layer with kernel width k < n does not connect all pairs of input and output positions. Doing so requires a stack of O(n/k) convolutional layers in the case of contiguous kernels, or O(logk(n)) in the case of dilated convolutions [18], increasing the length of the longest paths between any two positions in the network. Convolutional layers are generally more expensive than recurrent layers, by a factor of k. Separable convolutions [6], however, decrease the complexity considerably, to O(k · n · d + n · d2). Even with k = n, however, the complexity of a separable convolution is equal to the combination of a self-attention layer and a point-wise feed-forward layer, the approach we take in our model.

As side benefit, self-attention could yield more interpretable models. We inspect attention distributions from our models and present and discuss examples in the appendix. Not only do individual attention heads clearly learn to perform different tasks, many appear to exhibit behavior related to the syntactic and semantic structure of the sentences.
```


#### list

##### 193 · part 1 · excluded

- Input ID: `embed-f6d71d1b7a241d9d8fa1cf9dcbd48b5ae77a31d5acdb1b782745c503f7ee080e`
- Source pages: 7
- Canonical block IDs: 193
- Source lineage IDs: 193
- Previous / next: `None` / `None`
- Related evidence: `blk-110` (child, explicit), `h-213-body` (child, explicit), `184` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 5 Training

#### narrative

##### chunk-1627ab56f81f0c58ad05ca05 · part 1 · eligible

- Input ID: `embed-c804919832f6d1679baa1af366f2fba94580ba95b5a3f52810a68879f5c3bdc1`
- Source pages: 7
- Canonical block IDs: h-213-body
- Source lineage IDs: h-213-body
- Previous / next: `chunk-a2953a2300b15c5380c2c7dc` / `chunk-b8bb600bb12a303abf4dba44`
- Related evidence: `chunk-b8bb600bb12a303abf4dba44` (next_chunk_id, proximity), `193` (parent_id, explicit), `chunk-a2953a2300b15c5380c2c7dc` (previous_chunk_id, proximity), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 108 / 4096
- Exclusion reason: none
- Review flags: tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: h-213-body[0:58]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training

This section describes the training regime for our models.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 5 Training / 5.1 Training Data and Batching

#### narrative

##### chunk-b8bb600bb12a303abf4dba44 · part 1 · eligible

- Input ID: `embed-7b765a2a349213692fdf654f48b271b11b86f3ff421d5b6028379c23e7b04de5`
- Source pages: 7
- Canonical block IDs: 195
- Source lineage IDs: 195
- Previous / next: `chunk-1627ab56f81f0c58ad05ca05` / `chunk-17b68d85fb8f78ca15415b07`
- Related evidence: `chunk-17b68d85fb8f78ca15415b07` (next_chunk_id, proximity), `chunk-1627ab56f81f0c58ad05ca05` (previous_chunk_id, proximity), `194` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 670 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 195[0:589]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training
5.1 Training Data and Batching

We trained on the standard WMT 2014 English-German dataset consisting of about 4.5 million sentence pairs. Sentences were encoded using byte-pair encoding [3], which has a shared sourcetarget vocabulary of about 37000 tokens. For English-French, we used the significantly larger WMT 2014 English-French dataset consisting of 36M sentences and split tokens into a 32000 word-piece vocabulary [38]. Sentence pairs were batched together by approximate sequence length. Each training batch contained a set of sentence pairs containing approximately 25000 source tokens and 25000 target tokens.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 5 Training / 5.2 Hardware and Schedule

#### narrative

##### chunk-17b68d85fb8f78ca15415b07 · part 1 · eligible

- Input ID: `embed-d599a78c3eba41f5e663bae79717af90052faa74e6f5ac30ed0318dd01e52ee0`
- Source pages: 7
- Canonical block IDs: 197
- Source lineage IDs: 197
- Previous / next: `chunk-b8bb600bb12a303abf4dba44` / `chunk-59f8c6ef33cf711755e931b5`
- Related evidence: `chunk-59f8c6ef33cf711755e931b5` (next_chunk_id, proximity), `chunk-b8bb600bb12a303abf4dba44` (previous_chunk_id, proximity), `196` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 474 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 197[0:398]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training
5.2 Hardware and Schedule

We trained our models on one machine with 8 NVIDIA P100 GPUs. For our base models using the hyperparameters described throughout the paper, each training step took about 0.4 seconds. We trained the base models for a total of 100,000 steps or 12 hours. For our big models,(described on the bottom line of table 3), step time was 1.0 seconds. The big models were trained for 300,000 steps (3.5 days).
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 5 Training / 5.3 Optimizer

#### narrative

##### chunk-59f8c6ef33cf711755e931b5 · part 1 · eligible

- Input ID: `embed-7f56f97d3c7171330043e066bc05b3bbdfc46df67280da00f29573a55a4a3922`
- Source pages: 7
- Canonical block IDs: 199, 200, 201
- Source lineage IDs: 199, 200, 201
- Previous / next: `chunk-17b68d85fb8f78ca15415b07` / `chunk-57397c3d194ae2875f38fc04`
- Related evidence: `chunk-57397c3d194ae2875f38fc04` (next_chunk_id, proximity), `chunk-17b68d85fb8f78ca15415b07` (previous_chunk_id, proximity), `198` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 524 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 199[0:153], 200[0:70], 201[0:220]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training
5.3 Optimizer

We used the Adam optimizer [20] with β1 = 0.9, β2 = 0.98 and ϵ = 10−9. We varied the learning rate over the course of training, according to the formula:

lrate = d−model0.5 · min(step_num−0.5,step_num · warmup_steps−1.5) (3)

This corresponds to increasing the learning rate linearly for the first warmup_steps training steps, and decreasing it thereafter proportionally to the inverse square root of the step number. We used warmup_steps = 4000.
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 5 Training / 5.4 Regularization

#### narrative

##### chunk-57397c3d194ae2875f38fc04 · part 1 · eligible

- Input ID: `embed-094ad13d0141c5e9d5f5a0e6e5d83a0b33365b23d6ff78093e72f71424e11910`
- Source pages: 7
- Canonical block IDs: h-232-body
- Source lineage IDs: h-232-body
- Previous / next: `chunk-59f8c6ef33cf711755e931b5` / `chunk-21b5fd29b4d7acc8b9b57ecc`
- Related evidence: `chunk-21b5fd29b4d7acc8b9b57ecc` (next_chunk_id, proximity), `chunk-59f8c6ef33cf711755e931b5` (previous_chunk_id, proximity), `202` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 125 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation, tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: h-232-body[0:56]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training
5.4 Regularization

We employ three types of regularization during training:
```


##### chunk-21b5fd29b4d7acc8b9b57ecc · part 1 · eligible

- Input ID: `embed-df3355e7467bb9dce1623db44a4d126ad2e1e73c1d1bd2f22fd89c763ba367c1`
- Source pages: 8
- Canonical block IDs: 214, 215
- Source lineage IDs: 214, 215
- Previous / next: `chunk-57397c3d194ae2875f38fc04` / `chunk-c5d4f0785603948708cfddfc`
- Related evidence: `chunk-c5d4f0785603948708cfddfc` (next_chunk_id, proximity), `chunk-57397c3d194ae2875f38fc04` (previous_chunk_id, proximity), `202` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 565 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 214[0:308], 215[0:185]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training
5.4 Regularization

Residual Dropout We apply dropout [33] to the output of each sub-layer, before it is added to the sub-layer input and normalized. In addition, we apply dropout to the sums of the embeddings and the positional encodings in both the encoder and decoder stacks. For the base model, we use a rate of Pdrop = 0.1.

Label Smoothing During training, we employed label smoothing of value ϵls = 0.1 [36]. This hurts perplexity, as the model learns to be more unsure, but improves accuracy and BLEU score.
```


#### list

##### 204 · part 1 · excluded

- Input ID: `embed-5274a17d622cb5823014f53a90471469d9caaee39af9b26abb3e1a0a00ac0e2d`
- Source pages: 8
- Canonical block IDs: 204
- Source lineage IDs: 204
- Previous / next: `None` / `None`
- Related evidence: `blk-121` (child, explicit), `202` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-121 · part 1 · excluded

- Input ID: `embed-66db9c3cd019be6a8727a50f22ac6fa532207dd7dcbe8a98648ec211cbe6bd7d`
- Source pages: 8
- Canonical block IDs: blk-121
- Source lineage IDs: blk-121
- Previous / next: `None` / `None`
- Related evidence: `204` (parent_id, explicit), `202` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### table

##### table-234 · part 1 · eligible

- Input ID: `embed-54eec420b6c2d177890a1811773c689b8082ad229438bba11d83bad91d13655e`
- Source pages: 8
- Canonical block IDs: table-234
- Source lineage IDs: table-234, 207, 206, 209
- Previous / next: `None` / `None`
- Related evidence: `202` (section, explicit), `94` (section, explicit), `blk-110` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1872 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
5 Training
5.4 Regularization
Headers: ["Model","BLEU EN-DE","BLEU EN-FR","Training Cost (FLOPs) EN-DE","Training Cost (FLOPs) EN-FR"]

Row 1: [{"colspan":1,"text":"ByteNet [18]"},{"colspan":1,"text":"23.75"},{"colspan":1,"text":""},{"colspan":1,"text":""},{"colspan":1,"text":""}]
Row 2: [{"colspan":1,"text":"Deep-Att + PosUnk [39]"},{"colspan":1,"text":""},{"colspan":1,"text":"39.2"},{"colspan":1,"text":""},{"colspan":1,"text":"1.0 · 10^{20}"}]
Row 3: [{"colspan":1,"text":"GNMT + RL [38]"},{"colspan":1,"text":"24.6"},{"colspan":1,"text":"39.92"},{"colspan":1,"text":"2.3 · 10^{19}"},{"colspan":1,"text":"1.4 · 10^{20}"}]
Row 4: [{"colspan":1,"text":"ConvS2S [9]"},{"colspan":1,"text":"25.16"},{"colspan":1,"text":"40.46"},{"colspan":1,"text":"9.6 · 10^{18}"},{"colspan":1,"text":"1.5 · 10^{20}"}]
Row 5: [{"colspan":1,"text":"MoE [32]"},{"colspan":1,"text":"26.03"},{"colspan":1,"text":"40.56"},{"colspan":1,"text":"2.0 · 10^{19}"},{"colspan":1,"text":"1.2 · 10^{20}"}]
Row 6: [{"colspan":1,"text":"Deep-Att + PosUnk Ensemble [39]"},{"colspan":1,"text":""},{"colspan":1,"text":"40.4"},{"colspan":1,"text":""},{"colspan":1,"text":"8.0 · 10^{20}"}]
Row 7: [{"colspan":1,"text":"GNMT + RL Ensemble [38]"},{"colspan":1,"text":"26.30"},{"colspan":1,"text":"41.16"},{"colspan":1,"text":"1.8 · 10^{20}"},{"colspan":1,"text":"1.1 · 10^{21}"}]
Row 8: [{"colspan":1,"text":"ConvS2S Ensemble [9]"},{"colspan":1,"text":"26.36"},{"colspan":1,"text":"41.29"},{"colspan":1,"text":"7.7 · 10^{19}"},{"colspan":1,"text":"1.2 · 10^{21}"}]
Row 9: [{"colspan":1,"text":"Transformer (base model)"},{"colspan":1,"text":"27.3"},{"colspan":1,"text":"38.1"},{"colspan":2,"text":"3.3 · 10^{18}"}]
Row 10: [{"colspan":1,"text":"Transformer (big)"},{"colspan":1,"text":"28.4"},{"colspan":1,"text":"41.8"},{"colspan":2,"text":"2.3 · 10^{19}"}]
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 6 Results / 6.1 Machine Translation

#### narrative

##### chunk-c5d4f0785603948708cfddfc · part 1 · eligible

- Input ID: `embed-d360ba9311f2307b3217cba52b6af3bf96fa407fb625052e1b3a44d8336789cb`
- Source pages: 8
- Canonical block IDs: 218, 219, 220, blk-133
- Source lineage IDs: 218, 219, 220, blk-133
- Previous / next: `chunk-21b5fd29b4d7acc8b9b57ecc` / `chunk-8894e09608a20515b997fbed`
- Related evidence: `chunk-8894e09608a20515b997fbed` (next_chunk_id, proximity), `221` (parent_id, explicit), `chunk-21b5fd29b4d7acc8b9b57ecc` (previous_chunk_id, proximity), `216` (section, explicit), `217` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1746 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 218[0:515], 219[0:337], 220[0:456], blk-133[0:358]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.1 Machine Translation

On the WMT 2014 English-to-German translation task, the big transformer model (Transformer (big) in Table 2) outperforms the best previously reported models (including ensembles) by more than 2.0 BLEU, establishing a new state-of-the-art BLEU score of 28.4. The configuration of this model is listed in the bottom line of Table 3. Training took 3.5 days on 8 P100 GPUs. Even our base model surpasses all previously published models and ensembles, at a fraction of the training cost of any of the competitive models.

On the WMT 2014 English-to-French translation task, our big model achieves a BLEU score of 41.0, outperforming all of the previously published single models, at less than 1/4 the training cost of the previous state-of-the-art model. The Transformer (big) model trained for English-to-French used dropout rate Pdrop = 0.1, instead of 0.3.

For the base models, we used a single model obtained by averaging the last 5 checkpoints, which were written at 10-minute intervals. For the big models, we averaged the last 20 checkpoints. We used beam search with a beam size of 4 and length penalty α = 0.6 [38]. These hyperparameters were chosen after experimentation on the development set. We set the maximum output length during inference to input length + 50, but terminate early when possible [38].

Table 2 summarizes our results and compares our translation quality and training costs to other model architectures from the literature. We estimate the number of floating point operations used to train a model by multiplying the training time, the number of GPUs used, and an estimate of the sustained single-precision floating-point capacity of each GPU 5.
```


#### list

##### 221 · part 1 · excluded

- Input ID: `embed-5123c4d0593aa30f643619bb212fd0ecadf133f01ee0f552a74def4d2ab670b2`
- Source pages: 8
- Canonical block IDs: 221
- Source lineage IDs: 221
- Previous / next: `None` / `None`
- Related evidence: `blk-133` (child, explicit), `216` (section, explicit), `217` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 6 Results / 6.2 Model Variations

#### narrative

##### chunk-8894e09608a20515b997fbed · part 1 · eligible

- Input ID: `embed-05c62a7c122b6e9b7a28eab273b18801fab63d3e3acac063c9ff6e15821f997a`
- Source pages: 8
- Canonical block IDs: 223, 225
- Source lineage IDs: 223, 225
- Previous / next: `chunk-c5d4f0785603948708cfddfc` / `chunk-b994899b7662b1630f864160`
- Related evidence: `chunk-b994899b7662b1630f864160` (next_chunk_id, proximity), `chunk-c5d4f0785603948708cfddfc` (previous_chunk_id, proximity), `216` (section, explicit), `222` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 351 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 223[0:190], 225[0:89]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.2 Model Variations

To evaluate the importance of different components of the Transformer, we varied our base model in different ways, measuring the change in performance on English-to-German translation on the

5We used values of 2.8, 3.7, 6.0 and 9.5 TFLOPS for K80, K40, M40 and P100, respectively.
```


##### chunk-b994899b7662b1630f864160 · part 1 · eligible

- Input ID: `embed-6d8438ded07bad61c3d835d82fffab6a5fa6bce2108dc4d3722ff39952b6d3ff`
- Source pages: 9
- Canonical block IDs: 229, blk-142, blk-143
- Source lineage IDs: 229, blk-142, blk-143
- Previous / next: `chunk-8894e09608a20515b997fbed` / `chunk-e87e1b88ded7dc99a9736872`
- Related evidence: `chunk-e87e1b88ded7dc99a9736872` (next_chunk_id, proximity), `230` (parent_id, explicit), `chunk-8894e09608a20515b997fbed` (previous_chunk_id, proximity), `216` (section, explicit), `222` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1047 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 229[0:154], blk-142[0:290], blk-143[0:529]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.2 Model Variations

development set, newstest2013. We used beam search as described in the previous section, but no checkpoint averaging. We present these results in Table 3.

In Table 3 rows (A), we vary the number of attention heads and the attention key and value dimensions, keeping the amount of computation constant, as described in Section 3.2.2. While single-head attention is 0.9 BLEU worse than the best setting, quality also drops off with too many heads.

In Table 3 rows (B), we observe that reducing the attention key size dk hurts model quality. This suggests that determining compatibility is not easy and that a more sophisticated compatibility function than dot product may be beneficial. We further observe in rows (C) and (D) that, as expected, bigger models are better, and dropout is very helpful in avoiding over-fitting. In row (E) we replace our sinusoidal positional encoding with learned positional embeddings [9], and observe nearly identical results to the base model.
```


#### list

##### 227 · part 1 · excluded

- Input ID: `embed-9843e9e22f7fe4e9618be1886513d1957bcbf8416e6c98e9b4ef3b89966f80c9`
- Source pages: 9
- Canonical block IDs: 227
- Source lineage IDs: 227
- Previous / next: `None` / `None`
- Related evidence: `blk-138` (child, explicit), `216` (section, explicit), `222` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 230 · part 1 · excluded

- Input ID: `embed-7f2defffd71527f5d510e23e32619206129a4d3f918a5137005a17b15d7c520b`
- Source pages: 9
- Canonical block IDs: 230
- Source lineage IDs: 230
- Previous / next: `None` / `None`
- Related evidence: `blk-142` (child, explicit), `blk-143` (child, explicit), `216` (section, explicit), `222` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-138 · part 1 · excluded

- Input ID: `embed-d42c9e9a10c1c2d711042e8be510a8e5c9ad8fe367fb97d3ce195a7ca09b1533`
- Source pages: 9
- Canonical block IDs: blk-138
- Source lineage IDs: blk-138
- Previous / next: `None` / `None`
- Related evidence: `227` (parent_id, explicit), `216` (section, explicit), `222` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### table

##### 228 · part 1 · eligible

- Input ID: `embed-6bafd66520ab1e60f0a597cc76c6c002d1dd3498ace3fb16d056ed49c291df45`
- Source pages: 9
- Canonical block IDs: 228
- Source lineage IDs: 228
- Previous / next: `None` / `None`
- Related evidence: `216` (section, explicit), `222` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 866 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.2 Model Variations

Row 1: [{"text":""},{"text":"N dmodel dff h dk dv Pdrop ϵls\ntrain steps"},{"text":"PPL BLEU params (dev) (dev) ×106"}]
Row 2: [{"text":"base"},{"text":"6 512 2048 8 64 64 0.1 0.1 100K"},{"text":"4.92 25.8 65"}]
Row 3: [{"text":"(A)"},{"text":"1 512 512 4 128 128\n16 32 32 32 16 16"},{"text":"5.29 24.9 5.00 25.5\n"}]
Row 4: [{"text":"(B)"},{"text":"16 32"},{"text":"5.16 25.1 58 5.01 25.4 60"}]
Row 5: [{"text":"(C)"},{"text":"2 4 8\n256 32 32 1024 128 128\n1024 4096"},{"text":"6.11 23.7 36 5.19 25.3 50\n\n\n4.75 26.2 90"}]
Row 6: [{"text":"(D)"},{"text":"0.0 0.2\n0.0 0.2"},{"text":"5.77 24.6 4.95 25.5\n"}]
Row 7: [{"text":"(E)"},{"text":"positional embedding instead of sinusoids"},{"text":"4.92 25.7"}]
Row 8: [{"text":"big"},{"text":"6 1024 4096 16 0.3 300K"},{"text":"4.33 26.4 213"}]
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 6 Results / 6.3 English Constituency Parsing

#### narrative

##### chunk-e87e1b88ded7dc99a9736872 · part 1 · eligible

- Input ID: `embed-511cb80edcd10e72c9cd4992586e349d321394c7d23733aef625347055d6ae26`
- Source pages: 9
- Canonical block IDs: 232, 233, 234
- Source lineage IDs: 232, 233, 234
- Previous / next: `chunk-b994899b7662b1630f864160` / `chunk-d08fca6323fad5bf319adcc0`
- Related evidence: `chunk-d08fca6323fad5bf319adcc0` (next_chunk_id, proximity), `chunk-b994899b7662b1630f864160` (previous_chunk_id, proximity), `216` (section, explicit), `231` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1184 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 232[0:384], 233[0:425], 234[0:289]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.3 English Constituency Parsing

To evaluate if the Transformer can generalize to other tasks we performed experiments on English constituency parsing. This task presents specific challenges: the output is subject to strong structural constraints and is significantly longer than the input. Furthermore, RNN sequence-to-sequence models have not been able to attain state-of-the-art results in small-data regimes [37].

We trained a 4-layer transformer with dmodel = 1024 on the Wall Street Journal (WSJ) portion of the Penn Treebank [25], about 40K training sentences. We also trained it in a semi-supervised setting, using the larger high-confidence and BerkleyParser corpora from with approximately 17M sentences [37]. We used a vocabulary of 16K tokens for the WSJ only setting and a vocabulary of 32K tokens for the semi-supervised setting.

We performed only a small number of experiments to select the dropout, both attention and residual (section 5.4), learning rates and beam size on the Section 22 development set, all other parameters remained unchanged from the English-to-German base translation model. During inference, we
```


##### chunk-d08fca6323fad5bf319adcc0 · part 1 · eligible

- Input ID: `embed-631ec475b93afc52e0b14cfb226ca2a74db9605128ae934877f513457b5552a6`
- Source pages: 10
- Canonical block IDs: 238, 239, 240
- Source lineage IDs: 238, 239, 240
- Previous / next: `chunk-e87e1b88ded7dc99a9736872` / `chunk-7de90f806424658dab8dca2f`
- Related evidence: `chunk-7de90f806424658dab8dca2f` (next_chunk_id, proximity), `chunk-e87e1b88ded7dc99a9736872` (previous_chunk_id, proximity), `216` (section, explicit), `231` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 639 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 238[0:147], 239[0:235], 240[0:170]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.3 English Constituency Parsing

increased the maximum output length to input length + 300. We used a beam size of 21 and α = 0.3 for both WSJ only and the semi-supervised setting.

Our results in Table 4 show that despite the lack of task-specific tuning our model performs surprisingly well, yielding better results than all previously reported models with the exception of the Recurrent Neural Network Grammar [8].

In contrast to RNN sequence-to-sequence models [37], the Transformer outperforms the BerkeleyParser [29] even when training only on the WSJ training set of 40K sentences.
```


#### list

##### 236 · part 1 · excluded

- Input ID: `embed-68047beea51d350fb3beb66f17c21e313d278e962ab103f93ed19c2342c73888`
- Source pages: 10
- Canonical block IDs: 236
- Source lineage IDs: 236
- Previous / next: `None` / `None`
- Related evidence: `blk-149` (child, explicit), `216` (section, explicit), `231` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-149 · part 1 · excluded

- Input ID: `embed-bcc2370823d5de9714adad2910741b0383a85907323a1a0819c8cbace48795c0`
- Source pages: 10
- Canonical block IDs: blk-149
- Source lineage IDs: blk-149
- Previous / next: `None` / `None`
- Related evidence: `236` (parent_id, explicit), `216` (section, explicit), `231` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### table

##### 237 · part 1 · eligible

- Input ID: `embed-da1ddd20a809f0b6ce2676b080871617736d94b3343e487741b85c914dd86d7c`
- Source pages: 10
- Canonical block IDs: 237
- Source lineage IDs: 237
- Previous / next: `None` / `None`
- Related evidence: `216` (section, explicit), `231` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 962 / 4096
- Exclusion reason: none
- Review flags: none

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
6 Results
6.3 English Constituency Parsing

Row 1: [{"text":"Parser"},{"text":"Training"},{"text":"WSJ 23 F1"}]
Row 2: [{"text":"Vinyals & Kaiser el al. (2014) [37] Petrov et al. (2006) [29] Zhu et al. (2013) [40] Dyer et al. (2016) [8]"},{"text":"WSJ only, discriminative WSJ only, discriminative WSJ only, discriminative WSJ only, discriminative"},{"text":"88.3 90.4 90.4 91.7"}]
Row 3: [{"text":"Transformer (4 layers)"},{"text":"WSJ only, discriminative"},{"text":"91.3"}]
Row 4: [{"text":"Zhu et al. (2013) [40] Huang & Harper (2009) [14] McClosky et al. (2006) [26] Vinyals & Kaiser el al. (2014) [37]"},{"text":"semi-supervised semi-supervised semi-supervised semi-supervised"},{"text":"91.3 91.3 92.1 92.1"}]
Row 5: [{"text":"Transformer (4 layers)"},{"text":"semi-supervised"},{"text":"92.7"}]
Row 6: [{"text":"Luong et al. (2015) [23] Dyer et al. (2016) [8]"},{"text":"multi-task generative"},{"text":"93.0 93.3"}]
```


### arXiv:1706.03762v7 [cs.CL] 2 Aug 2023 / 7 Conclusion

#### narrative

##### chunk-7de90f806424658dab8dca2f · part 1 · eligible

- Input ID: `embed-0f0ebedda737eba9e750136927e7d58e99ff55f83a6e8db936bc7a485fc2bc41`
- Source pages: 10, 11
- Canonical block IDs: 242, 243, 244, 245, 246, 247, blk-162, blk-163, blk-164, blk-165, blk-167
- Source lineage IDs: 242, 243, 244, 245, 246, 247, blk-162, blk-163, blk-164, blk-165, blk-167
- Previous / next: `chunk-d08fca6323fad5bf319adcc0` / `chunk-ce4a417689f7ab6ffdacd584`
- Related evidence: `chunk-ce4a417689f7ab6ffdacd584` (next_chunk_id, proximity), `248` (parent_id, explicit), `250` (parent_id, explicit), `chunk-d08fca6323fad5bf319adcc0` (previous_chunk_id, proximity), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2091 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 242[0:227], 243[0:343], 244[0:403], 245[0:111], 246[0:128], 247[0:10], blk-162[0:118], blk-163[0:153], blk-164[0:156], blk-165[0:140], blk-167[0:230]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion

In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used in encoder-decoder architectures with multi-headed self-attention.

For translation tasks, the Transformer can be trained significantly faster than architectures based on recurrent or convolutional layers. On both WMT 2014 English-to-German and WMT 2014 English-to-French translation tasks, we achieve a new state of the art. In the former task our best model outperforms even all previously reported ensembles.

We are excited about the future of attention-based models and plan to apply them to other tasks. We plan to extend the Transformer to problems involving input and output modalities other than text and to investigate local, restricted attention mechanisms to efficiently handle large inputs and outputs such as images, audio and video. Making generation less sequential is another research goals of ours.

The code we used to train and evaluate our models is available at https://github.com/ tensorflow/tensor2tensor.

Acknowledgements We are grateful to Nal Kalchbrenner and Stephan Gouws for their fruitful comments, corrections and inspiration.

References

[1] Jimmy Lei Ba, Jamie Ryan Kiros, and Geoffrey E Hinton. Layer normalization. arXiv preprint arXiv:1607.06450, 2016.

[2] Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio. Neural machine translation by jointly learning to align and translate. CoRR, abs/1409.0473, 2014.

[3] Denny Britz, Anna Goldie, Minh-Thang Luong, and Quoc V. Le. Massive exploration of neural machine translation architectures. CoRR, abs/1703.03906, 2017.

[4] Jianpeng Cheng, Li Dong, and Mirella Lapata. Long short-term memory-networks for machine reading. arXiv preprint arXiv:1601.06733, 2016.

[5] Kyunghyun Cho, Bart van Merrienboer, Caglar Gulcehre, Fethi Bougares, Holger Schwenk, and Yoshua Bengio. Learning phrase representations using rnn encoder-decoder for statistical machine translation. CoRR, abs/1406.1078, 2014.
```


##### chunk-ce4a417689f7ab6ffdacd584 · part 1 · eligible

- Input ID: `embed-38afdbb1fd6d17ec7ac47c345d5a06699602eabe425d38c22c74fbd660d7ca61`
- Source pages: 11
- Canonical block IDs: blk-167, blk-168, blk-169, blk-170, blk-171, blk-172, blk-173, blk-174, blk-175, blk-176, blk-177, blk-178, blk-179
- Source lineage IDs: blk-167, blk-168, blk-169, blk-170, blk-171, blk-172, blk-173, blk-174, blk-175, blk-176, blk-177, blk-178, blk-179
- Previous / next: `chunk-7de90f806424658dab8dca2f` / `chunk-46bb37f76cba52f24b9781df`
- Related evidence: `chunk-46bb37f76cba52f24b9781df` (next_chunk_id, proximity), `250` (parent_id, explicit), `chunk-7de90f806424658dab8dca2f` (previous_chunk_id, proximity), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2074 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-167[41:230], blk-168[0:123], blk-169[0:175], blk-170[0:132], blk-171[0:169], blk-172[0:108], blk-173[0:208], blk-174[0:166], blk-175[0:110], blk-176[0:232], blk-177[0:164], blk-178[0:140], blk-179[0:69]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion

Caglar Gulcehre, Fethi Bougares, Holger Schwenk, and Yoshua Bengio. Learning phrase representations using rnn encoder-decoder for statistical machine translation. CoRR, abs/1406.1078, 2014.

[6] Francois Chollet. Xception: Deep learning with depthwise separable convolutions. arXiv preprint arXiv:1610.02357, 2016.

[7] Junyoung Chung, Çaglar Gülçehre, Kyunghyun Cho, and Yoshua Bengio. Empirical evaluation of gated recurrent neural networks on sequence modeling. CoRR, abs/1412.3555, 2014.

[8] Chris Dyer, Adhiguna Kuncoro, Miguel Ballesteros, and Noah A. Smith. Recurrent neural network grammars. In Proc. of NAACL, 2016.

[9] Jonas Gehring, Michael Auli, David Grangier, Denis Yarats, and Yann N. Dauphin. Convolutional sequence to sequence learning. arXiv preprint arXiv:1705.03122v2, 2017.

[10] Alex Graves. Generating sequences with recurrent neural networks. arXiv preprint arXiv:1308.0850, 2013.

[11] Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun. Deep residual learning for image recognition. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, pages 770–778, 2016.

[12] Sepp Hochreiter, Yoshua Bengio, Paolo Frasconi, and Jürgen Schmidhuber. Gradient flow in recurrent nets: the difficulty of learning long-term dependencies, 2001.

[13] Sepp Hochreiter and Jürgen Schmidhuber. Long short-term memory. Neural computation, 9(8):1735–1780, 1997.

[14] Zhongqiang Huang and Mary Harper. Self-training PCFG grammars with latent annotations across languages. In Proceedings of the 2009 Conference on Empirical Methods in Natural Language Processing, pages 832–841. ACL, August 2009.

[15] Rafal Jozefowicz, Oriol Vinyals, Mike Schuster, Noam Shazeer, and Yonghui Wu. Exploring the limits of language modeling. arXiv preprint arXiv:1602.02410, 2016.

[16] Łukasz Kaiser and Samy Bengio. Can active memory replace attention? In Advances in Neural Information Processing Systems, (NIPS), 2016.

[17] Łukasz Kaiser and Ilya Sutskever. Neural GPUs learn algorithms. 
```


##### chunk-46bb37f76cba52f24b9781df · part 1 · eligible

- Input ID: `embed-71afa8c86cd5434d33b65b78d240e5124cc3b30f9b2df1ea11b21b2e8203d86d`
- Source pages: 11, 12
- Canonical block IDs: blk-178, blk-179, blk-180, blk-181, blk-182, blk-183, blk-184, blk-185, blk-186, blk-188, blk-189, blk-190, blk-191
- Source lineage IDs: blk-178, blk-179, blk-180, blk-181, blk-182, blk-183, blk-184, blk-185, blk-186, blk-188, blk-189, blk-190, blk-191
- Previous / next: `chunk-ce4a417689f7ab6ffdacd584` / `chunk-0f3f546f7075bf962062797b`
- Related evidence: `chunk-0f3f546f7075bf962062797b` (next_chunk_id, proximity), `250` (parent_id, explicit), `252` (parent_id, explicit), `chunk-ce4a417689f7ab6ffdacd584` (previous_chunk_id, proximity), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2096 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-178[23:140], blk-179[0:138], blk-180[0:194], blk-181[0:157], blk-182[0:93], blk-183[0:120], blk-184[0:195], blk-185[0:165], blk-186[0:166], blk-188[0:184], blk-189[0:213], blk-190[0:161], blk-191[0:110]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion

Samy Bengio. Can active memory replace attention? In Advances in Neural Information Processing Systems, (NIPS), 2016.

[17] Łukasz Kaiser and Ilya Sutskever. Neural GPUs learn algorithms. In International Conference on Learning Representations (ICLR), 2016.

[18] Nal Kalchbrenner, Lasse Espeholt, Karen Simonyan, Aaron van den Oord, Alex Graves, and Koray Kavukcuoglu. Neural machine translation in linear time. arXiv preprint arXiv:1610.10099v2, 2017.

[19] Yoon Kim, Carl Denton, Luong Hoang, and Alexander M. Rush. Structured attention networks. In International Conference on Learning Representations, 2017.

[20] Diederik Kingma and Jimmy Ba. Adam: A method for stochastic optimization. In ICLR, 2015.

[21] Oleksii Kuchaiev and Boris Ginsburg. Factorization tricks for LSTM networks. arXiv preprint arXiv:1703.10722, 2017.

[22] Zhouhan Lin, Minwei Feng, Cicero Nogueira dos Santos, Mo Yu, Bing Xiang, Bowen Zhou, and Yoshua Bengio. A structured self-attentive sentence embedding. arXiv preprint arXiv:1703.03130, 2017.

[23] Minh-Thang Luong, Quoc V. Le, Ilya Sutskever, Oriol Vinyals, and Lukasz Kaiser. Multi-task sequence to sequence learning. arXiv preprint arXiv:1511.06114, 2015.

[24] Minh-Thang Luong, Hieu Pham, and Christopher D Manning. Effective approaches to attentionbased neural machine translation. arXiv preprint arXiv:1508.04025, 2015.

[25] Mitchell P Marcus, Mary Ann Marcinkiewicz, and Beatrice Santorini. Building a large annotated corpus of english: The penn treebank. Computational linguistics, 19(2):313–330, 1993.

[26] David McClosky, Eugene Charniak, and Mark Johnson. Effective self-training for parsing. In Proceedings of the Human Language Technology Conference of the NAACL, Main Conference, pages 152–159. ACL, June 2006.

[27] Ankur Parikh, Oscar Täckström, Dipanjan Das, and Jakob Uszkoreit. A decomposable attention model. In Empirical Methods in Natural Language Processing, 2016.

[28] Romain Paulus, Caiming Xiong, and Richard Socher. A deep reinforced model for abstractive summarization. 
```


##### chunk-0f3f546f7075bf962062797b · part 1 · eligible

- Input ID: `embed-762369f1bb6cccd909abb0269d64f882f3a612d705c92abbe95bde3c74531b29`
- Source pages: 12
- Canonical block IDs: blk-190, blk-191, blk-192, blk-193, blk-194, blk-195, blk-196, blk-197, blk-198, blk-199, blk-200
- Source lineage IDs: blk-190, blk-191, blk-192, blk-193, blk-194, blk-195, blk-196, blk-197, blk-198, blk-199, blk-200
- Previous / next: `chunk-46bb37f76cba52f24b9781df` / `chunk-0c0814bb3f71f22a9e6e7974`
- Related evidence: `chunk-0c0814bb3f71f22a9e6e7974` (next_chunk_id, proximity), `252` (parent_id, explicit), `chunk-46bb37f76cba52f24b9781df` (previous_chunk_id, proximity), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2041 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-190[86:161], blk-191[0:148], blk-192[0:273], blk-193[0:124], blk-194[0:154], blk-195[0:229], blk-196[0:229], blk-197[0:279], blk-198[0:180], blk-199[0:180], blk-200[0:90]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion

attention model. In Empirical Methods in Natural Language Processing, 2016.

[28] Romain Paulus, Caiming Xiong, and Richard Socher. A deep reinforced model for abstractive summarization. arXiv preprint arXiv:1705.04304, 2017.

[29] Slav Petrov, Leon Barrett, Romain Thibaux, and Dan Klein. Learning accurate, compact, and interpretable tree annotation. In Proceedings of the 21st International Conference on Computational Linguistics and 44th Annual Meeting of the ACL, pages 433–440. ACL, July 2006.

[30] Ofir Press and Lior Wolf. Using the output embedding to improve language models. arXiv preprint arXiv:1608.05859, 2016.

[31] Rico Sennrich, Barry Haddow, and Alexandra Birch. Neural machine translation of rare words with subword units. arXiv preprint arXiv:1508.07909, 2015.

[32] Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton, and Jeff Dean. Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. arXiv preprint arXiv:1701.06538, 2017.

[33] Nitish Srivastava, Geoffrey E Hinton, Alex Krizhevsky, Ilya Sutskever, and Ruslan Salakhutdinov. Dropout: a simple way to prevent neural networks from overfitting. Journal of Machine Learning Research, 15(1):1929–1958, 2014.

[34] Sainbayar Sukhbaatar, Arthur Szlam, Jason Weston, and Rob Fergus. End-to-end memory networks. In C. Cortes, N. D. Lawrence, D. D. Lee, M. Sugiyama, and R. Garnett, editors, Advances in Neural Information Processing Systems 28, pages 2440–2448. Curran Associates, Inc., 2015.

[35] Ilya Sutskever, Oriol Vinyals, and Quoc VV Le. Sequence to sequence learning with neural networks. In Advances in Neural Information Processing Systems, pages 3104–3112, 2014.

[36] Christian Szegedy, Vincent Vanhoucke, Sergey Ioffe, Jonathon Shlens, and Zbigniew Wojna. Rethinking the inception architecture for computer vision. CoRR, abs/1512.00567, 2015.

[37] Vinyals & Kaiser, Koo, Petrov, Sutskever, and Hinton. Grammar as a foreign language. 
```


##### chunk-0c0814bb3f71f22a9e6e7974 · part 1 · eligible

- Input ID: `embed-d5ca3091f59efd57855d6c3bcb5e79daeb4b5ded204e8073e9b427455a634fe4`
- Source pages: 12
- Canonical block IDs: blk-199, blk-200, blk-201, blk-202, blk-203
- Source lineage IDs: blk-199, blk-200, blk-201, blk-202, blk-203
- Previous / next: `chunk-0f3f546f7075bf962062797b` / `None`
- Related evidence: `252` (parent_id, explicit), `chunk-0f3f546f7075bf962062797b` (previous_chunk_id, proximity), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 996 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-199[87:180], blk-200[0:149], blk-201[0:288], blk-202[0:171], blk-203[0:231]

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion

Wojna. Rethinking the inception architecture for computer vision. CoRR, abs/1512.00567, 2015.

[37] Vinyals & Kaiser, Koo, Petrov, Sutskever, and Hinton. Grammar as a foreign language. In Advances in Neural Information Processing Systems, 2015.

[38] Yonghui Wu, Mike Schuster, Zhifeng Chen, Quoc V Le, Mohammad Norouzi, Wolfgang Macherey, Maxim Krikun, Yuan Cao, Qin Gao, Klaus Macherey, et al. Google’s neural machine translation system: Bridging the gap between human and machine translation. arXiv preprint arXiv:1609.08144, 2016.

[39] Jie Zhou, Ying Cao, Xuguang Wang, Peng Li, and Wei Xu. Deep recurrent models with fast-forward connections for neural machine translation. CoRR, abs/1606.04199, 2016.

[40] Muhua Zhu, Yue Zhang, Wenliang Chen, Min Zhang, and Jingbo Zhu. Fast and accurate shift-reduce constituent parsing. In Proceedings of the 51st Annual Meeting of the ACL (Volume 1: Long Papers), pages 434–443. ACL, August 2013.
```


#### list

##### 248 · part 1 · excluded

- Input ID: `embed-213a8429ee1030649f41f391fc833e7a424a31fef46141730bfc92826152877e`
- Source pages: 10
- Canonical block IDs: 248
- Source lineage IDs: 248
- Previous / next: `None` / `None`
- Related evidence: `blk-162` (child, explicit), `blk-163` (child, explicit), `blk-164` (child, explicit), `blk-165` (child, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 250 · part 1 · excluded

- Input ID: `embed-a40ca72e9d4671a4712dea5286936c40dba2e0a2d42b8afb7c5e42d45e2c955f`
- Source pages: 11
- Canonical block IDs: 250
- Source lineage IDs: 250
- Previous / next: `None` / `None`
- Related evidence: `blk-167` (child, explicit), `blk-168` (child, explicit), `blk-169` (child, explicit), `blk-170` (child, explicit), `blk-171` (child, explicit), `blk-172` (child, explicit), `blk-173` (child, explicit), `blk-174` (child, explicit), `blk-175` (child, explicit), `blk-176` (child, explicit), `blk-177` (child, explicit), `blk-178` (child, explicit), `blk-179` (child, explicit), `blk-180` (child, explicit), `blk-181` (child, explicit), `blk-182` (child, explicit), `blk-183` (child, explicit), `blk-184` (child, explicit), `blk-185` (child, explicit), `blk-186` (child, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 252 · part 1 · excluded

- Input ID: `embed-351c0cf510fbd91e99563847c43abce2db4b38a6b54e69d62a39f26369951ce5`
- Source pages: 12
- Canonical block IDs: 252
- Source lineage IDs: 252
- Previous / next: `None` / `None`
- Related evidence: `blk-188` (child, explicit), `blk-189` (child, explicit), `blk-190` (child, explicit), `blk-191` (child, explicit), `blk-192` (child, explicit), `blk-193` (child, explicit), `blk-194` (child, explicit), `blk-195` (child, explicit), `blk-196` (child, explicit), `blk-197` (child, explicit), `blk-198` (child, explicit), `blk-199` (child, explicit), `blk-200` (child, explicit), `blk-201` (child, explicit), `blk-202` (child, explicit), `blk-203` (child, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 938 · part 1 · excluded

- Input ID: `embed-289af394c93bd5c25527c7d8972df7b29d7b1a8ae80a03f6e411a74a830271d9`
- Source pages: 13
- Canonical block IDs: 938
- Source lineage IDs: 938
- Previous / next: `None` / `None`
- Related evidence: `blk-272` (child, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 2062 · part 1 · excluded

- Input ID: `embed-f4d09870a3aedb2f77eea005f4f2d5d227b70de1954b42dc75c15f955c947d95`
- Source pages: 14
- Canonical block IDs: 2062
- Source lineage IDs: 2062
- Previous / next: `None` / `None`
- Related evidence: `blk-384` (child, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 3097 · part 1 · excluded

- Input ID: `embed-deb5173ba224bfb9de473bf7146153501a98559c51a7657a45e565ca6a7f58b3`
- Source pages: 15
- Canonical block IDs: 3097
- Source lineage IDs: 3097
- Previous / next: `None` / `None`
- Related evidence: `blk-496` (child, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### figure

##### fragment-374 · part 1 · eligible

- Input ID: `embed-259a4c03412914d881617ec9754770079b101f1d80c2436f43598fddbf3ea631`
- Source pages: 13
- Canonical block IDs: fragment-374
- Source lineage IDs: fragment-374, 254, 365, 355, 335, 385, 375, 305, 395, 315, 295, 345, 285, 275, 325, 265, 617, 667, 697, 647, 627, 677, 657, 637, 747, 727, 707, 687, 737, 717, 455, 485, 525, 435, 505, 575, 535, 585, 545, 565, 555, 475, 415, 495, 425, 405, 445, 465, 515, 867, 877, 817, 797, 857, 847, 907, 837, 767, 887, 897, 917, 937, 757, 827, 927, 777, 787, 807
- Previous / next: `None` / `None`
- Related evidence: `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 785 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_asset_locator

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion
Figure 3: An example of the attention mechanism following long-distance dependencies in the encoder self-attention in layer 5 of 6. Many of the attention heads attend to a distant dependency of the verb ‘making’, completing the phrase ‘making...more difficult’. Attentions here shown only for the word ‘making’. Different colors represent different heads. Best viewed in color.

Visual description: The figure shows a visualization of the attention mechanism in the encoder self-attention in layer 5 of 6. The word 'making' is highlighted, and the attention heads are represented by different colors. The attention heads attend to a distant dependency of the verb 'making', completing the phrase 'making...more difficult'.
```


##### fragment-511 · part 1 · eligible

- Input ID: `embed-00ebcd37e33f4a637d039454aa11bd672e3510c1fe9bfad8f89d837cad7a841b`
- Source pages: 14
- Canonical block IDs: fragment-511
- Source lineage IDs: fragment-511, 940, 1041, 1141, 1201, 1181, 1001, 1051, 1211, 981, 1111, 961, 951, 1071, 1091, 1131, 1021, 971, 1171, 1121, 991, 1061, 1031, 1161, 1101, 1081, 1151, 1011, 1191, 1500, 1507, 1374, 1472, 1388, 1423, 1430, 1332, 1367, 1486, 1437, 1381, 1416, 1360, 1409, 1479, 1444, 1458, 1451, 1339, 1353, 1514, 1465, 1402, 1346, 1493, 1395, 1515, 1616, 1716, 1776, 1756, 1576, 1626, 1786, 1556, 1686, 1536, 1526, 1646, 1666, 1706, 1596, 1546, 1746, 1696, 1566, 1636, 1606, 1736, 1676, 1656, 1726, 1586, 1766, 2041, 2051, 1861, 2001, 1881, 1931, 1941, 1801, 1851, 2021, 1951, 1871, 1921, 1841, 1911, 2011, 1981, 1961, 1971, 1831, 1811, 2061, 1991, 1901, 1821, 2031, 1891
- Previous / next: `None` / `None`
- Related evidence: `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 637 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_asset_locator

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion
Figure 4: Two attention heads, also in layer 5 of 6, apparently involved in anaphora resolution. Top: Full attentions for head 5. Bottom: Isolated attentions from just the word ‘its’ for attention heads 5 and 6. Note that the attentions are very sharp for this word.

Visual description: The figure shows two attention heads, both in layer 5 of 6, involved in anaphora resolution. The top panel displays full attentions for head 5, while the bottom panel shows isolated attentions from the word 'its' for attention heads 5 and 6. The attentions are notably sharp for the word 'its'.
```


##### fragment-734 · part 1 · eligible

- Input ID: `embed-4c69b8b7385bd2029358acfc2759729197485b2a520b7b644c0a893e38b4a8ed`
- Source pages: 15
- Canonical block IDs: fragment-734
- Source lineage IDs: fragment-734, 2064, 2165, 2265, 2325, 2305, 2125, 2175, 2335, 2105, 2235, 2085, 2075, 2195, 2215, 2255, 2145, 2095, 2295, 2245, 2115, 2185, 2155, 2285, 2225, 2205, 2275, 2135, 2315, 2587, 2592, 2497, 2567, 2507, 2532, 2537, 2467, 2492, 2577, 2542, 2502, 2527, 2487, 2522, 2572, 2557, 2547, 2552, 2482, 2472, 2597, 2562, 2517, 2477, 2582, 2512, 2598, 2699, 2799, 2859, 2839, 2659, 2709, 2869, 2639, 2769, 2619, 2609, 2729, 2749, 2789, 2679, 2629, 2829, 2779, 2649, 2719, 2689, 2819, 2759, 2739, 2809, 2669, 2849, 3084, 3090, 2976, 3060, 2988, 3018, 3024, 2940, 2970, 3072, 3030, 2982, 3012, 2964, 3006, 3066, 3048, 3036, 3042, 2946, 2958, 3096, 3054, 3000, 2952, 3078, 2994
- Previous / next: `None` / `None`
- Related evidence: `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 709 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_asset_locator

```text
arXiv:1706.03762v7 [cs.CL] 2 Aug 2023
7 Conclusion
Figure 5: Many of the attention heads exhibit behaviour that seems related to the structure of the sentence. We give two such examples above, from two different heads from the encoder self-attention at layer 5 of 6. The heads clearly learned to perform different tasks.

Visual description: The figure shows two different attention heads from the encoder self-attention at layer 5 of 6. The first head exhibits a pattern of connections that seem related to the structure of the sentence, with lines connecting words that are close in the sentence. The second head shows a different pattern, with lines connecting words that are further apart in the sentence.
```


#### caption

##### blk-272 · part 1 · excluded

- Input ID: `embed-7156337198b6039a7065878d8438db89522a7fe18596c3f089e545ca31dbe711`
- Source pages: 13
- Canonical block IDs: blk-272
- Source lineage IDs: blk-272
- Previous / next: `None` / `None`
- Related evidence: `938` (parent_id, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-384 · part 1 · excluded

- Input ID: `embed-c28868802fc57955e85a6b32c3d81d388970557a6db93ed7de59d24731de86c9`
- Source pages: 14
- Canonical block IDs: blk-384
- Source lineage IDs: blk-384
- Previous / next: `None` / `None`
- Related evidence: `2062` (parent_id, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-496 · part 1 · excluded

- Input ID: `embed-25e37f1eef7740a76d71d808ea061a0215dd4381feaf3e2225d16d6c37ae9092`
- Source pages: 15
- Canonical block IDs: blk-496
- Source lineage IDs: blk-496
- Previous / next: `None` / `None`
- Related evidence: `3097` (parent_id, explicit), `241` (section, explicit), `94` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

