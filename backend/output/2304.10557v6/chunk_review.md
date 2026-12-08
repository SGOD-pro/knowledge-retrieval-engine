# Chunk review for 2304.10557v6.pdf

Selected title: arXiv:2304.10557v6 [cs.LG] 20 Jan 2026

Artifact: tracked publication recovered from bae15a2295899c350ad920f4eacdf4dad3f141f4. Canonical status: PARTIAL.

Flags are heuristics unless a human spot check confirms the defect. The exact payload and terminal newline are available in embedding_inputs.json.

## Semantic spot checks

- **Confirmed title defect.** The source is titled An Introduction to Transformers. The builder selects the arXiv side note.
- **Confirmed figure description defect.** Page 3 Figure 3 illustrates a dot product between an input row and an attention column. Block 90 describes scalar multiplication and matrix addition. All seven eligible figures lack a canonical caption.
- **Formula and continuation risks.** Page 3 has numbered equations, yet the manifest has zero typed formulas. Chunk chunk-3d8d2af4a05e72ba1aada405 starts ‘affecting the representation at earlier tokens’. Its section and neighbor links are present, but the standalone sentence is incomplete.

## Automated summary

Eligible: 35. Excluded: 16. Maximum input: 2203 UTF-8 bytes. Narrative overlap: 4.53%.

- figure_has_no_canonical_caption: 7
- source_paragraph_ends_without_sentence_punctuation: 4
- starts_inside_sentence_boundary_candidate: 6

## Section and evidence review

### An Introduction to Transformers

#### narrative

##### chunk-f8ef6047efe8ce8755de9d46 · part 1 · eligible

- Input ID: `embed-43cc3803e9f5e770d65a87ad6bcafcdd64a495615e9eb53a95b526269f52aa8c`
- Source pages: 1
- Canonical block IDs: 64, 65, 66
- Source lineage IDs: 64, 65, 66
- Previous / next: `None` / `chunk-f523d140cf7376dc362d6b99`
- Related evidence: `chunk-f523d140cf7376dc362d6b99` (next_chunk_id, proximity), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1277 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 64[0:122], 65[0:1024], 66[0:55]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers

Richard E. Turner Department of Engineering, University of Cambridge, UK Microsoft Research, Cambridge, UK ret26@cam.ac.uk

Abstract. The transformer is a neural network component that can be used to learn useful representations of sequences or sets of data-points [Vaswani et al., 2017]. The transformer has driven recent advances in natural language processing [Devlin et al., 2019], computer vision [Dosovitskiy et al., 2021], and spatio-temporal modelling [Bi et al., 2022]. There are many introductions to transformers, but most do not contain precise mathematical descriptions of the architecture and the intuitions behind the design choices are often also missing.1 Moreover, as research takes a winding path, the explanations for the components of the transformer can be idiosyncratic. In this note we aim for a mathematically precise, intuitive, and clean description of the transformer architecture. We will not discuss training as this is rather standard. We assume that the reader is familiar with fundamental topics in machine learning including multi-layer perceptrons, linear transformations, softmax functions and basic probability.

1See Phuong and Hutter [2022] for an exception to this.
```


### An Introduction to Transformers / 1 Preliminaries

#### narrative

##### chunk-f523d140cf7376dc362d6b99 · part 1 · eligible

- Input ID: `embed-ac42f4d13887316efd4db007f02c1a78f1b3541c0df7b7e87c22b6faff292fcc`
- Source pages: 2
- Canonical block IDs: 71, blk-8, 52, blk-11, blk-12, 54, 55, blk-15, 73
- Source lineage IDs: 71, blk-8, 52, blk-11, blk-12, 54, 55, blk-15, 73
- Previous / next: `chunk-f8ef6047efe8ce8755de9d46` / `chunk-b8d5052c69a5078772f94b87`
- Related evidence: `chunk-b8d5052c69a5078772f94b87` (next_chunk_id, proximity), `53` (parent_id, explicit), `72` (parent_id, explicit), `blk-8` (parent_id, explicit), `chunk-f8ef6047efe8ce8755de9d46` (previous_chunk_id, proximity), `63` (section, explicit), `70` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2079 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 71[0:140], blk-8[0:50], 52[0:222], blk-11[0:136], blk-12[0:94], 54[0:229], 55[0:491], blk-15[0:38], 73[0:561]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
1 Preliminaries

Let’s start by talking about the form of the data that is input into a transformer, the goal of the transformer, and the form of its output.

1.1 Input data format: sets or sequences of tokens

In order to apply a transformer, data must be converted into a set or sequence1 of N tokens x(0)n of dimension D (see figure 1). The tokens can be collected into a matrix X(0) which is D × N.2 To give two concrete examples

1. a passage of text can be broken up into a sequence of words or sub-words, with each word being represented by a single unique vector,

2. an image can be broken up into a set of patches and each patch can be mapped into a vector.

The embeddings can be fixed or they can be learned with the rest of the parameters of the model e.g. the vectors representing words can be optimised or a learned linear transform can be used to embed image patches (see figure 2).

A sequence of tokens is a generic representation to use as an input – many different types of data can be “tokenised” and transformers are then immediately applicable rather than requiring a bespoke architectures for each modality as was previously the case (CNNs for images, RNNs for sequences, deepsets for sets etc.). Moreover, this means that you don’t need bespoke handcrafted architectures for mixing data of different modalities — you can just throw them all into a big set of tokens.

1.2 Goal: representations of sequences

The transformer will ingest the input data X(0) and return a representation of the sequence in terms of another matrix X(M) which is also of size D × N. The slice xn = X:(,nM) will be a vector of features representing the sequence at the location of token n. These representations can be used for auto-regressive prediction of the next (n+1)th token, global classification of the entire sequence (by pooling across the whole representation), sequence-to-sequence or imageto-image prediction problems, etc. Here M denotes the number of layers in the transformer.
```


#### list

##### 72 · part 1 · excluded

- Input ID: `embed-050e773c5e0b40301c695fad3c782f979d28065bb3e100c284deb687f4af1edf`
- Source pages: 2
- Canonical block IDs: 72
- Source lineage IDs: 72
- Previous / next: `None` / `None`
- Related evidence: `blk-15` (child, explicit), `blk-8` (child, explicit), `63` (section, explicit), `70` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 53 · part 1 · excluded

- Input ID: `embed-d6b294e44970b7f9067fd6cb87aa493b2396dcc5472dcef697099edb80007da6`
- Source pages: 2
- Canonical block IDs: 53
- Source lineage IDs: 53
- Previous / next: `None` / `None`
- Related evidence: `blk-11` (child, explicit), `blk-12` (child, explicit), `blk-8` (parent_id, explicit), `63` (section, explicit), `70` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### An Introduction to Transformers / 2 The transformer block

#### narrative

##### chunk-b8d5052c69a5078772f94b87 · part 1 · eligible

- Input ID: `embed-b798545481987b58c0704d3cf80215a08c1df926d22641752160634647d55012`
- Source pages: 2
- Canonical block IDs: 75, 76, 77
- Source lineage IDs: 75, 76, 77
- Previous / next: `chunk-f523d140cf7376dc362d6b99` / `chunk-b4deea389a577681b050b947`
- Related evidence: `chunk-b4deea389a577681b050b947` (next_chunk_id, proximity), `chunk-f523d140cf7376dc362d6b99` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 953 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 75[0:101], 76[0:33], 77[0:707]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block

The representation of the input sequence will be produced by iteratively applying a transformer block

X(m) = transformer-block(X(m−1)).

The block itself comprises two stages: one operating across the sequence and one operating across the features. The first stage refines each feature independently according to relationships between tokens across the sequence e.g. how much a word in a sequence at position n depends on previous words at position n′, or how much two different patches from an image are related to one another. This stage acts horizontally across rows of X(m−1). The second stage refines the features representing each token. This stage acts vertically across a column of X(m−1). By repeatedly applying the transformer block the representation at token n and feature d can be shaped by information at token n′ and feature d′.3
```


##### chunk-b4deea389a577681b050b947 · part 1 · eligible

- Input ID: `embed-fb4001afdef2ddd5f0d46498297b8c647f4594500b98f4a1f3d130fe32a8821c`
- Source pages: 2
- Canonical block IDs: 59, blk-26, blk-27
- Source lineage IDs: 59, blk-26, blk-27
- Previous / next: `chunk-b8d5052c69a5078772f94b87` / `chunk-ca821bedc79c1179b2ee18ce`
- Related evidence: `chunk-ca821bedc79c1179b2ee18ce` (next_chunk_id, proximity), `60` (parent_id, explicit), `blk-23` (parent_id, explicit), `chunk-b8d5052c69a5078772f94b87` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 602 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 59[0:87], blk-26[0:191], blk-27[0:223]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block

x(0)n which are each D dimensional. These can be collected together into an array X(0).

1 Strictly speaking, the collection of tokens does not need to have an order and the transformer can handle them as a set (where order does not matter), rather than a sequence. See section 3.

2 Note that much of the literature uses the transposed notation whereby the data matrix is N×D, but I want sequences to run across the page and features down it in the schematics (a convention I use in other lecture notes).
```


##### chunk-ca821bedc79c1179b2ee18ce · part 1 · eligible

- Input ID: `embed-d1cdda36311ae89d310c11c988ff5c18bf047c14a36cc1508c5ae6ead93ac4c6`
- Source pages: 2
- Canonical block IDs: 62, blk-31
- Source lineage IDs: 62, blk-31
- Previous / next: `chunk-b4deea389a577681b050b947` / `chunk-302fb48a070cd829ce39dc31`
- Related evidence: `chunk-302fb48a070cd829ce39dc31` (next_chunk_id, proximity), `69` (parent_id, explicit), `blk-29` (parent_id, explicit), `chunk-b4deea389a577681b050b947` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 656 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 62[0:154], blk-31[0:402]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block

sional vector x(0)n . These vectors are collected together into the input X(0). The matrix W can be learned with the rest of the transformer’s parameters.

3 The idea of interleaving processing across the sequence and across features is a common motif of many machine learning architectures including graph neural networks (interleaves processing across nodes and across features), Fourier neural operators (interleaves processing across space and across features), and bottleneck blocks in ResNets (interleaves processing across pixels and across features).
```


#### figure

##### 68 · part 1 · eligible

- Input ID: `embed-056203a35037f2d853683d323adb14c12b497744b5e84b984daf5ccdf82e935e`
- Source pages: 2
- Canonical block IDs: 68
- Source lineage IDs: 68
- Previous / next: `None` / `None`
- Related evidence: `63` (section, explicit), `74` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/1632aaae1ec04325767850fbcf761c2d02f4a2e2e2a1a6acd46c35e4e5b1634a.png
- UTF-8 bytes: 275 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block

Visual description: The figure shows a diagram of an input vector X^(0) with N columns, each representing a token. The vector of features for the nth token is labeled as x^(0)\_n.
```


##### 61 · part 1 · eligible

- Input ID: `embed-3b532e0aafb568cfb08ca59fff59c99b2f8d9602aeedfe72ebf236c62207e12b`
- Source pages: 2
- Canonical block IDs: 61
- Source lineage IDs: 61
- Previous / next: `None` / `None`
- Related evidence: `blk-23` (parent_id, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/b848704e0119eaff06286bdb45a13634ee01b92043d4a58ee17c0c7b41ad6e1f.png
- UTF-8 bytes: 458 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block

Visual description: The figure shows a process of transforming an image into a vector representation. It starts with an image divided into N patches, each represented as a vector. These vectors are then combined into a matrix X(0) with D rows and N columns. The equation x\_n(0) = W vec shows the relationship between the nth patch and its vector representation.
```


#### list

##### 69 · part 1 · excluded

- Input ID: `embed-26b286f4118166eb175eea9baf42b22b264ee1f8d5222b9db00201c1bc6e22c4`
- Source pages: 2
- Canonical block IDs: 69
- Source lineage IDs: 69
- Previous / next: `None` / `None`
- Related evidence: `blk-23` (child, explicit), `blk-29` (child, explicit), `blk-31` (child, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 60 · part 1 · excluded

- Input ID: `embed-8fc2d08af9d03db91aed8303b57811e11d25b3c9aacd655b7d6264b2b8667ea7`
- Source pages: 2
- Canonical block IDs: 60
- Source lineage IDs: 60
- Previous / next: `None` / `None`
- Related evidence: `blk-26` (child, explicit), `blk-27` (child, explicit), `blk-23` (parent_id, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### caption

##### blk-23 · part 1 · excluded

- Input ID: `embed-001fe94c46619f9ad896a435ff8c21981e9fb9c5d92dbde09a052c64c94ed7c9`
- Source pages: 2
- Canonical block IDs: blk-23
- Source lineage IDs: blk-23
- Previous / next: `None` / `None`
- Related evidence: `59` (child, explicit), `60` (child, explicit), `61` (child, explicit), `69` (parent_id, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-29 · part 1 · excluded

- Input ID: `embed-0099c2dd5b0998bf1bff07012d3d1dd9b55b437ec8bbf7080114869880b2a07a`
- Source pages: 2
- Canonical block IDs: blk-29
- Source lineage IDs: blk-29
- Previous / next: `None` / `None`
- Related evidence: `62` (child, explicit), `69` (parent_id, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

### An Introduction to Transformers / 2 The transformer block / 2.1 Stage 1: self-attention across the sequence

#### narrative

##### chunk-302fb48a070cd829ce39dc31 · part 1 · eligible

- Input ID: `embed-c0e1edec7a402e4b95d1cecc864aa64afdfad4fc6c0e194256cccdca01396876`
- Source pages: 3
- Canonical block IDs: 81, 82, 83, 84, 85, 87, 86, 88, 89
- Source lineage IDs: 81, 82, 83, 84, 85, 87, 86, 88, 89
- Previous / next: `chunk-ca821bedc79c1179b2ee18ce` / `chunk-f7fed261a5853d24ad1ec557`
- Related evidence: `chunk-f7fed261a5853d24ad1ec557` (next_chunk_id, proximity), `chunk-ca821bedc79c1179b2ee18ce` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1209 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 81[0:223], 82[0:152], 83[0:34], 84[0:7], 85[0:1], 87[0:23], 86[0:4], 88[0:513], 89[0:64]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

The output of the first stage of the transformer block is another D × N array, Y (m). The output is produced by aggregating information across the sequence independently for each feature using an operation called attention.

Attention. Specifically, the output vector at location n, denoted yn(m), is produced by a simple weighted average of the input features at location n′ =

1...N, denoted x(nm′ −1), that is4

yn(m) =

N

x(nm′ −1)A(nm′,n) . (1)

n′=1

Here the weighting is given by a so-called attention matrix A(nm′,n) which is of size5 N × N and normalises over its columns Nn′=1 A(nm′,n) = 1. Intuitively speaking A(nm′,n) will take a high value for locations in the sequence n′ which are of high relevance for location n. For irrelevant locations, it will take the value 0. For example, all patches of a visual scene coming from a single object might have high corresponding attention values. We can compactly write the relationship as a matrix multiplication,

Y (m) = X(m−1)A(m), (2) and we illustrate it below in figure 3.6
```


##### chunk-f7fed261a5853d24ad1ec557 · part 1 · eligible

- Input ID: `embed-fc2abf5d85b29ad79f43360f035f3dfc12cfdbbe0f9d7ff72f768716f90193e6`
- Source pages: 3
- Canonical block IDs: 92, 93, 95, 94, 99, 97, 98, blk-52, 51, blk-54, blk-55
- Source lineage IDs: 92, 93, 95, 94, 99, 97, 98, blk-52, 51, blk-54, blk-55
- Previous / next: `chunk-302fb48a070cd829ce39dc31` / `chunk-3d8d2af4a05e72ba1aada405`
- Related evidence: `chunk-3d8d2af4a05e72ba1aada405` (next_chunk_id, proximity), `79` (parent_id, explicit), `blk-52` (parent_id, explicit), `chunk-302fb48a070cd829ce39dc31` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2134 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 92[0:234], 93[0:248], 95[0:12], 94[0:7], 99[0:1], 97[0:14], 98[0:7], blk-52[0:185], 51[0:485], blk-54[0:164], blk-55[0:586]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

Self-attention. So far, so simple. But where does the attention matrix come from? The neat idea in the first stage of the transformer is that the attention matrix is generated from the input sequence itself – so-called self-attention.

A simple way of generating the attention matrix from the input would be to measure the similarity between two locations by the dot product between the features at those two locations and then use a softmax function to handle the normalisation i.e.7

exp(x⊤n xn′)

An,n′ =

.

N n′′=1 exp(x⊤

n′′xn′)

4 Relationship to Convolutional Neural Networks (CNNs). The attention mechanism can recover convolutional filtering as a special case e.g. if x(0)n is a 1D regularly sampled time-series

and A(nm′,n) = A(nm′−)n then the attention mechanism in eq. 1 becomes a convolution. Unlike normal CNNs, these filters have full temporal support. Later we will see that the filters themselves dynamically depend on the input, another difference from standard CNNs. We will also see a similarity: transformers will use multiple attention maps in each layer in the same way that CNNs use multiple filters (though typically transformers have fewer attention maps than CNNs have channels).

5 The need for transformers to store and compute N×N attention arrays can be a major computational bottleneck, which makes processing of long sequences challenging.

6 When training transformers to perform autoregressive prediction, e.g. predicting the next word in a sequence based on the previous ones, a clever modification to the model can be used to accelerate training and inference. This involves applying the transformer to the whole sequence, and using masking in the attention mechanism (A(m) becomes an upper triangular matrix) to prevent future tokens affecting the representation at earlier tokens. Causal predictions can then be made for the entire sequence in one forward pass through the transformer. See section 4 for more information.
```


##### chunk-3d8d2af4a05e72ba1aada405 · part 1 · eligible

- Input ID: `embed-1270e5773bf8a93ff9ed2911d42eaec8f89334c56e8e0be6786ee1a648ddd442`
- Source pages: 3, 4
- Canonical block IDs: blk-55, blk-56, 102, 104, 103, 106, 107, 108, 109, 111, 116, 110, 113, 114, 115, 117, 118, 119
- Source lineage IDs: blk-55, blk-56, 102, 104, 103, 106, 107, 108, 109, 111, 116, 110, 113, 114, 115, 117, 118, 119
- Previous / next: `chunk-f7fed261a5853d24ad1ec557` / `chunk-ee2d1b45ec190ce1c33555d6`
- Related evidence: `chunk-ee2d1b45ec190ce1c33555d6` (next_chunk_id, proximity), `79` (parent_id, explicit), `chunk-f7fed261a5853d24ad1ec557` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2168 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-55[398:586], blk-56[0:126], 102[0:252], 104[0:15], 103[0:7], 106[0:14], 107[0:10], 108[0:622], 109[0:161], 111[0:16], 116[0:5], 110[0:7], 113[0:14], 114[0:5], 115[0:7], 117[0:142], 118[0:149], 119[0:183]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

affecting the representation at earlier tokens. Causal predictions can then be made for the entire sequence in one forward pass through the transformer. See section 4 for more information.

7 We temporarily suppress the superscripts here to ease the notation so A(n,nm)′ becomes An,n′ and similarly x(nm) becomes xn.

However, this naïve approach entangles information about the similarity between locations in the sequence with the content of the sequence itself. An alternative is to perform the same operation on a linear transformation of the sequence, Uxn, so that8

exp(x⊤n U⊤Uxn′)

An,n′ =

N n′′=1 exp(x⊤

n′′U⊤Uxn′)

Typically, U will project to a lower dimensional space i.e. U is K×D dimensional with K < D. In this way only some of the features in the input sequence need be used to compute the similarity, the others being projected out, thereby decoupling the attention computation from the content. However, the numerator in this construction is symmetric. This could be a disadvantage. For example, we might want the word ‘caulking iron’ to be strongly associated with the word ‘tool’ (as it is a type of tool), but have the word ‘tool’ more weakly associated with the word ‘caulking iron’ (because most of us rarely encounter it).9

Fortunately, it is simple to generalise the attention mechanism above to be asymmetric by applying two different linear transformations to the original sequence,

exp x⊤n Uk⊤Uqxn′

. (3)

An,n′ =

N n′′=1 exp x⊤

n′′U⊤

k Uqxn′

The two quantities that are dot-producted together here qn = Uqxn and kn = Ukxn are typically known as the queries and the keys, respectively.

Together equations 2 and 3 define the self-attention mechanism. Notice that the K × D matrices Uq and Uk are the only parameters of this mechanism.10

Multi-head self-attention (MHSA). In the self-attention mechanisms described above, there is one attention matrix which describes the similarity of two locations within the sequence. 
```


##### chunk-ee2d1b45ec190ce1c33555d6 · part 1 · eligible

- Input ID: `embed-605832e0fc6d48a3fb0821df7ed9b59ccdee5716481ddc67d0e2a8a733a12dcd`
- Source pages: 4
- Canonical block IDs: 119, 120, 122, 124, 121, 123, 127, 126, 128, 125, 133, 131, 130, 132, 134, 135, 136, 137, blk-91, 35, 36, 37, 39, 41, 42, 44, 45, 46, blk-101, blk-102
- Source lineage IDs: 119, 120, 122, 124, 121, 123, 127, 126, 128, 125, 133, 131, 130, 132, 134, 135, 136, 137, blk-91, 35, 36, 37, 39, 41, 42, 44, 45, 46, blk-101, blk-102
- Previous / next: `chunk-3d8d2af4a05e72ba1aada405` / `chunk-245c1a82cc50ea048f4abd42`
- Related evidence: `chunk-245c1a82cc50ea048f4abd42` (next_chunk_id, proximity), `101` (parent_id, explicit), `blk-91` (parent_id, explicit), `chunk-3d8d2af4a05e72ba1aada405` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2189 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 119[0:334], 120[0:310], 122[0:1], 124[0:27], 121[0:23], 123[0:3], 127[0:1], 126[0:11], 128[0:8], 125[0:13], 133[0:3], 131[0:1], 130[0:21], 132[0:8], 134[0:58], 135[0:124], 136[0:160], 137[0:275], blk-91[0:47], 35[0:7], 36[0:15], 37[0:1], 39[0:2], 41[0:24], 42[0:1], 44[0:2], 45[0:1], 46[0:186], blk-101[0:205], blk-102[0:53]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

Multi-head self-attention (MHSA). In the self-attention mechanisms described above, there is one attention matrix which describes the similarity of two locations within the sequence. This can act as a bottleneck in the architecture – it would be useful for pairs of points to be similar in some ‘dimensions’ and different in others.11

In order to increase capacity of the first self-attention stage, the transformer block applies H sets of self-attention in parallel12 (termed H heads) and then linearly projects the results down to the D × N array required for further processing. This slight generalisation is called multi-head self-attention.

H

Vh(m)X(m−1)A(hm), where (4)

Y (m) = MHSAθ(X(m−1)) =

h=1

⊤

exp kh,n(m)

qh,n(m)′

[A(hm)]n,n′ =

(5)

⊤

N n′′=1 exp kh,n(m)′′

qh,n(m)′

qh,n(m) = Uq(m,h)x(nm−1) and kh,n(m) = Uk(m,h)x(nm−1). (6)

Here the H matrices Vh(m) which are D ×D project the H self-attention stages down to the required output dimensionality D.13

The addition of the matrices Vh(m), and the fact that retaining just the diagonal elements of the attention matrix A(m) will interact the signal instantaneously

with itself, does mean there is some cross-feature processing in multi-head selfattention, as opposed to it containing purely cross-sequence processing. However, the stage has limited capacity for this type of processing and it is the job of the second stage to address this.

8 Often you will see attention parameterised as

An,n′ =

exp(x⊤n U⊤Uxn′/

√

D)

N n′′=1 exp(x⊤n′′U⊤Uxn′/

√

D)

.

Dividing the exponents by the square-root of the dimensionality of the projected vector helps numerical stability, but in this presentation we absorb this term into U to improve clarity.

9 Some of this effect could be handled by the normalisation in the denominator, but asymmetric similarity allows more flexibility. However, I do not know of experimental evidence to support using Uq ̸= Uk.

10 Relationship to Recurrent Neural Networks (RNNs). 
```


##### chunk-245c1a82cc50ea048f4abd42 · part 1 · eligible

- Input ID: `embed-c3709a62418c265659a4b229a235de8ab576eb956ec0355ad4ad2ae2ecbebcfb`
- Source pages: 4
- Canonical block IDs: blk-101, blk-102, 47, 48, 49, 50, blk-107, blk-108, blk-109
- Source lineage IDs: blk-101, blk-102, 47, 48, 49, 50, blk-107, blk-108, blk-109
- Previous / next: `chunk-ee2d1b45ec190ce1c33555d6` / `chunk-4fd5de567d218b8a98a5b06f`
- Related evidence: `chunk-4fd5de567d218b8a98a5b06f` (next_chunk_id, proximity), `101` (parent_id, explicit), `blk-102` (parent_id, explicit), `chunk-ee2d1b45ec190ce1c33555d6` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2054 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-101[80:205], blk-102[0:314], 47[0:94], 48[0:97], 49[0:99], 50[0:236], blk-107[0:235], blk-108[0:160], blk-109[0:520]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

but asymmetric similarity allows more flexibility. However, I do not know of experimental evidence to support using Uq ̸= Uk.

10 Relationship to Recurrent Neural Networks (RNNs). It is illuminating to compare the temporal processing in the transformer to that of RNNs which recursively update a hidden state feature representation (x(1)n ) based on the current observation (x(0)n ) and the previous hidden state x(1)n = f(x(1)n−1; x(0)n ) =

f(f(x(1)n−2; x(0)n−1); x(0)n ). Here we’ve unrolled the RNN one step to show that observations

which are nearby to the hidden state (e.g. x(0)n ) are treated differently from observations that

are further away (e.g. x(0)n−1), as information is propagated by recurrent application of the func-

tion f(·). In contrast, in the transformer, selfattention treats all observations at all time-points in an identical manner, no matter how far away they are. This is one reason why they find it simpler to learn long-range relationships.

11 If attention matrices are viewed as a datadriven version of filters in a CNN, then the need for more filters / channels is clear. Typical choices for the number of heads H is 8 or 16, lower than typical numbers of channels in a CNN.

12 The computational cost of multi-head selfattention is usually dominated by the matrix multiplication involving the attention matrix and is therefore O(HDN2).

13 The product of the matrices Vh(m)X(m−1) is related to the so-called values which are normally introduced in descriptions of self-attention along side queries and keys. In the usual presentation, there is a redundancy between the linear transform used to compute the values and the linear projection at the end of the multi-head selfattention, so we have not explicitly introduced them here. The standard presentation can be recovered by setting Vh to be a low-rank matrix Vh = UhUv,h where Uh is DxK and Uv,h is KxD. 
```


##### chunk-4fd5de567d218b8a98a5b06f · part 1 · eligible

- Input ID: `embed-9902011846256864ace36dd1d57b71efd6b545405e4c85fdaa3f4605cfd7d5f9`
- Source pages: 4
- Canonical block IDs: blk-109
- Source lineage IDs: blk-109
- Previous / next: `chunk-245c1a82cc50ea048f4abd42` / `chunk-81d2cbe74fc24398557326bb`
- Related evidence: `chunk-81d2cbe74fc24398557326bb` (next_chunk_id, proximity), `101` (parent_id, explicit), `chunk-245c1a82cc50ea048f4abd42` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 477 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-109[331:664]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

selfattention, so we have not explicitly introduced them here. The standard presentation can be recovered by setting Vh to be a low-rank matrix Vh = UhUv,h where Uh is DxK and Uv,h is KxD. Typically K is set to K = D/H so that changing the number of heads leads to models with similar numbers of parameters and computational demands.
```


##### chunk-81d2cbe74fc24398557326bb · part 1 · eligible

- Input ID: `embed-7215fb54f2110825e656016d05f699cbf0e06bb20d218fea661c881c3519c943`
- Source pages: 5
- Canonical block IDs: 142
- Source lineage IDs: 142
- Previous / next: `chunk-4fd5de567d218b8a98a5b06f` / `chunk-c9b97c22e85924402a6c619f`
- Related evidence: `chunk-c9b97c22e85924402a6c619f` (next_chunk_id, proximity), `chunk-4fd5de567d218b8a98a5b06f` (previous_chunk_id, proximity), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 369 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 142[0:223]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

Figure 4: Multi-head self-attention applies H selfattention operations in parallel and then linearly projects the HD × N dimensional output down to D ×N by applying a linear transform, implemented here by the H matrices Vh.
```


#### figure

##### 90 · part 1 · eligible

- Input ID: `embed-f3baf5e858cfcd7c13db9ca95f4288463f0fdf8146cf9153a8f7665d3fd138c1`
- Source pages: 3
- Canonical block IDs: 90
- Source lineage IDs: 90
- Previous / next: `None` / `None`
- Related evidence: `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/3eacdefddd3589776601451198fe2e0bf66c406f4a8512c13434bd764bc5cbb0.png
- UTF-8 bytes: 458 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

Visual description: The figure shows three matrices labeled as Y(m), X(m-1), and A(m). The matrix Y(m) has dimensions D x N, the matrix X(m-1) has dimensions D x N, and the matrix A(m) has dimensions N x N. The matrix Y(m) is multiplied by a scalar d and then added to the matrix X(m-1) to produce the matrix A(m).
```


##### 141 · part 1 · eligible

- Input ID: `embed-aec5c11f39e8bb96b719ef70aa5fbf2ab762fd04cdb15df8a1b12b489eeace63`
- Source pages: 5
- Canonical block IDs: 141
- Source lineage IDs: 141
- Previous / next: `None` / `None`
- Related evidence: `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/97ef8359abf5e4a608ada18405d93c26531d0f5ebc51735ba0d56f8588ba5920.png
- UTF-8 bytes: 377 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.1 Stage 1: self-attention across the sequence

Visual description: The figure shows a mathematical equation with matrices and vectors. The equation is Y(m) = sum from h=1 to H of Vh times X(m-1) times Ah(m). The dimensions of the matrices and vectors are shown below the equation.
```


#### caption

##### 91 · part 1 · excluded

- Input ID: `embed-4e466f3a76a13a7ec5c0bf97a7666859bebc801acd15124657672cb5b175bb6b`
- Source pages: 3
- Canonical block IDs: 91
- Source lineage IDs: 91
- Previous / next: `None` / `None`
- Related evidence: `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 140 · part 1 · excluded

- Input ID: `embed-3d48256f66d5e4b73cafc5898e5ed8a8446889ffa00602701b1da79598491865`
- Source pages: 5
- Canonical block IDs: 140
- Source lineage IDs: 140
- Previous / next: `None` / `None`
- Related evidence: `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### list

##### 79 · part 1 · excluded

- Input ID: `embed-1af9effaad2270545caade4cb350af08d1ed57acdb00261539b1cc42db4a0ef2`
- Source pages: 3
- Canonical block IDs: 79
- Source lineage IDs: 79
- Previous / next: `None` / `None`
- Related evidence: `blk-52` (child, explicit), `blk-54` (child, explicit), `blk-55` (child, explicit), `blk-56` (child, explicit), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 101 · part 1 · excluded

- Input ID: `embed-921c15014dc8e663d98e8e5ad898c1af5d68563a57671316b7ab9b0785fd6df5`
- Source pages: 4
- Canonical block IDs: 101
- Source lineage IDs: 101
- Previous / next: `None` / `None`
- Related evidence: `blk-101` (child, explicit), `blk-102` (child, explicit), `blk-107` (child, explicit), `blk-108` (child, explicit), `blk-109` (child, explicit), `blk-91` (child, explicit), `63` (section, explicit), `74` (section, explicit), `80` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### An Introduction to Transformers / 2 The transformer block / 2.2 Stage 2: multi-layer perceptron across features

#### narrative

##### chunk-c9b97c22e85924402a6c619f · part 1 · eligible

- Input ID: `embed-960de2445215f620579f6a7297824ae3cd122dec8c5ee358dd6a47044493adb5`
- Source pages: 5
- Canonical block IDs: 144, 145, 146
- Source lineage IDs: 144, 145, 146
- Previous / next: `chunk-81d2cbe74fc24398557326bb` / `chunk-9fd753903854eed3d37c9ab2`
- Related evidence: `chunk-9fd753903854eed3d37c9ab2` (next_chunk_id, proximity), `chunk-81d2cbe74fc24398557326bb` (previous_chunk_id, proximity), `143` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 514 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 144[0:260], 145[0:20], 146[0:80]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.2 Stage 2: multi-layer perceptron across features

The second stage of processing in the transformer block operates across features, refining the representation using a non-linear transform. To do this, we simply apply a multi-layer perceptron (MLP) to the vector of features at each location n in the sequence,

x(nm) = MLPθ(yn(m)).

Notice that the parameters of the MLP, θ, are the same for each location n.14 15
```


### An Introduction to Transformers / 2 The transformer block / 2.3 The transformer block: Putting it all together with residual connections and layer normalisation

#### narrative

##### chunk-9fd753903854eed3d37c9ab2 · part 1 · eligible

- Input ID: `embed-4e930547c7a90b9b8f7f609a46b6c5f65226a21044a25d3a2246ac0ffdc6cdb4`
- Source pages: 5
- Canonical block IDs: 148, 149, 150, 151, 153, 156, 152, 157, blk-127
- Source lineage IDs: 148, 149, 150, 151, 153, 156, 152, 157, blk-127
- Previous / next: `chunk-c9b97c22e85924402a6c619f` / `chunk-e7cbc16a3d4be59a23ec8f87`
- Related evidence: `chunk-e7cbc16a3d4be59a23ec8f87` (next_chunk_id, proximity), `139` (parent_id, explicit), `chunk-c9b97c22e85924402a6c619f` (previous_chunk_id, proximity), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2174 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 148[0:245], 149[0:375], 150[0:503], 151[0:441], 153[0:9], 156[0:42], 152[0:7], 157[0:130], blk-127[0:183]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

We can now stack MHSA and MLP layers to produce the transformer block. Rather than doing this directly, we make use of two ubiquitous transformations to produce a more stable model that trains more easily: residual connections and normalisation.

Residual connections. The use of residual connections is widespread across machine learning as they make initialisation simple, have a sensible inductive bias towards simple functions, and stabilise learning [Szegedy et al., 2017]. Instead of directly specifying a function x(m) = fθ(x(m−1)), the idea is to parameterise it in terms of an identity mapping and a residual term

x(m) = x(m−1) + resθ(x(m−1)). Equivalently, this can be viewed as modelling the differences between the representation x(m) − x(m−1) = resθ(x(m−1)) and will work well when the function that is being modelled is close to identity. This type of parameterisation is used for both the MHSA and MLP stages in the transformer, with the idea that each applies a mild non-linear transformation to the representation. Over many layers, these mild non-linear transformations compose to form large transformations.

Token normalisation. The use of normalisation, such as LayerNorm and BatchNorm, is also widespread across the deep learning community as a means to stabilise learning. There are many potential choices for how to compute normalisation statistics (see figure 5 for a discussion), but the standard approach is to use LayerNorm [Ba et al., 2016] which normalises each token separately, removing the mean and dividing by the standard deviation,16

1 var(xn)

(xd,n − mean(xn))γd + βd = LayerNorm(X)d,n

x¯d,n =

where mean(xn) = D1 Dd=1 xd,n and var(xn) = D1 Dd=1(xd,n − mean(xn))2. The two parameters γd and βd are a learned scale and shift.

14 The MLPs used typically have one or two hidden-layers with dimension equal to the number of features D (or larger). The computational cost of this step is therefore roughly N×D×D. 
```


##### chunk-e7cbc16a3d4be59a23ec8f87 · part 1 · eligible

- Input ID: `embed-89b60936228c14f5ceed8c0d79c377be6c885ddf2a42c7093ab1434c6f31891a`
- Source pages: 5
- Canonical block IDs: blk-127, blk-128, blk-129
- Source lineage IDs: blk-127, blk-128, blk-129
- Previous / next: `chunk-9fd753903854eed3d37c9ab2` / `chunk-70fb662d3f9e1d42158d0e08`
- Related evidence: `chunk-70fb662d3f9e1d42158d0e08` (next_chunk_id, proximity), `139` (parent_id, explicit), `chunk-9fd753903854eed3d37c9ab2` (previous_chunk_id, proximity), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1641 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-127[0:396], blk-128[0:960], blk-129[0:78]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

14 The MLPs used typically have one or two hidden-layers with dimension equal to the number of features D (or larger). The computational cost of this step is therefore roughly N×D×D. If the feature embedding size approaches the length of the sequence D ≈ N, the MLPs can start to dominate the computational complexity (e.g. this can be the case for vision transformers which embed large patches).

15 Relationship to Graph Neural Networks (GNNs). At a high level, graph neural networks interleave two steps. First, a message passing step where each node receives messages from its neighbours which are then aggregated together. Second, a feature processing step where the incoming aggregated messages are used to update each node’s features. Through this lens, the transformer can be viewed as an unrolled GNN with each token corresponding to an edge of a fully connected graph. MHSA forms the message passing step, and the MLPs forming the feature update step. Each transformer block corresponds to one update of the GNN. Moreover, many methods for scaling transformers introduce sparse forms of attention where each token attends to only a restricted set of other tokens, that is they specify a sparse graph connectivity structure. Arguably, in this way transformers are more general as they can use different graphs at different layers in the transformer.

16 This is also known as z-scoring in some fields and is related to whitening.
```


##### chunk-70fb662d3f9e1d42158d0e08 · part 1 · eligible

- Input ID: `embed-0e33109a4be0fd3d6897a6d89ae21dfa0ba68eb26c66343accc2b8de24f612e6`
- Source pages: 6
- Canonical block IDs: 162, 164, 165, 166
- Source lineage IDs: 162, 164, 165, 166
- Previous / next: `chunk-e7cbc16a3d4be59a23ec8f87` / `chunk-c3505ee41801630f72cc27d4`
- Related evidence: `chunk-c3505ee41801630f72cc27d4` (next_chunk_id, proximity), `chunk-e7cbc16a3d4be59a23ec8f87` (previous_chunk_id, proximity), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1056 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 162[0:338], 164[0:178], 165[0:237], 166[0:100]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

Figure 5: Transformers perform layer normalisation (left hand schematic) which normalises the mean and standard deviation of each individual token in each sequence in the batch. Batch normalisation (right hand schematic), which normalises over the sequence and batch dimension together, is found to be far less stable [Shen et al., 2020].

As this transform normalises each token individually and as LayerNorm is sometimes applied differently in CNNs, see figure 6, I would prefer to call this normalisation TokenNorm.

This transform stops feature representations blowing up in magnitude as nonlinearities are repeatedly applied through neural networks.17 In transformers, LayerNorm is usually applied in the residual terms of both the MHSA and MLP stages.

Putting this all together, we have the standard transformer block shown schematically in figure 7.18
```


##### chunk-c3505ee41801630f72cc27d4 · part 1 · eligible

- Input ID: `embed-2585d81c25635474fb73d7cf8ff676d38df2146dfe22a70fdae3ccd9e2de5237`
- Source pages: 6
- Canonical block IDs: blk-138
- Source lineage IDs: blk-138
- Previous / next: `chunk-70fb662d3f9e1d42158d0e08` / `chunk-c5ca83d98c0881c489319ab0`
- Related evidence: `chunk-c5ca83d98c0881c489319ab0` (next_chunk_id, proximity), `163` (parent_id, explicit), `chunk-70fb662d3f9e1d42158d0e08` (previous_chunk_id, proximity), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 478 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-138[0:281]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

17 Whilst it is possible to control the nonlinearities and weights in neural networks to prevent explosion of the representation, the constraints this places on the activation functions can adversely affect learning. The LayerNorm approach is arguably simpler and simpler to train.
```


##### chunk-c5ca83d98c0881c489319ab0 · part 1 · eligible

- Input ID: `embed-18314ed362dff0b5cbbd49475177c82564c8f64c07a7ce61b80801dc0d87fdaa`
- Source pages: 6
- Canonical block IDs: 31, blk-141
- Source lineage IDs: 31, blk-141
- Previous / next: `chunk-c3505ee41801630f72cc27d4` / `chunk-b3d45776cfb1d1fa0206f0e9`
- Related evidence: `chunk-b3d45776cfb1d1fa0206f0e9` (next_chunk_id, proximity), `163` (parent_id, explicit), `blk-138` (parent_id, explicit), `chunk-c3505ee41801630f72cc27d4` (previous_chunk_id, proximity), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 946 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 31[0:604], blk-141[0:135]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

Figure 6: In CNNs LayerNorm is ambiguous applied sometimes referring to normalising across both the features and the feature maps (i.e. across the height and width of the images) and sometimes just across the features (left hand schematic). As the height and width dimension in CNNs corresponds to the sequence dimension, 1 . . . N of transformers, the term ’LayerNorm’ is arguably used inconsistently (compare to figure 5). I would prefer to call the normalisation used in transformers ’token normalisation’ instead to avoid confusion. Batch normalisation (right hand schematic) is consistently defined.

18 The exact configuration of the normalisation and residual layers can differ, but here we show a standard setup [Xiong et al., 2020].
```


#### list

##### 139 · part 1 · excluded

- Input ID: `embed-860b2830f6e167ee8311d42939f84fd6e854d039950952f6b298e2655581b957`
- Source pages: 5
- Canonical block IDs: 139
- Source lineage IDs: 139
- Previous / next: `None` / `None`
- Related evidence: `blk-127` (child, explicit), `blk-128` (child, explicit), `blk-129` (child, explicit), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 163 · part 1 · excluded

- Input ID: `embed-48239f0672955200b34d953567f6e2c4c9e19465026bc84e61da45bcf221a050`
- Source pages: 6
- Canonical block IDs: 163
- Source lineage IDs: 163
- Previous / next: `None` / `None`
- Related evidence: `blk-138` (child, explicit), `blk-141` (child, explicit), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### figure

##### 161 · part 1 · eligible

- Input ID: `embed-12740e30514d37d13f66553eb164e6fbbde55d0e54fde194624446e4e30f224a`
- Source pages: 6
- Canonical block IDs: 161
- Source lineage IDs: 161
- Previous / next: `None` / `None`
- Related evidence: `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/05ae857833a6d039121b17f493fb53561acf14c2a575856123604acfdaa4e91c.png
- UTF-8 bytes: 754 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

Visual description: The figure shows two 3D cubes representing different normalization methods for transformers. The left cube is labeled "LayerNorm for transformers (TokenNorm)" and the right cube is labeled "BatchNorm for transformers." Each cube has dimensions labeled as "d=1" and "d=D" for depth, "n=1" and "n=N" for sequence length, and "feature" for the feature dimension. The left cube has a shaded area indicating the normalization applied to each token, while the right cube has a shaded area indicating the normalization applied across the batch.
```


##### 167 · part 1 · eligible

- Input ID: `embed-a3e74a8537b97cec653731a402a79722b82cc9f79ade713ae9922432befbc050`
- Source pages: 6
- Canonical block IDs: 167
- Source lineage IDs: 167
- Previous / next: `None` / `None`
- Related evidence: `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/4adc88a348eaf72cf51a52155204728b636d4a828ee8d2e763df87f1dfd9e77d.png
- UTF-8 bytes: 580 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

Visual description: The figure shows a flowchart of a mathematical model with equations and labeled components. The equations are X(m) = Y(m) + MLP(Y(m)), Y(m) = LayerNorm(Y(m)), Y(m) = X(m-1) + MHSA(X(m-1)), and X(m-1) = LayerNorm(X(m-1)). The flowchart includes arrows pointing from X(m) to Y(m), Y(m) to X(m-1), and X(m-1) to Y(m). The labels MLP, MHSA, and Norm are also present.
```


##### 30 · part 1 · eligible

- Input ID: `embed-4fd687bd7fc38009c19783ddfdad5de6a16ef78bad60e94e2a4cd860443f3557`
- Source pages: 6
- Canonical block IDs: 30
- Source lineage IDs: 30
- Previous / next: `None` / `None`
- Related evidence: `blk-138` (parent_id, explicit), `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: s3://odl-parser-images-prod-445567096027/images/1b571de6719f6ee79c54221fd64243c2fc93322b13b66f676dce3d3eb4051ddd.png
- UTF-8 bytes: 688 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
2 The transformer block
2.3 The transformer block: Putting it all together with residual connections and layer normalisation

Visual description: The figure is a diagram comparing two types of normalization techniques for CNNs: LayerNorm and BatchNorm. The left side shows LayerNorm for CNNs, represented by a cube with dimensions labeled as 'd=1', 'd=D', and 'batch'. The right side shows BatchNorm for CNNs, also represented by a cube with dimensions labeled as 'd=1', 'd=D', 'n=1', and 'n=N'. The cubes are divided into smaller squares, with the left side having a shaded area indicating the normalization process.
```


#### caption

##### 168 · part 1 · excluded

- Input ID: `embed-73bada9edba1f98c61d9301b19b50859644ecc5ea4adf3eaf8c5f766045a55e9`
- Source pages: 6
- Canonical block IDs: 168
- Source lineage IDs: 168
- Previous / next: `None` / `None`
- Related evidence: `147` (section, explicit), `63` (section, explicit), `74` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

### An Introduction to Transformers / 3 Position encoding

#### narrative

##### chunk-b3d45776cfb1d1fa0206f0e9 · part 1 · eligible

- Input ID: `embed-7e81e6db4cc961cb07b3f177e5db0c47a4616aec0755be17478a63109949a13d`
- Source pages: 6, 7
- Canonical block IDs: 170, 173, 174
- Source lineage IDs: 170, 173, 174
- Previous / next: `chunk-c5ca83d98c0881c489319ab0` / `chunk-619854d2b4ab8215a52dbe95`
- Related evidence: `chunk-619854d2b4ab8215a52dbe95` (next_chunk_id, proximity), `chunk-c5ca83d98c0881c489319ab0` (previous_chunk_id, proximity), `169` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1752 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 170[0:387], 173[0:46], 174[0:1209]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
3 Position encoding

The transformer treats the data as a set — if you permute the columns of X(0) (i.e. re-order the tokens in the input sequence) you permute all the representations throughout the network X(m) in the same way. This is key for many applications since there may not be a natural way to order the original data into a sequence of tokens. For example, there is no single ‘correct’ order to map

image patches into a one dimensional sequence.

However, this presents a problem since positional information is key in many problems and the transformer has thrown it out. The sequence ‘herbivores eat plants’ should not have the same representation (up to permutation) as ‘plants eat herbivores’. Nor should an image have the same representation as one comprising the same patches randomly permuted. Thankfully, there is a simple fix for this: the location of each token within the original dataset should be included in the token itself, or through the way it is processed. There are several options how to do this, one is to include this information directly into the embedding X(0). E.g. by simply adding the position embedding (surprisingly this works19) or concatenating. The position information can be fixed e.g. adding a vector of sinusoids of different frequencies and phases to encode position of a word in a sentence [Vaswani et al., 2017], or it can be a free parameter which is learned [Devlin et al., 2019], as it often done in image transformers. There are also approaches to include relative distance information between pairs of tokens by modifying the self-attention mechanism [Wu et al., 2021] which connects to equivariant transformers.
```


### An Introduction to Transformers / 4 Application specific transformer variants

#### narrative

##### chunk-619854d2b4ab8215a52dbe95 · part 1 · eligible

- Input ID: `embed-ff7c7614ddcf524a109b2a01832a2f05156ca49ac0878dc8615f1b2f8c3a1bdb`
- Source pages: 7
- Canonical block IDs: 176
- Source lineage IDs: 176
- Previous / next: `chunk-b3d45776cfb1d1fa0206f0e9` / `chunk-a9037fd6d85be2c1f14725f5`
- Related evidence: `chunk-a9037fd6d85be2c1f14725f5` (next_chunk_id, proximity), `chunk-b3d45776cfb1d1fa0206f0e9` (previous_chunk_id, proximity), `175` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 427 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 176[0:311]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
4 Application specific transformer variants

For completeness we will give some simple examples for how the standard transformer architecture above is used and modified for specific applications. This includes adding a head to the transformer blocks to carry out the desired prediction task, but also modifications to the standard construction of the body.
```


### An Introduction to Transformers / 4 Application specific transformer variants / 4.1 Auto-regressive language modelling

#### narrative

##### chunk-a9037fd6d85be2c1f14725f5 · part 1 · eligible

- Input ID: `embed-e00875ec849e5ad7842d50b8c353b1f55d1bfb74b677ed376b68aa3791126fee`
- Source pages: 7
- Canonical block IDs: 178, 179, 180, 181, 182, blk-155, 23
- Source lineage IDs: 178, 179, 180, 181, 182, blk-155, 23
- Previous / next: `chunk-619854d2b4ab8215a52dbe95` / `chunk-7093abcb0e54f52f539d64ff`
- Related evidence: `chunk-7093abcb0e54f52f539d64ff` (next_chunk_id, proximity), `172` (parent_id, explicit), `blk-155` (parent_id, explicit), `chunk-619854d2b4ab8215a52dbe95` (previous_chunk_id, proximity), `175` (section, explicit), `177` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2203 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 178[0:358], 179[0:710], 180[0:366], 181[0:157], 182[0:157], blk-155[0:49], 23[0:227]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
4 Application specific transformer variants
4.1 Auto-regressive language modelling

In auto-regressive language modelling the goal is to predict the next word wn in the sequence given the previous words w1:n−1, that is to return p(wn = w|w1:n−1). Two modifications are required to use the transformer for this task — a change to the body to make the architecture efficient and the addition of a head to make the predictions for the next word.

Modification to the body: auto-regressive masking. Applying the version of the transformer we have covered so far to auto-regressive prediction is computationally expensive, both during training and testing. To see this, note that AR prediction requires making a sequence of predictions: you start by predicting the first word p(w1 = w), then you predict the second given the first p(w2 = w|w1), then the third word given the first two p(w2 = w|w1,w2), and so on until you predict the last item in the sequence p(wN = w|w1:N−1). This requires applying the transformer N − 1 times with input sequences that grow by one word each time: w1,w1:2,...,w1:N−1. This is very costly at both training-time and test-time.

Fortunately, there is a neat way around this by enabling the transformer to support incremental updates whereby if you add a new token to an existing sequence, you do not change the representation for the old tokens. To make this property clear, I will define it mathematically: let the output of the incremental transformer applied to the first n words be denoted20

X(n) = transformer-incremental(w1:n). Then the output of the incremental transformer when applied to n + 1 words is X(n+1) = transformer-incremental(w1:n+1).

In the incremental transformer X(n) = X1:(nD,+1)1:n i.e. the representation of the old tokens has not changed by adding the new one. If we have this property

19 Vision transformers [Dosovitskiy et al., 2021]

use x(0)n = Wpn + en where pn is the nth vectorised patch, en is the learned position embedding, and W is the patch embedding matrix. Arguably it would be more intuitive to append the position embedding to the patch embedding. 
```


##### chunk-7093abcb0e54f52f539d64ff · part 1 · eligible

- Input ID: `embed-efff0503e70deebdf0584ce16198085f2790abefa20f056a03e11e86d2a1794e`
- Source pages: 7, 8
- Canonical block IDs: 23, 24, 25, 26, 27, blk-162, blk-163, 29, blk-165, 185, 186, 187, 188, 190, 189, 192
- Source lineage IDs: 23, 24, 25, 26, 27, blk-162, blk-163, 29, blk-165, 185, 186, 187, 188, 190, 189, 192
- Previous / next: `chunk-a9037fd6d85be2c1f14725f5` / `chunk-887bb324feee80553ae0f09d`
- Related evidence: `chunk-887bb324feee80553ae0f09d` (next_chunk_id, proximity), `172` (parent_id, explicit), `28` (parent_id, explicit), `blk-155` (parent_id, explicit), `chunk-a9037fd6d85be2c1f14725f5` (previous_chunk_id, proximity), `175` (section, explicit), `177` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2178 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 23[37:333], 24[0:1], 25[0:6], 26[0:17], 27[0:6], blk-162[0:31], blk-163[0:12], 29[0:98], blk-165[0:183], 185[0:294], 186[0:577], 187[0:145], 188[0:219], 190[0:37], 189[0:38], 192[0:1]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
4 Application specific transformer variants
4.1 Auto-regressive language modelling

nth vectorised patch, en is the learned position embedding, and W is the patch embedding matrix. Arguably it would be more intuitive to append the position embedding to the patch embedding. However, if we use the concatenation approach and consider what happens after applying a linear transform,

V

Wpn en

= V11 V12 V21 V22

Wpn en

= V11Wpn + V12en V21Wpn + V22en

= W′pn + e′n

we recover the additive construction, which is one hint as to why the additive construction works.

20 Note that I’m overloading the notation here: previously superscripts denoted layers in the transformer, but here I’m using them to denote the number of items in the input sequence.

then 1. at test-time auto-regressive generation can use incremental updates to compute the new representation efficiently, 2. at training time we can make the N auto-regressive predictions for the whole sequence p(w1 = w)p(w2 = w|w1)p(w2 = w|w1,w2)...p(wN = w|w1:N−1) in a single forwards pass.

Unfortunately, the standard transformer introduced above does not have this property due to the form of the attention used. Every token attends to every other token, so if we add a new token to the sequence then the representation for every token changes throughout the transformer. However, if we mask the attention matrix so that it is upper-triangular An,n′ = 0 when n > n′ then the representation of each word only depends on the previous words.21 This then gives us the incremental property as none of the other operations in the transformer operate across the sequence.22

Adding a head. We’re now almost set to perform auto-regressive language modelling. We apply the masked transformer block M times to the input se-

quence of words. We then take the representation at token n − 1, that is x(nM−1) which captures causal information in the sequence at this point, and generate the probability of the next word through a softmax operation

exp(gw⊤x(nM−1)) W w=1 exp(gw⊤x(nM−1))

p(wn = w|w1:n−1) = p(wn = w|x(nM−1)) =

.
```


##### chunk-887bb324feee80553ae0f09d · part 1 · eligible

- Input ID: `embed-429c0081e16b6f9966dd5a607d549f36ecb7ab6fc1214c1136dd3b5dce5dce31`
- Source pages: 8
- Canonical block IDs: 188, 190, 189, 192, 193
- Source lineage IDs: 188, 190, 189, 192, 193
- Previous / next: `chunk-7093abcb0e54f52f539d64ff` / `chunk-3db37978b3bfde404b8c6f30`
- Related evidence: `chunk-3db37978b3bfde404b8c6f30` (next_chunk_id, proximity), `chunk-7093abcb0e54f52f539d64ff` (previous_chunk_id, proximity), `175` (section, explicit), `177` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 442 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 188[131:219], 190[0:37], 189[0:38], 192[0:1], 193[0:103]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
4 Application specific transformer variants
4.1 Auto-regressive language modelling

at this point, and generate the probability of the next word through a softmax operation

exp(gw⊤x(nM−1)) W w=1 exp(gw⊤x(nM−1))

p(wn = w|w1:n−1) = p(wn = w|x(nM−1)) =

.

Here W is the vocabulary size, the wth word is w and {gw}Ww=1 are softmax weights that will be learned.
```


#### list

##### 172 · part 1 · excluded

- Input ID: `embed-159fe2f25e4e84008917b7b823faa3b14ea995e3bfe5f7a1b89db95212f0190c`
- Source pages: 7
- Canonical block IDs: 172
- Source lineage IDs: 172
- Previous / next: `None` / `None`
- Related evidence: `blk-155` (child, explicit), `blk-165` (child, explicit), `175` (section, explicit), `177` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 28 · part 1 · excluded

- Input ID: `embed-3e81d12511c59af3a3cddad2e85416840678878be252d0f5dfba558408ee0bb3`
- Source pages: 7
- Canonical block IDs: 28
- Source lineage IDs: 28
- Previous / next: `None` / `None`
- Related evidence: `blk-162` (child, explicit), `blk-163` (child, explicit), `blk-155` (parent_id, explicit), `175` (section, explicit), `177` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### An Introduction to Transformers / 4 Application specific transformer variants / 4.2 Image classification

#### narrative

##### chunk-3db37978b3bfde404b8c6f30 · part 1 · eligible

- Input ID: `embed-0318865fa836925f8467ebbbbb49aa02866901372dfa727f18cc52ffc50a5d1c`
- Source pages: 8
- Canonical block IDs: 195, 196, 197, 198
- Source lineage IDs: 195, 196, 197, 198
- Previous / next: `chunk-887bb324feee80553ae0f09d` / `chunk-eb84606b1ce30c2aaa02cd2d`
- Related evidence: `chunk-eb84606b1ce30c2aaa02cd2d` (next_chunk_id, proximity), `chunk-887bb324feee80553ae0f09d` (previous_chunk_id, proximity), `175` (section, explicit), `194` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1128 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 195[0:317], 196[0:160], 197[0:157], 198[0:347]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
4 Application specific transformer variants
4.2 Image classification

For image classification the goal is to predict the label y given the input image which has been tokenised into the sequence X(0), that is p(y|X(0)). One way of computing this distribution would be to apply the standard transformer body M times to the tokenised image patches before aggregating the final layer of the

transformer, X(M), across the sequence e.g. by spatial pooling h = Nn=1 x(nM) in order to form a feature representation for the entire image. The representation

h could then be used to perform softmax classification. An alternative approach is found to perform better [Dosovitskiy et al., 2021]. Instead we introduce a

new fixed (learned) token at the start n = 0 of the input sequence x(0)0 . At the head we use the n = 0 vector, x(0M), to perform the softmax classification. This approach has the advantage that the transformer maintains and refines a global representation of the sequence at each layer m of the transformer that is appropriate for classification.
```


### An Introduction to Transformers / 4 Application specific transformer variants / 4.3 More complex uses

#### narrative

##### chunk-eb84606b1ce30c2aaa02cd2d · part 1 · eligible

- Input ID: `embed-9aa4ae64941f68a0ca7ec6e2f9b4fd722cdd8c730f176756396e67a8e1e241a4`
- Source pages: 8
- Canonical block IDs: 200
- Source lineage IDs: 200
- Previous / next: `chunk-3db37978b3bfde404b8c6f30` / `chunk-7e52e81592924a802eead5da`
- Related evidence: `chunk-7e52e81592924a802eead5da` (next_chunk_id, proximity), `chunk-3db37978b3bfde404b8c6f30` (previous_chunk_id, proximity), `175` (section, explicit), `199` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 426 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 200[0:288]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
4 Application specific transformer variants
4.3 More complex uses

The transformer block can also be used as part of more complicated systems e.g. in encoder-decoder architectures for sequence-to-sequence modelling for translation [Devlin et al., 2019, Vaswani et al., 2017] or in masked auto-encoders for self-supervised vision systems [He et al., 2021].
```


### An Introduction to Transformers / 5 Conclusion

#### narrative

##### chunk-7e52e81592924a802eead5da · part 1 · eligible

- Input ID: `embed-4435b2fb01e0f4e39e3338ad5ef750d635855f4eff49559df7ffcb98875320d5`
- Source pages: 8, 9
- Canonical block IDs: 202, 203, blk-185, blk-186, 205, 206
- Source lineage IDs: 202, 203, blk-185, blk-186, 205, 206
- Previous / next: `chunk-eb84606b1ce30c2aaa02cd2d` / `chunk-3bbd6ff4315cb3ccd76850a4`
- Related evidence: `chunk-3bbd6ff4315cb3ccd76850a4` (next_chunk_id, proximity), `184` (parent_id, explicit), `chunk-eb84606b1ce30c2aaa02cd2d` (previous_chunk_id, proximity), `201` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1402 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 202[0:152], 203[0:156], blk-185[0:130], blk-186[0:258], 205[0:342], 206[0:267]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
5 Conclusion

This concludes this basic introduction to transformers which aspired to be mathematically precise and to provide intuitions behind the design decisions.

We have not talked about loss functions or training in any detail, but this is because rather standard deep learning approaches are used for these. Briefly,

21 Notice that this masking operation also encodes position information since you can infer the order of the tokens from the mask.

22 This restriction to the attention will cause a loss of representational power. It’s an open question as to how significant this is and whether increasing the capacity of the model can mitigate it e.g. by using higher dimensional tokens, i.e. increasing D.

transformers are typically trained using the Adam optimiser. They are often slow to train compared to other architectures and typically get more unstable as training progresses. Gradient clipping, decaying learning rate schedules, and increasing batch sizes through training help to mitigate these instabilities, but often they still persist.

Acknowledgements. We thank Dr. Max Patacchiola, Sasha Shysheya, John Bronskill, Runa Eschenhagen and Jess Riedel for feedback on previous versions of this note. Richard E. Turner is supported by Microsoft, Google, Amazon, ARM, Improbable and EPSRC grant EP/T005386/1.
```


#### list

##### 184 · part 1 · excluded

- Input ID: `embed-78770770adf7891768a4c415e74a98fda8aa846846f39a9427d25324d827b867`
- Source pages: 8
- Canonical block IDs: 184
- Source lineage IDs: 184
- Previous / next: `None` / `None`
- Related evidence: `blk-185` (child, explicit), `blk-186` (child, explicit), `201` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

### An Introduction to Transformers / 5 Conclusion / References

#### narrative

##### chunk-3bbd6ff4315cb3ccd76850a4 · part 1 · eligible

- Input ID: `embed-dabf694435049b9a1dcbbb2b373557e82ff47d7387a6dd1a3c063b79dc8dd3bd`
- Source pages: 9
- Canonical block IDs: 208, 209, 210, 211, 212, 213, 214, 215
- Source lineage IDs: 208, 209, 210, 211, 212, 213, 214, 215
- Previous / next: `chunk-7e52e81592924a802eead5da` / `chunk-0f71bb64725f15fd6470f74c`
- Related evidence: `chunk-0f71bb64725f15fd6470f74c` (next_chunk_id, proximity), `chunk-7e52e81592924a802eead5da` (previous_chunk_id, proximity), `201` (section, explicit), `207` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2065 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 208[0:114], 209[0:169], 210[0:489], 211[0:466], 212[0:138], 213[0:105], 214[0:393], 215[0:73]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
5 Conclusion
References

Jimmy Lei Ba, Jamie Ryan Kiros, and Geoffrey E Hinton. Layer normalization. arXiv preprint arXiv:1607.06450, 2016.

Kaifeng Bi, Lingxi Xie, Hengheng Zhang, Xin Chen, Xiaotao Gu, and Qi Tian. Pangu-weather: A 3d high-resolution model for fast and accurate global weather forecast, 2022.

Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova. BERT: Pre-training of deep bidirectional transformers for language understanding. In Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long and Short Papers), pages 4171–4186, Minneapolis, Minnesota, June 2019. Association for Computational Linguistics. doi: 10.18653/v1/N19-1423. URL https://aclanthology.org/N19-1423.

Alexey Dosovitskiy, Lucas Beyer, Alexander Kolesnikov, Dirk Weissenborn, Xiaohua Zhai, Thomas Unterthiner, Mostafa Dehghani, Matthias Minderer, Georg Heigold, Sylvain Gelly, Jakob Uszkoreit, and Neil Houlsby. An image is worth 16x16 words: Transformers for image recognition at scale. In 9th International Conference on Learning Representations, ICLR 2021, Virtual Event, Austria, May 3-7, 2021. OpenReview.net, 2021. URL https: //openreview.net/forum?id=YicbFdNTTy.

Kaiming He, Xinlei Chen, Saining Xie, Yanghao Li, Piotr Dollár, and Ross Girshick. Masked autoencoders are scalable vision learners, 2021.

Mary Phuong and Marcus Hutter. Formal algorithms for transformers. arXiv preprint arXiv:2207.09238, 2022.

Sheng Shen, Zhewei Yao, Amir Gholami, Michael Mahoney, and Kurt Keutzer. PowerNorm: Rethinking batch normalization in transformers. In Hal Daumé III and Aarti Singh, editors, Proceedings of the 37th International Conference on Machine Learning, volume 119 of Proceedings of Machine Learning Research, pages 8741–8751. PMLR, 13–18 Jul 2020. URL https: //proceedings.mlr.press/v119/shen20e.html.

Christian Szegedy, Sergey Ioffe, Vincent Vanhoucke, and Alexander Alemi. 
```


##### chunk-0f71bb64725f15fd6470f74c · part 1 · eligible

- Input ID: `embed-52f9b92a8592d0f0ee6188dcdeda22483515ba91cef0769418d0aba38c6391a7`
- Source pages: 9, 10
- Canonical block IDs: 214, 215, 216, 218, 219, 220
- Source lineage IDs: 214, 215, 216, 218, 219, 220
- Previous / next: `chunk-3bbd6ff4315cb3ccd76850a4` / `None`
- Related evidence: `chunk-3bbd6ff4315cb3ccd76850a4` (previous_chunk_id, proximity), `201` (section, explicit), `207` (section, explicit), `63` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1742 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 214[282:393], 215[0:238], 216[0:203], 218[0:253], 219[0:371], 220[0:449]

```text
arXiv:2304.10557v6 [cs.LG] 20 Jan 2026
An Introduction to Transformers
5 Conclusion
References

Learning Research, pages 8741–8751. PMLR, 13–18 Jul 2020. URL https: //proceedings.mlr.press/v119/shen20e.html.

Christian Szegedy, Sergey Ioffe, Vincent Vanhoucke, and Alexander Alemi. Inception-v4, inception-resnet and the impact of residual connections on learning. In Proceedings of the AAAI conference on artificial intelligence, volume 31, 2017.

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N Gomez, Lukasz Kaiser, and Illia Polosukhin. Attention is all you need. In I. Guyon, U. Von Luxburg, S. Bengio, H. Wallach,

R. Fergus, S. Vishwanathan, and R. Garnett, editors, Advances in Neural Information Processing Systems, volume 30. Curran Associates, Inc., 2017. URL https://proceedings.neurips.cc/paper_files/paper/ 2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf.

K. Wu, H. Peng, M. Chen, J. Fu, and H. Chao. Rethinking and improving relative position encoding for vision transformer. In 2021 IEEE/CVF International Conference on Computer Vision (ICCV), pages 10013–10021, Los Alamitos, CA, USA, oct 2021. IEEE Computer Society. doi: 10.1109/ ICCV48922.2021.00988. URL https://doi.ieeecomputersociety.org/ 10.1109/ICCV48922.2021.00988.

Ruibin Xiong, Yunchang Yang, Di He, Kai Zheng, Shuxin Zheng, Chen Xing, Huishuai Zhang, Yanyan Lan, Liwei Wang, and Tieyan Liu. On layer normalization in the transformer architecture. In Hal Daumé III and Aarti Singh, editors, Proceedings of the 37th International Conference on Machine Learning, volume 119 of Proceedings of Machine Learning Research, pages 10524– 10533. PMLR, 13–18 Jul 2020. URL https://proceedings.mlr.press/ v119/xiong20b.html.
```


