# arXiv:2212.14776v3 [cs.LG] 14 May 2023

Proceedings of Machine Learning Research 189, 2022 ACML 2022

## On the Interpretability of Attention Networks

Lakshmi Narayan Pandey∗ lnpandey.iitm@gmail.com Department of CSE, IIT Madras, Chennai, India.

Rahul Vashisht∗ rahul@cse.iitm.ac.in Department of CSE, IIT Madras, Chennai, India.

Harish G. Ramaswamy hariguru@cse.iitm.ac.in Department of CSE, IIT Madras, Chennai, India.

Editors: Emtiyaz Khan and Mehmet G¨nen

### Abstract

Attention mechanisms form a core component of several successful deep learning architectures, and are based on one key idea: “The output depends only on a small (but unknown) segment of the input.” In several practical applications like image captioning and language translation, this is mostly true. In trained models with an attention mechanism, the outputs of an intermediate module that encodes the segment of input responsible for the output is often used as a way to peek into the ‘reasoning’ of the network. We make such a notion more precise for a variant of the classiﬁcation problem that we term selective dependence classiﬁcation (SDC) when used with attention model architectures. Under such a setting, we demonstrate various error modes where an attention model can be accurate but fail to be interpretable, and show that such models do occur as a result of training. We illustrate various situations that can accentuate and mitigate this behaviour. Finally, we use our objective deﬁnition of interpretability for SDC tasks to evaluate a few attention model learning algorithms designed to encourage sparsity and demonstrate that these algorithms help improve interpretability.

Keywords: Interpretability; Attention models; Deep Learning

## 1. Introduction

Attention mechanisms Devlin et al. (2019); Seo et al. (2017); Vaswani et al. (2017); Xu et al. (2015) have had a phenomenal success in deep learning, and are used in almost every state of the art model for several tasks. In particular, machine translation, handwriting synthesis, image to text generation, audio classiﬁcation, text summarization and audio synthesis tasks have shown state of the art performances using attention mechanisms Bahdanau et al. (2015); Chorowski et al. (2014); Graves (2013); Xu et al. (2015).

The intuitive idea of attention is very simple and appealing and hence easily extensible: “The output depends only on a small (but unknown) segment of the input”. There have been several works diving deep into attention models proposing variants and analysing performance. A particularly appealing (but debatable) property of attention models is that the part of the network that ‘focuses’ on a segment of the input is often easily interpretable

∗ The ﬁrst two authors contributed equally to this work.

© 2022 L.N. Pandey, R. Vashisht & H.G. Ramaswamy.

in the case of both correct and wrong predictions Xu et al. (2015); Wang et al. (2016); Jain and Wallace (2019); Wiegreﬀe and Pinter (2019).

While there have been several subjective studies/statements on how attention is interpretable Jain and Wallace (2019); Wiegreﬀe and Pinter (2019), to the best of our knowledge there has been no quantitative study demonstrating the interpretability of attention. In this paper, we take a step towards deﬁning a framework for such a quantitative study.

- 1.1. Contributions The contributions of this paper are listed below.

- 1. We deﬁne crude but quantiﬁable measures of interpretability on a standard image captioning task and show that standard well known attention models are indeed more interpretable than a random network.
- 2. We deﬁne and introduce a new type of machine learning problem/task, which we call the selective dependence classiﬁcation (SDC) problem. It captures the essence of problems where attention mechanisms are motivated as a reasonable solution.

## 3. We deﬁne a simpliﬁed attention mechanism called the Focus-Classify Attention Model (FCAM) that is apt for SDC problems. Using FCAM for SDC tasks allows for a natural and objective notion of interpretability.
## 4. We describe and illustrate various modes of operation of an FCAM on SDC tasks,

and example conditions under which the attention model trains well, generalises well, but has poor interpretability.
- 5. We experimentally analyse some variants of attention models that are designed to improve performance and interpretability via sparsity.


- 1.2. Related Works

Jain and Wallace (2019) and Wiegreﬀe and Pinter (2019) study the relationship between the attention vector α and real world explanations.

There have been links made between multiple instance learning (MIL) Maron and Lozano-P´erez (1998); Sabato and Tishby (2012) and attention models Ilse et al. (2018). Attention models are shown to be a good tool to solve MIL problems, but MIL problems do not capture the essence of attention models used in practical architectures.

Latent variable alignment Deng et al. (2018), is standard problem used in the analysis of attention models, and is used as the theoretical basis for deriving the various loss functions used in attention models via approximations of maximum likelihood. The SDC task deﬁned in this paper can be viewed as a special case of latent variable alignment with a few extra assumptions that make the measurement of interpretability easier.

- 1.3. Interpretability and Attention models


In numerous NLP tasks and other domains, neural attention has emerged as a critical component of many state-of-the-art results. One primary reason for such results is often

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/fd0a6d48e638e32a6aef3ea5261120fbeb6b53818fc262f40b22641412966457.png)

> **Image description (AI-generated):** The figure shows a photograph of a street scene with a red rectangle highlighting a dog lying on the ground. The photograph has a grid overlay with vertical and horizontal lines, and the dog is positioned near the center of the image.

|dog| | | | | | | | | | |
|---|---|---|---|---|---|---|---|---|---|---|
| |![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/4af3224018bc3ec034ac00594fcdcc81b455d1167d565f3c3e045ba3276ca2f2.png)| | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |


0

25

50

75

100

125

150

175

200

0 25 50 75 100 125 150 175 200

|dog| | | | | | | | | | |
|---|---|---|---|---|---|---|---|---|---|---|
| | |![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/1d8b90e4958e98e1015b8e81f553ec6d9cd0394c06cebcc0e1999e6445574e13.png)| | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |


0

25

50

75

100

125

150

175

200

0 25 50 75 100 125 150 175 200

|dog| | | | | | | | | | |
|---|---|---|---|---|---|---|---|---|---|---|
| |![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/86211902ae634ad45a33db8426baff483e34bee9abe7cec905d2c11028d9ee25.png)| | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |


0

25

50

75

100

125

150

175

200

0 25 50 75 100 125 150 175 200

- Figure 1: Attention Analysis showing (a) Original image and bounding box for the ‘dog’ object, (b) Heatmap overlay visualisation of attention vector α when the word ‘dog’ is output (c) Heatmap overlay of a random sparse attention vector α (d) Heatmap overlay of a sparse version of the model output α.


attributed to the ability of these models to attend to a speciﬁc part of the input for the downstream task. To this part, we raise the following questions

- 1. How can we compare the performance of attention models on a particular task?
- 2. How can we quantitatively measure the interpretability of attention models?


The main character in the play of the attention mechanism is the attention vector. Intuitively, the attention vector speciﬁes which part of the input is responsible for the downstream task. In this paper we analyse the attention vector by comparing it with the ‘ideal’ selection that chooses only the relevant input segment.

## 2. Interpretability in Image Captioning: A Case Study

Let us consider the image captioning task based on the sequence-to-sequence encoder decoder with the attention model in Xu et al. (2015). A convolutional neural network (CNN) is used to extract feature vectors, referred to as annotation vectors, ai ∈ Rd, where i ∈ [m] represents a segment/patch of the image. A decoder that outputs one word at a time then selectively focuses on certain patches of the image by selecting a subset of annotation vectors. The size of extracted feature vector is 14 × 14 × 512, which corresponds to m = 196 annotation vectors, each of which is a d = 512 dimensional representation of a patch of an image. For each 1 ≤ i ≤ 196, the attention mechanism generates a positive weight αi, which can be interpreted as the probability that location i is the right place to focus to generate the current word. Thus each generated word in the caption, has a 196 dimensional ‘attention vector’ α ∈ R196+ , whose values represent the part of the image the model is currently focused on.

We use the following method to measure the ‘interpretability’ of the model trained on the COCO dataset Lin et al. (2015). The image captioning model is trained only using the image and captions, but the COCO dataset also has additional metadata in the form of 80 ‘objects’ and bounding box information for every occurrence of these objects in the images. This additional information can be used for quantifying interpretability of the trained model

Table 1: Quantiﬁed Attention on Validation Data

|Attention Weight<br><br>|full|random 20<br><br>|top 20|
|---|---|---|---|
|Average Attention<br><br>|0.539<br><br>|0.24<br><br>|0.429|


in an objective way. All the 80 objects are manually associated with a few words that are commonly used to refer to them (e.g. we associated the people class with the words man, woman, guy, boy, girl, people. Tables 2, 3 and 4 in the appendix gives words associated with diﬀerent objects). Each image has typically 2 to 3 objects, and the bounding box of these objects are encoded by a 224∗224 = 50176-dimensional {0,1} vector v. The attention vector α ∈ [0,1]196 when the captioning model predicts any of the words associated with any of the objects in the image is also noted. Ideally, (an up-sampled version of) the vector α should align with the vector v associated with the bounding box of the corresponding object for good interpretability (refer appendix section C.1 for an example). The cosine of the angle between α (upsampled) and v, averaged over all occurrences of ‘object words’ output by the model on the validation set was observed to be 0.54. For comparison, the average cosine of the vector v with a random vector α that set 20 of the 196 co-ordinates at random to 1 and the rest to 0 was observed to be 0.24. The average cosine of the vector v with a vector α that sets the top 20 co-ordinates of the α vector to 1 and the rest to

- 0 was observed to be 0.43. These numbers in Table 1 support the idea that the attention vector α aligns signiﬁcantly with the ground truth location of the relevant object, despite the training data for the model containing no location cues like bounding boxes. See Figure
- 1 for an illustrated example.


## 3. Selective Dependence Classiﬁcation and Focus-Classify Attention Models

In the example analysis in Section 2, there are several issues that make measuring the ‘interpretability’ or ‘goodness’ of the attention model ill-deﬁned. To this end, we consider a new task motivated by the basic philosophy of attention.

### 3.1. Selective Dependence Classiﬁcation (SDC)

A selective dependence classiﬁcation (SDC) problem is a k-class classiﬁcation problem with a special structure on the true labelling function. The instance x ∈ Rd×m, contains m parts or segments, each of which is represented by a vector in Rd. The instance x is called a mosaic instance/image to capture the idea that it is made of many parts. One out of these m segments is called a ‘foreground’ segment, and the rest are called ‘background’ segments. A labelling function L : Rd×m → [k] labels each mosaic instance into one of k-classes. However, the output of this labelling function only uses the ‘foreground’ segment of the input.

More formally,

L([x1,x2,...,xm]) = g∗(xi∗)

where i∗ is the index of the foreground segment, and g∗ : Rd → [k] is a function that gives the true label and takes the foreground segment as input. The training data for the task is simply the collection of pairs x,y without the knowledge of foreground segment index i∗.

The labelling function has a speciﬁc structure that uses only a portion of the input for labelling any given instance. This toy problem is analogous to an image classiﬁcation problem where each image is labeled only based on a small object occupying only a fraction of the pixels. The key diﬃculty in this problem is that the identity of the foreground segment is not known in the training data. In principle, this extra structure can be ignored and SDC can be viewed simply as a multiclass classiﬁcation problem over an input domain of dimension dm, but this is clearly ineﬃcient and we observed that any model that tries to treat this as a direct classiﬁcation problem has a good training performance but perform close to random on the test set (possibly because the inherent invariance of the class label when the segments of a mosaic instance are permuted is hard to learn without encoding explicitly).

For concreteness, and to make the problem well-deﬁned, the segments of any given mosaic instance are assumed to be independently distributed, conditioned on whether the segment is foreground or background.

We let distributions D1,D2,...,Dk over Rd denote the class-conditional distribution of the foreground segments for class label y = 1,...,k, and let D0 denote the class-conditional distribution of the background segments. The generative model of a mosaic instance-label pair (X,Y ) is described as follows. Some additional details and an illustration of the SDC problem is given in the appendix.

Algorithm 1 Generative Model for an Instance-Label Pair in the Selective Dependence Classiﬁcation Problem

Input: Number of segments m, Base Distributions D1,...,Dk and D0. i∗ = Random({1,2,...,m}) y = Random({1,2,...,k}) For i = 1 to m, i = i∗ :

xi = Independent-Draw(D0) xi∗ = Independent-Draw(Dy) Return ([x1,x2,...,xm],y)

The SDC task is cartoon-like in nature and it is unrealistic to expect real data (e.g. image patches) to satisfy assumptions such as full label dependence on a single foreground part/segment or independence of background parts/segments. However, we argue that the SDC task is the right tool to study the various moving parts of the attention mechanism. The SDC task can enable the understanding of crucial aspects such as optimisation, generalisation and interpretability of attention models on real world data.

### 3.2. Focus-Classify Attention Models (FCAM)

The SDC problem is a prime candidate for the application of the attention mechanism. The Focus-Classify Attention Model (FCAM) is an extremely simple attention model deﬁned as follows. A ‘focus network’ scores all the segments on its chance for being a foreground

segment. Ideally, only one of the segments would score high in such a model. A linear combination of the segments, weighted based on the focus network’s score is then fed to a ‘classiﬁcation network’, which just attempts to classify a single d-dimensional feature vector into one of k-possible classes. One can easily see that, such a model is much simpler than a direct model that takes a full mosaic data as input, and outputs one of the classes.

More concretely, a FCAM, consists of two functions f and g, where f : Rd→R is the focus model and g : Rd→Rk is the classiﬁcation model. The focus model f and the classiﬁcation model g are from a family of functions F and G. In practice, F and G correspond to neural architectures. The output of the focus model forms a natural intermediate output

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

where the segments X1,...Xm−1 are drawn i.i.d. from D0, Xm is drawn from DY with Y being drawn from the prior label distribution. FT[f] can be estimated when the side information of the foreground index is available for a held-out data set. FT[f] is an objective measure of interpretability free of subjective biases. However it is limited in scope and applies only to SDC tasks learnt using FCAM.

A FCAM with high FT gives conﬁdence to the end-user in using α(x) as an explanation for the decision made by the model, and also indicate that the ﬁnal model decision is truly made based on the relevant foreground component. Other measures of interpretability, including those based on the gradient (such as sensitivity, GradCAM Selvaraju et al. (2017) etc. ) are based on local heuristics and do not have this guarantee.

In the rest of the paper we will restrict our attention to SDC problems learnt using a FCAM model unless mentioned otherwise.

## 4. Accuracy Does Not Imply Interpretability

The FCAM is trained only for maximizing accuracy (the SDC training data does not even contain the foreground segment index i∗) and hence we can only reasonably expect a welltrained FCAM to be accurate. In practice, however, trained attention models are also

| |fg_1<br><br>fg_2<br><br>fg_3<br><br><br>bg| | |
|---|---|---|---|
| | | | |
| | | | |
| | | | |


4

|![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/26c32d924bc48132d8fe10bdcd26bce3fd04dfbf06019f1e17a8b584342d74ae.png)| |
|---|---|
| | |
| | |
| | |


0.0

4.7

0

X2

9.4

6

0 4 8 X1

| | | | | | |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |


4

2

0

X2

2

4

6

0 2 4 6 8 X1

- Figure 2: First Error mode illustrations. (a) Trained focus model f overlaid as a heat map


over a scatter plot of points from the base distributions D0,D1,D2 and D3. (b) Decision boundaries of the trained classiﬁcation model g overlaid with a scatter plot of the attended input x with the focus model f illustrated in part (a).

assumed to be interpretable, and the output of the focus module (or an equivalent object) is often used as an ‘explanation’ for the class output.

In this section, we ask a natural question “Do accurate FCAMs focus correctly?”. We show three distinct modes (which we call error modes) in which accurate FCAMs fail to do so. All the examples in this section are constructed using synthetic examples of D0,D1,...,Dk with base dimension d = 2 for easy visualization of the failure modes.

### 4.1. First Error Mode

Figure 2(a) shows an example of scatter plot samples from base distributions D0,D1,D2 and D3 with base dimension d = 2 and number of foreground classes k = 3. Mosaic instances are created using Algorithm 1 as discussed in section 3.1. Consider a focus network in FCAM given by f(x1,x2) = x1 + x2. This focus network gives the foreground segment a higher score than a background segment when the class label is y = 1 or y = 3 (corresponding to the blue and green points scoring higher than the red points in the focus model f). However, when y = 2, the background segment is likely to get a higher score (corresponding to the observation that several orange points score lower than some red points in the focus model f). This results in the distribution of attended input mj=1 αj(x)xj to be similar to D1 or D3 when y = 1,3, but when y = 2 the attended input distribution is skewed signiﬁcantly. The focus network eﬀectively mistakes one of the foreground classes as the background, but there still exists a simple linear multi-class classiﬁer which can classify the attended input with full accuracy. (See Figure 2(b)). This FCAM model would thus have 100% accuracy but only about 67% interpretability or FT (discussed in section 3.2).

The focus model f and classiﬁcation model g illustrated in Figures 2(a) and 2(b) are obtained by training an FCAM corresponding to linear models for F and G on an SDC task with 200 mosaic training points, each having m = 9 segments. This shows that, while there clearly exist linear functions f,g, that achieve 100% FT and 100% accuracy, SGD

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/37d420855695197d33ae4ec8ff9506220b7076743a23e6b138b3d8c0bad9044a.png)

> **Image description (AI-generated):** The figure is a scatter plot with a color gradient background. The X-axis is labeled as X1 and the Y-axis is labeled as X2. The scatter plot contains four distinct groups of data points, each represented by a different color and symbol. The color gradient on the background ranges from purple to yellow, with values ranging from -15.3 to -10.2.

X2

| | | | |
|---|---|---|---|
| | | | |
| | | | |
| | | | |
| | | | |


4

0

8

4 0 8

X1

- Figure 3: Second Error mode illustration. (a) Trained focus model f overlaid on scatter plot of the base distributions. (b) Decision boundary of the trained classiﬁcation model g overlaid on a scatter plot of the attended data x.


optimisation does not guarantee that this solution is reached. Using the trained f as an insight into why a mosaic instance x is labelled as a certain class by the trained FCAM using α(x) is thus not always helpful. (e.g. it might say the reason an image is classiﬁed as dog is because of a patch of blue sky.)

### 4.2. Second Error Mode

With simple hypotheses class F and G for the focus and classiﬁcation network, it is possible there exists no good focus model or classiﬁcation model individually, but an accurate FCAM model can be achieved by a ‘wrong’ f and ‘wrong’ g, thus eﬀectively the two wrongs righting each other.

Figure 3 illustrates such an example (with d = 2 and k = 3) where both F and G are linear models. It can be clearly seen that there exists no linear separator separating the background from the foreground. However the focus model f and classiﬁcation model g illustrated in Figure 3 constitute an accurate attention model.

The FCAM illustrated in the Figure 3(a,b) (got by training on 200 mosaic training points with m = 9 segments) achieves 100% accuracy but only about 67% FT. The reason however is diﬀerent from that of the ﬁrst error mode: a focus net with 100% FT simply cannot be represented using a linear architecture F.

### 4.3. Third Error Mode

One other potential error mode that can result in an accurate but non-interpretable attention model is when the classiﬁcation network is powerful enough to classify the attended input x = mj=1 αj(x)xj even when the focus model is close to its initial parameter, where it is eﬀectively a constant, resulting in αj(x) = m1 for all j and x. In Figure 4(a), we give such an example, with d = 2,k = 6. There clearly exists a good focus and classiﬁcation network, even if F and G are linear models. But there is no strict necessity for the focus model to be particularly good, as even with a focus function f that is identically zero (which results

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/73224029ba7861339d3fa0340395c522fb593759c0b80c41bc2997fed606f535.png)

> **Image description (AI-generated):** The figure is a scatter plot with a color gradient background. The x-axis is labeled as "x1" and the y-axis as "x2". There are six data points labeled as fg\_1, fg\_2, fg\_3, fg\_4, fg\_5, and bg. The color gradient on the right side of the plot ranges from -18.24 to -14.80.

X2

| | | | |
|---|---|---|---|
| | | | |
| | | | |
| | | | |
| | | | |


8

4

2

1.4 1.8 2.2 X1

- Figure 4: Third Error mode illustration. (a) Trained focus model f overlaid on a scatter plot of the base distributions. (b) Decision boundary of the trained classiﬁcation model g with scatter plot of the attended data x.


in αj(x) = 1/m for all x,j), the resulting attended/aggregated input can be separated by a classiﬁcation network g.

Figure 4(a,b) illustrate the trained focus (with scatter plot samples from the base data) and classiﬁcation net (with a scatter plot of the attended data using the trained focus net), on a simulated SDC task with 200 mosaic training points, each having 9 segments. The FCAM used a linear model for F and a 2-layer ReLU network for G. The FCAM model as a whole is accurate, but the trained focus model chooses to focus on a background segment over foreground segment when the class label is y = 1,2,3 (corresponding to blue, orange and green points in Figure 4(a)). This happens even though there exists a simple good focus model (e.g f(x1,x2) = −x1), because the classiﬁcation model g learns to distinguish the attended input x based on the class label y, even before a good focus model is learnt.

The optimisation/training dynamics of the three illustrations for the error modes are given in Figure 5(a,b,c). In all three cases the FCAM eventually converges to a model with 100% accuracy and about 70% FT. The convergence under the ﬁrst error mode was observed to be much slower than the other two modes. We believe these three modes (or a combination of these) to be the main error modes that cause an accurate attention model to still be non-interpretable. Investigating other modes under which this can happen is a direction of future work.

## 5. Architectures And Loss functions for Interpretability

We have seen various error modes where an FCAM model is accurate, but not interpretable. This brings us to a practical question of ‘what changes to the architecture/model/objective can be made to improve the interpretability without sacriﬁcing the accuracy of the model?’. As the identity of the foreground segment is not known in the training data, any such modiﬁcation will have to be based on other signals.

One common approach studied in attention mechanisms, usually with a view towards increasing accuracy Zhang et al. (2019), is to enforce sparsity constraints on the attention

100

100

100

FTPT FFPT

FTPF FFPF

data percentage

data percentage

###### data percentage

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

- Figure 5: Training dynamics illustrating the fraction of mosaic instance that are being focussed correctly/wrongly and classiﬁed correctly/wrongly. (FTPT stands for Focus True Predicted True, FFPT stands for Focus False Predicted True, FTPF stands for Focus True Predicted False, FFPF stands for Focus False Predicted False) (a) First Error mode, (b) Second Error mode, (c) Third Error mode


vector α. This seems like an intuitive choice, as forcing the network to always choose only one (or a few) out of the m segments could force the focus model to give maximum score to the foreground segment. Indeed, in our preliminary experiments we discovered the following. The attention vector α(x) is non-sparse in most situations where the focus model is incorrect, but the FCAM model as a whole is accurate.

We test the impact of the following modiﬁcation to the loss function, where we add an entropy regulariser λEnt(α(x)) term to the standard cross-entropy loss. The entropy function Ent(α(x)) has the least value when the attention vector is sparse. The hyperparameter λ is chosen to balance the sparsity regulariser and the cross entropy loss function.

Another approach that can be followed to introduce sparsity in the attention vector α is to use activation functions other than softmax which results in sparse probability distribution such as sparsemax Duchi et al. (2008); Martins and Astudillo (2016); Laha et al. (2018), spherical softmax Ollivier (2013); Vincent et al. (2015); de Br´ebisson and Vincent (2016); Laha et al. (2018).

Sparsemax function gives the Euclidean projection of input vector z on to the probability simplex, thus resulting in sparse posterior distribution. Sparsemax is deﬁned as ρ(z) = argminp∈∆k ||p − z||2 where ∆k is the probability simplex.

Spherical softmax is a spherical alternative to softmax activation and also produces sparse probability distribution when most of its components zi are close to zero. Spherical softmax is deﬁned as ρi(z) =

zi2 m i=1 zi2

.

We also consider the hard attention mechanism Mnih et al. (2014); Xu et al. (2015), which chooses a single patch j at random with probability αj(x) instead of an additive combination. In training, this corresponds to weighting the log loss of g on (xj,y) by αj(x). In the prediction phase, the patch j∗ = argmaxj αj(x) is fed to the classiﬁcation network g. Training the classiﬁcation network is about a factor m costlier with hard attention than soft attention, as each mosaic data point (X,y) corresponds to m data points (x1,y),...,(xm,y).

Algorithm averaging attention accuracy FT NNZ(α) Dist(α) Ent(α) layer mechanism

SM-0 zeroth Softmax (SM) 95.04 79.77 4.2315 0.2594 1.0272 ER-0 zeroth Entropy reg. 94.76 79.97 3.4927 0.2113 0.8111 SpMax-0 zeroth Sparsemax 95.8 91.43 1.91 0.181 0.4866 SSM-0 zeroth Spherical SM 95.17 91.07 2.613 0.2539 1.064 HA-0 zeroth Hard attention 92.13 87.63 1.311 0.0259 0.070

SM-6 sixth Softmax (SM) 95.12 86.21 4.7424 0.2776 1.1298 ER-6 sixth Entropy reg. 95.39 83.64 3.6073 0.2175 0.8466 SpMax-6 sixth Sparsemax 94.23 85.54 2.46 0.2466 0.7146 SSM-6 sixth Spherical SM 95.07 91.34 4.7521 0.3005 1.2693 HA-6 sixth Hard attention 74.45 86.5 1.5031 0.0378 0.1150

Table 2: Performance on CIFAR-SDC Dataset: Standard FCAM and variants.

Another architectural eﬀect that we study has to do with the layers at which the input

is averaged. In practical attention models, the input fed to the classiﬁcation model is m i=1 αi(x)φ(xi), where φ is the feature mapping corresponding to the last layer (or the last convolutional layer Xu et al. (2015)) of the focus network. In our analysis till now, we had just set φ(x) = x (or the zeroth layer output) for simplicity, but most of the analysis can be extended to the version where φ(x) is the output of a hidden layer in the focus network.

## 6. Experiments

We performed experiments on one synthetic SDC dataset and one semi-synthetic dataset based on CIFAR-10. The details of the synthetic data experiment can be found in the appendix.

### 6.1. CIFAR-SDC Dataset and Architecture Used

The CIFAR-SDC is a semi-synthetic dataset derived from CIFAR10 Krizhevsky and Hinton (2009), with each segment being an image with d = 3072, and number of foreground classes k = 3. The foreground segments are drawn from the ﬁrst three classes (car, plane and bird ) and the background segments are drawn from the other seven classes. The number of segments per mosaic instance is set as m = 9. We sample 40000 such mosaic instances using Algorithm 1 discussed in section 3.1, and set aside 10000 points for testing.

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

- Figure 6: Fraction of test data for which the focus score αj∗ for the true foreground index j∗ is above a threshold, plotted as function of the threshold for the algorithms mentioned in Table 2


### 6.2. Experimental Results

The results of the standard FCAM and the variants encouraging sparsity on the two SDC problems are given in Table 2 and Table 1 (refer Appendix). The results in Table 2 are averaged over 3 runs. Figure 6 shows the fraction of instances for which the attention vector α scores the true foreground index above a threshold. We also report the average sparsity of the α vector for each of the methods using following metrics.

- 1. NNZ(α) = m1 mj=1 1(αj > 0.01)

- 2. Dist(α) = minj∈[m] α − ej 2 where ej ∈ [0,1]m is the jth co-ordinate vector.
- 3. Ent(α) = mj=1 −αj log(αj)


In the CIFAR-SDC dataset results in Table 2 we observe that all the algorithms achieve high test accuracy (of about 95%) and even the vanilla FCAM model with softmax achieves fairly high FT (of about 80%). FCAM with other variants designed to increase sparsity, do have an eﬀect in terms of lower NNZ and entropy values, but the eﬀect in terms of the FT numbers is varied. The sparsemax and spherical softmax activation functions show a more than 10% improvement in FT while the entropy regularisation methods do not register any improvement.

Some of the attention mechanism variants studied, e.g. the sparsemax Martins and Astudillo (2016), have been shown to increase performance over the vanilla attention mechanism on large data sets. This improvement has been attributed to increased interpretability,

i.e. the focus network gives higher score to the ‘true’ foreground segment. Our experiments demonstrate that the sparsemax and spherical softmax activation functions can improve interpretability even in situations where the accuracy improvement is not signiﬁcant.

One noticeable (if small) improvement in the interpretability (FT) numbers in Table

- 2 is achieved by using the last hidden layer of the focus network instead of the input in the attended data point x – especially for the vanilla softmax and entropy regularisation methods. This eﬀect is more pronounced in the low-dimensional synthetic dataset (See Table 1 in the Appendix). We hypothesize that in datasets where the patches corresponding to background and foreground are similar, there is a signiﬁcant advantage to aggregating the ﬁnal layer of the focus network over aggregating the input directly.


The hard attention paradigm would seem to have a natural advantage in terms of interpretability as the input fed to the classiﬁcation network is always one of the patches. However, the improvement of the FT values in Table 2 for hard attention comes at a cost of lower accuracy. The hard attention algorithm performs much worse in the synthetic dataset results (Table 1 in appendix) and hence is not a good candidate for most practical applications. In addition, the training of hard attention models is signiﬁcantly more complex computationally.

More details about the experiments are discussed in the appendix.

## 7. Conclusion

In this paper we present a type of classiﬁcation problem that is suitable for the analysis of attention models, and enables an objective way to measure an aspect of interpretability in attention models. We analysed various error modes that can cause an accurate attention model to be non-interpretable. We then performed a benchmark empirical study of the interpretability of attention models learnt using various algorithms, including those that purportedly improve performance and interpretability via sparsity encouraging modiﬁcations.

### Acknowledgments

LNP, RV, and HGR thank the support of the Robert Bosch Centre for Data Science and Artiﬁcial Intelligence at IIT Madras. LNP acknowledges the support of Samsung IITM PRAVARTAK Fellowship.

### References

Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio. Neural machine translation by jointly learning to align and translate. In Yoshua Bengio and Yann LeCun, editors,

- 3rd International Conference on Learning Representations, ICLR 2015, San Diego, CA, USA, May 7-9, 2015, Conference Track Proceedings, 2015. URL http://arxiv.org/ abs/1409.0473.


Jan Chorowski, Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio. End-to-end continuous speech recognition using attention-based recurrent nn: First results. In NIPS 2014 Workshop on Deep Learning, December 2014, 2014.

Alexandre de Br´ebisson and Pascal Vincent. An exploration of softmax alternatives belonging to the spherical loss family. In Yoshua Bengio and Yann LeCun, editors, 4th International Conference on Learning Representations, ICLR 2016, San Juan, Puerto Rico, May 2-4, 2016, Conference Track Proceedings, 2016. URL http://arxiv.org/ abs/1511.05042.

Yuntian Deng, Yoon Kim, Justin Chiu, Demi Guo, and Alexander M. Rush. Latent alignment and variational attention. In Proceedings of the 32nd International Conference on Neural Information Processing Systems, NIPS’18, page 9735–9747, Red Hook, NY, USA,

- 2018. Curran Associates Inc.

Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova. Bert: Pre-training of deep bidirectional transformers for language understanding. In Proceedings of the

- 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long and Short Papers), pages 4171–4186, Minneapolis, Minnesota, jun 2019. Association for Computational Linguistics. doi: 10.18653/v1/N19-1423. URL https://www.aclweb.org/anthology/N19-1423.


John Duchi, Shai Shalev-Shwartz, Yoram Singer, and Tushar Chandra. Eﬃcient projections onto the l1−ball for learning in high dimensions. In Proceedings of the 25th International Conference on Machine Learning, ICML ’08, page 272–279, New York, NY, USA, 2008. Association for Computing Machinery. ISBN 9781605582054. doi: 10.1145/1390156. 1390191. URL https://doi.org/10.1145/1390156.1390191.

Alex Graves. Generating sequences with recurrent neural networks. CoRR, abs/1308.0850,

2013. URL http://arxiv.org/abs/1308.0850.

Maximilian Ilse, Jakub Tomczak, and Max Welling. Attention-based deep multiple instance learning. In Proceedings of the 35th International Conference on Machine Learning, volume 80 of Proceedings of Machine Learning Research, pages 2127–2136. PMLR, 10–15 Jul 2018. URL http://proceedings.mlr.press/v80/ilse18a.html.

Sarthak Jain and Byron C. Wallace. Attention is not explanation. In Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (Long and Short Papers), pages 3543–3556, Minneapolis, Minnesota, jun 2019. Association for Computational Linguistics. doi: 10.18653/v1/N19-1357. URL https://www.aclweb.org/anthology/N19-1357.

Alex Krizhevsky and Geoﬀrey Hinton. Learning multiple layers of features from tiny images. Technical Report 0, University of Toronto, Toronto, Ontario, 2009.

Anirban Laha, Saneem A. Chemmengath, Priyanka Agrawal, Mitesh M. Khapra, Karthik Sankaranarayanan, and Harish G. Ramaswamy. On controllable sparse alternatives to softmax. In Proceedings of the 32nd International Conference on Neural Information Processing Systems, NIPS’18, page 6423–6433, Red Hook, NY, USA, 2018. Curran Associates Inc.

Tsung-Yi Lin, Michael Maire, Serge Belongie, Lubomir Bourdev, Ross Girshick, James Hays, Pietro Perona, Deva Ramanan, C. Lawrence Zitnick, and Piotr Doll´r. Microsoft coco: Common objects in context, 2015. URL http://arxiv.org/abs/1405.0312.

Oded Maron and Tom´s Lozano-P´erez. A framework for multiple-instance learning. In M. Jordan, M. Kearns, and S. Solla, editors, Advances in Neural Information Processing Systems, volume 10. MIT Press, 1998. URL https://proceedings.neurips.cc/paper/ 1997/file/82965d4ed8150294d4330ace00821d77-Paper.pdf.

Andre Martins and Ramon Astudillo. From softmax to sparsemax: A sparse model of attention and multi-label classiﬁcation. In Maria Florina Balcan and Kilian Q. Weinberger, editors, Proceedings of The 33rd International Conference on Machine Learning, volume 48 of Proceedings of Machine Learning Research, pages 1614–1623, New York, New York, USA, 20–22 Jun 2016. PMLR. URL https://proceedings.mlr.press/v48/ martins16.html.

Volodymyr Mnih, Nicolas Heess, Alex Graves, and koray kavukcuoglu. Recurrent models of visual attention. In Z. Ghahramani, M. Welling, C. Cortes, N. Lawrence, and K. Q. Weinberger, editors, Advances in Neural Information Processing Systems, volume 27, pages 2204–2212. Curran Associates, Inc., 2014. URL https://proceedings.neurips. cc/paper/2014/file/09c6c3783b4a70054da74f2538ed47c6-Paper.pdf.

Y. Ollivier. Riemannian metrics for neural networks i: feedforward networks. arXiv: Neural and Evolutionary Computing, 2013.

Sivan Sabato and Naftali Tishby. Multi-instance learning with any hypothesis class. J. Mach. Learn. Res., 13:2999–3039, 2012.

Ramprasaath R. Selvaraju, Michael Cogswell, Abhishek Das, Ramakrishna Vedantam, Devi Parikh, and Dhruv Batra. Grad-cam: Visual explanations from deep networks via gradient-based localization. In 2017 IEEE International Conference on Computer Vision (ICCV), pages 618–626, 2017. doi: 10.1109/ICCV.2017.74.

Min Joon Seo, Aniruddha Kembhavi, Ali Farhadi, and Hannaneh Hajishirzi. Bidirectional attention ﬂow for machine comprehension. In 5th International Conference on Learning Representations, ICLR 2017, Toulon, France, April 24-26, 2017, Conference Track Proceedings. OpenReview.net, 2017. URL https://openreview.net/forum?id=HJ0UKP9ge.

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N Gomez,  L ukasz Kaiser, and Illia Polosukhin. Attention is all you need. In I. Guyon, U. V. Luxburg, S. Bengio, H. Wallach, R. Fergus, S. Vishwanathan, and R. Garnett, editors, Advances in Neural Information Processing Systems, volume 30, pages 5998–6008. Curran Associates, Inc., 2017. URL https://proceedings.neurips.cc/paper/2017/ file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf.

Pascal Vincent, Alexandre de Br´ebisson, and Xavier Bouthillier. Eﬃcient exact gradient update for training deep networks with very large sparse targets. In Proceedings of the 28th International Conference on Neural Information Processing Systems - Volume 1, NIPS’15, page 1108–1116, Cambridge, MA, USA, 2015. MIT Press.

Yequan Wang, Minlie Huang, Xiaoyan Zhu, and Li Zhao. Attention-based LSTM for aspectlevel sentiment classiﬁcation. In Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing, pages 606–615, Austin, Texas, nov 2016. Association for Computational Linguistics. doi: 10.18653/v1/D16-1058. URL https://www.aclweb. org/anthology/D16-1058.

Sarah Wiegreﬀe and Yuval Pinter. Attention is not not explanation. In Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP), pages 11–20, Hong Kong, China, nov 2019. Association for Computational Linguistics. doi: 10.18653/v1/D19-1002. URL https://www.aclweb.org/anthology/D19-1002.

Kelvin Xu, Jimmy Ba, Ryan Kiros, Kyunghyun Cho, Aaron Courville, Ruslan Salakhudinov, Rich Zemel, and Yoshua Bengio. Show, attend and tell: Neural image caption generation with visual attention. In Proceedings of the 32nd International Conference on Machine Learning, Proceedings of Machine Learning Research. PMLR, 2015. URL http://proceedings.mlr.press/v37/xuc15.html.

Jiajun Zhang, Yang Zhao, Haoran Li, and Chengqing Zong. Attention with sparsity regularization for neural machine translation and summarization. IEEE/ACM Trans. Audio, Speech and Lang. Proc., 27(3):507–518, mar 2019. ISSN 2329-9290. doi: 10.1109/TASLP.2018.2883740. URL https://doi.org/10.1109/TASLP.2018.2883740.

On the Interpretability of Attention Networks (Supplementary Material)

- Appendix A. Codes for Reproducing Results All the datasets and codes are available here.
- Appendix B. Selective Dependence Classiﬁcation

Figure 1 illustrates data sampled from an example 1-dimensional base distribution with two foreground classes, and the resulting 2-dimensional mosaic distribution obtained as a result of having m = 2 parts per instance. Note the symmetric structure in the scatter plot for the mosaic data, is due to the swap symmetry, i.e. the foreground segment can be either the ﬁrst or the second segment. This also illustrates that even if the foreground and background are well separated, and the foreground classes are also easily separated, the mosaic data can be signiﬁcantly more complex. Algorithm 1 in section 3.1 gives the generative model for an instance-label pair in SDC problem.

|fg_1<br><br>fg_2<br><br><br>bg| | | |
|---|---|---|---|
| | | | |


1 1 3 X

1 1 3 X1

1

1

3

X2

- Figure 1: (left) Sampled data from D0(brown), D1(blue), D2(orange). (right) Mosaic instances.


Remark: There have been links made between attention models and multiple instance learning (MIL) Ilse et al. (2018) and attention models were shown to be a good tool to solve such problems. However, MIL is not an apt problem to study the intricacies of attention models. MIL can eﬀectively be viewed as distinguishing between mosaic instances containing no foreground segment and mosaic instances containing at least one foreground segment. This is distinct from the SDC task where we know the existence of a foreground segment, but are interested in ﬁnding the class label of the foreground segment.

- Appendix C. Experimental Setup C.1. Illustration for Interpretability in Image Captioning: A case study


As mentioned in Section 2, We have used a standard method of up-sampling to get a 224 × 224 image from 14 × 14 image. Each co-ordinate in the 14 × 14 α vector corresponds to a square patch in the 224 × 224 image.

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/980cfac7c033873ed8a150070e5514f6a6e49752da44498d99e1b4ef55cdf10b.png)

> **Image description (AI-generated):** The image is a collage of various photographs, each depicting different subjects. From left to right, the subjects include an elk, a boat, a cat, a car, a horse, a truck, a deer, a frog, and a dog.

deer ship cat car horse truck deer frog dog

| |Focus Net|
|---|---|
| | |


![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/29c5be7c72dffae1ad1d7a5a5a4bb51e44dc87c6ecdca0cffadfbfa4473a1a1b.png)

- S O F
- T M A X


| |Classif cation Net<br><br>| |
|---|---|---|
| | | |


| |c a r|
|---|---|
| | |


![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/fcc77352c996b0fbc0f7ccc94e123060714e29add8934275b73228be38946a94.png)

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/5ff36beeba5dd91d42b4ed194f6ab84cb6c3bf31e5b47f1ecb91d2687e8faee1.png)

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/b2da903065ae03a0fe00cd78799cbf51b00562b13b792ab28c6fe79de1d4065d.png)

- Figure 2: (Left) A mosaic instance from CIFAR-SDC Dataset. (Right) FCAM Architecture for CIFAR-SDC with averaging at zeroth Layer


Here is a toy example illustrating the interpretability measure in Table 1. Consider a 4 × 4 image, where say the word “woman” is predicted as the ﬁrst word, and the object category of “person” is present in the image according to metadata with the bounding box of this object being the top left quarter of the image. The v vector here

  . Let the image patches/parts be disjoint 2 × 2 sub-images of the

  

1 1 0 0 1 1 0 0 0 0 0 0 0 0 0 0

would be

- 4 × 4 image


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

### Appendix D. A Synthetic SDC Dataset

We create a 2-dimensional base data, with k = 3, foreground classes drawn from distributions D1,D2,D3 which are all normally distributed with diﬀerent means and identity covariance. The background segments are drawn from D0, which is a mixture of Gaussians.

Algorithm averaging attention accuracy FT NNZ(α) Dist(α) Ent(α) layer mechanism

SM-0 zeroth Softmax (SM) 98.89 77.80 2.407 0.242 0.677 ER-0 zeroth∗ Entropy reg. 99.07 77.33 2.139 0.159 0.479 SpMax-0 zeroth Sparsemax 98.57 77.076 1.612 0.174 0.394 SSM-0 zeroth Spherical SM 96.16 71.83 3.294 0.338 1.038 HA-0 zeroth Hard attention 97.264 12.07 1.209 0.037 0.100

SM-2 second Softmax (SM) 99.67 86.95 4.766 0.422 1.469 ER-2 second Entropy reg. 99.85 87.89 3.720 0.325 1.099 SpMax-2 second Sparsemax 99.76 87.17 2.722 0.370 0.979 SSM-2 second Spherical SM 99.79 89.12 4.962 0.393 1.380 HA-2 second Hard attention 84.91 10.64 1.247 0.0474 0.121

Table 1: Performance on Synthetic SDC Dataset: Standard FCAM and variants.

We have m = 9 segments in each mosaic instance. Each instance x ∈ R2×9 in mosaic data is associated with a label y ∈ [3]. We sample 6000 such mosaic instances and set aside 3000 points for testing and use the rest for training the FCAM. Algorithm 1 in section 3.1 is used to generate mosaic instances.

The Focus model f is a multilayer perceptron (MLP) architecture with 2−hidden layers each having 50 units. Classiﬁcation model g is also a MLP architecture with single hidden layer having 50 units. The 3 layers of the focus network allow for averaging to be done at either the input level (2-dimensional) or at the ﬁrst or second hidden layer (50-dimensional). An illustration of the dataset and the architecture is given in the appendix.

We generate synthetic data with D0 (background) as mixture of Gaussian and D1 (foreground 1), D2 (foreground 2),D3 (foreground 3) as Gaussian distribution with their mean and standard deviation (0.01) as illustrated in the ﬁgure 3(a). An illustration of mosaic data (segments m = 9) created using base synthetic data is shown in the ﬁgure 3 (b).

| |fg_1<br><br>fg_2<br><br><br>fg_3<br><br>bg| | |
|---|---|---|---|
| | | | |
| | | | |
| | | | |


7

X2

4

2

3 6 8 X1

1 2 11 12 17 18

##### Figure 3: (a) Synthetic Dataset, (b) Mosaic Instance from Synthetic Dataset having one patch from fg2

D.0.1. Experiments on Synthetic SDC Dataset

- Figure 4 shows the MLP architecture we employed, with two and one hidden layers in focus and classiﬁcation modules respectively, each of 50 hidden dimension. We used Adam optimizer with learning rate of 0.0005 and tuned learning rate over search space of 0.001,0.003,0.0005. For the entropy experiments, we considered the λ values in the set {0.001,0.003,0.005} and trained our models for 5 diﬀerent random seeds among {0,1,2,3,4}. Figure 5 shows the fraction of instances for which the attention vector α scores the true foreground index above a threshold. In table 1, Zeroth Layer averaging with entropy regularisation is average over

4 runs.

50 50

50 50

2 50 50

2

2

| |1|
|---|---|
| | |


| |1| |
|---|---|---|
| | | |


| |1|
|---|---|
| | |


|S O F<br>T M A X<br>|
|---|


50

| |3|
|---|---|
| | |


Focus Net

Classif cation Net

![](https://odl-parser-images-prod-445567096027.s3.ap-south-1.amazonaws.com/images/ff1cfaebd8e96223bd85ecf87eaede82c6c1d4340f3350af3875ec822fe50bdf.png)

Figure 4: Architecture for Synthetic Dataset with averaging at zeroth Layer

> **Image description (AI-generated):** The figure is a diagram showing a neural network architecture. It consists of a "Focus Net" and a "Classification Net". The "Focus Net" has three layers, each with a number "50" and a number "1" at the end. The "Classification Net" has three layers, with the first two layers having a number "50" and the last layer having a number "3". The "Focus Net" and "Classification Net" are connected by a "SOFTMAX" block.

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

- Figure 5: Fraction of test data for which the focus score αj∗ for the true foreground index j∗ is above a threshold, plotted as function of the threshold for the algorithms mentioned in Table 1


### Appendix E. Further Details on Experiments with Synthetic CIFAR10 Dataset

For CIFAR data we use the CNN architecture with 6 CNN along with 3 linear layers in focus and classiﬁcation modules. We used Adam optimizer with learning rate of 0.0005 and tuned learning rate over search space of 0.001,0.003,0.0005. For the entropy experiments, we considered the λ values in the set {0.001,0.003,0.005} and trained our models for 3 diﬀerent random seeds among {0,1,2}. In table 2, Zeroth Layer averaging with entropy regularisation is average over 2 runs.

Category ID Label Words associated

- 1 man man, men, woman, women, child, children, kid, kids, girl, girls, boy, boys, male, female, person
- 2 bicycles bicycles, bicycle, cycles, bike
- 3 car car, cars, van, volkswagon, vehicles, bmw, automobile, suv
- 4 motorcycle motorcycle, motorcycles, bike, bikes, motorcyclist, motorized, motor, scooters, motorbikes,
- 5 airplane airplane, plane, bomber, airplanes, air, crafts, jets, glider, bi-plane aircraft, jet, cargo, airliner,
- 6 bus bus, school bus, double decker, busses, vehicles
- 7 train train, train engine, cargo train, rails, locomotive, steam engine, train car, diesel train engine, engine
- 8 truck truck, ﬁre trucks, tow truck, trucks, pickup truck, trailer, vehicles
- 9 boat boat, canoe, cargo boat, ship, trawler, sailboats, rafts
- 10 traﬃc light traﬃc light, stop light, red light, green light, traﬃc sign
- 11 ﬁre hydrant ﬁre hydrant, ﬁrehydrant, hydrant


- 13 stop sign stop sign, street sign, sign, signs
- 14 parking meter parking meter, meter
- 15 bench bench, seat, chairs, lounge
- 16 bird bird, red robin, parrot, ostrich, swans, ducks, geese, owl, birds, swan, duck, seagull, duckling, ﬂamingos, pigeons, toucan, seagulls
- 17 cat cat, cats, kitten, kittens, animal, animals
- 18 dog dog, dogs, bulldog, puppy, pup, animal, animals
- 19 horse horse, carriage, animal, animals, horses
- 20 sheep sheep, cattle, animal, animals, lamb, lambs
- 21 cow cow, cows, calf, calfs, calves, animal, animals, cattle, oxen, ox
- 22 elephant elephant, elephants, animal, animals
- 23 bear bear, bears, cub, cubs, animal, animals
- 24 zebra zebra, zebras, animal, animals


Table 2: Word association table for the case study in Section 2

Category ID Label Words associated

- 25 giraﬀe giraﬀe, giraﬀes, animal, animals


- 27 backpack backpack, bag, bags, backpacks, luggage, back pack
- 28 umbrella umbrealla, umbrellas


- 31 handbag handbag, handbags, bag, bags, luggage
- 32 tie tie, ties
- 33 suitcase suitcase, suitcases, luggage, suit case
- 34 frisbee frisbee, frisbees, frizbee, frizbees, frisk bee
- 35 skis skis, skiing, skier, skiers, ski, spikes, ski
- 36 snowboard snowboard, snowboarding, snowboarder, snow board, ski boarder
- 37 sports ball sports ball, ball, soccer, baseball, tennis ball, football, volleyball, basketball, soccer ball, soccer balls
- 38 kite kite, object, kites
- 39 baseball bat baseball bat, bat, bats
- 40 baseball glove baseball glove, baseball gloves, gloves, glove, catcher, catch, mitt
- 41 skateboard skateboard, skateboarders, skateboarder, skate board, skateboarding, skate boarding
- 42 surfboard surfboard, surf board, surfer, boogie, board, wakeboard, surﬁng
- 43 tennis racket tennis racket, tennis racket, tennis rackets, rackets
- 44 bottle bottle, bottles, soda, soda, can, drinks, water bottle, water jars


- 46 wine glass wine glass, wine glasses, glass, glasses, drink, drinking, drinks
- 47 cup cup, cups, mug, mugs, drink, coﬀee, tea
- 48 fork fork, forks, silverware
- 49 knife knife, knives, silverware
- 50 spoon spoon, spoons, silverware
- 51 bowl bowl, bowls, dishes, dish, cup, cups
- 52 banana banana, bananas, fruit, fruits
- 53 apple apple, apples, fruit, fruits
- 54 sandwich sandwich, hamburger, hamburgers, burgers, sandwiches, burger, bun
- 55 orange orange, oranges, fruit, fruits
- 56 broccoli broccoli, vegetables, vegetable, food, meal
- 57 carrot carrot, carrots, vegetable, vegetables, food, meal
- 58 hot dog hot dog, hot dogs, hotdog, hotdogs, sandwich, sandwiches, bun
- 59 pizza pizza, bread, baked, pizzas, food
- 60 donut donut, donuts, cookies, baked, pastries, doughnuts, doughnut, food, dessert, pie
- 61 cake cake, cakes, pastries, pastry, dessert, pie


Table 3: Word association table for the case study in Section 2

Category ID Label Words associated

- 62 chair chair, chairs, furniture, furnitures
- 63 couch couch, couches, furniture, furnitures, recliner, recliners
- 64 potted plant potted plant, potted plants, pot, pots, plants, plant, vases, ﬂowers, ﬂower, leaves, leaf
- 65 bed bed, beds, furniture, furnitures 67 dining table dinning table, table, tables, furniture, furnitures, dinner table 70 toilet toilet, bathroom, restroom, toilette seat


- 72 tv tv, screen, t.v., television, monitor, monitors, televisions
- 73 laptop laptop, computer, monitor, computers, monitors, laptops
- 74 mouse mouse
- 75 remote remote, remotes, controller
- 76 keyboard keyboard, key board, keyboards
- 77 cell phone cell phone, cell, phone, phones, mobiles, mobile
- 78 microwave microwave, appliances, appliance
- 79 oven oven, appliances, appliance
- 80 toaster toaster, appliances, appliance
- 81 sink sink
- 82 refrigerator refrigerator, fridge, refrigerators, fridges


- 84 book book, books
- 85 clock clock, clocks
- 86 vase vase, vases, bouquet, pot
- 87 scissors scissors
- 88 teddy bear teddy bear, toy, soft toy, stuﬀed animal, teddy, panda bear, teddy bears, stuﬀed animals,stuﬀ bears, stuﬀed panda, bear, doll, dolls, stuﬀed bear, stuﬀed bears
- 89 hair drier hair drier, hair dryer, hairdryer, hair products, hair product, blow dryer
- 90 toothbrush toothbrush, brush, object, tooth, brush


Table 4: Word association table for the case study in Section 2

