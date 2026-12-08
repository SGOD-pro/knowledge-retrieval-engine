Element-wise Attention Is All You Need

Guoxin Feng 1

arXiv:2501.05730v1 [cs.LG] 10 Jan 2025

Abstract

capture long-range dependencies, while traditional Recur-
rent Neural Networks (RNNs) (Hochreiter, 1997; Chung
et al., 2014) do not support parallel training and are prone
to exploding or vanishing gradients. In contrast, the self-
attention (SA) (Vaswani, 2017) mechanism overcomes these
limitations and has demonstrated superior performance
across various domains (Dai et al., 2019; Dosovitskiy, 2020;
Brown et al., 2020), including natural language processing
(NLP), computer vision (CV), and time-series analysis.

The self-attention (SA) mechanism has demon-
strated superior performance across various do-
mains, yet it suffers from substantial complexity
during both training and inference. The next-
generation architecture, aiming at retaining the
competitive performance of SA while achieving
low-cost inference and efficient long-sequence
training, primarily focuses on three approaches:
linear attention, linear RNNs, and state space mod-
els. Although these approaches achieve reduced
complexity than SA, they all have built-in per-
formance degradation factors, such as diminished
“spikiness” and compression of historical informa-
tion. In contrast to these approaches, we propose
a novel element-wise attention mechanism, which
uses the element-wise squared Euclidean distance,
instead of the dot product operation, to compute
similarity and approximates the quadratic com-
plexity term exp(q ic k jc ) with a Taylor polyno-
mial. This design achieves remarkable efficiency:
during training, the element-wise attention has a
complexity of O(tLD), making long-sequence
training both computationally and memory effi-
cient, where L is the sequence length, D is the
feature dimension, and t is the highest order of
the polynomial; during inference, it can be refor-
mulated as recurrent neural networks, achieving
a inference complexity of O(tD). Furthermore,
the element-wise attention circumvents the per-
formance degradation factors present in these ap-
proaches and achieves performance comparable
to SA in both causal and non-causal forms.

Despite its superior performance, SA incurs significant com-
plexity in both training and inference. During inference, the
KV-caching (Pope et al., 2023) technique stores historical
key and value matrices, leading to an inference complex-
ity of O(LD), where L is the sequence length and D is
the feature dimension. Consequently, the inference cost
grows with the sequence length. During training, SA has
computational and memory complexities of O(L 2 ), which
makes training on long sequences both time-consuming and
memory-intensive.

Significant efforts have been devoted to developing the next-
generation architecture, aiming at simultaneously achieving
low-cost inference, efficient long-sequence training, and
SA-comparable performance, i.e., breaking the “impossi-
ble triangle”. Current research can be classified into three
main categories. First, linear attention (LA) (Katharopoulos
et al., 2020; Sun et al., 2023; Yang et al., 2024; 2025) em-
ploys kernels φ(q i ) · φ(k j T ) to approximate the exp(q i k j T )
in SA, achieving linear training complexity and constant
inference complexity with respect to the sequence length.
However, LA’s performance often lags behind SA, primarily
due to its lack of ”spikiness” (Zhang et al., 2024). Spik-
iness refers to the attention mechanisms assigning major
weights to a few critical tokens while assigning little weights
to others, leading to sharp attention weights distributions,
which greatly contributes to the effectiveness of attention
mechanisms. SA attains spikiness by using the exponential
function to amplify larger dot products and suppress smaller
ones. In contrast, LA loses this spikiness by eliminating
the exponential function. Secondly, linear RNNs (Bradbury
et al., 2017; Orvieto et al., 2023; Peng et al., 2023) elimi-
nate the non-linear functions in traditional RNNs, enabling
efficient parallel training while retaining the low-cost infer-
ence characteristic in traditional RNNs. However, linear
RNNs generally exhibit inferior performance compared to

1. Introduction

Traditional deep learning methods have significant limita-
tions: Convolutional Neural Networks (CNNs) struggle to

1
College of Information Science and Engineering, North-
eastern University, China. Correspondence to: Guoxin Feng
<2172064@stu.neu.edu.cn>.

1

Element-wise Attention Is All You Need

attention mechanisms. One reason is that eliminating non-
linear functions decreases the models’ representational ca-
pacity. Another reason is that, unlike attention mechanisms
allowing tokens to interact directly, RNNs process data se-
quentially and compress historical information into a single
hidden vector. This process gradually diminishes prior infor-
mation, limiting the models’ ability to capture long-range
dependencies. The third category of research focuses on
simulating state space models (SSMs) (Gu et al., 2021; Fu
et al., 2023; Gu & Dao, 2023; Poli et al., 2023; Parnichkun
et al., 2024). These models exhibit performance degrada-
tion factors similar to those in RNNs, and require complex
implementations to maintain efficiency during training and
inference. None of the three categories of work has yet
succeeded in breaking the “impossible triangle”.

scale with sequence length and are significantly affected by
changes in batch size.

2. Notations

Let X ∈ R L×D denote a sequence of L token vectors,
each comprising D channels. We introduce the following
notation: X i: ∈ R D or X i ∈ R D denotes the i-th token
vector; X :c ∈ R L denotes the elements in the c-th channel
across all tokens; X ic ∈ R denotes the element at the i-th
token vector and c-th channel.

In Self-Attention (SA), dot-product operations are fre-
quently used. Specifically, for q i = (q i1 , . . . , q iD ) ∈ R D
and k j = (k j1 , . . . , k jD ) ∈ R D , their dot product is
calculated as q i k j T = q i1 k j1 + · · · + q iD k jD ∈ R. In
Element-wise Attention (EA), element-wise operations are
used. Specifically, � the element-wise squaring of q i is
2
2
q i 2 = q i1
, . . . , q iD
∈ R D ; the element-wise multiplica-
tion between q i and k j is q i k j = (q i1 k j1 , . . . , q iD k jD ) ∈
R D ; and the element-wise division is given by k q i j =
�
�
q iD
q i1
∈ R D .
k j1 , . . . , k jD

Research (Arora et al., 2024) has demonstrated that the Tay-
lor polynomial can preserve the spikiness introduced by the

(q i k ⊤ ) 2

j
exponential function (exp(q i k j ⊤ ) = 1 + q i k j ⊤ +
+
2
t
· · · ), leading to the training complexity of O(LD ) and the
inference complexity of O(D t ), where t denotes the highest
order of the polynomial. Notably, the exponential complex-
ity with respect to the feature dimension D arises from the
dot-product operation, which is the standard operation for
computing similarity in traditional attention mechanisms.
We propose that, by replacing the dot-product operation with
element-wise operation, the incredible efficiency (a train-
ing complexity of O(tLD) and an inference complexity of
O(tD)) can be achieved. And the proposed element-wise
attention avoids the aforementioned performance degrada-
tion factors. Specifically, we use the element-wise squared
Euclidean distance to measure the similarity between query
and key elements at an arbitrary channel c. Then, the Soft-
max function converts the similarity scores into attention
weights. The quadratic complexity term exp(q ic k jc ) intro-
duced by the Softmax function is approximated using a
Taylor polynomial.

3. Element-wise Attention

In section 3.1, we formalize the full version of Element-wise
Attention (EA), which can serve as a replacement of SA in
Transformer architectures. Subsequently, in section 3.2, the
EA-series, with only linear training complexity, is derived
by approximating the quadratic complexity term in EA using
a Taylor polynomial. In section 3.3, we formalize the causal
EA-series, which can be reformulated as recurrent neural
networks (RNNs) to enable efficient inference. Finally, in
section 3.4, EA and EA-series are compared with various
methods.

3.1. EA

We conducted extensive experiments to compare the
element-wise attention with SA, and the results demonstrate
that the element-wise attention simultaneously achieves low-
cost inference, efficient long-sequence training, and SA-
comparable performance. In performance comparisons, the
element-wise attention achieves results comparable to self-
attention in both causal and non-causal forms on time series
datasets, particularly when high-order Taylor polynomials
are applied. During training, the element-wise attention
demonstrates higher training efficiency than SA in terms of
memory usage and throughput. And this advantage becomes
more pronounced as the sequence length increases. During
inference, the element-wise attention can be reformulated as
recurrent neural networks, resulting in inference costs that
remain constant with respect to the sequence length and are
minimally impacted by variations in batch size. In contrast,
SA relies on KV-caching, leading to inference costs that

In this section, we introduce the full version of EA. Figure
1 illustrates the computation process of EA.

Specifically, the input sequence X ∈ R L×D is first pro-
jected onto the corresponding representations: queries (q),
keys (k), values (v) ∈ R L×D . Then, a feature tensor is
constructed using q and k. The element o ijc ∈ R in the fea-
ture tensor, which directly quantifies the similarity between
q ic ∈ R and k jc ∈ R, is calculated as follows:

o ijc = −(q ic − k jc ) 2

(1)

Subsequently, a Softmax function normalizes o i:c ∈ R L ,
transforming them into weights that are then assigned to
v :c ∈ R L to produce y ic ∈ R.

The complete computational formula for EA is presented be-
low, where squaring, multiplication and division operations

2

Element-wise Attention Is All You Need

Figure 1. Illustration of EA’s computation process. Specifically, we obtain the similarity scores o ijc ∈ R by computing the squared
Euclidean distances between the query element q ic ∈ R and the key element k jc ∈ R. Subsequently, the Softmax function converts
o i:c ∈ R L into weights, which are assigned to v :c ∈ R L to produce y ic ∈ R.

are all performed element-wise:

mulated as follows:

−(q i −k j ) 2
v j
j=1 e
P L
−(q i −k j ) 2
j=1 e

P L

y i =

−k j 2 −q i 2 2q i k j
e e
v j
j=1 e
P L
−k j 2 −q i 2 2q i k j
e e
j=1 e

P L

−(q i −k j ) 2
v j
j=1 e
P L
−(q i −k j ) 2
j=1 e

=

P L

y i =

(2)

−k j 2 2q i k j
e
v j
j=1 e
P L
−k j 2 2q i k j
e
j=1 e

P L

=

(3)

We can find that the quadratic complexity arises from com-
puting e 2q i k j . To reduce the complexity, we approximate
e 2q i k j using a Taylor polynomial:

3.2. EA-series

e 2q i k j =

EA construct a feature tensor to meticulously mobilizes the
value elements, but it introduces significant complexity. To
reduce the complexity and facilitate efficient training and
inference, we approximate the quadratic complexity term in
EA using a Taylor polynomial, deriving the EA-series. The
derivation process is outlined below.

+∞
X
(2q i k j ) n

n=0

n!

= 1 + 2q i k j +

2 2 2 2
q k + · · · (4)
2! i j

Substituting this polynomial into equation 3, we can obtain
the EA-series with only linear complexity:

−k j 2 2q i k j
e
v j
j=1 e
P L
−k j 2 2q i k j
e
j=1 e

P L

Given that the squaring, multiplication and division opera-
tions are performed element-wise, equation 2 can be refor-

y i =

3

Element-wise Attention Is All You Need

import torch
import math

# t is the number of terms taken in the Taylor series .
# e xp o ne nt_t ensor : (0 , 1 , 2 ,... , t -1) , [t , 1 , 1]
exp on ent _ten so r = torch . arange ( t ) . reshape (t , 1 , 1)
# taylor_coeff : (2^0/0! , 2^1/1! ,... , 2^( t -1) /( t -1) !) , [t , 1 , 1]
taylor_coeff = [2 ** i / math . factorial ( i ) for i in range ( t ) ]
taylor_coeff = torch . tensor ( taylor_coeff ) . reshape (t , 1 , 1)

def EA_series (
q,
k,
v,
exponent_tensor ,
taylor_coeff ,
):

# Query matrix , [ BS ,
# Key matrix , [ BS ,
# Value matrix , [ BS ,
# [t ,
# [t ,

k = k . unsqueeze (1)
# exp_k : exp ( - k ^2)
exp_k = torch . exp ( - torch . pow (k , 2) )
# K : ( k ^0 , k ^1 ,... , k ^( t -1) )
K = torch . pow (k , e xponent_tensor )

Den
Num
Num
Den

q
#
q
#
q

=
=
=
=

K * exp_k
Den * v . unsqueeze (1)
Num . sum (2) . unsqueeze ( -2)
Den . sum (2) . unsqueeze ( -2)

L,
L,
L,
1,
1,

D]
D]
D]
1]
1]

# [ BS , 1 , L , D ]

# [ BS , 1 , L , D ]

# [ BS , t , L , D ]

# denominator ,
# numerator ,
#
#

[ BS ,
[ BS ,
[ BS ,
[ BS ,

t,
t,
t,
t,

L,
L,
1,
1,

D]
D]
D]
D]

Figure 3. An illustration of e x alongside its second- and sixth-order
Taylor polynomials.

= q . unsqueeze (1)
# [ BS , 1 , L , D ]
( q ^0 , q ^1 ,... , q ^( t -1) )
= torch . pow (q , e xponent_tensor )
# [ BS , t , L , D ]
( q ^0 * 2^0/0! , q ^1 * 2^1/1! ,... , q ^( t -1) * 2^( t -1) /( t -1) !)
= q * taylor_coeff
# [ BS , t , L , D ]

typically remain within a restricted range near the origin
due to initialization and normalization techniques.

output = torch . sum ( q * Num , dim =1) / torch . sum ( q * Den , dim =1)
return output
# [ BS , L , D ]

Figure 2. PyTorch implementation of EA-series.

3.3. Causal EA-series

Attention mechanisms have two forms: causal and non-
causal. In non-causal attention, each token can attend to all
tokens within the sequence. Equation 5 is the non-causal
EA-series. Conversely, causal attention allows each token
to attend only to preceding and current tokens, excluding
subsequent tokens. Large language models (LLMs) typi-
cally use causal attention. The causal EA-series is formally
defined in equation 6 and can be implemented by replacing
the sum() in figure 2 with cumsum().

�i
h
�
2
2
e −k j v j 1 + 2q i k j + 2 2! q i 2 k j 2 + · · ·
h
= P
�i
2
L
−k j 2
1 + 2q i k j + 2 2! q i 2 k j 2 + · · ·
j=1 e

P L

j=1

P L

=

h

2

2

2

2

e −k j v j + 2q i k j e −k j v j + 2 2! q i 2 k j 2 e −k j v j + · · ·
i
P L h −k 2
2
2
2
j + 2q k e −k j + 2 q 2 k 2 e −k j + · · ·
e
i
j
i
j
j=1
2!

i

j=1

P L
2
−k j 2
v j + 2q i j=1 k j e −k j v j + · · ·
j=1 e
P L
P L
2
−k j 2
+ 2q i j=1 k j e −k j + · · ·
j=1 e

P L

=

(5)

P i
2
−k j 2
v j + 2q i j=1 k j e −k j v j + · · ·
j=1 e
P i
P i
2
−k j 2
+ 2q i j=1 k j e −k j + · · ·
j=1 e

P i

y i =

Despite showing the complex form, the EA-series can be
efficiently implemented using the broadcast mechanism in
PyTorch. The PyTorch implementation is shown in figure 2.

(6)

The causal EA-series can be trained in parallel with linear
complexity. When it comes to inference, the causal EA-
series can be rewritten as recurrent neural networks:
�
�
2 2
2 t−1
constant = 1, 2, , . . . ,
∈ R t
(7)
2!
(t − 1)!

t-th order Taylor polynomial There are two considerations
when selecting a t-th order Taylor polynomial. Firstly, the
2
e −k j e 2q i k j in equation 3, which serves as similarity scores,
must be positive definite. This requires that the polynomial
approximation of e 2q i k j must be positive definite. Research
(Banerjee et al., 2020) has demonstrated that, when t is even,
the Taylor polynomial approximation of an exponential func-
tion is always positive definite. The second consideration
involves the errors between the exponential function and its
Taylor polynomial approximations. Figure 3 illustrates e x
alongside its second- and sixth-order Taylor polynomials.
Near the origin, the errors are minimal and decrease as addi-
tional terms are incorporated. Errors at points far from the
origin are not problematic, because intermediate variables

s 0 = 0 ∈ R D×t

(8)

z 0 = 0 ∈ R D×t

(9)

�
t−1

∈ R D×t

(10)

�
t−1

∈ R D×t

(11)

v i

(12)

−k i 2

(13)

K i = 1, k i , k i 2 , . . . , k i

Q i = 1, q i , q i 2 , . . . , q i

s i = s i−1 + K i e

−k i 2

z i = z i−1 + K i e

4

Element-wise Attention Is All You Need

num = sum [s i Q i constant] ∈ R D

(14)

D

(15)

den = sum [z i Q i constant] ∈ R

Table 1. EA-series compares with typical attention mechanisms in
terms of computational and memory complexity during training,
and inference complexity.

num
(16)
y i =
den
where squaring, multiplication and division operations are
performed element-wise; K i , Q i ∈ R D×t and constant ∈
R t can be efficiently generated using the broadcast mecha-
2
2
nism; vectors e −k i v i , e −k i ∈ R D and constant ∈ R t can
be element-wise multiplied with high-dimensional matrices
via the broadcast mechanism. The caches s i , z i ∈ R D×t
are updated at each step while maintaining constant dimen-
sions, ensuring that the inference cost remains independent
of sequence length.

C OMPUTATIONAL

I NFERENCE

SA
LA
AFT

O(L D)
O(LD 2 )
O(L 2 D)

O(L )
O(LD)
O(LD)

O(LD)
O(D 2 )
O(LD)

EA- SERIES

O(tLD)

O(tLD)

O(tD)

P L
T
φ(q i ) j=1 φ(k j T )v j
j=1 φ(q i )φ(k j )v j
=
P L
P L
T
φ(q i ) j=1 φ(k j T )
j=1 φ(q i )φ(k j )

P L

y i =

Table 1 compares the EA-series with typical attention mech-
anisms from various perspectives, including computational
and memory complexity during training, and inference com-
plexity. Generally, the sequence length L is much greater
than the feature dimension D, and D is significantly larger
than the highest order t in the Taylor polynomial. The EA-
series demonstrates reduced memory complexity and the
lowest computational and inference complexity. Detailed
comparisons with specific methods are provided below:

(18)

Two key comparisons can be made. (1) The LA loses the
”spikiness” when approximating the exponential function
with kernels, leading to performance degradation. In con-
trast, the EA-series avoids such limitations. (2) Due to the
large feature dimension D in LLMs, the O(D 2 ) inference
complexity of LA results in substantial inference cost. In
contrast, the EA-series achieves significantly lower infer-
ence cost of an O(tD) complexity.

AFT AFT (Zhai et al., 2021) defines an attention mechanism
as follows, where multiplication and division operations are
performed element-wise; w ∈ R L×L is learned positional
biases.
P L
k j +w ij
v j
j=1 e
y i = P L
(19)
k j +w ij
j=1 e

SA In SA, each token vector of dimension D is divided into
H heads, where each head is a sub-vector containing D/H
channels. The output at each head is computed as follows,
with the scaling factor omitted for simplicity:

P L

y i =

2

inference complexity with respect to the sequence length.

3.4. Relation to and Differences from Previous Methods

q i k j T
v j
j=1 e
P L
q i k j T
j=1 e

M EMORY

2

(17)

Both EA and AFT use element-wise operations. Compar-
ing equation 19 with equation 2, the key difference is that
AFT computes attention weights using the position-bias-
corrected k, while EA computes attention weights based on
the similarity between q and k.

Four key comparisons can be made. (1) The SA uses dot-
product operations to compute the similarity, while the EA
uses element-wise squared Euclidean distance. (2) The SA
generates a total of H head-level feature maps, while the EA
generates D channel-level feature maps, allowing for more
comprehensive interactions between tokens. (3) The expo-
nential function introduces “spikiness” which contributes
much to attention’s effectiveness, while the exponential
function incurs significant complexity. We use a Taylor
polynomial to approximate the exponential function, pre-
serving its effectiveness while reducing complexity. (4)
During inference, SA caches all previous keys and values,
causing its inference cost to scale with sequence length.
Conversely, the EA-series achieves constant inference com-
plexity with respect to the sequence length, enabling effi-
cient long-sequence inference.

RNNs Four key comparisons can be made. (1) Traditional
RNNs cannot be trained in parallel, resulting in low train-
ing efficiency. Linear RNNs enable parallel training by
removing nonlinear functions in traditional RNNs, while
the removal compromises their representational capacity.
In contrast, the EA-series achieves high training efficiency
while preserving representational capacity by approximat-
ing the nonlinear function with the Taylor polynomial. (2)
Unlike direct token interactions in attention mechanisms,
RNNs process tokens sequentially, compressing historical
information into hidden states. This sequential processing
in RNNs gradually diminishes prior information, limiting
the model’s ability to capture long-range dependencies. (3)
Although the autoregressive abilities of RNNs are compa-
rable to those of causal attention mechanisms, RNNs lack
the global interaction abilities in non-causal attention mech-

LA As shown in equation 18, Linear Attention (LA) ap-
proximates the exp(q i k j T ) in SA with kernels φ(q i ) · φ(k j T ),
thereby achieving linear training complexity and constant

5

Element-wise Attention Is All You Need

anisms. (4) Although the inference cost of attention mecha-
nisms is generally significantly higher than those of RNNs,
EA-series can be reformulated as recurrent neural networks
during inference, achieving an O(tD) inference cost, which
approaches the O(D) inference cost of RNNs.

Table 2. The characteristics of multivariate time series classifica-
tion datasets, including the number of time series, the length of
each time series and the number of labels.

Hedgehog Hedgehog (Zhang et al., 2024) approximates the
exponential function in SA using a Taylor polynomial as
follows:

# OF SERIES
L ENGTH OF SERIES
# OF LABELS

(q i k j T ) 2
+ ···
(20)
2
This approximation reduces the complexity from quadratic
to linear with respect to the sequence length. And the exper-
imental results show that the approximation preserves key
properties of the exponential function, such as ”spikiness”
and monotonicity.

JAP

SCP1

SCP2

UWG

12
29
9

6
896
2

7
1152
2

3
315
8

T

e q i k j = 1 + q i k j T +

Table 3. Multivariate time series classification results. Bolded val-
ues indicate the best results.

EA-2
EA-6
SA

Due to the dot-product operations in SA, approximating
exp(q i k j T ) introduces exponential complexity with respect
to the feature dimension D. Specifically, using a t-order
Taylor polynomial to approximate exp(q i k j T ) results in a
training complexity of O(LD t ). This implies that employ-
ing high-order Taylor polynomials significantly increases
complexity. In contrast, the EA-series, which relies on
element-wise operations, achieves a training complexity of
O(tLD), allowing to incorporate sufficient Taylor terms to
ensure the effectiveness while maintaining low complexity.

JAP

SCP1

SCP2

UWG

0.957
0.973
0.970

0.887
0.904
0.894

0.500
0.533
0.528

0.794
0.847
0.822

GitHub.

Non-causal form In non-causal attention mechanisms, each
token can attend to all tokens in the sequence. Consequently,
non-causal attention is well-suited for tasks involving under-
standing, summarization, and classification. We compare
the performance of the non-causal EA-2, EA-6 and SA on
multivariate time series classification (MTSC). In MTSC,
each sample consists of multiple interrelated time series,
with each series containing observations recorded at sam-
pling times. The objective is to predict the label of each
sample. Specifically, a sample S = (S 1 , . . . , S n ) ∈ R L×n
comprises n time series, each of length L. The model’s goal
is to predict the label associated with S. We choose four
real-world MTSC datasets from the UEA Time Series Clas-
sification Archive (Bagnall et al., 2018): JapaneseVowels,
SelfRegulationSCP1, SelfRegulationSCP2 and UWaveGes-
ture. Table 2 provides the characteristics of these datasets,
including the number of time series, the length of each time
series and the number of labels. Table 3 reports the models’
prediction accuracy on these datasets, where higher accu-
racy indicates better performance. The results show that
the EA-series underperforms with few Taylor terms. With
a sufficient number of terms, the EA-series demonstrates
strong performance, surpassing that of SA.

4. Experiment

Section 4.1 evaluates the performance of EA-2, EA-6, and
SA in both causal and non-causal forms, where ”2” and ”6”
indicate the highest order in the Taylor polynomial. Section
4.2 analyzes their training efficiency based on memory us-
age, the BS-L curves, and throughput. Section 4.3 compares
their inference cost, focusing on memory usage and latency.

4.1. Performance Comparisons

We compare the performance of EA-2, EA-6, and SA in both
non-causal and causal forms. The models are constructed
using standard Transformer blocks, where Post-Layer Nor-
malization (Post-LN) (Lei Ba et al., 2016) is used; absolute
positional embedding (Devlin et al., 2019), which is de-
signed based on the sampling times of the data, is used to
incorporate temporal information. To enable direct com-
parisons between EA-2, EA-6, and SA, we modify only
the attention mechanisms within the models while keeping
all other components unchanged. The implementation fol-
lows the Time Series Library repository (Wu et al., 2023),
adhering to its data processing procedures and the speci-
fied training, validation, and test splits. To ensure fairness,
all models are trained under identical conditions, and the
optimal model is selected based on performance on the val-
idation set. Full implementation details are provided on

Causal form In causal attention mechanisms, each token
attends only to preceding and current tokens. Consequently,
causal attention is well-suited for tasks involving genera-
tion and forecasting. We compare the performance of the
causal EA-2, EA-6 and SA on time series forecasting (TSF).
In TSF, the model’s objective is to predict the future se-
ries based on a given series. Specifically, for a time series
S = (s 1 , . . . , s L ) ∈ R L , the model aims to forecast the
′
future series S ′ = (s L+1 , . . . , s L+L ′ ) ∈ R L . We evaluate
the models using three real-world TSF datasets: ETTh2,
ETTm2, and Traffic. In the experiments, we set L = 6 and

6

Element-wise Attention Is All You Need

Table 4. Time series forecasting results. Bolded values indicate the best results

ETTH2

6

EA-2
EA-6
SA

ETTM2

12

6

TRAFFIC

12

6

12

MAE

RMSE

MAE

RMSE

MAE

RMSE

MAE

RMSE

MAE

RMSE

MAE

RMSE

1.43
1.23
1.24

2.01
1.79
1.79

2.14
1.90
1.92

2.90
2.67
2.71

0.44
0.36
0.36

0.63
0.53
0.54

0.73
0.64
0.64

1.08
0.98
0.99

0.12
0.09
0.10

0.15
0.13
0.13

0.18
0.16
0.16

0.28
0.25
0.27

(a)

(b)

(c)

Figure 4. Training cost of EA-2, EA-6, and SA. Specifically, (a) illustrates their memory usage, (b) presents their BS-L curves, and (c)
shows their throughput.

assess the models’ performance of L ′ = 6 and L ′ = 12
using the Mean Absolute Error (MAE) and Root Mean
Squared Error (RMSE) metrics, where lower metric values
indicate better performance. Table 4 presents the time series
forecasting results. The results shows that the EA-series
underperforms with few Taylor terms. As more terms are
incorporated, the EA series exhibits superior performance,
outperforming the SA.

size (BS) and sequence length (L). In figure 4(b), the solid
curves, referred to as the BS-L curves, depict the maximum
sequence lengths the models can handle on the GPU for var-
ious BS. Clearly, BS and L have an inverse relationship: as
the sequence length increases, the batch size that fits on the
GPU decreases. The dashed curves are inverse proportional
curves. The product of BS and L, representing the number
of tokens processed per step, remains constant along each
dashed curve.

4.2. Training Cost

Key observations from the figure are as follows. (1) The
EA-series can process more tokens per step than SA due to
the lower memory usage of EA-series, making EA-series
advantageous for processing large datasets. (2) The BS-L
curves of the EA-series closely align with the dashed curves,
whereas that of SA deviates downward from the dashed
curve as the sequence length increases. This implies that
the total number of tokens SA can process decreases as
sequence length increases, leading to reduced efficiency in
long-sequence modeling.

In this section, we compare the training cost of EA-2, EA-6,
and SA. All models use the BERT-base (Devlin et al., 2019)
configuration with 12 layers, a hidden dimension D = 768,
a head dimension of 64, and an intermediate dimension of
4D in the FFN. The models are implemented in PyTorch
without additional optimizations, and experiments are con-
ducted on an A800-80GB GPU.

Memory Figure 4(a) illustrates the memory usage of the
models at different sequence lengths with a batch size of 1.
The memory usage of the EA-series increases linearly with
the sequence length, due to its linear memory complexity
with respect to the sequence length. In contrast, the memory
usage of SA grows exponentially due to its quadratic mem-
ory complexity. Overall, the EA-series requires substantially
less memory than SA for long-sequence modeling.

Throughput Throughput refers to the amount of data a
model can process within a given time frame, typically
measured in tokens per second (tps). Figure 4(c) presents
the throughput at various points along the BS-L curves.
Key observations from the figure are as follows. (1) The
EA-series achieves significantly higher throughput than SA.
(2) The EA-series maintains high throughput, while SA’s
throughput decreases notably with longer sequences.

BS-L Curve Maximizing GPU memory utilization is im-
portant for model training. For a given model and GPU,
memory utilization is primarily influenced by the batch

7

Element-wise Attention Is All You Need

(a)

(b)

Figure 5. Inference cost of EA-2, EA-6, and SA. Specifically, (a) illustrates their memory usage, and (b) presents their latency.

4.3. Inference Cost

constant with respect to the sequence length, resulting in a
fixed generation time per token. In contrast, the cache size
of the SA grows with the sequence length, leading to pro-
gressively longer generation time for subsequent tokens. (2)
The latency of the EA-series is minimally affected by batch
size changes, whereas the latency of the SA is significantly
influenced. This is because the EA-series maintains a small
cache size even with large batch sizes, resulting in minimal
variation in computation time. In contrast, the SA has a
large cache size, and increasing the batch size significantly
increases computation time.

In this section, we compare the inference cost of EA-2, EA-
6, and SA in terms of memory usage and latency. All models
use the BERT-base configuration, and all experiments are
conducted on an A800-80GB GPU. During inference, SA
utilizes KV-caching to improve efficiency, resulting in an
O(LD) inference complexity; EA-series employs the recur-
rent representation described in section 3.3, achieving an
O(tD) inference complexity. Figure 5 illustrates the per-
formance of the models. From the figure, we observe that
EA-2 and EA-6 exhibit very similar performance, despite
EA-6 containing more terms than EA-2; EA-series achieves
significantly better inference efficiency than SA. Detailed
comparisons are presented below.

5. Conclusion

In this work, we propose an element-wise attention mecha-
nism as a replacement for SA. The mechanism substitutes
the dot-product operation with element-wise operation for
similarity computation and approximates the quadratic com-
plexity term using a Taylor polynomial. By doing so, it
simultaneously achieves SA-comparable performance and
incredible efficiency (a training complexity of O(tLD) and
an inference complexity of O(tD). The proposed model
offers a foundation for the next-generation architecture and
may have significant impact across various domains.

Memory Figure 5(a) illustrates the memory usage of the
models under varying batch sizes and sequence lengths. The
memory usage of SA increases linearly with both sequence
length and batch size. In contrast, the memory usage of EA-
series remains constant with respect to the sequence length,
because the size of the caches s i , z i ∈ R D×t is independent
of the sequence length; the memory usage of EA-series is
minimally affected by changes in batch size, because the
size of the caches remains negligible compared to the model
parameters, even for large batch sizes.

Latency Figure 5(b) illustrates the latency of the models
under varying batch sizes and sequence lengths. Key ob-
servations from the figure are as follows. (1) The latency
of the EA-series increases linearly with the number of to-
kens, while the latency of the SA increases exponentially.
This occurs because the cache size of the EA-series remains

8

Element-wise Attention Is All You Need

Impact Statement

the North American Chapter of the Association for Com-
putational Linguistics: Human Language Technologies,
Volume 1 (Long and Short Papers), pp. 4171–4186, Min-
neapolis, Minnesota, June 2019. Association for Compu-
tational Linguistics. doi: 10.18653/v1/N19-1423. URL
https://aclanthology.org/N19-1423/.

This paper presents work whose goal is to advance the field
of Machine Learning. There are many potential societal
consequences of our work, none which we feel must be
specifically highlighted here.

Dosovitskiy, A. An image is worth 16x16 words: Trans-
formers for image recognition at scale. arXiv preprint
arXiv:2010.11929, 2020.

References

Arora, S., Eyuboglu, S., Zhang, M., Timalsina, A., Alberti,
S., Zou, J., Rudra, A., and Re, C. Simple linear attention
language models balance the recall-throughput tradeoff.
In Salakhutdinov, R., Kolter, Z., Heller, K., Weller, A.,
Oliver, N., Scarlett, J., and Berkenkamp, F. (eds.), Pro-
ceedings of the 41st International Conference on Ma-
chine Learning, volume 235 of Proceedings of Machine
Learning Research, pp. 1763–1840. PMLR, 21–27 Jul
2024. URL https://proceedings.mlr.press/
v235/arora24a.html.

Fu, D. Y., Dao, T., Saab, K. K., Thomas, A. W., Rudra, A.,
and Re, C. Hungry hungry hippos: Towards language
modeling with state space models. In The Eleventh Inter-
national Conference on Learning Representations, 2023.

Gu, A. and Dao, T. Mamba: Linear-time sequence
modeling with selective state spaces. arXiv preprint
arXiv:2312.00752, 2023.

Gu, A., Goel, K., and Ré, C. Efficiently modeling long
sequences with structured state spaces. arXiv preprint
arXiv:2111.00396, 2021.

Bagnall, A., Dau, H. A., Lines, J., Flynn, M., Large, J.,
Bostrom, A., Southam, P., and Keogh, E. The uea mul-
tivariate time series classification archive, 2018. arXiv
preprint arXiv:1811.00075, 2018.

Hochreiter, S. Long short-term memory. Neural Computa-
tion MIT-Press, 1997.

Banerjee, K., Gupta, R. R., Vyas, K., Mishra, B., et al.
Exploring alternatives to softmax function. arXiv preprint
arXiv:2011.11538, 2020.

Katharopoulos, A., Vyas, A., Pappas, N., and Fleuret, F.
Transformers are rnns: Fast autoregressive transformers
with linear attention. In International conference on ma-
chine learning, pp. 5156–5165. PMLR, 2020.

Bradbury, J., Merity, S., Xiong, C., and Socher, R. Quasi-
recurrent neural networks. In International Conference
on Learning Representations, 2017.

Lei Ba, J., Kiros, J. R., and Hinton, G. E. Layer normaliza-
tion. ArXiv e-prints, pp. arXiv–1607, 2016.

Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J. D.,
Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G.,
Askell, A., et al. Language models are few-shot learners.
Advances in neural information processing systems, 33:
1877–1901, 2020.

Orvieto, A., Smith, S. L., Gu, A., Fernando, A., Gulcehre,
C., Pascanu, R., and De, S. Resurrecting recurrent neu-
ral networks for long sequences. In Proceedings of
the 40th International Conference on Machine Learning,
ICML’23. JMLR.org, 2023.

Chung, J., Gulcehre, C., Cho, K., and Bengio, Y. Empirical
evaluation of gated recurrent neural networks on sequence
modeling. arXiv preprint arXiv:1412.3555, 2014.

Parnichkun, R. N., Massaroli, S., Moro, A., Smith, J. T.,
Hasani, R., Lechner, M., An, Q., Ré, C., Asama, H.,
Ermon, S., et al. State-free inference of state-space
models: The transfer function approach. arXiv preprint
arXiv:2405.06147, 2024.

Dai, Z., Yang, Z., Yang, Y., Carbonell, J., Le, Q., and
Salakhutdinov, R. Transformer-XL: Attentive language
models beyond a fixed-length context. In Korhonen,
A., Traum, D., and Màrquez, L. (eds.), Proceedings
of the 57th Annual Meeting of the Association for
Computational Linguistics, pp. 2978–2988, Florence,
Italy, July 2019. Association for Computational Lin-
guistics. doi: 10.18653/v1/P19-1285. URL https:
//aclanthology.org/P19-1285/.

Peng, B., Alcaide, E., Anthony, Q., Albalak, A., Arcadinho,
S., Biderman, S., Cao, H., Cheng, X., Chung, M., Der-
czynski, L., Du, X., Grella, M., Gv, K., He, X., Hou,
H., Kazienko, P., Kocon, J., Kong, J., Koptyra, B., Lau,
H., Lin, J., Mantri, K. S. I., Mom, F., Saito, A., Song,
G., Tang, X., Wind, J., Woźniak, S., Zhang, Z., Zhou,
Q., Zhu, J., and Zhu, R.-J. RWKV: Reinventing RNNs
for the transformer era. In Bouamor, H., Pino, J., and
Bali, K. (eds.), Findings of the Association for Computa-
tional Linguistics: EMNLP 2023, pp. 14048–14077, Sin-
gapore, December 2023. Association for Computational

Devlin, J., Chang, M.-W., Lee, K., and Toutanova, K. BERT:
Pre-training of deep bidirectional transformers for lan-
guage understanding. In Burstein, J., Doran, C., and
Solorio, T. (eds.), Proceedings of the 2019 Conference of

9

Element-wise Attention Is All You Need

Linguistics. doi: 10.18653/v1/2023.findings-emnlp.
936. URL https://aclanthology.org/2023.
findings-emnlp.936/.

Poli, M., Massaroli, S., Nguyen, E. Q., Fu, D. Y., Dao, T.,
Baccus, S. A., Bengio, Y., Ermon, S., and Ré, C. Hyena
hierarchy: Towards larger convolutional language mod-
els. In International Conference on Machine Learning,
2023. URL https://api.semanticscholar.
org/CorpusID:257050308.

Pope, R., Douglas, S., Chowdhery, A., Devlin, J., Bradbury,
J., Heek, J., Xiao, K., Agrawal, S., and Dean, J. Efficiently
scaling transformer inference. Proceedings of Machine
Learning and Systems, 5:606–624, 2023.

Sun, Y., Dong, L., Huang, S., Ma, S., Xia, Y., Xue, J.,
Wang, J., and Wei, F. Retentive network: A successor to
transformer for large language models. arXiv preprint
arXiv:2307.08621, 2023.

Vaswani, A. Attention is all you need. Advances in Neural
Information Processing Systems, 2017.

Wu, H., Hu, T., Liu, Y., Zhou, H., Wang, J., and Long,
M. Timesnet: Temporal 2d-variation modeling for gen-
eral time series analysis. In The Eleventh International
Conference on Learning Representations, 2023.

Yang, S., Wang, B., Zhang, Y., Shen, Y., and Kim, Y. Par-
allelizing linear transformers with the delta rule over se-
quence length. arXiv preprint arXiv:2406.06484, 2024.

Yang, S., Wang, B., Shen, Y., Panda, R., and Kim, Y. Gated
linear attention transformers with hardware-efficient train-
ing. In Proceedings of the 41st International Conference
on Machine Learning, ICML’24. JMLR.org, 2025.

Zhai, S., Talbott, W., Srivastava, N., Huang, C., Goh, H.,
Zhang, R., and Susskind, J. An attention free transformer.
arXiv preprint arXiv:2105.14103, 2021.

Zhang, M., Bhatia, K., Kumbong, H., and Re, C. The hedge-
hog & the porcupine: Expressive linear attentions with
softmax mimicry. In The Twelfth International Confer-
ence on Learning Representations, 2024.

10
