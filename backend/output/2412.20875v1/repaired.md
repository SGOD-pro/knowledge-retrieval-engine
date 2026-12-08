arXiv:2412.20875v1 [cs.CV] 30 Dec 2024

# ATTENTION IS ALL YOU NEED FOR MIXTURE-OFDEPTHS ROUTING

Advait Gadhikar1, 2 , Souptik Majumdar1, 3 , Niclas Popp1 Piyapat Saranrittichai1, Martin Rapp1, Lukas Schott1, 1Bosch Center for Artificial Intelligence, Renningen, Germany 2CISPA Helmholtz Center for Information Security, Saarbr¨ucken, Germany 3University of Stuttgart, Stuttgart, Germany 3University of T¨ubingen, T¨ubingen, Germany {advait.gadhikar@cispa.de, st184540@stud.uni-stuttgart.de}

ABSTRACT

Advancements in deep learning are driven by training models with increasingly larger numbers of parameters, which in turn heightens the computational demands. To address this issue, Mixture-of-Depths (MoD) models have been proposed to dynamically assign computations only to the most relevant parts of the inputs, thereby enabling the deployment of large-parameter models with high efficiency during inference and training. These MoD models utilize a routing mechanism to determine which tokens should be processed by a layer, or skipped. However, conventional MoD models employ additional network layers specifically for the routing which are difficult to train, and add complexity and deployment overhead to the model. In this paper, we introduce a novel attention-based routing mechanism A-MoD that leverages the existing attention map of the preceding layer for routing decisions within the current layer. Compared to standard routing, A-MoD allows for more efficient training as it introduces no additional trainable parameters and can be easily adapted from pre-trained transformer models. Furthermore, it can increase the performance of the MoD model. For instance, we observe up to 2% higher accuracy on ImageNet compared to standard routing and isoFLOP ViT baselines. Furthermore, A-MoD improves the MoD training convergence, leading to up to 2× faster transfer learning.

1 INTRODUCTION

Increasing the model size has enabled transformer-based deep learning models to achieve state-ofthe-art performance across various domains, including computer vision (Dosovitskiy et al., 2021) and natural language processing (Hoffmann et al., 2022; Kaplan et al., 2020) – even unlocking emergent capabilities (Wei et al., 2022). However, the computational costs of these large models present significant challenges (Thompson et al., 2020). Therefore, reaching a Pareto-optimal model to maximize both efficiency and performance is crucial (see Fig. 1).

Jacobs et al. (1991) originally introduced conditional computation via mixture of experts, laying the foundations to increase model sizes while maintaining FLOPs, by dynamically activating only a subset of the model parameters, termed experts, conditioned on the input. This principle allowed scaling towards outrageously large networks (Shazeer et al., 2016) and is leveraged at the forefront of current Large Language Models (LLMs) (Jiang et al., 2024).

Compared to standard deep learning models Dosovitskiy et al. (2021); Wang et al. (2024); He et al. (2016), dynamic models have received less research attention and are often not yet competitive on the Pareto front of performance and runtime on standard GPU architectures. Here, we focus on further advancing the field of dynamic compute.

Recently, Raposo et al. (2024) introduced Mixture-of-Depths (MoD) as a variant of mixture of experts. In MoD models, the computational costs are dynamically reduced by processing only a subset of tokens in a layer while the remaining tokens skip the layer (see Fig. 2a). Compared

![](https://kre-holdout-fixture.s3.amazonaws.com/2412/01.png)

> **Image description (AI-generated):** The vertical axis is Accuracy (%) and the horizontal axis is FLOPs (GFLOPs).

Figure 1: Accuracy vs FLOPs Pareto-curve for A-MoD in comparison with MoD and ISOFlop models on ImageNet-1k.

Figure 2: MoD model (a) with standard routing (b) vs. our A-MoD attention routing (c).

> Figure labels: MLP; MHSA; MoD Block; or; Router; Tokens; MLP; Previous Block; Attn. Maps; MHSA; (a) MoD Model; Routing Scores; Additional Trainable Layer(s); ... Tokens; (b) Standard Routing; (as in Raposo et al. (2024)); (c) A-MoD (ours); Routing Scores; Reduce Avg.; Prev. Attention Maps

to baselines with equivalent FLOPs, MoDs can perform favorably on language tasks. A crucial component of MoD is its router, which receives tokens as inputs and, given a user-defined capacity, determines which tokens should enter or skip a layer. The router usually consists of a linear layer that is jointly trained along with the model (Fig. 2b).

The routing mechanisms heavily influence the model performance for several reasons. First, routing introduces noise into the training process, as the routing is a discrete decision and is often performed at multiple layers and per token. Second, routers depend on additional layers, and hence, need to be trained from scratch when adapting a vanilla pretrained model to an MoD model. Lastly, the router adds a small computational overhead to the sparsified model.

Hence, in this paper, we ask and address the question: Can we improve the routing mechanism in MoD models based on information that is already available within the model, instead of using additional trainable parameters within the router? We find the answer to our question in the attention mechanism of commonly used transformer architectures (Vaswani et al., 2017; Dosovitskiy et al., 2021).

We assume that the attention maps can be used to estimate the importance of a token, by averaging its interaction with other tokens. Based on that, we propose to aggregate the information in the attention maps and use it as an importance measure for token routing in MoD. We call our method attention routing for MoD: A-MoD (Fig. 2c). We find that A-MoD can outperform standard routing in MoD networks across a range of model sizes and tasks consistently (as shown in Fig. 1). Not only is our A-MoD parameter-free, but it can also be applied to adapt off-the-shelf pretrained transformer models to MoDs with almost no additional training. We further validate our method empirically and show that routing scores computed by A-MoD are better correlated with token importance estimates compared to routing scores from standard routers.

This paper presents a significant advancement in the application of MoD to the visual domain.Our primary contributions are:

- • We find that MoD is not only viable but also advantageous for visual tasks, providing empirical evidence that it can outperform traditional models in terms of both FLOPs and performance.
- • We introduce A-MoD, a parameter-free routing method for MoDs based on the attention maps to compute token importance.
- • We demonstrate that A-MoD outperforms a standard router across a range of datasets for MoDs on finetuning and transfer learning. In the case of transfer learning, A-MoD exhibits faster convergence of MoD models transferred from a dense pretrained model.
- • Compared to standard MoD, A-MoD consistently selects important tokens, and routing decisions correlate with leave-one-out token importance that is estimated by removing tokens.


- 2 RELATED WORK


Attention Maps The attention mechanism (Bahdanau, 2014) enables models to learn long-range dependencies within sequences with a constant number of operations. Transformers (Vaswani et al.,

- 2017) leverage the attention mechanism in the language domain and have become a de facto standard model. Dosovitskiy et al. (2021) further adapted transformers to the vision domain by treating image patches as tokens, introducing the vision transformer (ViT). For images, attention maps have been shown to focus on key areas such as objects in the image (Carion et al., 2020a; Jetley et al.,
- 2018). In this paper, we utilize this property for effective routing of tokens within neural networks. Furthermore, we use the Data-efficient image Transformers DeiT-T and DeiT-S (Touvron et al.,


2021) instead of vanilla ViT-T and ViT-S models, as small ViTs do not generalize well when trained on smaller datasets (Dosovitskiy et al., 2021).

Mixture of Experts and Mixture-of-Depths Since their introduction over three decades ago (Jacobs et al., 1991; Jordan & Jacobs, 1993), Mixture of Experts (MoE) have been applied to various model types. Shazeer et al. (2016) introduced MoEs to scale transformer architectures (Ludziejewski et al., 2024). Subsequently, MoEs have achieved extensive empirical success across vision and language tasks (Puigcerver et al., 2024; Jain et al., 2024; Fedus et al., 2022a; Riquelme et al., 2021). One of the main challenges when training MoE networks is training instability (Zoph et al., 2022; Fedus et al., 2022b). Raposo et al. (2024) recently introduced the Mixture-of-Depths (MoD) architecture, where each transformer block processes only a subset of tokens, achieving a favorable compute-performance trade-off compared to large transformer models. Liang et al. (2022) also induce sparsity by fusing tokens together without entirely skipping tokens. In their current form, both MoEs and MoDs use dedicated routing networks that decide which components of the overall network process which tokens. The difference between MoEs and MoDs is that an MoE model comprises several distinct experts that independently process the tokens. In contrast, an MoD model only chooses between two experts per layer one of which is the layer itself and the other an identity function, see Fig. 2.

Routing Methods Routing mechanisms are required for most conditional computation blocks (Cai et al., 2024). In MoE models for transformers, the purpose of the router is to match tokens to experts such that performance is maximized. In case of models with a single expert such as Switch Transformers (Fedus et al., 2022b) or MoD, routers decide whether a token will benefit from processing by the expert or will be skipped. Various methods (Liu et al., 2024) have been proposed such as learned routers (Shazeer et al., 2016) with token choice or expert choice routing (Zhou et al., 2022), solving a linear program to match tokens to experts (Lewis et al., 2021), hashing inputs to match experts (Roller et al., 2021) or using reinforcement learning to make routing decisions (Clark et al., 2022; Bengio et al., 2015; 2013). Explicitly learning the routers is the current state-of-the-art that

outperforms other methods in most cases (Dikkala et al., 2023). However, this approach mainly proves effective with a larger number of routing parameters and is prone to training instabilities (Ramachandran & Le, 2019). Thus, training routers that consistently lead to strong performance remains an open problem.

Our work focuses on improving the MoD architecture. We propose a novel routing mechanism, based on attention maps, thereby eliminating the need for a standard router. The tokens are routed in a parameter-free manner without any extra computational overhead.

- 3 METHOD


In this section, we explain the Mixture-of-Depths (MoD) architecture and introduce our attentionbased MoD routing algorithm, A-MoD, that can be employed to improve its routing.

- 3.1 MIXTURE-OF-DEPTHS

Our work focuses on Vision Transformers (Dosovitskiy et al., 2021; Touvron et al., 2021). Here, given an input in terms of tokens X, the output predictions are calculated by a model f(X;Θ) consisting of L Transformer blocks parameterized by a set of learnable weights Θ. Each transformer block includes a Multi-Head Self-Attention (MHSA) with H heads, followed by a two-layers fullyconnected network with GeLU activations (MLP).

In MoD, Raposo et al. (2024) introduce a variation of transformer-based architectures with the assumption that individual tokens require varying amounts of compute within a model. In particular, MoD layers only process a subset of selected important tokens, while the remaining tokens skip the layer. Empirically, this procedure can improve the performance over a vanilla ViT with a comparable compute budget.

Whether or not tokens skip a layer is determined by token importance scores estimated by a routing algorithm. Conventionally, standard routing computes these importance scores with additional layers (see Section 3.2). In contrast, our A-MoD computes the scores directly from the attention maps of previous layers without the need of additional parameters (see Section 3.3).

- 3.2 STANDARD ROUTING

Considering a single MoD layer, the standard approach to compute the importance scores of input tokens requires an additional router network, as shown in Figure 2b. Typically, a router is a linear layer that projects a token vector to a scalar representing its importance score (as introduced by Raposo et al. (2024)). Formally, we consider the l-th transformer layer fl(Xl−1;θl) parameterized by a set of parameters θl with an input Xl−1 = xl1−1;xl2−1;...;xlN−1 ∈ RN×d representing a token sequence of length N. Now, we can estimate token importance scores as:

ri = (Xl−1Wrl )i, (1)

where Wrl ∈ Rd×1 is the parameter of the additional linear routing network. These tokens will be skipped or processed based on their scores as per the equation below:

xli =

rifl Xl−1 i + xli−1 if ri ≥ Pβ(Rl) xil−1 else

(2)

Here, Pβ(Rl) denotes the β-th percentile of all token importance scores Rl. β can be defined in terms of the capacity C as β := 1 − NC , where C ∈ (0,1) is the capacity for the MoD layer. To learn the token importance scores during backpropagation, the output of the transformer layer is multiplied by the importance scores ri, such that it can receive a non-zero gradient.

- 3.3 ATTENTION ROUTING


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

We note that, for A-MoD, we do not multiply the token scores ri by the output, as the attention maps are already learnable in the previous layer. This preserves the original token output, promoting faster training when adapting from a vanilla pretrained checkpoint. We also tried a variation with multiplying ri, but this did not lead to performance improvements and, therefore, was removed in the favor of simplicity. For standard routing in Equation 2, this multiplication term is required to properly calculate the gradient of the router parameters. In contrast, A-MoD removes the parameters of the router and thereby enables easier post-hoc adaptation of MoDs and eliminates training instabilities of routing scores.

- 4 EXPERIMENTS


- 4.1 TRAINING SETUP AND OVERVIEW


In our experiments, we systematically evaluate A-MoD and empirically demonstrate its benefits over standard routing for MoDs. We perform evaluations across a range of model architectures and multiple image classification tasks. In each experiment, we train a MoD, adapted from a vanilla pretrained transformer model. We conduct experiments on both finetuning the adapted MoD model on the same dataset used for training the vanilla pretrained transformer model and transfer learning on different datasets.

Training setup We evaluate A-MoD across four vision transformer architectures of varying sizes: DeiT-Tiny, DeiT-Small (Touvron et al., 2021), ViT-Base and ViT-Large (Dosovitskiy et al., 2021). Each MoD architecture is adapted from a vanilla pretrained checkpoint on ImageNet-1k (Russakovsky et al., 2015). Starting from this checkpoint, we train the MoD models with 50% and 12.5% capacity as described in Eq. (5), i.e., 50% and 12.5% tokens are processed in each MoD layer, respectively. Following Raposo et al. (2024), we alternate between MoD layers and dense layers in our MoD architecture i.e. every second layer is an MoD layer. We also analyze the effect of placing MoD layers only in the later layers of the model in Section 4.5.

Finetuning We finetune the MoD models on ImageNet-1k. For each case, we compare our A-MoD to standard routing. We also compare both MoD variants to an isoFLOP vanilla vision transformer. This isoFLOP model is obtained by appropriately reducing the number of layers of the original model to match the number of FLOPs of its MoD counterpart. Only reducing the layers still allows the isoFLOP model to benefit from the weights of the pretrained checkpoint. Each model is trained

Table 1: A-MoD mostly outperforms MoD with standard routing and the isoFLOP baseline on ImageNet, both for 50% and 12.5% capacity.

<table>
<thead><tr><th rowspan="2">Model</th><th rowspan="2">Configuration</th><th colspan="2">C= 12.5%</th><th colspan="2">C= 50%</th></tr>
<tr><th>FLOPs (G)</th><th>Accuracy (%)</th><th>FLOPs (G)</th><th>Accuracy (%)</th></tr></thead>
<tbody>
<tr><td rowspan="3">DeiT-Tiny</td><td>isoFLOP</td><td>0.75</td><td>67.4</td><td>0.95</td><td>71.1</td></tr>
<tr><td>MoD</td><td>0.71</td><td>67.52</td><td>0.92</td><td>69.78</td></tr>
<tr><td>A-MoD</td><td>0.71</td><td>69.76</td><td>0.92</td><td>71.8</td></tr>
<tr><td rowspan="3">DeiT-Small</td><td>isoFLOP</td><td>2.3</td><td>73.53</td><td>3.47</td><td>78.04</td></tr>
<tr><td>MoD</td><td>2.6</td><td>76.07</td><td>3.42</td><td>77.43</td></tr>
<tr><td>A-MoD</td><td>2.6</td><td>76.98</td><td>3.42</td><td>78.66</td></tr>
<tr><td rowspan="3">ViT-Base</td><td>isoFLOP</td><td>8.8</td><td>77.69</td><td>13.21</td><td>79.28</td></tr>
<tr><td>MoD</td><td>9.8</td><td>78.49</td><td>13.1</td><td>79.5</td></tr>
<tr><td>A-MoD</td><td>9.8</td><td>78.42</td><td>13.1</td><td>80.4</td></tr>
<tr><td rowspan="3">ViT-Large</td><td>isoFLOP</td><td>33.4</td><td>77.64</td><td>46.24</td><td>80.28</td></tr>
<tr><td>MoD</td><td>34.5</td><td>81.1</td><td>45.92</td><td>82.04</td></tr>
<tr><td>A-MoD</td><td>34.5</td><td>81.37</td><td>45.92</td><td>82.82</td></tr>
</tbody>
</table>

with the AdamW optimizer (Loshchilov & Hutter, 2017) for 100 epochs using a batch size of 128 and a learning rate of 1e − 5 with a linear warmup followed by cosine annealing. We identify this learning rate schedule after performing a sweep as shown in Figs. 12(a), 12(b) and 13 in the Appendix.

Transfer learning To further investigate the benefits of A-MoD, we perform transfer learning for image classification on the smaller Stanford Cars (Krause et al., 2013), Oxford Pets (Parkhi et al., 2012) and Flowers102 (Nilsback & Zisserman, 2008) datasets. Here, each model is trained with SGD for 200 epochs, a batch size of 64 and learning rate 0.01 with cosine annealing.

Token importance Finally, we conduct a comparison between the routing scores computed by standard routing and A-MoD, with a reference score that measures the importance of each token. This analysis enables us to further distinguish the benefits of A-MoD. We use a leave-one-out method (Hastie et al., 2009) to estimate the token importance. In particular, we measure the change in the loss of the model if a certain token is removed at an MoD layer. This allows us to assign a reference importance score to each token in each MoD layer, for every input image. We then correlate this with the our routing weights for each MoD layer and token, both, for our attention-based routing and standard routing. Overall, not only does A-MoD choose visually relevant tokens, but the routing scores also correlate strongly with the leave-one-out token importance.

- 4.2 A-MoD IMPROVES PERFORMANCE FOR FINETUNING


For finetining, we train each MoD model on ImageNet. Across all our considered vision transformer models (ranging from 5M to 300M parameters), A-MoD mostly outperforms standard routing. Results for MoDs with 50% and 12.5% capacity are presented in Table 1. Through the training curves presented In Fig. 3 for 50% capacity and Fig. 9 for 12.5% capacity in the Appendix we highlight that A-MoD converges faster.

For the DeiT-Tiny model with 50% capacity (see Fig. 3(a)), A-MoD outperforms MoD by more than 2% and by 1% on the other larger models. Similarly, for 12.5% capacity, A-MoD outperforms standard routing on both DeiT-Tiny and Small and is on par for the larger variants. While A-MoD is marginally worse for the ViT-Base model for 12.5% capacity, it requires fewer epochs to converge

- as shown in the convergence plots in Fig. 9(c) (in the Appendix) and already achieves this peak
- at the 20-th epoch. Overall, Table 1 along with the training curves in Fig. 3 confirm that A-MoD can outperform MoDs with standard routing as well as isoFLOP baselines. Specifically, A-MoD has larger performance improvements for the smaller DeiT-Tiny and DeiT-Small and enables faster convergence across all models.


Figure 3: A-MoD achieves better performance and faster convergence on ImageNet-1k. Finetuning with A-MoD: Results comparing A-MoD with standard routing and isoFLOP baselines with 50% capacity on ImageNet.

> Figure labels: (a) DeiT-T (b) DeiT-S (c) ViT-B (d) ViT-L


Adapting from pretrained checkpoints As described in Eq. (5), A-MoD can compute routing scores solely based on the attention maps and it does not multiply the output of each MoD block with the routing score, thus mostly conserving the token output. Both properties allow A-MoD finetuned from a pretrained checkpoint with attention routing to converge with minimal training. Fig. 3 illustrates that A-MoD enables much faster convergence, greatly reducing the required training time compared to standard routing. In some cases, A-MoD can achieve reasonable accuracy without any training. This is exemplified in Fig. 3(c), where A-MoD achieves 78% accuracy without any training. All accuracies of MoDs adapted from a pretrained checkpoint without training are reported in Table 3 in the Appendix and highlight that A-MoD always starts from a higher accuracy than standard routing. This is possible as the model estimates the least important tokens using the already learned attention maps, such that final accuracy is minimally affected as further substantiated in Section 4.4. In contrast, standard routing multiplies layer outputs by the routing scores and needs to learn routing from scratch, as it is based on additional layers. These factors result in slower convergence.

Multiplying routing scores to output in A-MoD In Fig. 11 in the Appendix, we compare A-MoD with a modification that multiplies the output of the MoD block with the attention routing score to verify if A-MoD benefits from an additional learned gradient like standard routing, i.e., using Eq. (2) instead of Eq. (5). However, multiplying the routing scores to the output for A-MoD, instead, worsens accuracy of the adapted MoD model without any training and slightly slows down convergence.

Learning rate stability analysis To investigate the stability of our training with respect to the learning rate for A-MoD and MoD, we perform a sweep over various learning rates and track the performance. We find that for all tested individual learning rates, A-MoD outperforms MoD, see Fig. 13.

- 4.3 FASTER CONVERGENCE WITH A-MoD ON TRANSFER LEARNING


We now investigate A-MoD for transfer learning tasks from ImageNet-1k to three smaller image classification datasets: OxfordIIT-Pets, Stanford Cars and Flower102. These tasks pose a challenge

- as the pretrained model must adapt to a MoD architecture with reduced capacity while training on limited data. Fig. 4 reports the accuracy curves for A-MoD in comparison with MoD on Flower102 datasets. Results for Stanford Cars and OxfordIIIT-Pets datasets are provided in Fig. 10 in the Appendix.


Across all datasets and model architectures, we find that A-MoD converges faster in comparison to standard routing while outperforming standard routing in most cases. We analyze convergence by measuring the number of epochs required for either model to reach within 2% of its peak accuracy. The black dotted lines in Fig. 4 and Fig. 10 help visualize this convergence for both A-MoD and standard routing. For ViT-Large on Flowers, (see Fig. 4(d)), A-MoD reaches 94.5% accuracy in the 35-th epochs, while standard routing requires 100-th epochs to reach the same value. Similarly, in case of DeiT-S on Pets, (see Fig. 10(f) in the Appendix), A-MoD reaches 90% accuracy, in 25 epochs while standard routing takes 70 epochs to reach the same accuracy, enabling a ∼ 2× speed up. These observations are consistent across architectures and datasets and highlight the effectiveness of A-MoD to transfer MoD models from pretrained checkpoints.

Figure 4: A-MoD converges faster across different datasets Transfer learning with A-MoD: A-MoD with 50% capacity MoD trained on the Flower102 dataset. Dotted lines denote the epochs needed to reach within 2% of peak accuracy.

> Figure labels: (a) DeiT-T (b) DeiT-S (c) ViT-B (d) ViT-L

Figure 5: A-MoD exhibits more meaningful routing compared to MoD. Routing visualization: Example of DeiT-Small with 50% capacity on ImageNet. Each example shows tokens chosen by standard MoD (top) and A-MoD (bottom) for every MoD layer, white patches denote skipped. Each column represents a MoD layer as depth increases from left to right.

> Figure labels: ;; ;


isoFLOP comparison We also compare A-MoD and standard routing to isoFLOP models on transfer learning tasks for both 50% and 12.5% capacity in Tables 4 and 5 in the appendix. We find that MoD models are unable to match the isoFLOP model performance on transfer tasks. We observe this as a limitation of the MoD framework in general for transfer learning on image tasks, irrespective of the routing mechanism employed. We propose a potential remedy to also outperform isoFLOP models in Section 4.5.

- 4.4 ATTENTION ROUTING IDENTIFIES IMPORTANT TOKENS


To understand why A-MoD improves over standard routing, we investigate the routing scores and their correlation with leave-one-out (Hastie et al., 2009) token importance. Our goal is to estimate the relationship between the importance of a token and the routing score assigned to it by a standard or A-MoD router. Based on our empirical results, we conjecture that A-MoD weights are better correlated with token importance in comparison with standard routing, thus enabling A-MoD to always choose the most relevant tokens.

We first verify this claim by visualizing the routing in case of individual examples from ImageNet1k as shown in Fig. 5. The figure highlights which patches of the image are chosen by the router in each MoD layer. In case of A-MoD (bottom), the router selects tokens that are part of the bird outline and face starting from the third MoD layer. In contrast, standard routing (top) selects more tokens that are part of the background, up to the last layer.

Visualizing the attention maps of the last layer in Fig. 6 also confirms that A-MoD is able to focus on the object in the image, which we use as routing scores. The attention map for each head in the last layer for DeiT-Small identifies the silhouette of the bird for A-MoD, but struggles for standard routing. However, as shown by Darcet et al. (2024), attention maps do not always learn semantically meaningful scores. This holds especially for larger models, where the attention scores tend to concentrate on a single patch (token) (see Fig. 15 in the Appendix).

Figure 6: A-MoD generates more meaningful attention maps compared to MoD. Attention visualization: Example of DeiT-Small with 50% capacity on ImageNet. The attention maps of the last MoD layer for standard routing (top row) and A-MoD (bottom row) for each example. Each column denotes an attention head of the last layer.

> Figure labels: ;; ;

Figure 7: A-MoD shows higher correlation between routing scores and leave-one-out token importance. Correlation and p-values of the routing scores with layer-wise leave-one-out token importance on ImageNet.

> Figure labels: (a) DeiT-T (b) DeiT-S (c) ViT-B (d) ViT-L


To quantify our qualitative observations, we compute the correlation of the routing scores with token importance estimates. For the importance of a token, we compute the change in loss of the model if that token is omitted in the vanilla transformer i.e. leave-one-out token importance. A large change in loss implies higher token importance and we would expect that token to have a higher routing score. The correlation of the routing scores for both standard routing and A-MoD with the token importance is shown in Fig. 7 along with the corresponding p-values.

We observe that routing scores computed by A-MoD consistently have a very high correlation with token importance suggesting that attention routing assigns higher scores to important tokens. In contrast, standard routing sometimes even has a negative correlation with token importance, implying that it can assign higher scores to less important tokens. Moreover, all the p-values observed for A-MoD were lower than 10−8, whereas they were significant (in some layers even larger than 0.5) in case of standard routing, implying higher uncertainty in case of standard routing.

- 4.5 IMPACT OF MOD IN DIFFERENT LAYERS


In our experiments so far, MoD layers are used in alternate layers following Raposo et al. (2024). This model architecture gives us Pareto-optimal results on ImageNet-1k (see Table 1). We conduct an ablation study to investigate whether introducing MoDs only in the later layers and keeping the initial layers dense is advantageous, particularly for visual tasks like classification, where learning low-level features may be critical. In order to verify if MoDs benefit from additional feature learning

- at full capacity in the earlier layers, we introduce MoD layers alternately starting from the 4-th layer, keeping the first four layers dense.


Results in Fig. 8 show that keeping the first four layers dense improves on DeiT-Small and ViT-Base models trained on the Stanford Cars dataset. The additional FLOPs allows for better learning in this regime as shown in Fig. 8. With this modification, A-MoD is able to match the corresponding isoFLOP baseline, even for transfer learning tasks. This highlights a potential method to address the limitations of A-MoD mentioned in Section 4.3 at the cost of additional FLOPs.

Figure 8: A-MoD improves the performance when only used in deeper layers. Introducing MoDs only in the last 8 layers matches isoFLOP performance on the Stanford Cars dataset.

> Figure labels: (a) DeiT-S (b) ViT-B


- 5 CONCLUSION


We propose A-MoD, a variation of Mixture-of-Depths (MoD) with attention routing instead of a standard router. To compute token importance for an MoD layer, A-MoD utilizes the attention maps from its previous layer, thereby achieving attention routing without additional parameters. In case of training from a pretrained checkpoint, leveraging trained attention information also leads to increased training stability and faster convergence compared to vanilla MoD. Furthermore, we empirically demonstrate that A-MoD outperforms standard MoD across different model configurations and datasets while making better routing decisions.

REFERENCES

Dzmitry Bahdanau. Neural machine translation by jointly learning to align and translate. arXiv preprint arXiv:1409.0473, 2014.

Emmanuel Bengio, Pierre-Luc Bacon, Joelle Pineau, and Doina Precup. Conditional computation in neural networks for faster models. arXiv preprint arXiv:1511.06297, 2015.

Yoshua Bengio, Nicholas L´eonard, and Aaron Courville. Estimating or propagating gradients through stochastic neurons for conditional computation. arXiv preprint arXiv:1308.3432, 2013.

Daniel Bolya, Cheng-Yang Fu, Xiaoliang Dai, Peizhao Zhang, Christoph Feichtenhofer, and Judy Hoffman. Token merging: Your vit but faster. In The Eleventh International Conference on Learning Representations.

Weilin Cai, Juyong Jiang, Fan Wang, Jing Tang, Sunghun Kim, and Jiayi Huang. A survey on mixture of experts. arXiv preprint arXiv:2407.06204, 2024.

Nicolas Carion, Francisco Massa, Gabriel Synnaeve, Nicolas Usunier, Alexander Kirillov, and Sergey Zagoruyko. End-to-end object detection with transformers. In European conference on

- computer vision, pp. 213–229. Springer, 2020a.

Nicolas Carion, Francisco Massa, Gabriel Synnaeve, Nicolas Usunier, Alexander Kirillov, and Sergey Zagoruyko. End-to-end object detection with transformers. In European conference on

- computer vision, pp. 213–229. Springer, 2020b.


Aidan Clark, Diego de Las Casas, Aurelia Guy, Arthur Mensch, Michela Paganini, Jordan Hoffmann, Bogdan Damoc, Blake Hechtman, Trevor Cai, Sebastian Borgeaud, et al. Unified scaling laws for routed language models. In International conference on machine learning, pp. 4057– 4086. PMLR, 2022.

Tri Dao, Dan Fu, Stefano Ermon, Atri Rudra, and Christopher R´e. Flashattention: Fast and memoryefficient exact attention with io-awareness. Advances in Neural Information Processing Systems, 35:16344–16359, 2022.

Timoth´ee Darcet, Maxime Oquab, Julien Mairal, and Piotr Bojanowski. Vision transformers need registers. In International Conference on Learning Representations, 2024.

Nishanth Dikkala, Nikhil Ghosh, Raghu Meka, Rina Panigrahy, Nikhil Vyas, and Xin Wang. On the benefits of learning to route in mixture-of-experts models. In Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing, pp. 9376–9396, 2023.

Alexey Dosovitskiy, Lucas Beyer, Alexander Kolesnikov, Dirk Weissenborn, Xiaohua Zhai, Thomas Unterthiner, Mostafa Dehghani, Matthias Minderer, Georg Heigold, Sylvain Gelly, Jakob Uszkoreit, and Neil Houlsby. An image is worth 16x16 words: Transformers for image recognition at scale. In International Conference on Learning Representations, 2021. URL https: //openreview.net/forum?id=YicbFdNTTy.

William Fedus, Jeff Dean, and Barret Zoph. A review of sparse expert models in deep learning. arXiv preprint arXiv:2209.01667, 2022a.

William Fedus, Barret Zoph, and Noam Shazeer. Switch transformers: Scaling to trillion parameter models with simple and efficient sparsity. Journal of Machine Learning Research, 23(120):1–39, 2022b.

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

Mike Lewis, Shruti Bhosale, Tim Dettmers, Naman Goyal, and Luke Zettlemoyer. Base layers: Simplifying training of large, sparse models. In International Conference on Machine Learning, pp. 6265–6274. PMLR, 2021.

Youwei Liang, GE Chongjian, Zhan Tong, Yibing Song, Jue Wang, and Pengtao Xie. EViT: Expediting vision transformers via token reorganizations. In International Conference on Learning Representations, 2022.

Tianlin Liu, Mathieu Blondel, Carlos Riquelme Ruiz, and Joan Puigcerver. Routers in vision mixture of experts: An empirical study. Transactions on Machine Learning Research, 2024.

I Loshchilov and F Hutter. Decoupled weight decay regularization. arXiv preprint arXiv:1711.05101, 2017.

Jan Ludziejewski, Jakub Krajewski, Kamil Adamczewski, Maciej Pi´oro, Michał Krutul, Szymon Antoniak, Kamil Ciebiera, Krystian Kr´ol, Tomasz Odrzyg´o´zd´z, Piotr Sankowski, et al. Scaling laws for fine-grained mixture of experts. In ICLR 2024 Workshop on Mathematical and Empirical Understanding of Foundation Models, 2024.

Maria-Elena Nilsback and Andrew Zisserman. Automated flower classification over a large number of classes. In Indian Conference on Computer Vision, Graphics and Image Processing, Dec 2008.

Omkar M. Parkhi, Andrea Vedaldi, Andrew Zisserman, and C. V. Jawahar. Cats and dogs. In IEEE Conference on Computer Vision and Pattern Recognition, 2012.

Joan Puigcerver, Carlos Riquelme Ruiz, Basil Mustafa, and Neil Houlsby. From sparse to soft mixtures of experts. In International Conference on Learning Representations, 2024.

Prajit Ramachandran and Quoc V. Le. Diversity and depth in per-example routing models. In International Conference on Learning Representations, 2019. URL https://openreview. net/forum?id=BkxWJnC9tX.

Yongming Rao, Wenliang Zhao, Benlin Liu, Jiwen Lu, Jie Zhou, and Cho-Jui Hsieh. Dynamicvit: Efficient vision transformers with dynamic token sparsification. Advances in neural information processing systems, 34:13937–13949, 2021.

David Raposo, Sam Ritter, Blake Richards, Timothy Lillicrap, Peter Conway Humphreys, and Adam Santoro. Mixture-of-depths: Dynamically allocating compute in transformer-based language models. arXiv preprint arXiv:2404.02258, 2024.

Carlos Riquelme, Joan Puigcerver, Basil Mustafa, Maxim Neumann, Rodolphe Jenatton, Andr´e Susano Pinto, Daniel Keysers, and Neil Houlsby. Scaling vision with sparse mixture of experts. Advances in Neural Information Processing Systems, 34:8583–8595, 2021.

Stephen Roller, Sainbayar Sukhbaatar, Jason Weston, et al. Hash layers for large sparse models. Advances in Neural Information Processing Systems, 34:17555–17566, 2021.

Olga Russakovsky, Jia Deng, Hao Su, Jonathan Krause, Sanjeev Satheesh, Sean Ma, Zhiheng Huang, Andrej Karpathy, Aditya Khosla, Michael Bernstein, Alexander C. Berg, and Li Fei-Fei. ImageNet Large Scale Visual Recognition Challenge. International Journal of Computer Vision (IJCV), 115(3):211–252, 2015. doi: 10.1007/s11263-015-0816-y.

Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton, and Jeff Dean. Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. In International Conference on Learning Representations, 2016.

Neil C Thompson, Kristjan Greenewald, Keeheon Lee, and Gabriel F Manso. The computational limits of deep learning. arXiv preprint arXiv:2007.05558, 2020.

Hugo Touvron, Matthieu Cord, Matthijs Douze, Francisco Massa, Alexandre Sablayrolles, and Herve Jegou. Training data-efficient image transformers & distillation through attention. In Marina Meila and Tong Zhang (eds.), Proceedings of the 38th International Conference on Machine Learning, volume 139 of Proceedings of Machine Learning Research, pp. 10347– 10357. PMLR, 18–24 Jul 2021. URL https://proceedings.mlr.press/v139/ touvron21a.html.

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N Gomez, Lukasz Kaiser, and Illia Polosukhin. Attention is all you need. Advances in Neural Information Processing Systems, 2017.

Ao Wang, Hui Chen, Lihao Liu, Kai Chen, Zijia Lin, Jungong Han, and Guiguang Ding. Yolov10: Real-time end-to-end object detection. arXiv preprint arXiv:2405.14458, 2024.

Jason Wei, Yi Tay, Rishi Bommasani, Colin Raffel, Barret Zoph, Sebastian Borgeaud, Dani Yogatama, Maarten Bosma, Denny Zhou, Donald Metzler, et al. Emergent abilities of large language models. arXiv preprint arXiv:2206.07682, 2022.

Hongxu Yin, Arash Vahdat, Jose M Alvarez, Arun Mallya, Jan Kautz, and Pavlo Molchanov. A-vit: Adaptive tokens for efficient vision transformer. In Proceedings of the IEEE/CVF conference on computer vision and pattern recognition, pp. 10809–10818, 2022.

Yanqi Zhou, Tao Lei, Hanxiao Liu, Nan Du, Yanping Huang, Vincent Zhao, Andrew M Dai, Quoc V Le, James Laudon, et al. Mixture-of-experts with expert choice routing. Advances in Neural Information Processing Systems, 35:7103–7114, 2022.

Barret Zoph, Irwan Bello, Sameer Kumar, Nan Du, Yanping Huang, Jeff Dean, Noam Shazeer, and William Fedus. ST-MoE: Designing stable and transferable sparse expert models. arXiv preprint arXiv:2202.08906, 2022.

Figure 9: A-MoD achieves better performance and faster convergence on ImageNet-1k. Finetuning with A-MoD: Results comparing A-MoD with standard routing and isoFLOP baselines for 12.5% capacity on ImageNet-1k.

> Figure labels: (a) DeiT-T (b) DeiT-S (c) ViT-B (d) ViT-L


A APPENDIX

- A.1 MODEL SPECS We choose four different transformer-based architectures:

Table 2: Specifications of transformer-based models used in experiments

| Model | Parameters (M) | FLOPS (G) |
| --- | --- | --- |
| DeiT-Tiny | 5.72 | 1.26 |
| DeiT-Small | 22.05 | 4.61 |
| ViT-Base | 86.57 | 17.58 |
| ViT-Large | 304.72 | 191.21 |

- A.2 DATASETS

We evaluate our models on standard benchmark datasets: ImageNet-1K, Stanford Cars, Oxford Pets and Flowers. We use the standard train and test splits for each dataset.

- • ImageNet-1k: A large-scale dataset comprising over 1.2 million images across 1,000 diverse categories, widely used for benchmarking image classification models (Russakovsky et al., 2015).
- • Stanford Cars: Consists of 16,185 high-resolution images of 196 car categories, focusing on fine-grained classification tasks (Krause et al., 2013).
- • Pets: Contains 37 categories of Pets with approximately 200 images per class (Parkhi et al., 2012).
- • Flowers: Consists of 8,189 images of 102 flower categories, focusing on fine-grained classification tasks (Nilsback & Zisserman, 2008).


- A.3 ADDITIONAL RESULTS FOR FINETUNING ON IMAGENET-1K

Fig. 9 presents the convergence results for finetuning on ImageNet-1k with A-MoD at 12.5% capacity. Table 3 denotes the accuracy of A-MoD and standard routing without any training, after adapting the MoD weights from a vanilla pretrained checkpoint.

- A.4 COMPARISON OF A-MoD WITH STANDARD ROUTING AND ISOFLOP BASELINES FOR TRANSFER LEARNING


Table 4 and Table 5 present the classification accuracy of each model configuration across the three datasets for 12.5% and 50% capacity respectively. Fig. 10 presents the convergence results for A-MoD on transfer learnign tasks on the Stanford Cars and OxfordIIT-Pets datasets.

Table 3: A-MoD improves adaptation. Accuracy of MoD on ImageNet-1k, adapted from a pretrained checkpoint, without any training.

<table>
<thead><tr><th>Model</th><th>Configuration</th><th>C = 50%</th><th>C = 12.5%</th></tr></thead>
<tbody>
<tr><td rowspan="2">DeiT-Tiny</td><td>MoD</td><td>4.45</td><td>0.42</td></tr>
<tr><td>A-MoD</td><td>52.6</td><td>0.97</td></tr>
<tr><td rowspan="2">DeiT-Small</td><td>MoD</td><td>0.23</td><td>0.16</td></tr>
<tr><td>A-MoD</td><td>13.49</td><td>0.35</td></tr>
<tr><td rowspan="2">ViT-Base</td><td>MoD</td><td>69.91</td><td>62.25</td></tr>
<tr><td>A-MoD</td><td>78.88</td><td>66.62</td></tr>
<tr><td rowspan="2">ViT-Large</td><td>MoD</td><td>0.43</td><td>0.2</td></tr>
<tr><td>A-MoD</td><td>49.06</td><td>6.03</td></tr>
</tbody>
</table>

Table 4: Top-1 accuracy for MoD models with 12.5% capacity, compared with isoFLOP baselines.

<table>
<thead><tr><th>Model</th><th>FLOPS (G)</th><th>Configuration</th><th>Cars</th><th>Flowers</th><th>Pets</th></tr></thead>
<tbody>
<tr><td rowspan="3">DeiT-Tiny</td><td>0.746</td><td>isoFLOP</td><td>85.09</td><td>90.73</td><td>85.3</td></tr>
<tr><td>0.709</td><td>MoD</td><td>75.77</td><td>81.39</td><td>84.05</td></tr>
<tr><td>0.709</td><td>A-MoD</td><td>78.32</td><td>82.82</td><td>84.68</td></tr>
<tr><td rowspan="3">DeiT-Small</td><td>2.333</td><td>isoFLOP</td><td>89.88</td><td>90.97</td><td>86.42</td></tr>
<tr><td>2.592</td><td>MoD</td><td>85.36</td><td>88.46</td><td>86.04</td></tr>
<tr><td>2.591</td><td>A-MoD</td><td>86.39</td><td>89.44</td><td>89.58</td></tr>
<tr><td rowspan="3">ViT-Base</td><td>8.849</td><td>isoFLOP</td><td>91.57</td><td>92.29</td><td>88.98</td></tr>
<tr><td>9.876</td><td>MoD</td><td>89.8</td><td>92.87</td><td>92.85</td></tr>
<tr><td>9.875</td><td>A-MoD</td><td>89.26</td><td>91.77</td><td>92.61</td></tr>
<tr><td rowspan="3">ViT-Large</td><td>33.439</td><td>isoFLOP</td><td>92.97</td><td>97.7</td><td>92.3</td></tr>
<tr><td>34.523</td><td>MoD</td><td>90.87</td><td>95.85</td><td>89.1</td></tr>
<tr><td>34.52</td><td>A-MoD</td><td>91.39</td><td>96.66</td><td>88.4</td></tr>
</tbody>
</table>

- A.5 EFFECT OF MULTIPLYING ROUTING WEIGHTS

We compare A-MoD with a modified version which multiplies the attention routing scores to the output of the MoD layer. Results in Fig. 11 show that multiplying the routing scores to the output can slow down convergence.

- A.6 EFFECT OF LEARNING RATES

We identify the optimal learning rates for finetuning by conducting a sweep across a range of learning rates for finetuning on ImageNet-1k as shown in Fig. 12 and Fig. 13.

- A.7 ADDITIONAL VISUALIZATIONS FOR A-MoD

In Fig. 14 and Fig. 15 we show the routed patches of each MoD layer and the attention maps of the last MoD layer in a ViT-Base trained on ImageNet respectively.

Additionally, we visualize the routed patches and the routing weights for a DeiT-Tiny model trained on Stanford Cars in Fig. 16.

- A.8 A-MoD WITH FLASH ATTENTION


Flash Attention has been proposed by Dao et al. (2022) as a method to implement attention without the need to compute the N×N attention map explicitly, reducing hardward communication overhead and thus speeding up computation considerably. Flash Attention directly computes the final output of attention AlhVhl for each head based on intermediate tiling steps which compute the attention

Table 5: Top-1 accuracy for MoD models with 50% capacity, compared with isoFLOP baselines.

<table>
<thead><tr><th>Model</th><th>FLOPS (G)</th><th>Configuration</th><th>Cars</th><th>Flowers</th><th>Pets</th></tr></thead>
<tbody>
<tr><td rowspan="3">DeiT-Tiny</td><td>0.951</td><td>isoFLOP</td><td>88.22</td><td>93.42</td><td>87.84</td></tr>
<tr><td>0.927</td><td>MoD</td><td>83.98</td><td>87.82</td><td>86.94</td></tr>
<tr><td>0.927</td><td>A-MoD</td><td>86.9</td><td>89.75</td><td>87.92</td></tr>
<tr><td rowspan="3">DeiT-Small</td><td>3.47</td><td>isoFLOP</td><td>91.97</td><td>94.6</td><td>87.84</td></tr>
<tr><td>3.42</td><td>MoD</td><td>89.58</td><td>91</td><td>91.36</td></tr>
<tr><td>3.42</td><td>A-MoD</td><td>90.10</td><td>91.8</td><td>92.12</td></tr>
<tr><td rowspan="3">ViT-Base</td><td>13.216</td><td>isoFLOP</td><td>92.61</td><td>96</td><td>92.64</td></tr>
<tr><td>13.105</td><td>MoD</td><td>91.18</td><td>93.62</td><td>92.72</td></tr>
<tr><td>13.104</td><td>A-MoD</td><td>91.15</td><td>93.08</td><td>93.21</td></tr>
<tr><td rowspan="3">ViT-Large</td><td>46.241</td><td>isoFLOP</td><td>93.17</td><td>96.13</td><td>92.8</td></tr>
<tr><td>45.927</td><td>MoD</td><td>92</td><td>95.69</td><td>89.67</td></tr>
<tr><td>45.925</td><td>A-MoD</td><td>91.95</td><td>96.56</td><td>90.37</td></tr>
</tbody>
</table>

Figure 10: A-MoD converges faster across different datasets Transfer learning with A-MoD: A-MoD with 50% capacity MoD trained on the Stanford Cars (top row) and OxfordIIT-Pets (bottom row) datasets. Dotted lines denote the epochs needed to reach within 2% of peak accuracy.

> Figure labels: (a) DeiT-T (b) DeiT-S (c) ViT-B (d) ViT-L; (e) DeiT-T (f) DeiT-S (g) ViT-B (h) ViT-L


map implicitly. We propose an alternate method to perform attention routing with A-MoD in Flash Attention framework as we do not have access to the attention map in this case. This allows efficient implementation of our method.

Referring to Algorithm 1 in Dao et al. (2022), our goal is to aggregate the attention scores from each tile B and gather them in a vector of size R ∈ RN×1 which are the routing weights. Thus, we can perform attention routing with A-MoD without explicitly forming the N × N attention map which can be expensive in terms of computation.

Following similar notations from Algorithm 1 in Dao et al. (2022), we perform A-MoD as shown in Algorithm 1. Basically, for each query Qi, Atemp will be used to aggregate nonnormalized attention scores for individual tokens in line 3-7. The scores will then be normalized and accumulate to the final routing weights R in line 8 − 9. It must be noted that we swap the order of tiling from row first (as in Dao et al. (2022)) to column first in order to aggregate row wise scores efficiently. Thus in each iteration only the Q can be cached while the K and V need to be loaded for each tile. Our algorithm introduces a small memory overhead of O(N) due to additional temporary variables.

Figure 11: A-MoD with routing scores multiplied to MoD output. Multiplying the output of the MoD block with routing scores for A-MoD (red curve) compared to the proposed A-MoD without multiplication (blue curve).

> Figure labels: (a) DeiT-T (b) DeiT-S


Figure 12: Sweep over learning rates on ImageNet-1k for standard routing.

> Figure labels: (a) DeiT-T (b) DeiT-S

![](https://kre-holdout-fixture.s3.amazonaws.com/2412/55.png)

Figure 13: Sweep over learning rates on ImageNet-1k for standard routing and A-MoD on ViT-Base. Orange curves denote standard routing and blue curves denote attention routing.


- A.9 COMPARISON WITH TOKEN PRUNING METHODS


We compare our method A-MoD with other token-pruning and token-merging including Token Mergin (ToME) (Bolya et al.), A-ViT (Yin et al., 2022) and Dynamic-ViT (Rao et al., 2021) to validate the performance of A-MoD. We compare with the baseline results provided in Table 11 in Bolya et al. and Table 3 in Yin et al. (2022). However, we note that ToMe (Bolya et al.) trains their models with distillation while the other methods do not, which aids ToMe. Results are provided in Table 6 and Fig. 17

Figure 14: Routing example on ViT Base with 50% capacity trained on ImageNet-1k. Each example shows tokens chosen by standard routing (top) and attention routing (bottom). Each column represents a MoD layer as depth increases from left to right.

Figure 15: Attention map of each head in the last layer of a ViT Base MoD with 50% capacity for standard routing (top) and attention routing (bottom) finetuned on ImageNet-1k. Each column denotes an attention head of the last layer.


- A.10 MODEL THROUGHPUT


We provide a comparison of model throughput in Fig. 18. A-MoD has a higher throughput (img/s) in comparison to MoD and isoFLOP baselines. We also provide a breakdown of each method using the PyTorch profiler to highlight the CPU and GPU time used by each method for both the Attention layer and the MLP layer as shown in Fig. 19.

![](https://kre-holdout-fixture.s3.amazonaws.com/2412/64.png)

Figure 16: Visualizing routing scores and token selection of each MoD layer of a DeiT-Tiny MoD with 50% capacity for standard routing (top) and attention routing (bottom) finetuned on Stanford Cars.


Algorithm 1 A-MoD with Flash Attention, modified from Algorithm 1 in Dao et al. (2022)

- 1: Initialize, R ∈ RN×1 and Atemp ∈ RB

r×N to zero.

- 2: for each i from 1 to Tr do
- 3: for each j from 1 to Tc do
- 4: Sij = QiKTj
- 5: Pij = exp(Sij)
- 6: Accumulate for row sum as, Atemp,j = Pij
- 7: end for
- 8: li = j Atemp,j,li ∈ RBr
- 9: R ← R + Pij/li
- 10: end for
- 11: return Routing weights R


Table 6: Comparison with other token-pruning and merging methods (* denotes training with distillation).

<table>
<thead><tr><th>Model</th><th>Method</th><th>Top-1 Acc (%)</th><th>FLOPs (G)</th></tr></thead>
<tbody>
<tr><td rowspan="4">DeiT-T</td><td>A-MoD</td><td>71.8</td><td>0.9</td></tr>
<tr><td>A-ViT</td><td>71.0</td><td>0.8</td></tr>
<tr><td>Dynamic ViT</td><td>70.9</td><td>0.9</td></tr>
<tr><td>ToMe (with distillation)</td><td>71.69*</td><td>0.93</td></tr>
<tr><td rowspan="4">DeiT-S</td><td>A-MoD</td><td>78.66</td><td>3.42</td></tr>
<tr><td>A-ViT</td><td>78.6</td><td>3.6</td></tr>
<tr><td>Dynamic ViT</td><td>78.3</td><td>3.4</td></tr>
<tr><td>ToMe (with distillation)</td><td>79.68*</td><td>3.43</td></tr>
</tbody>
</table>

![](https://kre-holdout-fixture.s3.amazonaws.com/2412/68.png)

Figure 17: Accuracy Comparison with token-pruning and merging methods

![](https://kre-holdout-fixture.s3.amazonaws.com/2412/69.png)

> **Image description (AI-generated):** The vertical axis is Accuracy (%) and the horizontal axis is Images/Second.

Figure 18: Accuracy vs Throughput for MoD vs ISOFlop Models with Batch Size 100 on Nvidia A100 GPU.


- A.11 EFFICIENCY OF A-MoD


To highlight the efficiency of A-MoD, we compare it with the baseline DeiT-S and report the top1 accuracy on ImageNet. A-MoD is able to reduce the number of FLOPs by up to 18% without dropping performance, with standard training and no additional tricks. Results are provided in Table 7.

Table 7: Comparison of A-MoD (70% capacity) with the vanilla DeiT-S baseline which has more FLOPs.

| Model | FLOPs (G) | Top-1 Accuracy (%) |
| --- | --- | --- |
| DeiT-S Baseline | 4.6 | 79.6 |
| A-MoD (C = 70%) | 3.8 | 79.63 |

![](https://kre-holdout-fixture.s3.amazonaws.com/2412/70.png)

> **Image description (AI-generated):** The four panels show Total CPU Time, Total CUDA Time, Attention CPU Time, and MLP CPU Time, in seconds.

Figure 19: Profiling A-MoD, MoD and isoFLOP ViT-Base methods on Nvidia A100 GPU. The xaxis shows different models from left to right: MoD, A-MoD and isoFLOP for both C=12.5% and C=50%.


- A.12 TRAINING FROM SCRATCH

We also provide results for training from scratch on ImageNet and observe that A-MoD outperforms standard routing as shown in Table 8.

- A.13 RESULTS ON OBJECT DETECTION


We also provide results with the DETR architecture (Carion et al., 2020b) for A-MoD. Table 9 shows that MoD and A-MoD achieve comparable results in this case.

Table 8: Training from scratch comparison for A-MoD and MoD on ImageNet-1k.

<table>
<thead><tr><th>Model</th><th>Training Epochs</th><th>Method</th><th>Accuracy (%)</th></tr></thead>
<tbody>
<tr><td rowspan="2">DeiT-S</td><td rowspan="2">300</td><td>A-MoD</td><td>76.63</td></tr>
<tr><td>MoD</td><td>75.90</td></tr>
<tr><td rowspan="2">ViT-Base</td><td rowspan="2">160</td><td>A-MoD</td><td>73.66</td></tr>
<tr><td>MoD</td><td>72.47</td></tr>
</tbody>
</table>

Table 9: Comparison of mAP and FLOPs across DETR MOD, DETR A-MoD, and DETR-Baseline.

| Model | MoD, C=50% | A-MoD, C=50% | Baseline |
| --- | --- | --- | --- |
| mAP | 39.6% | 38.6% | 39.9% |
| FLOPs(G) (Total) | 83.2 | 83.2 | 86.56 |
| FLOPs(G) (Transformer Encoder/Decoder) | 7.747 | 7.745 | 10.745 |

