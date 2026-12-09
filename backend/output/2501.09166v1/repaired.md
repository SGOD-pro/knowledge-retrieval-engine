# Attention is All You Need Until You Need “Retention”

M. Murat Yaslioglu1 Istanbul University

## Abstract

This work introduces a novel Retention Layer mechanism for Transformer-based architectures, addressing their inherent lack of intrinsic retention capabilities. Unlike human cognition, which can encode and dynamically recall symbolic templates, Generative Pre-trained Transformers (GPTs) rely solely on fixed pretrained weights and ephemeral context windows, limiting their adaptability. The proposed Retention Layer incorporates a persistent memory module capable of real-time data population, dynamic recall, and guided output generation. This enhancement allows models to store, update, and reuse observed patterns across sessions, enabling incremental learning and bridging the gap between static pretraining and dynamic, context-sensitive adaptation.

The Retention Layer’s design parallels social learning processes, encompassing attention, retention, reproduction, and motivation stages. Technically, it integrates a memory-attention mechanism and episodic buffers to manage memory scalability, mitigate overfitting, and ensure efficient recall. Applications span adaptive personal assistants, real-time fraud detection, autonomous robotics, content moderation, and healthcare diagnostics. In each domain, the retention mechanism enables systems to learn incrementally, personalize outputs, and respond to evolving real-world challenges effectively.

By emulating key aspects of human learning, this retention-enhanced architecture fosters a more fluid and responsive AI paradigm, paving the way for dynamic, session-aware models that extend the capabilities of traditional Transformers into domains requiring continual adaptation.

## Keywords

Attention Layer, Retention Layer, Transformer Architecture, Incremental Learning, Persistent Memory, Dynamic Recall, Adaptive Systems

## 1. Context: Social Learning and Retention

According to social learning theory, imitation serves as a pivotal mechanism by which learning takes place in social contexts, and this process is often described in terms of four key stages. First, Attention entails the active observation of another individual’s behavior, underscoring the crucial role of focused engagement during the learning process. Second, Retention involves encoding the observed behavior into durable and organized mental representations, ensuring that

- 1 Assoc.Prof. Istanbul University, School of Business


- AI tools such as Grammarly, deepl and chatgpt is used for language editing and proofing

transient observations become reliably stored for future recall. Third, Reproduction refers to the individual’s subsequent reenactment or replication of the observed behavior, drawing upon the previously formed symbolic templates. Finally, Motivation highlights the presence of reinforcements or incentives—whether intrinsic or extrinsic—that stimulate individuals to perform or persist in the observed behavior [1-3].

The retention phase is particularly pivotal within this framework. Observation alone, as encapsulated in the attention stage, is insufficient for learning to occur unless the behavior is encoded into a form that facilitates recall and later reproduction. In human cognition, this encoding process frequently involves organizing the observed behavior into symbolic or conceptual schemas, often referred to as "templates." These templates allow for efficient memory storage and retrieval, enabling the learner to reconstruct the observed behavior in different contexts.This theoretical perspective underscores the interplay between cognitive processes and behavioral modeling, emphasizing the importance of retention as a bridge between observation and action [2-5].

## 2. Why Transformers (GPTs) Lack Intrinsic Retention Mechanisms

Generative Pre-trained Transformer (GPT) models excel at a variety of tasks, they inherently lack the capacity for "retention" in the human sense of storing and dynamically recalling symbolic representations or behavioral templates. This limitation arises from the architectural and operational design of GPT-like models, which can be analyzed through two primary factors:

## Positional Encoding and Contextual Constraints

GPT models operate within the confines of a fixed-size context window—often spanning 2,000 to 4,000 tokens, and potentially more in advanced systems such as GPT-4. This window functions as the core mechanism for short-term information retention during inference. However, once the model processes a given context, there is no trainable internal state that carries these representations forward across sessions. Instead, GPT relies exclusively on two components: (1) the immediate input prompt, which delineates the present context for computation, and (2) the pre-trained weights, which embody extensive knowledge amassed through large-scale training. Consequently, in contrast to human cognition—where past observations can be preserved as symbolic templates to inform future behaviors—GPT models lack a means to store and dynamically incorporate representations from prior interactions [6-8].

## Absence of Real-Time Parameter Updates

Standard GPT architectures are inherently unable to support on-the-fly modifications to their internal parameters, primarily because any changes to these parameters require a dedicated training phase with back-propagation. In contrast to human cognition, which continuously encodes and refines symbolic templates for subsequent use, GPT models lack this form of adaptive mechanism. Specifically, their internal weights remain fixed during inference, reflecting only what was learned during pretraining or any fine-tuning, and no external memory exists for storing templates that can be accessed or altered in real-time. As a result, apparent instances of

“retention” in GPTs are essentially an outcome of patterns that have been compiled into large sets of weights during extensive pretraining. This mechanism enables GPT models to recognize and generate coherent outputs, yet it does not constitute genuine real-time memory or retention in the cognitive sense; any novel information introduced during interactions is transient, affecting the response only within the immediate context window before being discarded [9-11]

## 3. Necessary Adjustments for Incorporating a Retention Mechanism in GPT Architectures

To emulate a notion of “retention” comparable to human memory, a GPT-like model requires a persistent memory or symbolic store capable of three key functionalities. First, it must allow real-time population, meaning that newly “observed behaviors” or patterns can be recorded immediately during or immediately after inference. Second, it should provide dynamic recall, whereby these stored patterns remain accessible for future inferences, thus allowing the model to refine its outputs based on previously learned information. Finally, the model must incorporate a mechanism for guided output generation, ensuring that the recalled content is selectively and purposefully integrated into its processing pipeline, thereby enhancing the precision, consistency, and adaptability of its responses.

To implement such a retention mechanism, several architectural augmentations can be considered:

## 1. Augmented Memory/Retention Modules

- a) External Memory Integration Incorporating a Neural Turing Machine (NTM) or Differentiable Neural Computer (DNC)-style module into the Transformer architecture provides a robust read/write memory mechanism[12,13].

- o Storage: This memory component allows the model to store "behavioral templates," represented as vector embeddings or sequence representations, during or after inference.
- o Recall: During subsequent inferences, the model’s attention heads could query this memory to retrieve stored templates, enabling dynamic and context-aware output generation.
- o Applications: This design mirrors the cognitive concept of long-term memory, where templates or observed patterns can influence future behavior.


- b) Episodic Buffer Inspired by the episodic buffer in cognitive psychology, the model could maintain a short- to mid-term storage mechanism for "episodes" that encapsulate exemplars of observed behaviors, text patterns, or sequences[14,15].


- o Selection Mechanism: A gating mechanism determines which episodes to retain or discard, functioning analogously to how humans prioritize certain behaviors for retention.
- o Adaptive Retention: Episodes could be updated dynamically based on their relevance to future tasks or contexts.


- c) Symbolic Storage of Behavior Instead of raw vector embeddings, the model could adopt a symbolic compression approach, storing data as simplified representations such as parse trees, knowledge-graph triples, or tagged sequences.


- o Parallel with social learning theory: This method aligns with concept of "symbolic forms," where observed behaviors are actively organized into compact, easily retrievable templates.
- o Efficiency: Symbolic representations reduce memory footprint while maintaining interpretability and recall efficiency.


## 2. Memory-Integrated Attention Mechanism

To leverage the retention mechanism effectively, the attention mechanism of the Transformer can be modified as follows:

- a) Self-Attention + Memory-Attention Replace the standard self-attention mechanism with a dual attention approach:

- o Self-Attention: Processes the current input sequence in isolation, as in conventional Transformer architectures.
- o Memory-Attention: Simultaneously attends to stored episodes or behaviors, weighting them by their relevance to the current input or query context.
- o Memory Update: A learning signal (e.g., based on task performance or user feedback) determines whether new representations are added to memory or if existing entries are updated.


- b) Retention as a Separate Layer Introduce a dedicated Retention Layer either after each Transformer block or at the end of the Transformer stack.


- o Memory Management: This layer would manage all read/write operations to the external memory table, ensuring incremental updates akin to human observational learning.
- o Continuous Adaptation: The memory is updated dynamically, allowing the model to "learn" in an ongoing, session-aware manner.


## 3. Selective Recall for Behavior Reproduction

- a) Scoring and Matching During inference, the model can implement a scoring mechanism to match the current prompt or input context with stored templates.

- o High-Scoring Matches: Templates that achieve a high similarity score to the input context are retrieved and adapted for output generation.
- o Behavioral Imitation: This mimics human imitation, where prior observations inform current responses.


- b) Retention Over Time A memory retention policy ensures efficient use of memory resources by periodically compressing or fading out older templates that are rarely accessed or deemed irrelevant.


- o Relevance-Based Compression: Templates with high utility are preserved, while less useful ones are consolidated or discarded.
- o Temporal Optimization: Retention policies mirror human forgetting mechanisms, enabling efficient prioritization of relevant information.


By integrating such retention mechanisms, GPT models could achieve a form of adaptive, session-aware memory, bridging the gap between static, pretrained systems and dynamic, context-sensitive learning frameworks. This advancement would not only enhance the model’s performance across diverse tasks but also move AI systems closer to emulating human-like cognitive capabilities. Such an architecture could partially emulate aspects of human social learning, particularly the retention and recall of observed behaviors. However, fully replicating human social learning extends beyond memory systems. It would require incorporating elements such as motivation, contextual understanding, theory of mind, and more sophisticated imitation strategies—all integral to broader social learning framework [16-18].

While technically challenging, implementing a retention mechanism in GPT models is not an insurmountable task. By introducing a "memory" or "retention" layer, capable of systematically storing and reusing newly observed patterns (e.g., textual behaviors), such models could approximate social learning concept of retention. This adaptation would move AI systems closer to dynamic, real-time learning, transcending the static nature of pretraining. However, achieving this requires meticulous architectural design to ensure that the system remains computationally efficient, ethically sound (especially regarding privacy), and genuinely improves performance.

Incorporating a persistent memory module and aligning it with social learning concept necessitates deeper exploration of its integration with GPT architectures. The following section will focus on the design and implementation of retention layers, exploring how these layers can transform the conventional self-attention mechanism into a more socially aware and memoryaugmented framework. This will provide the foundation for realizing dynamic, imitation-driven AI systems.

## 4. A Conceptual Sketch and Mathematical Design

This section extends the “Attention Is All You Need” framework by adding a Retention Layer that stores and recalls patterns across time—akin to social learning concept of retention [19].

- 1. Recall: Core Transformer Equations In the original Transformer, each layer has two primary sub-layers [19]:


- 1. Multi-Head Self-Attention
- 2. Positionwise Feed-Forward Network (MLP)


We denote the input to layer 𝑙 by 𝐗( ) ∈ ℝ × model, where:

- • 𝑛 is the sequence length (number of tokens),
- • 𝑑model is the embedding dimension.


- 1.1. Self-Attention (Single-Head Formulation) For a single attention head (we typically have ℎ heads), the attention mechanism is[19]:

Attention(𝐐,𝐊,𝐕) = softmax (

𝐐𝐊 𝑑

) 𝐕,

where

𝐐 = 𝐗 𝐖 ,𝐊 = 𝐗 𝐖 ,𝐕 = 𝐗 𝐖 ,

and 𝑑 is the dimensionality of the query/key projections; 𝐖 ,𝐖 ,𝐖 are learnable parameter matrices.

- 1.2. Positionwise Feed-Forward After attention, each token representation is passed through an MLP[19]:


FFN(𝐗) = max (0, 𝐗 𝐖 + 𝐛 ) 𝐖 + 𝐛 .

Then we have residual connections and layer normalization around both the attention and feed-forward sub-layers.

## 2. High-Level Idea of a Retention Layer

We want a persistent (or semi-persistent) memory, denoted 𝐌, that can store, recall, and organize new “observations” or “behavioral patterns.” During each forward pass in the Transformer, we’d like to:

- 1. Read from the retention memory, injecting relevant context back into the token representations (similar to attention).
- 2. Write updated or new “templates” into the memory, so the model can reuse them laterpotentially even across sessions.


This retention concept goes beyond standard self-attention: it isn’t just a function of the current sequence 𝐗, but of previously observed or stored states.

## 3. Inserting a Retention Layer

We can insert a Retention Layer after (or in parallel with) the Self-Attention sub-layer. The Transformer block for layer 𝑙 might look like this:

Self-Attention

𝐙( ) = MHA(𝐗( )) ⟶ 𝐗( ) + dropout(𝐙( )) (plus layer normalization). Retention Layer (new step)

𝐑( ), 𝐌( ) = Retention 𝐗( ), 𝐌( ) .

- • 𝐑( ) is the read/attention output from memory, integrated with 𝐗( ).
- • 𝐌(   ) is the updated memory state.


Feed-Forward

𝐎( ) = FFN(𝐗( ) + 𝐑( )) ⟶ 𝐗(   ) = 𝐗( ) + 𝐑( ) + dropout(𝐎( )) (plus layer normalization). Here, 𝐌( ) is the memory carried over from the previous layer (or from the previous inference step). If this is the first layer, you can initialize 𝐌( ) to some default or empty state.

## 4. Detailing the Retention Layer

- 4.1 Memory Structure Let 𝐌( ) ∈ ℝ × modell be a matrix of “memory slots,” where:

- • 𝑚 is the number of stored templates or episodes.
- • Each memory slot has the same dimension 𝑑model as a token embedding.


- 4.2 Retention Read (Memory Attention) Define a read operation analogous to multi-head attention:

𝐐 = 𝐗( ) 𝐖 ,𝐊 = 𝐌( ) 𝐖 ,𝐕 = 𝐌( ) 𝐖 . Then compute:

𝐑( ) = softmax

𝐐 𝐊 𝑑

𝐕 .

• 𝐑( ) ∈ ℝ × model becomes a memory-derived representation that each token uses based on relevant “slots” in 𝐌( ).

- 4.3 Retention Write (Memory Update)


After reading, we update 𝐌( ) to create 𝐌(   )). One simple approach:

- 1. Generate a Write Vector Summarize 𝐗( ). For instance, use a mean pool:

𝐮 = mean(𝐗( )). Or a learned function that compresses the new information into 𝐮.

- 2. Memory Slot Update


- o Option A (Append): Append u as a new row, possibly evicting the oldest slot.
- o Option B (Attention-Based Write): Compute a write weight w that blends u into existing slots. For example:


𝐌( ) = 𝑓 𝐌( ), 𝐮 𝐖 update, 𝐰 .

The write operation may happen conditionally (e.g., only when user feedback indicates something valuable to store).

- 5. Putting It All Together A single Transformer layer with Retention could look like:


𝐙( ) = MHA 𝐗( ) (Self-Attention), 𝐗 ( ) = LayerNorm 𝐗( ) + dropout ⁣ 𝐙( ) ,

𝐑( ), 𝐌( ) = Retention 𝐗 ( ), 𝐌( ) , 𝐎( ) = FFN 𝐗 ( ) + 𝐑( ) , 𝐗( ) = LayerNorm 𝐗 ( ) + 𝐑( ) + dropout 𝐎( ) .

Here:

- • 𝐗(   ) is the output to the next layer.
- • 𝐌(   ) is the new memory state the next layer (or next inference step) will see.


## 5. Considerations

Statefulness

A defining characteristic of the Retention Layer is that the memory structure, 𝑀, can persist across multiple sequences or interaction sessions. This persistence enables the model to continuously integrate new data “on-the-fly,” much like how organisms update their internal representations in response to novel stimuli. Rather than discarding context between discrete

tasks, the model retains and accumulates information that may guide subsequent inferences and predictions.

Scalability and Efficiency

As 𝑀 grows larger with repeated updates, reading from a high-capacity memory can become computationally expensive. In such cases, strategies like sparse attention mechanisms or learned indexing methods may be essential to manage growth in memory usage. These techniques allow the model to focus on the most relevant segments of memory, thereby preserving efficiency without sacrificing accuracy.

Overfitting and Drift

An inherent challenge in continuously writing to memory is the potential accumulation of noisy or irrelevant patterns. If not managed, this could lead to overfitting or model drift, where the retained information begins to distort the model’s internal representations. To mitigate these effects, gating mechanisms or user-generated feedback loops might be incorporated, ensuring that updates to memory are both meaningful and reflect valid signals.

Social Learning Parallels

In an analogy to social learning theory, the model’s behaviors can be conceptualized through four parallel phases. First, Attention refers to the process by which the model “observes” or attends to incoming data, pinpointing salient features and patterns. Second, Retention occurs as newly observed behaviors or templates are stored in the memory 𝑀, thereby augmenting the model’s accessible knowledge base. Third, Reproduction takes place during subsequent tasks or interactions, when the model retrieves pertinent stored patterns from 𝑀 and incorporates them into its current outputs. Finally, Motivation encompasses the role of reward or feedback signals, which determine whether certain observations merit long-term retention. This iterative cycle parallels the motivational dynamics found in social and biological learning systems, wherein both intrinsic and extrinsic cues guide the ongoing accumulation of knowledge.

## 6. Conclusion and Practical Implications

By adding a Retention Layer with its own read and write operations, here introduced a mechanism for stateful, incremental learning—reminiscent of retention in social learning. Mathematically, this layer takes inspiration from the Transformer’s attention mechanism but points it to a persistent memory structure M, allowing the system to store newly observed behaviors or templates and recall them for subsequent use.

In essence, the “Retention Layer” confers upon a model the capacity to incrementally integrate newly observed patterns, much like how individuals in social contexts observe and retain novel behaviors for future reference. By incorporating a persistent memory structure (𝑀) and dedicated mechanisms for reading and writing, the model does not merely process new inputs once and discard them; instead, it actively commits significant information to memory and retrieves that

information for subsequent decision-making. This design facilitates continuous learning and adaptation, which proves advantageous across various real-world domains:

Adaptive Personal Assistants: In the context of virtual assistants and chatbots, the ability to continuously refine user interaction patterns is crucial for delivering personalized and contextually aware experiences. The Retention Layer plays a pivotal role in this process by enabling the system to dynamically capture and store unique user preferences, newly encountered vernacular, or emerging tasks. This mechanism allows the assistant to evolve with each interaction, progressively tailoring its responses and enhancing its predictive capabilities over time. As a result, the system not only adapts to individual user behaviors but also remains responsive to changes in user needs or linguistic patterns, providing a more engaging and effective interaction experience.

Real-Time Fraud Detection: In the domain of financial institutions and payment processors, the ability to rapidly adapt to emerging forms of fraudulent activity is paramount. The Retention Layer facilitates this adaptability by enabling the system to identify and record suspicious patterns indicative of novel scams in a persistent memory structure. This capability allows the system to quickly detect and respond to similar, evolving fraudulent tactics in real time, significantly enhancing its effectiveness. By retaining these patterns, the system avoids the need for comprehensive retraining cycles, thereby improving operational efficiency and responsiveness to threats in dynamic, high-stakes environments.

Autonomous Robotics and Drones: In the context of self-driving vehicles, industrial robotics, and drone systems, operating under continuously changing environmental conditions necessitates adaptability and learning beyond static programming. The Retention Layer addresses this requirement by enabling these systems to store behavioral adaptations encountered in previously unseen circumstances, such as navigating unfamiliar terrains or responding to novel obstacles. By retaining this information, the machines can reuse these learned adaptations in future scenarios, fostering incremental learning. This approach reduces reliance on static, pre-trained models, allowing for more dynamic and responsive operations in real-world, unpredictable environments.

Content Moderation and Policy Enforcement: For social media platforms and online forums, the ability to dynamically adapt to emerging forms of policy violations or abusive behavior is critical to maintaining a safe and compliant environment. The Retention Layer enables such systems by continuously aggregating exemplars of newly observed misconduct into a persistent memory structure. This process allows the system to evolve its moderation rules in near-real time, equipping it to swiftly identify and mitigate emerging variations of harmful content. By retaining and leveraging this knowledge, the system ensures that moderation efforts remain effective and responsive in the face of ever-changing online behaviors.

Healthcare and Diagnostics: In the field of clinical decision support, leveraging a continuous influx of patient data is essential for accurate diagnoses and effective treatment suggestions. The Retention Layer plays a critical role by enabling the system to "retain" each new patient case, including symptoms, laboratory results, and imaging data. This retention allows the system to refine and update diagnostic algorithms incrementally, ensuring that it remains responsive to

emerging patterns and medical advancements. By incorporating this evolving knowledge, the system can provide more nuanced and up-to-date insights, even for rare conditions or atypical presentations, thereby enhancing both diagnostic precision and patient care outcomes.

Personal AI Assistants: Personal AI assistants are designed to help users manage tasks, schedules, communication, and personalized information needs, requiring continuous adaptation to individual preferences and evolving demands. The Retention Layer enhances these systems by enabling the dynamic retention of personalized user data, such as habitual behaviors, preferences, and commonly requested actions. For instance, an assistant can remember preferred meeting times, specific phrasing used for tasks, or changing areas of interest, allowing it to refine its responses and behaviors over time. This capability ensures a more seamless, intuitive, and user-centric experience. Additionally, the Retention Layer allows the assistant to track long-term goals or behavioral patterns, enabling proactive suggestions, such as reminders based on prior behavior or recommendations for tools or content aligned with the user’s evolving interests. By supporting incremental learning, the Retention Layer eliminates the redundancy of repetitive inputs and transforms the assistant into an adaptive, intelligent, and personalized companion.

From a technical perspective, the retention mechanism extends Transformer-based attention by introducing a specialized memory module (𝑀) and separating reading from writing operations. By doing so, a model can explicitly decide which patterns to store, which ones to disregard, and when to recall these retained patterns in future analyses. This capability enables a more fluid and responsive form of learning—reminiscent of continuous adaptation in social or biological systems—allowing the model to remain current and effective in rapidly changing environments.

References

- 1. Bandura, A. (1977). Social learning theory. Englewood Cliffs, NJ: Prentice Hall.
- 2. Bandura, A. (1986). Social foundations of thought and action: A social cognitive theory. Englewood Cliffs, NJ: Prentice Hall.
- 3. Meltzoff, A. N., & Moore, M. K. (1977). Imitation of facial and manual gestures by human neonates. Science, 198(4312), 75–78. https://doi.org/10.1126/science.198.4312.75
- 4. Tomasello, M. (1999). The cultural origins of human cognition. Cambridge, MA: Harvard University Press.
- 5. Schunk, D. H. (2012). Learning theories: An educational perspective (6th ed.). Boston, MA: Pearson.
- 6. Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., ... & Amodei, D.

(2020). Language models are few-shot learners. Advances in Neural Information Processing Systems, 33, 1877–1901. https://doi.org/10.48550/arXiv.2005.14165

- 7. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., ... & Polosukhin, I. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998–6008. https://doi.org/10.48550/arXiv.1706.03762

- 8. OpenAI. (2023). GPT-4 technical report. Retrieved from https://openai.com/research/gpt4

- 9. Radford, A., Wu, J., Child, R., Luan, D., Amodei, D., & Sutskever, I. (2019). Language models are unsupervised multitask learners. OpenAI Blog, 1(8), 9. Retrieved from https://cdn.openai.com/better-languagemodels/language_models_are_unsupervised_multitask_learners.pdf

- 10. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., ... & Polosukhin, I. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998–6008. https://doi.org/10.48550/arXiv.1706.03762

- 11. Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., ... & Amodei, D.

(2020). Language models are few-shot learners. Advances in Neural Information Processing Systems, 33, 1877–1901. https://doi.org/10.48550/arXiv.2005.14165

- 12. Graves, A., Wayne, G., & Danihelka, I. (2014). Neural Turing Machines. arXiv preprint arXiv:1410.5401. https://doi.org/10.48550/arXiv.1410.5401

- 13. Graves, A., Wayne, G., Reynolds, M., Harley, T., Danihelka, I., Grabska-Barwinska, A.,

... & Hassabis, D. (2016). Hybrid computing using a neural network with dynamic external memory. Nature, 538(7626), 471–476. https://doi.org/10.1038/nature20101

- 14. Moscovitch, M., Nadel, L., Winocur, G., Gilboa, A., & Rosenbaum, R. S. (2006). The cognitive neuroscience of remote episodic, semantic and spatial memory. Current Opinion in Neurobiology, 16(2), 179–190. https://doi.org/10.1016/J.CONB.2006.03.013

- 15. Baddeley, A. (2000). The episodic buffer: A new component of working memory? Trends in Cognitive Sciences, 4(11), 417–423. https://doi.org/10.1016/S13646613(00)01538-2

- 16. Baddeley, A. (2000). The episodic buffer: A new component of working memory? Trends in Cognitive Sciences, 4(11), 417–423. https://doi.org/10.1016/S13646613(00)01538-2

- 17. Moscovitch, M., Nadel, L., Winocur, G., Gilboa, A., & Rosenbaum, R. S. (2006). The cognitive neuroscience of remote episodic, semantic and spatial memory. Current Opinion in Neurobiology, 16(2), 179–190. https://doi.org/10.1016/J.CONB.2006.03.013


## 18. Graves, A., Wayne, G., Reynolds, M., Harley, T., Danihelka, I., Grabska-Barwinska, A.,

... & Hassabis, D. (2016). Hybrid computing using a neural network with dynamic external memory. Nature, 538(7626), 471–476. https://doi.org/10.1038/nature20101

## 19. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., ... & Polosukhin, I. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998–6008. https://doi.org/10.48550/arXiv.1706.03762

