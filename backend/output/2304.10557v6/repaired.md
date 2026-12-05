# arXiv:2304.10557v6 [cs.LG] 20 Jan 2026

# An Introduction to Transformers

Richard E. Turner Department of Engineering, University of Cambridge, UK Microsoft Research, Cambridge, UK ret26@cam.ac.uk

Abstract. The transformer is a neural network component that can be used to learn useful representations of sequences or sets of data-points [Vaswani et al., 2017]. The transformer has driven recent advances in natural language processing [Devlin et al., 2019], computer vision [Dosovitskiy et al., 2021], and spatio-temporal modelling [Bi et al., 2022]. There are many introductions to transformers, but most do not contain precise mathematical descriptions of the architecture and the intuitions behind the design choices are often also missing.1 Moreover, as research takes a winding path, the explanations for the components of the transformer can be idiosyncratic. In this note we aim for a mathematically precise, intuitive, and clean description of the transformer architecture. We will not discuss training as this is rather standard. We assume that the reader is familiar with fundamental topics in machine learning including multi-layer perceptrons, linear transformations, softmax functions and basic probability.

1See Phuong and Hutter [2022] for an exception to this.

## 1 Preliminaries

Let’s start by talking about the form of the data that is input into a transformer, the goal of the transformer, and the form of its output.

- 1.1 Input data format: sets or sequences of tokens

In order to apply a transformer, data must be converted into a set or sequence1 of N tokens x(0)n of dimension D (see figure 1). The tokens can be collected into a matrix X(0) which is D × N.2 To give two concrete examples

- 1. a passage of text can be broken up into a sequence of words or sub-words, with each word being represented by a single unique vector,
- 2. an image can be broken up into a set of patches and each patch can be mapped into a vector.


The embeddings can be fixed or they can be learned with the rest of the parameters of the model e.g. the vectors representing words can be optimised or a learned linear transform can be used to embed image patches (see figure 2).

A sequence of tokens is a generic representation to use as an input – many different types of data can be “tokenised” and transformers are then immediately applicable rather than requiring a bespoke architectures for each modality as was previously the case (CNNs for images, RNNs for sequences, deepsets for sets etc.). Moreover, this means that you don’t need bespoke handcrafted architectures for mixing data of different modalities — you can just throw them all into a big set of tokens.

- 1.2 Goal: representations of sequences


The transformer will ingest the input data X(0) and return a representation of the sequence in terms of another matrix X(M) which is also of size D × N. The slice xn = X:(,nM) will be a vector of features representing the sequence at the location of token n. These representations can be used for auto-regressive prediction of the next (n+1)th token, global classification of the entire sequence (by pooling across the whole representation), sequence-to-sequence or imageto-image prediction problems, etc. Here M denotes the number of layers in the transformer.

## 2 The transformer block

The representation of the input sequence will be produced by iteratively applying a transformer block

X(m) = transformer-block(X(m−1)).

The block itself comprises two stages: one operating across the sequence and one operating across the features. The first stage refines each feature independently according to relationships between tokens across the sequence e.g. how much a word in a sequence at position n depends on previous words at position n′, or how much two different patches from an image are related to one another. This stage acts horizontally across rows of X(m−1). The second stage refines the features representing each token. This stage acts vertically across a column of X(m−1). By repeatedly applying the transformer block the representation at token n and feature d can be shaped by information at token n′ and feature d′.3

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/1632aaae1ec04325767850fbcf761c2d02f4a2e2e2a1a6acd46c35e4e5b1634a.png)

> **Image description (AI-generated):** The figure shows a diagram of an input vector X^(0) with N columns, each representing a token. The vector of features for the nth token is labeled as x^(0)\_n.

Figure 1: The input to a transformer is N vectors

x(0)n which are each D dimensional. These can be collected together into an array X(0).

- 1 Strictly speaking, the collection of tokens does not need to have an order and the transformer can handle them as a set (where order does not matter), rather than a sequence. See section 3.
- 2 Note that much of the literature uses the transposed notation whereby the data matrix is N×D, but I want sequences to run across the page and features down it in the schematics (a convention I use in other lecture notes).


![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/b848704e0119eaff06286bdb45a13634ee01b92043d4a58ee17c0c7b41ad6e1f.png)

> **Image description (AI-generated):** The figure shows a process of transforming an image into a vector representation. It starts with an image divided into N patches, each represented as a vector. These vectors are then combined into a matrix X(0) with D rows and N columns. The equation x\_n(0) = W vec shows the relationship between the nth patch and its vector representation.

Figure 2: Encoding an image: an example [Dosovitskiy et al., 2021]. An image is split into N patches. Each patch is reshaped into a vector by the vec operator. This vector is acted upon by a matrix W which maps the patch to a D dimen-

sional vector x(0)n . These vectors are collected together into the input X(0). The matrix W can be learned with the rest of the transformer’s parameters.

- 3 The idea of interleaving processing across the sequence and across features is a common motif of many machine learning architectures including graph neural networks (interleaves processing across nodes and across features), Fourier neural operators (interleaves processing across space and across features), and bottleneck blocks in ResNets (interleaves processing across pixels and across features).


### 2.1 Stage 1: self-attention across the sequence

The output of the first stage of the transformer block is another D × N array, Y (m). The output is produced by aggregating information across the sequence independently for each feature using an operation called attention.

Attention. Specifically, the output vector at location n, denoted yn(m), is produced by a simple weighted average of the input features at location n′ =

1...N, denoted x(nm′ −1), that is4

yn(m) =

N

x(nm′ −1)A(nm′,n) . (1)

n′=1

Here the weighting is given by a so-called attention matrix A(nm′,n) which is of size5 N × N and normalises over its columns Nn′=1 A(nm′,n) = 1. Intuitively speaking A(nm′,n) will take a high value for locations in the sequence n′ which are of high relevance for location n. For irrelevant locations, it will take the value 0. For example, all patches of a visual scene coming from a single object might have high corresponding attention values. We can compactly write the relationship as a matrix multiplication,

Y (m) = X(m−1)A(m), (2) and we illustrate it below in figure 3.6

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/3eacdefddd3589776601451198fe2e0bf66c406f4a8512c13434bd764bc5cbb0.png)

> **Image description (AI-generated):** The figure shows three matrices labeled as Y(m), X(m-1), and A(m). The matrix Y(m) has dimensions D x N, the matrix X(m-1) has dimensions D x N, and the matrix A(m) has dimensions N x N. The matrix Y(m) is multiplied by a scalar d and then added to the matrix X(m-1) to produce the matrix A(m).

Figure 3: The output of an element of the attention mechanism, Yd,n(m), is produced by the dot product of the input horizontally sliced through time Xd,(m: ) with a vertical slice from the attention matrix A(:,nm). Here the shading in the attention matrix represent the elements with a high value in white and those with a low value, near to 0, in black.

Self-attention. So far, so simple. But where does the attention matrix come from? The neat idea in the first stage of the transformer is that the attention matrix is generated from the input sequence itself – so-called self-attention.

A simple way of generating the attention matrix from the input would be to measure the similarity between two locations by the dot product between the features at those two locations and then use a softmax function to handle the normalisation i.e.7

exp(x⊤n xn′)

An,n′ =

.

N n′′=1 exp(x⊤

n′′xn′)

- 4 Relationship to Convolutional Neural Networks (CNNs). The attention mechanism can recover convolutional filtering as a special case e.g. if x(0)n is a 1D regularly sampled time-series

and A(nm′,n) = A(nm′−)n then the attention mechanism in eq. 1 becomes a convolution. Unlike normal CNNs, these filters have full temporal support. Later we will see that the filters themselves dynamically depend on the input, another difference from standard CNNs. We will also see a similarity: transformers will use multiple attention maps in each layer in the same way that CNNs use multiple filters (though typically transformers have fewer attention maps than CNNs have channels).

- 5 The need for transformers to store and compute N×N attention arrays can be a major computational bottleneck, which makes processing of long sequences challenging.
- 6 When training transformers to perform autoregressive prediction, e.g. predicting the next word in a sequence based on the previous ones, a clever modification to the model can be used to accelerate training and inference. This involves applying the transformer to the whole sequence, and using masking in the attention mechanism (A(m) becomes an upper triangular matrix) to prevent future tokens affecting the representation at earlier tokens. Causal predictions can then be made for the entire sequence in one forward pass through the transformer. See section 4 for more information.
- 7 We temporarily suppress the superscripts here to ease the notation so A(n,nm)′ becomes An,n′ and similarly x(nm) becomes xn.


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

- 8 Often you will see attention parameterised as

An,n′ =

exp(x⊤n U⊤Uxn′/

√

D)

N n′′=1 exp(x⊤n′′U⊤Uxn′/

√

D)

.

Dividing the exponents by the square-root of the dimensionality of the projected vector helps numerical stability, but in this presentation we absorb this term into U to improve clarity.

- 9 Some of this effect could be handled by the normalisation in the denominator, but asymmetric similarity allows more flexibility. However, I do not know of experimental evidence to support using Uq ̸= Uk.
- 10 Relationship to Recurrent Neural Networks (RNNs). It is illuminating to compare the temporal processing in the transformer to that of RNNs which recursively update a hidden state feature representation (x(1)n ) based on the current observation (x(0)n ) and the previous hidden state x(1)n = f(x(1)n−1; x(0)n ) =

f(f(x(1)n−2; x(0)n−1); x(0)n ). Here we’ve unrolled the RNN one step to show that observations

which are nearby to the hidden state (e.g. x(0)n ) are treated differently from observations that

are further away (e.g. x(0)n−1), as information is propagated by recurrent application of the func-

tion f(·). In contrast, in the transformer, selfattention treats all observations at all time-points in an identical manner, no matter how far away they are. This is one reason why they find it simpler to learn long-range relationships.

- 11 If attention matrices are viewed as a datadriven version of filters in a CNN, then the need for more filters / channels is clear. Typical choices for the number of heads H is 8 or 16, lower than typical numbers of channels in a CNN.
- 12 The computational cost of multi-head selfattention is usually dominated by the matrix multiplication involving the attention matrix and is therefore O(HDN2).
- 13 The product of the matrices Vh(m)X(m−1) is related to the so-called values which are normally introduced in descriptions of self-attention along side queries and keys. In the usual presentation, there is a redundancy between the linear transform used to compute the values and the linear projection at the end of the multi-head selfattention, so we have not explicitly introduced them here. The standard presentation can be recovered by setting Vh to be a low-rank matrix Vh = UhUv,h where Uh is DxK and Uv,h is KxD. Typically K is set to K = D/H so that changing the number of heads leads to models with similar numbers of parameters and computational demands.


Figure 4 shows multi-head self-attention schematically. Multi-head attention comprises the following parameters θ = {Uq,h,Uk,h,Vh}Hh=1 i.e. 3H matrices of size K × D, K × D, and D × D respectively.

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/97ef8359abf5e4a608ada18405d93c26531d0f5ebc51735ba0d56f8588ba5920.png)

> **Image description (AI-generated):** The figure shows a mathematical equation with matrices and vectors. The equation is Y(m) = sum from h=1 to H of Vh times X(m-1) times Ah(m). The dimensions of the matrices and vectors are shown below the equation.

Figure 4: Multi-head self-attention applies H selfattention operations in parallel and then linearly projects the HD × N dimensional output down to D ×N by applying a linear transform, implemented here by the H matrices Vh.

### 2.2 Stage 2: multi-layer perceptron across features

The second stage of processing in the transformer block operates across features, refining the representation using a non-linear transform. To do this, we simply apply a multi-layer perceptron (MLP) to the vector of features at each location n in the sequence,

x(nm) = MLPθ(yn(m)).

Notice that the parameters of the MLP, θ, are the same for each location n.14 15

### 2.3 The transformer block: Putting it all together with residual connections and layer normalisation

We can now stack MHSA and MLP layers to produce the transformer block. Rather than doing this directly, we make use of two ubiquitous transformations to produce a more stable model that trains more easily: residual connections and normalisation.

Residual connections. The use of residual connections is widespread across machine learning as they make initialisation simple, have a sensible inductive bias towards simple functions, and stabilise learning [Szegedy et al., 2017]. Instead of directly specifying a function x(m) = fθ(x(m−1)), the idea is to parameterise it in terms of an identity mapping and a residual term

x(m) = x(m−1) + resθ(x(m−1)). Equivalently, this can be viewed as modelling the differences between the representation x(m) − x(m−1) = resθ(x(m−1)) and will work well when the function that is being modelled is close to identity. This type of parameterisation is used for both the MHSA and MLP stages in the transformer, with the idea that each applies a mild non-linear transformation to the representation. Over many layers, these mild non-linear transformations compose to form large transformations.

Token normalisation. The use of normalisation, such as LayerNorm and BatchNorm, is also widespread across the deep learning community as a means to stabilise learning. There are many potential choices for how to compute normalisation statistics (see figure 5 for a discussion), but the standard approach is to use LayerNorm [Ba et al., 2016] which normalises each token separately, removing the mean and dividing by the standard deviation,16

1 var(xn)

(xd,n − mean(xn))γd + βd = LayerNorm(X)d,n

x¯d,n =

where mean(xn) = D1 Dd=1 xd,n and var(xn) = D1 Dd=1(xd,n − mean(xn))2. The two parameters γd and βd are a learned scale and shift.

- 14 The MLPs used typically have one or two hidden-layers with dimension equal to the number of features D (or larger). The computational cost of this step is therefore roughly N×D×D. If the feature embedding size approaches the length of the sequence D ≈ N, the MLPs can start to dominate the computational complexity (e.g. this can be the case for vision transformers which embed large patches).
- 15 Relationship to Graph Neural Networks (GNNs). At a high level, graph neural networks interleave two steps. First, a message passing step where each node receives messages from its neighbours which are then aggregated together. Second, a feature processing step where the incoming aggregated messages are used to update each node’s features. Through this lens, the transformer can be viewed as an unrolled GNN with each token corresponding to an edge of a fully connected graph. MHSA forms the message passing step, and the MLPs forming the feature update step. Each transformer block corresponds to one update of the GNN. Moreover, many methods for scaling transformers introduce sparse forms of attention where each token attends to only a restricted set of other tokens, that is they specify a sparse graph connectivity structure. Arguably, in this way transformers are more general as they can use different graphs at different layers in the transformer.
- 16 This is also known as z-scoring in some fields and is related to whitening.


![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/05ae857833a6d039121b17f493fb53561acf14c2a575856123604acfdaa4e91c.png)

> **Image description (AI-generated):** The figure shows two 3D cubes representing different normalization methods for transformers. The left cube is labeled "LayerNorm for transformers (TokenNorm)" and the right cube is labeled "BatchNorm for transformers." Each cube has dimensions labeled as "d=1" and "d=D" for depth, "n=1" and "n=N" for sequence length, and "feature" for the feature dimension. The left cube has a shaded area indicating the normalization applied to each token, while the right cube has a shaded area indicating the normalization applied across the batch.

Figure 5: Transformers perform layer normalisation (left hand schematic) which normalises the mean and standard deviation of each individual token in each sequence in the batch. Batch normalisation (right hand schematic), which normalises over the sequence and batch dimension together, is found to be far less stable [Shen et al., 2020].

As this transform normalises each token individually and as LayerNorm is sometimes applied differently in CNNs, see figure 6, I would prefer to call this normalisation TokenNorm.

This transform stops feature representations blowing up in magnitude as nonlinearities are repeatedly applied through neural networks.17 In transformers, LayerNorm is usually applied in the residual terms of both the MHSA and MLP stages.

Putting this all together, we have the standard transformer block shown schematically in figure 7.18

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/4adc88a348eaf72cf51a52155204728b636d4a828ee8d2e763df87f1dfd9e77d.png)

> **Image description (AI-generated):** The figure shows a flowchart of a mathematical model with equations and labeled components. The equations are X(m) = Y(m) + MLP(Y(m)), Y(m) = LayerNorm(Y(m)), Y(m) = X(m-1) + MHSA(X(m-1)), and X(m-1) = LayerNorm(X(m-1)). The flowchart includes arrows pointing from X(m) to Y(m), Y(m) to X(m-1), and X(m-1) to Y(m). The labels MLP, MHSA, and Norm are also present.

Figure 7: The transformer block. Residual connections are added to the multihead self-attention (MHSA) stage and the multi-layer perceptron (MLP) stage. Layer normalisation is also applied to the inputs of both the MHSA and the MLP. They are then stacked. This block can then be repeated M times.

- 17 Whilst it is possible to control the nonlinearities and weights in neural networks to prevent explosion of the representation, the constraints this places on the activation functions can adversely affect learning. The LayerNorm approach is arguably simpler and simpler to train.

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/1b571de6719f6ee79c54221fd64243c2fc93322b13b66f676dce3d3eb4051ddd.png)

> **Image description (AI-generated):** The figure is a diagram comparing two types of normalization techniques for CNNs: LayerNorm and BatchNorm. The left side shows LayerNorm for CNNs, represented by a cube with dimensions labeled as 'd=1', 'd=D', and 'batch'. The right side shows BatchNorm for CNNs, also represented by a cube with dimensions labeled as 'd=1', 'd=D', 'n=1', and 'n=N'. The cubes are divided into smaller squares, with the left side having a shaded area indicating the normalization process.

Figure 6: In CNNs LayerNorm is ambiguous applied sometimes referring to normalising across both the features and the feature maps (i.e. across the height and width of the images) and sometimes just across the features (left hand schematic). As the height and width dimension in CNNs corresponds to the sequence dimension, 1 . . . N of transformers, the term ’LayerNorm’ is arguably used inconsistently (compare to figure 5). I would prefer to call the normalisation used in transformers ’token normalisation’ instead to avoid confusion. Batch normalisation (right hand schematic) is consistently defined.

- 18 The exact configuration of the normalisation and residual layers can differ, but here we show a standard setup [Xiong et al., 2020].


## 3 Position encoding

The transformer treats the data as a set — if you permute the columns of X(0) (i.e. re-order the tokens in the input sequence) you permute all the representations throughout the network X(m) in the same way. This is key for many applications since there may not be a natural way to order the original data into a sequence of tokens. For example, there is no single ‘correct’ order to map

image patches into a one dimensional sequence.

However, this presents a problem since positional information is key in many problems and the transformer has thrown it out. The sequence ‘herbivores eat plants’ should not have the same representation (up to permutation) as ‘plants eat herbivores’. Nor should an image have the same representation as one comprising the same patches randomly permuted. Thankfully, there is a simple fix for this: the location of each token within the original dataset should be included in the token itself, or through the way it is processed. There are several options how to do this, one is to include this information directly into the embedding X(0). E.g. by simply adding the position embedding (surprisingly this works19) or concatenating. The position information can be fixed e.g. adding a vector of sinusoids of different frequencies and phases to encode position of a word in a sentence [Vaswani et al., 2017], or it can be a free parameter which is learned [Devlin et al., 2019], as it often done in image transformers. There are also approaches to include relative distance information between pairs of tokens by modifying the self-attention mechanism [Wu et al., 2021] which connects to equivariant transformers.

## 4 Application specific transformer variants

For completeness we will give some simple examples for how the standard transformer architecture above is used and modified for specific applications. This includes adding a head to the transformer blocks to carry out the desired prediction task, but also modifications to the standard construction of the body.

### 4.1 Auto-regressive language modelling

In auto-regressive language modelling the goal is to predict the next word wn in the sequence given the previous words w1:n−1, that is to return p(wn = w|w1:n−1). Two modifications are required to use the transformer for this task — a change to the body to make the architecture efficient and the addition of a head to make the predictions for the next word.

Modification to the body: auto-regressive masking. Applying the version of the transformer we have covered so far to auto-regressive prediction is computationally expensive, both during training and testing. To see this, note that AR prediction requires making a sequence of predictions: you start by predicting the first word p(w1 = w), then you predict the second given the first p(w2 = w|w1), then the third word given the first two p(w2 = w|w1,w2), and so on until you predict the last item in the sequence p(wN = w|w1:N−1). This requires applying the transformer N − 1 times with input sequences that grow by one word each time: w1,w1:2,...,w1:N−1. This is very costly at both training-time and test-time.

Fortunately, there is a neat way around this by enabling the transformer to support incremental updates whereby if you add a new token to an existing sequence, you do not change the representation for the old tokens. To make this property clear, I will define it mathematically: let the output of the incremental transformer applied to the first n words be denoted20

X(n) = transformer-incremental(w1:n). Then the output of the incremental transformer when applied to n + 1 words is X(n+1) = transformer-incremental(w1:n+1).

In the incremental transformer X(n) = X1:(nD,+1)1:n i.e. the representation of the old tokens has not changed by adding the new one. If we have this property

- 19 Vision transformers [Dosovitskiy et al., 2021]

use x(0)n = Wpn + en where pn is the nth vectorised patch, en is the learned position embedding, and W is the patch embedding matrix. Arguably it would be more intuitive to append the position embedding to the patch embedding. However, if we use the concatenation approach and consider what happens after applying a linear transform,

V

Wpn en

= V11 V12 V21 V22

Wpn en

- = V11Wpn + V12en V21Wpn + V22en
- = W′pn + e′n


we recover the additive construction, which is one hint as to why the additive construction works.

- 20 Note that I’m overloading the notation here: previously superscripts denoted layers in the transformer, but here I’m using them to denote the number of items in the input sequence.


then 1. at test-time auto-regressive generation can use incremental updates to compute the new representation efficiently, 2. at training time we can make the N auto-regressive predictions for the whole sequence p(w1 = w)p(w2 = w|w1)p(w2 = w|w1,w2)...p(wN = w|w1:N−1) in a single forwards pass.

Unfortunately, the standard transformer introduced above does not have this property due to the form of the attention used. Every token attends to every other token, so if we add a new token to the sequence then the representation for every token changes throughout the transformer. However, if we mask the attention matrix so that it is upper-triangular An,n′ = 0 when n > n′ then the representation of each word only depends on the previous words.21 This then gives us the incremental property as none of the other operations in the transformer operate across the sequence.22

Adding a head. We’re now almost set to perform auto-regressive language modelling. We apply the masked transformer block M times to the input se-

quence of words. We then take the representation at token n − 1, that is x(nM−1) which captures causal information in the sequence at this point, and generate the probability of the next word through a softmax operation

exp(gw⊤x(nM−1)) W w=1 exp(gw⊤x(nM−1))

p(wn = w|w1:n−1) = p(wn = w|x(nM−1)) =

.

Here W is the vocabulary size, the wth word is w and {gw}Ww=1 are softmax weights that will be learned.

### 4.2 Image classification

For image classification the goal is to predict the label y given the input image which has been tokenised into the sequence X(0), that is p(y|X(0)). One way of computing this distribution would be to apply the standard transformer body M times to the tokenised image patches before aggregating the final layer of the

transformer, X(M), across the sequence e.g. by spatial pooling h = Nn=1 x(nM) in order to form a feature representation for the entire image. The representation

h could then be used to perform softmax classification. An alternative approach is found to perform better [Dosovitskiy et al., 2021]. Instead we introduce a

new fixed (learned) token at the start n = 0 of the input sequence x(0)0 . At the head we use the n = 0 vector, x(0M), to perform the softmax classification. This approach has the advantage that the transformer maintains and refines a global representation of the sequence at each layer m of the transformer that is appropriate for classification.

### 4.3 More complex uses

The transformer block can also be used as part of more complicated systems e.g. in encoder-decoder architectures for sequence-to-sequence modelling for translation [Devlin et al., 2019, Vaswani et al., 2017] or in masked auto-encoders for self-supervised vision systems [He et al., 2021].

## 5 Conclusion

This concludes this basic introduction to transformers which aspired to be mathematically precise and to provide intuitions behind the design decisions.

We have not talked about loss functions or training in any detail, but this is because rather standard deep learning approaches are used for these. Briefly,

- 21 Notice that this masking operation also encodes position information since you can infer the order of the tokens from the mask.
- 22 This restriction to the attention will cause a loss of representational power. It’s an open question as to how significant this is and whether increasing the capacity of the model can mitigate it e.g. by using higher dimensional tokens, i.e. increasing D.


transformers are typically trained using the Adam optimiser. They are often slow to train compared to other architectures and typically get more unstable as training progresses. Gradient clipping, decaying learning rate schedules, and increasing batch sizes through training help to mitigate these instabilities, but often they still persist.

Acknowledgements. We thank Dr. Max Patacchiola, Sasha Shysheya, John Bronskill, Runa Eschenhagen and Jess Riedel for feedback on previous versions of this note. Richard E. Turner is supported by Microsoft, Google, Amazon, ARM, Improbable and EPSRC grant EP/T005386/1.

### References

Jimmy Lei Ba, Jamie Ryan Kiros, and Geoffrey E Hinton. Layer normalization. arXiv preprint arXiv:1607.06450, 2016.

Kaifeng Bi, Lingxi Xie, Hengheng Zhang, Xin Chen, Xiaotao Gu, and Qi Tian. Pangu-weather: A 3d high-resolution model for fast and accurate global weather forecast, 2022.

Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova. BERT: Pre-training of deep bidirectional transformers for language understanding. In Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long and Short Papers), pages 4171–4186, Minneapolis, Minnesota, June 2019. Association for Computational Linguistics. doi: 10.18653/v1/N19-1423. URL https://aclanthology.org/N19-1423.

Alexey Dosovitskiy, Lucas Beyer, Alexander Kolesnikov, Dirk Weissenborn, Xiaohua Zhai, Thomas Unterthiner, Mostafa Dehghani, Matthias Minderer, Georg Heigold, Sylvain Gelly, Jakob Uszkoreit, and Neil Houlsby. An image is worth 16x16 words: Transformers for image recognition at scale. In 9th International Conference on Learning Representations, ICLR 2021, Virtual Event, Austria, May 3-7, 2021. OpenReview.net, 2021. URL https: //openreview.net/forum?id=YicbFdNTTy.

Kaiming He, Xinlei Chen, Saining Xie, Yanghao Li, Piotr Dollár, and Ross Girshick. Masked autoencoders are scalable vision learners, 2021.

Mary Phuong and Marcus Hutter. Formal algorithms for transformers. arXiv preprint arXiv:2207.09238, 2022.

Sheng Shen, Zhewei Yao, Amir Gholami, Michael Mahoney, and Kurt Keutzer. PowerNorm: Rethinking batch normalization in transformers. In Hal Daumé III and Aarti Singh, editors, Proceedings of the 37th International Conference on Machine Learning, volume 119 of Proceedings of Machine Learning Research, pages 8741–8751. PMLR, 13–18 Jul 2020. URL https: //proceedings.mlr.press/v119/shen20e.html.

Christian Szegedy, Sergey Ioffe, Vincent Vanhoucke, and Alexander Alemi. Inception-v4, inception-resnet and the impact of residual connections on learning. In Proceedings of the AAAI conference on artificial intelligence, volume 31, 2017.

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N Gomez, Lukasz Kaiser, and Illia Polosukhin. Attention is all you need. In I. Guyon, U. Von Luxburg, S. Bengio, H. Wallach,

R. Fergus, S. Vishwanathan, and R. Garnett, editors, Advances in Neural Information Processing Systems, volume 30. Curran Associates, Inc., 2017. URL https://proceedings.neurips.cc/paper_files/paper/ 2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf.

K. Wu, H. Peng, M. Chen, J. Fu, and H. Chao. Rethinking and improving relative position encoding for vision transformer. In 2021 IEEE/CVF International Conference on Computer Vision (ICCV), pages 10013–10021, Los Alamitos, CA, USA, oct 2021. IEEE Computer Society. doi: 10.1109/ ICCV48922.2021.00988. URL https://doi.ieeecomputersociety.org/ 10.1109/ICCV48922.2021.00988.

Ruibin Xiong, Yunchang Yang, Di He, Kai Zheng, Shuxin Zheng, Chen Xing, Huishuai Zhang, Yanyan Lan, Liwei Wang, and Tieyan Liu. On layer normalization in the transformer architecture. In Hal Daumé III and Aarti Singh, editors, Proceedings of the 37th International Conference on Machine Learning, volume 119 of Proceedings of Machine Learning Research, pages 10524– 10533. PMLR, 13–18 Jul 2020. URL https://proceedings.mlr.press/ v119/xiong20b.html.

