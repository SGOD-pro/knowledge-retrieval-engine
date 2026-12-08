# Chunk review for 2412.20875v1.pdf

Selected title: ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Artifact: frozen holdout; compressed hash verified. Canonical status: PARTIAL.

Flags are heuristics unless a human spot check confirms the defect. The exact payload and terminal newline are available in embedding_inputs.json.

## Semantic spot checks

- **Title and hierarchy.** The title matches page 1 after accounting for small caps and line wrapping. Appendix and Model Specs headings on page 14 are flattened into tiny chunk chunk-b57e788b5f7f05a8bcfc960c under the document title.
- **Table and figure spot checks.** Page 6 Table 1 retains the DeiT-Tiny A-MoD values 0.71, 69.76, 0.92 and 71.8 with the model row span. Page 2 Figure 2 has caption block 162, positioned routing labels, and asset locators. The page 3 Fig. 2 reference resolves correctly. The grouped figure repeats asset locator strings from canonical fragments.
- **Source limitation.** The frozen holdout contains three source-inspected visual transcriptions. It keeps unresolved figures out of eligible inputs. Some accepted figure records lack a caption binding. Chunk chunk-7865061d40d8d60ce8ed3cfb begins mid-sentence in the abstract.

## Automated summary

Eligible: 46. Excluded: 185. Maximum input: 3282 UTF-8 bytes. Narrative overlap: 6.74%.

- figure_has_no_canonical_caption: 3
- less_than_100_new_narrative_bytes: 1
- source_paragraph_ends_without_sentence_punctuation: 5
- starts_inside_sentence_boundary_candidate: 16
- tiny_body_under_120_bytes: 1

## Section and evidence review

### ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

#### narrative

##### chunk-07e13c98095f2dd498ec64e3 · part 1 · eligible

- Input ID: `embed-ed01d104306ccdccf4482cdee7a87098197b698d2199da0629fe9edb1996850b`
- Source pages: 1
- Canonical block IDs: 94, 95, 96, 97
- Source lineage IDs: 94, 95, 96, 97
- Previous / next: `None` / `chunk-7865061d40d8d60ce8ed3cfb`
- Related evidence: `chunk-7865061d40d8d60ce8ed3cfb` (next_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1862 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 94[0:394], 95[0:8], 96[0:1380], 97[0:14]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Advait Gadhikar1, 2 , Souptik Majumdar1, 3 , Niclas Popp1 Piyapat Saranrittichai1, Martin Rapp1, Lukas Schott1, 1Bosch Center for Artificial Intelligence, Renningen, Germany 2CISPA Helmholtz Center for Information Security, Saarbr¨ucken, Germany 3University of Stuttgart, Stuttgart, Germany 3University of T¨ubingen, T¨ubingen, Germany {advait.gadhikar@cispa.de, st184540@stud.uni-stuttgart.de}

ABSTRACT

Advancements in deep learning are driven by training models with increasingly larger numbers of parameters, which in turn heightens the computational demands. To address this issue, Mixture-of-Depths (MoD) models have been proposed to dynamically assign computations only to the most relevant parts of the inputs, thereby enabling the deployment of large-parameter models with high efficiency during inference and training. These MoD models utilize a routing mechanism to determine which tokens should be processed by a layer, or skipped. However, conventional MoD models employ additional network layers specifically for the routing which are difficult to train, and add complexity and deployment overhead to the model. In this paper, we introduce a novel attention-based routing mechanism A-MoD that leverages the existing attention map of the preceding layer for routing decisions within the current layer. Compared to standard routing, A-MoD allows for more efficient training as it introduces no additional trainable parameters and can be easily adapted from pre-trained transformer models. Furthermore, it can increase the performance of the MoD model. For instance, we observe up to 2% higher accuracy on ImageNet compared to standard routing and isoFLOP ViT baselines. Furthermore, A-MoD improves the MoD training convergence, leading to up to 2× faster transfer learning.

1 INTRODUCTION
```


##### chunk-7865061d40d8d60ce8ed3cfb · part 1 · eligible

- Input ID: `embed-6604dad5d71ca0d0908f7068faf0f6163a04a8d0704e31cedb7225e81251d25f`
- Source pages: 1
- Canonical block IDs: 96, 97, 98, 99, 100, 101
- Source lineage IDs: 96, 97, 98, 99, 100, 101
- Previous / next: `chunk-07e13c98095f2dd498ec64e3` / `chunk-408f33aa7e8233e3aa6454c5`
- Related evidence: `chunk-408f33aa7e8233e3aa6454c5` (next_chunk_id, proximity), `chunk-07e13c98095f2dd498ec64e3` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1876 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate, source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 96[1209:1380], 97[0:14], 98[0:551], 99[0:455], 100[0:337], 101[0:279]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

on ImageNet compared to standard routing and isoFLOP ViT baselines. Furthermore, A-MoD improves the MoD training convergence, leading to up to 2× faster transfer learning.

1 INTRODUCTION

Increasing the model size has enabled transformer-based deep learning models to achieve state-ofthe-art performance across various domains, including computer vision (Dosovitskiy et al., 2021) and natural language processing (Hoffmann et al., 2022; Kaplan et al., 2020) – even unlocking emergent capabilities (Wei et al., 2022). However, the computational costs of these large models present significant challenges (Thompson et al., 2020). Therefore, reaching a Pareto-optimal model to maximize both efficiency and performance is crucial (see Fig. 1).

Jacobs et al. (1991) originally introduced conditional computation via mixture of experts, laying the foundations to increase model sizes while maintaining FLOPs, by dynamically activating only a subset of the model parameters, termed experts, conditioned on the input. This principle allowed scaling towards outrageously large networks (Shazeer et al., 2016) and is leveraged at the forefront of current Large Language Models (LLMs) (Jiang et al., 2024).

Compared to standard deep learning models Dosovitskiy et al. (2021); Wang et al. (2024); He et al. (2016), dynamic models have received less research attention and are often not yet competitive on the Pareto front of performance and runtime on standard GPU architectures. Here, we focus on further advancing the field of dynamic compute.

Recently, Raposo et al. (2024) introduced Mixture-of-Depths (MoD) as a variant of mixture of experts. In MoD models, the computational costs are dynamically reduced by processing only a subset of tokens in a layer while the remaining tokens skip the layer (see Fig. 2a). Compared
```


##### chunk-408f33aa7e8233e3aa6454c5 · part 1 · eligible

- Input ID: `embed-ca755c54f6b377b69cf07e9881547447e0bb16c962fc715985665692acfafc72`
- Source pages: 2, 3
- Canonical block IDs: 163, 164, 165, 166
- Source lineage IDs: 163, 164, 165, 166
- Previous / next: `chunk-7865061d40d8d60ce8ed3cfb` / `chunk-549a28e4512a2a64f68934d1`
- Related evidence: `chunk-549a28e4512a2a64f68934d1` (next_chunk_id, proximity), `chunk-7865061d40d8d60ce8ed3cfb` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2097 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 163[0:347], 164[0:463], 165[0:393], 166[0:832]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

to baselines with equivalent FLOPs, MoDs can perform favorably on language tasks. A crucial component of MoD is its router, which receives tokens as inputs and, given a user-defined capacity, determines which tokens should enter or skip a layer. The router usually consists of a linear layer that is jointly trained along with the model (Fig. 2b).

The routing mechanisms heavily influence the model performance for several reasons. First, routing introduces noise into the training process, as the routing is a discrete decision and is often performed at multiple layers and per token. Second, routers depend on additional layers, and hence, need to be trained from scratch when adapting a vanilla pretrained model to an MoD model. Lastly, the router adds a small computational overhead to the sparsified model.

Hence, in this paper, we ask and address the question: Can we improve the routing mechanism in MoD models based on information that is already available within the model, instead of using additional trainable parameters within the router? We find the answer to our question in the attention mechanism of commonly used transformer architectures (Vaswani et al., 2017; Dosovitskiy et al., 2021).

We assume that the attention maps can be used to estimate the importance of a token, by averaging its interaction with other tokens. Based on that, we propose to aggregate the information in the attention maps and use it as an importance measure for token routing in MoD. We call our method attention routing for MoD: A-MoD (Fig. 2c). We find that A-MoD can outperform standard routing in MoD networks across a range of model sizes and tasks consistently (as shown in Fig. 1). Not only is our A-MoD parameter-free, but it can also be applied to adapt off-the-shelf pretrained transformer models to MoDs with almost no additional training. We further validate our method empirically and show that routing scores computed by A-MoD are better correlated with token importance estimates compared to routing scores from standard routers.
```


##### chunk-549a28e4512a2a64f68934d1 · part 1 · eligible

- Input ID: `embed-4ca2fd229f8807175eb68ff6fe23161aa324a21ac03dab89d5af6fda258d0334`
- Source pages: 3
- Canonical block IDs: 166, 170, blk-60, blk-61, blk-62, blk-63, blk-65, 173, blk-68, blk-69, 175
- Source lineage IDs: 166, 170, blk-60, blk-61, blk-62, blk-63, blk-65, 173, blk-68, blk-69, 175
- Previous / next: `chunk-408f33aa7e8233e3aa6454c5` / `chunk-0faca175c5ff0e046bd45066`
- Related evidence: `chunk-0faca175c5ff0e046bd45066` (next_chunk_id, proximity), `171` (parent_id, explicit), `172` (parent_id, explicit), `174` (parent_id, explicit), `chunk-408f33aa7e8233e3aa6454c5` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2071 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 166[642:832], 170[0:123], blk-60[0:188], blk-61[0:119], blk-62[0:255], blk-63[0:178], blk-65[0:14], 173[0:188], blk-68[0:391], blk-69[0:195], 175[0:146]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

further validate our method empirically and show that routing scores computed by A-MoD are better correlated with token importance estimates compared to routing scores from standard routers.

This paper presents a significant advancement in the application of MoD to the visual domain.Our primary contributions are:

• We find that MoD is not only viable but also advantageous for visual tasks, providing empirical evidence that it can outperform traditional models in terms of both FLOPs and performance.

• We introduce A-MoD, a parameter-free routing method for MoDs based on the attention maps to compute token importance.

• We demonstrate that A-MoD outperforms a standard router across a range of datasets for MoDs on finetuning and transfer learning. In the case of transfer learning, A-MoD exhibits faster convergence of MoD models transferred from a dense pretrained model.

• Compared to standard MoD, A-MoD consistently selects important tokens, and routing decisions correlate with leave-one-out token importance that is estimated by removing tokens.

2 RELATED WORK

Attention Maps The attention mechanism (Bahdanau, 2014) enables models to learn long-range dependencies within sequences with a constant number of operations. Transformers (Vaswani et al.,

2017) leverage the attention mechanism in the language domain and have become a de facto standard model. Dosovitskiy et al. (2021) further adapted transformers to the vision domain by treating image patches as tokens, introducing the vision transformer (ViT). For images, attention maps have been shown to focus on key areas such as objects in the image (Carion et al., 2020a; Jetley et al.,

2018). In this paper, we utilize this property for effective routing of tokens within neural networks. Furthermore, we use the Data-efficient image Transformers DeiT-T and DeiT-S (Touvron et al.,

2021) instead of vanilla ViT-T and ViT-S models, as small ViTs do not generalize well when trained on smaller datasets (Dosovitskiy et al., 2021).
```


##### chunk-0faca175c5ff0e046bd45066 · part 1 · eligible

- Input ID: `embed-f3f06e966f9898778ed0ce42aa4b0aa13867428842f19c28908b3e1153957a59`
- Source pages: 3
- Canonical block IDs: blk-69, 175, 176, 177
- Source lineage IDs: blk-69, 175, 176, 177
- Previous / next: `chunk-549a28e4512a2a64f68934d1` / `chunk-9b6ae2c0820bdab59cfa1284`
- Related evidence: `figure-162` (explicit_reference, explicit), `chunk-9b6ae2c0820bdab59cfa1284` (next_chunk_id, proximity), `174` (parent_id, explicit), `chunk-549a28e4512a2a64f68934d1` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2039 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-69[161:195], 175[0:146], 176[0:1374], 177[0:423]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

DeiT-T and DeiT-S (Touvron et al.,

2021) instead of vanilla ViT-T and ViT-S models, as small ViTs do not generalize well when trained on smaller datasets (Dosovitskiy et al., 2021).

Mixture of Experts and Mixture-of-Depths Since their introduction over three decades ago (Jacobs et al., 1991; Jordan & Jacobs, 1993), Mixture of Experts (MoE) have been applied to various model types. Shazeer et al. (2016) introduced MoEs to scale transformer architectures (Ludziejewski et al., 2024). Subsequently, MoEs have achieved extensive empirical success across vision and language tasks (Puigcerver et al., 2024; Jain et al., 2024; Fedus et al., 2022a; Riquelme et al., 2021). One of the main challenges when training MoE networks is training instability (Zoph et al., 2022; Fedus et al., 2022b). Raposo et al. (2024) recently introduced the Mixture-of-Depths (MoD) architecture, where each transformer block processes only a subset of tokens, achieving a favorable compute-performance trade-off compared to large transformer models. Liang et al. (2022) also induce sparsity by fusing tokens together without entirely skipping tokens. In their current form, both MoEs and MoDs use dedicated routing networks that decide which components of the overall network process which tokens. The difference between MoEs and MoDs is that an MoE model comprises several distinct experts that independently process the tokens. In contrast, an MoD model only chooses between two experts per layer one of which is the layer itself and the other an identity function, see Fig. 2.

Routing Methods Routing mechanisms are required for most conditional computation blocks (Cai et al., 2024). In MoE models for transformers, the purpose of the router is to match tokens to experts such that performance is maximized. In case of models with a single expert such as Switch Transformers (Fedus et al., 2022b) or MoD, routers decide whether a token will benefit from processing by the expert or will be skipped. 
```


##### chunk-9b6ae2c0820bdab59cfa1284 · part 1 · eligible

- Input ID: `embed-e1e4e9f28f67d0c580ed8710009fd2e003c6fed2a024cf139da758cdfc3622c5`
- Source pages: 3, 4
- Canonical block IDs: 177, 180, 181, blk-76, 183, blk-79, 80, 81
- Source lineage IDs: 177, 180, 181, blk-76, 183, blk-79, 80, 81
- Previous / next: `chunk-0faca175c5ff0e046bd45066` / `chunk-8988447226fdcda65453fdbd`
- Related evidence: `chunk-8988447226fdcda65453fdbd` (next_chunk_id, proximity), `182` (parent_id, explicit), `184` (parent_id, explicit), `blk-79` (parent_id, explicit), `chunk-0faca175c5ff0e046bd45066` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1955 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 177[232:891], 180[0:312], 181[0:257], blk-76[0:8], 183[0:176], blk-79[0:21], 80[0:428], 81[0:22]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

In case of models with a single expert such as Switch Transformers (Fedus et al., 2022b) or MoD, routers decide whether a token will benefit from processing by the expert or will be skipped. Various methods (Liu et al., 2024) have been proposed such as learned routers (Shazeer et al., 2016) with token choice or expert choice routing (Zhou et al., 2022), solving a linear program to match tokens to experts (Lewis et al., 2021), hashing inputs to match experts (Roller et al., 2021) or using reinforcement learning to make routing decisions (Clark et al., 2022; Bengio et al., 2015; 2013). Explicitly learning the routers is the current state-of-the-art that

outperforms other methods in most cases (Dikkala et al., 2023). However, this approach mainly proves effective with a larger number of routing parameters and is prone to training instabilities (Ramachandran & Le, 2019). Thus, training routers that consistently lead to strong performance remains an open problem.

Our work focuses on improving the MoD architecture. We propose a novel routing mechanism, based on attention maps, thereby eliminating the need for a standard router. The tokens are routed in a parameter-free manner without any extra computational overhead.

3 METHOD

In this section, we explain the Mixture-of-Depths (MoD) architecture and introduce our attentionbased MoD routing algorithm, A-MoD, that can be employed to improve its routing.

3.1 MIXTURE-OF-DEPTHS

Our work focuses on Vision Transformers (Dosovitskiy et al., 2021; Touvron et al., 2021). Here, given an input in terms of tokens X, the output predictions are calculated by a model f(X;Θ) consisting of L Transformer blocks parameterized by a set of learnable weights Θ. Each transformer block includes a Multi-Head Self-Attention (MHSA) with H heads, followed by a two-layers fullyconnected network with GeLU activations (MLP).

In MoD, Raposo et al. 
```


##### chunk-8988447226fdcda65453fdbd · part 1 · eligible

- Input ID: `embed-f9f34eb88df9c7e0faa186f4bc8e4bc8d8886e9863f40ef7083884d6d695061a`
- Source pages: 4
- Canonical block IDs: 80, 81, 82, blk-83, 83, 84, 85, 86, 87, 88, 89
- Source lineage IDs: 80, 81, 82, blk-83, 83, 84, 85, 86, 87, 88, 89
- Previous / next: `chunk-9b6ae2c0820bdab59cfa1284` / `chunk-93525b6f7e4b36044461d626`
- Related evidence: `chunk-93525b6f7e4b36044461d626` (next_chunk_id, proximity), `184` (parent_id, explicit), `blk-79` (parent_id, explicit), `blk-83` (parent_id, explicit), `chunk-9b6ae2c0820bdab59cfa1284` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2065 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 80[268:428], 81[0:409], 82[0:373], blk-83[0:20], 83[0:561], 84[0:21], 85[0:166], 86[0:5], 87[0:45], 88[0:3], 89[0:188]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Θ. Each transformer block includes a Multi-Head Self-Attention (MHSA) with H heads, followed by a two-layers fullyconnected network with GeLU activations (MLP).

In MoD, Raposo et al. (2024) introduce a variation of transformer-based architectures with the assumption that individual tokens require varying amounts of compute within a model. In particular, MoD layers only process a subset of selected important tokens, while the remaining tokens skip the layer. Empirically, this procedure can improve the performance over a vanilla ViT with a comparable compute budget.

Whether or not tokens skip a layer is determined by token importance scores estimated by a routing algorithm. Conventionally, standard routing computes these importance scores with additional layers (see Section 3.2). In contrast, our A-MoD computes the scores directly from the attention maps of previous layers without the need of additional parameters (see Section 3.3).

3.2 STANDARD ROUTING

Considering a single MoD layer, the standard approach to compute the importance scores of input tokens requires an additional router network, as shown in Figure 2b. Typically, a router is a linear layer that projects a token vector to a scalar representing its importance score (as introduced by Raposo et al. (2024)). Formally, we consider the l-th transformer layer fl(Xl−1;θl) parameterized by a set of parameters θl with an input Xl−1 = xl1−1;xl2−1;...;xlN−1 ∈ RN×d representing a token sequence of length N. Now, we can estimate token importance scores as:

ri = (Xl−1Wrl )i, (1)

where Wrl ∈ Rd×1 is the parameter of the additional linear routing network. These tokens will be skipped or processed based on their scores as per the equation below:

xli =

rifl Xl−1 i + xli−1 if ri ≥ Pβ(Rl) xil−1 else

(2)

Here, Pβ(Rl) denotes the β-th percentile of all token importance scores Rl. β can be defined in terms of the capacity C as β := 1 − NC , where C ∈ (0,1) is the capacity for the MoD layer. 
```


##### chunk-93525b6f7e4b36044461d626 · part 1 · eligible

- Input ID: `embed-92b2423c892cf237e6f500ae92202eeccf8b7bb5dd0ce2b70fdf3d35b84ca793`
- Source pages: 4, 5
- Canonical block IDs: 89, blk-91, 185, 188, 189, 190, 192, 194, 195, 196, 197, 201, 203, 199, 205, 198, 204, 202, 206, 208, 207, 209, 210
- Source lineage IDs: 89, blk-91, 185, 188, 189, 190, 192, 194, 195, 196, 197, 201, 203, 199, 205, 198, 204, 202, 206, 208, 207, 209, 210
- Previous / next: `chunk-8988447226fdcda65453fdbd` / `chunk-de7ad9a5bb7c8430c71526e9`
- Related evidence: `chunk-de7ad9a5bb7c8430c71526e9` (next_chunk_id, proximity), `184` (parent_id, explicit), `blk-83` (parent_id, explicit), `chunk-8988447226fdcda65453fdbd` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2007 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 89[6:373], blk-91[0:21], 185[0:195], 188[0:209], 189[0:15], 190[0:15], 192[0:1], 194[0:1], 195[0:5], 196[0:160], 197[0:429], 201[0:1], 203[0:1], 199[0:4], 205[0:13], 198[0:4], 204[0:3], 202[0:3], 206[0:95], 208[0:43], 207[0:5], 209[0:3], 210[0:266]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Pβ(Rl) denotes the β-th percentile of all token importance scores Rl. β can be defined in terms of the capacity C as β := 1 − NC , where C ∈ (0,1) is the capacity for the MoD layer. To learn the token importance scores during backpropagation, the output of the transformer layer is multiplied by the importance scores ri, such that it can receive a non-zero gradient.

3.3 ATTENTION ROUTING

In contrast to standard routing, we propose A-MoD, a method to compute routing scores based on attention without additional trainable parameters. A-MoD leverages the attention map of the previous

layer to determine the routing scores for the current MoD layer, as shown in Figure 2c. The attention map Alh−1 ∈ RN×N of the h-th head from the previous layer can be computed as follows Vaswani et al. (2017):

Alh−1 = softmax

(Qlh−1)(Khl−1)T

√

d

, (3)

where Qlh−1 ∈ RN×d and Khl−1 ∈ RN×d are query and key matrices computed from the previous layer respectively, and d is the embedding dimension of query and key.

Following Equation 3, each element alh,ji−1 of Alh−1 indicates how much information from the i-th token is considered when computing the j-th output. Aggregating alh,ji−1 across all rows yields a measure for the relevance of the i-th token with respect to all other tokens. Therefore, in A-MoD, we propose to compute a token importance score by averaging the corresponding attention values across all rows and attention heads as:

H

N

1 HN

alh,ji−1. (4)

ri =

j=1

h=1

Based on the score computation above, the output from the l-th layer can then be calculated as:

fl Xl−1 i + xli−1 if ri ≥ Pβ(Rl) xli−1 else

xli =

(5)

We note that, for A-MoD, we do not multiply the token scores ri by the output, as the attention maps are already learnable in the previous layer. This preserves the original token output, promoting faster training when adapting from a vanilla pretrained checkpoint. 
```


##### chunk-de7ad9a5bb7c8430c71526e9 · part 1 · eligible

- Input ID: `embed-fe4f8bedf110c38eb63d48c9c14ded0c0a19b9546a9a4fe221a5c0863e36c1c7`
- Source pages: 5
- Canonical block IDs: 210, blk-114, blk-116, 213, 214, 215
- Source lineage IDs: 210, blk-114, blk-116, 213, 214, 215
- Previous / next: `chunk-93525b6f7e4b36044461d626` / `chunk-3b0b74241017bb99b0871ae7`
- Related evidence: `chunk-3b0b74241017bb99b0871ae7` (next_chunk_id, proximity), `211` (parent_id, explicit), `212` (parent_id, explicit), `chunk-93525b6f7e4b36044461d626` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2102 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 210[79:720], blk-114[0:13], blk-116[0:31], 213[0:504], 214[0:736], 215[0:111]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

as the attention maps are already learnable in the previous layer. This preserves the original token output, promoting faster training when adapting from a vanilla pretrained checkpoint. We also tried a variation with multiplying ri, but this did not lead to performance improvements and, therefore, was removed in the favor of simplicity. For standard routing in Equation 2, this multiplication term is required to properly calculate the gradient of the router parameters. In contrast, A-MoD removes the parameters of the router and thereby enables easier post-hoc adaptation of MoDs and eliminates training instabilities of routing scores.

4 EXPERIMENTS

4.1 TRAINING SETUP AND OVERVIEW

In our experiments, we systematically evaluate A-MoD and empirically demonstrate its benefits over standard routing for MoDs. We perform evaluations across a range of model architectures and multiple image classification tasks. In each experiment, we train a MoD, adapted from a vanilla pretrained transformer model. We conduct experiments on both finetuning the adapted MoD model on the same dataset used for training the vanilla pretrained transformer model and transfer learning on different datasets.

Training setup We evaluate A-MoD across four vision transformer architectures of varying sizes: DeiT-Tiny, DeiT-Small (Touvron et al., 2021), ViT-Base and ViT-Large (Dosovitskiy et al., 2021). Each MoD architecture is adapted from a vanilla pretrained checkpoint on ImageNet-1k (Russakovsky et al., 2015). Starting from this checkpoint, we train the MoD models with 50% and 12.5% capacity as described in Eq. (5), i.e., 50% and 12.5% tokens are processed in each MoD layer, respectively. Following Raposo et al. (2024), we alternate between MoD layers and dense layers in our MoD architecture i.e. every second layer is an MoD layer. We also analyze the effect of placing MoD layers only in the later layers of the model in Section 4.5.

Finetuning We finetune the MoD models on ImageNet-1k. For each case, we compare our A-MoD to standard routing. 
```


##### chunk-3b0b74241017bb99b0871ae7 · part 1 · eligible

- Input ID: `embed-3391fb8ff4d7bf95caca4ad55bbeaf3e2fcbda6a3fed20b0186b630a56483cb1`
- Source pages: 5
- Canonical block IDs: 214, 215
- Source lineage IDs: 214, 215
- Previous / next: `chunk-de7ad9a5bb7c8430c71526e9` / `chunk-434c512561d02a3fc43fcb71`
- Related evidence: `chunk-434c512561d02a3fc43fcb71` (next_chunk_id, proximity), `chunk-de7ad9a5bb7c8430c71526e9` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 608 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate, source_paragraph_ends_without_sentence_punctuation
- Canonical spans: 214[661:736], 215[0:475]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

of placing MoD layers only in the later layers of the model in Section 4.5.

Finetuning We finetune the MoD models on ImageNet-1k. For each case, we compare our A-MoD to standard routing. We also compare both MoD variants to an isoFLOP vanilla vision transformer. This isoFLOP model is obtained by appropriately reducing the number of layers of the original model to match the number of FLOPs of its MoD counterpart. Only reducing the layers still allows the isoFLOP model to benefit from the weights of the pretrained checkpoint. Each model is trained
```


##### chunk-434c512561d02a3fc43fcb71 · part 1 · eligible

- Input ID: `embed-6b5eb05dd08abb7d2e6ce65b364b37fa9187a5d486f7f1923bffff22dd2912da`
- Source pages: 6
- Canonical block IDs: 235, 236, 237, blk-135, 239, 240
- Source lineage IDs: 235, 236, 237, blk-135, 239, 240
- Previous / next: `chunk-3b0b74241017bb99b0871ae7` / `chunk-7ded96ee3107aa7bc8204eef`
- Related evidence: `table-229` (explicit_reference, explicit), `chunk-7ded96ee3107aa7bc8204eef` (next_chunk_id, proximity), `238` (parent_id, explicit), `chunk-3b0b74241017bb99b0871ae7` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2094 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 235[0:294], 236[0:375], 237[0:851], blk-135[0:45], 239[0:409], 240[0:52]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

with the AdamW optimizer (Loshchilov & Hutter, 2017) for 100 epochs using a batch size of 128 and a learning rate of 1e − 5 with a linear warmup followed by cosine annealing. We identify this learning rate schedule after performing a sweep as shown in Figs. 12(a), 12(b) and 13 in the Appendix.

Transfer learning To further investigate the benefits of A-MoD, we perform transfer learning for image classification on the smaller Stanford Cars (Krause et al., 2013), Oxford Pets (Parkhi et al., 2012) and Flowers102 (Nilsback & Zisserman, 2008) datasets. Here, each model is trained with SGD for 200 epochs, a batch size of 64 and learning rate 0.01 with cosine annealing.

Token importance Finally, we conduct a comparison between the routing scores computed by standard routing and A-MoD, with a reference score that measures the importance of each token. This analysis enables us to further distinguish the benefits of A-MoD. We use a leave-one-out method (Hastie et al., 2009) to estimate the token importance. In particular, we measure the change in the loss of the model if a certain token is removed at an MoD layer. This allows us to assign a reference importance score to each token in each MoD layer, for every input image. We then correlate this with the our routing weights for each MoD layer and token, both, for our attention-based routing and standard routing. Overall, not only does A-MoD choose visually relevant tokens, but the routing scores also correlate strongly with the leave-one-out token importance.

4.2 A-MoD IMPROVES PERFORMANCE FOR FINETUNING

For finetining, we train each MoD model on ImageNet. Across all our considered vision transformer models (ranging from 5M to 300M parameters), A-MoD mostly outperforms standard routing. Results for MoDs with 50% and 12.5% capacity are presented in Table 1. Through the training curves presented In Fig. 3 for 50% capacity and Fig. 9 for 12.5% capacity in the Appendix we highlight that A-MoD converges faster.

For the DeiT-Tiny model with 50% capacity (see Fig. 
```


##### chunk-7ded96ee3107aa7bc8204eef · part 1 · eligible

- Input ID: `embed-19dca7ec520b6453c6d9f6d0aa9df8acf775da407b409c388b07bff31cda0c7d`
- Source pages: 6
- Canonical block IDs: 239, 240, blk-139, blk-140
- Source lineage IDs: 239, 240, blk-139, blk-140
- Previous / next: `chunk-434c512561d02a3fc43fcb71` / `chunk-110670a432a32d578c712976`
- Related evidence: `table-229` (explicit_reference, explicit), `chunk-110670a432a32d578c712976` (next_chunk_id, proximity), `241` (parent_id, explicit), `chunk-434c512561d02a3fc43fcb71` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 982 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 239[278:409], 240[0:379], blk-139[0:95], blk-140[0:315]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

curves presented In Fig. 3 for 50% capacity and Fig. 9 for 12.5% capacity in the Appendix we highlight that A-MoD converges faster.

For the DeiT-Tiny model with 50% capacity (see Fig. 3(a)), A-MoD outperforms MoD by more than 2% and by 1% on the other larger models. Similarly, for 12.5% capacity, A-MoD outperforms standard routing on both DeiT-Tiny and Small and is on par for the larger variants. While A-MoD is marginally worse for the ViT-Base model for 12.5% capacity, it requires fewer epochs to converge

as shown in the convergence plots in Fig. 9(c) (in the Appendix) and already achieves this peak

at the 20-th epoch. Overall, Table 1 along with the training curves in Fig. 3 confirm that A-MoD can outperform MoDs with standard routing as well as isoFLOP baselines. Specifically, A-MoD has larger performance improvements for the smaller DeiT-Tiny and DeiT-Small and enables faster convergence across all models.
```


##### chunk-110670a432a32d578c712976 · part 1 · eligible

- Input ID: `embed-c2e2c402156312f2561c1d23d9903393c2bf57f0120aa97c008d7a876e41af84`
- Source pages: 7
- Canonical block IDs: 250, 251, 252
- Source lineage IDs: 250, 251, 252
- Previous / next: `chunk-7ded96ee3107aa7bc8204eef` / `chunk-c7752f973fd66ef73e315883`
- Related evidence: `table-523` (explicit_reference, explicit), `chunk-c7752f973fd66ef73e315883` (next_chunk_id, proximity), `chunk-7ded96ee3107aa7bc8204eef` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2026 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 250[0:1273], 251[0:488], 252[0:205]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Adapting from pretrained checkpoints As described in Eq. (5), A-MoD can compute routing scores solely based on the attention maps and it does not multiply the output of each MoD block with the routing score, thus mostly conserving the token output. Both properties allow A-MoD finetuned from a pretrained checkpoint with attention routing to converge with minimal training. Fig. 3 illustrates that A-MoD enables much faster convergence, greatly reducing the required training time compared to standard routing. In some cases, A-MoD can achieve reasonable accuracy without any training. This is exemplified in Fig. 3(c), where A-MoD achieves 78% accuracy without any training. All accuracies of MoDs adapted from a pretrained checkpoint without training are reported in Table 3 in the Appendix and highlight that A-MoD always starts from a higher accuracy than standard routing. This is possible as the model estimates the least important tokens using the already learned attention maps, such that final accuracy is minimally affected as further substantiated in Section 4.4. In contrast, standard routing multiplies layer outputs by the routing scores and needs to learn routing from scratch, as it is based on additional layers. These factors result in slower convergence.

Multiplying routing scores to output in A-MoD In Fig. 11 in the Appendix, we compare A-MoD with a modification that multiplies the output of the MoD block with the attention routing score to verify if A-MoD benefits from an additional learned gradient like standard routing, i.e., using Eq. (2) instead of Eq. (5). However, multiplying the routing scores to the output for A-MoD, instead, worsens accuracy of the adapted MoD model without any training and slightly slows down convergence.

Learning rate stability analysis To investigate the stability of our training with respect to the learning rate for A-MoD and MoD, we perform a sweep over various learning rates and track the performance. 
```


##### chunk-c7752f973fd66ef73e315883 · part 1 · eligible

- Input ID: `embed-d502d9f5423f12613c87531641f06b6f1e723bb963f59b2fb5fdb350ddfc0653`
- Source pages: 7
- Canonical block IDs: 252, blk-152, 254, blk-155, 256
- Source lineage IDs: 252, blk-152, 254, blk-155, 256
- Previous / next: `chunk-110670a432a32d578c712976` / `chunk-8b109e32594559b2e7795287`
- Related evidence: `chunk-8b109e32594559b2e7795287` (next_chunk_id, proximity), `253` (parent_id, explicit), `255` (parent_id, explicit), `chunk-110670a432a32d578c712976` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1825 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 252[14:295], blk-152[0:54], 254[0:191], blk-155[0:297], 256[0:935]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

stability analysis To investigate the stability of our training with respect to the learning rate for A-MoD and MoD, we perform a sweep over various learning rates and track the performance. We find that for all tested individual learning rates, A-MoD outperforms MoD, see Fig. 13.

4.3 FASTER CONVERGENCE WITH A-MoD ON TRANSFER LEARNING

We now investigate A-MoD for transfer learning tasks from ImageNet-1k to three smaller image classification datasets: OxfordIIT-Pets, Stanford Cars and Flower102. These tasks pose a challenge

as the pretrained model must adapt to a MoD architecture with reduced capacity while training on limited data. Fig. 4 reports the accuracy curves for A-MoD in comparison with MoD on Flower102 datasets. Results for Stanford Cars and OxfordIIIT-Pets datasets are provided in Fig. 10 in the Appendix.

Across all datasets and model architectures, we find that A-MoD converges faster in comparison to standard routing while outperforming standard routing in most cases. We analyze convergence by measuring the number of epochs required for either model to reach within 2% of its peak accuracy. The black dotted lines in Fig. 4 and Fig. 10 help visualize this convergence for both A-MoD and standard routing. For ViT-Large on Flowers, (see Fig. 4(d)), A-MoD reaches 94.5% accuracy in the 35-th epochs, while standard routing requires 100-th epochs to reach the same value. Similarly, in case of DeiT-S on Pets, (see Fig. 10(f) in the Appendix), A-MoD reaches 90% accuracy, in 25 epochs while standard routing takes 70 epochs to reach the same accuracy, enabling a ∼ 2× speed up. These observations are consistent across architectures and datasets and highlight the effectiveness of A-MoD to transfer MoD models from pretrained checkpoints.
```


##### chunk-8b109e32594559b2e7795287 · part 1 · eligible

- Input ID: `embed-ffafd99a9141765cc09de51075c517263b9c3a5d70b57eb806bd36c3531f2104`
- Source pages: 8
- Canonical block IDs: 265, blk-171, 267, 268, 269
- Source lineage IDs: 265, blk-171, 267, 268, 269
- Previous / next: `chunk-c7752f973fd66ef73e315883` / `chunk-30e2c77858e4cb32c3d6b8e5`
- Related evidence: `chunk-30e2c77858e4cb32c3d6b8e5` (next_chunk_id, proximity), `266` (parent_id, explicit), `chunk-c7752f973fd66ef73e315883` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2007 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 265[0:496], blk-171[0:49], 267[0:522], 268[0:455], 269[0:421]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

isoFLOP comparison We also compare A-MoD and standard routing to isoFLOP models on transfer learning tasks for both 50% and 12.5% capacity in Tables 4 and 5 in the appendix. We find that MoD models are unable to match the isoFLOP model performance on transfer tasks. We observe this as a limitation of the MoD framework in general for transfer learning on image tasks, irrespective of the routing mechanism employed. We propose a potential remedy to also outperform isoFLOP models in Section 4.5.

4.4 ATTENTION ROUTING IDENTIFIES IMPORTANT TOKENS

To understand why A-MoD improves over standard routing, we investigate the routing scores and their correlation with leave-one-out (Hastie et al., 2009) token importance. Our goal is to estimate the relationship between the importance of a token and the routing score assigned to it by a standard or A-MoD router. Based on our empirical results, we conjecture that A-MoD weights are better correlated with token importance in comparison with standard routing, thus enabling A-MoD to always choose the most relevant tokens.

We first verify this claim by visualizing the routing in case of individual examples from ImageNet1k as shown in Fig. 5. The figure highlights which patches of the image are chosen by the router in each MoD layer. In case of A-MoD (bottom), the router selects tokens that are part of the bird outline and face starting from the third MoD layer. In contrast, standard routing (top) selects more tokens that are part of the background, up to the last layer.

Visualizing the attention maps of the last layer in Fig. 6 also confirms that A-MoD is able to focus on the object in the image, which we use as routing scores. The attention map for each head in the last layer for DeiT-Small identifies the silhouette of the bird for A-MoD, but struggles for standard routing. However, as shown by Darcet et al. (2024), attention maps do not always learn semantically meaningful scores. 
```


##### chunk-30e2c77858e4cb32c3d6b8e5 · part 1 · eligible

- Input ID: `embed-bf2d4f95f86e36e767f5e317c11c8f72f2c8f8b424209ff7cc1c0475cdbccd73`
- Source pages: 8
- Canonical block IDs: 269
- Source lineage IDs: 269
- Previous / next: `chunk-8b109e32594559b2e7795287` / `chunk-5cdeff7276e4d6d1b0cd93d9`
- Related evidence: `chunk-5cdeff7276e4d6d1b0cd93d9` (next_chunk_id, proximity), `chunk-8b109e32594559b2e7795287` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 384 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 269[237:565]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

the silhouette of the bird for A-MoD, but struggles for standard routing. However, as shown by Darcet et al. (2024), attention maps do not always learn semantically meaningful scores. This holds especially for larger models, where the attention scores tend to concentrate on a single patch (token) (see Fig. 15 in the Appendix).
```


##### chunk-5cdeff7276e4d6d1b0cd93d9 · part 1 · eligible

- Input ID: `embed-7fffe499086918581df33ce04aa129a78113da7c79d3c264b9e2b64eb0cb0345`
- Source pages: 9
- Canonical block IDs: 277, 278, blk-190, 280, blk-193, 282
- Source lineage IDs: 277, 278, blk-190, 280, blk-193, 282
- Previous / next: `chunk-30e2c77858e4cb32c3d6b8e5` / `chunk-cbe568fe069a311f986b05b8`
- Related evidence: `table-229` (explicit_reference, explicit), `chunk-cbe568fe069a311f986b05b8` (next_chunk_id, proximity), `279` (parent_id, explicit), `281` (parent_id, explicit), `chunk-30e2c77858e4cb32c3d6b8e5` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2030 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 277[0:562], 278[0:574], blk-190[0:37], 280[0:502], blk-193[0:142], 282[0:145]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

To quantify our qualitative observations, we compute the correlation of the routing scores with token importance estimates. For the importance of a token, we compute the change in loss of the model if that token is omitted in the vanilla transformer i.e. leave-one-out token importance. A large change in loss implies higher token importance and we would expect that token to have a higher routing score. The correlation of the routing scores for both standard routing and A-MoD with the token importance is shown in Fig. 7 along with the corresponding p-values.

We observe that routing scores computed by A-MoD consistently have a very high correlation with token importance suggesting that attention routing assigns higher scores to important tokens. In contrast, standard routing sometimes even has a negative correlation with token importance, implying that it can assign higher scores to less important tokens. Moreover, all the p-values observed for A-MoD were lower than 10−8, whereas they were significant (in some layers even larger than 0.5) in case of standard routing, implying higher uncertainty in case of standard routing.

4.5 IMPACT OF MOD IN DIFFERENT LAYERS

In our experiments so far, MoD layers are used in alternate layers following Raposo et al. (2024). This model architecture gives us Pareto-optimal results on ImageNet-1k (see Table 1). We conduct an ablation study to investigate whether introducing MoDs only in the later layers and keeping the initial layers dense is advantageous, particularly for visual tasks like classification, where learning low-level features may be critical. In order to verify if MoDs benefit from additional feature learning

at full capacity in the earlier layers, we introduce MoD layers alternately starting from the 4-th layer, keeping the first four layers dense.

Results in Fig. 8 show that keeping the first four layers dense improves on DeiT-Small and ViT-Base models trained on the Stanford Cars dataset. 
```


##### chunk-cbe568fe069a311f986b05b8 · part 1 · eligible

- Input ID: `embed-e1bc08a6721f68abf12abac1cfa84d963ae8bb81f757cee7ca820238acb91b44`
- Source pages: 9
- Canonical block IDs: blk-193, 282
- Source lineage IDs: blk-193, 282
- Previous / next: `chunk-5cdeff7276e4d6d1b0cd93d9` / `chunk-9b73162ddd91ae672ef21f6d`
- Related evidence: `chunk-9b73162ddd91ae672ef21f6d` (next_chunk_id, proximity), `281` (parent_id, explicit), `chunk-5cdeff7276e4d6d1b0cd93d9` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 574 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: blk-193[99:142], 282[0:473]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

layer, keeping the first four layers dense.

Results in Fig. 8 show that keeping the first four layers dense improves on DeiT-Small and ViT-Base models trained on the Stanford Cars dataset. The additional FLOPs allows for better learning in this regime as shown in Fig. 8. With this modification, A-MoD is able to match the corresponding isoFLOP baseline, even for transfer learning tasks. This highlights a potential method to address the limitations of A-MoD mentioned in Section 4.3 at the cost of additional FLOPs.
```


##### chunk-9b73162ddd91ae672ef21f6d · part 1 · eligible

- Input ID: `embed-1b3455638c0ad6ec079a436261167639cab505db6a62bf32e76a47441b4d14df`
- Source pages: 10, 11
- Canonical block IDs: blk-201, 290, 293, 294, 295, 296, 297, 298, 299, blk-211, 70, blk-213
- Source lineage IDs: blk-201, 290, 293, 294, 295, 296, 297, 298, 299, blk-211, 70, blk-213
- Previous / next: `chunk-cbe568fe069a311f986b05b8` / `chunk-3bc67c35826d287f8d2484e4`
- Related evidence: `chunk-3bc67c35826d287f8d2484e4` (next_chunk_id, proximity), `289` (parent_id, explicit), `300` (parent_id, explicit), `blk-211` (parent_id, explicit), `chunk-cbe568fe069a311f986b05b8` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2022 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-201[0:12], 290[0:629], 293[0:10], 294[0:126], 295[0:168], 296[0:184], 297[0:207], 298[0:147], 299[0:182], blk-211[0:46], 70[0:182], blk-213[0:46]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

5 CONCLUSION

We propose A-MoD, a variation of Mixture-of-Depths (MoD) with attention routing instead of a standard router. To compute token importance for an MoD layer, A-MoD utilizes the attention maps from its previous layer, thereby achieving attention routing without additional parameters. In case of training from a pretrained checkpoint, leveraging trained attention information also leads to increased training stability and faster convergence compared to vanilla MoD. Furthermore, we empirically demonstrate that A-MoD outperforms standard MoD across different model configurations and datasets while making better routing decisions.

REFERENCES

Dzmitry Bahdanau. Neural machine translation by jointly learning to align and translate. arXiv preprint arXiv:1409.0473, 2014.

Emmanuel Bengio, Pierre-Luc Bacon, Joelle Pineau, and Doina Precup. Conditional computation in neural networks for faster models. arXiv preprint arXiv:1511.06297, 2015.

Yoshua Bengio, Nicholas L´eonard, and Aaron Courville. Estimating or propagating gradients through stochastic neurons for conditional computation. arXiv preprint arXiv:1308.3432, 2013.

Daniel Bolya, Cheng-Yang Fu, Xiaoliang Dai, Peizhao Zhang, Christoph Feichtenhofer, and Judy Hoffman. Token merging: Your vit but faster. In The Eleventh International Conference on Learning Representations.

Weilin Cai, Juyong Jiang, Fan Wang, Jing Tang, Sunghun Kim, and Jiayi Huang. A survey on mixture of experts. arXiv preprint arXiv:2407.06204, 2024.

Nicolas Carion, Francisco Massa, Gabriel Synnaeve, Nicolas Usunier, Alexander Kirillov, and Sergey Zagoruyko. End-to-end object detection with transformers. In European conference on

computer vision, pp. 213–229. Springer, 2020a.

Nicolas Carion, Francisco Massa, Gabriel Synnaeve, Nicolas Usunier, Alexander Kirillov, and Sergey Zagoruyko. End-to-end object detection with transformers. In European conference on

computer vision, pp. 213–229. Springer, 2020b.
```


##### chunk-3bc67c35826d287f8d2484e4 · part 1 · eligible

- Input ID: `embed-7ad630dfae695e01d8a846b9735c07856690abfd68302a6eb53a4fe27a7659c6`
- Source pages: 11
- Canonical block IDs: 70, blk-213, 301, 302, 303, 304, 305, 306, 307, 308
- Source lineage IDs: 70, blk-213, 301, 302, 303, 304, 305, 306, 307, 308
- Previous / next: `chunk-9b73162ddd91ae672ef21f6d` / `chunk-44de76fb015daf945e31236f`
- Related evidence: `chunk-44de76fb015daf945e31236f` (next_chunk_id, proximity), `300` (parent_id, explicit), `blk-211` (parent_id, explicit), `chunk-9b73162ddd91ae672ef21f6d` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2089 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 70[51:182], blk-213[0:46], 301[0:290], 302[0:213], 303[0:167], 304[0:265], 305[0:396], 306[0:133], 307[0:198], 308[0:164]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Nicolas Usunier, Alexander Kirillov, and Sergey Zagoruyko. End-to-end object detection with transformers. In European conference on

computer vision, pp. 213–229. Springer, 2020b.

Aidan Clark, Diego de Las Casas, Aurelia Guy, Arthur Mensch, Michela Paganini, Jordan Hoffmann, Bogdan Damoc, Blake Hechtman, Trevor Cai, Sebastian Borgeaud, et al. Unified scaling laws for routed language models. In International conference on machine learning, pp. 4057– 4086. PMLR, 2022.

Tri Dao, Dan Fu, Stefano Ermon, Atri Rudra, and Christopher R´e. Flashattention: Fast and memoryefficient exact attention with io-awareness. Advances in Neural Information Processing Systems, 35:16344–16359, 2022.

Timoth´ee Darcet, Maxime Oquab, Julien Mairal, and Piotr Bojanowski. Vision transformers need registers. In International Conference on Learning Representations, 2024.

Nishanth Dikkala, Nikhil Ghosh, Raghu Meka, Rina Panigrahy, Nikhil Vyas, and Xin Wang. On the benefits of learning to route in mixture-of-experts models. In Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing, pp. 9376–9396, 2023.

Alexey Dosovitskiy, Lucas Beyer, Alexander Kolesnikov, Dirk Weissenborn, Xiaohua Zhai, Thomas Unterthiner, Mostafa Dehghani, Matthias Minderer, Georg Heigold, Sylvain Gelly, Jakob Uszkoreit, and Neil Houlsby. An image is worth 16x16 words: Transformers for image recognition at scale. In International Conference on Learning Representations, 2021. URL https: //openreview.net/forum?id=YicbFdNTTy.

William Fedus, Jeff Dean, and Barret Zoph. A review of sparse expert models in deep learning. arXiv preprint arXiv:2209.01667, 2022a.

William Fedus, Barret Zoph, and Noam Shazeer. Switch transformers: Scaling to trillion parameter models with simple and efficient sparsity. Journal of Machine Learning Research, 23(120):1–39, 2022b.

Trevor Hastie, Robert Tibshirani, Jerome H Friedman, and Jerome H Friedman. The elements of statistical learning: data mining, inference, and prediction, volume 2. 
```


##### chunk-44de76fb015daf945e31236f · part 1 · eligible

- Input ID: `embed-babd9b36a7999e5e3ff59765f162c350dc2d18b2521a9e0edd08f0da417f2b51`
- Source pages: 11, 12
- Canonical block IDs: 307, 308, 309, 310, 313, 314, 315, 316, 317, 318, 319
- Source lineage IDs: 307, 308, 309, 310, 313, 314, 315, 316, 317, 318, 319
- Previous / next: `chunk-3bc67c35826d287f8d2484e4` / `chunk-bb6c54d7d59b397614a53bf3`
- Related evidence: `chunk-bb6c54d7d59b397614a53bf3` (next_chunk_id, proximity), `chunk-3bc67c35826d287f8d2484e4` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2091 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 307[178:198], 308[0:179], 309[0:201], 310[0:264], 313[0:148], 314[0:218], 315[0:151], 316[0:243], 317[0:245], 318[0:221], 319[0:117]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

23(120):1–39, 2022b.

Trevor Hastie, Robert Tibshirani, Jerome H Friedman, and Jerome H Friedman. The elements of statistical learning: data mining, inference, and prediction, volume 2. Springer, 2009.

Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun. Deep residual learning for image recognition. In Proceedings of the IEEE conference on computer vision and pattern recognition, pp. 770–778, 2016.

Jordan Hoffmann, Sebastian Borgeaud, Arthur Mensch, Elena Buchatskaya, Trevor Cai, Eliza Rutherford, Diego de Las Casas, Lisa Anne Hendricks, Johannes Welbl, Aidan Clark, et al. Training compute-optimal large language models. arXiv preprint arXiv:2203.15556, 2022.

Robert A Jacobs, Michael I Jordan, Steven J Nowlan, and Geoffrey E Hinton. Adaptive mixtures of local experts. Neural computation, 3(1):79–87, 1991.

Gagan Jain, Nidhi Hegde, Aditya Kusupati, Arsha Nagrani, Shyamal Buch, Prateek Jain, Anurag Arnab, and Sujoy Paul. Mixture of nested experts: Adaptive processing of visual tokens. arXiv preprint arXiv:2407.19985, 2024.

Saumya Jetley, Nicholas A Lord, Namhoon Lee, and Philip HS Torr. Learn to pay attention. In International Conference on Learning Representations, 2018.

Albert Q Jiang, Alexandre Sablayrolles, Antoine Roux, Arthur Mensch, Blanche Savary, Chris Bamford, Devendra Singh Chaplot, Diego de las Casas, Emma Bou Hanna, Florian Bressand, et al. Mixtral of experts. arXiv preprint arXiv:2401.04088, 2024.

M.I. Jordan and R.A. Jacobs. Hierarchical mixtures of experts and the EM algorithm. In Proceedings of 1993 International Conference on Neural Networks (IJCNN-93-Nagoya, Japan), volume 2, pp. 1339–1344 vol.2, 1993. doi: 10.1109/IJCNN.1993.716791.

Jared Kaplan, Sam McCandlish, Tom Henighan, Tom B Brown, Benjamin Chess, Rewon Child, Scott Gray, Alec Radford, Jeffrey Wu, and Dario Amodei. Scaling laws for neural language models. arXiv preprint arXiv:2001.08361, 2020.

Jonathan Krause, Jia Deng, Michael Stark, and Li Fei-Fei. Collecting a large-scale dataset of finegrained cars, 2013.
```


##### chunk-bb6c54d7d59b397614a53bf3 · part 1 · eligible

- Input ID: `embed-2d0b9cb882169b3dbb9f0768e412d1490f9991296eae123e25b4b43a1557a4f0`
- Source pages: 12
- Canonical block IDs: 318, 319, 320, 321, 322, 323, 324, 325, 326, 327, 328, 329
- Source lineage IDs: 318, 319, 320, 321, 322, 323, 324, 325, 326, 327, 328, 329
- Previous / next: `chunk-44de76fb015daf945e31236f` / `chunk-309a1d11fcf98c15e80e8671`
- Related evidence: `chunk-309a1d11fcf98c15e80e8671` (next_chunk_id, proximity), `chunk-44de76fb015daf945e31236f` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2089 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 318[150:221], 319[0:117], 320[0:211], 321[0:205], 322[0:179], 323[0:104], 324[0:322], 325[0:188], 326[0:153], 327[0:175], 328[0:198], 329[0:80]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

laws for neural language models. arXiv preprint arXiv:2001.08361, 2020.

Jonathan Krause, Jia Deng, Michael Stark, and Li Fei-Fei. Collecting a large-scale dataset of finegrained cars, 2013.

Mike Lewis, Shruti Bhosale, Tim Dettmers, Naman Goyal, and Luke Zettlemoyer. Base layers: Simplifying training of large, sparse models. In International Conference on Machine Learning, pp. 6265–6274. PMLR, 2021.

Youwei Liang, GE Chongjian, Zhan Tong, Yibing Song, Jue Wang, and Pengtao Xie. EViT: Expediting vision transformers via token reorganizations. In International Conference on Learning Representations, 2022.

Tianlin Liu, Mathieu Blondel, Carlos Riquelme Ruiz, and Joan Puigcerver. Routers in vision mixture of experts: An empirical study. Transactions on Machine Learning Research, 2024.

I Loshchilov and F Hutter. Decoupled weight decay regularization. arXiv preprint arXiv:1711.05101, 2017.

Jan Ludziejewski, Jakub Krajewski, Kamil Adamczewski, Maciej Pi´oro, Michał Krutul, Szymon Antoniak, Kamil Ciebiera, Krystian Kr´ol, Tomasz Odrzyg´o´zd´z, Piotr Sankowski, et al. Scaling laws for fine-grained mixture of experts. In ICLR 2024 Workshop on Mathematical and Empirical Understanding of Foundation Models, 2024.

Maria-Elena Nilsback and Andrew Zisserman. Automated flower classification over a large number of classes. In Indian Conference on Computer Vision, Graphics and Image Processing, Dec 2008.

Omkar M. Parkhi, Andrea Vedaldi, Andrew Zisserman, and C. V. Jawahar. Cats and dogs. In IEEE Conference on Computer Vision and Pattern Recognition, 2012.

Joan Puigcerver, Carlos Riquelme Ruiz, Basil Mustafa, and Neil Houlsby. From sparse to soft mixtures of experts. In International Conference on Learning Representations, 2024.

Prajit Ramachandran and Quoc V. Le. Diversity and depth in per-example routing models. In International Conference on Learning Representations, 2019. URL https://openreview. net/forum?id=BkxWJnC9tX.

Yongming Rao, Wenliang Zhao, Benlin Liu, Jiwen Lu, Jie Zhou, and Cho-Jui Hsieh. 
```


##### chunk-309a1d11fcf98c15e80e8671 · part 1 · eligible

- Input ID: `embed-171b6201e001f21a02bd77f6015fe7daabebc48a3c4cf07428cd823d5bfe3e90`
- Source pages: 12, 13
- Canonical block IDs: 328, 329, 330, 333, 334, 335, 336, 337, 338
- Source lineage IDs: 328, 329, 330, 333, 334, 335, 336, 337, 338
- Previous / next: `chunk-bb6c54d7d59b397614a53bf3` / `chunk-fdafd50aeaddede51f8983df`
- Related evidence: `chunk-fdafd50aeaddede51f8983df` (next_chunk_id, proximity), `chunk-bb6c54d7d59b397614a53bf3` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1985 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 328[90:198], 329[0:229], 330[0:229], 333[0:255], 334[0:168], 335[0:334], 336[0:248], 337[0:153], 338[0:180]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

International Conference on Learning Representations, 2019. URL https://openreview. net/forum?id=BkxWJnC9tX.

Yongming Rao, Wenliang Zhao, Benlin Liu, Jiwen Lu, Jie Zhou, and Cho-Jui Hsieh. Dynamicvit: Efficient vision transformers with dynamic token sparsification. Advances in neural information processing systems, 34:13937–13949, 2021.

David Raposo, Sam Ritter, Blake Richards, Timothy Lillicrap, Peter Conway Humphreys, and Adam Santoro. Mixture-of-depths: Dynamically allocating compute in transformer-based language models. arXiv preprint arXiv:2404.02258, 2024.

Carlos Riquelme, Joan Puigcerver, Basil Mustafa, Maxim Neumann, Rodolphe Jenatton, Andr´e Susano Pinto, Daniel Keysers, and Neil Houlsby. Scaling vision with sparse mixture of experts. Advances in Neural Information Processing Systems, 34:8583–8595, 2021.

Stephen Roller, Sainbayar Sukhbaatar, Jason Weston, et al. Hash layers for large sparse models. Advances in Neural Information Processing Systems, 34:17555–17566, 2021.

Olga Russakovsky, Jia Deng, Hao Su, Jonathan Krause, Sanjeev Satheesh, Sean Ma, Zhiheng Huang, Andrej Karpathy, Aditya Khosla, Michael Bernstein, Alexander C. Berg, and Li Fei-Fei. ImageNet Large Scale Visual Recognition Challenge. International Journal of Computer Vision (IJCV), 115(3):211–252, 2015. doi: 10.1007/s11263-015-0816-y.

Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton, and Jeff Dean. Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. In International Conference on Learning Representations, 2016.

Neil C Thompson, Kristjan Greenewald, Keeheon Lee, and Gabriel F Manso. The computational limits of deep learning. arXiv preprint arXiv:2007.05558, 2020.

Hugo Touvron, Matthieu Cord, Matthijs Douze, Francisco Massa, Alexandre Sablayrolles, and Herve Jegou. Training data-efficient image transformers & distillation through attention. 
```


##### chunk-fdafd50aeaddede51f8983df · part 1 · eligible

- Input ID: `embed-93f079360508c3384473b1ea6307f046272e35097bd26d6e0aed16828fdcc928`
- Source pages: 13
- Canonical block IDs: 337, 338, 339, 340, 341, 342, 343, 344
- Source lineage IDs: 337, 338, 339, 340, 341, 342, 343, 344
- Previous / next: `chunk-309a1d11fcf98c15e80e8671` / `chunk-b57e788b5f7f05a8bcfc960c`
- Related evidence: `chunk-b57e788b5f7f05a8bcfc960c` (next_chunk_id, proximity), `chunk-309a1d11fcf98c15e80e8671` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1827 / 4096
- Exclusion reason: none
- Review flags: starts_inside_sentence_boundary_candidate
- Canonical spans: 337[148:153], 338[0:441], 339[0:208], 340[0:169], 341[0:231], 342[0:252], 343[0:234], 344[0:209]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

2020.

Hugo Touvron, Matthieu Cord, Matthijs Douze, Francisco Massa, Alexandre Sablayrolles, and Herve Jegou. Training data-efficient image transformers & distillation through attention. In Marina Meila and Tong Zhang (eds.), Proceedings of the 38th International Conference on Machine Learning, volume 139 of Proceedings of Machine Learning Research, pp. 10347– 10357. PMLR, 18–24 Jul 2021. URL https://proceedings.mlr.press/v139/ touvron21a.html.

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N Gomez, Lukasz Kaiser, and Illia Polosukhin. Attention is all you need. Advances in Neural Information Processing Systems, 2017.

Ao Wang, Hui Chen, Lihao Liu, Kai Chen, Zijia Lin, Jungong Han, and Guiguang Ding. Yolov10: Real-time end-to-end object detection. arXiv preprint arXiv:2405.14458, 2024.

Jason Wei, Yi Tay, Rishi Bommasani, Colin Raffel, Barret Zoph, Sebastian Borgeaud, Dani Yogatama, Maarten Bosma, Denny Zhou, Donald Metzler, et al. Emergent abilities of large language models. arXiv preprint arXiv:2206.07682, 2022.

Hongxu Yin, Arash Vahdat, Jose M Alvarez, Arun Mallya, Jan Kautz, and Pavlo Molchanov. A-vit: Adaptive tokens for efficient vision transformer. In Proceedings of the IEEE/CVF conference on computer vision and pattern recognition, pp. 10809–10818, 2022.

Yanqi Zhou, Tao Lei, Hanxiao Liu, Nan Du, Yanping Huang, Vincent Zhao, Andrew M Dai, Quoc V Le, James Laudon, et al. Mixture-of-experts with expert choice routing. Advances in Neural Information Processing Systems, 35:7103–7114, 2022.

Barret Zoph, Irwan Bello, Sameer Kumar, Nan Du, Yanping Huang, Jeff Dean, Noam Shazeer, and William Fedus. ST-MoE: Designing stable and transferable sparse expert models. arXiv preprint arXiv:2202.08906, 2022.
```


##### chunk-b57e788b5f7f05a8bcfc960c · part 1 · eligible

- Input ID: `embed-f48b0f11351f4cba77874ca7476f30eaa29e90abcec3a89478454539c7a2fc6f`
- Source pages: 14
- Canonical block IDs: 353, blk-263
- Source lineage IDs: 353, blk-263
- Previous / next: `chunk-fdafd50aeaddede51f8983df` / `chunk-0a1bc82b59d7b82e9a64b4b2`
- Related evidence: `chunk-0a1bc82b59d7b82e9a64b4b2` (next_chunk_id, proximity), `354` (parent_id, explicit), `chunk-fdafd50aeaddede51f8983df` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 141 / 4096
- Exclusion reason: none
- Review flags: tiny_body_under_120_bytes, less_than_100_new_narrative_bytes
- Canonical spans: 353[0:10], blk-263[0:73]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A APPENDIX

A.1 MODEL SPECS We choose four different transformer-based architectures:
```


##### chunk-0a1bc82b59d7b82e9a64b4b2 · part 1 · eligible

- Input ID: `embed-8af4217cd219f1e1a5f92b9db40d9cc2587f9b41d0171c5187d0371d9a5b36dc`
- Source pages: 14
- Canonical block IDs: blk-266, 62, blk-269, blk-270, blk-271, blk-272, blk-273, 64, blk-275, 355
- Source lineage IDs: blk-266, 62, blk-269, blk-270, blk-271, blk-272, blk-273, 64, blk-275, 355
- Previous / next: `chunk-b57e788b5f7f05a8bcfc960c` / `chunk-ec70122a885e33e48778a3ee`
- Related evidence: `table-523` (explicit_reference, explicit), `table-533` (explicit_reference, explicit), `table-575` (explicit_reference, explicit), `chunk-ec70122a885e33e48778a3ee` (next_chunk_id, proximity), `354` (parent_id, explicit), `63` (parent_id, explicit), `blk-266` (parent_id, explicit), `blk-273` (parent_id, explicit), `chunk-b57e788b5f7f05a8bcfc960c` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1506 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-266[0:12], 62[0:167], blk-269[0:189], blk-270[0:150], blk-271[0:101], blk-272[0:137], blk-273[0:52], 64[0:249], blk-275[0:89], 355[0:278]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A.2 DATASETS

We evaluate our models on standard benchmark datasets: ImageNet-1K, Stanford Cars, Oxford Pets and Flowers. We use the standard train and test splits for each dataset.

• ImageNet-1k: A large-scale dataset comprising over 1.2 million images across 1,000 diverse categories, widely used for benchmarking image classification models (Russakovsky et al., 2015).

• Stanford Cars: Consists of 16,185 high-resolution images of 196 car categories, focusing on fine-grained classification tasks (Krause et al., 2013).

• Pets: Contains 37 categories of Pets with approximately 200 images per class (Parkhi et al., 2012).

• Flowers: Consists of 8,189 images of 102 flower categories, focusing on fine-grained classification tasks (Nilsback & Zisserman, 2008).

A.3 ADDITIONAL RESULTS FOR FINETUNING ON IMAGENET-1K

Fig. 9 presents the convergence results for finetuning on ImageNet-1k with A-MoD at 12.5% capacity. Table 3 denotes the accuracy of A-MoD and standard routing without any training, after adapting the MoD weights from a vanilla pretrained checkpoint.

A.4 COMPARISON OF A-MoD WITH STANDARD ROUTING AND ISOFLOP BASELINES FOR TRANSFER LEARNING

Table 4 and Table 5 present the classification accuracy of each model configuration across the three datasets for 12.5% and 50% capacity respectively. Fig. 10 presents the convergence results for A-MoD on transfer learnign tasks on the Stanford Cars and OxfordIIT-Pets datasets.
```


##### chunk-ec70122a885e33e48778a3ee · part 1 · eligible

- Input ID: `embed-6a47a13c981b6b9b47114e89ae079404cf0525e19e156f2d2ae6d765fd72c118`
- Source pages: 15
- Canonical block IDs: blk-297, 65, blk-299, 66, blk-301, 67, 68, blk-304, 374
- Source lineage IDs: blk-297, 65, blk-299, 66, blk-301, 67, 68, blk-304, 374
- Previous / next: `chunk-0a1bc82b59d7b82e9a64b4b2` / `chunk-c3ff2d5c26e2754e40fbf56e`
- Related evidence: `chunk-c3ff2d5c26e2754e40fbf56e` (next_chunk_id, proximity), `373` (parent_id, explicit), `blk-297` (parent_id, explicit), `blk-299` (parent_id, explicit), `blk-301` (parent_id, explicit), `chunk-0a1bc82b59d7b82e9a64b4b2` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1276 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: blk-297[0:41], 65[0:219], blk-299[0:28], 66[0:171], blk-301[0:39], 67[0:160], 68[0:128], blk-304[0:30], 374[0:387]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A.5 EFFECT OF MULTIPLYING ROUTING WEIGHTS

We compare A-MoD with a modified version which multiplies the attention routing scores to the output of the MoD layer. Results in Fig. 11 show that multiplying the routing scores to the output can slow down convergence.

A.6 EFFECT OF LEARNING RATES

We identify the optimal learning rates for finetuning by conducting a sweep across a range of learning rates for finetuning on ImageNet-1k as shown in Fig. 12 and Fig. 13.

A.7 ADDITIONAL VISUALIZATIONS FOR A-MoD

In Fig. 14 and Fig. 15 we show the routed patches of each MoD layer and the attention maps of the last MoD layer in a ViT-Base trained on ImageNet respectively.

Additionally, we visualize the routed patches and the routing weights for a DeiT-Tiny model trained on Stanford Cars in Fig. 16.

A.8 A-MoD WITH FLASH ATTENTION

Flash Attention has been proposed by Dao et al. (2022) as a method to implement attention without the need to compute the N×N attention map explicitly, reducing hardward communication overhead and thus speeding up computation considerably. Flash Attention directly computes the final output of attention AlhVhl for each head based on intermediate tiling steps which compute the attention
```


##### chunk-c3ff2d5c26e2754e40fbf56e · part 1 · eligible

- Input ID: `embed-82c79a0513567c73bcbaa3b00a570ddd5f97b2eef56ad37e72264281eda76b5b`
- Source pages: 16
- Canonical block IDs: 403, 404, 405
- Source lineage IDs: 403, 404, 405
- Previous / next: `chunk-ec70122a885e33e48778a3ee` / `chunk-2835b69acd2989ec30e11e31`
- Related evidence: `chunk-2835b69acd2989ec30e11e31` (next_chunk_id, proximity), `chunk-ec70122a885e33e48778a3ee` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1312 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 403[0:227], 404[0:334], 405[0:685]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

map implicitly. We propose an alternate method to perform attention routing with A-MoD in Flash Attention framework as we do not have access to the attention map in this case. This allows efficient implementation of our method.

Referring to Algorithm 1 in Dao et al. (2022), our goal is to aggregate the attention scores from each tile B and gather them in a vector of size R ∈ RN×1 which are the routing weights. Thus, we can perform attention routing with A-MoD without explicitly forming the N × N attention map which can be expensive in terms of computation.

Following similar notations from Algorithm 1 in Dao et al. (2022), we perform A-MoD as shown in Algorithm 1. Basically, for each query Qi, Atemp will be used to aggregate nonnormalized attention scores for individual tokens in line 3-7. The scores will then be normalized and accumulate to the final routing weights R in line 8 − 9. It must be noted that we swap the order of tiling from row first (as in Dao et al. (2022)) to column first in order to aggregate row wise scores efficiently. Thus in each iteration only the Q can be cached while the K and V need to be loaded for each tile. Our algorithm introduces a small memory overhead of O(N) due to additional temporary variables.
```


##### chunk-2835b69acd2989ec30e11e31 · part 1 · eligible

- Input ID: `embed-82a22d437940e5942c87c36ce6a2ccc85cbdf2776f4e88e2dfbb9fbd0afe90ed`
- Source pages: 17
- Canonical block IDs: blk-344, 419
- Source lineage IDs: blk-344, 419
- Previous / next: `chunk-c3ff2d5c26e2754e40fbf56e` / `chunk-7e94772599c4999508027812`
- Related evidence: `table-523` (explicit_reference, explicit), `table-705` (explicit_reference, explicit), `chunk-7e94772599c4999508027812` (next_chunk_id, proximity), `418` (parent_id, explicit), `chunk-c3ff2d5c26e2754e40fbf56e` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 594 / 4096
- Exclusion reason: none
- Review flags: source_paragraph_ends_without_sentence_punctuation
- Canonical spans: blk-344[0:41], 419[0:495]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A.9 COMPARISON WITH TOKEN PRUNING METHODS

We compare our method A-MoD with other token-pruning and token-merging including Token Mergin (ToME) (Bolya et al.), A-ViT (Yin et al., 2022) and Dynamic-ViT (Rao et al., 2021) to validate the performance of A-MoD. We compare with the baseline results provided in Table 11 in Bolya et al. and Table 3 in Yin et al. (2022). However, we note that ToMe (Bolya et al.) trains their models with distillation while the other methods do not, which aids ToMe. Results are provided in Table 6 and Fig. 17
```


##### chunk-7e94772599c4999508027812 · part 1 · eligible

- Input ID: `embed-af9099d493400130ccbb23cee2df0d8b454848ea3640695c45017018a6f54b95`
- Source pages: 18
- Canonical block IDs: blk-358, 428
- Source lineage IDs: blk-358, 428
- Previous / next: `chunk-2835b69acd2989ec30e11e31` / `chunk-d35ae256b5c664b92f223156`
- Related evidence: `chunk-d35ae256b5c664b92f223156` (next_chunk_id, proximity), `427` (parent_id, explicit), `chunk-2835b69acd2989ec30e11e31` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 408 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-358[0:21], 428[0:329]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A.10 MODEL THROUGHPUT

We provide a comparison of model throughput in Fig. 18. A-MoD has a higher throughput (img/s) in comparison to MoD and isoFLOP baselines. We also provide a breakdown of each method using the PyTorch profiler to highlight the CPU and GPU time used by each method for both the Attention layer and the MLP layer as shown in Fig. 19.
```


##### chunk-d35ae256b5c664b92f223156 · part 1 · eligible

- Input ID: `embed-54872b555cfc061f92ddc7a20a1af3861e0406c8f9fa14baaaaba581bc6282c5`
- Source pages: 19
- Canonical block IDs: 437, blk-368, 45, blk-370, blk-371, blk-372, blk-373, blk-374, blk-375, blk-376, blk-377, blk-378, blk-379
- Source lineage IDs: 437, blk-368, 45, blk-370, blk-371, blk-372, blk-373, blk-374, blk-375, blk-376, blk-377, blk-378, blk-379
- Previous / next: `chunk-7e94772599c4999508027812` / `chunk-c8e8c8a05c4b041abbe9d4b3`
- Related evidence: `chunk-c8e8c8a05c4b041abbe9d4b3` (next_chunk_id, proximity), `439` (parent_id, explicit), `blk-368` (parent_id, explicit), `chunk-7e94772599c4999508027812` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 450 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: 437[0:86], blk-368[0:38], 45[0:12], blk-370[0:29], blk-371[0:29], blk-372[0:14], blk-373[0:17], blk-374[0:43], blk-375[0:10], blk-376[0:26], blk-377[0:17], blk-378[0:11], blk-379[0:28]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Algorithm 1 A-MoD with Flash Attention, modified from Algorithm 1 in Dao et al. (2022)

1: Initialize, R ∈ RN×1 and Atemp ∈ RB

r×N to zero.

2: for each i from 1 to Tr do

3: for each j from 1 to Tc do

4: Sij = QiKTj

5: Pij = exp(Sij)

6: Accumulate for row sum as, Atemp,j = Pij

7: end for

8: li = j Atemp,j,li ∈ RBr

9: R ← R + Pij/li

10: end for

11: return Routing weights R
```


##### chunk-c8e8c8a05c4b041abbe9d4b3 · part 1 · eligible

- Input ID: `embed-487313464a5b5b11ce29a8b35581184d3f96e755f955161523cd8a6b5501fb97`
- Source pages: 20
- Canonical block IDs: blk-392, 457
- Source lineage IDs: blk-392, 457
- Previous / next: `chunk-d35ae256b5c664b92f223156` / `chunk-0ed88298cce04974444cf485`
- Related evidence: `table-730` (explicit_reference, explicit), `chunk-0ed88298cce04974444cf485` (next_chunk_id, proximity), `456` (parent_id, explicit), `chunk-d35ae256b5c664b92f223156` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 369 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-392[0:24], 457[0:287]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A.11 EFFICIENCY OF A-MoD

To highlight the efficiency of A-MoD, we compare it with the baseline DeiT-S and report the top1 accuracy on ImageNet. A-MoD is able to reduce the number of FLOPs by up to 18% without dropping performance, with standard training and no additional tricks. Results are provided in Table 7.
```


##### chunk-0ed88298cce04974444cf485 · part 1 · eligible

- Input ID: `embed-95f6d451c973b9250e753593c2acf45443dac10e3296114b149b466cd1f483de`
- Source pages: 21
- Canonical block IDs: blk-401, 69, blk-403, 469
- Source lineage IDs: blk-401, 69, blk-403, 469
- Previous / next: `chunk-c8e8c8a05c4b041abbe9d4b3` / `None`
- Related evidence: `table-749` (explicit_reference, explicit), `table-757` (explicit_reference, explicit), `468` (parent_id, explicit), `blk-401` (parent_id, explicit), `chunk-c8e8c8a05c4b041abbe9d4b3` (previous_chunk_id, proximity), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 412 / 4096
- Exclusion reason: none
- Review flags: none
- Canonical spans: blk-401[0:26], 69[0:134], blk-403[0:32], 469[0:158]

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

A.12 TRAINING FROM SCRATCH

We also provide results for training from scratch on ImageNet and observe that A-MoD outperforms standard routing as shown in Table 8.

A.13 RESULTS ON OBJECT DETECTION

We also provide results with the DETR architecture (Carion et al., 2020b) for A-MoD. Table 9 shows that MoD and A-MoD achieve comparable results in this case.
```


#### figure

##### 105 · part 1 · eligible

- Input ID: `embed-25863ed87d130ddfe2b81a52acac17179157a8348c5128a178e5fd429946eda1`
- Source pages: 2
- Canonical block IDs: 105
- Source lineage IDs: 105
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/01.png
- UTF-8 bytes: 152 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Visual description: The vertical axis is Accuracy (%) and the horizontal axis is FLOPs (GFLOPs).
```


##### figure-162 · part 1 · eligible

- Input ID: `embed-8a3090d9a452f429b86d17248b834f38c8993c5c22742632b01b836dae8cd397`
- Source pages: 2
- Canonical block IDs: figure-162, 143, 141, 145, 110, 131, 132, 133, 134, 135, 137, 138, 139, 159, 129, 118, 119, 120, 121, 122, 123, 124, 125, 127, 116, 108, 114, 112, 160, 152, 150, 147, 146, 148, blk-46, 91, blk-48, 157, 156, 155, 161
- Source lineage IDs: figure-162, 143, 141, 145, 110, 131, 132, 133, 134, 135, 137, 138, 139, 159, 129, 118, 119, 120, 121, 122, 123, 124, 125, 127, 116, 108, 114, 112, 160, 152, 150, 147, 146, 148, blk-46, 91, blk-48, 157, 156, 155, 161
- Previous / next: `None` / `None`
- Related evidence: `162` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/11.png, s3://kre-holdout-fixture/2412/11.png, s3://kre-holdout-fixture/2412/19.png, s3://kre-holdout-fixture/2412/15.png, s3://kre-holdout-fixture/2412/17.png, s3://kre-holdout-fixture/2412/20.png, s3://kre-holdout-fixture/2412/13.png, s3://kre-holdout-fixture/2412/14.png, s3://kre-holdout-fixture/2412/16.png, s3://kre-holdout-fixture/2412/11.png, s3://kre-holdout-fixture/2412/19.png, s3://kre-holdout-fixture/2412/13.png, s3://kre-holdout-fixture/2412/14.png, s3://kre-holdout-fixture/2412/15.png, s3://kre-holdout-fixture/2412/16.png, s3://kre-holdout-fixture/2412/17.png, s3://kre-holdout-fixture/2412/20.png, s3://kre-holdout-fixture/2412/19.png, s3://kre-holdout-fixture/2412/20.png
- UTF-8 bytes: 464 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Figure 2: MoD model (a) with standard routing (b) vs. our A-MoD attention routing (c).

Verified source labels: ["MLP","MHSA","MoD Block","or","Router","Tokens","MLP","Previous Block","Attn. Maps","MHSA","(a) MoD Model","Routing Scores","Additional Trainable Layer(s)","... Tokens","(b) Standard Routing","(as in Raposo et al. (2024))","(c) A-MoD (ours)","Routing Scores","Reduce Avg.","Prev. Attention Maps"]
```


##### figure-blk-147 · part 1 · excluded

- Input ID: `embed-f6b50e44cebce83d1c165167860e41d39ebb49ede0a5373b63573b6b5808e9c1`
- Source pages: 7
- Canonical block IDs: figure-blk-147, 248, 244, 246, 247, 245
- Source lineage IDs: figure-blk-147, 248, 244, 246, 247, 245
- Previous / next: `None` / `None`
- Related evidence: `blk-147` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/21.png, s3://kre-holdout-fixture/2412/22.png, s3://kre-holdout-fixture/2412/23.png, s3://kre-holdout-fixture/2412/24.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-163 · part 1 · excluded

- Input ID: `embed-40fcac3d5a757dc96760bbcf66a070f1a4522bb34ff0efb85e05c9a9d6863565`
- Source pages: 8
- Canonical block IDs: figure-blk-163, 259, 261, 262, 263, 260
- Source lineage IDs: figure-blk-163, 259, 261, 262, 263, 260
- Previous / next: `None` / `None`
- Related evidence: `blk-163` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/25.png, s3://kre-holdout-fixture/2412/26.png, s3://kre-holdout-fixture/2412/27.png, s3://kre-holdout-fixture/2412/28.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-168 · part 1 · excluded

- Input ID: `embed-bd8be07e7e8236b22189f44ebd43e7eb5b586f9a602f8ce32f0391773c12e2a5`
- Source pages: 8
- Canonical block IDs: figure-blk-168, 71, 72, 73, 74
- Source lineage IDs: figure-blk-168, 71, 72, 73, 74
- Previous / next: `None` / `None`
- Related evidence: `blk-168` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/29.png, s3://kre-holdout-fixture/2412/30.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-180 · part 1 · excluded

- Input ID: `embed-4fc0c841fedbe8df91041cf10c1119098ddbb0bc31374fa6627b901235e30952`
- Source pages: 9
- Canonical block IDs: figure-blk-180, 272, 273, 274, 275
- Source lineage IDs: figure-blk-180, 272, 273, 274, 275
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/31.png, s3://kre-holdout-fixture/2412/32.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-186 · part 1 · excluded

- Input ID: `embed-28b67a21325076f34d0c970a326955c3f895a6c970275b762b6502da57600b36`
- Source pages: 9
- Canonical block IDs: figure-blk-186, 75, 76, 77, 78, 79
- Source lineage IDs: figure-blk-186, 75, 76, 77, 78, 79
- Previous / next: `None` / `None`
- Related evidence: `blk-186` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/33.png, s3://kre-holdout-fixture/2412/34.png, s3://kre-holdout-fixture/2412/35.png, s3://kre-holdout-fixture/2412/36.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-199 · part 1 · excluded

- Input ID: `embed-e36a49b7ccf6ba622e4771882c932e2d4b7c7a6ebc9167eeecdc053d1f035e3f`
- Source pages: 10
- Canonical block IDs: figure-blk-199, 285, 287, 286
- Source lineage IDs: figure-blk-199, 285, 287, 286
- Previous / next: `None` / `None`
- Related evidence: `blk-199` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/37.png, s3://kre-holdout-fixture/2412/38.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-260 · part 1 · excluded

- Input ID: `embed-69ddd492493ca96436e5bf8814948671e387d874224a76bbe56b01b9cd49770a`
- Source pages: 14
- Canonical block IDs: figure-blk-260, 351, 347, 349, 350, 348
- Source lineage IDs: figure-blk-260, 351, 347, 349, 350, 348
- Previous / next: `None` / `None`
- Related evidence: `blk-260` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/39.png, s3://kre-holdout-fixture/2412/40.png, s3://kre-holdout-fixture/2412/41.png, s3://kre-holdout-fixture/2412/42.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-327 · part 1 · excluded

- Input ID: `embed-9790e990f178c8c431b8ba0e5aa345bf88b5174f6e5108726d413405dbd658fa`
- Source pages: 16
- Canonical block IDs: figure-blk-327, 396, 392, 394, 395, 393, 400, 401, 397, 399, 398
- Source lineage IDs: figure-blk-327, 396, 392, 394, 395, 393, 400, 401, 397, 399, 398
- Previous / next: `None` / `None`
- Related evidence: `blk-327` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/43.png, s3://kre-holdout-fixture/2412/44.png, s3://kre-holdout-fixture/2412/45.png, s3://kre-holdout-fixture/2412/46.png, s3://kre-holdout-fixture/2412/47.png, s3://kre-holdout-fixture/2412/48.png, s3://kre-holdout-fixture/2412/49.png, s3://kre-holdout-fixture/2412/50.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-335 · part 1 · excluded

- Input ID: `embed-4a35d0e705c2fc75de0f110a3a45cb53e36d345aad9b0c2c912aea2b1ff1ef7a`
- Source pages: 17
- Canonical block IDs: figure-blk-335, 410, 408, 409
- Source lineage IDs: figure-blk-335, 410, 408, 409
- Previous / next: `None` / `None`
- Related evidence: `blk-335` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/51.png, s3://kre-holdout-fixture/2412/52.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-415 · part 1 · excluded

- Input ID: `embed-72218095eec2c3e813aaee3b4978ecc84b02b85c63a05673ec9656a3a11979db`
- Source pages: 17
- Canonical block IDs: figure-415, 412, 414, 413
- Source lineage IDs: figure-415, 412, 414, 413
- Previous / next: `None` / `None`
- Related evidence: `415` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/53.png, s3://kre-holdout-fixture/2412/54.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-351 · part 1 · excluded

- Input ID: `embed-3f755e399c2662c22aeeb128706bc2c05732ed5d21e9901cbcb621c19b65bebe`
- Source pages: 18
- Canonical block IDs: figure-blk-351, 422, 423, 424, 425
- Source lineage IDs: figure-blk-351, 422, 423, 424, 425
- Previous / next: `None` / `None`
- Related evidence: `blk-351` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/56.png, s3://kre-holdout-fixture/2412/57.png, s3://kre-holdout-fixture/2412/58.png, s3://kre-holdout-fixture/2412/59.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-356 · part 1 · excluded

- Input ID: `embed-cfc1e155c7a9633b421cf025ca0c7a248e5afa5dafa76da8a3056908ca7e3be4`
- Source pages: 18
- Canonical block IDs: figure-blk-356, 46, 47, 48, 49
- Source lineage IDs: figure-blk-356, 46, 47, 48, 49
- Previous / next: `None` / `None`
- Related evidence: `blk-356` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/60.png, s3://kre-holdout-fixture/2412/61.png, s3://kre-holdout-fixture/2412/62.png, s3://kre-holdout-fixture/2412/63.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### figure-blk-365 · part 1 · excluded

- Input ID: `embed-355d94bdeeb90b63ed0e0bfab749360fdcd97e5dbcec2dc43d21d3e0e05f82e6`
- Source pages: 19
- Canonical block IDs: figure-blk-365, 432, 433, 434
- Source lineage IDs: figure-blk-365, 432, 433, 434
- Previous / next: `None` / `None`
- Related evidence: `blk-365` (caption_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/65.png, s3://kre-holdout-fixture/2412/66.png, s3://kre-holdout-fixture/2412/67.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### 454 · part 1 · eligible

- Input ID: `embed-39afdd08b19fd1734d4656f05d745045fcbf26a48c1b1473654968c4ae72ca8a`
- Source pages: 20
- Canonical block IDs: 454
- Source lineage IDs: 454
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/69.png
- UTF-8 bytes: 151 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Visual description: The vertical axis is Accuracy (%) and the horizontal axis is Images/Second.
```


##### 466 · part 1 · eligible

- Input ID: `embed-76f07af8be4262b95f512558e066f12ffe907e2ac1c5b428611f4ffd6dbd58d1`
- Source pages: 21
- Canonical block IDs: 466
- Source lineage IDs: 466
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/70.png
- UTF-8 bytes: 179 / 4096
- Exclusion reason: none
- Review flags: figure_has_no_canonical_caption

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Visual description: The four panels show Total CPU Time, Total CUDA Time, Attention CPU Time, and MLP CPU Time, in seconds.
```


#### caption

##### 106 · part 1 · excluded

- Input ID: `embed-5e3cd14de49181ee62d8db353f90f50e21b904f840fc354a1e44a55503fc8e56`
- Source pages: 2
- Canonical block IDs: 106
- Source lineage IDs: 106
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 162 · part 1 · excluded

- Input ID: `embed-4537f125b2f982c4e0591039df5d3989f0d9a20921826ebf05cef28117493d1d`
- Source pages: 2
- Canonical block IDs: 162
- Source lineage IDs: 162
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 218 · part 1 · excluded

- Input ID: `embed-14bcb53787999b53f99cf035da543ef2f5b61755b5a406c00fb0132e755d154b`
- Source pages: 6
- Canonical block IDs: 218
- Source lineage IDs: 218
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 245 · part 1 · excluded

- Input ID: `embed-e7214bcc049be1112ac4b45debc800f011c8c3e36256e68794301778eac490fc`
- Source pages: 7
- Canonical block IDs: 245
- Source lineage IDs: 245
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-147 · part 1 · excluded

- Input ID: `embed-f843060329ef81c247b25fd057f0906c93120ddb87c95c2fb03ade4bbc3bd96a`
- Source pages: 7
- Canonical block IDs: blk-147
- Source lineage IDs: blk-147
- Previous / next: `None` / `None`
- Related evidence: `249` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 260 · part 1 · excluded

- Input ID: `embed-6813bb8a35268ad8d6f50b3bbb82f9b433eeb3c2852a3867af67ad2b554a35a4`
- Source pages: 8
- Canonical block IDs: 260
- Source lineage IDs: 260
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-163 · part 1 · excluded

- Input ID: `embed-f7005d655960a331170894b97cd6cc3ddd612e984275ed4f6d96b6f6a17be64c`
- Source pages: 8
- Canonical block IDs: blk-163
- Source lineage IDs: blk-163
- Previous / next: `None` / `None`
- Related evidence: `71` (child, explicit), `72` (child, explicit), `73` (child, explicit), `74` (child, explicit), `264` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-168 · part 1 · excluded

- Input ID: `embed-55b354eb5de772c9ec9d515c4a5277985b8b560f071f3d5b2ac1770f4e6550e3`
- Source pages: 8
- Canonical block IDs: blk-168
- Source lineage IDs: blk-168
- Previous / next: `None` / `None`
- Related evidence: `264` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-180 · part 1 · excluded

- Input ID: `embed-1f876e63d76e4cd5d11fdf183fe0b7e448d67f2c0b2a4a9aa816154f308fe22d`
- Source pages: 9
- Canonical block IDs: blk-180
- Source lineage IDs: blk-180
- Previous / next: `None` / `None`
- Related evidence: `75` (child, explicit), `76` (child, explicit), `77` (child, explicit), `78` (child, explicit), `79` (child, explicit), `276` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-186 · part 1 · excluded

- Input ID: `embed-d533a4db6ce16faa3774f3604c0b6a7bd170d4f205fcbdf0cea6a41831a5aa27`
- Source pages: 9
- Canonical block IDs: blk-186
- Source lineage IDs: blk-186
- Previous / next: `None` / `None`
- Related evidence: `276` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-199 · part 1 · excluded

- Input ID: `embed-68f913a58818c99f57720baed65216ec0253d6c7e39ed077836923e628eff5b2`
- Source pages: 10
- Canonical block IDs: blk-199
- Source lineage IDs: blk-199
- Previous / next: `None` / `None`
- Related evidence: `288` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 348 · part 1 · excluded

- Input ID: `embed-0bf57bf349150c00068d89405d72fecd59872c210e7a48233892a731e02db55e`
- Source pages: 14
- Canonical block IDs: 348
- Source lineage IDs: 348
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-260 · part 1 · excluded

- Input ID: `embed-ec6b2cc994c36d5b77dbb3ca3445e13a8a1205fa56ce7dead7bdcecf089874d3`
- Source pages: 14
- Canonical block IDs: blk-260
- Source lineage IDs: blk-260
- Previous / next: `None` / `None`
- Related evidence: `352` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 60 · part 1 · excluded

- Input ID: `embed-cc0f2c21d5003adcd2a6224729f83ac1fb748d365a3f6394525404cda753942d`
- Source pages: 14
- Canonical block IDs: 60
- Source lineage IDs: 60
- Previous / next: `None` / `None`
- Related evidence: `blk-263` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-278 · part 1 · excluded

- Input ID: `embed-47db67ce36e96696b6e33506068d397fc382a373cc8e0feb64e7035280f2c71e`
- Source pages: 15
- Canonical block IDs: blk-278
- Source lineage IDs: blk-278
- Previous / next: `None` / `None`
- Related evidence: `358` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-283 · part 1 · excluded

- Input ID: `embed-3ab822bc8e45f174901653e978b20a3620cad345a96186cf7cfc89199222c577`
- Source pages: 15
- Canonical block IDs: blk-283
- Source lineage IDs: blk-283
- Previous / next: `None` / `None`
- Related evidence: `358` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-307 · part 1 · excluded

- Input ID: `embed-7691d6c37c977b62e4095b3bacc89a0e9d69b881ed4555f13a5cdf47fe516432`
- Source pages: 16
- Canonical block IDs: blk-307
- Source lineage IDs: blk-307
- Previous / next: `None` / `None`
- Related evidence: `377` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 393 · part 1 · excluded

- Input ID: `embed-ad6ec8bad3ea878d104c0d6f5e471c4ca3ed406025511cc8772d1f07ec6a4276`
- Source pages: 16
- Canonical block IDs: 393
- Source lineage IDs: 393
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 398 · part 1 · excluded

- Input ID: `embed-90a2fe54e5343c0daf7a619060fa7b544aa945074019a20dd743df434acf1625`
- Source pages: 16
- Canonical block IDs: 398
- Source lineage IDs: 398
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-327 · part 1 · excluded

- Input ID: `embed-7537de85b08c93d1b094f2d260dd1ba18f07a9392128db8152f2e000ec224003`
- Source pages: 16
- Canonical block IDs: blk-327
- Source lineage IDs: blk-327
- Previous / next: `None` / `None`
- Related evidence: `402` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-335 · part 1 · excluded

- Input ID: `embed-8b7127673d0089029921c965d86288316caf84bfa3f326b704aa18f03947fa67`
- Source pages: 17
- Canonical block IDs: blk-335
- Source lineage IDs: blk-335
- Previous / next: `None` / `None`
- Related evidence: `411` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 415 · part 1 · excluded

- Input ID: `embed-3572404bd5f68023ba301d3504cb6fea124c9409e244a9912ec20d6af1ac126c`
- Source pages: 17
- Canonical block IDs: 415
- Source lineage IDs: 415
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-342 · part 1 · excluded

- Input ID: `embed-6d048d18bc2b03f8b5e9e6a444cce3661b9b6d8c8b5d2366d546b014d953dbdf`
- Source pages: 17
- Canonical block IDs: blk-342
- Source lineage IDs: blk-342
- Previous / next: `None` / `None`
- Related evidence: `417` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-351 · part 1 · excluded

- Input ID: `embed-6f0716edc3895b54161d8b7d5c72d99a0fef9a5538c1b8d1561e37a0e3a0920a`
- Source pages: 18
- Canonical block IDs: blk-351
- Source lineage IDs: blk-351
- Previous / next: `None` / `None`
- Related evidence: `46` (child, explicit), `47` (child, explicit), `48` (child, explicit), `49` (child, explicit), `426` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-356 · part 1 · excluded

- Input ID: `embed-d15158efd413e3d7ecb888fa615c59daeb491609c2bf578713473629949d09d1`
- Source pages: 18
- Canonical block IDs: blk-356
- Source lineage IDs: blk-356
- Previous / next: `None` / `None`
- Related evidence: `426` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-365 · part 1 · excluded

- Input ID: `embed-474c54e4ef0da087e7666d7d43f66bdc062fcf3f00e8b2df1dd93832625e943e`
- Source pages: 19
- Canonical block IDs: blk-365
- Source lineage IDs: blk-365
- Previous / next: `None` / `None`
- Related evidence: `435` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-381 · part 1 · excluded

- Input ID: `embed-0604d6d9009a60af5afdb4baf7b77dfe4d0613d244f064399dd1efc3decbf51e`
- Source pages: 19
- Canonical block IDs: blk-381
- Source lineage IDs: blk-381
- Previous / next: `None` / `None`
- Related evidence: `441` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 453 · part 1 · excluded

- Input ID: `embed-eeff72cf318188f26621acda2b72bf09c26555ce4a4bd7d052d96cab232e01a9`
- Source pages: 20
- Canonical block IDs: 453
- Source lineage IDs: 453
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-390 · part 1 · excluded

- Input ID: `embed-a0c86895e2a2d73be4f7205b26569076bd61b866397a8fc1182de759622b0b1d`
- Source pages: 20
- Canonical block IDs: blk-390
- Source lineage IDs: blk-390
- Previous / next: `None` / `None`
- Related evidence: `455` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-395 · part 1 · excluded

- Input ID: `embed-c0ad4b031f9b030f438f43a10127f8240be2561d2ed176d4b3786146436385d4`
- Source pages: 20
- Canonical block IDs: blk-395
- Source lineage IDs: blk-395
- Previous / next: `None` / `None`
- Related evidence: `458` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### blk-399 · part 1 · excluded

- Input ID: `embed-cecefc53dd5fe951959b21cb23477aede287efcf1a1ff15e0473a1934921faef`
- Source pages: 21
- Canonical block IDs: blk-399
- Source lineage IDs: blk-399
- Previous / next: `None` / `None`
- Related evidence: `467` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 472 · part 1 · excluded

- Input ID: `embed-190a26c908546f422ab7d36e630ce1526428bd54db1dd561cce887e34c858351`
- Source pages: 22
- Canonical block IDs: 472
- Source lineage IDs: 472
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

##### 480 · part 1 · excluded

- Input ID: `embed-995ec8f44a90220275bb9b54cb7965910d1a80cd88feded97918be38aa63134b`
- Source pages: 22
- Canonical block IDs: 480
- Source lineage IDs: 480
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: standalone_caption
- Review flags: none

#### paragraph

##### 143 · part 1 · excluded

- Input ID: `embed-b23c75393875b471da560ef5b8032b623986f134d4f1795fbf3655530c99467e`
- Source pages: 2
- Canonical block IDs: 143
- Source lineage IDs: 143
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 141 · part 1 · excluded

- Input ID: `embed-2d2b15dd553365552e6c57db2ce71b9bdba6240d1e1cf1f3c39356bde9bbf484`
- Source pages: 2
- Canonical block IDs: 141
- Source lineage IDs: 141
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 110 · part 1 · excluded

- Input ID: `embed-b8b1ea054fec6013bb490ee93c31347dca57cc6a1269ed6962875af20702aba4`
- Source pages: 2
- Canonical block IDs: 110
- Source lineage IDs: 110
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 159 · part 1 · excluded

- Input ID: `embed-7491c01402b855632caaa063736f9aa34d9031df14c166e5cfb4631ddff7d782`
- Source pages: 2
- Canonical block IDs: 159
- Source lineage IDs: 159
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 129 · part 1 · excluded

- Input ID: `embed-cd8f8fe3e8e9b105723c3e3166bf578b8ef3c1cddc05522188f449706f46461f`
- Source pages: 2
- Canonical block IDs: 129
- Source lineage IDs: 129
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 127 · part 1 · excluded

- Input ID: `embed-240154faad4a06d36dba0fe72ff9cd82758f8b9e6d78baa1180cdd653aee181b`
- Source pages: 2
- Canonical block IDs: 127
- Source lineage IDs: 127
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 116 · part 1 · excluded

- Input ID: `embed-f878687698531a5cd6a424ede8a8a1d7ff04f0a4a8d5927eef3af55385d7c5a6`
- Source pages: 2
- Canonical block IDs: 116
- Source lineage IDs: 116
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 108 · part 1 · excluded

- Input ID: `embed-c8f60d02e6b6ef96482870043466251f7a47d1c337daa6ba62ee5182852f48ae`
- Source pages: 2
- Canonical block IDs: 108
- Source lineage IDs: 108
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 114 · part 1 · excluded

- Input ID: `embed-21462d36f018717b17ba00e5b22de38da824a018c8b61693082f1327d0acb320`
- Source pages: 2
- Canonical block IDs: 114
- Source lineage IDs: 114
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 112 · part 1 · excluded

- Input ID: `embed-3f0b0bce14a89f67fd1a8d19dd958a71519380a3f20bec248b5111b5c06f9a70`
- Source pages: 2
- Canonical block IDs: 112
- Source lineage IDs: 112
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 160 · part 1 · excluded

- Input ID: `embed-227aa897003dea7e8c4fa43490f568f9aad68c8514c8a54e18e4c6bb2f382918`
- Source pages: 2
- Canonical block IDs: 160
- Source lineage IDs: 160
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 152 · part 1 · excluded

- Input ID: `embed-1578f0c46097052ed1f601667040335fcb673f744a1af7b7a9c5fb94a2d03a05`
- Source pages: 2
- Canonical block IDs: 152
- Source lineage IDs: 152
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 150 · part 1 · excluded

- Input ID: `embed-bd607154e47e5dc0f276aad2ecd54480b6d2bbcb7354629083f2f8ebac8ad11b`
- Source pages: 2
- Canonical block IDs: 150
- Source lineage IDs: 150
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 147 · part 1 · excluded

- Input ID: `embed-a7a11f97f73a9a0edef60ccda38401ee12b8d09f420f11890751b44cd406343d`
- Source pages: 2
- Canonical block IDs: 147
- Source lineage IDs: 147
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 91 · part 1 · excluded

- Input ID: `embed-385224da5699c2d1adb31b516d50c139d55b6fce2c56fa9c345313ee64dc5e67`
- Source pages: 2
- Canonical block IDs: 91
- Source lineage IDs: 91
- Previous / next: `None` / `None`
- Related evidence: `blk-46` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 157 · part 1 · excluded

- Input ID: `embed-924bcd92ca6a750ebc284b905327ecb68d86d1573e9d57a763bca475c019ed25`
- Source pages: 2
- Canonical block IDs: 157
- Source lineage IDs: 157
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 156 · part 1 · excluded

- Input ID: `embed-78c203da7007aa46e832afeb56aa0117cde6a1046a29bb97be84ce56c609ff6c`
- Source pages: 2
- Canonical block IDs: 156
- Source lineage IDs: 156
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 155 · part 1 · excluded

- Input ID: `embed-9ad1568bc49f58bf7581f729d55d724b45bc689f3c578afa00fbb62c4cae7aa5`
- Source pages: 2
- Canonical block IDs: 155
- Source lineage IDs: 155
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 72 · part 1 · excluded

- Input ID: `embed-2a3fc31b6839b2cb593a875812049f065579f1ed71f5ec817de259f4c83a2bab`
- Source pages: 8
- Canonical block IDs: 72
- Source lineage IDs: 72
- Previous / next: `None` / `None`
- Related evidence: `blk-163` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 74 · part 1 · excluded

- Input ID: `embed-e560ef99237a608366e537a4b07612b679e9af52058de75b833b6e7ed2dbfb6b`
- Source pages: 8
- Canonical block IDs: 74
- Source lineage IDs: 74
- Previous / next: `None` / `None`
- Related evidence: `blk-163` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 273 · part 1 · excluded

- Input ID: `embed-d961c1d0ec4e3040cbaf782e3d11533e51e6a36c7c5bf5820564307867fdb769`
- Source pages: 9
- Canonical block IDs: 273
- Source lineage IDs: 273
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 275 · part 1 · excluded

- Input ID: `embed-159bb7951675faaf0e875b59b18def8b4916aa2dfc018aa13ebfe86d493d6126`
- Source pages: 9
- Canonical block IDs: 275
- Source lineage IDs: 275
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 76 · part 1 · excluded

- Input ID: `embed-1a25dc19351900bd41572f7c880a57e161128bd1f75b9c0e9c5348112d0bac6b`
- Source pages: 9
- Canonical block IDs: 76
- Source lineage IDs: 76
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 286 · part 1 · excluded

- Input ID: `embed-bab8e6ac436088482ab9a925705cab83ea6e7310c53de29a1e52f84704230037`
- Source pages: 10
- Canonical block IDs: 286
- Source lineage IDs: 286
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 409 · part 1 · excluded

- Input ID: `embed-10c6b687c84f37ec42556bac93fe324284d81191e864f230a84b1239c8c4191f`
- Source pages: 17
- Canonical block IDs: 409
- Source lineage IDs: 409
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 413 · part 1 · excluded

- Input ID: `embed-d1d400a33811f95c3977dd148332b7f7e9861ffdcb5cda0f5d2472a7282b516d`
- Source pages: 17
- Canonical block IDs: 413
- Source lineage IDs: 413
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### image

##### 145 · part 1 · excluded

- Input ID: `embed-b40d6219d2974fa1a1df02fe418515a05895fb8bc51c5cdb2d7b45d56514c76a`
- Source pages: 2
- Canonical block IDs: 145
- Source lineage IDs: 145
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/11.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 131 · part 1 · excluded

- Input ID: `embed-45014bd00f009fe7bc4aaafa4a57da3551fb1f29ad996b4efb793930db849286`
- Source pages: 2
- Canonical block IDs: 131
- Source lineage IDs: 131
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/11.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 132 · part 1 · excluded

- Input ID: `embed-3c4136ce73658feb5d45e0c1027116d15dfdc763348774dee07aa1c33f7606ac`
- Source pages: 2
- Canonical block IDs: 132
- Source lineage IDs: 132
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/19.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 133 · part 1 · excluded

- Input ID: `embed-96e54838f54915ba5a4b73867f1adf5dd199cf70871a63c8db3c28a0767c8d97`
- Source pages: 2
- Canonical block IDs: 133
- Source lineage IDs: 133
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/15.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 134 · part 1 · excluded

- Input ID: `embed-e5739c037e7df490701c08686da03f5d6ab3e4a60145b9c6e2d2fccea8e38b72`
- Source pages: 2
- Canonical block IDs: 134
- Source lineage IDs: 134
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/17.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 135 · part 1 · excluded

- Input ID: `embed-5bfd43d4807777481c2a75298de461fb29b334d894f1d8d6a9c531e9509b762c`
- Source pages: 2
- Canonical block IDs: 135
- Source lineage IDs: 135
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/20.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 137 · part 1 · excluded

- Input ID: `embed-481b8e5d079815a3c89e5d8765f08f3a9214984804cf7ed6ca0ccff38c5a6030`
- Source pages: 2
- Canonical block IDs: 137
- Source lineage IDs: 137
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/13.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 138 · part 1 · excluded

- Input ID: `embed-09c7b0a1827eb8a8639c8157c20c2c588e335d0e55c1fac40a1cc8c8e0f68883`
- Source pages: 2
- Canonical block IDs: 138
- Source lineage IDs: 138
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/14.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 139 · part 1 · excluded

- Input ID: `embed-3f789e4d1c81c7eec148ae43a0fa283dca3616cb67f98979644452c974c8024e`
- Source pages: 2
- Canonical block IDs: 139
- Source lineage IDs: 139
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/16.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 118 · part 1 · excluded

- Input ID: `embed-5da80b427b6e4022ace163563246d16324f353ba2007877b41d4fa6acbf10d5b`
- Source pages: 2
- Canonical block IDs: 118
- Source lineage IDs: 118
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/11.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 119 · part 1 · excluded

- Input ID: `embed-f28f391b58287321f0f84f9a15f91e0afaaa2b83fe0d63d421026cbd52a32c33`
- Source pages: 2
- Canonical block IDs: 119
- Source lineage IDs: 119
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/19.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 120 · part 1 · excluded

- Input ID: `embed-08936cba93080977a2ea6b5d2a6dfc642c6063b7b5c0db931c67dda81606bece`
- Source pages: 2
- Canonical block IDs: 120
- Source lineage IDs: 120
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/13.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 121 · part 1 · excluded

- Input ID: `embed-cb38cff152fa7098bb12ada68ae3febe1b95478054f8c3c10ba12ea5d511c3a1`
- Source pages: 2
- Canonical block IDs: 121
- Source lineage IDs: 121
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/14.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 122 · part 1 · excluded

- Input ID: `embed-072879599377fb752d68b11d295ea42e9aab60ad9fe7c745ce406e03defe0b3c`
- Source pages: 2
- Canonical block IDs: 122
- Source lineage IDs: 122
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/15.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 123 · part 1 · excluded

- Input ID: `embed-14cc9396ea470681d8eaf47f349ff56fcc1d6a512c675f238dfe25c59fa0eaca`
- Source pages: 2
- Canonical block IDs: 123
- Source lineage IDs: 123
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/16.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 124 · part 1 · excluded

- Input ID: `embed-8118f142e8053ec3a71b50d0e41b37739ee529a1fc8057831cd02f5d80400b81`
- Source pages: 2
- Canonical block IDs: 124
- Source lineage IDs: 124
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/17.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 125 · part 1 · excluded

- Input ID: `embed-42a12d32bab48615c2247b1a3592f30a23485404ebede4ca56a29b1c550f4906`
- Source pages: 2
- Canonical block IDs: 125
- Source lineage IDs: 125
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/20.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 146 · part 1 · excluded

- Input ID: `embed-66876e16371794074f55f312edafd265e20c49b15ae906a734092b9bee160196`
- Source pages: 2
- Canonical block IDs: 146
- Source lineage IDs: 146
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/19.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 148 · part 1 · excluded

- Input ID: `embed-ec146e125f6bf37b35f4284719c4c0c7c772e8fd8b9d30b2ba14a185b6941b78`
- Source pages: 2
- Canonical block IDs: 148
- Source lineage IDs: 148
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/20.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 248 · part 1 · excluded

- Input ID: `embed-1999803d44b1e232bcc6a4388dc9b094e66fd0bb8603e0feb28ece647e13e21f`
- Source pages: 7
- Canonical block IDs: 248
- Source lineage IDs: 248
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/21.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 244 · part 1 · excluded

- Input ID: `embed-bde77c3ba503c59073bb01a7854d8aafa97e52b7a4ec7937bb361b8de5b3a5a8`
- Source pages: 7
- Canonical block IDs: 244
- Source lineage IDs: 244
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/22.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 246 · part 1 · excluded

- Input ID: `embed-a9ea2eae00efa2f3d36bc2bdb0d7f86cd4004817f03785527dee54ed67398274`
- Source pages: 7
- Canonical block IDs: 246
- Source lineage IDs: 246
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/23.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 247 · part 1 · excluded

- Input ID: `embed-9bdce56555d21aad97342c93db96074a0fd6cec0f41bc5fc109856fb92b435e7`
- Source pages: 7
- Canonical block IDs: 247
- Source lineage IDs: 247
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/24.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 259 · part 1 · excluded

- Input ID: `embed-6eb5bd2a8e4eaa0b1e8d51dd6d8aa64242d0238a46e74416e75074f1642cacf0`
- Source pages: 8
- Canonical block IDs: 259
- Source lineage IDs: 259
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/25.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 261 · part 1 · excluded

- Input ID: `embed-3c39d2741cbc9732bc220c00065f32922b9bf92bdb4d8024f4cbcbe9185789ef`
- Source pages: 8
- Canonical block IDs: 261
- Source lineage IDs: 261
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/26.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 262 · part 1 · excluded

- Input ID: `embed-d55dea7028c3998d26a1468a592af236f3603741e2b0c019f84db5de8c6e3685`
- Source pages: 8
- Canonical block IDs: 262
- Source lineage IDs: 262
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/27.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 263 · part 1 · excluded

- Input ID: `embed-1370f23aae9d3ba5f785ec28ebed09ce61ca43eca5e9813e1612bb9d4c064520`
- Source pages: 8
- Canonical block IDs: 263
- Source lineage IDs: 263
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/28.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 71 · part 1 · excluded

- Input ID: `embed-5c15d783e7415371a4520e8a997ae7857271b8b63b0621a539699e2e64c5939e`
- Source pages: 8
- Canonical block IDs: 71
- Source lineage IDs: 71
- Previous / next: `None` / `None`
- Related evidence: `blk-163` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/29.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 73 · part 1 · excluded

- Input ID: `embed-44730d4bd1e3f9c155e039b4fcc5b9a4a4e7e80626ca398b59396e32b0c8cc96`
- Source pages: 8
- Canonical block IDs: 73
- Source lineage IDs: 73
- Previous / next: `None` / `None`
- Related evidence: `blk-163` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/30.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 272 · part 1 · excluded

- Input ID: `embed-1f03155ecc07843542016252df6e8b673b217ecd02434b5c1aa1374b35cefd9e`
- Source pages: 9
- Canonical block IDs: 272
- Source lineage IDs: 272
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/31.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 274 · part 1 · excluded

- Input ID: `embed-678e0ee19c500e480e962e88250d9c26efda77f114dd765111953d0d75fa7d74`
- Source pages: 9
- Canonical block IDs: 274
- Source lineage IDs: 274
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/32.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 75 · part 1 · excluded

- Input ID: `embed-d47c8fe54c66be53f0dae3980bf10e7299e3ede3dc3327de0bbca3987b77a971`
- Source pages: 9
- Canonical block IDs: 75
- Source lineage IDs: 75
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/33.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 77 · part 1 · excluded

- Input ID: `embed-bf98c3b926b1038c8f655ab7dbddc273f2124707e374438fb2977acdad1efad4`
- Source pages: 9
- Canonical block IDs: 77
- Source lineage IDs: 77
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/34.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 78 · part 1 · excluded

- Input ID: `embed-47df7a4d70c711d4485ba663e1b122a4c673d3ce36cc66b3be6865dd47576307`
- Source pages: 9
- Canonical block IDs: 78
- Source lineage IDs: 78
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/35.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 79 · part 1 · excluded

- Input ID: `embed-f10eace49e48b02ecf71df0e2a2994e30440745bcc9cb1b59bb78d023574bcc3`
- Source pages: 9
- Canonical block IDs: 79
- Source lineage IDs: 79
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/36.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 285 · part 1 · excluded

- Input ID: `embed-d5f44a5a6da1d0af7af32501266a4b204e955a5243dc1dd907cacdd8b54b88fd`
- Source pages: 10
- Canonical block IDs: 285
- Source lineage IDs: 285
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/37.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 287 · part 1 · excluded

- Input ID: `embed-16ec4bf94e06d29421af1e364f0ceaea570294874db68a150dc7791d025084cd`
- Source pages: 10
- Canonical block IDs: 287
- Source lineage IDs: 287
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/38.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 351 · part 1 · excluded

- Input ID: `embed-231ad6ba73f11028f6726d725e27abb7ee98ae251fe3d91b761486a5f7446c2c`
- Source pages: 14
- Canonical block IDs: 351
- Source lineage IDs: 351
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/39.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 347 · part 1 · excluded

- Input ID: `embed-423027c063e47e7dd61c7dfba405a4c90e69fba046703fe94b7168efe04b8f8c`
- Source pages: 14
- Canonical block IDs: 347
- Source lineage IDs: 347
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/40.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 349 · part 1 · excluded

- Input ID: `embed-05f490f68899bcf543e23f32f0c60b506d4793857d29f0715745304ec5758ae0`
- Source pages: 14
- Canonical block IDs: 349
- Source lineage IDs: 349
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/41.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 350 · part 1 · excluded

- Input ID: `embed-81e0650a565dc53d4a5a104adec2d4b36456742623304387cc32a244822de914`
- Source pages: 14
- Canonical block IDs: 350
- Source lineage IDs: 350
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/42.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 396 · part 1 · excluded

- Input ID: `embed-dfe94a8367f14042183134d138a93705040a414da3e12d2be4cdafd2370f7fa9`
- Source pages: 16
- Canonical block IDs: 396
- Source lineage IDs: 396
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/43.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 392 · part 1 · excluded

- Input ID: `embed-a2fb0b26e8190134f5bbdaaddcb47f1d911c6a81268e36e2a7f1e1454a8bb69e`
- Source pages: 16
- Canonical block IDs: 392
- Source lineage IDs: 392
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/44.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 394 · part 1 · excluded

- Input ID: `embed-047fa2c10e63c9c087b1212c0100a49a825bebd542436223575bdf2ec1c72778`
- Source pages: 16
- Canonical block IDs: 394
- Source lineage IDs: 394
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/45.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 395 · part 1 · excluded

- Input ID: `embed-8be910e9817ae5aa4de6a79bd5053e5409f454f92851b7ee0595f2707ef31ad7`
- Source pages: 16
- Canonical block IDs: 395
- Source lineage IDs: 395
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/46.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 400 · part 1 · excluded

- Input ID: `embed-23cf48ea8dee7335226c154476d3a4be73b3a8b2f4683ed86172b170a537cfb6`
- Source pages: 16
- Canonical block IDs: 400
- Source lineage IDs: 400
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/47.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 401 · part 1 · excluded

- Input ID: `embed-141f014610316e514b52654d786a5e84bd343df8e79f94c827c2bb5150e80ca9`
- Source pages: 16
- Canonical block IDs: 401
- Source lineage IDs: 401
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/48.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 397 · part 1 · excluded

- Input ID: `embed-60ab75dfa0e56a09088f2bf07fa53fb0996bb134d035b59b8b898ba28ea74eee`
- Source pages: 16
- Canonical block IDs: 397
- Source lineage IDs: 397
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/49.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 399 · part 1 · excluded

- Input ID: `embed-9fc740c559a80453bdd9cc13a0978789f3fd5a7ad37f4f279ae2fe904a63f6c5`
- Source pages: 16
- Canonical block IDs: 399
- Source lineage IDs: 399
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/50.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 410 · part 1 · excluded

- Input ID: `embed-b78518c45d0e8e1103119662f0645d700f7e4a367a7f518d37c9a8571a07e6e4`
- Source pages: 17
- Canonical block IDs: 410
- Source lineage IDs: 410
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/51.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 408 · part 1 · excluded

- Input ID: `embed-64dd806a770816c6f27321614694c37eeb0dff309fdcb7e40217da2587e1d598`
- Source pages: 17
- Canonical block IDs: 408
- Source lineage IDs: 408
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/52.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 412 · part 1 · excluded

- Input ID: `embed-709ffc615875f979977719c569f2dd7a92ef716b33e048f70a568d750fd01618`
- Source pages: 17
- Canonical block IDs: 412
- Source lineage IDs: 412
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/53.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 414 · part 1 · excluded

- Input ID: `embed-081c5afab988ad5440f967bc2899a5a6b5ddcfafa50979f8e4fc557a81c6abbe`
- Source pages: 17
- Canonical block IDs: 414
- Source lineage IDs: 414
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/54.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 416 · part 1 · excluded

- Input ID: `embed-a9cbb8fbf2d00b36d036c9004de9a757b99eb1c8fe886ac669928a4eb6443c75`
- Source pages: 17
- Canonical block IDs: 416
- Source lineage IDs: 416
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/55.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### 422 · part 1 · excluded

- Input ID: `embed-0607ddc7906845490fe0c6822c6ab4820fcbb06b386d3e3e7583f8934e4f4f00`
- Source pages: 18
- Canonical block IDs: 422
- Source lineage IDs: 422
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/56.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 423 · part 1 · excluded

- Input ID: `embed-19e805e52bc20468dea6f88a6bea0accb031fed5e0899945a1987c235445a2d2`
- Source pages: 18
- Canonical block IDs: 423
- Source lineage IDs: 423
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/57.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 424 · part 1 · excluded

- Input ID: `embed-0ff7767e1823847268bf177ff002f06a2c7ec3f8f405e18d612f23607c84af39`
- Source pages: 18
- Canonical block IDs: 424
- Source lineage IDs: 424
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/58.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 425 · part 1 · excluded

- Input ID: `embed-e1ea92de1e71ded2ac52b84bf9e5ae77bc7b355db548929f21b59c41119df809`
- Source pages: 18
- Canonical block IDs: 425
- Source lineage IDs: 425
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/59.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 46 · part 1 · excluded

- Input ID: `embed-f94099203b8da8d1ed919079734f4e393cc671fbbacca46ee28d6a53c16ac7b8`
- Source pages: 18
- Canonical block IDs: 46
- Source lineage IDs: 46
- Previous / next: `None` / `None`
- Related evidence: `blk-351` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/60.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 47 · part 1 · excluded

- Input ID: `embed-2f637de9550025871eb22f01b65ea60f99e9eb8526e5bb824f0f8fe0c5c822b8`
- Source pages: 18
- Canonical block IDs: 47
- Source lineage IDs: 47
- Previous / next: `None` / `None`
- Related evidence: `blk-351` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/61.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 48 · part 1 · excluded

- Input ID: `embed-e73b53ab53637f0388b865cc2b47fa14d1f10941b2d963f5a80917be47368f4f`
- Source pages: 18
- Canonical block IDs: 48
- Source lineage IDs: 48
- Previous / next: `None` / `None`
- Related evidence: `blk-351` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/62.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 49 · part 1 · excluded

- Input ID: `embed-492517525a04dbe7f8f1becdd5388c63ea9f1162631d89243695f4cccb21e7dd`
- Source pages: 18
- Canonical block IDs: 49
- Source lineage IDs: 49
- Previous / next: `None` / `None`
- Related evidence: `blk-351` (parent_id, explicit), `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/63.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 431 · part 1 · excluded

- Input ID: `embed-49c9224008b132f96a0697bf47ff06fe1072174ec5d1b71a0d279babb65c5acc`
- Source pages: 19
- Canonical block IDs: 431
- Source lineage IDs: 431
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/64.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

##### 432 · part 1 · excluded

- Input ID: `embed-b411e9ef53159e062b4f8e09058dd0103c5aa394da6f9cad614a0e3fa1181e45`
- Source pages: 19
- Canonical block IDs: 432
- Source lineage IDs: 432
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/65.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 433 · part 1 · excluded

- Input ID: `embed-b7b581af8e946f76e86fc6c55cdb18581f6259110e98df138522e59b4931579e`
- Source pages: 19
- Canonical block IDs: 433
- Source lineage IDs: 433
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/66.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 434 · part 1 · excluded

- Input ID: `embed-dbceec97a0f3292f8b3d9867083cc96ee2359da57225dec502ba305c0bcfc24c`
- Source pages: 19
- Canonical block IDs: 434
- Source lineage IDs: 434
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/67.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 452 · part 1 · excluded

- Input ID: `embed-0ab082d6bcf64b171b2507917f39820862c412ebcbfe93f1dd8bda421c63641c`
- Source pages: 20
- Canonical block IDs: 452
- Source lineage IDs: 452
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: s3://kre-holdout-fixture/2412/68.png
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unresolved_canonical_evidence
- Review flags: none

#### list

##### 161 · part 1 · excluded

- Input ID: `embed-15869d0191e9893d1f3f2c8bc14d99144ad42b7b13b3876102cc9ac968ee1995`
- Source pages: 2
- Canonical block IDs: 161
- Source lineage IDs: 161
- Previous / next: `None` / `None`
- Related evidence: `blk-46` (child, explicit), `blk-48` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### 171 · part 1 · excluded

- Input ID: `embed-b8aed3acb3fcb5d521bfac92d340c9d993ac618b99504b80e6de462cf26af212`
- Source pages: 3
- Canonical block IDs: 171
- Source lineage IDs: 171
- Previous / next: `None` / `None`
- Related evidence: `blk-60` (child, explicit), `blk-61` (child, explicit), `blk-62` (child, explicit), `blk-63` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 172 · part 1 · excluded

- Input ID: `embed-c55d1eab13d89196c5c61807716ee7cb46120de162ff730f60219dbd18495257`
- Source pages: 3
- Canonical block IDs: 172
- Source lineage IDs: 172
- Previous / next: `None` / `None`
- Related evidence: `blk-65` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 174 · part 1 · excluded

- Input ID: `embed-895712145ec4138fc5e75e53138d0ec85ea70afe32be65ea8ea637d6843588c5`
- Source pages: 3
- Canonical block IDs: 174
- Source lineage IDs: 174
- Previous / next: `None` / `None`
- Related evidence: `blk-68` (child, explicit), `blk-69` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 182 · part 1 · excluded

- Input ID: `embed-82f42d3857ffcbb054e1f5c4ad8bc024e2c22bb81544b88bf68b75fd24f8c0d4`
- Source pages: 4
- Canonical block IDs: 182
- Source lineage IDs: 182
- Previous / next: `None` / `None`
- Related evidence: `blk-76` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 184 · part 1 · excluded

- Input ID: `embed-e0ad93c52b1a772b6ab1af1583c5cbdef4f0ea8ff5a79d21f71ec15201ccd36b`
- Source pages: 4
- Canonical block IDs: 184
- Source lineage IDs: 184
- Previous / next: `None` / `None`
- Related evidence: `blk-79` (child, explicit), `blk-83` (child, explicit), `blk-91` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 211 · part 1 · excluded

- Input ID: `embed-e5922c5e0b04811c6846243fafcb843d271cf951361d52c2ac13624a8889cc4c`
- Source pages: 5
- Canonical block IDs: 211
- Source lineage IDs: 211
- Previous / next: `None` / `None`
- Related evidence: `blk-114` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 212 · part 1 · excluded

- Input ID: `embed-e060056508c27928220768884826d1ec0e285c49ca40f336eb0541d5c3179cc0`
- Source pages: 5
- Canonical block IDs: 212
- Source lineage IDs: 212
- Previous / next: `None` / `None`
- Related evidence: `blk-116` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 238 · part 1 · excluded

- Input ID: `embed-23eeff99958f88fe2ab1d6d0d24fa9065231a1e50520388f5ac4eda3c65c6931`
- Source pages: 6
- Canonical block IDs: 238
- Source lineage IDs: 238
- Previous / next: `None` / `None`
- Related evidence: `blk-135` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 241 · part 1 · excluded

- Input ID: `embed-b5efa83d18974065a75047c729e4fe0fc31648d052b9759645f5ea739b90494e`
- Source pages: 6
- Canonical block IDs: 241
- Source lineage IDs: 241
- Previous / next: `None` / `None`
- Related evidence: `blk-139` (child, explicit), `blk-140` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 249 · part 1 · excluded

- Input ID: `embed-92974adbcd00a2b1fb3e0da1169b1e1262b777209f5517f38ea89accf21c0d26`
- Source pages: 7
- Canonical block IDs: 249
- Source lineage IDs: 249
- Previous / next: `None` / `None`
- Related evidence: `blk-147` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 253 · part 1 · excluded

- Input ID: `embed-279d5c4efe8011c1efbea227cefb81ebfd3fd7e7f9e855bd0e689ba3488edefe`
- Source pages: 7
- Canonical block IDs: 253
- Source lineage IDs: 253
- Previous / next: `None` / `None`
- Related evidence: `blk-152` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 255 · part 1 · excluded

- Input ID: `embed-083ca7fde857148a173c5a66510a14eea35f8d87b9c24fe1eba8a098c8781ffe`
- Source pages: 7
- Canonical block IDs: 255
- Source lineage IDs: 255
- Previous / next: `None` / `None`
- Related evidence: `blk-155` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 264 · part 1 · excluded

- Input ID: `embed-2dfb647663feba6953a2ce326d3c80f18fb72d343fe8e9f25a1aedf98472d6b4`
- Source pages: 8
- Canonical block IDs: 264
- Source lineage IDs: 264
- Previous / next: `None` / `None`
- Related evidence: `blk-163` (child, explicit), `blk-168` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 266 · part 1 · excluded

- Input ID: `embed-511e6b3536f62f2e98b1da8e82bfe638f6fe12e4ac755171db712b47820af555`
- Source pages: 8
- Canonical block IDs: 266
- Source lineage IDs: 266
- Previous / next: `None` / `None`
- Related evidence: `blk-171` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 276 · part 1 · excluded

- Input ID: `embed-724e534f0fcb3374f42bdcaea9abcc10367f6f61615b2aa8683030227536f33d`
- Source pages: 9
- Canonical block IDs: 276
- Source lineage IDs: 276
- Previous / next: `None` / `None`
- Related evidence: `blk-180` (child, explicit), `blk-186` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 279 · part 1 · excluded

- Input ID: `embed-bb0a1397abfc4dd491bec8517315cb770362ac091850f0ccbac3e92f2f4b18bb`
- Source pages: 9
- Canonical block IDs: 279
- Source lineage IDs: 279
- Previous / next: `None` / `None`
- Related evidence: `blk-190` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 281 · part 1 · excluded

- Input ID: `embed-e08fc41372461547dceaf1adf432c07decbe859b0c202ed56a34d365f615d87b`
- Source pages: 9
- Canonical block IDs: 281
- Source lineage IDs: 281
- Previous / next: `None` / `None`
- Related evidence: `blk-193` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 288 · part 1 · excluded

- Input ID: `embed-e52d0acae693a590b64946c5fc297f858c3e277ba248f3f6a478439a845b942f`
- Source pages: 10
- Canonical block IDs: 288
- Source lineage IDs: 288
- Previous / next: `None` / `None`
- Related evidence: `blk-199` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 289 · part 1 · excluded

- Input ID: `embed-849bb16f9e04e3315889db2643b6d6ba82a6cd6c1f755174cc001fe030cc9992`
- Source pages: 10
- Canonical block IDs: 289
- Source lineage IDs: 289
- Previous / next: `None` / `None`
- Related evidence: `blk-201` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 300 · part 1 · excluded

- Input ID: `embed-153d2a104744de7604f6069701330cb941661341abde0bcad41c8af7280737ef`
- Source pages: 11
- Canonical block IDs: 300
- Source lineage IDs: 300
- Previous / next: `None` / `None`
- Related evidence: `blk-211` (child, explicit), `blk-213` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 352 · part 1 · excluded

- Input ID: `embed-a34e5c08226fdfce78adafefb1d7b17d49f56d150115f426898547597848f282`
- Source pages: 14
- Canonical block IDs: 352
- Source lineage IDs: 352
- Previous / next: `None` / `None`
- Related evidence: `blk-260` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 354 · part 1 · excluded

- Input ID: `embed-b599ca6b1cb3d8a955819a997e694dfb78a46aa52fdffaf652a1ce6f5fa0589f`
- Source pages: 14
- Canonical block IDs: 354
- Source lineage IDs: 354
- Previous / next: `None` / `None`
- Related evidence: `blk-263` (child, explicit), `blk-266` (child, explicit), `blk-273` (child, explicit), `blk-275` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 63 · part 1 · excluded

- Input ID: `embed-0cb2937c920556e9adcf6fc1431c0a6c5098cb08f67c02ca6c255b88baae6fef`
- Source pages: 14
- Canonical block IDs: 63
- Source lineage IDs: 63
- Previous / next: `None` / `None`
- Related evidence: `blk-269` (child, explicit), `blk-270` (child, explicit), `blk-271` (child, explicit), `blk-272` (child, explicit), `blk-266` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 358 · part 1 · excluded

- Input ID: `embed-7df6721368d2ac207e95a288188fd6fac7cb19f7646f9960cf1afce4e60f3d7d`
- Source pages: 15
- Canonical block IDs: 358
- Source lineage IDs: 358
- Previous / next: `None` / `None`
- Related evidence: `blk-278` (child, explicit), `blk-283` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 368 · part 1 · excluded

- Input ID: `embed-be66ae61b8fe2e5e6b0da6e7e850925832c127f9b5e543a976bb980a74cd38ec`
- Source pages: 15
- Canonical block IDs: 368
- Source lineage IDs: 368
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_list_consumed_by_repair
- Review flags: none

##### 371 · part 1 · excluded

- Input ID: `embed-38b2877bc603e2b876499143400764dd3dc2bee72360d630bbfe81c7d9dc4d6e`
- Source pages: 15
- Canonical block IDs: 371
- Source lineage IDs: 371
- Previous / next: `None` / `None`
- Related evidence: `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_list_consumed_by_repair
- Review flags: none

##### 373 · part 1 · excluded

- Input ID: `embed-a9d76a12e0f85d525da6d1e40973b373e31be2ed43ce606975e6a3f157a9cf73`
- Source pages: 15
- Canonical block IDs: 373
- Source lineage IDs: 373
- Previous / next: `None` / `None`
- Related evidence: `blk-297` (child, explicit), `blk-299` (child, explicit), `blk-301` (child, explicit), `blk-304` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 377 · part 1 · excluded

- Input ID: `embed-979c65bf21eccab856e8b4c5a1acd5acc659d1e8080ef04a6bc4910036918adc`
- Source pages: 16
- Canonical block IDs: 377
- Source lineage IDs: 377
- Previous / next: `None` / `None`
- Related evidence: `blk-307` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 402 · part 1 · excluded

- Input ID: `embed-62ddaeb9607083d6805fa26b6f94ea423d3bc728b036c4b4e6578d64af616473`
- Source pages: 16
- Canonical block IDs: 402
- Source lineage IDs: 402
- Previous / next: `None` / `None`
- Related evidence: `blk-327` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 411 · part 1 · excluded

- Input ID: `embed-143bbf4145a49884244402a407ff7085820f623761da8c791ef16022a598e171`
- Source pages: 17
- Canonical block IDs: 411
- Source lineage IDs: 411
- Previous / next: `None` / `None`
- Related evidence: `blk-335` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 417 · part 1 · excluded

- Input ID: `embed-5be23adea644eeae254b39d135406a86f4fbdfeebc535443fa5cabf6ecd27600`
- Source pages: 17
- Canonical block IDs: 417
- Source lineage IDs: 417
- Previous / next: `None` / `None`
- Related evidence: `blk-342` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 418 · part 1 · excluded

- Input ID: `embed-ecb7445ba2d71242118ef50b7829a61b1b79055bc4c431c740cf7156f37782e1`
- Source pages: 17
- Canonical block IDs: 418
- Source lineage IDs: 418
- Previous / next: `None` / `None`
- Related evidence: `blk-344` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 426 · part 1 · excluded

- Input ID: `embed-8b8a3c3b5dff7b3e5f2d1aed23c01148caa10585d09fe0f9172b64b8fdf098c0`
- Source pages: 18
- Canonical block IDs: 426
- Source lineage IDs: 426
- Previous / next: `None` / `None`
- Related evidence: `blk-351` (child, explicit), `blk-356` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 427 · part 1 · excluded

- Input ID: `embed-89343bca8f2456312b76526c7db6922003f682204f710e048956bde36ec0fdd7`
- Source pages: 18
- Canonical block IDs: 427
- Source lineage IDs: 427
- Previous / next: `None` / `None`
- Related evidence: `blk-358` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 435 · part 1 · excluded

- Input ID: `embed-2899ffee8a4427b9be54b3f4f8afc99190ed0b52d2532f6fbb61697c9f21ec4a`
- Source pages: 19
- Canonical block IDs: 435
- Source lineage IDs: 435
- Previous / next: `None` / `None`
- Related evidence: `blk-365` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 439 · part 1 · excluded

- Input ID: `embed-9447b6ab8c02a22624c3327e7e9883e3a561a52ba5da3173ad9b7995b4e2a464`
- Source pages: 19
- Canonical block IDs: 439
- Source lineage IDs: 439
- Previous / next: `None` / `None`
- Related evidence: `blk-368` (child, explicit), `blk-370` (child, explicit), `blk-371` (child, explicit), `blk-372` (child, explicit), `blk-373` (child, explicit), `blk-374` (child, explicit), `blk-375` (child, explicit), `blk-376` (child, explicit), `blk-377` (child, explicit), `blk-378` (child, explicit), `blk-379` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 441 · part 1 · excluded

- Input ID: `embed-b4338a52fa5f4fe79c84edb9eb693f0680d49c60b40fc3774fc1d1ff564e8033`
- Source pages: 19
- Canonical block IDs: 441
- Source lineage IDs: 441
- Previous / next: `None` / `None`
- Related evidence: `blk-381` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 455 · part 1 · excluded

- Input ID: `embed-711a1b34df73a1ee19ccddef4a4d9fef343edca1cf5ae009fd19873691f4d937`
- Source pages: 20
- Canonical block IDs: 455
- Source lineage IDs: 455
- Previous / next: `None` / `None`
- Related evidence: `blk-390` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 456 · part 1 · excluded

- Input ID: `embed-28063b24b40a65cd3aee0e434e683306d9ac01cb9dcb8c92c9383be1e707a943`
- Source pages: 20
- Canonical block IDs: 456
- Source lineage IDs: 456
- Previous / next: `None` / `None`
- Related evidence: `blk-392` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 458 · part 1 · excluded

- Input ID: `embed-746f1aec2db5237bc4f520b8d8455d9af0456981342f38ba9cee386edec78c95`
- Source pages: 20
- Canonical block IDs: 458
- Source lineage IDs: 458
- Previous / next: `None` / `None`
- Related evidence: `blk-395` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 467 · part 1 · excluded

- Input ID: `embed-cc7a4fc4a6b95676165033170df185365f9006096df347335d78183a7515007b`
- Source pages: 21
- Canonical block IDs: 467
- Source lineage IDs: 467
- Previous / next: `None` / `None`
- Related evidence: `blk-399` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

##### 468 · part 1 · excluded

- Input ID: `embed-12fcadb1e4a73896662323dac950e3516c6eba6631e05029c2c560229eb778a2`
- Source pages: 21
- Canonical block IDs: 468
- Source lineage IDs: 468
- Previous / next: `None` / `None`
- Related evidence: `blk-401` (child, explicit), `blk-403` (child, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: canonical_container
- Review flags: none

#### list item

##### blk-46 · part 1 · excluded

- Input ID: `embed-1263ba1143c0200b101adcb1a6a0c16ec3e91514fe79389c84316d65a92d314b`
- Source pages: 2
- Canonical block IDs: blk-46
- Source lineage IDs: blk-46
- Previous / next: `None` / `None`
- Related evidence: `91` (child, explicit), `161` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

##### blk-48 · part 1 · excluded

- Input ID: `embed-5a24737533105a8647f062fc147887f15a53453bcb442e6f40dbd1520859ed4d`
- Source pages: 2
- Canonical block IDs: blk-48
- Source lineage IDs: blk-48
- Previous / next: `None` / `None`
- Related evidence: `161` (parent_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: source_figure_component
- Review flags: none

#### table

##### table-229 · part 1 · eligible

- Input ID: `embed-3bddb8e19d9aaf575ae9dfae094be08a2660c1634cd6937764eb75da2085f827`
- Source pages: 6
- Canonical block IDs: table-229, 218
- Source lineage IDs: table-229, 218, 221, 220, 224, 223, 227, 226, 230, 229, 233, 232
- Previous / next: `None` / `None`
- Related evidence: `218` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 3282 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 1: A-MoD mostly outperforms MoD with standard routing and the isoFLOP baseline on ImageNet, both for 50% and 12.5% capacity.
Headers: [[{"colspan":1,"rowspan":2,"text":"Model"},{"colspan":1,"rowspan":2,"text":"Configuration"},{"colspan":2,"rowspan":1,"text":"C= 12.5%"},{"colspan":2,"rowspan":1,"text":"C= 50%"}],[{"colspan":1,"rowspan":1,"text":"FLOPs (G)"},{"colspan":1,"rowspan":1,"text":"Accuracy (%)"},{"colspan":1,"rowspan":1,"text":"FLOPs (G)"},{"colspan":1,"rowspan":1,"text":"Accuracy (%)"}]]

Row 1: [{"colspan":1,"rowspan":3,"text":"DeiT-Tiny"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"0.75"},{"colspan":1,"rowspan":1,"text":"67.4"},{"colspan":1,"rowspan":1,"text":"0.95"},{"colspan":1,"rowspan":1,"text":"71.1"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"0.71"},{"colspan":1,"rowspan":1,"text":"67.52"},{"colspan":1,"rowspan":1,"text":"0.92"},{"colspan":1,"rowspan":1,"text":"69.78"}]
Row 3: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"0.71"},{"colspan":1,"rowspan":1,"text":"69.76"},{"colspan":1,"rowspan":1,"text":"0.92"},{"colspan":1,"rowspan":1,"text":"71.8"}]
Row 4: [{"colspan":1,"rowspan":3,"text":"DeiT-Small"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"2.3"},{"colspan":1,"rowspan":1,"text":"73.53"},{"colspan":1,"rowspan":1,"text":"3.47"},{"colspan":1,"rowspan":1,"text":"78.04"}]
Row 5: [{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"2.6"},{"colspan":1,"rowspan":1,"text":"76.07"},{"colspan":1,"rowspan":1,"text":"3.42"},{"colspan":1,"rowspan":1,"text":"77.43"}]
Row 6: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"2.6"},{"colspan":1,"rowspan":1,"text":"76.98"},{"colspan":1,"rowspan":1,"text":"3.42"},{"colspan":1,"rowspan":1,"text":"78.66"}]
Row 7: [{"colspan":1,"rowspan":3,"text":"ViT-Base"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"8.8"},{"colspan":1,"rowspan":1,"text":"77.69"},{"colspan":1,"rowspan":1,"text":"13.21"},{"colspan":1,"rowspan":1,"text":"79.28"}]
Row 8: [{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"9.8"},{"colspan":1,"rowspan":1,"text":"78.49"},{"colspan":1,"rowspan":1,"text":"13.1"},{"colspan":1,"rowspan":1,"text":"79.5"}]
Row 9: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"9.8"},{"colspan":1,"rowspan":1,"text":"78.42"},{"colspan":1,"rowspan":1,"text":"13.1"},{"colspan":1,"rowspan":1,"text":"80.4"}]
Row 10: [{"colspan":1,"rowspan":3,"text":"ViT-Large"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"33.4"},{"colspan":1,"rowspan":1,"text":"77.64"},{"colspan":1,"rowspan":1,"text":"46.24"},{"colspan":1,"rowspan":1,"text":"80.28"}]
Row 11: [{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"34.5"},{"colspan":1,"rowspan":1,"text":"81.1"},{"colspan":1,"rowspan":1,"text":"45.92"},{"colspan":1,"rowspan":1,"text":"82.04"}]
Row 12: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"34.5"},{"colspan":1,"rowspan":1,"text":"81.37"},{"colspan":1,"rowspan":1,"text":"45.92"},{"colspan":1,"rowspan":1,"text":"82.82"}]
```


##### table-500 · part 1 · eligible

- Input ID: `embed-2ac2690187f5ba98b624299f651869900c05094c420b247854081033dbcc4dc8`
- Source pages: 14
- Canonical block IDs: table-500, 60
- Source lineage IDs: table-500, 60, 61
- Previous / next: `None` / `None`
- Related evidence: `60` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 718 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 2: Specifications of transformer-based models used in experiments
Headers: ["Model","Parameters (M)","FLOPS (G)"]

Row 1: [{"colspan":1,"rowspan":1,"text":"DeiT-Tiny"},{"colspan":1,"rowspan":1,"text":"5.72"},{"colspan":1,"rowspan":1,"text":"1.26"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"DeiT-Small"},{"colspan":1,"rowspan":1,"text":"22.05"},{"colspan":1,"rowspan":1,"text":"4.61"}]
Row 3: [{"colspan":1,"rowspan":1,"text":"ViT-Base"},{"colspan":1,"rowspan":1,"text":"86.57"},{"colspan":1,"rowspan":1,"text":"17.58"}]
Row 4: [{"colspan":1,"rowspan":1,"text":"ViT-Large"},{"colspan":1,"rowspan":1,"text":"304.72"},{"colspan":1,"rowspan":1,"text":"191.21"}]
```


##### table-523 · part 1 · eligible

- Input ID: `embed-66712f459c357d9f2c0cd21d7630129ded7d97282e47bb07d59e0495cad88861`
- Source pages: 15
- Canonical block IDs: table-523, blk-278
- Source lineage IDs: table-523, blk-278, 51, 53, 56, 58
- Previous / next: `None` / `None`
- Related evidence: `blk-278` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1457 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 3: A-MoD improves adaptation. Accuracy of MoD on ImageNet-1k, adapted from a pretrained checkpoint, without any training.
Headers: ["Model","Configuration","C = 50%","C = 12.5%"]

Row 1: [{"colspan":1,"rowspan":2,"text":"DeiT-Tiny"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"4.45"},{"colspan":1,"rowspan":1,"text":"0.42"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"52.6"},{"colspan":1,"rowspan":1,"text":"0.97"}]
Row 3: [{"colspan":1,"rowspan":2,"text":"DeiT-Small"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"0.23"},{"colspan":1,"rowspan":1,"text":"0.16"}]
Row 4: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"13.49"},{"colspan":1,"rowspan":1,"text":"0.35"}]
Row 5: [{"colspan":1,"rowspan":2,"text":"ViT-Base"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"69.91"},{"colspan":1,"rowspan":1,"text":"62.25"}]
Row 6: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"78.88"},{"colspan":1,"rowspan":1,"text":"66.62"}]
Row 7: [{"colspan":1,"rowspan":2,"text":"ViT-Large"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"0.43"},{"colspan":1,"rowspan":1,"text":"0.2"}]
Row 8: [{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"49.06"},{"colspan":1,"rowspan":1,"text":"6.03"}]
```


##### table-533 · part 1 · eligible

- Input ID: `embed-d5f289aa763dfe27826f50641ec0b0c145de044fbba061057e411ac87d895447`
- Source pages: 15
- Canonical block IDs: table-533, blk-283
- Source lineage IDs: table-533, blk-283, 362, 361, 365, 364, blk-289, blk-290, 367, blk-293, blk-294, 370
- Previous / next: `None` / `None`
- Related evidence: `blk-283` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2966 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 4: Top-1 accuracy for MoD models with 12.5% capacity, compared with isoFLOP baselines.
Headers: ["Model","FLOPS (G)","Configuration","Cars","Flowers","Pets"]

Row 1: [{"colspan":1,"rowspan":3,"text":"DeiT-Tiny"},{"colspan":1,"rowspan":1,"text":"0.746"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"85.09"},{"colspan":1,"rowspan":1,"text":"90.73"},{"colspan":1,"rowspan":1,"text":"85.3"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"0.709"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"75.77"},{"colspan":1,"rowspan":1,"text":"81.39"},{"colspan":1,"rowspan":1,"text":"84.05"}]
Row 3: [{"colspan":1,"rowspan":1,"text":"0.709"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"78.32"},{"colspan":1,"rowspan":1,"text":"82.82"},{"colspan":1,"rowspan":1,"text":"84.68"}]
Row 4: [{"colspan":1,"rowspan":3,"text":"DeiT-Small"},{"colspan":1,"rowspan":1,"text":"2.333"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"89.88"},{"colspan":1,"rowspan":1,"text":"90.97"},{"colspan":1,"rowspan":1,"text":"86.42"}]
Row 5: [{"colspan":1,"rowspan":1,"text":"2.592"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"85.36"},{"colspan":1,"rowspan":1,"text":"88.46"},{"colspan":1,"rowspan":1,"text":"86.04"}]
Row 6: [{"colspan":1,"rowspan":1,"text":"2.591"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"86.39"},{"colspan":1,"rowspan":1,"text":"89.44"},{"colspan":1,"rowspan":1,"text":"89.58"}]
Row 7: [{"colspan":1,"rowspan":3,"text":"ViT-Base"},{"colspan":1,"rowspan":1,"text":"8.849"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"91.57"},{"colspan":1,"rowspan":1,"text":"92.29"},{"colspan":1,"rowspan":1,"text":"88.98"}]
Row 8: [{"colspan":1,"rowspan":1,"text":"9.876"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"89.8"},{"colspan":1,"rowspan":1,"text":"92.87"},{"colspan":1,"rowspan":1,"text":"92.85"}]
Row 9: [{"colspan":1,"rowspan":1,"text":"9.875"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"89.26"},{"colspan":1,"rowspan":1,"text":"91.77"},{"colspan":1,"rowspan":1,"text":"92.61"}]
Row 10: [{"colspan":1,"rowspan":3,"text":"ViT-Large"},{"colspan":1,"rowspan":1,"text":"33.439"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"92.97"},{"colspan":1,"rowspan":1,"text":"97.7"},{"colspan":1,"rowspan":1,"text":"92.3"}]
Row 11: [{"colspan":1,"rowspan":1,"text":"34.523"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"90.87"},{"colspan":1,"rowspan":1,"text":"95.85"},{"colspan":1,"rowspan":1,"text":"89.1"}]
Row 12: [{"colspan":1,"rowspan":1,"text":"34.52"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"91.39"},{"colspan":1,"rowspan":1,"text":"96.66"},{"colspan":1,"rowspan":1,"text":"88.4"}]
```


##### table-575 · part 1 · eligible

- Input ID: `embed-47590c5fa208b4450efd6b1336cc4e3279d1b7f3fab23446957e892277e494de`
- Source pages: 16
- Canonical block IDs: table-575, blk-307
- Source lineage IDs: table-575, blk-307, 381, 380, 384, 383, 387, 386, 390, 389
- Previous / next: `None` / `None`
- Related evidence: `blk-307` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 2958 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 5: Top-1 accuracy for MoD models with 50% capacity, compared with isoFLOP baselines.
Headers: ["Model","FLOPS (G)","Configuration","Cars","Flowers","Pets"]

Row 1: [{"colspan":1,"rowspan":3,"text":"DeiT-Tiny"},{"colspan":1,"rowspan":1,"text":"0.951"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"88.22"},{"colspan":1,"rowspan":1,"text":"93.42"},{"colspan":1,"rowspan":1,"text":"87.84"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"0.927"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"83.98"},{"colspan":1,"rowspan":1,"text":"87.82"},{"colspan":1,"rowspan":1,"text":"86.94"}]
Row 3: [{"colspan":1,"rowspan":1,"text":"0.927"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"86.9"},{"colspan":1,"rowspan":1,"text":"89.75"},{"colspan":1,"rowspan":1,"text":"87.92"}]
Row 4: [{"colspan":1,"rowspan":3,"text":"DeiT-Small"},{"colspan":1,"rowspan":1,"text":"3.47"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"91.97"},{"colspan":1,"rowspan":1,"text":"94.6"},{"colspan":1,"rowspan":1,"text":"87.84"}]
Row 5: [{"colspan":1,"rowspan":1,"text":"3.42"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"89.58"},{"colspan":1,"rowspan":1,"text":"91"},{"colspan":1,"rowspan":1,"text":"91.36"}]
Row 6: [{"colspan":1,"rowspan":1,"text":"3.42"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"90.10"},{"colspan":1,"rowspan":1,"text":"91.8"},{"colspan":1,"rowspan":1,"text":"92.12"}]
Row 7: [{"colspan":1,"rowspan":3,"text":"ViT-Base"},{"colspan":1,"rowspan":1,"text":"13.216"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"92.61"},{"colspan":1,"rowspan":1,"text":"96"},{"colspan":1,"rowspan":1,"text":"92.64"}]
Row 8: [{"colspan":1,"rowspan":1,"text":"13.105"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"91.18"},{"colspan":1,"rowspan":1,"text":"93.62"},{"colspan":1,"rowspan":1,"text":"92.72"}]
Row 9: [{"colspan":1,"rowspan":1,"text":"13.104"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"91.15"},{"colspan":1,"rowspan":1,"text":"93.08"},{"colspan":1,"rowspan":1,"text":"93.21"}]
Row 10: [{"colspan":1,"rowspan":3,"text":"ViT-Large"},{"colspan":1,"rowspan":1,"text":"46.241"},{"colspan":1,"rowspan":1,"text":"isoFLOP"},{"colspan":1,"rowspan":1,"text":"93.17"},{"colspan":1,"rowspan":1,"text":"96.13"},{"colspan":1,"rowspan":1,"text":"92.8"}]
Row 11: [{"colspan":1,"rowspan":1,"text":"45.927"},{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"92"},{"colspan":1,"rowspan":1,"text":"95.69"},{"colspan":1,"rowspan":1,"text":"89.67"}]
Row 12: [{"colspan":1,"rowspan":1,"text":"45.925"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"91.95"},{"colspan":1,"rowspan":1,"text":"96.56"},{"colspan":1,"rowspan":1,"text":"90.37"}]
```


##### table-705 · part 1 · eligible

- Input ID: `embed-3b85a9876041c00ca4067c4d098c9e00fe80070fafa0474532bb3d7990b56f94`
- Source pages: 19
- Canonical block IDs: table-705, blk-381
- Source lineage IDs: table-705, blk-381, 443, 445, 447, 448
- Previous / next: `None` / `None`
- Related evidence: `blk-381` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 1390 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 6: Comparison with other token-pruning and merging methods (* denotes training with distillation).
Headers: ["Model","Method","Top-1 Acc (%)","FLOPs (G)"]

Row 1: [{"colspan":1,"rowspan":4,"text":"DeiT-T"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"71.8"},{"colspan":1,"rowspan":1,"text":"0.9"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"A-ViT"},{"colspan":1,"rowspan":1,"text":"71.0"},{"colspan":1,"rowspan":1,"text":"0.8"}]
Row 3: [{"colspan":1,"rowspan":1,"text":"Dynamic ViT"},{"colspan":1,"rowspan":1,"text":"70.9"},{"colspan":1,"rowspan":1,"text":"0.9"}]
Row 4: [{"colspan":1,"rowspan":1,"text":"ToMe (with distillation)"},{"colspan":1,"rowspan":1,"text":"71.69*"},{"colspan":1,"rowspan":1,"text":"0.93"}]
Row 5: [{"colspan":1,"rowspan":4,"text":"DeiT-S"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"78.66"},{"colspan":1,"rowspan":1,"text":"3.42"}]
Row 6: [{"colspan":1,"rowspan":1,"text":"A-ViT"},{"colspan":1,"rowspan":1,"text":"78.6"},{"colspan":1,"rowspan":1,"text":"3.6"}]
Row 7: [{"colspan":1,"rowspan":1,"text":"Dynamic ViT"},{"colspan":1,"rowspan":1,"text":"78.3"},{"colspan":1,"rowspan":1,"text":"3.4"}]
Row 8: [{"colspan":1,"rowspan":1,"text":"ToMe (with distillation)"},{"colspan":1,"rowspan":1,"text":"79.68*"},{"colspan":1,"rowspan":1,"text":"3.43"}]
```


##### table-730 · part 1 · eligible

- Input ID: `embed-c0eb15e885a6e69a5e396ee0886ed4a14a9812b72934c8dac262c2ed45cbdef5`
- Source pages: 20
- Canonical block IDs: table-730, blk-395
- Source lineage IDs: table-730, blk-395, 460
- Previous / next: `None` / `None`
- Related evidence: `blk-395` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 485 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 7: Comparison of A-MoD (70% capacity) with the vanilla DeiT-S baseline which has more FLOPs.
Headers: ["Model","FLOPs (G)","Top-1 Accuracy (%)"]

Row 1: [{"colspan":1,"rowspan":1,"text":"DeiT-S Baseline"},{"colspan":1,"rowspan":1,"text":"4.6"},{"colspan":1,"rowspan":1,"text":"79.6"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"A-MoD (C = 70%)"},{"colspan":1,"rowspan":1,"text":"3.8"},{"colspan":1,"rowspan":1,"text":"79.63"}]
```


##### table-749 · part 1 · eligible

- Input ID: `embed-05918518f00753f790a391ce5a160bbff04d46a298cd54ac3200d06510e8fa72`
- Source pages: 22
- Canonical block IDs: table-749, 472
- Source lineage IDs: table-749, 472, 475, 478, 477
- Previous / next: `None` / `None`
- Related evidence: `472` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 716 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 8: Training from scratch comparison for A-MoD and MoD on ImageNet-1k.
Headers: ["Model","Training Epochs","Method","Accuracy (%)"]

Row 1: [{"colspan":1,"rowspan":2,"text":"DeiT-S"},{"colspan":1,"rowspan":2,"text":"300"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"76.63"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"75.90"}]
Row 3: [{"colspan":1,"rowspan":2,"text":"ViT-Base"},{"colspan":1,"rowspan":2,"text":"160"},{"colspan":1,"rowspan":1,"text":"A-MoD"},{"colspan":1,"rowspan":1,"text":"73.66"}]
Row 4: [{"colspan":1,"rowspan":1,"text":"MoD"},{"colspan":1,"rowspan":1,"text":"72.47"}]
```


##### table-757 · part 1 · eligible

- Input ID: `embed-801ffddc42521f4e1ea310eab8682fc94e0ed0aadb1045719021a8983f85f5d0`
- Source pages: 22
- Canonical block IDs: table-757, 480
- Source lineage IDs: table-757, 480, 482, 484
- Previous / next: `None` / `None`
- Related evidence: `480` (caption_id, explicit), `93` (section, explicit)
- Asset references: none
- UTF-8 bytes: 758 / 4096
- Exclusion reason: none
- Review flags: none

```text
ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING
Table 9: Comparison of mAP and FLOPs across DETR MOD, DETR A-MoD, and DETR-Baseline.
Headers: ["Model","MoD, C=50%","A-MoD, C=50%","Baseline"]

Row 1: [{"colspan":1,"rowspan":1,"text":"mAP"},{"colspan":1,"rowspan":1,"text":"39.6%"},{"colspan":1,"rowspan":1,"text":"38.6%"},{"colspan":1,"rowspan":1,"text":"39.9%"}]
Row 2: [{"colspan":1,"rowspan":1,"text":"FLOPs(G) (Total)"},{"colspan":1,"rowspan":1,"text":"83.2"},{"colspan":1,"rowspan":1,"text":"83.2"},{"colspan":1,"rowspan":1,"text":"86.56"}]
Row 3: [{"colspan":1,"rowspan":1,"text":"FLOPs(G) (Transformer Encoder/Decoder)"},{"colspan":1,"rowspan":1,"text":"7.747"},{"colspan":1,"rowspan":1,"text":"7.745"},{"colspan":1,"rowspan":1,"text":"10.745"}]
```


### Document root

#### sidenote

##### 102 · part 1 · excluded

- Input ID: `embed-103a75d4fd69823d42d657a44e60fd6be714f4d99e617a54593698a166c7cca0`
- Source pages: 1
- Canonical block IDs: 102
- Source lineage IDs: 102
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 0 / 4096
- Exclusion reason: unsupported_evidence_type
- Review flags: none

