# Gold answer vs model answer

## pair1 / structured

**Gold claim:** TVQA is substantially biased toward the subtitle modality.

**Model claim:** TVQA is either strongly biased toward subtitles (Paper A) or shows no substantial bias toward any modality (Paper B).

**Gold explanation:** Paper A finds that models do much better with subtitles than with video and concludes that TVQA is biased toward text, while Paper B finds that image, text and audio each solve a similar share of questions. The difference may come from the method: Paper A measures what trained models achieve with each input, whereas Paper B estimates what humans can solve from each modality. Paper B also treats audio as a separate modality, although it shares much of the spoken content with the subtitles.

**Model explanation:** The two studies present opposite conclusions about modality bias in TVQA. Paper A’s model‑centric performance analysis suggests subtitles dominate, whereas Paper B’s human‑annotation approach finds balanced modality contributions. The contrasting methodologies and definitions of bias lead to these contradictory findings.

**Gold type / model type:** methodological_disagreement / contradictory_results

## pair1 / zero_shot

**Gold claim:** TVQA is substantially biased toward the subtitle modality.

**Model claim:** Paper A asserts that TVQA is strongly biased toward the subtitle (text) modality, whereas Paper B claims there is no substantial bias toward any specific modality.

**Gold explanation:** Paper A finds that models do much better with subtitles than with video and concludes that TVQA is biased toward text, while Paper B finds that image, text and audio each solve a similar share of questions. The difference may come from the method: Paper A measures what trained models achieve with each input, whereas Paper B estimates what humans can solve from each modality. Paper B also treats audio as a separate modality, although it shares much of the spoken content with the subtitles.

**Model explanation:** Paper A reports that subtitle-only models achieve ~68% accuracy versus ~45% for video-only models, indicating a clear textual bias. In contrast, Paper B’s analysis finds that most questions can be answered with any single modality and that no single modality dominates. This opposite assessment of modality bias leads to contradictory conclusions about the dataset's characteristics.

**Gold type / model type:** methodological_disagreement / contradictory_results

## pair2 / structured

**Gold claim:** When compute increases, model size should grow much faster than training data.

**Model claim:** Paper A claims the compute‑optimal strategy is large models with modest data and early stopping, whereas Paper B claims the compute‑optimal strategy is to scale model size and training tokens equally.

**Gold explanation:** Kaplan et al. conclude that most extra compute should go into making the model bigger, with training data growing more slowly, while Hoffmann et al. conclude that model size and training data should grow at roughly the same rate. Hoffmann et al. explain the difference by pointing to Kaplan's setup: all models used a fixed number of training tokens and the same learning-rate schedule, which made models that saw less data look worse than they really were and so understated the value of more data. Kaplan's runs were also mostly smaller models, many under 100 million parameters, whereas most of Hoffmann's had over 500 million and went up to 16 billion.

**Model explanation:** The two studies use different evaluation criteria: Paper A focuses on cross‑entropy loss and sample efficiency, while Paper B measures downstream task performance. Their experimental setups also differ, with Paper A analyzing broad scaling trends and early stopping, and Paper B conducting a dense sweep of model‑size/token‑count pairs and training to convergence. These methodological differences lead to opposite recommendations for optimal compute allocation.

**Gold type / model type:** effect_size_disagreement / methodological_disagreement

## pair2 / zero_shot

**Gold claim:** When compute increases, model size should grow much faster than training data.

**Model claim:** Paper A claims that the compute-optimal strategy is to train very large models on relatively modest amounts of data and stop early, whereas Paper B claims that compute-optimal training requires scaling model size and training tokens equally (i.e., larger models need proportionally more data).

**Gold explanation:** Kaplan et al. conclude that most extra compute should go into making the model bigger, with training data growing more slowly, while Hoffmann et al. conclude that model size and training data should grow at roughly the same rate. Hoffmann et al. explain the difference by pointing to Kaplan's setup: all models used a fixed number of training tokens and the same learning-rate schedule, which made models that saw less data look worse than they really were and so understated the value of more data. Kaplan's runs were also mostly smaller models, many under 100 million parameters, whereas most of Hoffmann's had over 500 million and went up to 16 billion.

**Model explanation:** Paper A’s scaling analysis suggests larger models are more sample‑efficient and should be trained on less data for a fixed compute budget. Paper B’s extensive experiments find that current large models are undertrained and that optimal performance is achieved by doubling data when the model size doubles. The two papers therefore reach opposite conclusions about how model size and data should be balanced under a compute constraint.

**Gold type / model type:** effect_size_disagreement / contradictory_results

## pair3 / structured

**Gold claim:** Large language models have emergent abilities on some tasks, performance stays near random in smaller models and then jumps sharply at a critical scale, so it cannot be predicted from smaller models.

**Model claim:** Emergent abilities in large language models are genuine phenomena versus artifacts of metric choice

**Gold explanation:** Paper A reports that some abilities appear abruptly at a critical model scale and cannot be predicted from smaller models, while Paper B argues that the same models improve smoothly when their outputs are scored with continuous metrics. The difference lies in the evaluation: most claimed emergent cases rely on discontinuous metrics such as exact string match or multiple-choice grade, and Paper B shows the jumps disappear when the same tasks are re-scored with continuous metrics. Paper B does not claim that large models can never show emergent abilities, only that the reported cases may be artifacts of metric choice, an explanation Paper A had already considered and judged insufficient on its own.

**Model explanation:** Paper A claims that scaling produces new, unpredictable capabilities that are not present in smaller models. Paper B contends that these apparent jumps are caused by discontinuous evaluation metrics and vanish with smoother metrics. The disagreement centers on whether emergent abilities truly exist, leading to a direct contradiction in their conclusions.

**Gold type / model type:** methodological_disagreement / contradictory_results

## pair3 / zero_shot

**Gold claim:** Large language models have emergent abilities on some tasks, performance stays near random in smaller models and then jumps sharply at a critical scale, so it cannot be predicted from smaller models.

**Model claim:** Paper A claims that large language models exhibit genuine emergent abilities that appear unpredictably with scale, while Paper B claims that such emergent abilities are artifacts of metric choice and do not reflect a fundamental property of scaling.

**Gold explanation:** Paper A reports that some abilities appear abruptly at a critical model scale and cannot be predicted from smaller models, while Paper B argues that the same models improve smoothly when their outputs are scored with continuous metrics. The difference lies in the evaluation: most claimed emergent cases rely on discontinuous metrics such as exact string match or multiple-choice grade, and Paper B shows the jumps disappear when the same tasks are re-scored with continuous metrics. Paper B does not claim that large models can never show emergent abilities, only that the reported cases may be artifacts of metric choice, an explanation Paper A had already considered and judged insufficient on its own.

**Model explanation:** Paper A treats emergent abilities as real, novel capabilities that cannot be predicted from smaller models. Paper B argues that the same observed jumps are caused by discontinuous evaluation metrics and vanish with smoother metrics, implying no true emergence. The two abstracts therefore present opposite conclusions about whether emergent abilities exist, reflecting a direct conflict in their findings.

**Gold type / model type:** methodological_disagreement / contradictory_results
