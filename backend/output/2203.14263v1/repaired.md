## A General Survey on Attention Mechanisms in Deep Learning

Gianni Brauwers and Flavius Frasincar

### arXiv:2203.14263v1 [cs.LG] 27 Mar 2022

Abstract—Attention is an important mechanism that can be employed for a variety of deep learning models across many different domains and tasks. This survey provides an overview of the most important attention mechanisms proposed in the literature. The various attention mechanisms are explained by means of a framework consisting of a general attention model, uniform notation, and a comprehensive taxonomy of attention mechanisms. Furthermore, the various measures for evaluating attention models are reviewed, and methods to characterize the structure of attention models based on the proposed framework are discussed. Last, future work in the field of attention models is considered.

Index Terms—Attention models, deep learning, introductory and survey, neural nets, supervised learning

1 INTRODUCTION

# T

HE idea of mimicking human attention first arose in the field of computer vision [1], [2] in an attempt to reduce

the computational complexity of image processing while improving performance by introducing a model that would only focus on specific regions of images instead of the entire picture. Although, the true starting point of the attention mechanisms we know today is often attributed to originate in the field of natural language processing [3]. Bahdanau et al. [3] implement attention in a machine translation model to address certain issues with the structure of recurrent neural networks. After Bahdanau et al. [3] emphasized the advantages of attention, the attention techniques were refined [4] and quickly became popular for a variety of tasks, such as text classification [5], [6], image captioning [7], [8], sentiment analysis [6], [9], and speech recognition [10], [11], [12].

Attention has become a popular technique in deep learning for several reasons. Firstly, models that incorporate attention mechanisms attain state-of-the-art results for all of the previously mentioned tasks, and many others. Furthermore, most attention mechanisms can be trained jointly with a base model, such as a recurrent neural network or a convolutional neural network using regular backpropagation [3]. Additionally, attention introduces a certain type of interpretation into neural network models [8] that are generally known to be highly complicated to interpret. Moreover, the popularity of attention mechanisms was additionally boosted after the introduction of the Transformer model [13] that further proved how effective attention can be. Attention was originally introduced as an extension to recurrent neural networks [14]. However, the Transformer model proposed in [13] poses a major development in attention research as it demonstrates that the attention mechanism is sufficient to build a state-of-the-art model. This means that disadvantages, such as the fact that recurrent neural networks are particularly difficult to parallelize, can

G. Brauwers and F. Frasincar are with the Erasmus School of Economics, Erasmus University Rotterdam, 3000 DR, Rotterdam, the Netherlands (email: {frasincar, brauwers}@ese.eur.nl). Manuscript received July 6, 2020; revised June 21, 2021; Corresponding author: F. Frasincar

be circumvented. As was the case for the introduction of the original attention mechanism [3], the Transformer model was created for machine translation, but was quickly adopted to be used for other tasks, such as image processing [15], video processing [16], and recommender systems [17].

The purpose of this survey is to explain the general form of attention, and provide a comprehensive overview of attention techniques in deep learning. Other surveys have already been published on the subject of attention models. For example, in [18], a survey is presented on attention in computer vision, [19] provides an overview of attention in graph models, and [20], [21], [22] are all surveys on attention in natural language processing. This paper partly builds on the information presented in the previously mentioned surveys. Yet, we provide our own significant contributions. The main difference between this survey and the previously mentioned ones is that the other surveys generally focus on attention models within a certain domain. This survey, however, provides a cross-domain overview of attention techniques. We discuss the attention techniques in a general way, allowing them to be understood and applied in a variety of domains. Furthermore, we found the taxonomies presented in previous surveys to be lacking the depth and structure needed to properly distinguish the various attention mechanisms. Additionally, certain significant attention techniques have not yet been properly discussed in previous surveys, while other presented attention mechanisms seem to be lacking either technical details or intuitive explanations. Therefore, in this paper, we present important attention techniques by means of a single framework using a uniform notation, a combination of both technical and intuitive explanations for each presented attention technique, and a comprehensive taxonomy of attention mechanisms.

The structure of this paper is as follows. Section 2 introduces a general attention model that provides the reader with a basic understanding of the properties of attention and how it can be applied. One of the main contributions of this paper is the taxonomy of attention techniques presented in Section 3. In this section, attention mechanisms are explained and categorized according to the presented

| | |
|---|---|
|Feature Model| |
| | |


| | |
|---|---|
|Attention Model| |
| | |
| | |


| | |
|---|---|
|Output Model| |
| | |
| | |


| | |
|---|---|
| | |
|Query Model| |
| | |


Fig. 1. An illustration of the general structure of the task model.

|Keys| |
|---|---|
| | |


|Values| |
|---|---|
| | |


|Attention Scores| |
|---|---|
| | |


|Attention Alignment| |
|---|---|
| | |


|Weighted Average|
|---|


taxonomy. Section 4 provides an overview of performance measures and methods for evaluating attention models. Furthermore, the taxonomy is used to evaluate the structure of various attention models. Lastly, in Section 5, we give our conclusions and suggestions for further research.

## 2 GENERAL ATTENTION MODEL

This section presents a general form of attention with corresponding notation. The notation introduced here is based on the notation that was introduced in [23] and popularized in [13]. The framework presented in this section is used throughout the rest of this paper.

To implement a general attention model, it is necessary to first describe the general characteristics of a model that can employ attention. First of all, we will refer to the complete model as the task model, of which the structure is presented in Fig. 1. This model simply takes an input, carries out the specified task, and produces the desired output. For example, the task model can be a language model that takes as input a piece of text, and produces as output a summary of the contents, a classification of the sentiment, or the text translated word for word to another language. Alternatively, the task model can take an image, and produce a caption or segmentation for that image. The task model consists of four submodels: the feature model, the query model, the attention model, and the output model. In Subsection 2.1, the feature model and query model are discussed, which are used to prepare the input for the attention calculation. In Subsection 2.2, the attention model and output model are discussed, which are concerned with producing the output.

2.1 Attention Input Suppose the task model takes as input the matrix X ∈ Rd

x×nx, where dx represents the size of the input vectors and nx represents the amount of input vectors. The columns in this matrix can represent the words in a sentence, the pixels in an image, the characteristics of an acoustic sequence, or any other collection of inputs. The feature model is then employed to extract the nf feature vectors f1,...,fn

f from X, where df represents the size of the feature vectors. The feature model can be a recurrent neural network (RNN), a convolutional neural network (CNN), a simple embedding layer, a linear transformation of the original data, or no transformation at all. Essentially, the feature model consists of all the steps that transform the original input X into the feature vectors f1,...,fn

f ∈ Rd

f that the attention model will attend to.

Fig. 2. The inner mechanisms of the general attention module.

To determine which vectors to attend to, the attention model requires the query q ∈ Rd

q, where dq indicates the size of the query vector. This query is extracted by the query model, and is generally designed based on the type of output that is desired of the model. A query tells the attention model which feature vectors to attend to. It can be interpreted literally as a query, or a question. For example, for the task of image captioning, suppose that one uses a decoder RNN model to produce the output caption based on feature vectors obtained from the image by a CNN. At each prediction step, the hidden state of the RNN model can be used as a query to attend to the CNN feature vectors. In each step, the query is a question in the sense that it asks for the necessary information from the feature vectors based on the current prediction context.

### 2.2 Attention Output

The feature vectors and query are used as input for the attention model. This model consists of a single, or a collection of general attention modules. An overview of a general attention module is presented in Fig. 2. The input of the general attention module is the query q ∈ Rd

q, and the matrix of feature vectors F = [f1,...,fn

f×nf. Two separate matrices are extracted from the matrix F: the keys matrix K = [k1,...,kn

] ∈ Rd

f

k×nf, and the values matrix V = [v1,...,vn

] ∈ Rd

f

v×nf, where dk and dv indicate, respectively, the dimensions of the key vectors (columns of K) and value vectors (columns of V ). The general way of obtaining these matrices is through a linear transformation of F using the weight matrices WK ∈ Rd

] ∈ Rd

f

k×df and WV ∈ Rd

v×df, for K and V , respectively. The calculations of K and V are presented in (1). Both weight matrices can be learned during training or predefined by the researcher. For example, one can choose to define both WK and WV as equal to the identity matrix to retain the original feature vectors. Other ways of defining the keys and the values are also possible, such as using completely separate inputs for the keys and values. The only constraint to be obeyed is that the number of columns in K and V remains the same.

. (1)

###### × F

###### × F

##### K

###### = WK

##### , V

###### = WV

dk×nf

dk×df

df ×nf

dv×nf

dv×df

df ×nf

The goal of the attention module is to produce a weighted average of the value vectors in V . The weights used to produce this output are obtained via an attention scoring and alignment step. The query q and the keys matrix K are used to calculate the vector of attention scores

f. This is done via the score function score(), as illustrated in (2).

] ∈ Rn

e = [e1,...,en

f

= score( q

). (2)

el

##### , kl

1×1

dq×1

dk×1

As discussed before, the query symbolizes a request for information. The attention score el represents how important the information contained in the key vector kl is according to the query. If the dimensions of the query and key vectors are the same, an example of a score function would be to take the dot-product of the vectors. The different types of score functions are further discussed in Section 3.2.1.

Next, the attention scores are processed further through an alignment layer. The attention scores can generally have a wide range outside of [0,1]. However, since the goal is to produce a weighted average, the scores are redistributed via an alignment function align() as defined in (3).

= align( el

), (3)

al

##### ; e

1×1

1×1

nf ×1

where al ∈ R1 is the attention weight corresponding to the lth value vector. One example of an alignment function would be to use a softmax function, but the various other alignment types are discussed in Section 3.2.2. The attention weights provide a rather intuitive interpretation for the attention module. Each weight is a direct indication of how important each feature vector is relative to the others for this particular problem. This can provide us with a more in-depth understanding of the model behaviour, and the relations between inputs and outputs. The vector of attention weights a = [a1,...,an

f is used to produce the context vector c ∈ Rd

] ∈ Rn

f

v by calculating a weighted average of the columns of the values matrix V , as shown in (4).

nf

. (4)

× vl

al

##### c

=

1×1

dv×1

dv×1

l=1

As illustrated in Fig. 1, the context vector is then used in the output model to create the output yˆ. This output model translates the context vector into an output prediction. For example, it could be a simple softmax layer that takes as input the context vector c, as shown in (5).

= softmax( Wc

), (5)

× c

##### yˆ

+ bc

dy×1

dy×dv

dv×1

dy×1

where dy is the number of output choices or classes, and Wc ∈ Rd

y×dv and bc ∈ Rd

y are trainable weights.

### 2.3 Attention Applications

Attention is a rather general mechanism that can be used in a wide variety of problem domains. Consider the task of machine translation using an RNN model. Also, consider the problem of image classification using a basic CNN model. While an RNN produces a sequence of hidden state vectors, a CNN creates feature maps, where each region in the image is represented by a feature vector. The RNN hidden states are organized sequentially, while the CNN feature maps are organized spatially. Yet, attention can still be applied in both situations, since the attention mechanism does not inherently depend on the organization of the feature vectors. This characteristic makes attention easy to implement in a wide variety of models in different domains.

Another domain where attention can be applied is audio processing [24], [25]. Acoustic sequences can be represented by a sequence of feature vectors that relate to certain time periods of the audio sample. These vectors could simply be the raw input audio, or they can be extracted via, for example, an RNN or CNN. Video processing is another domain where attention can be applied intuitively [26], [27]. Video data consists of sequences of images, so attention can be applied to the individual images, as well as the entire sequence. Recommender systems often incorporate a user’s interaction history to produce recommendations. Feature vectors can be extracted based on, for example, the id’s or other characteristics of the products the user interacted with, and attention can be applied to them [28]. Attention can generally also be applied to many problems that use a time series as input, be it medical [29], financial [30], or anything else, as long as feature vectors can be extracted.

The fact that attention does not rely on the organization of the feature vectors allows it to be applied to various problems that each use data with different structures, as illustrated by the previous domain examples. Yet, this can be taken even further by applying attention to data where there is irregular structure. For example, protein structures, city traffic flows, and communication networks cannot always be represented using neatly structured organizations, such as sequences, like time series, or grids, like images. In such cases, the different aspects of the data are often represented as nodes in a graph. These nodes can be represented by feature vectors, meaning that attention can be applied in domains that use graph-structured data as well [19], [31].

In general, attention can be applied to any problem for which a set of feature vectors can be defined or extracted. As such, the general attention model presented in Fig. 2 is applicable to a wide range of domains. The problem, however, is that there is a large variety of different applications and extensions of the general attention module. As such, in Section 3, a comprehensive overview is provided of a collection of different attention mechanisms.

## 3 ATTENTION TAXONOMY

There are many different types of attention mechanisms and extensions, and a model can use different combinations of these attention techniques. As such, we propose a taxonomy that can be used to classify different types of attention mechanisms. Fig. 3 provides a visual overview of the different categories and subcategories that the attention mechanisms can be organized in. The three major categories are based on whether an attention technique is designed to handle specific types of feature vectors (feature-related), specific types of model queries (query-related), or whether it is simply a general mechanism that is related to neither the feature model, nor the query model (general). Further explanations of these categories and their subcategories are provided in the following subsections. Each mechanism discussed in this section is either a modification to the existing inner mechanisms of the general attention module presented in Section 2, or an extension of it.

The presented taxonomy can also be used to analyze the architecture of attention models. Namely, the major categories and their subcategories can be interpreted as

Attention Mechanisms

| | |
|---|---|
|Feature-Related| |
| || |
|---|
|Multiplicity|
| |
<br><br>|Levels|
|---|
<br><br>Singular<br><br>Rotatory|


| | |
|---|---|
|General| |
| || |
|---|
|Scoring|
| |
<br><br>|Alignment|
|---|
<br><br>Additive<br><br>Scaled General Biased Activated Similarity<br><br>Global/Soft Hard Local Reinforced|


| | |
|---|---|
|Query-Related| |
| | |
| || |
|---|
|Type|
| |
<br><br>Basic Specialized<br><br>Singular|


Scoring

r Features Attention

Multiplicative Scoring Multiplicative Scoring l Scoring General Scoring

Alternating Co-Attention Interactive Co-Attention

Queries zed Queries Self-Attentive Queries

Coarse-Grained Co-Attention

Fine-Grained Co-Attention Multi-Grained Co-Attention

Parallel Co-Attention

d General Scoring ty Scoring

Query Attention Multi-Head Attention Multi-Hop Attention Capsule-Based Attention

ry Attention

| |
|---|
|Multiplicity|
| |


oft Alignment Alignment

Single-Level Attention Attention-via-Attention Hierarchical Attention

Alignment ced Alignment

|Representations|
|---|


Single-Representational Attention Multi-Representational Attention

|Dimensionality|
|---|


Single-Dimensional Attention Multi-Dimensional Attention

Fig. 3. A taxonomy of attention mechanisms.


TABLE 1 Notation.

Symbol Description F Matrix of size df × nf containing the feature vectors

f1, . . . , fnf ∈ Rdf as columns. These feature vectors are extracted by the feature model.

K Matrix of size dk × nf containing the key vectors

k1, . . . , knf ∈ Rdk as columns. These vectors are used to calculate the attention scores.

- V Matrix of size dv × nf containing the value vectors


v1, . . . , vnf ∈ Rdv as columns. These vectors are used to calculate the context vector.

WK Weights matrix of size dk × df used to create the K

matrix from the F matrix.

WV Weights matrix of size dv × df used to create the V

matrix from the F matrix.

q Query vector of size dq. This vector essentially represents a question, and is used to calculate the attention scores.

c Context vector of size dv. This vector is the output of the

attention model.

e Score vector of size dnf containing the attention scores

e1, . . . , enf ∈ R1. These are used to calculate the attention weights.

a Attention weights vector of size dnf containing the at-

tention weights a1, . . . , anf ∈ R1. These are the weights used in the calculation of the context vector.

orthogonal dimensions of an attention model. An attention model can consist of a combination of techniques taken from any or all categories. Some characteristics, such as the scoring and alignment functions, are generally required for any attention model. Other mechanisms, such as multihead attention or co-attention are not necessary in every situation. Lastly, in Table 1, an overview of used notation with corresponding descriptions is provided.

### 3.1 Feature-Related Attention Mechanisms

Based on a particular set of input data, a feature model extracts feature vectors so that the attention model can

attend to these various vectors. These features may have specific structures that require special attention mechanisms to handle them. These mechanisms can be categorized to deal with one of the following feature characteristics: the multiplicity of features, the levels of features, or the representations of features.

3.1.1 Multiplicity of Features

For most tasks, a model only processes a single input, such as an image, a sentence, or an acoustic sequence. We refer to such a mechanism as singular features attention. Other models are designed to use attention based on multiple inputs to allow one to introduce more information into the model that can be exploited in various ways. However, this does imply the presence of multiple feature matrices that require special attention mechanisms to be fully used. For example, [32] introduces a concept named co-attention to allow the proposed visual question answering (VQA) model to jointly attend to both an image and a question.

Co-attention mechanisms can generally be split up into two groups [33]: coarse-grained co-attention and fine-grained co-attention. The difference between the two groups is the way attention scores are calculated based on the two feature matrices. Coarse-grained attention mechanisms use a compact representation of one feature matrix as a query when attending to the other feature vectors. Fine-grained co-attention, on the other hand, uses all feature vectors of one input as queries. As such, no information is lost, which is why these mechanisms are called fine-grained.

As an example of coarse-grained co-attention, [32] proposes an alternating co-attention mechanism that uses the context vector (which is a compact representation) from one attention module as the query for the other module, and vice versa. Alternating co-attention is presented in Fig. 4. Given a set of two input matrices X(1) and X(2), features are extracted by a feature model to produce the feature matrices F(1) ∈ Rd

(1)

f ×n(1)f and F(2) ∈ Rd

(2)

f ×n(2)f , where d(1)f

 (1)

 (1)

Attention Module1

 (2)

Attention  (1) Module2

 (2)

Attention Module1

 (0)

Fig. 4. An illustration of alternating co-attention.


 (1)  (2)

 (1)  (2)

Attention Module1

Attention Module2

|Mean| |
|---|---|
| | (1)|


Mean

 (2)

 (2)

 (1)

Fig. 5. An illustration of interactive co-attention.

and d(2)f represent, respectively, the dimension of the feature vectors extracted from the first and second inputs, while

n(1)f and n(2)f represent, respectively, the amount of feature vectors extracted from the first and second inputs. In [32],

co-attention is used for VQA, so the two input matrices are the image data and the question data, for which the feature model for the image consists of a CNN model, and the feature model for the question consists of word embeddings, a convolutional layer, a pooling layer, and an LSTM model. Firstly, attention is calculated for the first set of features F(1) without the use of a query (Attention Module1 in Fig. 4). In [32], an adjusted additive attention score function is used for this attention mechanism. The general form of the regular additive score function can be seen in (6).

score( q

×act(W1

), (6)

) = wT

× q

× kl

##### , kl

###### + W2

+ b

dq×1

dk×1

1×dw

dw×dq

dq×1

dw×dk

dk×1

dw×1

where act() is a non-linear activation function, and w ∈ Rd

w×dq, W2 ∈ Rd

w×dk, and b ∈ Rd

w are trainable weights matrices, for which dw is a predefined dimension of the weight matrices. A variant of this score function adapted to be calculated without a query for the application at hand can be seen in (7).

w, W1 ∈ Rd

× kl(1)

e(0)l

× act(W(1)

= w(1)T

(1) k

(1) k ×1

1×1

1×dw

dw×d

d

), (7)

+ b(1)

dw×1

w×d(1)k , and b(1) ∈ Rd

where w(1) ∈ Rd

w, W(1) ∈ Rd

w are

trainable weight matrices for Attention Module1, kl(1) ∈ Rd

(1)

k is the lth column of the keys matrix K(1) that was

- obtained from F(1) via a linear transformation (see (1)), for which dw is a prespecified dimension of the weight matrices

and d(1)k is a prespecified dimension of the key vectors.

Perhaps one may wonder why the query is absent when calculating attention in this manner. Essentially, the query in this attention model is learned alongside the other trainable parameters. As such, the query can be interpreted as a general question: ”Which feature vectors contain the most important information?”. This is also known as a selfattentive mechanism, since attention is calculated based only on the feature vectors themselves. Self-attention is explained in more detail in Subsection 3.3.1.

The scores are combined with an alignment function

- (see (3)), such as the softmax function, to create attention weights used to calculate the context vector c(0) ∈ Rd(1)v
- (see (4)). This context vector is not used as the output of the attention model, but rather as a query for calculating the context vector c(2) ∈ Rd(2)v , based on the second feature


matrix F(2), where d(2)v is the dimension of the value vectors

- obtained from F(2) via a linear transformation (see (1)). For


this module (Attention Module2 in Fig. 4), attention scores are calculated using another score function with c0 as query input, as presented in (8). Any function can be used in this situation, but an additive function is used in [32].

e(2)l

, kl(2)

= score( c(0)

). (8)

(1) v ×1

(2) k ×1

1×1

d

d

These attention scores are then used to calculate attention weights using, for example, a softmax function as alignment function, after which the context vector c(2) can be derived as a weighted average of the second set of value vectors. Finally, the context vector c(2) is used as a query for the first attention module, which will produce the context vector c(1) for the first feature matrix F(1). Attention scores are calculated according to (9). In [32], the same function and weight matrices as seen in (7) are used, but with an added query making it the same as the general additive score function (see (6)). The rest of the attention calculation is similar as before.

e(1)l

, kl(1)

= score( c(2)

). (9)

(2) v ×1

(1) k ×1

1×1

d

d

The produced context vectors c(1) and c(2) are concatenated and used for prediction in the output model. Alternating co-attention inherently contains a form of sequentiality due to the fact that context vectors need to be calculated one after another. This may come with a computational disadvantage since it is not possible to parallelize. Instead of using a sequential mechanism like alternating co-attention, [34] proposes the interactive co-attention mechanism that can calculate attention on both feature matrices in parallel, as depicted in Fig. 5. Instead of using the context vectors as queries, unweighted averages of the key vectors are used as queries. The calculation of the average keys are provided in (10), and the calculation of the attention scores are shown in (11). Any score function can be used in this case, but an additive score function is used in [34].

###### k¯(1)

- d

(1) k ×1

=

1 n(1)f

n(1)f

l=1

kl(1)

d

(1) k ×1

, k¯(2)

d

(2) k ×1

=

1 n(2)f

n(2)f

l=1

kl(2)

d

(2) k ×1

; (10)

- e(1)l


, kl(1)

), e(2)l

, kl(2)

= score( k¯(2)

= score( k¯(1)

). (11)

(1) k ×1

(2) k ×1

(2) k ×1

(1) k ×1

1×1

1×1

d

d

d

d

From the attention scores, attention weights are created via an alignment function, and are used to produce the context vectors c(1) and c(2).

While coarse-grained co-attention mechanisms use a compact representation of one input to use as a query when

calculating attention for another input, fine-grained coattention considers every element of each input individually when calculating attention scores. In this case, the query becomes a matrix. An example of fine-grained co-attention is parallel co-attention [32]. Similarly to interactive coattention, parallel co-attention calculates attention on the two feature matrices at the same time, as shown in Fig. 6. We start by evaluating the keys matrices K(1) ∈ Rd

k ×n(1)f and K(2) ∈ Rd

(1)

k ×n(2)f that are obtained by linearly transforming

(2)

the feature matrices F(1) and F(2), where d(1)k and d(2)k are prespecified dimensions of the keys. The idea is to use the

keys matrix from one input as the query for calculating attention on the other input. However, since K(1) and K(2) have completely different dimensions, an affinity matrix A ∈ Rn

f ×n(2)f is calculated that is used to essentially translate one keys matrix to the space of the other keys. In [32], A is calculated as shown in (12).

(1)

##### A

(2) f

(1) f ×n

n

T

= act( K(1)

(1) k

(1) f ×d

n

###### × WA

(2) k

(1) k ×d

d

), (12)

###### × K(2)

(2) f

(2) k ×n

d

k ×d(2)k is a trainable weights matrix and act() is an activation function for which the tanh() function is used in [32]. [35] proposes a different way of calculating this matrix, i.e., one can use (13) to calculate each individual element Ai,j of the matrix A.

(1)

where WA ∈ Rd

,kj(2)

,ki(1)

◦ kj(2)

× concat(ki(1)

), (13)

= wAT

Ai,j

1×1

1×3dk

dk×1

dk×1

dk×1

dk×1

k denotes a trainable vector of weights, concat() denotes vector concatenation, and ◦ denotes element-wise multiplication, also known as the Hadamard product. Note that the keys of each keys matrix in this case must have the same dimension dk for the elementwise multiplication to work. The affinity matrix can be interpreted as a similarity matrix for the columns of the two keys matrices, and helps translate, for example, image keys to the same space as the keys of the words in a sentence, and vice versa. The vectors of attention scores e(1) and e(2) can be calculated using an altered version of the additive score function as presented in (14) and (15). The previous attention score examples in this survey all used a score function to calculate each attention score for each value vector individually. However, (14) and (15) are used to calculate the complete vector of all attention scores. Essentially, the attention scores are calculated in an aggregated form.

where wA ∈ R3d

- e(1)

1×n

(1) f

= w1

1×dw

×act(W2

dw×d

(2) k

× K(2)

d

(2) k ×n

(2) f

× AT

n

(2) f ×n

(1) f

+ W1

dw×d

(1) k

× K(1)

d

(1) k ×n

(1) f

); (14)

- e(2)


(2) f

1×n

×act(W1

###### × K(1)

##### × A

= w2

(1) k ×n

(1) f

(1) f ×n

(1) k

1×dw

dw×d

d

n

), (15)

###### × K(2)

###### + W2

(2) f

(2) k

(2) k ×n

(2) f

dw×d

d

w×d(1)k , and

where w1 ∈ Rd

w, w2 ∈ Rd

w, W1 ∈ Rd

w×d(2)k are trainable weight matrices, for which dw is a prespecified dimension of the weight matrices. Note that tanh() is used in [32] for the activation function, and the feature matrices are used as the key matrices. In that case, the affinity matrix A can be seen as a translator between feature spaces. As mentioned before, the affinity matrix is essentially a similarity matrix for the key vectors of the two

- W2 ∈ Rd


 (1)  (2)

 (1)  (2)

Attention Module1

Attention Module2

Affinity Matrix

 

 (2)

 (1)

Fig. 6. An illustration of parallel co-attention.

inputs. In [33], this fact is used to propose a different way of determining attention scores. Namely, one could take the maximum similarity value in a row or column as the attention score, as shown in (16).

e(1)i

, e(2)j

= max

= max

. (16)

Ai,j

Ai,j

(2) f

(1) f

1×1

1×1

1×1

1×1

j=1,...,n

i=1,...,n

Next, the attention scores are used to calculate attention weights using an alignment function, so that two context vectors c(1) and c(2) can be derived as weighted averages of the value vectors that are obtained from linearly transforming the features. For the alignment function, [32] proposes to use a softmax function, and the value vectors are simply set equal to the feature vectors. The resulting context vectors can be either concatenated or added together.

Finally, coarse-grained and fine-grained co-attention can be combined to create an even more complex co-attention mechanism. [33] proposes the multi-grained co-attention mechanism that calculates both coarse-grained and finegrained co-attention for two inputs. Each mechanism produces one context vector per input. The four resulting context vectors are concatenated and used in the output model for prediction.

A mechanism separate from co-attention that still uses multiple inputs is the rotatory attention mechanism [36]. This technique is typically used in a text sentiment analysis setting where there are three inputs involved: the phrase for which the sentiment needs to be determined (target phrase), the text before the target phrase (left context), and the text after the target phrase (right context). The words in these three inputs are all encoded by the feature model, producing the

t

f×ntf, Fl = [f1l,...,fnll

] ∈ Rd

following feature matrices: Ft = [f1t,...,fntt

f

l

f×nlf, and Fr = [f1r,...,fnrr

] ∈ Rd

] ∈

f

f

r f×nrf, for the target phrase words, left context words, and right context words, respectively, where dtf, dlf, and drf represent the dimensions of the feature vectors for the corresponding inputs, and ntf, nlf, and nrf represent the number of feature vectors for the corresponding inputs. The feature model used in [36] consists of word embeddings and separate Bi-LSTM models for the target phrase, the left context, and the right context. This means that the feature vectors are in fact the hidden state vectors obtained from the Bi-LSTM models. Using these features, the idea is to extract a single vector r from the inputs such that a softmax layer can be used for classification. As such, we are now faced with two challenges: how to represent the inputs as a single vector, and how to incorporate the information from the left and right context into that vector. [36] proposes to use the rotatory attention mechanism for this purpose.

Rd

Firstly, a single target phrase representation is created by using a pooling layer that takes the average over the columns of Ft, as shown in (17).

ntf

1 ntf

. (17)

##### rt

fit

=

dt f ×1

dt f ×1

i=1

rt is then used as a query to create a context vector out of the left and right contexts, separately. For example, for the

∈ Rdlk and value vectors v1l,...,vnl l

left context, the key vectors k1l ,...,knl l

f

∈ Rdlv are extracted from the left context feature vectors f1l,...,fnll

f

l

∈ Rd

f, similarly as before, where

f

dlk and dlv are the dimensions of the key and value vectors, respectively. Note that [36] proposes to use the original

feature vectors as keys and values, meaning that the linear transformation consists of a multiplication by an identity matrix. Next, the scores are calculated using (18).

). (18)

= score( rt

, kil

eli

dt f ×1

dl k×1

1×1

For the score function, [36] proposes to use an activated general score function [34] with a tanh activation function. The attention scores can be combined with an alignment function and the corresponding value vectors to produce the context vector rl ∈ Rdlv. The alignment function used in [36] takes the form of a softmax function. An analogous procedure can be performed to obtain the representation of the right context, rr. These two context representations can then be used to create new representations of the target phrase, again, using attention. Firstly, the key vectors k1t,...,knt t

∈ Rdtk and value vectors v1t,...,vntt

f

∈ Rdtv are extracted from the target phrase feature vectors f1t,...,fntt

f

t

∈ Rd

f,

f

similarly as before, using a linear transformation, where dtk and dtv are the dimensions of the key and value vectors, respectively. Note, again, that the original feature vectors as keys and values in [36]. The attention scores for the leftaware target representation are then calculated using (19).

el

). (19)

= score( rl

, kit

t i

dt k×1

dl

v×1

1×1

The attention scores can be combined with an alignment function and the corresponding value vectors to produce the context vector rl

∈ Rdtv. For this attention calculation, [34] proposes to use the same score and alignment functions as before. The right-aware target representation rr

t

t can be calculated in a similar manner. Finally, to obtain the full representation vector r that is used to determine the classification, the vectors rl, rr, rl

t are concatenated together, as shown in (20).

t, and rr

= concat( rl

). (20)

, rr

, rl

, rr

##### r

t dt

t dt

(dl

v+dr

v+dt

v+dt

dl

dr

v)×1

v×1

v×1

v×1

v×1

To summarize, rotatory attention uses the target phrase to compute new representations for the left and right context using attention, and then uses these left and right representations to calculate new representations for the target phrase. The first step is designed to capture the words in the left and right contexts that are most important to the target phrase. The second step is there to capture the

most important information in the actual target phrase itself. Essentially, the mechanism rotates attention between the target and the contexts to improve the representations.

There are many applications where combining information from different inputs into a single model can be highly beneficial. For example, in the field of medical data, there are often many different types of data available, such as various scans or documents, that can provide different types of information. In [37], a co-attention mechanism is used for automatic medical report generation to attend to both images and semantic tags simultaneously. Similarly, in [38], a co-attention model is proposed that combines general demographics features and patient medical history features to predict future health information. Additionally, an ablation study is used in [38] to show that the co-attention part of the model specifically improves performance. A field where multi-feature attention has been extensively explored is the domain of recommender systems. For example, in [39], a coattention network is proposed that attends to both product reviews and the reviews a user has written. In [40], a model is proposed for video recommendation that attends to both user features and video features. Co-attention techniques have also been used in combination with graph networks for the purpose of, for example, reading comprehension across multiple documents [41] and fake news detection [42]. In comparison to co-attention, rotatory attention has typically been explored only in the field of sentiment analysis, which is most likely due to the specific structure of the data that is necessary to use this technique. An implementation of rotatory attention is proposed in [43] for sentiment analysis, where the mechanism is extended by repeating the attention rotation to iteratively further improve the representations.

3.1.2 Feature Levels

The previously discussed attention mechanisms process data at a single level. We refer to these attention techniques as single-level attention mechanisms. However, some data types can be analyzed and represented on multiple levels. For example, when analyzing documents, one can analyze the document at the sentence level, word level, or even the character level. When representations or embeddings of all these levels are available, one can exploit the extra levels of information. For example, one could choose to perform translation based on either just the characters, or just the words of the sentence. However, in [44], a technique named attention-via-attention is introduced that allows one to incorporate information from both the character, and the word levels. The idea is to predict the sentence translation character-by-character, while also incorporating information from a word-level attention module.

To begin with, a feature model (consisting of, for example, word embeddings and RNNs) is used to encode the input sentence into both a character-level feature matrix F(c) ∈ Rd

f ×n(fc), and a word-level feature matrix F(w) ∈ Rd

(c)

f ×n(fw), where d(fc) and n(fc) represent, respectively, the dimension of the embeddings of the characters, and the number of characters, while d(fw) and n(fw) represent the same but at the word level. It is crucial for this method that each level in the data can be represented or embedded. When attempting to predict a character in the translated

(w)

Attention ModuleC

Attention ModuleW

Fig. 7. An illustration of attention-via-attention.

q is created by the query model (like a character-level RNN), where dq is the dimension of the query vectors. As illustrated in Fig. 7, the query is used to calculate attention on the word-level feature vectors F(w). This generates the context vector c(w) ∈ Rd(vw), where d(vw) represents the dimension of the value vectors for the wordlevel attention module. This context vector summarizes which words contain the most important information for predicting the next character. If we know which words are most important, then it becomes easier to identify which characters in the input sentence are most important. Thus, the next step is to attend to the character-level features in F(c), with an additional query input: the word-level context vector c(w). The actual query input for the attention model will therefore be the concatenation of the query q(c) and the word context vector c(w). The output of this character-level attention module is the context vector c(c). The complete context output of the attention model is the concatenation of the word-level, and character-level context vectors.

sentence, a query q(c) ∈ Rd

The attention-via-attention technique uses representations for each level. However, accurate representations may not always be available for each level of the data, or it may be desirable to let the model create the representations during the process by building them from lower level representations. A technique referred to as hierarchical attention [5] can be used in this situation. Hierarchical attention is another technique that allows one to apply attention on different levels of the data. Yet, the exact mechanisms work quite differently compared to attention-via-attention. The idea is to start at the lowest level, and then create representations, or summaries, of the next level using attention. This process is repeated till the highest level is reached. To make this a little clearer, suppose one attempts to create a model for document classification, similarly to the implementation from [5]. We analyze a document containing nS sentences, with the sth sentence containing ns words, for s = 1,...,nS. One could use attention based on just the collection of words to classify the document. However, a significant amount of important context is then left out of the analysis, since the model will consider all words as a single long sentence, and will therefore not consider the context within the separate sentences. Instead, one can use the hierarchical structure of a document (words form sentences, and sentences form the document).

Fig. 8 illustrates the structure of hierarchical attention. For each sentence in the document, a sentence representation c(s) ∈ Rd(vS) is produced, for s = 1,...,nS, where d(vS) is the dimension of the value vectors used in the attention model for sentence representations (Attention ModuleS in

 (1)

 (1)

Attention ModuleS

| (2)| |
|---|---|
| (  )| |


 (2)

Attention ModuleS

 ( )

Attention ModuleD

…

 (  )

Attention ModuleS

Fig. 8. An illustration of hierarchical attention.

Fig. 8). The representation is a context vector from an attention module that essentially summarizes the sentence. Each sentence is first put through a feature model to extract the feature matrix F(s) ∈ Rd

###### (S)

f ×ns, for s = 1,...,nS, where d(fS) represents the dimension of the feature vector for each word, and ns represents the amount of words in sentence s. For extra clarification, the columns of F(s) are feature vectors that correspond to the words in sentence s. As shown in Fig. 8, each feature matrix F(s) is used as input for an attention model, which produces the context vector c(s), for each s = 1,...,nS. No queries are used in this step, so it can be considered a self-attentive mechanism. The context vectors are essentially summaries of the words in the sentences. The matrix of context vectors C = [c(1),...,c(n

S)] ∈ Rd(vS)×nS is constructed by grouping all the obtained context vectors together as columns. Finally, attention is calculated using C as feature input, producing the representation of the entire document in the context vector c(D) ∈ Rd(vD), where d(vD) is the dimension of the value vectors in the attention model for document representation (Attention ModuleD in Fig. 8). This context vector can be used to classify the document, since it is essentially a summary of all the sentences (and therefore also the words) in the document.

Multi-level models can be used in a variety of tasks. For example, in [28], hierarchical attention is used in a recommender system to model user preferences at the longterm level and the short-term level. Similarly, [45] proposes a hierarchical model for recommending social media images based on user preferences. Hierarchical attention has also been successfully applied in other domains. For example, [46] proposes to use hierarchical attention in a video action recognition model to capture motion information at the the long-term level and the short-term level. Furthermore, [47] proposes a hierarchical attention model for cross-domain sentiment classification. In [48], a hierarchical attention model for chatbot response generation is proposed. Lastly, using image data, [49] proposes a hierarchical attention model for crowd counting.

3.1.3 Feature Representations

In a basic attention model, a single embedding or representation model is used to produce feature representations for the model to attend to. This is referred to as single-representational attention. Yet, one may also opt to incorporate multiple representations into the model. In [50], it is argued that allowing a model access to multiple

embeddings can allow one to create even higher quality representations. Similarly, [51] incorporates multiple representations of the same book (textual, syntactic, semantic, visual etc.) into the feature model. Feature representations are an important part of the attention model, but attention can also be an important part of the feature model. The idea is to create a new representation by taking a weighted average of multiple representations, where the weights are determined via attention. This technique is referred to as multi-representational attention, and allows one to create so-called meta-embeddings. Suppose one wants to create a meta-embedding for a word x for which E embeddings x(e

i) is of size de

E) are available. Each embedding x(e

1),...,x(e

i, for i = 1,...,E. Since not all embeddings are of the same size, a transformation is performed to normalize the embedding dimensions. Using embedding-specific weight parameters, each embedding x(e

i) is transformed into the size-normalized embedding x(t

t, where dt is the size of every transformed word embedding, as shown in (21).

i) ∈ Rd

, (21)

##### x(t

i) dt×1

× x(e

i)

= We

+ be

i dt×dei

i dt×1

dei ×1

i ∈ Rdt×dei, and be

t are trainable, embedding-specific weights matrices. The final embedding x(e) ∈ Rd

where We

i ∈ Rd

t is a weighted average of the previously calculated transformed representations, as shown in (22).

E

. (22)

× x(t

i) dt×1

x(e)

=

ai

dt×1

1×1

i=1

The final representation x(e) can be interpreted as the context vector from an attention model, meaning that the weights a1,...,aE ∈ R1 are attention weights. Attention can be calculated as normally, where the columns of the features matrix F are the transformed representations x(t

E). The query in this case can be ignored since it is constant in all cases. Essentially, the query is “Which representations are the most important?” in every situation. As such, this is a self-attentive mechanism.

1),...,x(t

While an interesting idea, applications of multirepresentational attention are limited. One example of the application of this technique is found in [52], where a multirepresentational attention mechanism has been applied to generate multi-lingual meta-embeddings. Another example is [53], where a multi-representational text classification model is proposed that incorporates different representations of the same text. For example, the proposed model uses embeddings from part-of-speech tagging, named entity recognizers, and character-level and word-level embeddings.

### 3.2 General Attention Mechanisms

This major category consists of attention mechanisms that can be applied in any type of attention model. The structure of this component can be broken down into the following sub-aspects: the attention score function, the attention alignment, and attention dimensionality.

- 3.2.1 Attention Scoring The attention score function is a crucial component in how attention is calculated. Various approaches have been developed that each have their own advantages and disadvantages. An overview of these functions is provided in Table 2.


TABLE 2 Overview of score function (score(q, kl)) forms.

|Name Function Parameters<br><br>|
|---|
|Additive (Concatenate) [3]<br><br>wT × act(W1 × q + W2 × kl) + b) w ∈ Rdw<br><br>W1 ∈ Rdw×dq<br>W2 ∈ Rdw×dk b ∈ Rdw<br><br><br>|
|Multiplicative (Dot-Product) [4]<br><br>qT × kl -<br><br>|
|Scaled Multiplicative [13] q<br><br>√T ×kl<br><br>dk<br><br>-<br><br>|
|General [4] klT × W × q W ∈ Rdk×dq<br><br>|
|Biased General [54] klT × (W × q + b) W ∈ Rdk×dq<br><br>b ∈ Rdk<br><br>|
|Activated General [34] act(klT × W × q + b) W ∈ Rdk×dq,<br><br>b ∈ R1<br><br>|
|Similarity [55] similarity(q, kl) -|


Each row of Table 2 presents a possible form for the function score(q,kl), as seen in (23), where q is the query vector, and kl is the lth column of K. Note that the score functions presented in this section can be more efficiently calculated in matrix form using K instead of each column separately. Nevertheless, the score functions are presented using kl to more clearly illustrate the relation between a key and query.

= score( q

el

1×1

dq×1

). (23)

##### , kl

dk×1

Due to their simplicity, the most popular choices for the score function are the concatenate score function [3] and the multiplicative score function [4]. The multiplicative score function has the advantage of being computationally inexpensive due to highly optimized vector operations. However, the multiplicative function may produce non-optimal results when the dimension dk is too large [56]. When dk is large, the dot-product between q and kl can grow large in magnitude. To illustrate this, in [13], an example is used where the elements of q and kl are all normally distributed with a mean equal to zero, and a variance equal to one. Then, the dot-product of the vectors has a variance of dk. A higher variance means a higher chance of numbers that are large in magnitude. When the softmax function of the alignment step is then applied using these large numbers, the gradient will become very small, meaning the model will have trouble converging [13]. To adjust for this, [13] proposes to scale the multiplicative function by the factor √1dk , producing the scaled multiplicative score function.

In [4], the multiplicative score function is extended by introducing a weights matrix W. This form, referred to as the general score function, allows for an extra transformation of kl. The biased general score function [54] is a further extension of the general function that introduces a bias weight vector b. A final extension on this function named the activated general score function is introduced in [34], and includes the use of both a bias weight b, and an activation function act().

The previously presented score functions are all based on determining a type of similarity between the key vector and the query vector. As such, more typical similarity measures, such as the Euclidean (L2) distance and cosine similarity, can also be implemented [55]. These scoring methods are summarized under the similarity score function which is represented by the similarity() function.

There typically is no common usage across domains regarding score functions. The choice of score function for a particular task is most often based on empirical experiments. However, there are exceptions when, for example, efficiency is vital. In models where this is the case, the multiplicative or scaled multiplicative score functions are typically the best choice. An example of this is the Transformer model, which is generally computationally expensive.

- 3.2.2 Attention Alignment


The attention alignment is the step after the attention scoring. This alignment process directly determines which parts of the input data the model will attend to. The alignment function is denoted as align() and has various forms. The align() function takes as input the previously calculated attention score vector e and calculates for each element el of e the attention weight al. These attention weights can then be used to create the context vector c by taking a weighted average of the value vectors v1,...,vn

f:

nf

. (24)

× vl

al

##### c

=

1×1

dv×1

dv×1

l=1

The most popular alignment method to calculate these weights is a simple softmax function, as depicted in (25).

exp(el) nf j=1 exp(ej)

= align( el

. (25)

al

##### ; e

) =

1×1

1×1

nf ×1

This alignment method is often referred to as soft alignment in computer vision settings [8], or global alignment for sequence data [4]. Nevertheless, both these terms represent the same function and can be interpreted similarly. Soft/global alignment can be interpreted as the model attending to all feature vectors. For example, the model attends to all regions in an image, or all words in a sentence. Even though the attention model generally does focus more on specific parts of the input, every part of the input will receive at least some amount of attention due to the nature of the softmax function. Furthermore, an advantage of the softmax function is that it introduces a probabilistic interpretation to the input vectors. This allows one to easily analyze which parts of the input are important to the output predictions.

In contrast to soft/global alignment, other methods aim to achieve a more focused form of alignment. For example, hard alignment [8], also known as hard attention or nondeterministic attention, is an alignment type that forces the attention model to focus on exactly one feature vector. Firstly, this method implements the softmax function in the exact same way as global alignment. However, the outputs

f are not used as weights for the context vector calculation. Instead, these values are used as probabilities to draw the choice of the one value vector from. A value m ∈ R1 is drawn from a multinomial distribution with a1,...,an

a1,...,an

f as parameters for the probabilities. Then, the context vector is simply defined as follows:

. (26)

##### c

= vm

dv×1

dv×1

Hard alignment is typically more efficient at inference compared to soft alignment. On the other hand, the main disadvantage of hard attention is that, due to the stochastic

alignment of attention, the training of the model cannot be done via the regular backpropagation method. Instead, simulation and sampling, or reinforcement learning [57] are required to calculate the gradient at the hard attention layer. As such, soft/global attention is generally preferred. However, a compromise can be made in certain situations. Local alignment [4] is a method that implements a softmax distribution, similarly to soft/global alignment. But, the softmax distribution is calculated based only on a subset of the inputs. This method is generally used in combination with sequence data. One has to specify a variable p ∈ R1 that determines the position of the region. Feature vectors close to p will be attended to by the model, and vectors too far from p will be ignored. The size of the subset will be determined by the variable D ∈ R1. Summarizing, the attention model will apply a softmax function on the attention scores in the subset [p−D,p+D]. In other words, a window is placed on the input and soft/global attention is calculated within that window:

exp(el) p+D j=p−D exp(ej)

= align( el

. (27)

al

##### ; e

) =

1×1

1×1

nf ×1

The question that remains is how to determine the location parameter p. The first method is referred to as monotonic alignment. This straightforward method entails simply setting the location parameter equal to the location of the prediction in the output sequence. Another method of determining the position of the region is referred to as predictive alignment. As the name entails, the model attempts to actually predict the location of interest in the sequence:

× sigmoid(wpT

× tanh( Wp

)), (28)

× q

p

###### = S

1×1

1×1

1×dp

dp×dq

dq×1

where S ∈ R1 is the length of the input sequence, and wp ∈ Rd

p×dq are both trainable weights parameters. The sigmoid function multiplied by S makes sure that p is in the range [0,S]. Additionally, in [4], it is recommended to add an additional term to the alignment function to favor alignment around p:

p and Wp ∈ Rd

(l − p)2) 2σ2

), (29)

= align( el

)exp(−

al

##### ; e

1×1

1×1

nf ×1

where σ ∈ R1 is empirically set equal to D2 according to [4]. Another proposed method for compromising between

soft and hard alignment is reinforced alignment [58]. Similarly to local alignment, a subset of the feature vectors is determined, for which soft alignment is calculated. However, instead of using a window to determine the subset, reinforced alignment uses a reinforcement learning agent [57], similarly to hard alignment, to choose the subset of feature vectors. The attention calculation based on these chosen feature vectors is the same as regular soft alignment.

Soft alignment is often regarded as the standard alignment function for attention models in practically every domain. Yet, the other alignment methods have also seen interesting uses in various domains. For example, hard attention is used in [59] for the task of visual question answering. In [60], both soft and hard attention are used in a graph attention model for multi-agent game abstraction. Similarly, in [61], both global and local alignment are used for review rating predictions. Reinforced alignment has been employed

in combination with a co-attention structure in [62] for the task of aspect sentiment classification. In [63], reinforced alignment is used for the task of person re-identification using surveillance images.

- 3.2.3 Attention Dimensionality All previous model specifications of attention use a scalar


weight al for each value vector vl. This technique is referred to as single-dimensional attention. However, instead of determining a single attention score and weight for the entire vector, [64] proposes to calculate weights for every single feature in those vectors separately. This technique is referred to as multi-dimensional attention, since the attention weights now become higher dimensional vectors. The idea is that the model no longer has to attend to entire vectors, but it can instead pick and choose specific elements from those vectors. More specifically, attention is calculated for each dimension. As such, the model must create a vector of attention weights al ∈ Rd

v. The context vector can then be calculated by summing the element-wise multiplications (◦) of the value vectors v1,...,vn

v for each value vector vl ∈ Rd

v and the corresponding attention weight vectors a1,...,an

f ∈ Rd

v, as follows:

f ∈ Rd

nf

. (30)

◦ vl

##### c

=

##### al

dv×1

dv×1

dv×1

l=1

However, since one needs to create attention weight vectors, this technique requires adjusted attention score and weight calculations. For example, the concatenate score function found in Table 2 can be adjusted by changing the w ∈ Rd

w

w×dv: el

weights vector to the weight matrix Wd ∈ Rd

×act( W1

). (31)

= WdT

× q

× kl

###### + W2

+ b

dv×1

dv×dw

dw×dq

dq×1

dw×dk

dk×1

dw×1

This new score function produces the attention score vectors

v. These score vectors can be combined into a matrix of scores e = [e1,...,en

f ∈ Rd

e1,...,en

v×nf. To produce multi-dimensional attention weights, the alignment function stays the same, but it is applied for each feature across the attention score columns. To illustrate, when implementing soft attention, the attention weight produced from the ith element of score vector el is defined as follows:

] ∈ Rd

f

exp(el,i) nf j=1 exp(ej,i)

= align(el,i

, (32)

al,i

##### ; e

) =

1×1

1×1

dv×nf

where el,i represents the ith element of score vector el, and al,i is the ith element of the attention weights vector al. Finally, these attention weight vectors can be used to compute the context vector as presented in (30).

Multi-dimensional attention is a very general mechanism that can be applied in practically every attention model, but actual applications of the technique have been relatively sparse. One application example is [65], where multi-dimensional attention is used in a model for named entity recognition based on text and visual context from multimedia posts. In [66], multi-dimensional attention is used in a model for answer selection in community question answering. In [67], the U-net model for medical image segmentation is extended with a multi-dimensional attention mechanism. Similarly, in [68], the Transformer model is

extended with the multi-dimensional attention mechanism for the task of dialogue response generation. In [69], multidimensional attention is used to extend graph attention networks for dialogue state tracking. Lastly, for the task of next-item recommendation, [70] proposes a model that incorporates multi-dimensional attention.

### 3.3 Query-Related Attention Mechanisms

Queries are an important part of any attention model, since they directly determine which information is extracted from the feature vectors. These queries are based on the desired output of the task model, and can be interpreted as literal questions. Some queries have specific characteristics that require specific types of mechanisms to process them. As such, this category encapsulates the attention mechanisms that deal with specific types of query characteristics. The mechanisms in this category deal with one of the two following query characteristics: the type of queries or the multiplicity of queries.

3.3.1 Type of Queries

Different attention models employ attention for different purposes, meaning that distinct query types are necessary. There are basic queries, which are queries that are typically straightforward to define based on the data and model. For example, the hidden state for one prediction in an RNN is often used as the query for the next prediction. One could also use a vector of auxiliary variables as query. For example, when doing medical image classification, general patient characteristics can be incorporated into a query.

Some attention mechanisms, such as co-attention, rotatory attention, and attention-over-attention, use specialized queries. For example, rotatory attention uses the context vector from another attention module as query, while interactive co-attention uses an averaged keys vector based on another input. Another case one can consider is when attention is calculated based purely on the feature vectors. This concept has been mentioned before and is referred to as self-attention or intra-attention [71]. We say that the models use self-attentive queries. There are two ways of interpreting such queries. Firstly, one can say that the query is constant. For example, document classification requires only a single classification as the output of the model. As such, the query is always the same, namely: “What is the class of the document?”. The query can be ignored and attention can be calculated based only on the features themselves. Score functions can be adjusted for this by making the query vector a vector of constants or removing it entirely:

score(kl

× act(W

). (33)

) = wT

× kl

+ b

dk×1

1×dw

dw×dk

dk×1

dw×1

Additionally, one can also interpret self-attention as learning the query along the way, meaning that the query can be defined as a trainable vector of weights. For example, the dot-product score function may take the following form:

score(kl

, (34)

) = qT

× kl

dk×1

1×dk

dk×1

where q ∈ Rd

k is a trainable vector of weights. One could also interpret vector b ∈ Rd

w as the query in (33). Another

use of self-attention is to uncover the relations between the feature vectors f1,...,fn

f. These relations can then be used as additional information to incorporate into new representations of the feature vectors. With basic attention mechanisms, the keys matrix K, and the values matrix V are extracted from the features matrix F, while the query q is produced separately. For this type of self-attention, the query vectors are extracted in a similar process as the keys and values, via a transformation matrix of trainable weights WQ ∈ Rd

q×df. We define the matrix Q = [q1,...,qn

] ∈

f

q×nf, which can be obtained as follows:

Rd

. (35)

###### × F

##### Q

###### = WQ

dq×nf

dq×df

df ×nf

Each column of Q can be used as the query for the attention model. When attention is calculated using a query q, the resulting context vector c will summarize the information in the feature vectors that is important to the query. Since the query, or a column of Q, is now also a feature vector representation, the context vector contains the information of all feature vectors that are important to that specific feature vector. In other words, the context vectors capture the relations between the feature vectors. For example, selfattention allows one to extract the relations between words: which verbs refer to which nouns, which pronouns refer to which nouns, etc. For images, self-attention can be used to determine which image regions relate to each other.

While self-attention is placed in the query-related category, it is also very much related to the feature model. Namely, self-attention is a technique that is often used in the feature model to create improved representations of the feature vectors. For example, the Transformer model for language processing [13], and the Transformer model for image processing [15], both use multiple rounds of (multihead) self-attention to improve the representation of the feature vectors. The relations captured by the self-attention mechanism are incorporated into new representations. A simple method of determining such a new representation is to simply set the feature vectors equal to the acquired self-attention context vectors [71], as presented in (36).

f(new)

, (36)

= c

df ×1

df ×1

where f(new) is the updated feature vector. Another possibility is to add the context vectors to the previous feature vectors with an additional normalization layer [13]:

f(new)

= Normalize(f(old)

), (37)

+ c

df ×1

df ×1

df ×1

where f(old) is the previous feature vector, and Normalize() is a normalization layer [72]. Using such techniques, selfattention has been used to create improved word or sentence embeddings that enhance model accuracy [71].

Self-attention is arguably one of the more important types of attention, partly due to its vital role in the highly popular Transformer model. Self-attention is a very general mechanism and can be applied to practically any problem. As such, self-attention has been extensively explored in many different fields in both Transformer-based architectures and other types of models. For example, in [73], selfattention is explored for image recognition tasks, and results

indicate that the technique may have substantial advantages with regards to robustness and generalization. In [74], selfattention is used in a generative adversarial network (GAN) [75] to determine which regions of the input image to focus on when generating the regions of a new image. In [76], selfattention is used to design a state-of-the-art medical image segmentation model. Naturally, self-attention can also be used for video processing. In [77], a self-attention model is proposed for the purpose of video summarization that reaches state-of-the-art results. In other fields, like audio processing, self-attention has been explored as well. In [78], self-attention is used to create a speech recognition model. Self-attention has also been explored in overlapping domains. For example, in [79], the self-attention Transformer architecture is used to create a model that can recognize phrases from audio and by lip-reading from a video. For the problem of next item recommendation, [80] proposes a Transformer model that explicitly captures item-item relations using self-attention. Self-attention also has applications in any natural language processing fields. For example, in [81], self-attention is used for sentiment analysis. Selfattention is also highly popular for graph models. For example, self-attention is explored in [82] for the purpose of representation learning in communication networks and rating networks. Additionally, the first attention model for graph networks was based on self-attention [83].

3.3.2 Multiplicity of Queries

In previous examples, the attention model generally used a single query for a prediction. We say that such models use singular query attention. However, there are attention architectures that allow the model to compute attention using multiple queries. Note that this is different from, for example, an RNN that may involve multiple queries to produce a sequence of predictions. Namely, such a model still requires only a single query per prediction.

One example of a technique that incorporates multiple queries is multi-head attention [13], as presented in Fig. 9. Multi-head attention works by implementing multiple attention modules in parallel by utilizing multiple different versions of the same query. The idea is to linearly transform the query q using different weight matrices. Each newly formed query essentially asks for a different type of relevant information, allowing the attention model to introduce more information into the context vector calculation. An attention model implements d ≥ 1 heads with each attention head having its own query vector, keys matrix, and values matrix: q(j), K(j) and V (j), for j = 1,...,d. The query q(j) is obtained by linearly transforming the original query q, while the matrices K(j) and V (j) are obtained through linear transformations of F. As such, each attention head has its own learnable weights matrices Wq(j), WK(j) and WV(j) for these transformations. The calculation of the query, keys, and values for the jth head are defined as follows:

= Wq(j)

= WK(j)

q(j)

, K(j)

× q

###### × F

, V (j)

dq×1

dq×dq

dq×1

dk×nf

dk×df

df ×nf

(38)

= WV(j)

###### × F

.

dv×nf

dv×df

df ×nf

Thus, each head creates its own representations of the query q, and the input matrix F. Each head can therefore

Attention Head1

Attention Head2

Attention Headd-1

Attention Headd

Attention Module

Attention Module

Attention Module

| | |
|---|---|
|Query Model| |


Query Model

Query Model

Fig. 9. An illustration of multi-head attention.

learn to focus on different parts of the inputs, allowing the model to attend to more information. For example, when training a machine translation model, one attention head can learn to focus on which nouns (e.g., student, car, apple) do certain verbs (e.g., walking, driving, buying) refer to, while another attention head learns to focus on which nouns refer to certain pronouns (e.g., he, she, it) [13]. Each head will also create its own vector of attention scores

e(j) = [e(1j),...,en(j)

f, and a corresponding vector of attention weights a(j) = [a(1j),...,a(nj)

] ∈ Rn

f

f. As can be expected, each attention model produces its own context vector c(j) ∈ Rd

] ∈ Rn

f

v, as follows:

nf

a(lj)

× vl(j)

. (39)

c(j)

=

1×1

dv×1

dv×1

l=1

The goal is still to create a single context vector as output of the attention model. As such, the context vectors produced by the individual attention heads are concatenated into a single vector. Afterwards, a linear transformation is applied using the weight matrix WO ∈ Rd

c×dvd to make sure the resulting context vector c ∈ Rd

c has the desired dimension. This calculation is presented in (40). The dimension dc can be pre-specified by, for example, setting it equal to dv, so that the context vector dimension is unchanged.

). (40)

× concat(c(1)

,..., c(d)

##### c

###### = WO

dv×1

dv×1

dc×1

dc×dvd

Multi-head attention processes multiple attention modules in parallel, but attention modules can also be implemented sequentially to iteratively adjust the context vectors. Each of these attention modules are referred to as “repetitions” or “rounds” of attention. Such attention architectures are referred to as multi-hop attention models, also known as multi-step attention models. An important note to consider is the fact that multi-hop attention is a mechanism that has been proposed in various forms throughout various works. While the mechanism always involves multiple rounds of attention, the multi-hop implementation proposed in [84] differs from the mechanism proposed in [85] or [86]. Another interesting example is [87], where a “multi-hop” attention model is proposed that would actually be considered alternating co-attention in this survey, as explained in Subsection 3.1.1.

We present a general form of multi-hop attention that is largely a generalization of the techniques introduced in [85] and [88]. Fig. 10 provides an example implementation of a multi-hop attention mechanism. The general idea is to iteratively transform the query, and use the query to transform the context vector, such that the model can extract different information in each step. Remember that a query

Fig. 10. An example illustration of multi-hop attention. Solid arrows represent the base multi-hop model structure, while dotted arrows represent optional connections.

is similar to a literal question. As such, one can interpret the transformed queries as asking the same question in a different manner or from a different perspective, similarly to the queries in multi-head attention. The query that was previously denoted by q is now referred to as the initial query, and is denoted by q(0). At hop s, the current query q(s) is transformed into a new query representation q(s+1), possibly using the current context vector c(s) as another input, and some transformation function transform():

= transform(q(s)

). (41)

q(s+1)

, c(s)

dq×1

dq×1

dv×1

For the specific form of the transformation function transform(), [85] proposes to use a mechanism similar to self-attention. Essentially, the queries used by the question answer matching model proposed in [85] were originally based on a set of feature vectors extracted from a question. [85] also defines the original query q(0) as the unweighted average of these feature vectors. At each hop s, attention can be calculated on these feature vectors using the previous query q(s) as the query in this process. The resulting context vector of this calculation is the next query vector. Using the context vector c(s) instead of q(s) as the query for this process is also a possibility, which is similar to the LCRRot-hop model proposed in [43] and the multi-step model proposed in [88]. Such a connection is represented by the dotted arrows in Fig. 10. The transformation mechanism uses either the q(s) or the context vector c(s) as query, but a combination via concatenation is also possible.

Each query representation is used as input for the attention module to compute attention on the columns of the feature matrix F, as seen previously. One main difference, however, is that the context vector c(s) is also used as input, so that the actual query input for the attention model is the concatenation of c(s) and q(s+1). The adjusted attention score function is presented in (42). Note that the initial context vector c(0) is predefined. One way of doing this is by setting it equal to the unweighted average of the value vectors v1,...,vn

v extracted from F. el(s)

f ∈ Rd

= score(concat(q(s+1)

). (42)

, c(s)

), kl

1×1

dq×1

dv×1

dk×1

An alignment function and the value vectors are then used to produce the next context vector c(s+1). One must note that in [85], the weights used in each iteration are the same weights, meaning that the number of parameters do not scale with the number of repetitions. Yet, using multiple hops with different weight matrices can also be viable, as shown by the Transformer model [13] and in [88]. It may be

difficult to grasp why c(s) is part of the query input for the attention model. Essentially, this technique is closely related to self-attention in the sense that, in each iteration, a new context representation is created from the feature vectors and the context vector. The essence of this mechanism is that one wants to iteratively alter the query and the context vector, while attending to the feature vectors. In the process, the new representations of the context vector absorb more different kinds of information. This is also the main difference between this type of attention and multi-head attention. Multi-head attention creates multiple context vectors from multiple queries and combines them to create a final context vector as output. Multi-hop attention iteratively refines the context vector by incorporating information from the different queries. This does have the disadvantage of having to calculate attention sequentially.

Interestingly, due to the variations in which multi-hop attention has been proposed, some consider the Transformer model’s encoder and decoder to consist of several singlehop attention mechanisms [84] instead of being a multihop model. However, in the context of this survey, we consider the Transformer model to be an alternative form of the multi-hop mechanism, as the features matrix F is not directly reused in each step. Instead, F is only used as an input for the first hop, and is transformed via self-attention into a new representation. The self-attention mechanism uses each feature vector in F as a query, resulting in a matrix of context vectors as output of each attention hop. The intermediate context vectors are turned into matrices and represent iterative transformations of the matrix F, which are used in the consecutive steps. Thus, the Transformer model iteratively refines the features matrix F by extracting and incorporating new information.

When dealing with a classification task, another idea is to use a different query for each class. This is the basic principle behind capsule-based attention [89], as inspired by the capsule networks [90]. Suppose we have the feature vectors f1,...,fn

f, and suppose there are are dy classes that the model can predict. Then, a capsule-based attention model defines a capsule for each of the dy classes that each take as input the feature vectors. Each capsule consists of, in order, an attention module, a probability module, and a reconstruction module, which are depicted in Fig. 11. The attention modules all use self-attentive queries, so each module learns its own query: ”Which feature vectors are important to identify this class?”. In [89], a self-attentive multiplicative score function is used for this purpose:

f ∈ Rd

= qcT

ec,l

1×1

1×dk

, (43)

× kl

dk×1

where ec,l ∈ R1 is the attention score for vector l in capsule c, and qc ∈ Rd

k is a trainable query for capsule c, for c = 1,...,dy. Each attention module then uses an alignment function, and uses the produced attention weights to determine a context vector cc ∈ Rd

v. Next, the context vector cc is fed through a probability layer consisting of a linear transformation with a sigmoid activation function:

= sigmoid(wcT

× cc

pc

1×1

1×dv

dv×1

), (44)

+ bc

1×1

 

Attention Moduledy-1

Attention Module1

Attention Module2

Attention Moduledy

 1  2     1    

Probability Module1

Probability Module2

Probability Moduledy-1

Probability Moduledy

    1

   

 1

 2

|Reconstruction Module1| |
|---|---|
| | |


|Reconstruction Module2| |
|---|---|
| | |


|Reconstruction Moduledy-1| |
|---|---|
| | |


|Reconstruction Moduledy| |
|---|---|
| | |


   1

  

1 2

Fig. 11. An illustration of capsule-based attention.

v and bc ∈ R1 are trainable capsule-specific weights parameters, and pc ∈ R1 is the predicted probability that the correct class is class c. The final layer is the reconstruction module that creates a class vector representation. This representation rc ∈ Rd

where wc ∈ Rd

v is determined by simply multiplying the context vector cc by the probability pc:

. (45)

× cc

##### rc

= pc

dv×1

1×1

dv×1

The capsule representation is used when training the model. First of all, the model is trained to predict the probabilities

y as accurately as possible compared to the true values. Secondly, via a joint loss function, the model is also trained to accurately construct the capsule representations

p1,...,pd

f is defined which is simply the unweighted average of the original feature vectors. The idea is to train the model such that vector representations from capsules that are not the correct class differ significantly from f while the representation from the correct capsule is very similar to f. A dot-product between the capsule representations and the features representation is used in [89] as a measure of the distance between the vectors. Note that dv must equal df in this case, otherwise the vectors would have incompatible dimensions. Interestingly, since attention is calculated for each class individually, one can track which specific feature vectors are important for which specific class. In [89], this idea is used to discover which words correspond to which sentiment class.

y. A features representation f ∈ Rd

r1,...,rd

The number of tasks that can make use of multiple queries is substantial, due to how general the mechanisms are. As such, the techniques described in this section have been extensively explored in various domains. For example, multi-head attention has been used for speaker recognition based on audio spectrograms [91]. In [92], multihead attention is used for recommendation of news articles. Additionally, multi-head attention can be beneficial for graph attention models as well [83]. As for multi-hop attention, quite a few papers have been mentioned before, but there are still many other interesting examples. For example, in [93], a multi-hop attention model is proposed for medication recommendation. Furthermore, practically every Transformer model makes use of both multi-head and multi-hop attention. The Transformer model has been extensively explored in various domains. For example, in [94], a Transformer model is implemented for image cap-

tioning. In [95], Transformers are explored for medical image segmentation. In [96], a Transformer model is used for emotion recognition in text messages. A last example of an application of Transformers is [17], which proposes a Transformer model for recommender systems. In comparison with multi-head and multi-hop attention, capsule-based attention is arguably the least popular of the mechanisms discussed for the multiplicity of queries. One example is

- [97], where an attention-based capsule network is proposed that also includes a multi-hop attention mechanism for the purpose of visual question answering. Another example is
- [98], where capsule-based attention is used for aspect-level sentiment analysis of restaurant reviews.


The multiplicity of queries is a particularly interesting category due to the Transformer model [13], which combines a form of multi-hop and multi-head attention. Due to the initial success of the Transformer model, many improvements and iterations of the model have been produced that typically aim to improve the predictive performance, the computational efficiency, or both. For example, the Transformer-XL [99] is an extension of the original Transformer that uses a recurrence mechanism to not be limited by a context window when processing the outputs. This allows the model to learn significantly longer dependencies while also being computationally more efficient during the evaluation phase. Another extension of the Transformer is known as the Reformer model [100]. This model is significantly more efficient computationally, by means of localitysensitive hashing, and memory-wise, by means of reversible residual layers. Such computational improvements are vital, since one of the main disadvantages of the Transformer model is the sheer computational cost due to the complexity of the model scaling quadratically with the amount of input feature vectors. The Linformer model [101] manages to reduce the complexity of the model to scale linearly, while achieving similar performance as the Transformer model. This is achieved by approximating the attention weights using a low-rank matrix. The Lite-Transformer model proposed in [102] achieves similar results by implementing two branches within the Transformer block that specialize in capturing global and local information. Another interesting Transformer architecture is the Synthesizer [103]. This model replaces the pairwise self-attention mechanism with “synthetic” attention weights. Interestingly, the performance of this model is relatively close to the original Transformer, meaning that the necessity of the pairwise self-attention mechanism of the Transformer model may be questionable. For a more comprehensive overview of Transformer architectures, we refer to [104].

## 4 EVALUATION OF ATTENTION MODELS

In this section, we present various types of evaluation for attention models. Firstly, one can evaluate the structure of attention models using the taxonomy presented in Section 3. For such an analysis, we consider the attention mechanism categories (see Fig. 3) as orthogonal dimensions of a model. The structure of a model can be analyzed by determining which mechanism a model uses for each category. Table 3 provides an overview of attention models found in the liter-

ature with a corresponding analysis based on the attention mechanisms the models implement.

Secondly, we discuss various techniques for evaluating the performance of attention models. The performance of attention models can be evaluated using extrinsic or intrinsic performance measures, which are discussed in Subsections 4.1 and 4.2, respectively.

### 4.1 Extrinsic Evaluation

In general, the performance of an attention model is measured using extrinsic performance measures. For example, performance measures typically used in the field of natural language processing are the BLEU [107], METEOR [108], and Perplexity [109] metrics. In the field of audio processing, the Word Error Rate [110] and Phoneme Error Rate [111] are generally employed. For general classification tasks, error rates, precision, and recall are generally used. For computer vision tasks, the PSNR [112], SSIM [113], or IoU [114] metrics are used. Using these performance measures, an attention model can either be compared to other state-of-the-art models, or an ablation study can be performed. If possible, the importance of the attention mechanism can be tested by replacing it with another mechanism and observing whether the overall performance of the model decreases [105], [115]. An example of this is replacing the weighted average used to produce the context vector with a simple unweighted average and observing whether there is a decrease in overall model performance [35]. This ablation method can be used to evaluate whether the attention weights can actually distinguish important from irrelevant information.

### 4.2 Intrinsic Evaluation

Attention models can also be evaluated using attentionspecific intrinsic performance measures. In [4], the attention weights are formally evaluated via the Alignment Error Rate (AER) to measure the accuracy of the attention weights with respect to annotated attention vectors. [116] incorporates this idea into an attention model by supervising the attention mechanism using gold attention vectors. A joint loss function consisting of the regular task-specific loss and the attention weights loss function is constructed for this purpose. The gold attention vectors are based on annotated text data sets where keywords are hand-labelled. However, since attention is inspired by human attention, one could evaluate attention models by comparing them to the attention behaviour of humans.

4.2.1 Evaluation via Human Attention

In [117], the concept of attention correctness is proposed, which is a quantitative intrinsic performance metric that evaluates the quality of the attention mechanism based on actual human attention behaviour. Firstly, the calculation of this metric requires data that includes the attention behaviour of a human. For example, a data set containing images with the corresponding regions that a human focuses on when performing a certain task, such as image captioning. The collection of regions focused on by the human is referred to as the ground truth region. Suppose an attention model attends to the nf feature vectors f1,...,fn

f. Feature vector fi corresponds to region Ri of the given

f ∈ Rd

TABLE 3 Attention models analyzed based on the proposed taxonomy. A plus sign (+) between two mechanisms indicates that both techniques were combined in the same model, while a comma (,) indicates that both mechanisms were tested in the same paper, but not necessarily as a combination in the same model.

| | |Feature-Related Multiplicity Levels Representations| |General Scoring Alignment Dimensionality| |Query-Related Type Multiplicity|
|---|---|---|---|---|---|---|
|Bahdanau et al. [3]| |Singular Single-Level Single-Representational<br><br>| |Additive Global Single-Dimensional| |Basic Singular|
|Luong et al. [4]| |Singular Single-Level Single-Representational| |Multiplicative, Location<br><br>Global, Local Single-Dimensional<br><br>| |Basic Singular|
|Xu et al. [8]| |Singular Single-Level Single-Representational| |Additive Soft, Hard Single-Dimensional| |Basic Singular<br><br>|
|Lu et al. [32]| |Parallel Co-attention<br><br>Hierarchical Single-Representational<br><br>| |Additive Global Single-Dimensional| |Specialized Singular|
|Yang et al. [5]| |Singular Hierarchical Single-Representational| |Additive Global Single-Dimensional| |Self-Attentive Singular|
|Li et al. [47]| |Singular Hierarchical Single-Representational| |Additive Global Single-Dimensional<br><br>| |Self-Attentive Singular|
|Vaswani et al. [13]| |Singular Single-Level Single-Representational| |ScaledMultiplicative<br><br>Global Single-Dimensional| |Self-Attentive + Basic<br><br>Multi-Head + Multi-Hop|
|Wallaart and Frasincar [43]| |Rotatory Single-Level Single-Representational| |Activated General<br><br>Global Single-Dimensional| |Specialized Multi-Hop|
|Kiela et al. [50]| |Singular Single-Level Multi-Representational<br><br>| |Additive Global Single-Dimensional| |Self-Attentive Singular|
|Shen et al. [64]| |Singular Single-Level Single-Representational| |Additive Global Multi-Dimensional| |Self-Attentive Singular|
|Zhang et al. [74]| |Singular Single-Level Single-Representational| |Multiplicative Global Single-Dimensional| |Self-Attentive Singular|
|Li et al. [105]| |Parallel Co-attention<br><br>Single-Level Single-Representational| |ScaledMultiplicative<br><br>Global Single-Dimensional| |Self-Attentive + Specialized<br><br>Singular|
|Yu et al. [106]| |Parallel Co-attention<br><br>Single-Level Single-Representational| |Multiplicative Global Single-Dimensional| |Self-Attentive + Specialized<br><br>Multi-Head|
|Wang et al. [62]<br><br>| |Parallel Co-attention<br><br>Single-Level Single-Representational| |Additive Reinforced Single-Dimensional| |Specialized Singular|
|Oktay et al. [67]| |Singular Single-Level Single-Representational| |Additive Global Multi-Dimensional| |Self-Attentive + Specialized<br><br>Singular<br><br>|
|Winata et al. [52]<br><br>| |Singular Single-Level Multi-Representational| |Additive Global Single-Dimensional| |Self-Attentive Multi-Head|
|Wang et al. [89]| |Singular Single-Level Single-Representational| |Multiplicative Global Single-Dimensional| |Self-Attentive Capsule-Based|


image, for i = 1,...,nf. We define the set G as the set of regions that belong to the ground truth region, such that Ri ∈ G if Ri is part of the ground truth region. The attention model calculates the attention weights a1,...,an

f ∈ R1 via the usual attention process. The Attention Correctness (AC) metric can then be calculated using (46).

. (46)

ai

###### AC

###### =

1×1

1×1

i:Ri∈G

Thus, this metric is equal to the sum of the attention weights for the ground truth regions. Since the attention weights sum up to 1 due to, for example, a softmax alignment function, the AC value will be a value between 0 and 1. If the model attends to only the ground truth regions, then AC is equal to 1, and if the attention model does not attend to any of the ground truth regions, AC will be equal to 0.

In [118], a rank correlation metric is used to compare the generated attention weights to the attention behaviour of humans. The conclusion of this work is that attention maps generated by standard attention models generally do not correspond to human attention. Attention models often focus on much larger regions or multiple small non-adjacent regions. As such, a technique to improve attention models is to allow the model to learn from human attention patterns via a joint loss of the regular loss function and an attention weight loss function based on the human gaze behaviour, similarly to how annotated attention vectors are used in [116] to supervise the attention mechanism. [117] proposes to use human attention data to supervise the attention mechanism in such a manner. Similarly, a state-of-the-art video captioning model is proposed in [119] that learns from human gaze data to improve the attention mechanism.

4.2.2 Manual Evaluation

A method that is often used to evaluate attention models is the manual inspection of attention weights. As previously mentioned, the attention weights are a direct indication of which parts of the data the attention model finds most

important. Therefore, observing which parts of the inputs the model focuses on can be helpful in determining if the model is behaving correctly. This allows for some interpretation of the behaviour of models that are typically known to be black boxes. However, rather than checking if the model focuses on the most important parts of the data, some use the attention weights to determine which parts of the data are most important. This would imply that attention models provide a type of explanation, which is a subject of contention among researchers. Particularly, in [120], extensive experiments are conducted for various natural language processing tasks to investigate the relation between attention weights and important information to determine whether attention can actually provide meaningful explanations. In this paper titled “Attention is not Explanation”, it is found that attention weights do not tend to correlate with important features. Additionally, the authors are able to replace the produced attention weights with completely different values while keeping the model output the same. These so-called “adversarial” attention distributions show that an attention model may focus on completely different information and still come to the same conclusions, which makes interpretation difficult. Yet, in another paper titled “Attention is not not Explanation” [121], the claim that attention is not explanation is questioned by challenging the assumptions of the previous work. It is found that the adversarial attention distributions do not perform as reliably well as the learned attention weights, indicating that it was not proved that attention is not viable for explanation.

In general, the conclusion regarding the interpretability of attention models is that researchers must be extremely careful when drawing conclusions based on attention patterns. For example, problems with an attention model can be diagnosed via the attention weights if the model is found to focus on the incorrect parts of the data, if such information is available. Yet, conversely, attention weights may only be used to obtain plausible explanations for why certain parts of the data are focused on, rather than concluding that those

parts are significant to the problem [121]. However, one should still be cautious as the viability of such approaches can depend on the model architecture [122].

## 5 CONCLUSION

In this survey, we have provided an overview of recent research on attention models in deep learning. Attention mechanisms have been a prominent development for deep learning models as they have shown to improve model performance significantly, producing state-of-the-art results for various tasks in several fields of research. We have presented a comprehensive taxonomy that can be used to categorize and explain the diverse number of attention mechanisms proposed in the literature. The organization of the taxonomy was motivated based on the structure of a task model that consists of a feature model, an attention model, a query model, and an output model. Furthermore, the attention mechanisms have been discussed using a framework based on queries, keys, and values. Last, we have shown how one can use extrinsic and intrinsic measures to evaluate the performance of attention models, and how one can use the taxonomy to analyze the structure of attention models.

The attention mechanism is typically relatively simple to understand and implement and can lead to significant improvements in performance. As such, it is no surprise that this is a highly active field of research with new attention mechanisms and models being developed constantly. Not only are new mechanisms consistently being developed, but there is also still ample opportunity for the exploration of existing mechanisms for new tasks. For example, multidimensional attention [64] is a technique that shows promising results and is general enough to be implemented in almost any attention model. However, it has not seen much application in current works. Similarly, multi-head attention [13] is a technique that can be efficiently parallelized and implemented in practically any attention model. Yet, it is mostly seen only in Transformer-based architectures. Lastly, similarly to how [43] combines rotatory attention with multi-hop attention, combining multi-dimensional attention, multi-head attention, capsule-based attention, or any of the other mechanisms presented in this survey may produce new state-of-the-art results for the various fields of research mentioned in this survey.

This survey has mainly focused on attention mechanisms for supervised models, since these comprise the largest proportion of the attention models in the literature. In comparison to the total amount of research that has been done on attention models, research on attention models for semi-supervised learning [123], [124] or unsupervised learning [125], [126] has received limited attention and has only become active recently. Attention may play a more significant role for such tasks in the future as obtaining large amounts of labeled data is a difficult task. Yet, as larger and more detailed data sets become available, the research on attention models can advance even further. For example, we mentioned the fact that attention weights can be trained directly based on hand-annotated data [116] or actual human attention behaviour [117], [119]. As new data sets are released, future research may focus on developing attention models that can incorporate those types of data.

While attention is intuitively easy to understand, there still is a substantial lack of theoretical support for attention. As such, we expect more theoretical studies to additionally contribute to the understanding of the attention mechanisms in complex deep learning systems. Nevertheless, the practical advantages of attention models are clear. Since attention models provide significant performance improvements in a variety of fields, and as there are ample opportunities for more advancements, we foresee that these models will still receive significant attention in the time to come.

#### REFERENCES

- [1] H. Larochelle and G. E. Hinton, “Learning to combine foveal glimpses with a third-order Boltzmann machine,” in 24th Annual Conference in Neural Information Processing Systems (NIPS 2010). Curran Associates, Inc., 2010, pp. 1243–1251.
- [2] V. Mnih, N. Heess, A. Graves, and k. kavukcuoglu, “Recurrent models of visual attention,” in 27th Annual Conference on Neural Information Processing Systems (NIPS 2014). Curran Associates, Inc., 2014, pp. 2204–2212.
- [3] D. Bahdanau, K. Cho, and Y. Bengio, “Neural machine translation by jointly learning to align and translate,” in 3rd International Conference on Learning Representation (ICLR 2015), 2015.
- [4] T. Luong, H. Pham, and C. D. Manning, “Effective approaches to attention-based neural machine translation,” in 2015 Conference on Empirical Methods in Natural Language Processing (EMNLP 2015). ACL, 2015, pp. 1412–1421.
- [5] Z. Yang, D. Yang, C. Dyer, X. He, A. Smola, and E. Hovy, “Hierarchical attention networks for document classification,” in 2016 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (NAACLHLT 2016). ACL, 2016, pp. 1480–1489.
- [6] Y. Wang, M. Huang, X. Zhu, and L. Zhao, “Attention-based LSTM for aspect-level sentiment classification,” in 2016 Conference on Empirical Methods in Natural Language Processing (EMNLP 2016). ACL, 2016, pp. 606–615.
- [7] P. Anderson, X. He, C. Buehler, D. Teney, M. Johnson, S. Gould, and L. Zhang, “Bottom-up and top-down attention for image captioning and visual question answering,” in 2018 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2018), 2018, pp. 6077–6086.
- [8] K. Xu, J. Ba, R. Kiros, K. Cho, A. Courville, R. Salakhudinov, R. Zemel, and Y. Bengio, “Show, attend and tell: Neural image caption generation with visual attention,” in 32nd International Conference on Machine Learning (ICML 2015), vol. 37. PMLR, 2015, pp. 2048–2057.
- [9] Y. Ma, H. Peng, and E. Cambria, “Targeted aspect-based sentiment analysis via embedding commonsense knowledge into an attentive LSTM,” in 32nd AAAI Conference on Artificial Intelligence (AAAI 2018). AAAI Press, 2018, pp. 5876–5883.
- [10] J. K. Chorowski, D. Bahdanau, D. Serdyuk, K. Cho, and Y. Bengio, “Attention-based models for speech recognition,” in 28th Annual Conference on Neural Information Processing Systems (NIPS 2015). Curran Associates, Inc., 2015, pp. 577–585.
- [11] D. Bahdanau, J. Chorowski, D. Serdyuk, P. Brakel, and Y. Bengio, “End-to-end attention-based large vocabulary speech recognition,” in 2016 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP 2016). IEEE Signal Processing Society,

- 2016, pp. 4945–4949.

[12] S. Kim, T. Hori, and S. Watanabe, “Joint CTC-attention based end-to-end speech recognition using multi-task learning,” in

- 2017 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP 2017). IEEE Signal Processing Society, 2017, pp. 4835–4839.


- [13] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, L. u. Kaiser, and I. Polosukhin, “Attention is all you need,” in 31st Annual Conference on Neural Information Processing Systems (NIPS 2017). Curran Associates, Inc., 2017, pp. 5998– 6008.
- [14] K. Cho, B. van Merri¨enboer, D. Bahdanau, and Y. Bengio, “On the properties of neural machine translation: Encoder–decoder approaches,” in 8th Workshop on Syntax, Semantics and Structure in Statistical Translation (SSST 2014). ACL, 2014, pp. 103–111.


- [15] N. Parmar, A. Vaswani, J. Uszkoreit, L. Kaiser, N. Shazeer, A. Ku, and D. Tran, “Image Transformer,” in 35th International Conference on Machine Learning (ICML 2018), vol. 80. PMLR, 2018, pp. 4055– 4064.
- [16] L. Zhou, Y. Zhou, J. J. Corso, R. Socher, and C. Xiong, “End-toend dense video captioning with masked transformer,” in 2018 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2018). IEEE Computer Society, 2018, pp. 8739–8748.
- [17] F. Sun, J. Liu, J. Wu, C. Pei, X. Lin, W. Ou, and P. Jiang, “BERT4Rec: Sequential recommendation with bidirectional encoder representations from transformer,” in 28th ACM International Conference on Information and Knowledge Management (CIKM 2019). ACM, 2019, p. 1441–1450.
- [18] F. Wang and D. M. J. Tax, “Survey on the attention based RNN model and its applications in computer vision,” arXiv:1601.06823, 2016.
- [19] J. B. Lee, R. A. Rossi, S. Kim, N. K. Ahmed, and E. Koh, “Attention models in graphs: A survey,” ACM Transitions on Knowledge Discovery from Data, vol. 13, pp. 62:1–62:25, 2019.
- [20] S. Chaudhari, V. Mithal, G. Polatkan, and R. Ramanath, “An attentive survey of attention models,” ACM Transactions on Intelligent Systems and Technology, vol. 12, no. 5, pp. 1–32, 2021.
- [21] D. Hu, “An introductory survey on attention mechanisms in NLP problems,” in Proceedings of the 2019 Intelligent Systems Conference (IntelliSys 2019), ser. AISC, vol. 1038. Springer, 2020, pp. 432–448.
- [22] A. Galassi, M. Lippi, and P. Torroni, “Attention, please! a critical review of neural attention models in natural language processing,” arXiv:1902.02181, 2019.
- [23] M. Daniluk, T. Rockt¨aschel, J. Welbl, and S. Riedel, “Frustratingly short attention spans in neural language modeling,” in 5th International Conference on Learning Representations (ICLR 2017), 2017.
- [24] Y. Xu, Q. Kong, Q. Huang, W. Wang, and M. D. Plumbley, “Attention and localization based on a deep convolutional recurrent model for weakly supervised audio tagging,” in Proceedings of the 18th Annual Conference of the International Speech Communication Association (Interspeech 2017). ISCA, 2017, pp. 3083–3087.
- [25] C. Yu, K. S. Barsim, Q. Kong, and B. Yang, “Multi-level attention model for weakly supervised audio classification,” in Proceedings of the Detection and Classification of Acoustic Scenes and Events 2018 Workshop (DCASE 2018), 2018, pp. 188–192.
- [26] S. Sharma, R. Kiros, and R. Salakhutdinov, “Action recognition using visual attention,” in Proceedings of the 4th International Conference on Learning Representations Workshop (ICLR 2016), 2016.
- [27] L. Gao, Z. Guo, H. Zhang, X. Xu, and H. T. Shen, “Video captioning with attention-based LSTM and semantic consistency,” IEEE Transactions on Multimedia, vol. 19, no. 9, pp. 2045–2055, 2017.
- [28] H. Ying, F. Zhuang, F. Zhang, Y. Liu, G. Xu, X. Xie, H. Xiong, and J. Wu, “Sequential recommender system based on hierarchical attention networks,” in 27th International Joint Conference on Artificial Intelligence (IJCAI 2018). IJCAI, 2018, pp. 3926–3932.
- [29] H. Song, D. Rajan, J. Thiagarajan, and A. Spanias, “Attend and diagnose: Clinical time series analysis using attention models,” in 32nd AAAI Conference on Artificial Intelligence (AAAI 2018). AAAI Press, 2018, pp. 4091–4098.
- [30] D. T. Tran, A. Iosifidis, J. Kanniainen, and M. Gabbouj, “Temporal attention-augmented bilinear network for financial time-series data analysis,” IEEE Transactions on Neural Networks and Learning Systems, vol. 30, no. 5, pp. 1407–1418, 2019.
- [31] P. Veliˇckovi´c, G. Cucurull, A. Casanova, A. Romero, P. Lio, and Y. Bengio, “Graph attention networks,” in 6th International Conference on Learning Representations (ICLR 2018), 2018.
- [32] J. Lu, J. Yang, D. Batra, and D. Parikh, “Hierarchical questionimage co-attention for visual question answering,” in 30th Annual Conference on Neural Information Processing Systems (NIPS 2016). Curran Associates, Inc., 2016, pp. 289–297.
- [33] F. Fan, Y. Feng, and D. Zhao, “Multi-grained attention network for aspect-level sentiment classification,” in 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP 2018). ACL, 2018, pp. 3433–3442.
- [34] D. Ma, S. Li, X. Zhang, and H. Wang, “Interactive attention networks for aspect-level sentiment classification,” in 26th International Joint Conference on Artificial Intelligence (IJCAI 2017). IJCAI, 2017, pp. 4068–4074.
- [35] M. Seo, A. Kembhavi, A. Farhadi, and H. Hajishirzi, “Bidirectional attention flow for machine comprehension,” in 4th International Conference on Learning Representations (ICLR 2016), 2016.


- [36] S. Zheng and R. Xia, “Left-center-right separated neural network for aspect-based sentiment analysis with rotatory attention,” arXiv:1802.00892, 2018.
- [37] B. Jing, P. Xie, and E. Xing, “On the automatic generation of medical imaging reports,” in 56th Annual Meeting of the Association for Computational Linguistics (ACL 2018). ACL, 2018, pp. 2577–2586.
- [38] J. Gao, X. Wang, Y. Wang, Z. Yang, J. Gao, J. Wang, W. Tang, and X. Xie, “CAMP: Co-attention memory networks for diagnosis prediction in healthcare,” in 2019 IEEE International Conference on Data Mining (ICDM 2019). IEEE, 2019, pp. 1036–1041.
- [39] Y. Tay, A. T. Luu, and S. C. Hui, “Multi-pointer co-attention networks for recommendation,” in 24th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining (KDD 2018). ACM, 2018, pp. 2309–2318.
- [40] S. Liu, Z. Chen, H. Liu, and X. Hu, “User-video co-attention network for personalized micro-video recommendation,” in 2019 World Wide Web Conference (WWW 2019). ACM, 2019, pp. 3020– 3026.
- [41] M. Tu, G. Wang, J. Huang, Y. Tang, X. He, and B. Zhou, “Multihop reading comprehension across multiple documents by reasoning over heterogeneous graphs,” in 57th Annual Meeting of the Association for Computational Linguistics (ACL 2019). Association for Computational Linguistics, 2019, pp. 2704–2713.
- [42] Y.-J. Lu and C.-T. Li, “GCAN: Graph-aware co-attention networks for explainable fake news detection on social media,” in 58th Annual Meeting of the Association for Computational Linguistics (ACL 2020). ACL, 2020, pp. 505–514.
- [43] O. Wallaart and F. Frasincar, “A hybrid approach for aspectbased sentiment analysis using a lexicalized domain ontology and attentional neural models,” in 16th Extended Semantic Web Conference (ESWC 2019), ser. LNCS, vol. 11503. Springer, 2019, pp. 363–378.
- [44] S. Zhao and Z. Zhang, “Attention-via-attention neural machine translation,” in 32nd AAAI Conference on Artificial Intelligence (AAAI 2018). AAAI Press, 2018, pp. 563–570.
- [45] L. Wu, L. Chen, R. Hong, Y. Fu, X. Xie, and M. Wang, “A hierarchical attention model for social contextual image recommendation,” IEEE Transactions on Knowledge and Data Engineering, 2019.
- [46] Y. Wang, S. Wang, J. Tang, N. O’Hare, Y. Chang, and B. Li, “Hierarchical attention network for action recognition in videos,” arXiv:1607.06416, 2016.
- [47] Z. Li, Y. Wei, Y. Zhang, and Q. Yang, “Hierarchical attention transfer network for cross-domain sentiment classification,” in 32nd AAAI Conference on Artificial Intelligence (AAAI 2018). AAAI Press, 2018, pp. 5852–5859.
- [48] C. Xing, Y. Wu, W. Wu, Y. Huang, and M. Zhou, “Hierarchical recurrent attention network for response generation,” in 32nd AAAI Conference on Artificial Intelligence (AAAI 2018). AAAI Press, 2018, pp. 5610–5617.
- [49] V. A. Sindagi and V. M. Patel, “HA-CCN: Hierarchical attentionbased crowd counting network,” IEEE Transactions on Image Processing, vol. 29, pp. 323–335, 2019.
- [50] D. Kiela, C. Wang, and K. Cho, “Dynamic meta-embeddings for improved sentence representations,” in 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP 2018). ACL, 2018, pp. 1466–1477.
- [51] S. Maharjan, M. Montes, F. A. Gonz´alez, and T. Solorio, “A genre-aware attention model to improve the likability prediction of books,” in 2018 Conference on Empirical Methods in Natural Language Processing (EMNLP 2018). ACL, 2018, pp. 3381–3391.
- [52] G. I. Winata, Z. Lin, and P. Fung, “Learning multilingual metaembeddings for code-switching named entity recognition,” in 4th Workshop on Representation Learning for NLP (RepL4NLP 2019). ACL, 2019, pp. 181–186.
- [53] R. Jin, L. Lu, J. Lee, and A. Usman, “Multi-representational convolutional neural networks for text classification,” Computational Intelligence, vol. 35, no. 3, pp. 599–609, 2019.
- [54] A. Sordoni, P. Bachman, A. Trischler, and Y. Bengio, “Iterative alternating neural attention for machine reading,” arXiv:1606.02245, 2016.
- [55] A. Graves, G. Wayne, and I. Danihelka, “Neural Turing machines,” arXiv:1410.5401, 2014.
- [56] D. Britz, A. Goldie, M.-T. Luong, and Q. Le, “Massive exploration of neural machine translation architectures,” in 2017 Conference on Empirical Methods in Natural Language Processing (EMNLP 2017). ACL, 2017, pp. 1442–1451.


- [57] R. J. Williams, “Simple statistical gradient-following algorithms for connectionist reinforcement learning,” Machine Learning, vol. 8, no. 3, pp. 229–256, 1992.
- [58] T. Shen, T. Zhou, G. Long, J. Jiang, S. Wang, and C. Zhang, “Reinforced self-attention network: a hybrid of hard and soft attention for sequence modeling,” in 27th International Joint Conference on Artificial Intelligence (IJCAI 2018). IJCAI, 2018, pp. 4345–4352.
- [59] M. Malinowski, C. Doersch, A. Santoro, and P. Battaglia, “Learning visual question answering by bootstrapping hard attention,” in 2018 European Conference on Computer Vision (ECCV 2018), 2018.
- [60] Y. Liu, W. Wang, Y. Hu, J. Hao, X. Chen, and Y. Gao, “Multiagent game abstraction via graph attention neural network,” in 34th AAAI Conference on Artificial Intelligence (AAAI 2020), vol. 34, no. 05. AAAI Press, 2020, pp. 7211–7218.
- [61] S. Seo, J. Huang, H. Yang, and Y. Liu, “Interpretable convolutional neural networks with dual local and global attention for review rating prediction,” in 11th ACM Conference on Recommender Systems (RecSys 2017). ACM, 2017, pp. 297–305.
- [62] J. Wang, C. Sun, S. Li, X. Liu, L. Si, M. Zhang, and G. Zhou, “Aspect sentiment classification towards question-answering with reinforced bidirectional attention network,” in 57th Annual Meeting of the Association for Computational Linguistics (ACL 2019). ACL, 2019, pp. 3548–3557.
- [63] M. Jiang, C. Li, J. Kong, Z. Teng, and D. Zhuang, “Crosslevel reinforced attention network for person re-identification,” Journal of Visual Communication and Image Representation, vol. 69, p. 102775, 2020.
- [64] T. Shen, T. Zhou, G. Long, J. Jiang, S. Pan, and C. Zhang, “DiSAN: Directional self-attention network for RNN/CNN-free language understanding,” in 32nd AAAI Conference on Artificial Intelligence (AAAI 2018). AAAI Press, 2018, pp. 5446–5455.
- [65] O. Arshad, I. Gallo, S. Nawaz, and A. Calefati, “Aiding intra-text representations with visual context for multimodal named entity recognition,” in 2019 International Conference on Document Analysis and Recognition (ICDAR 2019). IEEE, 2019, pp. 337–342.
- [66] W. Wu, X. Sun, and H. Wang, “Question condensing networks for answer selection in community question answering,” in Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (ACL 2018). ACL, 2018, pp. 1746–1755.
- [67] O. Oktay, J. Schlemper, L. L. Folgoc, M. Lee, M. Heinrich, K. Misawa, K. Mori, S. McDonagh, N. Y. Hammerla, B. Kainz, B. Glocker, and D. Rueckert, “Attention U-Net: Learning where to look for the pancreas,” in 1st Medical Imaging with Deep Learning Conference (MIDL 2018), 2018.
- [68] R. Tan, J. Sun, B. Su, and G. Liu, “Extending the transformer with context and multi-dimensional mechanism for dialogue response generation,” in 8th International Conference on Natural Language Processing and Chinese Computing (NLPCC 2019), ser. LNCS, J. Tang, M.-Y. Kan, D. Zhao, S. Li, and H. Zan, Eds., vol.

11839. Springer, 2019, pp. 189–199.

- [69] L. Chen, B. Lv, C. Wang, S. Zhu, B. Tan, and K. Yu, “Schemaguided multi-domain dialogue state tracking with graph attention neural networks,” in 34th AAAI Conference on Artificial Intelligence (AAAI 2020), vol. 34, no. 05. AAAI Press, 2020, pp. 7521–7528.
- [70] H. Wang, G. Liu, A. Liu, Z. Li, and K. Zheng, “Dmran: A hierarchical fine-grained attention-based network for recommendation,” in 28th International Joint Conference on Artificial Intelligence (IJCAI 2019).
- [71] Z. Lin, M. Feng, C. N. d. Santos, M. Yu, B. Xiang, B. Zhou, and Y. Bengio, “A structured self-attentive sentence embedding,” in 5th International Conference on Learning Representations (ICLR 2017), 2017.
- [72] J. L. Ba, J. R. Kiros, and G. E. Hinton, “Layer normalization,” arXiv:1607.06450, 2016.
- [73] H. Zhao, J. Jia, and V. Koltun, “Exploring self-attention for image recognition,” in 2020 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2020), 2020, pp. 10076–10085.
- [74] H. Zhang, I. Goodfellow, D. Metaxas, and A. Odena, “Selfattention generative adversarial networks,” in 36th International Conference on Machine Learning (ICML 2019), ser. Proceedings of Machine Learning Research, K. Chaudhuri and R. Salakhutdinov, Eds., vol. 97. PMLR, 2019, pp. 7354–7363.
- [75] I. Goodfellow, J. Pouget-Abadie, M. Mirza, B. Xu, D. WardeFarley, S. Ozair, A. Courville, and Y. Bengio, “Generative adversarial nets,” in 27th Annual Conference on Neural Information


- Processing Systems (NIPS 2014). Curran Associates, Inc., 2014, pp. 2672–2680.
- [76] A. Sinha and J. Dolz, “Multi-scale self-guided attention for medical image segmentation,” IEEE Journal of Biomedical and Health Informatics, vol. 25, no. 1, pp. 121–130, 2021.
- [77] J. Fajtl, H. S. Sokeh, V. Argyriou, D. Monekosso, and P. Remagnino, “Summarizing videos with attention,” in 2018 Asian Conference on Computer Vision (ACCV 2018), ser. LNCS, vol. 11367. Springer, 2018, pp. 39–54.
- [78] J. Salazar, K. Kirchhoff, and Z. Huang, “Self-attention networks for connectionist temporal classification in speech recognition,” in 2019 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP 2019). IEEE, 2019, pp. 7115–7119.
- [79] T. Afouras, J. S. Chung, A. Senior, O. Vinyals, and A. Zisserman, “Deep audio-visual speech recognition,” IEEE Transactions on Pattern Analysis and Machine Intelligence, pp. 1–1, 2018.
- [80] S. Zhang, Y. Tay, L. Yao, and A. Sun, “Next item recommendation with self-attention,” arXiv preprint arXiv:1808.06414, 2018.
- [81] G. Letarte, F. Paradis, P. Gigu`ere, and F. Laviolette, “Importance of self-attention for sentiment analysis,” in 2018 Workshop BlackboxNLP: Analyzing and Interpreting Neural Networks for NLP (BlackboxNLP 2018). ACL, 2018, pp. 267–275.
- [82] A. Sankar, Y. Wu, L. Gou, W. Zhang, and H. Yang, “Dysat: Deep neural representation learning on dynamic graphs via selfattention networks,” in 13th International Conference on Web Search and Data Mining (WSDM 2020), 2020, pp. 519–527.
- [83] P. Veliˇckovi´c, G. Cucurull, A. Casanova, A. Romero, P. Li`o, and Y. Bengio, “Graph attention networks,” in 5th International Conference on Learning Representations (ICLR 2017), 2017.
- [84] S. Iida, R. Kimura, H. Cui, P.-H. Hung, T. Utsuro, and M. Nagata, “Attention over heads: A multi-hop attention for neural machine translation,” in 57th Annual Meeting of the Association for Computational Linguistics: Student Research Workshop (ACL-SRW 2019). ACL, 2019, pp. 217–222.
- [85] N. K. Tran and C. Niedere´ee, “Multihop attention networks for question answer matching,” in 41st ACM SIGIR International Conference on Research & Development in Information Retrieval (SIGIR 2018). ACM, 2018, pp. 325–334.
- [86] Y. Gong and S. R. Bowman, “Ruminating reader: Reasoning with gated multi-hop attention,” in 5th International Conference on Learning Representation (ICLR 2017), 2017.
- [87] S. Yoon, S. Byun, S. Dey, and K. Jung, “Speech emotion recognition using multi-hop attention mechanism,” in 2019 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP 2019). IEEE, 2019, pp. 2822–2826.
- [88] Z. Yang, X. He, J. Gao, L. Deng, and A. Smola, “Stacked attention networks for image question answering,” in 2016 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2016), 2016, pp. 21–29.
- [89] Y. Wang, A. Sun, J. Han, Y. Liu, and X. Zhu, “Sentiment analysis by capsules,” in 2018 World Wide Web Conference (WWW 2018). ACM, 2018, p. 1165–1174.
- [90] S. Sabour, N. Frosst, and G. E. Hinton, “Dynamic routing between capsules,” in 31st Annual Conference on Neural Information Processing Systems (NIPS 2017). Curran Associates, Inc., 2017, p. 3859–3869.
- [91] M. India, P. Safari, and J. Hernando, “Self multi-head attention for speaker recognition,” in Proceedings of the 20th Annual Conference of the International Speech Communication Association (Interspeech 2019). ISCA, 2019, pp. 2822–2826.
- [92] C. Wu, F. Wu, S. Ge, T. Qi, Y. Huang, and X. Xie, “Neural news recommendation with multi-head self-attention,” in 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP 2019). ACL, 2019, pp. 6389–6394.
- [93] Y. Wang, W. Chen, D. Pi, and L. Yue, “Adversarially regularized medication recommendation model with multi-hop memory network,” Knowledge and Information Systems, vol. 63, no. 1, pp. 125– 142, 2021.
- [94] M. Cornia, M. Stefanini, L. Baraldi, and R. Cucchiara, “Meshedmemory transformer for image captioning,” in 2020 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2020), 2020, pp. 10578–10587.
- [95] J. Chen, Y. Lu, Q. Yu, X. Luo, E. Adeli, Y. Wang, L. Lu, A. L. Yuille, and Y. Zhou, “TransUnet: Transformers make strong encoders for medical image segmentation,” arXiv preprint arXiv:2102.04306, 2021.


- [96] P. Zhong, D. Wang, and C. Miao, “Knowledge-enriched transformer for emotion detection in textual conversations,” in 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP 2019). ACL, 2019, pp. 165–176.
- [97] Y. Zhou, R. Ji, J. Su, X. Sun, and W. Chen, “Dynamic capsule attention for visual question answering,” in 33rd AAAI Conference on Artificial Intelligence (AAAI 2019), vol. 33, no. 01. AAAI Press, 2019, pp. 9324–9331.
- [98] Y. Wang, A. Sun, M. Huang, and X. Zhu, “Aspect-level sentiment analysis using AS-capsules,” in The World Wide Web Conference, 2019, pp. 2033–2044.
- [99] Z. Dai, Z. Yang, Y. Yang, J. Carbonell, Q. Le, and R. Salakhutdinov, “Transformer-XL: Attentive language models beyond a fixedlength context,” in 57th Annual Meeting of the Association for Computational Linguistics (ACL 2019). ACL, 2019, pp. 2978–2988.
- [100] N. Kitaev, Ł. Kaiser, and A. Levskaya, “Reformer: The efficient Transformer,” in 8th International Conference on Learning Representations (ICLR 2020), 2020.
- [101] S. Wang, B. Li, M. Khabsa, H. Fang, and H. Ma, “Linformer: Selfattention with linear complexity,” arXiv:2006.04768, 2020.
- [102] Z. Wu, Z. Liu, J. Lin, Y. Lin, and S. Han, “Lite transformer with long-short range attention,” in 8th International Conference on Learning Representations (ICLR 2020), 2020.
- [103] Y. Tay, D. Bahri, D. Metzler, D.-C. Juan, Z. Zhao, and C. Zheng, “Synthesizer: Rethinking self-attention for transformer models,” in Proceedings of the 38th International Conference on Machine Learning (ICML 2021), vol. 139. PMLR, 2021, pp. 10183–10192.
- [104] Y. Tay, M. Dehghani, D. Bahri, and D. Metzler, “Efficient transformers: A survey,” arXiv:2009.06732, 2020.
- [105] X. Li, J. Song, L. Gao, X. Liu, W. Huang, X. He, and C. Gan, “Beyond RNNs: Positional self-attention with co-attention for video question answering,” in 33rd AAAI Conference on Artificial Intelligence (AAAI 2019), vol. 33. AAAI Press, 2019, pp. 8658– 8665.
- [106] A. W. Yu, D. Dohan, M.-T. Luong, R. Zhao, K. Chen, M. Norouzi, and Q. V. Le, “QANet: Combining local convolution with global self-attention for reading comprehension,” in 6th International Conference on Learning Representations (ICLR 2018), 2018.
- [107] K. Papineni, S. Roukos, T. Ward, and W.-J. Zhu, “BLEU: a method for automatic evaluation of machine translation,” in 40th Annual Meeting of the Association for Computational Linguistics (ACL 2002). ACL, 2002, pp. 311–318.
- [108] S. Banerjee and A. Lavie, “METEOR: An automatic metric for MT evaluation with improved correlation with human judgments,” in 2005 Workshop on Intrinsic and Extrinsic Evaluation Measures for Machine Translation and/or Summarization. ACL, 2005, pp. 65–72.
- [109] R. Sennrich, “Perplexity minimization for translation model domain adaptation in statistical machine translation,” in 13th Conference of the European Chapter of the Association for Computational Linguistics (EACL 2012). ACL, 2012, pp. 539–549.
- [110] M. Popovi´c and H. Ney, “Word error rates: Decomposition over POS classes and applications for error analysis,” in 2nd Workshop on Statistical Machine Translation (WMT 2007). ACL, 2007, pp. 48–55.
- [111] P. Schwarz, P. Matˇejka, and J. Cernock`ˇ y, “Towards lower error rates in phoneme recognition,” in 7th International Conference on Text, Speech and Dialogue (TSD 2004), ser. LNCS, vol. 3206. Springer, 2004, pp. 465–472.
- [112] D. S. Turaga, Y. Chen, and J. Caviedes, “No reference PSNR estimation for compressed pictures,” Signal Processing: Image Communication, vol. 19, no. 2, pp. 173–184, 2004.
- [113] P. Ndajah, H. Kikuchi, M. Yukawa, H. Watanabe, and S. Muramatsu, “SSIM image quality metric for denoised images,” in 3rd WSEAS International Conference on Visualization, Imaging and Simulation (VIS 2010). WSEAS, 2010, pp. 53–58.
- [114] M. A. Rahman and Y. Wang, “Optimizing intersection-over-union in deep neural networks for image segmentation,” in 12th International Symposium on Visual Computing (ISVC 2016), ser. LNCS, vol. 10072. Springer, 2016, pp. 234–244.
- [115] X. Chen, L. Yao, and Y. Zhang, “Residual attention U-net for automated multi-class segmentation of COVID-19 chest CT images,” arXiv:2004.05645, 2020.
- [116] S. Liu, Y. Chen, K. Liu, and J. Zhao, “Exploiting argument information to improve event detection via supervised attention mechanisms,” in 55th Annual Meeting of the Association for Computational Linguistics (ACL 2017). ACL, 2017, pp. 1789–1798.


- [117] C. Liu, J. Mao, F. Sha, and A. Yuille, “Attention correctness in neural image captioning,” in 31st AAAI Conference on Artificial Intelligence (AAAI 2017). AAAI Press, 2017, pp. 4176–4182.
- [118] A. Das, H. Agrawal, L. Zitnick, D. Parikh, and D. Batra, “Human attention in visual question answering: Do humans and deep networks look at the same regions?” Computer Vision and Image Understanding, vol. 163, pp. 90 – 100, 2017.
- [119] Y. Yu, J. Choi, Y. Kim, K. Yoo, S.-H. Lee, and G. Kim, “Supervising neural attention models for video captioning by human gaze data,” in 2017 IEEE Conference on Computer Vision and Pattern Recognition (CVPR 2017). IEEE Computer Society, 2017.
- [120] S. Jain and B. C. Wallace, “Attention is not explanation,” in 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (NAACLHLT 2019). ACL, 2019, pp. 3543–3556.
- [121] S. Wiegreffe and Y. Pinter, “Attention is not not explanation,” in 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP 2019). ACL, 2019, pp. 11–20.
- [122] A. K. Mohankumar, P. Nema, S. Narasimhan, M. M. Khapra, B. V. Srinivasan, and B. Ravindran, “Towards transparent and explainable attention models,” in 58th Annual Meeting of the Association for Computational Linguistics (ACL 2020). ACL, 2020, pp. 4206–4216.
- [123] K. K. Thekumparampil, C. Wang, S. Oh, and L.-J. Li, “Attentionbased graph neural network for semi-supervised learning,” arXiv:1803.03735, 2018.
- [124] D. Nie, Y. Gao, L. Wang, and D. Shen, “ASDNet: Attention based semi-supervised deep networks for medical image segmentation,” in 21st International Conference on Medical Image Computing and Computer-Assisted Intervention (MICCAI 2018), ser. LNCS, vol.

11073. Springer, 2018, pp. 370–378.

- [125] Y. Alami Mejjati, C. Richardt, J. Tompkin, D. Cosker, and K. I. Kim, “Unsupervised attention-guided image-to-image translation,” in 32nd Annual Conference on Neural Information Processing Systems (NIPS 2018). Curran Associates, Inc., 2018, pp. 3693– 3703.
- [126] R. He, W. S. Lee, H. T. Ng, and D. Dahlmeier, “An unsupervised neural attention model for aspect extraction,” in 55th Annual Meeting of the Association for Computational Linguistics (ACL 2017). ACL, 2017, pp. 388–397.


Gianni Brauwers was born in Spijkenisse, the Netherlands, in 1998. He received the B.S. degree in econometrics and operations research from Erasmus University Rotterdam, Rotterdam, the Netherlands, in 2019, and is currently pursuing the M.S. degree in econometrics and management science at Erasmus University Rotterdam.

He is a Research Assistant at Erasmus University Rotterdam, focusing his research on neural attention models and sentiment analysis.

Flavius Frasincar was born in Bucharest, Romania, in 1971. He received the M.S. degree in computer science, in 1996, and the M.Phil. degree in computer science, in 1997, from Politehnica University of Bucharest, Bucharest, Romania, and the P.D.Eng. degree in computer science, in 2000, and the Ph.D. degree in computer science, in 2005, from Eindhoven University of Technology, Eindhoven, the Netherlands.

Since 2005, he has been an Assistant Profes-

sor in computer science at Erasmus University Rotterdam, Rotterdam, the Netherlands. He has published in numerous conferences and journals in the areas of databases, Web information systems, personalization, machine learning, and the Semantic Web. He is a member of the editorial boards of Decision Support Systems, International Journal of Web Engineering and Technology, and Computational Linguistics in the Netherlands Journal, and co-editor-in-chief of the Journal of Web Engineering. Dr. Frasincar is a member of the Association for Computing Machinery.

